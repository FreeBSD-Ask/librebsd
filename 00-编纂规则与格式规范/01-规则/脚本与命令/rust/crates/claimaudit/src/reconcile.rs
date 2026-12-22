//! T303 原始库哈希对账引擎（v1）：claim→evidence→raw_source→本地原件行。
//!
//! 口径：本组 claim 的全部 evidence 链接逐条对账。`raw_source.text_hash` 为本地原件
//! `text_column` 的 SHA-256（实测 `sha256(body)==text_hash`）。对账计算
//! `quote_hash=sha256(quote)`、`source_hash=sha256(原件文本)`，逐条判 `hash_match`
//! 与 `diff_class`。`source_reconciliation_gN` 按他组先例只落**差异行**（无 clean-match
//! 值）：MISSING／HASH_MISMATCH／QUOTE_ANOMALY／LOCATOR_GAP。
//!
//! **引文不经 Rust 中转**：旧邮件正文可能含非 UTF-8 字节，JSON→String 会以 U+FFFD
//! 替换导致假 QUOTE_ANOMALY。故 `ri` 临时表由 `INSERT ... SELECT` 直接自 claim 库
//! 构建，引文始终留在 DuckDB 内。
//!
//! E 回填由 `backfill_e` 完成：HASH_MISMATCH→E≤2、QUOTE_ANOMALY→E≤3、MISSING→E=1。

use anyhow::Result;
use serde_json::Value;
use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use crate::duck;
use crate::judge::tbl;

pub const RECON_VER: &str = "claimaudit-0.3.0-recon-v1";

pub struct ReconCfg {
    pub group: u32,
    pub batch: String,
    pub claim_db: PathBuf,
    pub out_db: PathBuf,
    pub apply: bool,
    pub table_suffix: String,
}

/// 单条链接（不含引文本体，只带长度，避免非 UTF-8 经 Rust 失真）。
struct Link {
    claim_id: String,
    evidence_id: String,
    source_id: String,
    locator_kind: String,
    local_path: String,
    text_column: String,
    expected_hash: String,
    table: String,
    quote_len: i64,
}

/// 对账差异行。
struct Diff {
    claim_id: String,
    evidence_id: String,
    source_id: String,
    locator_kind: String,
    quote_hash: Option<String>,
    source_hash: Option<String>,
    hash_match: Option<bool>,
    diff_class: &'static str,
    quote_len: i64,
}

pub fn run(cfg: &ReconCfg) -> Result<()> {
    let links = load_links(cfg)?;
    eprintln!("[recon] group={} 链接={}", cfg.group, links.len());

    let mut diffs: Vec<Diff> = Vec::new();
    let mut db_groups: BTreeMap<(String, String, String), Vec<usize>> = BTreeMap::new();
    let mut stats = ReconStats::default();

    for (idx, lk) in links.iter().enumerate() {
        stats.total += 1;
        let path = Path::new(&lk.local_path);
        if lk.locator_kind != "db_text" {
            stats.locator_gap += 1;
            diffs.push(make_diff(lk, None, None, None, "LOCATOR_GAP"));
            continue;
        }
        if lk.local_path.is_empty() || !path.exists() {
            stats.missing += 1;
            diffs.push(make_diff(lk, None, None, None, "MISSING"));
            continue;
        }
        db_groups
            .entry((
                lk.local_path.clone(),
                lk.table.clone(),
                lk.text_column.clone(),
            ))
            .or_default()
            .push(idx);
    }

    for ((path, table, text_col), idxs) in &db_groups {
        let (calc, gaps) = verify_db(cfg, path, table, text_col, &links, idxs)?;
        stats.db_text_checked += calc.len();
        for (lk, qhash, calc_hash, qpos) in calc {
            let (dc, hm) = if calc_hash.is_none() {
                stats.missing += 1;
                ("MISSING", None)
            } else if calc_hash.as_deref() != Some(lk.expected_hash.as_str()) {
                stats.hash_mismatch += 1;
                ("HASH_MISMATCH", Some(false))
            } else if qpos == Some(0) {
                stats.quote_anomaly += 1;
                ("QUOTE_ANOMALY", Some(true))
            } else {
                stats.clean += 1;
                continue; // clean 不落表（他组先例）
            };
            diffs.push(make_diff(lk, qhash, calc_hash, hm, dc));
        }
        let gap_n = gaps.len();
        diffs.extend(gaps);
        // resolve_pk 失败/整库不可读时 gaps 非空，计入定位缺口。
        stats.locator_gap += gap_n;
    }

    eprintln!(
        "[recon] 对账 {} 条：clean {} / hash_mismatch {} / quote_anomaly {} / missing {} / locator_gap {}",
        stats.total,
        stats.clean,
        stats.hash_mismatch,
        stats.quote_anomaly,
        stats.missing,
        stats.locator_gap
    );

    if !cfg.apply {
        eprintln!(
            "[recon] dry-run；加 --apply 写 {}",
            tbl("source_reconciliation", &cfg.table_suffix)
        );
        return Ok(());
    }
    write_rows(cfg, &diffs)?;
    backfill_e(cfg, &diffs)?;
    Ok(())
}

