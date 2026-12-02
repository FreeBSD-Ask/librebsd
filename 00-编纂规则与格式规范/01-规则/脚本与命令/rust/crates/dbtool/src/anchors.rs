//! 第十九件门禁：锚解析审计（原 `audit_anchor_resolution.py`，2026-12-02 Rust 化）。
//!
//! 目录注中的三类编号按三键位解析到 `historical_claims.duckdb`：
//!   mat NN     -> `raw_source.source_id = 'SRC-mat:NN'`
//!   CL-RM-NNNNNN -> `evidence.evidence_id = 'EV-RM-NNNNNN'`
//!   CL-N-NNN   -> `claim.claim_id = 'CL-N-NNN'`
//!
//! 判据：解析率 >= 95% 为 PASS；悬空锚逐条列出（只读审计，不改内容源）。
//! 与 Python 版逐项等价：同一正则、同一集合口径、同一整数解析率算法、同退出码。

use anyhow::{Result, bail};
use regex::Regex;
use std::collections::{BTreeSet, HashSet};
use std::fs;
use std::path::{Path, PathBuf};

use crate::duck::{query_rows, quote_literal};

const THRESHOLD: u64 = 95;

pub struct Anchors {
    pub mats: BTreeSet<u32>,
    pub cl_rms: BTreeSet<String>,
    pub cl_ns: BTreeSet<(String, String)>,
}

impl Anchors {
    pub fn total(&self) -> usize {
        self.mats.len() + self.cl_rms.len() + self.cl_ns.len()
    }
}

/// 从内容源全文抽取三类锚点（去重并按 Python 版同序输出）。
pub fn extract(text: &str) -> Result<Anchors> {
    let re_mat = Regex::new(r"\bmat (\d{2,5})\b")?;
    let re_cl_rm = Regex::new(r"\bCL-RM-(\d{6})\b")?;
    let re_cl_n = Regex::new(r"\bCL-(\d)-(\d{3})\b")?;

    let mut mats = BTreeSet::new();
    for c in re_mat.captures_iter(text) {
        let n: u32 = c[1]
            .parse()
            .map_err(|e| anyhow::anyhow!("mat 编号解析失败：{e}"))?;
        mats.insert(n);
    }

    let mut cl_rms = BTreeSet::new();
    for c in re_cl_rm.captures_iter(text) {
        cl_rms.insert(c[1].to_string());
    }

    let mut cl_ns = BTreeSet::new();
    for c in re_cl_n.captures_iter(text) {
        cl_ns.insert((c[1].to_string(), c[2].to_string()));
    }

    Ok(Anchors {
        mats,
        cl_rms,
        cl_ns,
    })
}

fn existing_ids(db: &Path, sql: &str) -> Result<HashSet<String>> {
    let mut out = HashSet::new();
    for row in query_rows(db, sql)? {
        // duckdb -json 单列输出形如 [{"source_id":"SRC-mat:994"}]：取该行唯一值。
        let value = match &row {
            serde_json::Value::Object(map) => map.values().next().cloned(),
            other => Some(other.clone()),
        };
        if let Some(serde_json::Value::String(s)) = value {
            out.insert(s);
        }
    }
    Ok(out)
}

fn in_list(values: impl Iterator<Item = String>) -> String {
    values
        .map(|v| quote_literal(&v))
        .collect::<Vec<_>>()
        .join(", ")
}

