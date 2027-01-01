use crate::model::{ColumnMeta, Finding, TableMeta};

/// 审计表与列的注释缺失：每个缺少非空注释的对象产生一条告警。
#[must_use]
pub fn audit_metadata(db: &str, tables: &[TableMeta], cols: &[ColumnMeta]) -> Vec<Finding> {
    let mut out = Vec::new();
    for t in tables {
        if t.comment.as_deref().map_or("", str::trim).is_empty() {
            out.push(Finding::warn(db, &t.name, "", "NO_TABLE_COMMENT", ""));
        }
    }
    for c in cols {
        if c.comment.as_deref().map_or("", str::trim).is_empty() {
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