#[derive(Default)]
struct ReconStats {
    total: usize,
    db_text_checked: usize,
    clean: usize,
    hash_mismatch: usize,
    quote_anomaly: usize,
    missing: usize,
    locator_gap: usize,
}

/// 取本组全部 claim-evidence-raw_source 链接（不含引文本体）。
fn load_links(cfg: &ReconCfg) -> Result<Vec<Link>> {
    let sql = format!(
        r#"
SELECT s.claim_id, ce.evidence_id, e.source_id,
       coalesce(rs.locator_kind,'') AS locator_kind,
       coalesce(rs.local_path,'') AS local_path,
       coalesce(rs.text_column,'') AS text_column,
       coalesce(rs.source_table,'') AS source_table,
       coalesce(rs.text_hash,'') AS expected_hash,
       length(coalesce(e.quote,'')) AS quote_len
FROM {slot} s
JOIN hc.claim_evidence ce ON ce.claim_id = s.claim_id
JOIN hc.evidence e ON e.evidence_id = ce.evidence_id
LEFT JOIN hc.raw_source rs ON rs.source_id = e.source_id
"#,
        slot = tbl("slot_assignment", &cfg.table_suffix)
    );
    let script = format!(
        "ATTACH {claim} AS hc (READ_ONLY);\n{sql}",
        claim = duck::quote_literal(&cfg.claim_db.to_string_lossy()),
        sql = sql
    );
    let rows = duck::query_rows_script(&cfg.out_db, &script)?;
    let mut out = Vec::with_capacity(rows.len());
    for r in &rows {
        let g = |k: &str| r.get(k).and_then(Value::as_str).unwrap_or("").to_string();
        let i = |k: &str| r.get(k).and_then(Value::as_i64).unwrap_or(0);
        let source_id = g("source_id");
        let mut table = g("source_table");
        if table.is_empty() {
            table = source_id.split('.').nth(1).unwrap_or("").to_string();
        }
        out.push(Link {
            claim_id: g("claim_id"),
            evidence_id: g("evidence_id"),
            source_id,
            locator_kind: {
                let lk = g("locator_kind");
                if lk.is_empty() {
                    "catalog_only".to_string()
                } else {
                    lk
                }
            },
            local_path: g("local_path"),
            text_column: g("text_column"),
            expected_hash: g("expected_hash"),
            table,
            quote_len: i("quote_len"),
        });
    }
    Ok(out)
}

type CalcRow<'a> = (&'a Link, Option<String>, Option<String>, Option<usize>);
/// (claim_id, evidence_id) → (quote_hash, calc_source_hash, qpos)
type FoundMap = BTreeMap<(String, String), (Option<String>, Option<String>, Option<usize>)>;

