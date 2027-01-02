use regex::Regex;
use std::sync::OnceLock;

use crate::model::{ColumnMeta, Finding};

fn date_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"(?i)(^|_)(date|time|year|month|day|timestamp|at)($|_)").expect("date regex")
    })
}

fn num_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(
            r"(?i)(duration|size|count|score|offset|page|length|bytes|number|index|seconds|minutes|amount|total|sum|avg)",
        )
        .expect("num regex")
    })
}

fn bool_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(
            r"(?i)^(is_|has_|can_|allow_|banned|first_hand|contemporary|active|deleted|enabled|verified|reviewed)",
        )
        .expect("bool regex")
    })
}

#[must_use]
pub fn audit_types(db: &str, cols: &[ColumnMeta]) -> Vec<Finding> {
    let mut out = Vec::new();
    for c in cols {
        if c.data_type == "VARCHAR" && date_re().is_match(&c.name) {
            out.push(Finding::warn(db, &c.table, &c.name, "TEXT_DATE", &c.name));
        }
        if c.data_type == "VARCHAR" && num_re().is_match(&c.name) && !c.name.ends_with("_id") {
            out.push(Finding::warn(db, &c.table, &c.name, "TEXT_NUM", &c.name));
        }
        if matches!(c.data_type.as_str(), "BIGINT" | "INTEGER" | "SMALLINT")
            && bool_re().is_match(&c.name)
        {
            out.push(Finding::warn(db, &c.table, &c.name, "BOOL_INT", &c.name));
        }
    }
    out
}
