#![expect(clippy::print_stdout, reason = "CLI 工具正常输出")]
use anyhow::{Result, bail};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::fs;
use std::path::Path;
use std::time::{SystemTime, UNIX_EPOCH};

use crate::catalog;
use crate::duck::query_rows;
use crate::paths::contracts_dir;
use crate::registry::{db_name, scan_dbs};

#[must_use]
pub fn stem_for(name: &str, rel: &str, duplicated: bool) -> String {
    if !duplicated {
        return name.to_string();
    }
    let mut h = Sha256::new();
    h.update(rel.as_bytes());
    let hex = crate::hashhex::hex(h.finalize().as_ref());
    format!("{name}__{}", &hex[..8])
}

#[must_use]
pub fn stem_counts(root: &Path) -> BTreeMap<String, usize> {
    let mut counts = BTreeMap::new();
    for db in scan_dbs(root) {
        *counts.entry(db_name(&db)).or_insert(0) += 1;
    }
    counts
}

pub fn run(root: &Path, db_filter: Option<&str>, all: bool, write: bool) -> Result<()> {
    if !all && db_filter.is_none() {
        bail!("contract 需要 --db <名> 或 --all");
    }
    let counts = stem_counts(root);
    let dbs: Vec<std::path::PathBuf> = scan_dbs(root)
        .into_iter()
        .filter(|db| db_filter.is_none_or(|only| db_name(db) == only))
        .collect();
    let dir = contracts_dir(root);
    if write {
        fs::create_dir_all(&dir)?;
    }
    let results = crate::duck::parallel_map(
        dbs,
        crate::duck::worker_count(),
        |db| -> Result<(String, usize, bool)> {
            let name = db_name(&db);
            let rel = db
                .strip_prefix(root)
                .unwrap_or(&db)
                .to_string_lossy()
                .replace('\\', "/");
            let stem = stem_for(&name, &rel, counts.get(&name).copied().unwrap_or(0) > 1);
            let cat = catalog::load(&db)?;
            let constraints = query_rows(
                &db,
                "SELECT table_name, constraint_type, constraint_text FROM duckdb_constraints() WHERE schema_name='main' ORDER BY table_name, constraint_type",
            )?;
            let indexes = query_rows(
                &db,
                "SELECT table_name, index_name, is_unique, expressions FROM duckdb_indexes() WHERE schema_name='main' ORDER BY table_name, index_name",
            )?;
            let mut tables = Vec::new();
            for t in &cat.tables {
                let cols: Vec<Value> = cat
                    .cols
                    .iter()
                    .filter(|c| c.table == t.name)
                    .map(|c| {
                        json!({
                            "name": c.name,
                            "type": c.data_type,
                            "nullable": c.nullable,
                            "comment": c.comment,
                        })
                    })
                    .collect();
                let cons: Vec<Value> = constraints
                    .iter()
                    .filter(|v| {
                        v.get("table_name").and_then(Value::as_str) == Some(t.name.as_str())
                    })
                    .cloned()
                    .collect();
                let idx: Vec<Value> = indexes
                    .iter()
                    .filter(|v| {
                        v.get("table_name").and_then(Value::as_str) == Some(t.name.as_str())
                    })
                    .cloned()
                    .collect();
                tables.push(json!({
                    "name": t.name,
                    "columns": cols,
                    "constraints": cons,
                    "indexes": idx,
                }));
            }
            let generated = SystemTime::now()
                .duration_since(UNIX_EPOCH)
                .map_or(0, |d| d.as_secs());
            let doc = json!({
                "db": name,
                "path": rel,
                "generated_at": generated,
                "tables": tables,
            });
            let mut changed = false;
            if write {
                let path = dir.join(format!("{stem}.json"));
                let unchanged = fs::read_to_string(&path)
                    .ok()
                    .and_then(|old| serde_json::from_str::<Value>(&old).ok())
                    .is_some_and(|old| {
                        old.get("tables") == doc.get("tables")
                            && old.get("path") == doc.get("path")
                            && old.get("db") == doc.get("db")
                    });
                if !unchanged {
                    fs::write(&path, serde_json::to_string_pretty(&doc)? + "\n")?;
                    changed = true;
                }
            }
            Ok((name, cat.tables.len(), changed))
        },
    );
    let mut count = 0;
    let mut written = 0;
    for r in results {
        let (name, tables, changed) = r?;
        count += 1;
        if write {
            if changed {
                written += 1;
            }
        } else {
            println!("[DRY] {name}（{tables} 表）；加 --write 写契约");
        }
    }
    if write {
        println!(
            "[OK] 契约 {} 库（变更 {}）-> {}",
            count,
            written,
            contracts_dir(root).display()
        );
    }
    Ok(())
}
