use anyhow::{Context, Result, bail};
use chrono::{DateTime, Local, SecondsFormat};
use clap::{Parser, Subcommand};
use serde_json::{Value, json};
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::{SystemTime, UNIX_EPOCH};

const SCHEMA: &str = "register_waterlock/1";
const DEFAULT_TTL: i64 = 3 * 60 * 60;
const DEFAULT_MAX_AGE: i64 = 24 * 60 * 60;
const PROBE_SQL: &str = "SELECT MAX(CAST(SUBSTR(claim_id, 7) AS INTEGER)) AS m FROM claim WHERE claim_id LIKE 'CL-RM-%'";

#[derive(Parser)]
#[command(name = "dbtool-lock", version, about = "register 跨会话水位锁（Rust）")]
struct Cli {
    #[arg(long, global = true)]
    base: Option<PathBuf>,
    #[command(subcommand)]
    cmd: Cmd,
}

#[derive(Subcommand)]
enum Cmd {
    Probe {
        #[arg(long)]
        db: String,
        #[arg(long)]
        tag: Option<String>,
        #[arg(long)]
        db_path: Option<PathBuf>,
    },
    Acquire {
        #[arg(long)]
        db: String,
        #[arg(long)]
        tag: String,
        #[arg(long, default_value = "db")]
        scope: String,
        #[arg(long)]
        session: Option<String>,
        #[arg(long)]
        db_path: Option<PathBuf>,
        #[arg(long)]
        count: Option<i64>,
        #[arg(long, default_value_t = DEFAULT_TTL)]
        ttl: i64,
        #[arg(long)]
        force: bool,
        #[arg(long)]
        force_reason: Option<String>,
        #[arg(long)]
        max_claim_id: Option<i64>,
        #[arg(long)]
        dry_run: bool,
    },
    Release {
        #[arg(long)]
        db: String,
        #[arg(long)]
        tag: String,
        #[arg(long, default_value = "db")]
        scope: String,
        #[arg(long)]
        session: Option<String>,
        #[arg(long)]
        rows: Option<i64>,
        #[arg(long)]
        distinct: Option<i64>,
        #[arg(long)]
        force: bool,
    },
    Abort {
        #[arg(long)]
        db: String,
        #[arg(long)]
        tag: String,
        #[arg(long, default_value = "db")]
        scope: String,
        #[arg(long)]
        reason: Option<String>,
    },
    Show,
    Selftest,
}

fn now_iso() -> String {
    Local::now().to_rfc3339_opts(SecondsFormat::Secs, false)
}

fn hostname() -> String {
    std::env::var("COMPUTERNAME")
        .or_else(|_| std::env::var("HOSTNAME"))
        .unwrap_or_else(|_| "unknown".to_string())
}

fn default_session() -> String {
    format!("{}:{}", hostname(), std::process::id())
}

fn repo_root(explicit: Option<&Path>) -> Result<PathBuf> {
    if let Some(p) = explicit {
        if p.join("12-数据库备份").is_dir() {
            return Ok(p.to_path_buf());
        }
        bail!("--base 不是仓库根：{}", p.display());
    }
    let mut cur = std::env::current_dir()?;
    loop {
        if cur.join("04-现代研究文献").is_dir() && cur.join("12-数据库备份").is_dir() {
            return Ok(cur);
        }
        if !cur.pop() {
            break;
        }
    }
    bail!("无法定位仓库根（未找到 04-现代研究文献 与 12-数据库备份）")
}

fn lock_dir(base: &Path) -> Result<PathBuf> {
    let d = base.join("12-数据库备份/waterlock");
    fs::create_dir_all(&d)?;
    Ok(d)
}

fn safe_tag(tag: &str) -> String {
    let mut out = String::new();
    for ch in tag.chars() {
        if ch.is_alphanumeric() {
            out.push(ch);
        } else {
            out.push('_');
        }
    }
    let s = out.trim_matches('_').to_string();
    let s: String = s.chars().take(64).collect();
    if s.is_empty() {
        "untagged".to_string()
    } else {
        s
    }
}

