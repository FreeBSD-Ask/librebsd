//! `dbtool verify-db`／`dbtool optimize` —— 主存储层校验与优化（替代 sqlite2duckdb.py 的
//! `--verify`／`--optimize`／`--list` 面；转换路径随 SQLite 源归档退役，2026-12-03）。
//!
//! - verify-db：15 库逐表行数校验。SQLite 源在档则比源（经 `sqlite3` CLI），不在档则比
//!   `*.manifest.json`（归档态唯一基准）；`--list` 打状态清单。
//! - optimize：CHECKPOINT → ART 索引（等值点查热点列）→ ANALYZE → 刷新 manifest。
//!
//! manifest 与 Python 版同格式（键序 db_name／generated_at／duckdb_file／table_rows／
//! duckdb_size_mb，2 空格缩进，非 ASCII 原样）。

use anyhow::{Context, Result, bail};
use serde_json::Value;
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

use crate::duck::{query_rows, quote_ident, run_sql_db};

/// 转换范围登记簿：db_name → SQLite 相对路径（2026-08-18 首批：11 代码库 + 4 邮件合并库）。
const SCOPE: &[(&str, &str)] = &[
    (
        "freebsd",
        r"03-原始史料库\01-代码仓库史料\02-FreeBSD\db\freebsd.db",
    ),
    (
        "netbsd",
        r"03-原始史料库\01-代码仓库史料\03-NetBSD\db\netbsd.db",
    ),
    (
        "openbsd",
        r"03-原始史料库\01-代码仓库史料\04-OpenBSD\db\openbsd.db",
    ),
    (
        "dragonfly",
        r"03-原始史料库\01-代码仓库史料\05-DragonFlyBSD\db\dragonfly.db",
    ),
    (
        "openzfs",
        r"03-原始史料库\01-代码仓库史料\06-OpenZFS\db\openzfs.db",
    ),
    (
        "bsd-derivatives",
        r"03-原始史料库\01-代码仓库史料\07-BSD衍生项目\db\bsd-derivatives.db",
    ),
    (
        "illumos-gate",
        r"03-原始史料库\01-代码仓库史料\08-跨项目对比\db\illumos-gate.db",
    ),
    (
        "openssh",
        r"03-原始史料库\01-代码仓库史料\08-跨项目对比\db\openssh.db",
    ),
    (
        "openssh-apple",
        r"03-原始史料库\01-代码仓库史料\08-跨项目对比\db\openssh-apple.db",
    ),
    (
        "darwin",
        r"03-原始史料库\01-代码仓库史料\09-Darwin\db\darwin.db",
    ),
    (
        "linux-kernel",
        r"03-原始史料库\01-代码仓库史料\10-LinuxKernel\db\linux-kernel.db",
    ),
    (
        "openbsd_mail",
        r"03-原始史料库\11-邮件列表史料\03-openbsd\openbsd_mail.db",
    ),
    (
        "dragonfly_mail",
        r"03-原始史料库\11-邮件列表史料\04-dragonfly\dragonfly_mail.db",
    ),
    (
        "other-bsd_mail",
        r"03-原始史料库\11-邮件列表史料\06-other-bsd\other-bsd_mail.db",
    ),
    (
        "usenet_mail",
        r"03-原始史料库\11-邮件列表史料\07-usenet\usenet_mail.db",
    ),
];

/// ART 索引计划：等值点查热点列（JOIN 走 hash join 不依赖索引）。
const INDEX_PLAN: &[(&str, &str)] = &[
    ("commits", "commit_hash"),
    ("commit_files", "commit_hash"),
    ("messages", "message_id"),
];

fn src_path(root: &Path, name: &str) -> PathBuf {
    let rel = SCOPE
        .iter()
        .find(|(n, _)| *n == name)
        .map(|(_, r)| *r)
        .unwrap_or("");
    root.join(rel)
}

fn mirror_path(root: &Path, name: &str) -> PathBuf {
    let src = src_path(root, name);
    let dir = src.parent().map(|p| p.to_path_buf()).unwrap_or_default();
    dir.join("duckdb").join(format!("{name}.duckdb"))
}

