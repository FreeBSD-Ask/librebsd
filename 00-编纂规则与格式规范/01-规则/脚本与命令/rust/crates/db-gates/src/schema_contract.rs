use crate::model::{ColumnMeta, Finding, TableMeta};

/// schema 契约门禁占位：核心表主键／类型由 contracts 对比，后续批次实现。
pub fn audit_schema_contract(
    _db: &str,
    _tables: &[TableMeta],
    _cols: &[ColumnMeta],
) -> Vec<Finding> {
    Vec::new()
}
