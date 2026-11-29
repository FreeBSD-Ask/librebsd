use crate::model::{ColumnMeta, Finding, TableMeta};

/// 词表门禁占位：枚举列值域检查，后续批次实现。
pub fn audit_vocab(_db: &str, _tables: &[TableMeta], _cols: &[ColumnMeta]) -> Vec<Finding> {
    Vec::new()
}