fn lock_path(base: &Path, db: &str, tag: &str, scope: &str) -> Result<PathBuf> {
    let name = if scope == "tag" {
        format!("register__{}__{}.lock", safe_tag(db), safe_tag(tag))
    } else {
        format!("register__{}__GLOBAL.lock", safe_tag(db))
    };
    Ok(lock_dir(base)?.join(name))
}

fn read_json(path: &Path) -> Result<Value> {
    let text = fs::read_to_string(path)?;
    Ok(serde_json::from_str(&text)?)
}

fn atomic_write(path: &Path, value: &Value) -> Result<()> {
    let parent = path.parent().unwrap_or(Path::new("."));
    let nanos = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let tmp = parent.join(format!(".wl_tmp_{}_{}", std::process::id(), nanos));
    fs::write(&tmp, serde_json::to_string_pretty(value)? + "\n")?;
    fs::rename(&tmp, path).with_context(|| format!("原子替换失败：{}", path.display()))?;
    Ok(())
}

fn parse_ts(s: &str) -> Option<DateTime<chrono::FixedOffset>> {
    DateTime::parse_from_rfc3339(s).ok()
}

fn age_seconds(payload: &Value) -> i64 {
    let acquired = payload
        .get("acquired_at")
        .and_then(Value::as_str)
        .and_then(parse_ts);
    match acquired {
        Some(t) => (Local::now().with_timezone(&t.offset().clone()) - t).num_seconds(),
        None => 0,
    }
}

fn ttl(payload: &Value) -> i64 {
    payload
        .get("ttl_seconds")
        .and_then(Value::as_i64)
        .unwrap_or(DEFAULT_TTL)
}

fn verdict(payload: &Value) -> &'static str {
    let age = age_seconds(payload);
    if age < ttl(payload) {
        "alive"
    } else if age < DEFAULT_MAX_AGE {
        "stale"
    } else {
        "expired"
    }
}

fn quote_literal(text: &str) -> String {
    format!("'{}'", text.replace('\'', "''"))
}

fn run_duckdb_json(sql: &str) -> Result<Value> {
    let mut child = Command::new(exe_resolve::resolve("duckdb"))
        .arg("-json")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .context("无法执行 duckdb")?;
    if let Some(mut stdin) = child.stdin.take() {
        stdin.write_all(sql.as_bytes())?;
    }
    let out = child.wait_with_output()?;
    if !out.status.success() {
        bail!(
            "duckdb 查询失败：{}",
            String::from_utf8_lossy(&out.stderr).trim()
        );
    }
    let text = String::from_utf8_lossy(&out.stdout);
    if text.trim().is_empty() {
        return Ok(Value::Null);
    }
    Ok(serde_json::from_str(text.trim())?)
}

fn resolve_db(base: &Path, db: &str, db_path: Option<&Path>) -> Result<PathBuf> {
    if let Some(p) = db_path {
        if p.is_file() {
            return Ok(p.to_path_buf());
        }
        bail!("库文件不存在：{}", p.display());
    }
    let p = PathBuf::from(db);
    if p.is_file() {
        return Ok(p);
    }
    let rel = match db {
        "historical_claims" => "04-现代研究文献/historical_claims.duckdb",
        _ => bail!("未知库 {db}；请显式传 --db-path"),
    };
    let p = base.join(rel);
    if p.is_file() {
        Ok(p)
    } else {
        bail!("库文件不存在：{}", p.display());
    }
}

fn probe_max(base: &Path, db: &str, db_path: Option<&Path>) -> Result<Option<i64>> {
    let db_file = resolve_db(base, db, db_path)?;
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\n{};\n",
        quote_literal(&db_file.to_string_lossy().replace('\\', "/")),
        PROBE_SQL
    );
    let v = run_duckdb_json(&sql)?;
    Ok(v.as_array()
        .and_then(|a| a.first())
        .and_then(|r| r.get("m"))
        .and_then(Value::as_i64))
}

