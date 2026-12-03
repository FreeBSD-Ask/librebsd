//! 第十五件门禁：人物库语义完整性（原 `audit_person_bio_integrity.py`，2026-12-02 Rust 化）。
//!
//! 对象：`10-交叉索引/cross_indexes.duckdb` 的 `person_bio_research` 表（全表）。
//! 判据（行级，违例即 FAIL 并列 person_id）：
//!   P1 sources     非空且为合法 JSON 数组（每行须载明一手／二手来源）
//!   P2 doubt_flags 非空且为合法 JSON 数组（显式 `[]` 亦算非空——须声明「无」）
//!   P3 check_date  非空（最近核查日期）
//!   P4 priority    非空且 ∈ {P0,P1,P2,P3}
//!
//! 存量豁免（显式登记，非免检）：`scope_tag='outline-legacy'` 或无 `research_round`
//! 的老批次行记 INFO 不 FAIL（其 sources 为自由文本、priority 未分级，系 R5 前工作流形态）；
//! 新工作流行（R5 起）强制。库不存在时 SKIP（退出码 0），与 Python 版同。

use anyhow::Result;
use serde_json::Value;
use std::collections::BTreeSet;
use std::path::Path;

use crate::duck::query_rows;

const PRIO: [&str; 4] = ["P0", "P1", "P2", "P3"];

struct Row {
    pid: String,
    name: String,
    sources: Option<String>,
    doubt: Option<String>,
    check_date: Option<String>,
    prio: Option<String>,
    scope: String,
    rround: String,
}

fn text(v: Option<&Value>) -> Option<String> {
    match v {
        Some(Value::String(s)) => Some(s.clone()),
        Some(Value::Null) | None => None,
        Some(other) => Some(other.to_string()),
    }
}

fn is_legacy(scope: &str, rround: &str) -> bool {
    scope == "outline-legacy" || rround.is_empty()
}

/// 四判据；返回违例说明（空 = 合规）。
fn check_row(r: &Row) -> Vec<String> {
    let mut probs = Vec::new();

    match r
        .sources
        .as_deref()
        .map(str::trim)
        .filter(|s| !s.is_empty())
    {
        None => probs.push("P1 sources 空或非 JSON 数组".to_string()),
        Some(s) => match serde_json::from_str::<Value>(s) {
            Ok(Value::Array(a)) if !a.is_empty() => {}
            Ok(_) => probs.push("P1 sources 空或非 JSON 数组".to_string()),
            Err(_) => probs.push("P1 sources 非 JSON".to_string()),
        },
    }

    match r.doubt.as_deref().map(str::trim).filter(|s| !s.is_empty()) {
        None => probs.push("P2 doubt_flags 空（须显式 [] 声明）".to_string()),
        Some(s) => match serde_json::from_str::<Value>(s) {
            Ok(Value::Array(_)) => {}
            Ok(_) => probs.push("P2 doubt_flags 非 JSON 数组".to_string()),
            Err(_) => probs.push("P2 doubt_flags 非 JSON".to_string()),
        },
    }

    if r.check_date
        .as_deref()
        .map(str::trim)
        .unwrap_or("")
        .is_empty()
    {
        probs.push("P3 check_date 空".to_string());
    }

    match r.prio.as_deref() {
        Some(p) if PRIO.contains(&p) => {}
        Some(p) => probs.push(format!("P4 priority 空或非法（{p:?}）")),
        None => probs.push("P4 priority 空或非法（None）".to_string()),
    }

    probs
}

