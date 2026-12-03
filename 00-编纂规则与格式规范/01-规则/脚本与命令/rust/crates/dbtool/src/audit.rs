use anyhow::Result;
use db_gates::{
    ColumnMeta, ConstraintMeta, ContractDoc, Finding, Level, OrphanRow, TableMeta, VocabRow,
};
use serde_json::Value;
use std::collections::BTreeSet;
use std::fs;
use std::path::Path;

use crate::catalog;
use crate::duck::{quote_ident, quote_literal, run_sql_stdin};
use crate::paths::contracts_dir;
use crate::registry::{db_name, scan_dbs};

#[derive(Clone, Copy, PartialEq, Eq, clap::ValueEnum)]
pub enum What {
    Naming,
    Types,
    Metadata,
    Orphans,
    SchemaContract,
    Vocab,
    Guard,
    GuardWrite,
    GuardAll,
    GuardReset,
    GuardPath,
    All,
}

pub struct GateInput<'a> {
    pub tables: &'a [TableMeta],
    pub cols: &'a [ColumnMeta],
    pub constraints: &'a [ConstraintMeta],
    pub contract: Option<&'a ContractDoc>,
    pub orphans: &'a [OrphanRow],
    pub vocab: &'a [VocabRow],
}

impl What {
    pub fn gate(self, db: &str, inp: &GateInput<'_>) -> Vec<Finding> {
        let GateInput {
            tables,
            cols,
            constraints,
            contract,
            orphans,
            vocab,
        } = *inp;
        match self {
            What::Naming => db_gates::naming::audit_naming(db, tables, cols),
            What::Types => db_gates::types::audit_types(db, cols),
            What::Metadata => db_gates::metadata::audit_metadata(db, tables, cols),
            What::Orphans => db_gates::audit_orphans(db, tables, cols, orphans),
            What::SchemaContract => {
                db_gates::audit_schema_contract(db, tables, cols, constraints, contract)
            }
            What::Vocab => db_gates::audit_vocab(db, tables, cols, vocab),
            What::Guard => Vec::new(),
            What::GuardWrite => Vec::new(),
            What::GuardAll => Vec::new(),
            What::GuardReset => Vec::new(),
            What::GuardPath => Vec::new(),
            What::All => {
                let mut out = db_gates::naming::audit_naming(db, tables, cols);
                out.extend(db_gates::types::audit_types(db, cols));
                out.extend(db_gates::metadata::audit_metadata(db, tables, cols));
                out.extend(db_gates::audit_orphans(db, tables, cols, orphans));
                out.extend(db_gates::audit_schema_contract(
                    db,
                    tables,
                    cols,
                    constraints,
                    contract,
                ));
                out.extend(db_gates::audit_vocab(db, tables, cols, vocab));
                out
            }
        }
    }
}

fn load_contract(root: &Path, name: &str, rel: &str, duplicated: bool) -> Option<ContractDoc> {
    let stem = crate::contract::stem_for(name, rel, duplicated);
    let p = contracts_dir(root).join(format!("{stem}.json"));
    let text = fs::read_to_string(p).ok()?;
    serde_json::from_str(&text).ok()
}

fn json_array(text: &str) -> Vec<Value> {
    let v: Value = serde_json::from_str(text.trim()).unwrap_or(Value::Null);
    v.as_array().cloned().unwrap_or_default()
}

/// 追加式审计/变更日志表：其 `*_id` 列记录写入当时的引用，父行后续重编号或删除属历史
/// 既成事实，不应作孤儿回连（整表跳过）。语义通用，不针对具体库。
fn is_audit_log(table: &str) -> bool {
    table == "update_log" || table.ends_with("_update_log")
}

/// 已知哨兵值的 _id 列豁免（精确到 表+列，只排除已知合法形态的行）。
///
/// dbtool 的孤儿门禁以 `<x>_id → <x>s.id` 启发式枚举逻辑外键；但少数表把 `_id` 列
/// **超用**为哨兵值／批次标签，blanket 启发式会误报。豁免只排除哨兵行，真正的外键
/// 损坏仍会捕获——一旦行脱离哨兵形态（如章节落地后 status 不再是 'outline'），重新纳入检查。
///
/// 依据（2026-12-02 全库实跑后逐组核证，均为误报）：
/// - `terminology_index.file_id='0'`：跨文件通用 BSD 术语（pkgsrc/pledge/WireGuard…）
///   有意不绑定单一源文件，'0' 即“非文件级”哨兵。
/// - `chapter_metadata.file_id`（status='outline'）：大纲预登记占位行尚未落地到具体
///   文件，file_id 被复用为批次标签（如 'outline-20261129'）；落地后 status 变更、
///   file_id 必须回连真实文件，届时会重新纳入检查。
/// - `episodes.source_id='youtube_channel'`：播客源类别 slug 哨兵，非 sources.id 引用。
/// - `source_info.episode_id`：**双键列**——当存在对应期数时回连 `episodes.id`（数字串），
///   否则存 YouTube 视频 ID（11 字符）作为下载日志键。仅数字串列入 `episodes.id` 检查，
///   非数字串（视频 ID）不属该外键域；数字串的真实断链仍会捕获。
fn orphan_sentinel_exemption(table: &str, column: &str) -> Option<&'static str> {
    match (table, column) {
        ("terminology_index", "file_id") => Some(" AND t.file_id <> '0'"),
        ("chapter_metadata", "file_id") => Some(" AND t.status <> 'outline'"),
        ("episodes", "source_id") => Some(" AND t.source_id <> 'youtube_channel'"),
        ("source_info", "episode_id") => Some(" AND regexp_matches(t.episode_id, '^[0-9]+$')"),
        _ => None,
    }
}