fn cmd_probe(base: &Path, db: &str, tag: Option<&str>, db_path: Option<&Path>) -> Result<i32> {
    let db_file = resolve_db(base, db, db_path)?;
    let m = probe_max(base, db, db_path)?;
    println!(
        "{}",
        serde_json::to_string_pretty(&json!({
            "db": db,
            "db_file": db_file.to_string_lossy(),
            "tag": tag,
            "max_claim_id": m,
            "sql": PROBE_SQL,
            "next_available": m.map(|x| x + 1),
        }))?
    );
    Ok(if m.is_some() { 0 } else { 2 })
}

struct AcquireArgs<'a> {
    db: &'a str,
    tag: &'a str,
    scope: &'a str,
    session: Option<&'a str>,
    db_path: Option<&'a Path>,
    count: Option<i64>,
    ttl: i64,
    force: bool,
    force_reason: Option<&'a str>,
    max_claim_id: Option<i64>,
    dry_run: bool,
}

fn cmd_acquire(base: &Path, args: AcquireArgs<'_>) -> Result<i32> {
    let AcquireArgs {
        db,
        tag,
        scope,
        session,
        db_path,
        count,
        ttl,
        force,
        force_reason,
        max_claim_id,
        dry_run,
    } = args;
    let Some(count) = count.filter(|c| *c > 0) else {
        eprintln!("[exit 2] --count 必填且 >0（锁须知道本批要占多少个号）");
        return Ok(2);
    };
    let lp = lock_path(base, db, tag, scope)?;
    let mut existing = false;
    if lp.exists() {
        let other = read_json(&lp)?;
        let v = verdict(&other);
        if v == "alive" {
            println!(
                "{}",
                serde_json::to_string_pretty(&json!({
                    "ok": false, "verdict": v, "held_by": other.get("session"),
                    "db": other.get("db"), "tag": other.get("tag"),
                    "min_claim_id": other.get("min_claim_id"),
                    "max_claim_id": other.get("max_claim_id"),
                    "age_seconds": age_seconds(&other), "lock_file": lp.to_string_lossy(),
                }))?
            );
            return Ok(1);
        }
        if !force {
            println!(
                "{}",
                serde_json::to_string_pretty(&json!({
                    "ok": false, "verdict": v, "held_by": other.get("session"),
                    "db": other.get("db"), "tag": other.get("tag"),
                    "age_seconds": age_seconds(&other), "lock_file": lp.to_string_lossy(),
                    "hint": "疑似遗留锁；确认可接管后再带 --force 重跑（不会删他会话在跑的锁）",
                }))?
            );
            return Ok(1);
        }
        existing = true;
    }

    let db_file = resolve_db(base, db, db_path)?;
    let live_max = max_claim_id.or(probe_max(base, db, db_path)?);
    let session = session.map(str::to_string).unwrap_or_else(default_session);
    let mut payload = json!({
        "schema": SCHEMA,
        "db": db,
        "tag": tag,
        "session": session,
        "host": hostname(),
        "pid": std::process::id(),
        "ttl_seconds": ttl,
        "claim_count": count,
        "db_file": db_file.to_string_lossy(),
        "live_max": live_max,
        "probe_sql": PROBE_SQL,
        "acquired_at": now_iso(),
    });
    if let Some(m) = live_max {
        payload["min_claim_id"] = json!(m + 1);
        payload["max_claim_id"] = json!(m + count);
    } else {
        payload["min_claim_id"] = Value::Null;
        payload["max_claim_id"] = Value::Null;
        payload["note"] = json!("水位未能实测；互斥成立，号段须调用方另行确定");
    }
    if existing {
        payload["taken_over_at"] = json!(now_iso());
        payload["taken_over_by"] = json!(format!("{}:{}", hostname(), std::process::id()));
        payload["takeover_reason"] = json!(force_reason.unwrap_or("force"));
    }

    if live_max.is_none() {
        if !existing {
            let mut f = OpenOptions::new().write(true).create_new(true).open(&lp)?;
            f.write_all((serde_json::to_string_pretty(&payload)? + "\n").as_bytes())?;
        } else {
            atomic_write(&lp, &payload)?;
        }
        println!(
            "{}",
            serde_json::to_string_pretty(&json!({
                "ok": false, "verdict": "alive", "db": db, "tag": tag,
                "lock_file": lp.to_string_lossy(),
                "error": "水位实测失败：请显式传 --max-claim-id 后重取锁",
            }))?
        );
        let _ = fs::remove_file(&lp);
        return Ok(2);
    }
    if dry_run {
        payload["dry_run"] = json!(true);
    }
    if existing {
        atomic_write(&lp, &payload)?;
    } else {
        match OpenOptions::new().write(true).create_new(true).open(&lp) {
            Ok(mut f) => {
                f.write_all((serde_json::to_string_pretty(&payload)? + "\n").as_bytes())?
            }
            Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => {
                println!(
                    "{}",
                    serde_json::to_string_pretty(&json!({
                        "ok": false, "verdict": "alive", "lock_file": lp.to_string_lossy(),
                        "error": "并发取锁：锁文件已被创建",
                    }))?
                );
                return Ok(1);
            }
            Err(e) => return Err(e.into()),
        }
    }
    println!(
        "{}",
        serde_json::to_string_pretty(&json!({
            "ok": true,
            "dry_run": dry_run,
            "verdict": "alive",
            "db": db,
            "tag": tag,
            "live_max": live_max,
            "min_claim_id": payload.get("min_claim_id"),
            "max_claim_id": payload.get("max_claim_id"),
            "claim_count": count,
            "lock_file": lp.to_string_lossy(),
            "warning": "claim_id 无主键约束：写后须独立断言 rows == distinct == claim_count",
        }))?
    );
    Ok(0)
}

