//! 全库审计报告（原 `audit_databases.py`，2026-12-02 Rust 化）。
//!
//! 审计 17 个功能库＋11 个代码仓库库＋4 个邮件合并库：表数、行数、存储版本、
//! 体积，并与 06 号文设计表集比对；输出人类可读报告。
//!
//! 与 Python 版等价：同一库清单与顺序、同 `information_schema.tables` 口径
//! （`table_schema='main'`、按表名排序）、同 `duckdb_databases().tags` 取
//! `storage_version`、同分组／明细／分布／汇总段落与列宽、同退出码（版本不一致 2）。
//! 差异：版本探测改读 `DuckDB` CLI 版本（Python 版读 duckdb 模块版本），二者在
//! 基线一致时同值。
#![expect(clippy::print_stdout, reason = "CLI 工具正常输出")]

use anyhow::Result;
use std::path::{Path, PathBuf};

use crate::duck::{cli_version, query_json, query_rows, quote_ident};

const FUNCTIONAL: &[(&str, &str)] = &[
    ("changelog", "01-项目管理/00-变更记录/changelog.duckdb"),
    ("sacred_sources", "02-sacred源材料/sacred_sources.duckdb"),
    (
        "phoronix_news",
        "03-原始史料库/01-代码仓库史料/01-数据库本体/phoronix_news.duckdb",
    ),
    (
        "资料数据库",
        "03-原始史料库/01-代码仓库史料/01-数据库本体/资料数据库.duckdb",
    ),
    ("original_sources", "03-原始史料库/original_sources.duckdb"),
    (
        "tuhs_wiki",
        "03-原始史料库/16-TUHS-Wiki史料/tuhs_wiki.duckdb",
    ),
    ("research_notes", "04-现代研究文献/research_notes.duckdb"),
    (
        "historical_claims",
        "04-现代研究文献/historical_claims.duckdb",
    ),
    ("causal_graph", "04-现代研究文献/causal_graph.duckdb"),
    (
        "references_fulltext",
        "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
    ),
    (
        "doubts_standalone",
        "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb",
    ),
    ("fact_checks", "07-事实核查记录/fact_checks.duckdb"),
    (
        "review_reports",
        "08-核查报告与多轮复核/review_reports.duckdb",
    ),
    ("cross_indexes", "10-交叉索引/cross_indexes.duckdb"),
    (
        "metadata_interfaces",
        "11-元数据接口/metadata_interfaces.duckdb",
    ),
];

const CODE_REPO: &[(&str, &str)] = &[
    (
        "freebsd",
        "03-原始史料库/01-代码仓库史料/02-FreeBSD/db/duckdb/freebsd.duckdb",
    ),
    (
        "netbsd",
        "03-原始史料库/01-代码仓库史料/03-NetBSD/db/duckdb/netbsd.duckdb",
    ),
    (
        "openbsd",
        "03-原始史料库/01-代码仓库史料/04-OpenBSD/db/duckdb/openbsd.duckdb",
    ),
    (
        "dragonfly",
        "03-原始史料库/01-代码仓库史料/05-DragonFlyBSD/db/duckdb/dragonfly.duckdb",
    ),
    (
        "openzfs",
        "03-原始史料库/01-代码仓库史料/06-OpenZFS/db/duckdb/openzfs.duckdb",
    ),
    (
        "bsd-derivatives",
        "03-原始史料库/01-代码仓库史料/07-BSD衍生项目/db/duckdb/bsd-derivatives.duckdb",
    ),
    (
        "illumos-gate",
        "03-原始史料库/01-代码仓库史料/08-跨项目对比/db/duckdb/illumos-gate.duckdb",
    ),
    (
        "openssh-apple",
        "03-原始史料库/01-代码仓库史料/08-跨项目对比/db/duckdb/openssh-apple.duckdb",
    ),
    (
        "openssh",
        "03-原始史料库/01-代码仓库史料/08-跨项目对比/db/duckdb/openssh.duckdb",
    ),
    (
        "darwin",
        "03-原始史料库/01-代码仓库史料/09-Darwin/db/duckdb/darwin.duckdb",
    ),
    (
        "linux-kernel",
        "03-原始史料库/01-代码仓库史料/10-LinuxKernel/db/duckdb/linux-kernel.duckdb",
    ),
];