fn compute_orphans(db: &Path, cat: &catalog::Catalog) -> Vec<OrphanRow> {
    let tables: BTreeSet<&str> = cat.tables.iter().map(|t| t.name.as_str()).collect();
    let with_id: BTreeSet<&str> = cat
        .cols
        .iter()
        .filter(|c| c.name == "id")
        .map(|c| c.table.as_str())
        .collect();
    let mut parts = Vec::new();
    for t in &cat.tables {
        // 追加式审计/变更日志整表跳过：其 *_id 记录写入当时引用，父行后续删除属历史既成事实
        if is_audit_log(&t.name) {
            continue;
        }
        for c in cat.cols.iter().filter(|c| c.table == t.name) {
            let Some(base) = c.name.strip_suffix("_id") else {
                continue;
            };
            if base.is_empty() || c.name == "id" {
                continue;
            }
            let mut candidate = None;
            for cand in [base.to_string(), format!("{base}s"), format!("{base}es")] {
                if tables.contains(cand.as_str())
                    && with_id.contains(cand.as_str())
                    && cand != "ref_code_value"
                    && cand != t.name
                {
                    candidate = Some(cand);
                    break;
                }
            }
            let Some(ref_table) = candidate else {
                continue;
            };
            let has_flag = cat
                .cols
                .iter()
                .any(|c| c.table == t.name && c.name == "orphan_source");
            let flag_clause = if has_flag {
                " AND NOT coalesce(t.orphan_source, false)"
            } else {
                ""
            };
            let exempt_clause = orphan_sentinel_exemption(&t.name, &c.name).unwrap_or("");
            // 空串是“未关联”的 NULL 语义等价物，非有效外键值，一律跳过（通用规则）
            parts.push(format!(
                "SELECT {} AS tbl, {} AS col, {} AS ref, count(*) AS n FROM {} t \
                 WHERE t.{} IS NOT NULL AND t.{} <> ''{}{} AND NOT EXISTS \
                 (SELECT 1 FROM {} r WHERE r.id = t.{})",
                quote_literal(&t.name),
                quote_literal(&c.name),
                quote_literal(&ref_table),
                quote_ident(&t.name),
                quote_ident(&c.name),
                quote_ident(&c.name),
                flag_clause,
                exempt_clause,
                quote_ident(&ref_table),
                quote_ident(&c.name)
            ));
        }
    }
    if parts.is_empty() {
        return Vec::new();
    }
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\n{};\n",
        quote_literal(&crate::backup::win_path(db)),
        parts.join(" UNION ALL ")
    );
    let Ok(text) = run_sql_stdin(&sql, true) else {
        return Vec::new();
    };
    json_array(&text)
        .iter()
        .filter_map(|r| {
            Some(OrphanRow {
                table: r.get("tbl")?.as_str()?.to_string(),
                column: r.get("col")?.as_str()?.to_string(),
                ref_table: r.get("ref")?.as_str()?.to_string(),
                count: r.get("n")?.as_i64()?,
            })
        })
        .filter(|r| r.count > 0)
        .collect()
}