struct ReleaseArgs<'a> {
    db: &'a str,
    tag: &'a str,
    scope: &'a str,
    session: Option<&'a str>,
    rows: Option<i64>,
    distinct: Option<i64>,
    force: bool,
}

fn cmd_release(base: &Path, args: ReleaseArgs<'_>) -> Result<i32> {
    let ReleaseArgs {
        db,
        tag,
        scope,
        session,
        rows,
        distinct,
        force,
    } = args;
    let lp = lock_path(base, db, tag, scope)?;
    if !lp.exists() {
        println!(
            "{}",
            serde_json::to_string_pretty(&json!({
                "ok": false,
                "error": format!("锁文件不存在：{}", lp.display()),
                "hint": "无锁释放＝本批从未取过水位锁",
            }))?
        );
        return Ok(1);
    }
    let mut payload = read_json(&lp)?;
    let session = session.map(str::to_string).unwrap_or_else(default_session);
    if payload.get("session").and_then(Value::as_str) != Some(session.as_str()) && !force {
        println!(
            "{}",
            serde_json::to_string_pretty(&json!({
                "ok": false, "verdict": "not_owner",
                "held_by": payload.get("session"), "lock_file": lp.to_string_lossy(),
                "hint": "非本会话锁；确认后再带 --force",
            }))?
        );
        return Ok(1);
    }
    if let Some(expected) = payload.get("claim_count").and_then(Value::as_i64) {
        let (Some(r), Some(d)) = (rows, distinct) else {
            eprintln!("[exit 1] 释放水位锁须给出 --rows 与 --distinct");
            return Ok(1);
        };
        if r != expected {
            eprintln!("[exit 1] rows {r} != 预期 {expected}，拒放锁");
            return Ok(1);
        }
        if d != r {
            eprintln!("[exit 1] distinct {d} != rows {r}⇒claim_id 撞号，拒放锁");
            return Ok(1);
        }
        payload["committed_rows"] = json!(r);
        payload["committed_distinct"] = json!(d);
    }
    payload["released_at"] = json!(now_iso());
    payload["reason"] = json!("released");
    atomic_write(&lp, &payload)?;
    fs::remove_file(&lp)?;
    println!(
        "{}",
        serde_json::to_string_pretty(&json!({
            "ok": true, "db": db, "tag": tag, "rows": rows, "distinct": distinct,
            "min_claim_id": payload.get("min_claim_id"),
            "max_claim_id": payload.get("max_claim_id"),
        }))?
    );
    Ok(0)
}

