//! 第六件门禁：大纲注入块「证据等级」标注审计（原 `audit_evidence_level_labels.py`，
//! 2026-12-02 Rust 化）。
//!
//! 用途：审计 `05-卷册大纲/` 全部 `.md` 中注入块头的
//! `（证据等级：Lx，来源：`db.table.id`）` 标注是否与其引用项的真实等级一致。
//! 凡引用 `historical_claims.duckdb.claim` 者严格核验（`claim.evidence_level` 为逐条真值）；
//! 其余来源库无逐条等级字段者仅作族内分布报告，不作 PASS/FAIL 判定。
//!
//! 判定：FAIL（退出码 1）＝任一块头等级 ≠ 所引 claim 真实等级，或所引 claim 号不存在；
//! INFO（不影响退出码）＝非 claim 来源族族内等级单一且样本 ≥50。
//!
//! 与 Python 版等价：同两条正则、同 claim 真值来源、同阈值、同退出码；差异仅在
//! tie-break 排序（本版对计数相同者按名称定序，Python 按插入序）。

use anyhow::{Context, Result, bail};
use regex::Regex;
use std::collections::{BTreeMap, HashMap};
use std::fs;
use std::path::{Path, PathBuf};

use crate::duck::{quote_literal, run_sql_stdin};

pub fn run(root: &Path, verbose: bool) -> Result<u8> {
    let outline = root.join("05-卷册大纲");
    let hc = root
        .join("04-现代研究文献")
        .join("historical_claims.duckdb");
    if !outline.is_dir() {
        bail!("找不到大纲目录：{}", outline.display());
    }
    if !hc.is_file() {
        bail!("找不到 claim 库：{}", hc.display());
    }

    let hdr = Regex::new(r"（证据等级：(L[0-9])，来源：`([a-zA-Z0-9\-_]+)\.duckdb\.([^`]+)`")?;
    let claim_hdr =
        Regex::new(r"（证据等级：(L[0-9])，来源：`historical_claims\.duckdb\.claim\.([^`]+)`")?;

    let mut files: Vec<PathBuf> = walkdir::WalkDir::new(&outline)
        .into_iter()
        .filter_map(|e| e.ok())
        .filter(|e| e.file_type().is_file())
        .map(|e| e.path().to_path_buf())
        .filter(|p| p.extension().is_some_and(|x| x == "md"))
        .collect();
    files.sort();

    // 族内分布：db -> level -> count
    let mut fam: BTreeMap<String, BTreeMap<String, usize>> = BTreeMap::new();
    // claim 引用： (文件, claim 号, 标签)
    let mut refs: Vec<(PathBuf, String, String)> = Vec::new();

    for path in &files {
        let txt = match fs::read(path) {
            Ok(bytes) => String::from_utf8_lossy(&bytes).to_string(),
            Err(_) => continue,
        };
        for c in hdr.captures_iter(&txt) {
            *fam
                .entry(c[2].to_string())
                .or_default()
                .entry(c[1].to_string())
                .or_insert(0) += 1;
        }
        for c in claim_hdr.captures_iter(&txt) {
            refs.push((path.clone(), c[2].to_string(), c[1].to_string()));
        }
    }

    let mut cids: Vec<String> = refs.iter().map(|(_, cid, _)| cid.clone()).collect();
    cids.sort();
    cids.dedup();

    let levels = if cids.is_empty() {
        HashMap::new()
    } else {
        let list = cids
            .iter()
            .map(|c| quote_literal(c))
            .collect::<Vec<_>>()
            .join(", ");
        let sql = format!(
            "ATTACH {} AS hc (READ_ONLY);\nSELECT claim_id, evidence_level FROM hc.claim WHERE claim_id IN ({});",
            quote_literal(&hc.to_string_lossy()),
            list
        );
        let out = run_sql_stdin(&sql, true)?;
        parse_two_cols(&out).context("claim 等级查询结果解析失败")?
    };

    let n_claim = refs.len();
    let mut n_ok = 0usize;
    // (文件, claim 号, 标签, 真值描述)
    let mut bad: Vec<(PathBuf, String, String, String)> = Vec::new();
    let mut per_file: HashMap<String, usize> = HashMap::new();

    for (path, cid, tag) in &refs {
        match levels.get(cid) {
            None => {
                bad.push((path.clone(), cid.clone(), tag.clone(), "库中无此 claim 号".into()));
                *per_file
                    .entry(basename(path))
                    .or_insert(0) += 1;
            }
            Some(real) if real != tag => {
                bad.push((path.clone(), cid.clone(), tag.clone(), real.clone()));
                *per_file
                    .entry(basename(path))
                    .or_insert(0) += 1;
            }
            Some(_) => n_ok += 1,
        }
    }

    println!("大纲 md 文件数：{}", files.len());
    println!("引用 historical_claims 的块头：{n_claim}");
    println!("  等级与库中真值一致：{n_ok}");
    println!("  错标／悬空：{}", bad.len());
    if !bad.is_empty() && verbose {
        println!("\n错标明细（前 40 条）：");
        for (p, cid, tag, real) in bad.iter().take(40) {
            let name = basename(p);
            let short: String = name.chars().take(50).collect();
            println!("  {short:<52} {cid} 标签={tag} 真值={real}");
        }
    }
    if !per_file.is_empty() {
        let mut pf: Vec<(String, usize)> = per_file.into_iter().collect();
        pf.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
        println!("\n错标集中文件：");
        for (k, v) in pf.iter().take(12) {
            let short: String = k.chars().take(58).collect();
            println!("  {short:<60} {v}");
        }
    }

    println!("\n按来源库的等级分布（族内单一值者为 INFO，非 FAIL）：");
    let mut fam_vec: Vec<(&String, &BTreeMap<String, usize>)> = fam.iter().collect();
    fam_vec.sort_by(|a, b| {
        let sa: usize = a.1.values().sum();
        let sb: usize = b.1.values().sum();
        sb.cmp(&sa).then_with(|| a.0.cmp(b.0))
    });
    for (db, dist) in fam_vec {
        let n: usize = dist.values().sum();
        let parts: Vec<String> = dist.iter().map(|(k, v)| format!("{k}={v}")).collect();
        let mark = if dist.len() == 1 && n >= 50 {
            "  [INFO 单一等级]"
        } else {
            ""
        };
        println!("  {db:<22} {n:>7}  {}{mark}", parts.join(" "));
    }

    println!();
    if !bad.is_empty() {
        println!("判定：FAIL（{} 处块头等级与库中真值不符）", bad.len());
        Ok(1)
    } else {
        println!("判定：PASS（claim 引用块头等级与库中真值全部一致）");
        Ok(0)
    }
}

