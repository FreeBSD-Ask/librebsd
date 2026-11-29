use crate::model::{ColumnMeta, Finding, TableMeta};

pub fn audit_metadata(db: &str, tables: &[TableMeta], cols: &[ColumnMeta]) -> Vec<Finding> {
    let mut out = Vec::new();
    for t in tables {
        if t.comment.as_deref().map(str::trim).unwrap_or("").is_empty() {
            out.push(Finding::warn(db, &t.name, "", "NO_TABLE_COMMENT", ""));
        }
    }
    for c in cols {
        if c.comment.as_deref().map(str::trim).unwrap_or("").is_empty() {
            out.push(Finding::warn(
                db,
                &c.table,
                &c.name,
                "NO_COLUMN_COMMENT",
                "",
            ));
        }
    }
    out
}