fn cmd_abort(base: &Path, db: &str, tag: &str, scope: &str, reason: Option<&str>) -> Result<i32> {
    let lp = lock_path(base, db, tag, scope)?;
    if !lp.exists() {
        return Ok(0);
    }
    let mut payload = read_json(&lp)?;
    payload["aborted_at"] = json!(now_iso());
    payload["abort_reason"] = json!(reason.unwrap_or("aborted by session"));
    atomic_write(&lp, &payload)?;
    let _ = fs::remove_file(&lp);
    println!(
        "{}",
        serde_json::to_string_pretty(&json!({"ok": true, "aborted": true, "db": db, "tag": tag}))?
    );
    Ok(0)
}

fn cmd_show(base: &Path) -> Result<i32> {
    let dir = lock_dir(base)?;
    let mut rows = Vec::new();
    if let Ok(rd) = fs::read_dir(dir) {
        for entry in rd.flatten() {
            let path = entry.path();
            if path.extension().and_then(|s| s.to_str()) != Some("lock") {
                continue;
            }
            let Ok(payload) = read_json(&path) else {
                continue;
            };
            rows.push(json!({
                "db": payload.get("db"),
                "tag": payload.get("tag"),
                "verdict": verdict(&payload),
                "session": payload.get("session"),
                "host": payload.get("host"),
                "pid": payload.get("pid"),
                "age_seconds": age_seconds(&payload),
                "acquired_at": payload.get("acquired_at"),
                "min_claim_id": payload.get("min_claim_id"),
                "max_claim_id": payload.get("max_claim_id"),
                "claim_count": payload.get("claim_count"),
                "committed_rows": payload.get("committed_rows"),
                "dry_run": payload.get("dry_run").and_then(Value::as_bool).unwrap_or(false),
                "lock_file": path.to_string_lossy(),
            }));
        }
    }
    println!("{}", serde_json::to_string_pretty(&rows)?);
    Ok(0)
}

fn cmd_selftest() -> Result<i32> {
    // 唯一临时目录并以 create_dir 原子占位：不预先删除可预测路径，避免符号链接/竞态。
    let base = std::env::temp_dir().join(format!(
        "wl_selftest_{}_{}",
        std::process::id(),
        std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0)
    ));
    fs::create_dir(&base)?;
    fs::create_dir_all(base.join("04-现代研究文献"))?;
    fs::create_dir_all(base.join("12-数据库备份"))?;
    let db = base.join("04-现代研究文献/historical_claims.duckdb");
    let sql = format!(
        "ATTACH {} AS m;\nUSE m;\nCREATE TABLE claim(claim_id VARCHAR);\n\
         INSERT INTO claim VALUES ('CL-RM-000001'),('CL-RM-000007');\n",
        quote_literal(&db.to_string_lossy().replace('\\', "/"))
    );
    run_duckdb_json(&sql)?;
    let ok = (|| -> Result<bool> {
        let c1 = cmd_acquire(
            &base,
            AcquireArgs {
                db: "historical_claims",
                tag: "selftest",
                scope: "db",
                session: Some("selftest-session"),
                db_path: Some(&db),
                count: Some(2),
                ttl: 3600,
                force: false,
                force_reason: None,
                max_claim_id: None,
                dry_run: false,
            },
        )?;
        if c1 != 0 {
            return Ok(false);
        }
        let lp = lock_path(&base, "historical_claims", "selftest", "db")?;
        let payload = read_json(&lp)?;
        if payload.get("min_claim_id").and_then(Value::as_i64) != Some(8)
            || payload.get("max_claim_id").and_then(Value::as_i64) != Some(9)
        {
            return Ok(false);
        }
        let c2 = cmd_acquire(
            &base,
            AcquireArgs {
                db: "historical_claims",
                tag: "selftest",
                scope: "db",
                session: Some("other-session"),
                db_path: Some(&db),
                count: Some(2),
                ttl: 3600,
                force: false,
                force_reason: None,
                max_claim_id: None,
                dry_run: false,
            },
        )?;
        if c2 != 1 {
            return Ok(false);
        }
        let c3 = cmd_release(
            &base,
            ReleaseArgs {
                db: "historical_claims",
                tag: "selftest",
                scope: "db",
                session: Some("selftest-session"),
                rows: Some(2),
                distinct: Some(2),
                force: false,
            },
        )?;
        Ok(c3 == 0 && !lp.exists())
    })();
    let _ = fs::remove_dir_all(&base);
    match ok {
        Ok(true) => {
            println!("[PASS] dbtool-lock selftest：acquire→冲突→release 全通过");
            Ok(0)
        }
        Ok(false) => {
            println!("[FAIL] dbtool-lock selftest：断言未命中");
            Ok(1)
        }
        Err(e) => {
            println!("[FAIL] dbtool-lock selftest：{e:#}");
            Ok(2)
        }
    }
}