fn compute_vocab(db: &Path, cat: &catalog::Catalog) -> Vec<VocabRow> {
    let has_rcv = cat.tables.iter().any(|t| t.name == "ref_code_value");
    if !has_rcv {
        return Vec::new();
    }
    let path = crate::backup::win_path(db);
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\nSELECT list_id, code FROM ref_code_value ORDER BY 1,2;\n",
        quote_literal(&path)
    );
    let Ok(text) = run_sql_stdin(&sql, true) else {
        return Vec::new();
    };
    let mut codes: std::collections::BTreeMap<String, BTreeSet<String>> =
        std::collections::BTreeMap::new();
    for r in json_array(&text) {
        let list = r.get("list_id").and_then(Value::as_str).unwrap_or("");
        let code = r.get("code").and_then(Value::as_str).unwrap_or("");
        if !list.is_empty() && !code.is_empty() {
            codes
                .entry(list.to_string())
                .or_default()
                .insert(code.to_string());
        }
    }
    let mut parts = Vec::new();
    for (list_id, vals) in &codes {
        if vals.is_empty() {
            continue;
        }
        let in_list = vals
            .iter()
            .map(|v| quote_literal(v))
            .collect::<Vec<_>>()
            .join(", ");
        for t in &cat.tables {
            if t.name == "ref_code_value" {
                continue;
            }
            for c in cat
                .cols
                .iter()
                .filter(|c| c.table == t.name && c.name == list_id.as_str())
            {
                let col = quote_ident(&c.name);
                parts.push(format!(
                    "SELECT {} AS list_id, {} AS tbl, {} AS col, CAST(t.{} AS VARCHAR) AS v \
                     FROM {} t WHERE t.{} IS NOT NULL AND CAST(t.{} AS VARCHAR) NOT IN ({})",
                    quote_literal(list_id),
                    quote_literal(&t.name),
                    quote_literal(&c.name),
                    col,
                    quote_ident(&t.name),
                    col,
                    col,
                    in_list
                ));
            }
        }
    }
    if parts.is_empty() {
        return Vec::new();
    }
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\n{};\n",
        quote_literal(&path),
        parts.join(" UNION ALL ")
    );
    let Ok(text) = run_sql_stdin(&sql, true) else {
        return Vec::new();
    };
    let mut out: std::collections::BTreeMap<(String, String, String), Vec<String>> =
        std::collections::BTreeMap::new();
    for r in json_array(&text) {
        let list = r.get("list_id").and_then(Value::as_str).unwrap_or("");
        let tbl = r.get("tbl").and_then(Value::as_str).unwrap_or("");
        let col = r.get("col").and_then(Value::as_str).unwrap_or("");
        let v = r.get("v").and_then(Value::as_str).unwrap_or("");
        out.entry((list.to_string(), tbl.to_string(), col.to_string()))
            .or_default()
            .push(v.to_string());
    }
    out.into_iter()
        .map(|((list_id, table, column), mut bad)| {
            bad.sort();
            bad.dedup();
            bad.truncate(20);
            VocabRow {
                table,
                column,
                list_id,
                bad_values: bad,
            }
        })
        .collect()
}

fn guard_state(root: &Path) -> Value {
    fs::read_to_string(root.join("12-数据库备份/claimdb_guard_state.json"))
        .ok()
        .and_then(|s| serde_json::from_str(&s).ok())
        .unwrap_or_else(|| serde_json::json!({"claims": {}, "dbs": {}, "v": 1}))
}

/// 门禁头部披露：库存储版本（只认 `duckdb_databases().tags`，不读文件头偏移）与 CLI 引擎版本。
fn guard_tags(db: &Path) -> Result<(String, String)> {
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nSELECT tags FROM duckdb_databases() \
         WHERE database_name='m';\n",
        quote_literal(&crate::backup::win_path(db))
    );
    let text = run_sql_stdin(&sql, true)?;
    let v: Value = serde_json::from_str(text.trim()).unwrap_or(Value::Null);
    let tags = v
        .as_array()
        .and_then(|a| a.first())
        .and_then(|r| r.get("tags"))
        .cloned()
        .unwrap_or(Value::Null);
    let sv = tags
        .get("storage_version")
        .and_then(Value::as_str)
        .unwrap_or("?")
        .to_string();
    let eng = crate::duck::cli_version().unwrap_or_else(|_| "?".to_string());
    Ok((sv, eng))
}

fn guard_resolve(root: &Path, name: &str) -> Result<std::path::PathBuf> {
    for db in scan_dbs(root) {
        if db_name(&db) == name {
            return Ok(db);
        }
    }
    anyhow::bail!("未找到数据库：{name}")
}

fn guard_has_claims(db: &Path) -> Result<bool> {
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\nSELECT table_name, column_name FROM information_schema.columns \
         WHERE table_schema='main' AND table_name='evidence' AND column_name='fact_text';\n",
        quote_literal(&crate::backup::win_path(db))
    );
    let text = run_sql_stdin(&sql, true)?;
    let v: Value = serde_json::from_str(text.trim()).unwrap_or(Value::Null);
    Ok(v.as_array().map(|a| !a.is_empty()).unwrap_or(false))
}

