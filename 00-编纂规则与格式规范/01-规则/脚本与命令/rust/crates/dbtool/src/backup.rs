#![expect(clippy::print_stdout, reason = "CLI 工具正常输出")]
use anyhow::{Context, Result, bail};
use chrono::{Local, NaiveDateTime};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::fs::{self, OpenOptions};
use std::io::{BufRead, BufReader, Write};
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{SystemTime, UNIX_EPOCH};
use walkdir::WalkDir;

use crate::duck::{query_rows, quote_ident, quote_literal, run_sql_stdin};

pub(crate) const SCOPE: &[(&str, &str)] = &[
    ("changelog", r"01-项目管理\00-变更记录\changelog.duckdb"),
    ("sacred_sources", r"02-sacred源材料\sacred_sources.duckdb"),
    (
        "phoronix_news",
        r"03-原始史料库\01-代码仓库史料\01-数据库本体\phoronix_news.duckdb",
    ),
    (
        "资料数据库",
        r"03-原始史料库\01-代码仓库史料\01-数据库本体\资料数据库.duckdb",
    ),
    ("original_sources", r"03-原始史料库\original_sources.duckdb"),
    (
        "tuhs_wiki",
        r"03-原始史料库\16-TUHS-Wiki史料\tuhs_wiki.duckdb",
    ),
    (
        "login-zazhi",
        r"03-原始史料库\15-login杂志史料\login-zazhi.duckdb",
    ),
    ("research_notes", r"04-现代研究文献\research_notes.duckdb"),
    (
        "historical_claims",
        r"04-现代研究文献\historical_claims.duckdb",
    ),
    (
        "historical_claims_audit",
        r"04-现代研究文献\historical_claims_audit.duckdb",
    ),
    ("causal_graph", r"04-现代研究文献\causal_graph.duckdb"),
    (
        "references_fulltext",
        r"04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb",
    ),
    (
        "doubts_standalone",
        r"04-现代研究文献\06-存疑数据库\doubts_standalone.duckdb",
    ),
    ("fact_checks", r"07-事实核查记录\fact_checks.duckdb"),
    (
        "review_reports",
        r"08-核查报告与多轮复核\review_reports.duckdb",
    ),
    ("cross_indexes", r"10-交叉索引\cross_indexes.duckdb"),
    (
        "metadata_interfaces",
        r"11-元数据接口\metadata_interfaces.duckdb",
    ),
    (
        "freebsd",
        r"03-原始史料库\01-代码仓库史料\02-FreeBSD\db\duckdb\freebsd.duckdb",
    ),
    (
        "netbsd",
        r"03-原始史料库\01-代码仓库史料\03-NetBSD\db\duckdb\netbsd.duckdb",
    ),
    (
        "openbsd",
        r"03-原始史料库\01-代码仓库史料\04-OpenBSD\db\duckdb\openbsd.duckdb",
    ),
    (
        "dragonfly",
        r"03-原始史料库\01-代码仓库史料\05-DragonFlyBSD\db\duckdb\dragonfly.duckdb",
    ),
    (
        "openzfs",
        r"03-原始史料库\01-代码仓库史料\06-OpenZFS\db\duckdb\openzfs.duckdb",
    ),
    (
        "bsd-derivatives",
        r"03-原始史料库\01-代码仓库史料\07-BSD衍生项目\db\duckdb\bsd-derivatives.duckdb",
    ),
    (
        "cross_source_identity",
        r"03-原始史料库\01-代码仓库史料\08-跨项目对比\db\duckdb\cross_source_identity.duckdb",
    ),
    (
        "illumos-gate",
        r"03-原始史料库\01-代码仓库史料\08-跨项目对比\db\duckdb\illumos-gate.duckdb",
    ),
    (
        "openssh-apple",
        r"03-原始史料库\01-代码仓库史料\08-跨项目对比\db\duckdb\openssh-apple.duckdb",
    ),
    (
        "openssh",
        r"03-原始史料库\01-代码仓库史料\08-跨项目对比\db\duckdb\openssh.duckdb",
    ),
    (
        "darwin",
        r"03-原始史料库\01-代码仓库史料\09-Darwin\db\duckdb\darwin.duckdb",
    ),
    (
        "linux-kernel",
        r"03-原始史料库\01-代码仓库史料\10-LinuxKernel\db\duckdb\linux-kernel.duckdb",
    ),
    (
        "freebsd_mail_core",
        r"03-原始史料库\11-邮件列表史料\01-freebsd\freebsd_mail_core.duckdb",
    ),
    (
        "netbsd_mail_core",
        r"03-原始史料库\11-邮件列表史料\02-netbsd\netbsd_mail_core.duckdb",
    ),
];

