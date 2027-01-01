use serde::Deserialize;
use serde::Serialize;

/// 门禁发现级别。
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "UPPERCASE")]
pub enum Level {
    /// 阻断级失败。
    Fail,
    /// 非阻断告警。
    Warn,
}

/// 一条门禁发现。
#[derive(Debug, Clone, Serialize)]
pub struct Finding {
    /// 发现级别。
    pub level: Level,
    /// 数据库名。
    pub db: String,
    /// 表名。
    pub table: String,
    /// 列名；表级发现为空串。
    pub column: String,
    /// 稳定的门禁规则代码。
    pub code: String,
    /// 人类可读的发现说明。
    pub detail: String,
}

impl Finding {
    /// 构造一条阻断级发现。
    #[must_use]
    pub fn fail(db: &str, table: &str, column: &str, code: &str, detail: &str) -> Self {
        Self {
            level: Level::Fail,
            db: db.to_string(),
            table: table.to_string(),
            column: column.to_string(),
            code: code.to_string(),
            detail: detail.to_string(),
        }
    }

    /// 构造一条告警级发现。
    #[must_use]
    pub fn warn(db: &str, table: &str, column: &str, code: &str, detail: &str) -> Self {
        Self {
            level: Level::Warn,
            db: db.to_string(),
            table: table.to_string(),
            column: column.to_string(),
            code: code.to_string(),
            detail: detail.to_string(),
        }
    }
}

/// 表元数据。
#[derive(Debug, Clone)]
pub struct TableMeta {
    /// 表名。
    pub name: String,
    /// 表注释。
    pub comment: Option<String>,
}

/// 列元数据。
#[derive(Debug, Clone)]
pub struct ColumnMeta {
    /// 所属表名。
    pub table: String,
    /// 列名。
    pub name: String,
    /// 声明类型。
    pub data_type: String,
    /// 是否可为 NULL。
    pub nullable: bool,
    /// 列注释。
    pub comment: Option<String>,
}

/// 约束元数据。
#[derive(Debug, Clone)]
pub struct ConstraintMeta {
    /// 所属表名。
    pub table: String,
    /// 约束类型（如 PRIMARY KEY）。
    pub constraint_type: String,
    /// 约束定义文本。
    pub constraint_text: String,
}

/// 契约里登记的列。
#[derive(Debug, Clone, Deserialize)]
pub struct ContractColumn {
    /// 列名。
    pub name: String,
    /// 契约声明的列类型。
    #[serde(rename = "type")]
    pub data_type: String,
    /// 契约声明的可空性。
    pub nullable: bool,
}

/// 契约里登记的约束。
#[derive(Debug, Clone, Deserialize)]
pub struct ContractConstraint {
    /// 约束类型。
    pub constraint_type: String,
    /// 约束定义文本。
    pub constraint_text: String,
}

/// 契约里登记的表。
#[derive(Debug, Clone, Deserialize)]
pub struct ContractTable {
    /// 表名。
    pub name: String,
    /// 契约列清单。
    #[serde(default)]
    pub columns: Vec<ContractColumn>,
    /// 契约约束清单。
    #[serde(default)]
    pub constraints: Vec<ContractConstraint>,
}

/// 数据库 schema 契约文档。
#[derive(Debug, Clone, Deserialize)]
pub struct ContractDoc {
    /// 契约表清单。
    #[serde(default)]
    pub tables: Vec<ContractTable>,
}

/// 一条逻辑外键孤儿统计。
#[derive(Debug, Clone)]
pub struct OrphanRow {
    /// 表名。
    pub table: String,
    /// 列名。
    pub column: String,
    /// 被引用的目标表。
    pub ref_table: String,
    /// 无法回连的孤儿行数。
    pub count: i64,
}

/// 一条词表越界统计。
#[derive(Debug, Clone)]
pub struct VocabRow {
    /// 表名。
    pub table: String,
    /// 列名。
    pub column: String,
    /// 词表标识。
    pub list_id: String,
    /// 不在词表内的取值。
    pub bad_values: Vec<String>,
}
