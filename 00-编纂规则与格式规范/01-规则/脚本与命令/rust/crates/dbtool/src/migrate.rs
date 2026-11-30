use anyhow::{Result, bail};
use serde_json::Value;
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};

use crate::backup::{export_db, scope_rel, tmp_dir, win_path};
use crate::duck::{quote_ident, quote_literal, run_sql_stdin};

fn table_names(db: &Path) -> Result<Vec<String>> {
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\nSELECT table_name FROM duckdb_tables() \
         WHERE database_name='m' AND schema_name='main' ORDER BY 1;\n",
        quote_literal(&win_path(db))
    );
    let text = run_sql_stdin(&sql, true)?;
    let v: Value = serde_json::from_str(text.trim()).unwrap_or(Value::Null);
    Ok(v.as_array()
        .into_iter()
        .flatten()
        .filter_map(|r| r.get("table_name")?.as_str().map(str::to_string))
        .collect())
}

fn table_counts(db: &Path) -> Result<BTreeMap<String, i64>> {
    let names = table_names(db)?;
    if names.is_empty() {
        return Ok(BTreeMap::new());
    }
    let parts: Vec<String> = names
        .iter()
        .map(|t| {
            format!(
                "SELECT {} AS t, count(*) AS n FROM {}",
                quote_literal(t),
                quote_ident(t)
            )
        })
        .collect();
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\n{};\n",
        quote_literal(&win_path(db)),
        parts.join(" UNION ALL ")
    );
    let text = run_sql_stdin(&sql, true)?;
    let v: Value = serde_json::from_str(text.trim()).unwrap_or(Value::Null);
    let mut out = BTreeMap::new();
    for row in v.as_array().into_iter().flatten() {
        let t = row
            .get("t")
            .and_then(Value::as_str)
            .unwrap_or("")
            .to_string();
        let n = row.get("n").and_then(Value::as_i64).unwrap_or(0);
        out.insert(t, n);
    }
    Ok(out)
}

fn resolve_db(root: &Path, arg: &str) -> Result<PathBuf> {
    if let Some(rel) = scope_rel(arg) {
        let p = root.join(rel.replace('\\', "/"));
        if p.exists() {
            return Ok(p);
        }
    }
    let p = PathBuf::from(arg);
    if p.is_file() {
        return Ok(p);
    }
    let cand = root.join(arg);
    if cand.is_file() {
        return Ok(cand);
    }
    bail!("找不到数据库：{arg}")
}

pub fn run(root: &Path, db_arg: &str, direction: &str, apply: bool) -> Result<()> {
    if direction != "v2" && direction != "reimport" {
        bail!("只支持 direction=v2（逻辑导出导入重建）：{direction}");
    }
    let src = resolve_db(root, db_arg)?;
    println!("[迁移] 源：{}", src.display());
    let before = table_counts(&src)?;
    if before.is_empty() {
        bail!("源库无基表，拒绝迁移");
    }

    let work = tmp_dir("duckdb_mig");
    let exp = work.join("export");
    let new = work.join("rebuilt.duckdb");
    fs::create_dir_all(&work)?;
    let result = (|| -> Result<()> {
        export_db(&src, &exp)?;
        let attach = format!(
            "ATTACH {} AS dst;\nUSE dst;\nIMPORT DATABASE {};\n",
            quote_literal(&win_path(&new)),
            quote_literal(&win_path(&exp))
        );
        run_sql_stdin(&attach, false)?;
        let after = table_counts(&new)?;
        if before != after {
            let mut detail = Vec::new();
            for (t, n) in &before {
                let m = after.get(t).copied().unwrap_or(-1);
                if m != *n {
                    detail.push(format!("{t}: {n} -> {m}"));
                }
            }
            for t in after.keys() {
                if !before.contains_key(t) {
                    detail.push(format!("{t}: 新增表"));
                }
            }
            bail!("迁移后表／行数不等：{}", detail.join("；"));
        }
        println!(
            "[迁移] 等价核对通过：{} 表，行数 {}",
            after.len(),
            after.values().sum::<i64>()
        );
        if apply {
            fs::rename(&new, &src)?;
            println!("[迁移] 已原子替换：{}", src.display());
        } else {
            println!("[迁移] dry-run；加 --apply 才替换源库");
        }
        Ok(())
    })();
    let _ = fs::remove_dir_all(&work);
    result
}
