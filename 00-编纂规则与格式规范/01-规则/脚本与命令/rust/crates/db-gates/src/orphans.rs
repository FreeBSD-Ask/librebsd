use crate::model::{ColumnMeta, Finding, OrphanRow, TableMeta};

/// 孤儿门禁：逻辑外键孤儿 0。逻辑外键由 dbtool 以 `<表>_id -> <表>.id` 启发式枚举。
#[must_use]
pub fn audit_orphans(
    db: &str,
    _tables: &[TableMeta],
    _cols: &[ColumnMeta],
    rows: &[OrphanRow],
) -> Vec<Finding> {
    rows.iter()
        .filter(|r| r.count > 0)
        .map(|r| {
            Finding::fail(
                db,
                &r.table,
                &r.column,
                "ORPHAN_ROWS",
                &format!("{} 行无法回连 {}.id", r.count, r.ref_table),
            )
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn orphan_rows_fail() {
        let rows = vec![OrphanRow {
            table: "t".into(),
            column: "ref_id".into(),
            ref_table: "ref".into(),
            count: 3,
        }];
        let out = audit_orphans("db", &[], &[], &rows);
        assert_eq!(out.len(), 1);
        assert_eq!(out.first().expect("orphan finding").code, "ORPHAN_ROWS");
    }

    #[test]
    fn zero_orphans_pass() {
        let rows = vec![OrphanRow {
            table: "t".into(),
            column: "ref_id".into(),
            ref_table: "ref".into(),
            count: 0,
        }];
        assert!(audit_orphans("db", &[], &[], &rows).is_empty());
    }
}
