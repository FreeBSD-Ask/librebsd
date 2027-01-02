#![expect(clippy::print_stdout, reason = "CLI 工具正常输出")]
use anyhow::{Result, bail};
use serde_json::Value;
use std::fs;
use std::path::{Path, PathBuf};
use walkdir::WalkDir;

use crate::catalog;
use crate::duck::{query_rows, quote_ident, quote_literal};
use crate::paths::registry_path;

const SKIP: &[&str] = &["12-数据库备份", "script", "dvd6", "17-DDJ期刊史料", ".git"];

#[must_use]
pub fn scan_dbs(root: &Path) -> Vec<PathBuf> {
    let mut out = Vec::new();
    for entry in WalkDir::new(root)
        .into_iter()
        .filter_map(std::result::Result::ok)
    {
        if !entry.file_type().is_file() {
            continue;
        }
        let p = entry.path();
        if p.extension().and_then(|s| s.to_str()) != Some("duckdb") {
            continue;
        }
        let rel = p.strip_prefix(root).unwrap_or(p);
        let mut comps = rel.components();
        let first = comps
            .next()
            .and_then(|c| c.as_os_str().to_str())
            .unwrap_or("");
        let second = comps
            .next()
            .and_then(|c| c.as_os_str().to_str())
            .unwrap_or("");
        if SKIP.contains(&first) || SKIP.contains(&second) {
            continue;
        }
        out.push(p.to_path_buf());
    }
    out.sort();
    out
}

#[must_use]
pub fn db_name(p: &Path) -> String {
    p.file_stem()
        .and_then(|s| s.to_str())
        .unwrap_or("")
        .to_string()
}

fn count_rows(db: &Path, tables: &[String]) -> Result<i64> {
    if tables.is_empty() {
        return Ok(0);
    }
    let parts: Vec<String> = tables
        .iter()
        .map(|t| {
            format!(
                "SELECT {} AS table_name, count(*) AS n FROM {}",
                quote_literal(t),
                quote_ident(t)
            )
        })
        .collect();
    let rows = query_rows(db, &parts.join(" UNION ALL "))?;
    Ok(rows
        .iter()
        .filter_map(|r| r.get("n").and_then(Value::as_i64))
        .sum())
}

fn storage_version(db: &Path) -> Result<String> {
    let rows = query_rows(
        db,
        "SELECT tags FROM duckdb_databases() WHERE database_name=current_database()",
    )?;
    Ok(rows
        .first()
        .and_then(|r| r.get("tags"))
        .and_then(|t| t.get("storage_version"))
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_string())
}

pub fn run(root: &Path, write: bool) -> Result<()> {
    let dbs = scan_dbs(root);
    let n = dbs.len();
    let rows =
        crate::duck::parallel_map(dbs, crate::duck::worker_count(), |db| -> Result<String> {
            let cat = catalog::load(&db)?;
            let names: Vec<String> = cat.tables.iter().map(|t| t.name.clone()).collect();
            let rows = count_rows(&db, &names)?;
            let storage = storage_version(&db)?;
            let bytes = fs::metadata(&db).map_or(0, |m| m.len());
            let rel = db
                .strip_prefix(root)
                .unwrap_or(&db)
                .to_string_lossy()
                .replace('\\', "/");
            Ok(format!(
                "{}\t{}\t{}\t{}\t{}\t{}\t",
                db_name(&db),
                rel,
                names.len(),
                rows,
                storage,
                bytes
            ))
        });
    let mut lines = vec!["db_name\tpath\ttables\trows\tstorage_version\tbytes\tnote".to_string()];
    for row in rows {
        lines.push(row?);
    }
    let path = registry_path(root);
    if write {
        fs::write(&path, lines.join("\n") + "\n")?;
        println!("[OK] {} 库 -> {}", n, path.display());
    } else {
        println!("[DRY] {} 库；加 --write 写 {}", n, path.display());
    }
    if n == 0 {
        bail!("未扫描到 .duckdb");
    }
    Ok(())
}