const ALL_SKIP: &[&str] = &["historical_claims"];
const DAILY_SLOTS: &[i64] = &[1, 2, 3, 4, 7, 15];
const LIGHT_SLOT: &[&str] = &[
    "freebsd",
    "netbsd",
    "openbsd",
    "dragonfly",
    "openzfs",
    "bsd-derivatives",
    "cross_source_identity",
    "illumos-gate",
    "openssh-apple",
    "openssh",
    "darwin",
    "linux-kernel",
    "login-zazhi",
    "freebsd_mail_core",
    "netbsd_mail_core",
];

pub struct BackupArgs {
    pub all: bool,
    pub db: Option<String>,
    pub prune_only: bool,
    pub list: bool,
}

struct Policy {
    dense_minutes: i64,
    dense_window_hours: i64,
    daily_slots: &'static [i64],
}

fn policy(name: &str) -> Policy {
    Policy {
        dense_minutes: 30,
        dense_window_hours: if LIGHT_SLOT.contains(&name) { 0 } else { 24 },
        daily_slots: DAILY_SLOTS,
    }
}

pub(crate) fn backup_root(root: &Path) -> PathBuf {
    root.join("12-数据库备份")
}

fn rel_to_path(root: &Path, rel: &str) -> PathBuf {
    root.join(rel.replace('\\', "/"))
}

pub(crate) fn win_path(p: &Path) -> String {
    p.to_string_lossy().replace('\\', "/")
}

fn now_stamp() -> String {
    Local::now().format("%Y%m%d_%H%M%S").to_string()
}

/// 唯一临时目录：`<temp>/<prefix>_<pid>_<nanos>_<seq>`，并**原子创建**后才返回。
///
/// 只靠 PID＋纳秒不够：`--all` 以多线程并行备份时，同一时钟刻度内多个工作线程会算出同名，
/// 两个库导进同一目录即报 `schema_meta.parquet: 文件存在`，随后 tar 因目录被另一线程删除而
/// `could not chdir`（2026-12-15 定位的反复失败根因）。此处加进程内原子序号，并以
/// `create_dir` 的 `AlreadyExists` 作为唯一性判据，撞名则重试。
pub(crate) fn tmp_dir(prefix: &str) -> PathBuf {
    use std::sync::atomic::{AtomicU64, Ordering};
    static SEQ: AtomicU64 = AtomicU64::new(0);
    let base = std::env::temp_dir();
    let pid = std::process::id();
    loop {
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map_or(0, |d| d.as_nanos());
        let seq = SEQ.fetch_add(1, Ordering::Relaxed);
        let p = base.join(format!("{prefix}_{pid}_{nanos}_{seq}"));
        match fs::create_dir(&p) {
            Ok(()) => return p,
            Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => continue,
            // 其它错误（如权限）：交回调用方的 create_dir_all 报出，保持原有错误面。
            Err(_) => return p,
        }
    }
}

pub(crate) fn sha256_of(path: &Path) -> Result<String> {
    use std::io::Read;
    let mut f = fs::File::open(path)?;
    let mut h = Sha256::new();
    let mut buf = vec![0u8; 1 << 20];
    loop {
        let n = f.read(&mut buf)?;
        if n == 0 {
            break;
        }
        h.update(&buf[..n]);
    }
    Ok(crate::hashhex::hex(h.finalize().as_ref()))
}