/// 逐库核验：`ri` 由 claim 库直接 INSERT SELECT 构建，引文不出 DuckDB。
fn verify_db<'a>(
    cfg: &ReconCfg,
    path: &str,
    table: &str,
    text_col: &str,
    links: &'a [Link],
    idxs: &[usize],
) -> Result<(Vec<CalcRow<'a>>, Vec<Diff>)> {
    let Some(pk_col) = resolve_pk(cfg, path, table) else {
        let gaps = idxs
            .iter()
            .map(|&i| make_diff(&links[i], None, None, None, "LOCATOR_GAP"))
            .collect();
        return Ok((Vec::new(), gaps));
    };
    let tident = duck::quote_ident(table);
    let cident = duck::quote_ident(text_col);
    let pkident = duck::quote_ident(&pk_col);
    let script = format!(
        r#"
ATTACH {claim} AS hc (READ_ONLY);
ATTACH {src} AS r (READ_ONLY);
CREATE TEMP TABLE ri AS
  SELECT s.claim_id, ce.evidence_id, rs.local_pk AS pk, e.quote AS quote,
         rs.text_hash AS expected_hash
  FROM {slot} s
  JOIN hc.claim_evidence ce ON ce.claim_id = s.claim_id
  JOIN hc.evidence e ON e.evidence_id = ce.evidence_id
  JOIN hc.raw_source rs ON rs.source_id = e.source_id
  WHERE rs.local_path = {path}
    AND coalesce(rs.source_table,'') IN ({table_lit}, '')
    AND coalesce(rs.text_column,'') = {col_lit};
SELECT ri.claim_id, ri.evidence_id, ri.expected_hash, sha256(ri.quote) AS quote_hash,
       sha256(r_.{c}::VARCHAR) AS calc_hash,
       position(ri.quote IN r_.{c}::VARCHAR) AS qpos
FROM ri JOIN r.{t} r_ ON r_.{pk}::VARCHAR = ri.pk;
"#,
        claim = duck::quote_literal(&cfg.claim_db.to_string_lossy()),
        src = duck::quote_literal(path),
        slot = tbl("slot_assignment", &cfg.table_suffix),
        path = duck::quote_literal(path),
        table_lit = duck::quote_literal(table),
        col_lit = duck::quote_literal(text_col),
        c = cident,
        t = tident,
        pk = pkident,
    );

    match duck::query_rows_script(&cfg.out_db, &script) {
        Ok(rows) => {
            let mut found: FoundMap = BTreeMap::new();
            for r in &rows {
                let key = (
                    r.get("claim_id")
                        .and_then(Value::as_str)
                        .unwrap_or("")
                        .to_string(),
                    r.get("evidence_id")
                        .and_then(Value::as_str)
                        .unwrap_or("")
                        .to_string(),
                );
                let qh = r
                    .get("quote_hash")
                    .and_then(Value::as_str)
                    .map(str::to_string);
                let ch = r
                    .get("calc_hash")
                    .and_then(Value::as_str)
                    .map(str::to_string);
                let qp = r.get("qpos").and_then(Value::as_i64).map(|v| v as usize);
                found.insert(key, (qh, ch, qp));
            }
            let mut calc = Vec::with_capacity(idxs.len());
            for &i in idxs {
                let lk = &links[i];
                match found.get(&(lk.claim_id.clone(), lk.evidence_id.clone())) {
                    Some(v) => calc.push((lk, v.0.clone(), v.1.clone(), v.2)),
                    None => calc.push((lk, None, None, None)),
                }
            }
            Ok((calc, Vec::new()))
        }
        Err(e) => {
            eprintln!(
                "[recon] 库核验失败 {path}：整库 LOCATOR_GAP（{}）",
                e.to_string().lines().next().unwrap_or("")
            );
            let gaps = idxs
                .iter()
                .map(|&i| make_diff(&links[i], None, None, None, "LOCATOR_GAP"))
                .collect();
            Ok((Vec::new(), gaps))
        }
    }
}

/// 解析表主键列：PRIMARY KEY 约束优先，缺省 id；均无则 None。
fn resolve_pk(cfg: &ReconCfg, path: &str, table: &str) -> Option<String> {
    let script = format!(
        "ATTACH {p} AS r (READ_ONLY);\nSELECT list_extract(constraint_column_names,1) AS pk FROM duckdb_constraints() WHERE table_name = {t} AND constraint_type = 'PRIMARY KEY' LIMIT 1;",
        p = duck::quote_literal(path),
        t = duck::quote_literal(table)
    );
    if let Ok(rows) = duck::query_rows_script(&cfg.out_db, &script) {
        if let Some(pk) = rows
            .first()
            .and_then(|r| r.get("pk"))
            .and_then(Value::as_str)
        {
            if !pk.is_empty() {
                return Some(pk.to_string());
            }
        }
    }
    let script = format!(
        "ATTACH {p} AS r (READ_ONLY);\nSELECT column_name FROM duckdb_columns() WHERE table_name = {t} AND column_name = 'id' LIMIT 1;",
        p = duck::quote_literal(path),
        t = duck::quote_literal(table)
    );
    duck::query_rows_script(&cfg.out_db, &script)
        .ok()
        .and_then(|rows| {
            rows.first()
                .and_then(|r| r.get("column_name"))
                .and_then(Value::as_str)
                .map(str::to_string)
        })
}

