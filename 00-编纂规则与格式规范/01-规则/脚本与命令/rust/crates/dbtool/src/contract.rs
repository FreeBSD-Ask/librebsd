use anyhow::{Result, bail};
use serde_json::{Value, json};
use std::fs;
use std::path::Path;
use std::time::{SystemTime, UNIX_EPOCH};

use crate::catalog;
use crate::duck::query_rows;
use crate::paths::contracts_dir;
use crate::registry::{db_name, scan_dbs};

pub fn run(root: &Path, db_filter: Option<&str>, all: bool, write: bool) -> Result<()> {
    if !all && db_filter.is_none() {
        bail!("contract 需要 --db <名> 或 --all");
    }
    let mut count = 0;
    for db in scan_dbs(root) {
        let name = db_name(&db);
        if let Some(only) = db_filter {
            if only != name {
                continue;
            }
        }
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
                .filter(|v| v.get("table_name").and_then(Value::as_str) == Some(t.name.as_str()))
                .cloned()
                .collect();
            let idx: Vec<Value> = indexes
                .iter()
                .filter(|v| v.get("table_name").and_then(Value::as_str) == Some(t.name.as_str()))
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
            .map(|d| d.as_secs())
            .unwrap_or(0);
        let rel = db
            .strip_prefix(root)
            .unwrap_or(&db)
            .to_string_lossy()
            .replace('\\', "/");
        let doc = json!({
            "db": name,
            "path": rel,
            "generated_at": generated,
            "tables": tables,
        });
        if write {
            let dir = contracts_dir(root);
            fs::create_dir_all(&dir)?;
            fs::write(
                dir.join(format!("{}.json", name)),
                serde_json::to_string_pretty(&doc)? + "\n",
            )?;
        } else {
            println!(
                "[DRY] {}（{} 表）；加 --write 写契约",
                name,
                cat.tables.len()
            );
        }
        count += 1;
    }
    if write {
        println!(
            "[OK] 契约 {} 库 -> {}",
            count,
            contracts_dir(root).display()
        );
    }
    Ok(())
}
