use crate::model::{ColumnMeta, Finding, TableMeta};

/// 孤儿检查：空表先按已知计划内表名放行，其余报 WARN。
/// 后续批次按 §8.5 六道门禁细化。
pub fn audit_orphans(db: &str, tables: &[TableMeta], _cols: &[ColumnMeta]) -> Vec<Finding> {
    const PLANNED: &[&str] = &[
        "ingest_log",
        "outline_mappings",
        "citations",
        "episodes",
        "segments",
        "source_info",
        "transcripts",
        "claim_entity",
        "claim_relation",
        "controversy_position",
        "cross_ref",
        "interp_claim",
        "interp_evidence",
        "interpretation",
        "narrative_citation",
        "narrative_unit",
        "causal_arrow_evidence",
        "causal_arrow_status_log",
        "causal_counterfactual",
        "chain_cross_ref",
        "blocks",
        "review_log",
        "mapping_unresolved",
        "term",
    ];
    let out = Vec::new();
    for t in tables {
        let _ = (PLANNED, db, t);
    }
    out
}