fn parquet_files(dir: &Path) -> Vec<PathBuf> {
    WalkDir::new(dir)
        .into_iter()
        .filter_map(std::result::Result::ok)
        .filter(|e| e.file_type().is_file())
        .map(walkdir::DirEntry::into_path)
        .filter(|p| p.extension().and_then(|s| s.to_str()) == Some("parquet"))
        .collect()
}

fn parse_json_n(text: &str) -> i64 {
    let v: Value = serde_json::from_str(text.trim()).unwrap_or(Value::Null);
    v.as_array()
        .and_then(|a| a.first())
        .and_then(|r| r.get("n"))
        .and_then(Value::as_i64)
        .unwrap_or(0)
}

pub(crate) fn table_count(db: &Path) -> Result<i64> {
    let sql = format!(
        "ATTACH {} AS src (READ_ONLY);\nUSE src;\nSELECT count(*) AS n FROM information_schema.tables \
         WHERE table_schema='main' AND table_type='BASE TABLE';\n",
        quote_literal(&win_path(db))
    );
    Ok(parse_json_n(&run_sql_stdin(&sql, true)?))
}

fn run_checked(cmd: &mut Command, what: &str) -> Result<()> {
    let out = cmd.output().with_context(|| format!("无法执行 {what}"))?;
    if !out.status.success() {
        bail!(
            "{} 失败：{}",
            what,
            String::from_utf8_lossy(&out.stderr).trim()
        );
    }
    Ok(())
}

pub(crate) fn export_db(db: &Path, out_dir: &Path) -> Result<()> {
    fs::create_dir_all(out_dir)?;
    let sql = format!(
        "ATTACH {} AS src (READ_ONLY);\nUSE src;\nEXPORT DATABASE {} (FORMAT PARQUET);\n",
        quote_literal(&win_path(db)),
        quote_literal(&win_path(out_dir))
    );
    match run_sql_stdin(&sql, false) {
        Ok(_) => {
            make_load_relocatable(out_dir)?;
            Ok(())
        }
        Err(e) => {
            let msg = format!("{e:#}");
            if msg.contains("self-referencing foreign key") {
                // DuckDB 不支持导出自引用外键：回退为逐表 parquet 逻辑导出（不含 FK/CHECK）
                export_db_logical(db, out_dir).with_context(|| {
                    format!("EXPORT DATABASE 失败（自引用 FK），逻辑回退亦失败：{msg}")
                })
            } else {
                Err(e)
            }
        }
    }
}