fn guard_claims_stats(db: &Path) -> Result<Value> {
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\nSELECT\n\
         (SELECT count(*) FROM evidence) AS rows,\n\
         (SELECT count(*) FROM (SELECT fact_text FROM evidence GROUP BY 1)) AS fact_distinct,\n\
         (SELECT coalesce(max(c),0) FROM (SELECT count(*) c FROM evidence GROUP BY fact_text)) AS top_fact,\n\
         (SELECT coalesce(max(c),0) FROM (SELECT count(*) c FROM evidence GROUP BY updated_at)) AS top_upd;\n",
        quote_literal(&crate::backup::win_path(db))
    );
    let text = run_sql_stdin(&sql, true)?;
    let v: Value = serde_json::from_str(text.trim()).unwrap_or(Value::Null);
    Ok(v.as_array()
        .and_then(|a| a.first())
        .cloned()
        .unwrap_or(Value::Null))
}

fn guard_generic_stats(db: &Path) -> Result<Value> {
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\nSELECT table_schema, table_name \
         FROM information_schema.tables \
         WHERE table_schema NOT IN ('information_schema','pg_catalog') \
         ORDER BY 1,2;\n",
        quote_literal(&crate::backup::win_path(db))
    );
    let text = run_sql_stdin(&sql, true)?;
    let v: Value = serde_json::from_str(text.trim()).unwrap_or(Value::Null);
    let tables: Vec<(String, String)> = v
        .as_array()
        .into_iter()
        .flatten()
        .filter_map(|r| {
            let schema = r.get("table_schema")?.as_str()?.to_string();
            let name = r.get("table_name")?.as_str()?.to_string();
            Some((schema, name))
        })
        .collect();
    if tables.is_empty() {
        return Ok(serde_json::json!({"total_rows": 0, "tables": {}}));
    }
    let parts: Vec<String> = tables
        .iter()
        .map(|(schema, name)| {
            let key = if schema == "main" {
                name.clone()
            } else {
                format!("{schema}.{name}")
            };
            let qual = if schema == "main" {
                quote_ident(name)
            } else {
                format!("{}.{}", quote_ident(schema), quote_ident(name))
            };
            format!(
                "SELECT {} AS t, count(*) AS n FROM {}",
                quote_literal(&key),
                qual
            )
        })
        .collect();
    let sql = format!(
        "ATTACH {} AS m (READ_ONLY);\nUSE m;\n{};\n",
        quote_literal(&crate::backup::win_path(db)),
        parts.join(" UNION ALL ")
    );
    let text = run_sql_stdin(&sql, true)?;
    let v: Value = serde_json::from_str(text.trim()).unwrap_or(Value::Null);
    let mut tables = serde_json::Map::new();
    let mut total = 0i64;
    for r in v.as_array().into_iter().flatten() {
        let t = r.get("t").and_then(Value::as_str).unwrap_or("").to_string();
        let n = r.get("n").and_then(Value::as_i64).unwrap_or(0);
        total += n;
        tables.insert(t, serde_json::json!(n));
    }
    Ok(serde_json::json!({"total_rows": total, "tables": tables}))
}

fn guard_claims_verdict(stats: &Value, state: &Value) -> (String, Vec<String>) {
    let rows = stats.get("rows").and_then(Value::as_i64).unwrap_or(0);
    let fact_distinct = stats
        .get("fact_distinct")
        .and_then(Value::as_i64)
        .unwrap_or(0);
    let top_fact = stats.get("top_fact").and_then(Value::as_i64).unwrap_or(0);
    let top_upd = stats.get("top_upd").and_then(Value::as_i64).unwrap_or(0);
    let fact_pct = if rows > 0 {
        top_fact as f64 / rows as f64
    } else {
        0.0
    };
    let upd_pct = if rows > 0 {
        top_upd as f64 / rows as f64
    } else {
        0.0
    };
    let mut verdict = 0;
    let mut reasons = Vec::new();
    if fact_pct > 0.25 {
        verdict = 2;
        reasons.push(format!(
            "S1 fact_text 单值集中 {:.1}% > 25%（广播形态高危）",
            fact_pct * 100.0
        ));
    } else if fact_pct > 0.05 {
        verdict = verdict.max(1);
        reasons.push(format!(
            "S1 fact_text 单值集中 {:.1}% > 5%（需人工目验）",
            fact_pct * 100.0
        ));
    }
    let old = state.get("claims");
    if let Some(sd) = old
        .and_then(|c| c.get("fact_distinct"))
        .and_then(Value::as_i64)
    {
        if sd > 0 && (fact_distinct as f64) < sd as f64 * 0.5 {
            verdict = 2;
            reasons.push(format!(
                "S2 fact_text distinct 骤降 {} < 快照 {} × 0.5",
                fact_distinct, sd
            ));
        }
    }
    if upd_pct > 0.5 {
        verdict = 2;
        reasons.push(format!(
            "S3 updated_at 单值集中 {:.1}% > 50%（全表同刻写入特征）",
            upd_pct * 100.0
        ));
    }
    if let Some(sr) = old.and_then(|c| c.get("rows")).and_then(Value::as_i64) {
        if sr > 0 && (rows as f64) < sr as f64 * 0.9 {
            verdict = 2;
            reasons.push(format!("S4 evidence 行数骤降 {} < 快照 {} × 0.9", rows, sr));
        }
    }
    if reasons.is_empty() {
        reasons.push("S1—S4 绝对判据与快照比值均通过".to_string());
    }
    (["PASS", "WARN", "FAIL"][verdict].to_string(), reasons)
}