pub fn run(root: &Path) -> Result<u8> {
    let db = root.join("10-交叉索引").join("cross_indexes.duckdb");
    if !db.is_file() {
        eprintln!("第十五件：SKIP（人物库不存在）");
        return Ok(0);
    }

    let rows = query_rows(
        &db,
        "select person_id, person_name, sources, doubt_flags, check_date, priority, \
         coalesce(scope_tag, '') as scope_tag, coalesce(research_round, '') as research_round \
         from person_bio_research order by person_id",
    )?;

    let mut total = 0usize;
    let mut legacy_n = 0usize;
    let mut bad: Vec<(String, String, Vec<String>)> = Vec::new();

    for row in &rows {
        let Some(obj) = row.as_object() else { continue };
        total += 1;
        let r = Row {
            pid: text(obj.get("person_id")).unwrap_or_default(),
            name: text(obj.get("person_name")).unwrap_or_default(),
            sources: text(obj.get("sources")),
            doubt: text(obj.get("doubt_flags")),
            check_date: text(obj.get("check_date")),
            prio: text(obj.get("priority")),
            scope: text(obj.get("scope_tag")).unwrap_or_default(),
            rround: text(obj.get("research_round")).unwrap_or_default(),
        };
        if is_legacy(&r.scope, &r.rround) {
            legacy_n += 1;
            continue;
        }
        let probs = check_row(&r);
        if !probs.is_empty() {
            bad.push((r.pid, r.name, probs));
        }
    }

    println!(
        "第十五件·人物库语义完整性：person_bio_research 全表 {total} 行（存量豁免 {legacy_n} 行记 INFO；新工作流行 {} 行强制）",
        total - legacy_n
    );
    if !bad.is_empty() {
        for (pid, name, probs) in &bad {
            println!("  ❌ {pid}（{name}）：{}", probs.join("；"));
        }
        eprintln!("第十五件：FAIL（{} 行违例）", bad.len());
        return Ok(1);
    }
    println!("第十五件：PASS（sources／doubt_flags／check_date／priority 四判据 0 违例）");
    Ok(0)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn row(
        sources: Option<&str>,
        doubt: Option<&str>,
        date: Option<&str>,
        prio: Option<&str>,
    ) -> Row {
        Row {
            pid: "p".into(),
            name: "n".into(),
            sources: sources.map(str::to_string),
            doubt: doubt.map(str::to_string),
            check_date: date.map(str::to_string),
            prio: prio.map(str::to_string),
            scope: "c10-restored".into(),
            rround: "R5".into(),
        }
    }

    #[test]
    fn compliant_row_passes() {
        let r = row(
            Some(r#"[{"type":"一手","ref":"x"}]"#),
            Some("[]"),
            Some("2026-10-06"),
            Some("P2"),
        );
        assert!(check_row(&r).is_empty());
    }

    #[test]
    fn four_defects_are_caught() {
        let r = row(None, None, None, Some("P9"));
        let p = check_row(&r);
        assert_eq!(p.len(), 4, "{p:?}");
        assert!(p.iter().any(|x| x.starts_with("P1")));
        assert!(p.iter().any(|x| x.starts_with("P2")));
        assert!(p.iter().any(|x| x.starts_with("P3")));
        assert!(p.iter().any(|x| x.starts_with("P4")));
    }

    #[test]
    fn non_array_json_is_rejected() {
        let r = row(Some("{}"), Some("\"x\""), Some("d"), Some("P1"));
        let p = check_row(&r);
        assert!(p.iter().any(|x| x.contains("P1 sources 空或非 JSON 数组")));
        assert!(p.iter().any(|x| x.contains("P2 doubt_flags 非 JSON 数组")));
    }

    #[test]
    fn empty_array_sources_is_rejected_but_doubt_empty_array_ok() {
        let r = row(Some("[]"), Some("[]"), Some("d"), Some("P0"));
        let p = check_row(&r);
        assert_eq!(p.len(), 1);
        assert!(p[0].starts_with("P1"));
    }

    #[test]
    fn legacy_rows_are_skipped() {
        assert!(is_legacy("outline-legacy", "R5"));
        assert!(is_legacy("c10-restored", ""));
        assert!(!is_legacy("c10-restored", "R5"));
    }
}