/// 自引用外键库（如 `historical_claims.claim.parent_claim_id）的逻辑回退导出`：
/// 逐表 `COPY … TO parquet` ＋ 由 `DESCRIBE` 生成 schema.sql／load.sql（保留列类型、NOT NULL、主键，不含 FK/CHECK）。
fn export_db_logical(db: &Path, out_dir: &Path) -> Result<()> {
    fs::create_dir_all(out_dir)?;
    for entry in fs::read_dir(out_dir)? {
        let p = entry?.path();
        if p.is_file() {
            fs::remove_file(&p)?;
        }
    }
    let rows = query_rows(
        db,
        "SELECT table_name FROM duckdb_tables() WHERE schema_name = 'main' ORDER BY 1;",
    )?;
    let mut schema = String::from(
        "-- logical export（自引用 FK 回退）：schema 保留列类型／NOT NULL／主键，不含 FK 与 CHECK；恢复后应重跑 migrations 重建。\n",
    );
    let mut load = String::new();
    let mut copy_sql = format!(
        "ATTACH {} AS src (READ_ONLY);\nUSE src;\n",
        quote_literal(&win_path(db))
    );
    for row in &rows {
        let table = row
            .get("table_name")
            .and_then(Value::as_str)
            .context("duckdb_tables 缺 table_name")?;
        let cols = query_rows(db, &format!("DESCRIBE {};", quote_ident(table)))?;
        let mut defs: Vec<String> = Vec::new();
        let mut pk: Vec<String> = Vec::new();
        for c in &cols {
            let name = c.get("column_name").and_then(Value::as_str).unwrap_or("");
            let ty = c.get("column_type").and_then(Value::as_str).unwrap_or("");
            let nullable = c.get("null").and_then(Value::as_str).unwrap_or("YES");
            let key = c.get("key").and_then(Value::as_str).unwrap_or("");
            let mut d = format!("{} {}", quote_ident(name), ty);
            if nullable == "NO" {
                d.push_str(" NOT NULL");
            }
            defs.push(d);
            if key == "PRI" {
                pk.push(quote_ident(name));
            }
        }
        if !pk.is_empty() {
            defs.push(format!("PRIMARY KEY ({})", pk.join(", ")));
        }
        schema.push_str(&format!(
            "CREATE TABLE {} (\n  {}\n);\n",
            quote_ident(table),
            defs.join(",\n  ")
        ));
        load.push_str(&format!(
            "COPY {} FROM '{}.parquet' (FORMAT PARQUET);\n",
            quote_ident(table),
            table
        ));
        let out = out_dir.join(format!("{table}.parquet"));
        copy_sql.push_str(&format!(
            "COPY (SELECT * FROM {}) TO {} (FORMAT PARQUET);\n",
            quote_ident(table),
            quote_literal(&win_path(&out))
        ));
    }
    run_sql_stdin(&copy_sql, false).with_context(|| "逻辑导出 COPY 失败")?;
    fs::write(out_dir.join("schema.sql"), schema)?;
    fs::write(out_dir.join("load.sql"), load)?;
    fs::write(
        out_dir.join("NOTE-export-mode.txt"),
        "logical-fallback: schema.sql 不含 FK/CHECK（DuckDB EXPORT DATABASE 不支持自引用外键）；恢复后应重跑 migrations 重建约束。\n",
    )?;
    Ok(())
}

/// `EXPORT DATABASE` writes absolute parquet paths into `load.sql`. Rewrite them
/// to basenames so an extracted archive can be restored in place.
fn make_load_relocatable(out_dir: &Path) -> Result<()> {
    let path = out_dir.join("load.sql");
    let text =
        fs::read_to_string(&path).with_context(|| format!("读取失败：{}", path.display()))?;
    let mut out = String::with_capacity(text.len());
    for line in text.lines() {
        let rewritten = match line.find(" FROM '") {
            Some(start) => match line[start + 7..].find('\'') {
                Some(off) => {
                    let end = start + 7 + off;
                    let raw = &line[start + 7..end];
                    let base = Path::new(raw)
                        .file_name()
                        .and_then(|s| s.to_str())
                        .unwrap_or(raw);
                    format!("{} FROM '{}'{}", &line[..start], base, &line[end + 1..])
                }
                None => line.to_string(),
            },
            None => line.to_string(),
        };
        out.push_str(&rewritten);
        out.push('\n');
    }
    fs::write(&path, out).with_context(|| format!("写入失败：{}", path.display()))?;
    Ok(())
}

/// 以归档文件所在目录为 cwd、只传文件名给 `-f`：Git Bash 的 GNU tar 会把含盘符冒号的
/// 绝对路径当作远程主机（`Cannot connect to D:`，TD-034）。
fn tar_cmd(gz_path: &Path, flag: &str) -> Result<Command> {
    let parent = gz_path
        .parent()
        .ok_or_else(|| anyhow::anyhow!("归档路径无父目录：{}", gz_path.display()))?;
    let name = gz_path
        .file_name()
        .ok_or_else(|| anyhow::anyhow!("归档路径无文件名：{}", gz_path.display()))?;
    let mut cmd = Command::new(exe_resolve::resolve("tar"));
    cmd.current_dir(parent).arg(flag).arg(name);
    Ok(cmd)
}