fn guard_generic_verdict(name: &str, stats: &Value, state: &Value) -> (String, Vec<String>) {
    let total = stats.get("total_rows").and_then(Value::as_i64).unwrap_or(0);
    let tables = stats.get("tables").and_then(Value::as_object);
    let mut verdict = 0;
    let mut reasons = Vec::new();
    if let Some(prev) = state.get("dbs").and_then(|d| d.get(name)) {
        if let Some(pt) = prev.get("tables").and_then(Value::as_object) {
            let missing: Vec<&str> = pt
                .keys()
                .filter(|t| !tables.map(|x| x.contains_key(*t)).unwrap_or(false))
                .map(String::as_str)
                .take(5)
                .collect();
            if !missing.is_empty() {
                verdict = 2;
                reasons.push(format!("G1 表消失：{}", missing.join("、")));
            }
        }
        if let Some(pr) = prev.get("total_rows").and_then(Value::as_i64) {
            if pr > 0 && (total as f64) < pr as f64 * 0.9 {
                verdict = 2;
                reasons.push(format!("G2 总行数骤降 {} < 快照 {} × 0.9", total, pr));
            }
        }
    }
    if reasons.is_empty() {
        reasons.push(format!(
            "表 {} 张、总行数 {}",
            tables.map(|t| t.len()).unwrap_or(0),
            total
        ));
    }
    (["PASS", "WARN", "FAIL"][verdict].to_string(), reasons)
}

fn run_guard(
    root: &Path,
    db_filter: Option<&str>,
    json: bool,
    write: bool,
    force: bool,
) -> Result<i32> {
    let Some(name) = db_filter else {
        anyhow::bail!("audit guard 需要 --db <库名>")
    };
    let db = guard_resolve(root, name)?;
    let state = guard_state(root);
    let (verdict, reasons, stats) = if guard_has_claims(&db)? {
        let s = guard_claims_stats(&db)?;
        let (v, r) = guard_claims_verdict(&s, &state);
        (v, r, s)
    } else {
        let s = guard_generic_stats(&db)?;
        let (v, r) = guard_generic_verdict(name, &s, &state);
        (v, r, s)
    };
    if json {
        println!(
            "{}",
            serde_json::to_string_pretty(&serde_json::json!({
                "db": name,
                "verdict": verdict,
                "reasons": reasons,
                "stats": stats,
            }))?
        );
    } else {
        println!("== dbtool audit guard · {name} ==");
        if let Ok((sv, eng)) = guard_tags(&db) {
            println!("  存储版本={sv}  引擎={eng}");
        }
        if let (Some(rows), Some(fd), Some(tf), Some(tu)) = (
            stats.get("rows").and_then(Value::as_i64),
            stats.get("fact_distinct").and_then(Value::as_i64),
            stats.get("top_fact").and_then(Value::as_i64),
            stats.get("top_upd").and_then(Value::as_i64),
        ) {
            println!(
                "  行数={rows}  distinct={fd}  单值占比={:.4}%  updated_at 单值占比={:.4}%",
                if rows > 0 {
                    tf as f64 / rows as f64 * 100.0
                } else {
                    0.0
                },
                if rows > 0 {
                    tu as f64 / rows as f64 * 100.0
                } else {
                    0.0
                }
            );
        }
        for r in &reasons {
            println!("  - {r}");
        }
        println!("  裁决: {verdict}");
    }
    if verdict == "FAIL" && !force {
        return Ok(1);
    }
    if force {
        println!("  [强制] 跳过 FAIL 拦截，按当前状态重置基线");
    }
    if write {
        let generic = guard_generic_stats(&db)?;
        let mut next = state.clone();
        if !next.get("claims").map(Value::is_object).unwrap_or(false) {
            next["claims"] = serde_json::json!({});
        }
        if !next.get("dbs").map(Value::is_object).unwrap_or(false) {
            next["dbs"] = serde_json::json!({});
        }
        if let (Some(rows), Some(fd), Some(tf), Some(tu)) = (
            stats.get("rows").and_then(Value::as_i64),
            stats.get("fact_distinct").and_then(Value::as_i64),
            stats.get("top_fact").and_then(Value::as_i64),
            stats.get("top_upd").and_then(Value::as_i64),
        ) {
            next["claims"] = serde_json::json!({
                "rows": rows,
                "fact_distinct": fd,
                "fact_max_pct": if rows > 0 { tf as f64 / rows as f64 } else { 0.0 },
                "upd_max_pct": if rows > 0 { tu as f64 / rows as f64 } else { 0.0 },
            });
        }
        next["dbs"][name] = serde_json::json!({
            "total_rows": generic.get("total_rows").and_then(Value::as_i64).unwrap_or(0),
            "tables": generic.get("tables").cloned().unwrap_or_else(|| serde_json::json!({})),
            "at": chrono::Local::now().format("%Y-%m-%dT%H:%M:%S").to_string(),
        });
        next["updated_at"] =
            serde_json::json!(chrono::Local::now().format("%Y-%m-%dT%H:%M:%S").to_string());
        fs::write(
            root.join("12-数据库备份/claimdb_guard_state.json"),
            serde_json::to_string_pretty(&next)? + "\n",
        )?;
        println!("  快照已刷新 -> 12-数据库备份/claimdb_guard_state.json");
    }
    Ok(0)
}