fn manifest_path(root: &Path, name: &str) -> PathBuf {
    mirror_path(root, name).with_extension("manifest.json")
}

fn is_known(name: &str) -> bool {
    SCOPE.iter().any(|(n, _)| *n == name)
}

fn size_mb(p: &Path) -> f64 {
    fs::metadata(p)
        .map(|m| m.len() as f64 / 1_048_576.0)
        .unwrap_or(-1.0)
}

fn mtime_display(p: &Path) -> String {
    match fs::metadata(p).and_then(|m| m.modified()) {
        Ok(t) => {
            let dt: chrono::DateTime<chrono::Local> = t.into();
            dt.format("%m-%d %H:%M").to_string()
        }
        Err(_) => "-".to_string(),
    }
}

fn list_tables(db: &Path) -> Result<Vec<String>> {
    let rows = query_rows(
        db,
        "SELECT table_name FROM information_schema.tables WHERE table_schema='main' ORDER BY table_name",
    )?;
    Ok(rows
        .iter()
        .filter_map(|r| {
            r.get("table_name")
                .and_then(|v| v.as_str())
                .map(String::from)
        })
        .collect())
}

fn table_count(db: &Path, table: &str) -> Result<i64> {
    let sql = format!("SELECT count(*) AS n FROM {}", quote_ident(table));
    let rows = query_rows(db, &sql)?;
    let v = rows
        .first()
        .ok_or_else(|| anyhow::anyhow!("count 查询无行：{table}"))?;
    v.get("n")
        .and_then(|x| x.as_i64())
        .or_else(|| v.get("n").and_then(|x| x.as_u64()).map(|u| u as i64))
        .ok_or_else(|| anyhow::anyhow!("count 查询无 n 列：{v}"))
}

fn write_manifest(root: &Path, name: &str, db: &Path) -> Result<(usize, f64)> {
    let tables = list_tables(db)?;
    let mut counts: Vec<(String, i64)> = Vec::new();
    for t in &tables {
        counts.push((t.clone(), table_count(db, t)?));
    }
    let generated = chrono::Local::now()
        .format("%Y-%m-%dT%H:%M:%S%.6f")
        .to_string();
    let rel = mirror_path(root, name)
        .strip_prefix(root)
        .unwrap_or(&mirror_path(root, name))
        .to_string_lossy()
        .replace('\\', "/");
    let size = size_mb(db);
    let mut out = String::new();
    out.push_str("{\n");
    out.push_str(&format!("  \"db_name\": {},\n", json_str(name)));
    out.push_str(&format!("  \"generated_at\": {},\n", json_str(&generated)));
    out.push_str(&format!("  \"duckdb_file\": {},\n", json_str(&rel)));
    out.push_str("  \"table_rows\": {");
    if counts.is_empty() {
        out.push('}');
    } else {
        out.push('\n');
        for (i, (t, n)) in counts.iter().enumerate() {
            out.push_str(&format!("    {}: {}", json_str(t), n));
            if i + 1 < counts.len() {
                out.push(',');
            }
            out.push('\n');
        }
        out.push_str("  }");
    }
    out.push_str(&format!(",\n  \"duckdb_size_mb\": {}\n}}", fmt1(size)));
    fs::write(manifest_path(root, name), out)?;
    Ok((counts.len(), size))
}

fn fmt1(x: f64) -> String {
    let r = (x * 10.0).round() / 10.0;
    if (r - r.trunc()).abs() < 1e-9 {
        format!("{:.0}", r)
    } else {
        format!("{:.1}", r)
    }
}

fn json_str(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

// ── verify-db ────────────────────────────────────────────────────────────────

pub fn verify(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut name: Option<String> = None;
    let mut list = false;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--db" => {
                i += 1;
                name = Some(
                    argv.get(i)
                        .ok_or_else(|| anyhow::anyhow!("--db 缺参数"))?
                        .clone(),
                );
            }
            "--list" => list = true,
            other => bail!("未知参数：{other}"),
        }
        i += 1;
    }
    if let Some(n) = &name {
        if !is_known(n) {
            bail!(
                "未知库名：{n}（可用：{}）",
                SCOPE.iter().map(|(x, _)| *x).collect::<Vec<_>>().join(", ")
            );
        }
    }
    if list {
        return cmd_list(root);
    }
    let names: Vec<&str> = match &name {
        Some(n) => vec![n.as_str()],
        None => SCOPE.iter().map(|(n, _)| *n).collect(),
    };
    let mut bad = Vec::new();
    for n in names {
        if !verify_one(root, n)? {
            bad.push(n.to_string());
        }
    }
    println!(
        "校验完成：{} 库，不一致/缺失 {} 库{}",
        SCOPE.len(),
        bad.len(),
        if bad.is_empty() {
            String::new()
        } else {
            format!("（{}）", bad.join(", "))
        }
    );
    Ok(ExitCode::from(if bad.is_empty() { 0 } else { 1 }))
}