fn make_archive(out_dir: &Path, gz_path: &Path) -> Result<()> {
    if gz_path.exists() {
        bail!("目标归档已存在：{}", gz_path.display());
    }
    let mut cmd = tar_cmd(gz_path, "-czf")?;
    cmd.arg("-C").arg(out_dir).arg(".");
    run_checked(&mut cmd, "tar -czf")
}

/// 归档成员名校验：只允许平铺的普通文件名（可带 `./` 前缀）。
/// 拒绝绝对路径、盘符、`..`、反斜杠与子目录，防被替换的归档把文件写到解包目录之外。
fn validate_archive_members(members: &[String]) -> Result<()> {
    for m in members {
        let rel = m.strip_prefix("./").unwrap_or(m);
        if rel.is_empty() || rel.ends_with('/') {
            continue; // 目录项
        }
        if rel.contains('\\') || rel.contains(':') || rel.contains("..") {
            bail!("归档成员路径非法：{m}");
        }
        if Path::new(rel).components().count() != 1 {
            bail!("归档成员含子目录：{m}");
        }
    }
    Ok(())
}

fn archive_members(gz_path: &Path) -> Result<Vec<String>> {
    let out = tar_cmd(gz_path, "-tzf")?
        .output()
        .context("无法执行 tar -tzf")?;
    if !out.status.success() {
        bail!(
            "tar -tzf 失败：{}",
            String::from_utf8_lossy(&out.stderr).trim()
        );
    }
    Ok(String::from_utf8_lossy(&out.stdout)
        .lines()
        .map(str::to_string)
        .collect())
}

fn verify_archive(gz_path: &Path, expect_tables: i64) -> (bool, String) {
    let dir = tmp_dir("duckdb_archchk");
    let result = (|| -> Result<(bool, String)> {
        fs::create_dir_all(&dir)?;
        validate_archive_members(&archive_members(gz_path)?)?;
        let mut cmd = tar_cmd(gz_path, "-xzf")?;
        cmd.arg("-C").arg(&dir);
        run_checked(&mut cmd, "tar -xzf")?;
        let pq = parquet_files(&dir);
        if (pq.len() as i64) < expect_tables {
            return Ok((
                false,
                format!("archive_incomplete: {}/{} tables", pq.len(), expect_tables),
            ));
        }
        if pq.is_empty() {
            return Ok((false, "archive_incomplete: 0 tables".to_string()));
        }
        let parts: Vec<String> = pq
            .iter()
            .map(|p| {
                format!(
                    "(SELECT count(*) FROM read_parquet({}))",
                    quote_literal(&win_path(p))
                )
            })
            .collect();
        let sql = format!("SELECT {} AS n;\n", parts.join(" + "));
        let text = run_sql_stdin(&sql, true)?;
        let total = parse_json_n(&text);
        Ok((
            true,
            format!("verified: {} tables / {} rows", pq.len(), total),
        ))
    })();
    let _ = fs::remove_dir_all(&dir);
    match result {
        Ok(v) => v,
        Err(e) => (
            false,
            format!(
                "archive_open_failed: {}",
                format!("{e:#}").chars().take(80).collect::<String>()
            ),
        ),
    }
}

fn desktop_log_path() -> Option<PathBuf> {
    let home = std::env::var_os("USERPROFILE").map(PathBuf::from)?;
    for cand in [home.join("Desktop"), home.join("OneDrive").join("Desktop")] {
        if cand.is_dir() {
            return Some(cand.join("数据库备份.txt"));
        }
    }
    Some(home.join("Desktop").join("数据库备份.txt"))
}