fn run_guard_path(root: &Path, path_arg: &str, json: bool) -> Result<i32> {
    let raw = std::path::PathBuf::from(path_arg);
    let db = if raw.is_file() {
        raw
    } else {
        root.join(path_arg)
    };
    if !db.is_file() {
        anyhow::bail!("文件不存在：{path_arg}");
    }
    let sha = crate::backup::sha256_of(&db)?;
    let state_dir = root.join("script/_claimdb_guard_path_state");
    fs::create_dir_all(&state_dir)?;
    let state_file = state_dir.join(format!("{sha}.json"));
    let state: Value = fs::read_to_string(&state_file)
        .ok()
        .and_then(|s| serde_json::from_str(&s).ok())
        .unwrap_or_else(|| serde_json::json!({"claims": {}, "dbs": {}, "v": 1}));
    let label = db.file_name().and_then(|s| s.to_str()).unwrap_or(path_arg);
    let (verdict, reasons, stats, is_claims) = if guard_has_claims(&db)? {
        let s = guard_claims_stats(&db)?;
        let (v, r) = guard_claims_verdict(&s, &state);
        (v, r, s, true)
    } else {
        let s = guard_generic_stats(&db)?;
        let (v, r) = guard_generic_verdict(label, &s, &state);
        (v, r, s, false)
    };
    if json {
        println!(
            "{}",
            serde_json::to_string_pretty(&serde_json::json!({
                "db": label,
                "sha256": sha,
                "baseline": state_file.exists(),
                "verdict": verdict,
                "reasons": reasons,
                "stats": stats,
            }))?
        );
    } else {
        println!("== dbtool audit guard-path · {label} ==");
        if let Ok((sv, eng)) = guard_tags(&db) {
            println!("  存储版本={sv}  引擎={eng}");
        }
        println!(
            "  文件 SHA-256={sha}  基线={}",
            if state_file.exists() {
                "已有"
            } else {
                "首次（仅绝对判据）"
            }
        );
        for r in &reasons {
            println!("  - {r}");
        }
        println!("  裁决: {verdict}");
    }
    if verdict == "FAIL" {
        return Ok(1);
    }
    let mut next = state.clone();
    if is_claims {
        if let (Some(rows), Some(fd), Some(tf), Some(tu)) = (
            stats.get("rows").and_then(Value::as_i64),
            stats.get("fact_distinct").and_then(Value::as_i64),
            stats.get("top_fact").and_then(Value::as_i64),
            stats.get("top_upd").and_then(Value::as_i64),
        ) {
            next["claims"] = serde_json::json!({
                "rows": rows,
                "fact_distinct": fd,
                "fact_max_pct": if rows > 0 { tf as f64 / rows as f64 } else { 0.0 },
                "upd_max_pct": if rows > 0 { tu as f64 / rows as f64 } else { 0.0 },
            });
        }
    } else {
        if !next.get("dbs").map(Value::is_object).unwrap_or(false) {
            next["dbs"] = serde_json::json!({});
        }
        next["dbs"][label] = serde_json::json!({
            "total_rows": stats.get("total_rows").and_then(Value::as_i64).unwrap_or(0),
            "tables": stats.get("tables").cloned().unwrap_or_else(|| serde_json::json!({})),
            "at": chrono::Local::now().format("%Y-%m-%dT%H:%M:%S").to_string(),
        });
    }
    next["updated_at"] =
        serde_json::json!(chrono::Local::now().format("%Y-%m-%dT%H:%M:%S").to_string());
    fs::write(&state_file, serde_json::to_string_pretty(&next)? + "\n")?;
    if !json {
        println!("  绑定快照已刷新 -> {}", state_file.display());
    }
    Ok(0)
}

type GuardRow = (String, String, Vec<String>, Value);