pub fn run(root: &Path, outline: Option<&str>, db: Option<&str>) -> Result<u8> {
    let outline_path: PathBuf = match outline {
        Some(p) => PathBuf::from(p),
        None => root.join("05-卷册大纲").join("目录").join("data").join("outline.txt"),
    };
    let db_path: PathBuf = match db {
        Some(p) => PathBuf::from(p),
        None => root
            .join("04-现代研究文献")
            .join("historical_claims.duckdb"),
    };
    if !outline_path.is_file() {
        bail!("内容源不存在：{}", outline_path.display());
    }
    if !db_path.is_file() {
        bail!("目标库不存在：{}", db_path.display());
    }

    let text = fs::read_to_string(&outline_path)?;
    let a = extract(&text)?;
    let total = a.total();

    println!("{}", "=".repeat(72));
    println!("第十九件：锚解析审计（mat／CL-RM／CL-N 三键位 -> historical_claims 库）");
    println!("  内容源：{}", outline_path.display());
    println!("  目标库：{}", db_path.display());
    println!(
        "  锚点：mat {} ／ CL-RM {} ／ CL-N {}，合计 {}",
        a.mats.len(),
        a.cl_rms.len(),
        a.cl_ns.len(),
        total
    );
    println!("{}", "-".repeat(72));

    let mat_ids = existing_ids(
        &db_path,
        &format!(
            "SELECT source_id FROM raw_source WHERE source_id IN ({})",
            in_list(a.mats.iter().map(|m| format!("SRC-mat:{m}")))
        ),
    )?;
    let rm_ids = existing_ids(
        &db_path,
        &format!(
            "SELECT evidence_id FROM evidence WHERE evidence_id IN ({})",
            in_list(a.cl_rms.iter().map(|rm| format!("EV-RM-{rm}")))
        ),
    )?;
    let n_ids = existing_ids(
        &db_path,
        &format!(
            "SELECT claim_id FROM claim WHERE claim_id IN ({})",
            in_list(
                a.cl_ns
                    .iter()
                    .map(|(vol, seq)| format!("CL-{vol}-{seq}"))
            )
        ),
    )?;

    let miss_mat: Vec<String> = a
        .mats
        .iter()
        .filter(|m| !mat_ids.contains(&format!("SRC-mat:{m}")))
        .map(|m| format!("mat {m}"))
        .collect();
    let miss_rm: Vec<String> = a
        .cl_rms
        .iter()
        .filter(|rm| !rm_ids.contains(&format!("EV-RM-{rm}")))
        .map(|rm| format!("CL-RM-{rm}"))
        .collect();
    let miss_n: Vec<String> = a
        .cl_ns
        .iter()
        .map(|(vol, seq)| format!("CL-{vol}-{seq}"))
        .filter(|cid| !n_ids.contains(cid))
        .collect();

    let miss_all = miss_mat.len() + miss_rm.len() + miss_n.len();
    let resolved = total.saturating_sub(miss_all);
    let rate = if total > 0 {
        resolved as u64 * 100 / total as u64
    } else {
        100
    };

    let fmt_hits = |hit: usize, all: usize, miss: &[String]| {
        let mut s = format!("命中 {hit}/{all}");
        if !miss.is_empty() {
            s.push_str(&format!("；未命中 {miss:?}"));
        }
        s
    };

    println!(
        "  mat   -> SRC-mat:N   {}",
        fmt_hits(a.mats.len() - miss_mat.len(), a.mats.len(), &miss_mat)
    );
    println!(
        "  CL-RM -> EV-RM-NNNN  {}",
        fmt_hits(a.cl_rms.len() - miss_rm.len(), a.cl_rms.len(), &miss_rm)
    );
    println!(
        "  CL-N  -> claim_id    {}",
        fmt_hits(a.cl_ns.len() - miss_n.len(), a.cl_ns.len(), &miss_n)
    );
    println!("{}", "-".repeat(72));
    println!(
        "  解析率 {rate}%（阈值 {THRESHOLD}%）；悬空 {miss_all} 处{}",
        if miss_all > 0 {
            "——登记不静默，处置归后续批"
        } else {
            ""
        }
    );

    if rate >= THRESHOLD {
        println!("第十九件：PASS——解析率 {rate}% 达标（悬空逐条登记见上）");
        Ok(0)
    } else {
        println!("第十九件：FAIL——解析率 {rate}% 低于阈值 {THRESHOLD}%");
        Ok(1)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn extracts_three_key_spaces() {
        let text = "见 mat 12 与 mat 125，另有 CL-RM-388968、CL-2-007；重复 mat 12。";
        let a = extract(text).unwrap();
        assert_eq!(a.mats.into_iter().collect::<Vec<_>>(), vec![12, 125]);
        assert_eq!(a.cl_rms.len(), 1);
        assert_eq!(a.cl_ns.len(), 1);
    }

    #[test]
    fn cl_n_requires_single_volume_digit() {
        let a = extract("CL-12-345 CL-1-2345").unwrap();
        assert!(a.cl_ns.is_empty(), "两位卷号或四位序号不应匹配");
        let b = extract("CL-7-042").unwrap();
        assert_eq!(b.cl_ns.len(), 1);
    }

    #[test]
    fn cl_rm_not_double_counted_as_cl_n() {
        let a = extract("CL-RM-388968").unwrap();
        assert_eq!(a.cl_rms.len(), 1);
        assert!(a.cl_ns.is_empty());
    }

    #[test]
    fn mat_requires_word_boundary_and_digit_range() {
        let a = extract("format 12 与 mat 12345678 与 mat 1").unwrap();
        assert!(a.mats.is_empty(), "非独立 mat／超范围／单字符不应匹配");
    }

    #[test]
    fn rate_matches_integer_division() {
        assert_eq!(172u64 * 100 / 172, 100);
        assert_eq!(168u64 * 100 / 172, 97);
    }
}