pub(crate) fn record_run_log(ok: bool, text: &str) {
    let Some(p) = desktop_log_path() else {
        return;
    };
    let now = Local::now();
    let cutoff = now.naive_local() - chrono::Duration::days(15);
    let mut kept: Vec<String> = Vec::new();
    if let Ok(f) = fs::File::open(&p) {
        for line in BufReader::new(f).lines().map_while(Result::ok) {
            let line = line.trim().to_string();
            if line.is_empty() {
                continue;
            }
            let head: String = line.chars().take(19).collect();
            match NaiveDateTime::parse_from_str(&head, "%Y-%m-%d %H:%M:%S") {
                Ok(t) if t >= cutoff => kept.push(line),
                Ok(_) => {}
                Err(_) => kept.push(line),
            }
        }
    }
    kept.push(format!(
        "{} | {} | {}",
        now.format("%Y-%m-%d %H:%M:%S"),
        if ok { "成功" } else { "失败" },
        text
    ));
    if let Some(parent) = p.parent() {
        let _ = fs::create_dir_all(parent);
    }
    if let Ok(mut f) = fs::File::create(&p) {
        let _ = f.write_all((kept.join("\n") + "\n").as_bytes());
    }
}

fn write_manifest(db_dir: &Path, log_path: &Path, manifest: &Value, stamp: &str) -> Result<()> {
    let path = db_dir.join(format!("{stamp}.json"));
    fs::write(&path, serde_json::to_string_pretty(manifest)? + "\n")?;
    let mut f = OpenOptions::new()
        .create(true)
        .append(true)
        .open(log_path)?;
    let mut row = manifest.clone();
    if let Some(obj) = row.as_object_mut() {
        obj.insert("op".to_string(), Value::String("backup".to_string()));
    }
    f.write_all((serde_json::to_string(&row)? + "\n").as_bytes())?;
    Ok(())
}

fn backup_one(root: &Path, name: &str, rel: &str, log_path: &Path) -> Result<Option<Value>> {
    let src = rel_to_path(root, rel);
    if !src.exists() {
        println!("[跳过] 源不存在: {name}");
        return Ok(None);
    }
    let db_dir = backup_root(root).join(name);
    fs::create_dir_all(&db_dir)?;
    let stamp = now_stamp();
    let tmp = tmp_dir("duckdb_bak");
    fs::create_dir_all(&tmp)?;
    let gz = db_dir.join(format!("{stamp}.duckdb.gz"));
    let src_size = fs::metadata(&src).map_or(0, |m| m.len());
    let sha = sha256_of(&src).unwrap_or_default();

    let outcome = (|| -> Result<Value> {
        let tables = table_count(&src)?;
        export_db(&src, &tmp)?;
        let export_mode = if tmp.join("NOTE-export-mode.txt").exists() {
            "logical-fallback"
        } else {
            "native"
        };
        let exported = parquet_files(&tmp).len() as i64;
        let mut integrity = if exported < tables {
            format!("export_incomplete: {exported}/{tables} tables")
        } else {
            "ok".to_string()
        };
        make_archive(&tmp, &gz)?;
        let (ok, detail) = verify_archive(&gz, tables);
        if !ok {
            integrity = detail.clone();
        }
        println!(
            "[备份] {} -> {}.duckdb.gz ({:.1}MB -> gz {:.1}MB, integrity={})",
            name,
            stamp,
            src_size as f64 / 1048576.0,
            fs::metadata(&gz).map_or(0, |m| m.len()) as f64 / 1048576.0,
            integrity
        );
        Ok(json!({
            "db_name": name,
            "source_path": rel,
            "backup_file": format!("{stamp}.duckdb.gz"),
            "timestamp": stamp,
            "size_bytes": src_size,
            "compressed_size_bytes": fs::metadata(&gz).map_or(0, |m| m.len()),
            "table_count": tables,
            "sha256": sha,
            "archive_format": "parquet-tar-gz",
            "export_mode": export_mode,
            "integrity": integrity,
            "archive_verified": ok,
            "archive_detail": detail,
        }))
    })();

    let manifest = match outcome {
        Ok(v) => v,
        Err(e) => {
            let integrity = format!(
                "export_failed: {}",
                format!("{e:#}").chars().take(400).collect::<String>()
            );
            println!("[备份] {name} 失败：{integrity}");
            json!({
                "db_name": name,
                "source_path": rel,
                "backup_file": Value::Null,
                "timestamp": stamp,
                "size_bytes": src_size,
                "compressed_size_bytes": 0,
                "sha256": sha,
                "integrity": integrity,
            })
        }
    };
    write_manifest(&db_dir, log_path, &manifest, &stamp)?;
    let _ = fs::remove_dir_all(&tmp);
    Ok(Some(manifest))
}