fn run_guard_all(root: &Path, json: bool) -> Result<i32> {
    let state = guard_state(root);
    let jobs: Vec<(&str, &str)> = crate::backup::SCOPE
        .iter()
        .map(|(name, rel)| (*name, *rel))
        .collect();
    let results = crate::duck::parallel_map(
        jobs,
        crate::duck::worker_count().min(4),
        |(name, rel)| -> Result<Option<GuardRow>> {
            let db = root.join(rel.replace('\\', "/"));
            if !db.is_file() {
                return Ok(None);
            }
            let stats = guard_generic_stats(&db)?;
            let (verdict, reasons) = guard_generic_verdict(name, &stats, &state);
            Ok(Some((name.to_string(), verdict, reasons, stats)))
        },
    );
    let mut rows = Vec::new();
    let mut fails = 0;
    for r in results {
        let Some((name, verdict, reasons, stats)) = r? else {
            continue;
        };
        if verdict == "FAIL" {
            fails += 1;
        }
        if !json {
            println!(
                "  {:<24} {} 表 {} 行 {}",
                name,
                if verdict == "FAIL" { "FAIL" } else { "OK  " },
                stats
                    .get("tables")
                    .and_then(Value::as_object)
                    .map(|m| m.len())
                    .unwrap_or(0),
                stats.get("total_rows").and_then(Value::as_i64).unwrap_or(0)
            );
            if verdict == "FAIL" {
                for reason in &reasons {
                    println!("        - {reason}");
                }
            }
        }
        rows.push(serde_json::json!({
            "db": name,
            "verdict": verdict,
            "reasons": reasons,
            "stats": stats,
        }));
    }
    if json {
        println!("{}", serde_json::to_string_pretty(&rows)?);
    }
    if fails > 0 {
        println!("== 裁决: FAIL（{fails} 库）——修复前禁写 ==");
        return Ok(1);
    }
    if !json {
        println!("== 裁决: PASS（{} 库）==", rows.len());
    }
    let mut next = state.clone();
    if !next.get("dbs").map(Value::is_object).unwrap_or(false) {
        next["dbs"] = serde_json::json!({});
    }
    for row in &rows {
        let name = row.get("db").and_then(Value::as_str).unwrap_or("");
        let stats = row.get("stats").cloned().unwrap_or(Value::Null);
        next["dbs"][name] = serde_json::json!({
            "total_rows": stats.get("total_rows").and_then(Value::as_i64).unwrap_or(0),
            "tables": stats.get("tables").cloned().unwrap_or_else(|| serde_json::json!({})),
            "at": chrono::Local::now().format("%Y-%m-%dT%H:%M:%S").to_string(),
        });
    }
    next["updated_at"] =
        serde_json::json!(chrono::Local::now().format("%Y-%m-%dT%H:%M:%S").to_string());
    fs::write(
        root.join("12-数据库备份/claimdb_guard_state.json"),
        serde_json::to_string_pretty(&next)? + "\n",
    )?;
    Ok(0)
}

pub fn run(root: &Path, what: What, db_filter: Option<&str>, json: bool) -> Result<i32> {
    if matches!(what, What::Guard | What::GuardWrite | What::GuardReset) {
        return run_guard(
            root,
            db_filter,
            json,
            matches!(what, What::GuardWrite | What::GuardReset),
            matches!(what, What::GuardReset),
        );
    }
    if matches!(what, What::GuardAll) {
        return run_guard_all(root, json);
    }
    if matches!(what, What::GuardPath) {
        let Some(path) = db_filter else {
            anyhow::bail!("audit guard-path 需要 --db <库文件路径>")
        };
        return run_guard_path(root, path, json);
    }
    let mut findings = Vec::new();
    let counts = crate::contract::stem_counts(root);
    let dbs: Vec<std::path::PathBuf> = scan_dbs(root)
        .into_iter()
        .filter(|db| db_filter.map(|only| db_name(db) == only).unwrap_or(true))
        .collect();
    let per_db = crate::duck::parallel_map(
        dbs,
        crate::duck::worker_count(),
        |db| -> Result<Vec<Finding>> {
            let name = db_name(&db);
            let rel = db
                .strip_prefix(root)
                .unwrap_or(&db)
                .to_string_lossy()
                .replace('\\', "/");
            let cat = catalog::load(&db)?;
            let contract = load_contract(
                root,
                &name,
                &rel,
                counts.get(&name).copied().unwrap_or(0) > 1,
            );
            let orphans = if matches!(what, What::Orphans | What::All) {
                compute_orphans(&db, &cat)
            } else {
                Vec::new()
            };
            let vocab = if matches!(what, What::Vocab | What::All) {
                compute_vocab(&db, &cat)
            } else {
                Vec::new()
            };
            Ok(what.gate(
                &name,
                &GateInput {
                    tables: &cat.tables,
                    cols: &cat.cols,
                    constraints: &cat.constraints,
                    contract: contract.as_ref(),
                    orphans: &orphans,
                    vocab: &vocab,
                },
            ))
        },
    );
    for row in per_db {
        findings.extend(row?);
    }
    if json {
        println!("{}", serde_json::to_string_pretty(&findings)?);
    } else {
        for f in &findings {
            let level = match f.level {
                Level::Fail => "FAIL",
                Level::Warn => "WARN",
            };
            println!(
                "{}\t{}\t{}\t{}\t{}\t{}",
                level, f.db, f.table, f.column, f.code, f.detail
            );
        }
        println!("[SUMMARY] {} 项", findings.len());
    }
    let failed = findings.iter().any(|f| f.level == Level::Fail);
    Ok(if failed { 1 } else { 0 })
}