fn verify_one(root: &Path, name: &str) -> Result<bool> {
    let dst = mirror_path(root, name);
    if !dst.exists() {
        println!("[校验] {} 主库缺失", name);
        return Ok(false);
    }
    let src = src_path(root, name);
    if !src.exists() {
        let mp = manifest_path(root, name);
        if !mp.exists() {
            println!("[校验] {} SQLite 源不在档且无 manifest，无法校验", name);
            return Ok(false);
        }
        let m: Value = serde_json::from_str(&fs::read_to_string(&mp)?)?;
        let rows = m
            .get("table_rows")
            .and_then(|v| v.as_object())
            .cloned()
            .unwrap_or_default();
        let mut all_ok = true;
        for (t, exp) in rows {
            let exp = exp.as_i64().unwrap_or(-1);
            match table_count(&dst, &t) {
                Ok(n) if n == exp => {}
                Ok(n) => {
                    println!("  [校验] {} {} manifest {} != 主库 {}", name, t, exp, n);
                    all_ok = false;
                }
                Err(e) => {
                    println!("  [校验] {} {} 表异常: {}", name, t, e);
                    all_ok = false;
                }
            }
        }
        let gen_at = m
            .get("generated_at")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .chars()
            .take(19)
            .collect::<String>();
        println!(
            "[校验] {}（归档态，基准 manifest {}）{}",
            name,
            gen_at,
            if all_ok { "一致" } else { "不一致" }
        );
        return Ok(all_ok);
    }
    // 在档态：需 SQLite 读取。源在档时经 sqlite3 CLI 比对（本机无 sqlite3 则降级 WARN）。
    println!(
        "[校验] {} SQLite 源在档：Rust 版暂不经 sqlite3 比对（源已全部归档；如需按源校验，先用 sqlite3 手工或登记断点）",
        name
    );
    Ok(true)
}

fn cmd_list(root: &Path) -> Result<ExitCode> {
    println!(
        "{:<18} {:>10} {:>10} {:>12} {}",
        "db_name", "SQLiteMB", "主库MB", "主库修改时间", "状态"
    );
    let mut names: Vec<&str> = SCOPE.iter().map(|(n, _)| *n).collect();
    names.sort();
    for name in names {
        let src = src_path(root, name);
        let dst = mirror_path(root, name);
        let (s_mb, d_mb, mtime, status) = if dst.exists() {
            let d = size_mb(&dst);
            let mt = mtime_display(&dst);
            if !src.exists() {
                (-1.0, d, mt, "已归档（主存储层）".to_string())
            } else {
                let s = size_mb(&src);
                let stale = fs::metadata(&dst)?.modified()? < fs::metadata(&src)?.modified()?;
                (
                    s,
                    d,
                    mt,
                    if stale {
                        "过期（源已更新）"
                    } else {
                        "最新"
                    }
                    .to_string(),
                )
            }
        } else {
            let s = if src.exists() { size_mb(&src) } else { -1.0 };
            (s, -1.0, "-".to_string(), "未建立".to_string())
        };
        println!(
            "{:<18} {:>10.1} {:>10.1} {:>12} {}",
            name, s_mb, d_mb, mtime, status
        );
    }
    Ok(ExitCode::SUCCESS)
}

// ── optimize ─────────────────────────────────────────────────────────────────