fn parse_stamp(fname: &str) -> Option<NaiveDateTime> {
    let mut base = fname;
    for suffix in [".duckdb.gz", ".duckdb", ".db.gz", ".db"] {
        if let Some(rest) = base.strip_suffix(suffix) {
            base = rest;
            break;
        }
    }
    NaiveDateTime::parse_from_str(base, "%Y%m%d_%H%M%S").ok()
}

fn stamps(name: &str, root: &Path) -> Vec<(NaiveDateTime, String)> {
    let dir = backup_root(root).join(name);
    let mut out = Vec::new();
    if let Ok(rd) = fs::read_dir(&dir) {
        for e in rd.flatten() {
            let Some(f) = e.file_name().to_str().map(str::to_string) else {
                continue;
            };
            if let Some(ts) = parse_stamp(&f) {
                out.push((ts, f));
            }
        }
    }
    out.sort_by_key(|(ts, _)| std::cmp::Reverse(*ts));
    out
}

fn prune_one(root: &Path, name: &str, now: NaiveDateTime) -> (Vec<String>, Vec<String>) {
    let stamped = stamps(name, root);
    let mut keep: Vec<String> = Vec::new();
    if let Some((_, latest)) = stamped.first() {
        let p = policy(name);
        let window_start = now - chrono::Duration::hours(p.dense_window_hours);
        let mut buckets: std::collections::HashMap<i64, &String> = std::collections::HashMap::new();
        for (ts, f) in &stamped {
            if *ts >= window_start {
                let age = (now - *ts).num_seconds();
                let key = age / (p.dense_minutes * 60);
                buckets.entry(key).or_insert(f);
            }
        }
        keep.extend(buckets.values().map(|s| (*s).clone()));
        for days in p.daily_slots {
            for (ts, f) in &stamped {
                if keep.contains(f) {
                    continue;
                }
                if (now - *ts).num_seconds() >= days * 86400 {
                    keep.push(f.clone());
                    break;
                }
            }
        }
        if !keep.contains(latest) {
            keep.push(latest.clone());
        }
    }
    let removed = stamped
        .iter()
        .map(|(_, f)| f.clone())
        .filter(|f| !keep.contains(f))
        .collect();
    (keep, removed)
}

fn prune_execute(root: &Path, name: &str, removed: &[String]) {
    let dir = backup_root(root).join(name);
    for f in removed {
        let mut base = f.as_str();
        for suffix in [".duckdb.gz", ".db.gz", ".duckdb", ".db"] {
            if let Some(rest) = f.strip_suffix(suffix) {
                base = rest;
                break;
            }
        }
        for target in [f.clone(), format!("{base}.json")] {
            let _ = fs::remove_file(dir.join(target));
        }
    }
    if !removed.is_empty() {
        println!("[轮换] {name} 清理 {} 份", removed.len());
    }
}

pub(crate) fn scope_rel(name: &str) -> Option<&'static str> {
    SCOPE.iter().find(|(n, _)| *n == name).map(|(_, r)| *r)
}

fn cmd_list(root: &Path) {
    let now = Local::now().naive_local();
    let mut total = 0u64;
    for (name, _) in SCOPE {
        let dir = backup_root(root).join(name);
        let files: Vec<_> = stamps(name, root);
        let size: u64 = files
            .iter()
            .filter_map(|(_, f)| fs::metadata(dir.join(f)).ok())
            .map(|m| m.len())
            .sum();
        total += size;
        let (keep, _) = prune_one(root, name, now);
        println!(
            "{:<24} 备份 {} 份 | {:.1} MB（压缩态） | 轮换后保留 {} 份",
            name,
            files.len(),
            size as f64 / 1048576.0,
            keep.len()
        );
    }
    println!("合计 {:.2} GB（压缩态）", total as f64 / 1073741824.0);
}

