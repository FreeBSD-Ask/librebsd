use anyhow::Result;
use db_gates::{
    ColumnMeta, ConstraintMeta, ContractDoc, Finding, Level, OrphanRow, TableMeta, VocabRow,
};
use serde_json::Value;
use std::collections::BTreeSet;
use std::fs;
use std::path::Path;

use crate::catalog;
use crate::duck::{quote_ident, quote_literal, run_sql_stdin};
use crate::paths::contracts_dir;
use crate::registry::{db_name, scan_dbs};

#[derive(Clone, Copy, PartialEq, Eq, clap::ValueEnum)]
pub enum What {
    Naming,
    Types,
    Metadata,
    Orphans,
    SchemaContract,
    Vocab,
    All,
}

pub struct GateInput<'a> {
    pub tables: &'a [TableMeta],
    pub cols: &'a [ColumnMeta],
    pub constraints: &'a [ConstraintMeta],
    pub contract: Option<&'a ContractDoc>,
    pub orphans: &'a [OrphanRow],
    pub vocab: &'a [VocabRow],
}

impl What {
    pub fn gate(self, db: &str, inp: &GateInput<'_>) -> Vec<Finding> {
        let GateInput {
            tables,
            cols,
            constraints,
            contract,
            orphans,
            vocab,
        } = *inp;
        match self {
            What::Naming => db_gates::naming::audit_naming(db, tables, cols),
            What::Types => db_gates::types::audit_types(db, cols),
            What::Metadata => db_gates::metadata::audit_metadata(db, tables, cols),
            What::Orphans => db_gates::audit_orphans(db, tables, cols, orphans),
            What::SchemaContract => {
                db_gates::audit_schema_contract(db, tables, cols, constraints, contract)
            }
            What::Vocab => db_gates::audit_vocab(db, tables, cols, vocab),
            What::All => {
                let mut out = db_gates::naming::audit_naming(db, tables, cols);
                out.extend(db_gates::types::audit_types(db, cols));
                out.extend(db_gates::metadata::audit_metadata(db, tables, cols));
                out.extend(db_gates::audit_orphans(db, tables, cols, orphans));
                out.extend(db_gates::audit_schema_contract(
                    db,
                    tables,
                    cols,
                    constraints,
                    contract,
                ));
                out.extend(db_gates::audit_vocab(db, tables, cols, vocab));
                out
            }
        }
    }
}

fn load_contract(root: &Path, name: &str, rel: &str, duplicated: bool) -> Option<ContractDoc> {
    let stem = crate::contract::stem_for(name, rel, duplicated);
    let p = contracts_dir(root).join(format!("{stem}.json"));
    let text = fs::read_to_string(p).ok()?;
    serde_json::from_str(&text).ok()
}

fn json_array(text: &str) -> Vec<Value> {
    let v: Value = serde_json::from_str(text.trim()).unwrap_or(Value::Null);
    v.as_array().cloned().unwrap_or_default()
}

fn compute_orphans(db: &Path, cat: &catalog::Catalog) -> Vec<OrphanRow> {
    let tables: BTreeSet<&str> = cat.tables.iter().map(|t| t.name.as_str()).collect();
    let with_id: BTreeSet<&str> = cat
        .cols
        .iter()
        .filter(|c| c.name == "id")
        .map(|c| c.table.as_str())
        .collect();
    let mut parts = Vec::new();
    for t in &cat.tables {
        for c in cat.cols.iter().filter(|c| c.table == t.name) {
            let Some(base) = c.name.strip_suffix("_id") else {
                continue;
            };
            if base.is_empty() || c.name == "id" {
                continue;
            }
            let mut candidate = None;
            for cand in [base.to_string(), format!("{base}s"), format!("{base}es")] {
                if tables.contains(cand.as_str())
                    && with_id.contains(cand.as_str())
                    && cand != "ref_code_value"
                {
                    candidate = Some(cand);
                    break;
                }
            }
            let Some(ref_table) = candidate else {
                continue;
            };
            let has_flag = cat
                .cols
                .iter()
                .any(|c| c.table == t.name && c.name == "orphan_source");
            let flag_clause = if has_flag {
                " AND NOT coalesce(t.orphan_source, false)"
            } else {
                ""
            };
            parts.push(format!(
                "SELECT {} AS tbl, {} AS col, {} AS ref, count(*) AS n FROM {} t \
                 WHERE t.{} IS NOT NULL{} AND NOT EXISTS \
                 (SELECT 1 FROM {} r WHERE r.id = t.{})",
                quote_literal(&t.name),
                quote_literal(&c.name),
                quote_literal(&ref_table),
                quote_ident(&t.name),
                quote_ident(&c.name),
                flag_clause,
                quote_ident(&ref_table),
                quote_ident(&c.name)
            ));
        }
    }
    if parts.is_empty() {
        return Vec::new();
    }
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\n{};\n",
        quote_literal(&crate::backup::win_path(db)),
        parts.join(" UNION ALL ")
    );
    let Ok(text) = run_sql_stdin(&sql, true) else {
        return Vec::new();
    };
    json_array(&text)
        .iter()
        .filter_map(|r| {
            Some(OrphanRow {
                table: r.get("tbl")?.as_str()?.to_string(),
                column: r.get("col")?.as_str()?.to_string(),
                ref_table: r.get("ref")?.as_str()?.to_string(),
                count: r.get("n")?.as_i64()?,
            })
        })
        .filter(|r| r.count > 0)
        .collect()
}

