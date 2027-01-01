//! 数据库结构门禁：元数据、命名、类型、孤儿、词表与 schema 契约。

/// 表与列注释元数据门禁。
pub mod metadata;
/// 门禁模型与公共类型。
pub mod model;
/// 标识符命名与保留字门禁。
pub mod naming;
/// 逻辑外键孤儿行门禁。
pub mod orphans;
/// schema 契约门禁。
pub mod schema_contract;
/// 列类型选择门禁。
pub mod types;
/// 词表越界值门禁。
pub mod vocab;

pub use model::{
    ColumnMeta, ConstraintMeta, ContractColumn, ContractConstraint, ContractDoc, ContractTable,
    Finding, Level, OrphanRow, TableMeta, VocabRow,
};
pub use orphans::audit_orphans;
pub use schema_contract::audit_schema_contract;
pub use vocab::audit_vocab;