pub fn run(root: &Path, args: BackupArgs) -> Result<()> {
    let log_path = backup_root(root).join("backup_log.jsonl");
    fs::create_dir_all(backup_root(root))?;
    if args.list {
        cmd_list(root);
        return Ok(());
    }
    let now = Local::now().naive_local();
    if args.prune_only {
        for (name, _) in SCOPE {
            let (_, removed) = prune_one(root, name, now);
            prune_execute(root, name, &removed);
        }
        return Ok(());
    }
    if args.all {
        let jobs: Vec<(&str, &str)> = SCOPE
            .iter()
            .filter(|(name, _)| !ALL_SKIP.contains(name))
            .map(|(name, rel)| (*name, *rel))
            .collect();
        let results =
            crate::duck::parallel_map(jobs, crate::duck::worker_count().min(4), |(name, rel)| {
                backup_one(root, name, rel, &log_path)
            });
        let mut ok = 0usize;
        let mut failed = 0usize;
        for r in results {
            if let Some(m) = r? {
                if m.get("integrity").and_then(Value::as_str) == Some("ok") {
                    ok += 1;
                } else {
                    failed += 1;
                }
            }
        }
        for (name, _) in SCOPE {
            let (_, removed) = prune_one(root, name, now);
            prune_execute(root, name, &removed);
        }
        record_run_log(
            failed == 0,
            &format!("dbtool backup --all：成功 {ok} 库，失败 {failed} 库"),
        );
        if failed > 0 {
            bail!("{failed} 库备份完整性失败");
        }
        return Ok(());
    }
    if let Some(name) = args.db {
        let rel = scope_rel(&name).ok_or_else(|| anyhow::anyhow!("不在备份范围：{name}"))?;
        let m = backup_one(root, &name, rel, &log_path)?;
        let (_, removed) = prune_one(root, &name, now);
        prune_execute(root, &name, &removed);
        let good = m
            .as_ref()
            .and_then(|v| v.get("integrity"))
            .and_then(Value::as_str)
            == Some("ok");
        record_run_log(good, &format!("dbtool backup --db {name}"));
        if !good {
            bail!("{name} 备份完整性失败");
        }
        return Ok(());
    }
    bail!("请指定 --all、--db <name>、--prune-only 或 --list")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn archive_member_validation() {
        // 正常归档：平铺文件＋目录项
        assert!(
            validate_archive_members(&[
                "./".to_string(),
                "./schema.sql".to_string(),
                "./messages.parquet".to_string(),
            ])
            .is_ok()
        );
        // 越界与异形成员
        for bad in ["../evil", "C:/evil", "sub/evil", "..\\evil", "/abs/evil"] {
            assert!(
                validate_archive_members(&[bad.to_string()]).is_err(),
                "应拒绝：{bad}"
            );
        }
    }

    /// 并发下临时目录应两两不同且都已创建（2026-12-15 撞名故障的回归测试）。
    #[test]
    fn tmp_dir_unique_and_created_across_threads() {
        let handles: Vec<_> = (0..8)
            .map(|_| std::thread::spawn(|| tmp_dir("dbtool_tmp_test")))
            .collect();
        let mut dirs: Vec<PathBuf> = handles.into_iter().map(|h| h.join().unwrap()).collect();
        for d in &dirs {
            assert!(d.is_dir(), "临时目录应已创建：{}", d.display());
        }
        let total = dirs.len();
        dirs.sort();
        dirs.dedup();
        assert_eq!(dirs.len(), total, "并发下临时目录不得重名");
        for d in &dirs {
            let _ = fs::remove_dir(d);
        }
    }
}