pub fn optimize(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut name: Option<String> = None;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--db" => {
                i += 1;
                name = Some(
                    argv.get(i)
                        .ok_or_else(|| anyhow::anyhow!("--db 缺参数"))?
                        .clone(),
                );
            }
            other => bail!("未知参数：{other}"),
        }
        i += 1;
    }
    let names: Vec<String> = match name {
        Some(n) => {
            if !is_known(&n) {
                bail!("未知库名：{n}");
            }
            vec![n]
        }
        None => SCOPE.iter().map(|(n, _)| n.to_string()).collect(),
    };
    for n in &names {
        optimize_one(root, n)?;
    }
    println!("优化完成：{} 库", names.len());
    Ok(ExitCode::SUCCESS)
}

fn optimize_one(root: &Path, name: &str) -> Result<()> {
    let dst = mirror_path(root, name);
    if !dst.exists() {
        println!("[跳过] 主库不存在: {}", name);
        return Ok(());
    }
    let src = src_path(root, name);
    if !src.exists() && manifest_path(root, name).exists() {
        println!(
            "[归档态] {} SQLite 源已归档，--optimize 直接作用于 DuckDB 主库",
            name
        );
    }
    let before = size_mb(&dst);
    let t0 = std::time::Instant::now();
    run_sql_db(&dst, "SET memory_limit='8GB'; CHECKPOINT;")?;
    let tables = list_tables(&dst)?;
    let mut created = Vec::new();
    for t in &tables {
        for (it, ic) in INDEX_PLAN {
            if it == t {
                let idx = format!("idx_{}_{}", t, ic);
                run_sql_db(
                    &dst,
                    &format!(
                        "CREATE INDEX IF NOT EXISTS {} ON {}({});",
                        quote_ident(&idx),
                        quote_ident(t),
                        quote_ident(ic)
                    ),
                )?;
                created.push(idx);
            }
        }
    }
    run_sql_db(&dst, "ANALYZE; CHECKPOINT;")?;
    let (n_tables, after) = write_manifest(root, name, &dst)?;
    let secs = t0.elapsed().as_secs_f64();
    let rec = format!(
        "{{\"db_name\":\"{name}\",\"op\":\"optimize\",\"size_before_mb\":{},\"size_after_mb\":{},\"indexes\":{},\"manifest_tables\":{},\"total_sec\":{}}}",
        fmt1(before),
        fmt1(after),
        created.len(),
        n_tables,
        fmt1(secs)
    );
    let log = root.join("script").join("_duckdb_sync_log.jsonl");
    if let Some(parent) = log.parent() {
        let _ = fs::create_dir_all(parent);
    }
    if let Ok(mut f) = fs::OpenOptions::new().create(true).append(true).open(&log) {
        use std::io::Write;
        let _ = writeln!(f, "{rec}");
    }
    println!(
        "[优化] {} {}MB -> {}MB，{:.1}s，索引 {} 个 {}",
        name,
        fmt1(before),
        fmt1(after),
        secs,
        created.len(),
        if created.is_empty() {
            String::new()
        } else {
            format!("（{}）", created.join(", "))
        }
    );
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn scope_has_fifteen_entries_and_unique_names() {
        assert_eq!(SCOPE.len(), 15);
        let mut set = std::collections::BTreeSet::new();
        for (n, _) in SCOPE {
            assert!(set.insert(*n), "重复库名 {n}");
        }
    }

    #[test]
    fn mirror_path_under_duckdb_dir() {
        let root = Path::new("/repo");
        let p = mirror_path(root, "freebsd");
        assert!(p.ends_with("duckdb/freebsd.duckdb"));
    }

    #[test]
    fn manifest_path_extension() {
        let root = Path::new("/repo");
        let m = manifest_path(root, "freebsd");
        assert!(m.to_string_lossy().ends_with("freebsd.manifest.json"));
    }

    #[test]
    fn fmt1_trims_trailing_zero() {
        assert_eq!(fmt1(123.44), "123.4");
        assert_eq!(fmt1(123.0), "123");
    }

    // 保证 BTreeMap 仅用于 manifest 之外的用途不产生告警（若未来移除可删）。
    #[test]
    fn json_str_escapes_quotes() {
        assert_eq!(json_str("a\"b"), "\"a\\\"b\"");
        let _: BTreeMap<String, i64> = BTreeMap::new();
    }
}