fn basename(p: &Path) -> String {
    p.file_name()
        .map(|s| s.to_string_lossy().to_string())
        .unwrap_or_default()
}

/// 解析 duckdb `-json` 的两列对象数组为 map。
fn parse_two_cols(text: &str) -> Result<HashMap<String, String>> {
    let v: serde_json::Value = serde_json::from_str(text.trim())?;
    let mut out = HashMap::new();
    if let Some(rows) = v.as_array() {
        for row in rows {
            if let Some(obj) = row.as_object() {
                let id = obj.get("claim_id").and_then(|x| x.as_str());
                let lv = obj.get("evidence_level").and_then(|x| x.as_str());
                if let (Some(id), Some(lv)) = (id, lv) {
                    out.insert(id.to_string(), lv.to_string());
                }
            }
        }
    }
    Ok(out)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_two_column_json() {
        let m = parse_two_cols(r#"[{"claim_id":"C1","evidence_level":"L3"}]"#).unwrap();
        assert_eq!(m.get("C1").map(String::as_str), Some("L3"));
    }

    #[test]
    fn header_regex_captures_claim_ref() {
        let re = Regex::new(
            r"（证据等级：(L[0-9])，来源：`historical_claims\.duckdb\.claim\.([^`]+)`",
        )
        .unwrap();
        let c = re
            .captures("xx（证据等级：L4，来源：`historical_claims.duckdb.claim.CL-1-001`）")
            .unwrap();
        assert_eq!(&c[1], "L4");
        assert_eq!(&c[2], "CL-1-001");
    }

    #[test]
    fn family_regex_captures_db_and_level() {
        let re =
            Regex::new(r"（证据等级：(L[0-9])，来源：`([a-zA-Z0-9\-_]+)\.duckdb\.([^`]+)`")
                .unwrap();
        let c = re
            .captures("（证据等级：L2，来源：`cross_indexes.duckdb.person.id`）")
            .unwrap();
        assert_eq!(&c[1], "L2");
        assert_eq!(&c[2], "cross_indexes");
    }
}