fn compute_vocab(db: &Path, cat: &catalog::Catalog) -> Vec<VocabRow> {
    let has_rcv = cat.tables.iter().any(|t| t.name == "ref_code_value");
    if !has_rcv {
        return Vec::new();
    }
    let path = crate::backup::win_path(db);
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\nSELECT list_id, code FROM ref_code_value ORDER BY 1,2;\n",
        quote_literal(&path)
    );
    let Ok(text) = run_sql_stdin(&sql, true) else {
        return Vec::new();
    };
    let mut codes: std::collections::BTreeMap<String, BTreeSet<String>> =
        std::collections::BTreeMap::new();
    for r in json_array(&text) {
        let list = r.get("list_id").and_then(Value::as_str).unwrap_or("");
        let code = r.get("code").and_then(Value::as_str).unwrap_or("");
        if !list.is_empty() && !code.is_empty() {
            codes
                .entry(list.to_string())
                .or_default()
                .insert(code.to_string());
        }
    }
    let mut parts = Vec::new();
    for (list_id, vals) in &codes {
        if vals.is_empty() {
            continue;
        }
        let in_list = vals
            .iter()
            .map(|v| quote_literal(v))
            .collect::<Vec<_>>()
            .join(", ");
        for t in &cat.tables {
            if t.name == "ref_code_value" {
                continue;
            }
            for c in cat
                .cols
                .iter()
                .filter(|c| c.table == t.name && c.name == list_id.as_str())
            {
                let col = quote_ident(&c.name);
                parts.push(format!(
                    "SELECT {} AS list_id, {} AS tbl, {} AS col, CAST(t.{} AS VARCHAR) AS v \
                     FROM {} t WHERE t.{} IS NOT NULL AND CAST(t.{} AS VARCHAR) NOT IN ({})",
                    quote_literal(list_id),
                    quote_literal(&t.name),
                    quote_literal(&c.name),
                    col,
                    quote_ident(&t.name),
                    col,
                    col,
                    in_list
                ));
            }
        }
    }
    if parts.is_empty() {
        return Vec::new();
    }
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\n{};\n",
        quote_literal(&path),
        parts.join(" UNION ALL ")
    );
    let Ok(text) = run_sql_stdin(&sql, true) else {
        return Vec::new();
    };
    let mut out: std::collections::BTreeMap<(String, String, String), Vec<String>> =
        std::collections::BTreeMap::new();
    for r in json_array(&text) {
        let list = r.get("list_id").and_then(Value::as_str).unwrap_or("");
        let tbl = r.get("tbl").and_then(Value::as_str).unwrap_or("");
        let col = r.get("col").and_then(Value::as_str).unwrap_or("");
        let v = r.get("v").and_then(Value::as_str).unwrap_or("");
        out.entry((list.to_string(), tbl.to_string(), col.to_string()))
            .or_default()
            .push(v.to_string());
    }
    out.into_iter()
        .map(|((list_id, table, column), mut bad)| {
            bad.sort();
            bad.dedup();
            bad.truncate(20);
            VocabRow {
                table,
                column,
                list_id,
                bad_values: bad,
            }
        })
        .collect()
}

pub fn run(root: &Path, what: What, db_filter: Option<&str>, json: bool) -> Result<i32> {
    let mut findings = Vec::new();
    let counts = crate::contract::stem_counts(root);
    for db in scan_dbs(root) {
        let name = db_name(&db);
        if let Some(only) = db_filter {
            if only != name {
                continue;
            }
        }
        let rel = db
            .strip_prefix(root)
            .unwrap_or(&db)
            .to_string_lossy()
            .replace('\\', "/");
        let cat = catalog::load(&db)?;
        let contract = load_contract(
            root,
            &name,
            &rel,
            counts.get(&name).copied().unwrap_or(0) > 1,
        );
        let orphans = if matches!(what, What::Orphans | What::All) {
            compute_orphans(&db, &cat)
        } else {
            Vec::new()
        };
        let vocab = if matches!(what, What::Vocab | What::All) {
            compute_vocab(&db, &cat)
        } else {
            Vec::new()
        };
        findings.extend(what.gate(
            &name,
            &GateInput {
                tables: &cat.tables,
                cols: &cat.cols,
                constraints: &cat.constraints,
                contract: contract.as_ref(),
                orphans: &orphans,
                vocab: &vocab,
            },
        ));
    }
    if json {
        println!("{}", serde_json::to_string_pretty(&findings)?);
    } else {
        for f in &findings {
            let level = match f.level {
                Level::Fail => "FAIL",
                Level::Warn => "WARN",
            };
            println!(
                "{}\t{}\t{}\t{}\t{}\t{}",
                level, f.db, f.table, f.column, f.code, f.detail
            );
        }
        println!("[SUMMARY] {} 项", findings.len());
    }
    let failed = findings.iter().any(|f| f.level == Level::Fail);
    Ok(if failed { 1 } else { 0 })
}
