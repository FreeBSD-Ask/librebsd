use regex::Regex;
use std::sync::OnceLock;

use crate::model::{ColumnMeta, Finding, TableMeta};

const RESERVED: &[&str] = &[
    "all",
    "and",
    "any",
    "as",
    "asc",
    "between",
    "by",
    "case",
    "cast",
    "check",
    "column",
    "constraint",
    "create",
    "cross",
    "current",
    "default",
    "delete",
    "desc",
    "distinct",
    "drop",
    "else",
    "end",
    "except",
    "exists",
    "false",
    "from",
    "full",
    "group",
    "having",
    "in",
    "inner",
    "insert",
    "intersect",
    "into",
    "is",
    "join",
    "left",
    "like",
    "limit",
    "natural",
    "not",
    "null",
    "offset",
    "on",
    "or",
    "order",
    "outer",
    "primary",
    "references",
    "right",
    "select",
    "set",
    "table",
    "then",
    "to",
    "true",
    "union",
    "unique",
    "update",
    "using",
    "values",
    "when",
    "where",
    "with",
];

fn snake_re() -> Option<&'static Regex> {
    static RE: OnceLock<Option<Regex>> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^[a-z][a-z0-9_]*$").ok())
        .as_ref()
}

/// 审计表名与列名：必须匹配 `snake_case`，且不得使用 SQL 保留字。
#[must_use]
pub fn audit_naming(db: &str, tables: &[TableMeta], cols: &[ColumnMeta]) -> Vec<Finding> {
    let mut out = Vec::new();
    for t in tables {
        if !snake_re().is_some_and(|re| re.is_match(&t.name)) {
            out.push(Finding::fail(db, &t.name, "", "NAME_TABLE", &t.name));
        }
        if RESERVED.contains(&t.name.to_lowercase().as_str()) {
            out.push(Finding::fail(db, &t.name, "", "RESERVED_TABLE", &t.name));
        }
    }
    for c in cols {
        if !snake_re().is_some_and(|re| re.is_match(&c.name)) {
            out.push(Finding::fail(db, &c.table, &c.name, "NAME_COLUMN", &c.name));
        }
        if RESERVED.contains(&c.name.to_lowercase().as_str()) {
            out.push(Finding::fail(
                db,
                &c.table,
                &c.name,
                "RESERVED_COLUMN",
                &c.name,
            ));
        }
    }
    out
}