#[cfg(test)]
mod guard_tests {
    use super::*;
    use serde_json::json;

    fn claims(rows: i64, distinct: i64, top_fact: i64, top_upd: i64) -> Value {
        json!({
            "rows": rows,
            "fact_distinct": distinct,
            "top_fact": top_fact,
            "top_upd": top_upd,
        })
    }

    #[test]
    fn s1_broadcast_fails() {
        let (v, _) = guard_claims_verdict(&claims(100, 100, 30, 0), &json!({"claims": {}}));
        assert_eq!(v, "FAIL");
    }

    #[test]
    fn s2_distinct_drop_fails() {
        let (v, _) = guard_claims_verdict(
            &claims(100, 10, 1, 0),
            &json!({"claims": {"fact_distinct": 100, "rows": 100}}),
        );
        assert_eq!(v, "FAIL");
    }

    #[test]
    fn s4_rows_drop_fails() {
        let (v, _) = guard_claims_verdict(
            &claims(50, 50, 1, 0),
            &json!({"claims": {"fact_distinct": 50, "rows": 100}}),
        );
        assert_eq!(v, "FAIL");
    }

    #[test]
    fn claims_clean_passes() {
        let (v, _) = guard_claims_verdict(
            &claims(1000, 999, 1, 10),
            &json!({"claims": {"fact_distinct": 999, "rows": 1000}}),
        );
        assert_eq!(v, "PASS");
    }

    #[test]
    fn s3_same_timestamp_fails() {
        let (v, _) = guard_claims_verdict(&claims(100, 100, 1, 60), &json!({"claims": {}}));
        assert_eq!(v, "FAIL");
    }

    #[test]
    fn g1_missing_table_fails() {
        let stats = json!({"total_rows": 10, "tables": {"a": 10}});
        let state = json!({"dbs": {"x": {"total_rows": 10, "tables": {"a": 10, "b": 0}}}});
        let (v, _) = guard_generic_verdict("x", &stats, &state);
        assert_eq!(v, "FAIL");
    }

    #[test]
    fn generic_clean_passes() {
        let stats = json!({"total_rows": 10, "tables": {"a": 10}});
        let state = json!({"dbs": {"x": {"total_rows": 10, "tables": {"a": 10}}}});
        let (v, _) = guard_generic_verdict("x", &stats, &state);
        assert_eq!(v, "PASS");
    }

    #[test]
    fn g2_rows_drop_fails() {
        let stats = json!({"total_rows": 50, "tables": {"a": 50}});
        let state = json!({"dbs": {"x": {"total_rows": 100, "tables": {"a": 100}}}});
        let (v, _) = guard_generic_verdict("x", &stats, &state);
        assert_eq!(v, "FAIL");
    }

    #[test]
    fn orphan_exemption_known_sentinels() {
        assert_eq!(
            orphan_sentinel_exemption("terminology_index", "file_id"),
            Some(" AND t.file_id <> '0'")
        );
        assert_eq!(
            orphan_sentinel_exemption("chapter_metadata", "file_id"),
            Some(" AND t.status <> 'outline'")
        );
        assert_eq!(
            orphan_sentinel_exemption("episodes", "source_id"),
            Some(" AND t.source_id <> 'youtube_channel'")
        );
        assert_eq!(
            orphan_sentinel_exemption("source_info", "episode_id"),
            Some(" AND regexp_matches(t.episode_id, '^[0-9]+$')")
        );
    }

    #[test]
    fn orphan_exemption_unknown_column_not_exempt() {
        assert_eq!(orphan_sentinel_exemption("person_records", "file_id"), None);
        assert_eq!(
            orphan_sentinel_exemption("terminology_index", "other_id"),
            None
        );
    }

    #[test]
    fn audit_log_tables_skipped() {
        assert!(is_audit_log("update_log"));
        assert!(is_audit_log("reference_update_log"));
        assert!(!is_audit_log("files"));
        assert!(!is_audit_log("messages"));
    }
}