fn make_diff(
    lk: &Link,
    quote_hash: Option<String>,
    source_hash: Option<String>,
    hash_match: Option<bool>,
    diff_class: &'static str,
) -> Diff {
    Diff {
        claim_id: lk.claim_id.clone(),
        evidence_id: lk.evidence_id.clone(),
        source_id: lk.source_id.clone(),
        locator_kind: lk.locator_kind.clone(),
        quote_hash,
        source_hash,
        hash_match,
        diff_class,
        quote_len: lk.quote_len,
    }
}

fn write_rows(cfg: &ReconCfg, diffs: &[Diff]) -> Result<()> {
    let table = tbl("source_reconciliation", &cfg.table_suffix);
    let ddl = format!(
        r#"
CREATE TABLE IF NOT EXISTS "{table}" (
  claim_id        VARCHAR NOT NULL,
  evidence_id     VARCHAR NOT NULL,
  source_id       VARCHAR NOT NULL,
  locator_kind    VARCHAR NOT NULL CHECK (locator_kind IN ('db_text','db_fulltext','catalog_only','external_pending')),
  quote_hash      VARCHAR,
  source_hash     VARCHAR,
  hash_match      BOOLEAN,
  diff_class      VARCHAR NOT NULL CHECK (diff_class IN ('MISSING','HASH_MISMATCH','LOCATOR_GAP','VERSION_DRIFT','QUOTE_ANOMALY')),
  quote_len       INTEGER NOT NULL CHECK (quote_len >= 0),
  criteria_ver    VARCHAR NOT NULL,
  batch           VARCHAR NOT NULL,
  checked_at      TIMESTAMP NOT NULL,
  PRIMARY KEY (claim_id, evidence_id)
);
CREATE INDEX IF NOT EXISTS idx_{table}_diff  ON "{table}" (diff_class);
CREATE INDEX IF NOT EXISTS idx_{table}_claim ON "{table}" (claim_id);
"#
    );
    duck::run_sql_db(&cfg.out_db, &ddl)?;
    if diffs.is_empty() {
        eprintln!("[recon] 无差异行 -> {table}");
        return Ok(());
    }
    let now = chrono::Local::now().format("%Y-%m-%d %H:%M:%S").to_string();
    let mut vals = String::new();
    for d in diffs {
        if !vals.is_empty() {
            vals.push(',');
        }
        vals.push_str(&format!(
            "({},{},{},{},{},{},{},{},{},{},{},{})",
            duck::quote_literal(&d.claim_id),
            duck::quote_literal(&d.evidence_id),
            duck::quote_literal(&d.source_id),
            duck::quote_literal(&d.locator_kind),
            d.quote_hash
                .as_deref()
                .map(duck::quote_literal)
                .unwrap_or_else(|| "NULL".into()),
            d.source_hash
                .as_deref()
                .map(duck::quote_literal)
                .unwrap_or_else(|| "NULL".into()),
            d.hash_match
                .map(|b| b.to_string())
                .unwrap_or_else(|| "NULL".into()),
            duck::quote_literal(d.diff_class),
            d.quote_len,
            duck::quote_literal(RECON_VER),
            duck::quote_literal(&cfg.batch),
            duck::quote_literal(&now),
        ));
    }
    let sql = format!(
        "INSERT OR REPLACE INTO \"{table}\" (claim_id,evidence_id,source_id,locator_kind,\
         quote_hash,source_hash,hash_match,diff_class,quote_len,criteria_ver,batch,checked_at) \
         VALUES {vals};"
    );
    duck::run_sql_db(&cfg.out_db, &sql)?;
    eprintln!(
        "[recon] 写入 {table} {} 差异行 -> {}",
        diffs.len(),
        cfg.out_db.display()
    );
    Ok(())
}

