use serde::Deserialize;
use serde::Serialize;

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "UPPERCASE")]
pub enum Level {
    Fail,
    Warn,
}

#[derive(Debug, Clone, Serialize)]
pub struct Finding {
    pub level: Level,
    pub db: String,
    pub table: String,
    pub column: String,
    pub code: String,
    pub detail: String,
}

impl Finding {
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

#[derive(Debug, Clone)]
pub struct TableMeta {
    pub name: String,
    pub comment: Option<String>,
}

#[derive(Debug, Clone)]
pub struct ColumnMeta {
    pub table: String,
    pub name: String,
    pub data_type: String,
    pub nullable: bool,
    pub comment: Option<String>,
}

#[derive(Debug, Clone)]
pub struct ConstraintMeta {
    pub table: String,
    pub constraint_type: String,
    pub constraint_text: String,
}

#[derive(Debug, Clone, Deserialize)]
pub struct ContractColumn {
    pub name: String,
    #[serde(rename = "type")]
    pub data_type: String,
    pub nullable: bool,
}

#[derive(Debug, Clone, Deserialize)]
pub struct ContractConstraint {
    pub constraint_type: String,
    pub constraint_text: String,
}

#[derive(Debug, Clone, Deserialize)]
pub struct ContractTable {
    pub name: String,
    #[serde(default)]
    pub columns: Vec<ContractColumn>,
    #[serde(default)]
    pub constraints: Vec<ContractConstraint>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct ContractDoc {
    #[serde(default)]
    pub tables: Vec<ContractTable>,
}

#[derive(Debug, Clone)]
pub struct OrphanRow {
    pub table: String,
    pub column: String,
    pub ref_table: String,
    pub count: i64,
}

#[derive(Debug, Clone)]
pub struct VocabRow {
    pub table: String,
    pub column: String,
    pub list_id: String,
    pub bad_values: Vec<String>,
}
