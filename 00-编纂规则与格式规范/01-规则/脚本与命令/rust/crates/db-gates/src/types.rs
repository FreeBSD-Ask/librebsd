use regex::Regex;
use std::sync::OnceLock;

use crate::model::{ColumnMeta, Finding};

fn date_re() -> Option<&'static Regex> {
    static RE: OnceLock<Option<Regex>> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"(?i)(^|_)(date|time|year|month|day|timestamp|at)($|_)").ok()
    })
    .as_ref()
}

fn num_re() -> Option<&'static Regex> {
    static RE: OnceLock<Option<Regex>> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(
            r"(?i)(duration|size|count|score|offset|page|length|bytes|number|index|seconds|minutes|amount|total|sum|avg)",
        )
        .ok()
    })
    .as_ref()
}

fn bool_re() -> Option<&'static Regex> {
    static RE: OnceLock<Option<Regex>> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(
            r"(?i)^(is_|has_|can_|allow_|banned|first_hand|contemporary|active|deleted|enabled|verified|reviewed)",
        )
        .ok()
    })
    .as_ref()
}

/// 审计列类型选择：日期/数值列不应存成 VARCHAR，布尔列不应存成整数。
#[must_use]
pub fn audit_types(db: &str, cols: &[ColumnMeta]) -> Vec<Finding> {
    let mut out = Vec::new();
    for c in cols {
        if c.data_type == "VARCHAR" && date_re().is_some_and(|re| re.is_match(&c.name)) {
            out.push(Finding::warn(db, &c.table, &c.name, "TEXT_DATE", &c.name));
        }
        if c.data_type == "VARCHAR"
            && num_re().is_some_and(|re| re.is_match(&c.name))
            && !c.name.ends_with("_id")
        {
            out.push(Finding::warn(db, &c.table, &c.name, "TEXT_NUM", &c.name));
        }
        if matches!(c.data_type.as_str(), "BIGINT" | "INTEGER" | "SMALLINT")
            && bool_re().is_some_and(|re| re.is_match(&c.name))
        {
            out.push(Finding::warn(db, &c.table, &c.name, "BOOL_INT", &c.name));
        }
    }
    out
}