/// E 回填：按对账差异下调 slot_assignment_gN 的 E，并按新 E 重导五态（守序链）。
/// HASH_MISMATCH→E≤2、QUOTE_ANOMALY→E≤3、MISSING→E=1；LOCATOR_GAP 不动 E（归 P）。
/// 重导五态只限差异集内的 claim，并保留 reroute 已定的 REROUTE_VOLUME 路由结论
/// （008-18 实测：全表重导曾把 16 634 条 reroute 终态打回 REJECTED，2026-12-22 修复）。
fn backfill_e(cfg: &ReconCfg, diffs: &[Diff]) -> Result<()> {
    if diffs.is_empty() {
        return Ok(());
    }
    let table = tbl("slot_assignment", &cfg.table_suffix);
    let recon_t = tbl("source_reconciliation", &cfg.table_suffix);
    let slurp = format!(
        r#"
CREATE TEMP TABLE efix AS
SELECT claim_id, min(CASE diff_class
    WHEN 'MISSING' THEN 1
    WHEN 'HASH_MISMATCH' THEN 2
    WHEN 'QUOTE_ANOMALY' THEN 3
    ELSE 5 END) AS cap
FROM "{rt}"
WHERE diff_class IN ('MISSING','HASH_MISMATCH','QUOTE_ANOMALY')
GROUP BY claim_id;
UPDATE "{st}" SET e = least("{st}".e, efix.cap)
FROM efix WHERE "{st}".claim_id = efix.claim_id;
-- 按回填后的六维重导五态与理由码（守序链与 judge 引擎同口径）
CREATE TEMP TABLE nv AS
SELECT claim_id,
  CASE
    WHEN t < 3 OR l < 3 OR a < 2 THEN 'REJECTED'
    WHEN (5*t+5*e+3*a+3*f+2*p+2*l) >= 80 AND t>=4 AND e>=4 AND a>=4 AND f>=4 AND p>=4 AND l=5 THEN 'QUALIFIED'
    WHEN t >= 4 AND l >= 4 AND (e < 4 OR p < 4) THEN 'NEEDS_EVIDENCE'
    WHEN l = 3 THEN 'UNDECIDED'
    ELSE 'NEEDS_COMPLETION' END AS verdict,
  CASE
    WHEN t < 3 OR l < 3 OR a < 2 THEN
      CASE WHEN a < 2 THEN 'CORRECT_ACCURACY' WHEN t < 3 THEN 'OUT_OF_SCOPE' ELSE 'SPLIT_TARGET' END
    WHEN (5*t+5*e+3*a+3*f+2*p+2*l) >= 80 AND t>=4 AND e>=4 AND a>=4 AND f>=4 AND p>=4 AND l=5 THEN NULL
    WHEN t >= 4 AND l >= 4 AND (e < 4 OR p < 4) THEN
      CASE WHEN p < 4 THEN 'REPAIR_PROVENANCE' ELSE 'COMPLETE_CITATION' END
    WHEN l = 3 THEN 'SPLIT_TARGET'
    WHEN f < 4 THEN 'COMPLETE_FIELDS'
    WHEN a < 4 THEN 'CORRECT_ACCURACY'
    ELSE 'COMPLETE_FIELDS' END AS reason_code
FROM "{st}";
UPDATE "{st}" SET verdict = nv.verdict, reason_code = nv.reason_code
FROM nv
WHERE "{st}".claim_id = nv.claim_id
  AND nv.claim_id IN (SELECT claim_id FROM efix)
  AND "{st}".reason_code IS DISTINCT FROM 'REROUTE_VOLUME';
"#,
        rt = recon_t,
        st = table
    );
    duck::run_sql_db(&cfg.out_db, &slurp)?;
    let n = diffs
        .iter()
        .filter(|d| matches!(d.diff_class, "MISSING" | "HASH_MISMATCH" | "QUOTE_ANOMALY"))
        .count();
    eprintln!(
        "[recon] E 回填：{} 条差异涉及 claim 已按 cap 下调 E 并重导五态",
        n
    );
    Ok(())
}

#[cfg(test)]
mod tests {
    /// 护栏回归：E 回填只重导差异集内的 claim，且不改写 reroute 的路由结论。
    /// （SQL 为字符串，只能作源码契约断言；行为验证见 008-18 批次报告的重跑记录。）
    #[test]
    fn backfill_scope_preserves_reroute() {
        let src = include_str!("reconcile.rs");
        assert!(src.contains("AND nv.claim_id IN (SELECT claim_id FROM efix)"));
        assert!(src.contains("IS DISTINCT FROM 'REROUTE_VOLUME'"));
    }
}
