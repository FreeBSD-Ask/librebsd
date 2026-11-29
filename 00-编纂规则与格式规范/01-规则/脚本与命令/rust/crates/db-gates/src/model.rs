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