const MAIL_MERGE: &[(&str, &str)] = &[
    (
        "openbsd_mail",
        "03-原始史料库/11-邮件列表史料/03-openbsd/duckdb/openbsd_mail.duckdb",
    ),
    (
        "dragonfly_mail",
        "03-原始史料库/11-邮件列表史料/04-dragonfly/duckdb/dragonfly_mail.duckdb",
    ),
    (
        "other-bsd_mail",
        "03-原始史料库/11-邮件列表史料/06-other-bsd/duckdb/other-bsd_mail.duckdb",
    ),
    (
        "usenet_mail",
        "03-原始史料库/11-邮件列表史料/07-usenet/duckdb/usenet_mail.duckdb",
    ),
];

#[derive(Default)]
struct DbReport {
    name: String,
    label: &'static str,
    exists: bool,
    error: Option<String>,
    size_mb: f64,
    storage_version: String,
    table_count: usize,
    total_rows: i64,
    tables: Vec<(String, Option<i64>)>,
}

fn thousands(n: i64) -> String {
    let neg = n < 0;
    let s = n.abs().to_string();
    let mut out = String::new();
    for (i, ch) in s.chars().enumerate() {
        if i > 0 && (s.len() - i) % 3 == 0 {
            out.push(',');
        }
        out.push(ch);
    }
    if neg { format!("-{out}") } else { out }
}

fn audit_db(root: &Path, name: &str, rel: &str, label: &'static str) -> DbReport {
    let full: PathBuf = root.join(rel);
    let mut r = DbReport {
        name: name.to_string(),
        label,
        storage_version: "unknown".into(),
        ..Default::default()
    };
    if !full.is_file() {
        r.error = Some("file not found".into());
        return r;
    }
    r.exists = true;

    let names = match query_rows(
        &full,
        "SELECT table_name FROM information_schema.tables WHERE table_schema='main' ORDER BY table_name",
    ) {
        Ok(rows) => rows
            .iter()
            .filter_map(|v| {
                v.as_object()
                    .and_then(|o| o.get("table_name"))
                    .and_then(|x| x.as_str())
                    .map(str::to_string)
            })
            .collect::<Vec<_>>(),
        Err(e) => {
            r.error = Some(format!("{e:#}").chars().take(150).collect());
            return r;
        }
    };

    // 一条 SQL 批量计数；失败则逐表回退（标记 error，与 Python 版容错一致）。
    let mut counts: Vec<Option<i64>> = Vec::with_capacity(names.len());
    if names.is_empty() {
        // 无表
    } else {
        let parts: Vec<String> = names
            .iter()
            .map(|t| {
                format!(
                    "SELECT '{}' AS table_name, (SELECT COUNT(*) FROM {}) AS row_count",
                    t.replace('\'', "''"),
                    quote_ident(t)
                )
            })
            .collect();
        match query_rows(&full, &parts.join(" UNION ALL ")) {
            Ok(rows) => {
                for v in &rows {
                    let n = v
                        .as_object()
                        .and_then(|o| o.get("row_count"))
                        .and_then(serde_json::Value::as_i64);
                    counts.push(n);
                }
                counts.resize(names.len(), None);
            }
            Err(_) => {
                for t in &names {
                    let one = query_rows(
                        &full,
                        &format!("SELECT COUNT(*) AS row_count FROM {}", quote_ident(t)),
                    )
                    .ok()
                    .and_then(|rows| {
                        rows.first().and_then(|v| {
                            v.as_object()
                                .and_then(|o| o.get("row_count"))
                                .and_then(serde_json::Value::as_i64)
                        })
                    });
                    counts.push(one);
                }
            }
        }
    }

    r.storage_version = query_json(
        &full,
        "SELECT tags FROM duckdb_databases() WHERE database_name = current_database()",
    )
    .ok()
    .and_then(|v| {
        v.as_array()
            .and_then(|a| a.first())
            .and_then(|row| row.as_object())
            .and_then(|o| o.get("tags"))
            .and_then(|t| t.get("storage_version"))
            .and_then(|s| s.as_str())
            .map(str::to_string)
    })
    .unwrap_or_else(|| "unknown".into());

    r.size_mb = std::fs::metadata(&full).map_or(0.0, |m| {
        (m.len() as f64 / 1_048_576.0 * 10.0).round() / 10.0
    });
    r.table_count = names.len();
    for (t, c) in names.iter().zip(counts.iter()) {
        if let Some(n) = c {
            r.total_rows += n;
        }
        r.tables.push((t.clone(), *c));
    }
    r
}

