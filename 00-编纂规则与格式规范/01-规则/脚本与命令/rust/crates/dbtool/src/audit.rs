use anyhow::Result;
use db_gates::{ColumnMeta, Finding, Level, TableMeta};
use std::path::Path;

use crate::catalog;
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

impl What {
    pub fn gate(self, db: &str, tables: &[TableMeta], cols: &[ColumnMeta]) -> Vec<Finding> {
        match self {
            What::Naming => db_gates::naming::audit_naming(db, tables, cols),
            What::Types => db_gates::types::audit_types(db, cols),
            What::Metadata => db_gates::metadata::audit_metadata(db, tables, cols),
            What::Orphans => db_gates::audit_orphans(db, tables, cols),
            What::SchemaContract => db_gates::audit_schema_contract(db, tables, cols),
            What::Vocab => db_gates::audit_vocab(db, tables, cols),
            What::All => {
                let mut out = db_gates::naming::audit_naming(db, tables, cols);
                out.extend(db_gates::types::audit_types(db, cols));
                out.extend(db_gates::metadata::audit_metadata(db, tables, cols));
                out
            }
        }
    }
}

pub fn run(root: &Path, what: What, db_filter: Option<&str>, json: bool) -> Result<i32> {
    let mut findings = Vec::new();
    for db in scan_dbs(root) {
        let name = db_name(&db);
        if let Some(only) = db_filter {
            if only != name {
                continue;
            }
        }
        let cat = catalog::load(&db)?;
        findings.extend(what.gate(&name, &cat.tables, &cat.cols));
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