fn run() -> Result<i32> {
    let cli = Cli::parse();
    let base = repo_root(cli.base.as_deref())?;
    match cli.cmd {
        Cmd::Probe { db, tag, db_path } => {
            cmd_probe(&base, &db, tag.as_deref(), db_path.as_deref())
        }
        Cmd::Acquire {
            db,
            tag,
            scope,
            session,
            db_path,
            count,
            ttl,
            force,
            force_reason,
            max_claim_id,
            dry_run,
        } => cmd_acquire(
            &base,
            AcquireArgs {
                db: &db,
                tag: &tag,
                scope: &scope,
                session: session.as_deref(),
                db_path: db_path.as_deref(),
                count,
                ttl,
                force,
                force_reason: force_reason.as_deref(),
                max_claim_id,
                dry_run,
            },
        ),
        Cmd::Release {
            db,
            tag,
            scope,
            session,
            rows,
            distinct,
            force,
        } => cmd_release(
            &base,
            ReleaseArgs {
                db: &db,
                tag: &tag,
                scope: &scope,
                session: session.as_deref(),
                rows,
                distinct,
                force,
            },
        ),
        Cmd::Abort {
            db,
            tag,
            scope,
            reason,
        } => cmd_abort(&base, &db, &tag, &scope, reason.as_deref()),
        Cmd::Show => cmd_show(&base),
        Cmd::Selftest => cmd_selftest(),
    }
}

fn main() {
    match run() {
        Ok(code) => std::process::exit(code),
        Err(e) => {
            eprintln!("[FAIL] {e:#}");
            std::process::exit(2);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn safe_tag_keeps_digits_and_letters() {
        assert_eq!(safe_tag("fhk_b081"), "fhk_b081");
        assert_eq!(safe_tag("fhk b081"), "fhk_b081");
        assert_eq!(safe_tag("批次-081"), "批次_081");
        assert_eq!(safe_tag("..."), "untagged");
    }

    #[test]
    fn lock_path_scope_db_is_global() {
        // 只构造路径、不做 IO：用构建目录下的确定路径即可，无需系统临时目录。
        let base = std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .join("target")
            .join("wl_lock_path_test");
        let p = lock_path(&base, "historical_claims", "b081", "db").unwrap();
        assert_eq!(
            p.file_name().and_then(|s| s.to_str()),
            Some("register__historical_claims__GLOBAL.lock")
        );
    }

    #[test]
    fn verdict_alive_and_expired() {
        let alive = json!({"acquired_at": now_iso(), "ttl_seconds": DEFAULT_TTL});
        assert_eq!(verdict(&alive), "alive");
        let old = json!({"acquired_at": "2000-01-01T00:00:00+08:00", "ttl_seconds": DEFAULT_TTL});
        assert_eq!(verdict(&old), "expired");
    }
}