fn py_list(items: &[String]) -> String {
    if items.is_empty() {
        "[]".to_string()
    } else {
        format!("['{}']", items.join("', '"))
    }
}

pub fn run(root: &Path, skip_version_check: bool) -> Result<u8> {
    if skip_version_check {
        println!("[INFO] duckdb 版本探测已跳过（--skip-version-check）");
    } else {
        let expected = crate::baseline_version(root)?;
        let actual = cli_version()?;
        let fp = crate::paths::baseline_path(root);
        if actual != expected {
            println!(
                "[FAIL] duckdb 版本不一致：实际 {actual}／期望 {expected}（基线 {}）",
                fp.display()
            );
            println!(
                "       混版本会使存储格式（v64／v69）与判据假设分裂；确认后重装或经 ADR 变更基线。"
            );
            return Ok(2);
        }
        println!("[INFO] duckdb 版本 {actual} 与基线一致（{}）", fp.display());
    }

    let mut results: Vec<DbReport> = Vec::new();
    for (n, p) in FUNCTIONAL {
        results.push(audit_db(root, n, p, "functional"));
    }
    for (n, p) in CODE_REPO {
        results.push(audit_db(root, n, p, "code_repo"));
    }
    for (n, p) in MAIL_MERGE {
        results.push(audit_db(root, n, p, "mail_merge"));
    }

    println!("{}", "=".repeat(80));
    println!("DATABASE AUDIT REPORT");
    println!("{}", "=".repeat(80));

    for (label, title) in [
        ("functional", "12+ Functional DBs"),
        ("code_repo", "11 Code Repo DBs"),
        ("mail_merge", "4 Mail Merge DBs"),
    ] {
        let group: Vec<&DbReport> = results.iter().filter(|r| r.label == label).collect();
        println!("\n--- {title} ({} total) ---", group.len());
        println!(
            "{:<25} {:<7} {:<10} {:<12} {:<8} {:<15}",
            "Name", "Exists", "Size(MB)", "StorVer", "Tables", "Rows"
        );
        println!("{}", "-".repeat(90));
        for r in group {
            if let Some(e) = &r.error {
                let short: String = e.chars().take(50).collect();
                println!(
                    "{:<25} {:<7} {:<10} {:<12} {:<8} {:<15} {}",
                    r.name,
                    if r.exists { "YES" } else { "NO" },
                    "N/A",
                    "N/A",
                    "N/A",
                    "N/A",
                    short
                );
            } else {
                println!(
                    "{:<25} {:<7} {:<10} {:<12} {:<8} {:<15}",
                    r.name,
                    "YES",
                    format!("{:.1}", r.size_mb),
                    r.storage_version,
                    r.table_count,
                    r.total_rows
                );
            }
        }
    }

    // 存储版本分布
    let mut buckets: std::collections::BTreeMap<String, Vec<String>> = Default::default();
    for r in &results {
        if r.exists && r.error.is_none() {
            buckets
                .entry(r.storage_version.clone())
                .or_default()
                .push(r.name.clone());
        }
    }
    println!("\n--- Storage Version Distribution ---");
    for (v, mut names) in buckets {
        names.sort();
        let joined: String = names.join(", ").chars().take(100).collect();
        println!("  {v:<14} {:>3} 库  {joined}", names.len());
    }

    let key_dbs = [
        "historical_claims",
        "causal_graph",
        "original_sources",
        "research_notes",
        "cross_indexes",
        "metadata_interfaces",
        "review_reports",
        "fact_checks",
        "doubts_standalone",
        "references_fulltext",
        "sacred_sources",
        "changelog",
    ];
    println!("\n{}", "=".repeat(80));
    println!("KEY DB TABLE DETAILS");
    println!("{}", "=".repeat(80));
    for r in &results {
        if key_dbs.contains(&r.name.as_str()) && !r.tables.is_empty() {
            println!(
                "\n{} ({} tables, {} rows, {:.1} MB):",
                r.name, r.table_count, r.total_rows, r.size_mb
            );
            for (t, c) in &r.tables {
                match c {
                    Some(n) => println!("  {t:<40} {:>12} rows", thousands(*n)),
                    None => println!("  {t:<40} {:>12} rows", "error"),
                }
            }
        }
    }

    // historical_claims vs 06 号文设计
    println!("\n{}", "=".repeat(80));
    println!("HISTORICAL_CLAIMS SCHEMA vs 06号文 DESIGN");
    println!("{}", "=".repeat(80));
    if let Some(hc) = results
        .iter()
        .find(|r| r.name == "historical_claims" && !r.tables.is_empty())
    {
        let actual: std::collections::BTreeSet<&str> =
            hc.tables.iter().map(|(t, _)| t.as_str()).collect();
        let design: std::collections::BTreeSet<&str> = [
            "raw_source",
            "evidence",
            "claim",
            "entity",
            "chapter",
            "source_chapter",
            "source_period",
            "source_independence",
            "evidence_entity",
            "claim_evidence",
            "claim_entity",
            "claim_relation",
            "claim_period",
            "entity_relation",
            "entity_relation_type",
            "entity_type_class",
            "controlled_vocab",
            "historical_period",
            "controversy",
            "controversy_position",
            "interpretation",
            "interp_claim",
            "interp_evidence",
            "narrative_unit",
            "narrative_citation",
            "consistency_rule",
            "consistency_check",
            "provenance_history",
            "wording_gate_rule",
            "cross_ref",
            "schema_meta",
            "update_log",
        ]
        .into_iter()
        .collect();
        let missing: Vec<String> = design
            .difference(&actual)
            .map(ToString::to_string)
            .collect();
        let extra: Vec<String> = actual
            .difference(&design)
            .map(ToString::to_string)
            .collect();
        println!("  Design tables: {}", design.len());
        println!("  Actual tables: {}", actual.len());
        println!("  Matching: {}", design.intersection(&actual).count());
        println!(
            "  Missing from design: {} - {}",
            missing.len(),
            if missing.is_empty() {
                "NONE".to_string()
            } else {
                py_list(&missing)
            }
        );
        println!(
            "  Extra (not in design): {} - {}",
            extra.len(),
            if extra.is_empty() {
                "NONE".to_string()
            } else {
                py_list(&extra)
            }
        );
    }

    // causal_graph
    println!("\n{}", "=".repeat(80));
    println!("CAUSAL_GRAPH SCHEMA");
    println!("{}", "=".repeat(80));
    if let Some(cg) = results
        .iter()
        .find(|r| r.name == "causal_graph" && !r.tables.is_empty())
    {
        println!("  Tables: {}, Rows: {}", cg.tables.len(), cg.total_rows);
        for (t, c) in &cg.tables {
            match c {
                Some(n) => println!("  {t:<40} {:>12} rows", thousands(*n)),
                None => println!("  {t:<40} {:>12} rows", "error"),
            }
        }
    }

    // summary
    println!("\n{}", "=".repeat(80));
    println!("SUMMARY");
    println!("{}", "=".repeat(80));
    let existing: Vec<&DbReport> = results
        .iter()
        .filter(|r| r.exists && r.error.is_none())
        .collect();
    let missing = results.iter().filter(|r| !r.exists).count();
    let errored = results
        .iter()
        .filter(|r| r.exists && r.error.is_some())
        .count();
    let total_size: f64 = existing.iter().map(|r| r.size_mb).sum();
    let total_tables: usize = existing.iter().map(|r| r.table_count).sum();
    let total_rows: i64 = existing.iter().map(|r| r.total_rows).sum();
    println!("  Total DBs audited: {}", results.len());
    println!(
        "  Existing: {}, Missing: {missing}, Errored: {errored}",
        existing.len()
    );
    println!(
        "  Total size: {total_size:.1} MB ({:.2} GB)",
        total_size / 1024.0
    );
    println!("  Total tables: {total_tables}");
    println!("  Total rows: {}", thousands(total_rows));
    Ok(0)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn thousands_separates() {
        assert_eq!(thousands(0), "0");
        assert_eq!(thousands(999), "999");
        assert_eq!(thousands(1000), "1,000");
        assert_eq!(thousands(85007384), "85,007,384");
    }

    #[test]
    fn py_list_matches_python_repr() {
        assert_eq!(py_list(&[]), "[]");
        assert_eq!(py_list(&["a".to_string(), "b".to_string()]), "['a', 'b']");
    }

    #[test]
    fn db_lists_have_expected_sizes() {
        // 2026-12-21 审计 A4：两播客库已随 per-show 拆分退出工作区，从清单移除。
        assert_eq!(FUNCTIONAL.len(), 15);
        assert_eq!(CODE_REPO.len(), 11);
        assert_eq!(MAIL_MERGE.len(), 4);
    }
}
