//! `dbtool audit-mail2d-batch` —— 第三十一件门禁：mail2d 批次收口对账（替代 audit_mail2d_batch.py）。
//!
//! 单批 mail2d 的六件产物对账（只读）：spec／候选表／叙述总表／认领映射／claim 库／宿主 .md。
//! 判据 B1—B7 逐条独立打印；任一 FAIL 退出码 1；依赖缺失 2。数据库走 DuckDB CLI（read-only），不 import duckdb。

use anyhow::Result;
use regex::Regex;
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

use crate::duck::{query_rows, quote_ident, quote_literal};

#[derive(Clone)]
struct Row {
    code: &'static str,
    status: &'static str,
    detail: String,
}

fn row(code: &'static str, status: &'static str, detail: String) -> Row {
    Row {
        code,
        status,
        detail,
    }
}

fn norm_pk(v: &Value) -> String {
    if let Some(b) = v.as_bool() {
        return if b {
            "True".to_string()
        } else {
            "False".to_string()
        };
    }
    if let Some(i) = v.as_i64() {
        return i.to_string();
    }
    if let Some(u) = v.as_u64() {
        return u.to_string();
    }
    if let Some(f) = v.as_f64() {
        if f.fract() == 0.0 {
            return (f as i64).to_string();
        }
        return format!("{}", f);
    }
    let text = match v.as_str() {
        Some(s) => s.trim().to_string(),
        None => v.to_string().trim().to_string(),
    };
    let re = Regex::new(r"^\d+\.0+$").unwrap();
    if re.is_match(&text) {
        return text.split('.').next().unwrap_or("").to_string();
    }
    text
}

fn norm_pk_str(s: &str) -> String {
    let text = s.trim().to_string();
    let re = Regex::new(r"^\d+\.0+$").unwrap();
    if re.is_match(&text) {
        return text.split('.').next().unwrap_or("").to_string();
    }
    text
}

fn fmt_set(items: &BTreeSet<String>, limit: usize) -> String {
    if items.is_empty() {
        return "无".to_string();
    }
    let v: Vec<&String> = items.iter().collect();
    let head: Vec<String> = v.iter().take(limit).map(|s| s.to_string()).collect();
    let mut out = head.join("、");
    if v.len() > limit {
        out.push_str(&format!("…（共 {} 项）", v.len()));
    }
    out
}

fn fmt_vec(items: &[String], limit: usize) -> String {
    let set: BTreeSet<String> = items.iter().cloned().collect();
    fmt_set(&set, limit)
}

fn parse_spec(path: &Path) -> Result<BTreeMap<String, Value>, String> {
    if !path.exists() {
        return Err(format!("spec 不存在：{}", path.display()));
    }
    let text = match fs::read_to_string(path) {
        Ok(t) => t,
        Err(e) => return Err(format!("spec 读取／解析失败：{}", e)),
    };
    let v: Value = match serde_json::from_str(&text) {
        Ok(v) => v,
        Err(e) => return Err(format!("spec 读取／解析失败：{}", e)),
    };
    match v {
        Value::Object(m) => Ok(m.into_iter().collect()),
        _ => Err("spec 顶层须为 JSON 对象".to_string()),
    }
}

fn parse_range(spec: &BTreeMap<String, Value>) -> Result<(i64, i64), String> {
    let raw = match spec.get("pk_range") {
        Some(v) => v,
        None => return Err("pk_range 缺失".to_string()),
    };
    let (lo, hi): (i64, i64) = if let Some(s) = raw.as_str() {
        let re = Regex::new(r"^\s*(\d+)\s*(?:-|\.\.)\s*(\d+)\s*$").unwrap();
        match re.captures(s) {
            Some(c) => (c[1].parse().unwrap_or(0), c[2].parse().unwrap_or(0)),
            None => return Err(format!("pk_range 字符串无法解析：{:?}", s)),
        }
    } else if let Some(arr) = raw.as_array() {
        if arr.len() != 2 {
            return Err(format!("pk_range 须为二元数组，实为 {} 项", arr.len()));
        }
        let a = arr[0]
            .as_i64()
            .or_else(|| arr[0].as_u64().map(|x| x as i64));
        let b = arr[1]
            .as_i64()
            .or_else(|| arr[1].as_u64().map(|x| x as i64));
        match (a, b) {
            (Some(a), Some(b)) => (a, b),
            _ => return Err(format!("pk_range 含非整数：{}", raw)),
        }
    } else {
        return Err(format!("pk_range 类型非法：{}", raw));
    };
    if lo > hi {
        return Err(format!("pk_range 下界 {} 大于上界 {}", lo, hi));
    }
    Ok((lo, hi))
}

fn spec_int(spec: &BTreeMap<String, Value>, key: &str) -> Option<i64> {
    spec.get(key).and_then(|v| {
        if let Some(i) = v.as_i64() {
            Some(i)
        } else {
            v.as_u64().map(|x| x as i64)
        }
    })
}

fn cand_key(item: &serde_json::Map<String, Value>) -> Option<&Value> {
    for k in ["pk", "message_id", "id"] {
        if let Some(v) = item.get(k) {
            return Some(v);
        }
    }
    None
}

fn parse_candidates(path: &Path) -> Result<Vec<String>, String> {
    if !path.exists() {
        return Err(format!("候选表不存在：{}", path.display()));
    }
    let text = match fs::read_to_string(path) {
        Ok(t) => t,
        Err(e) => return Err(format!("候选表读取失败：{}", e)),
    };
    if text.trim().is_empty() {
        return Ok(Vec::new());
    }
    let head = text.trim_start().chars().next().unwrap_or(' ');
    if head == '[' || head == '{' {
        if let Ok(v) = serde_json::from_str::<Value>(&text) {
            match v {
                Value::Array(items) => {
                    let mut out = Vec::new();
                    for (i, item) in items.iter().enumerate() {
                        match item {
                            Value::Object(m) => match cand_key(m) {
                                Some(key) => out.push(norm_pk(key)),
                                None => {
                                    return Err(format!(
                                        "候选 JSON 第 {} 项缺 pk／message_id／id",
                                        i + 1
                                    ));
                                }
                            },
                            Value::String(_) | Value::Number(_) => out.push(norm_pk(item)),
                            _ => return Err(format!("候选 JSON 第 {} 项类型非法", i + 1)),
                        }
                    }
                    return Ok(out);
                }
                _ => return Err("候选 JSON 顶层须为数组".to_string()),
            }
        }
    }

    let mut delim: Option<char> = None;
    for line in text.lines() {
        if !line.trim().is_empty() {
            if line.contains('\t') {
                delim = Some('\t');
            } else if line.contains('|') {
                delim = Some('|');
            }
            break;
        }
    }
    let mut out = Vec::new();
    for (no, line) in text.lines().enumerate() {
        if line.trim().is_empty() {
            continue;
        }
        if line.trim_start().starts_with('{') {
            let item: Value = match serde_json::from_str(line) {
                Ok(v) => v,
                Err(e) => return Err(format!("候选 JSONL 第 {} 行解析失败：{}", no + 1, e)),
            };
            match &item {
                Value::Object(m) => match cand_key(m) {
                    Some(key) => out.push(norm_pk(key)),
                    None => {
                        return Err(format!("候选 JSONL 第 {} 行缺 pk／message_id／id", no + 1));
                    }
                },
                _ => return Err(format!("候选 JSONL 第 {} 行须为对象", no + 1)),
            }
            continue;
        }
        let first = match delim {
            Some(d) => line.split(d).next().unwrap_or(""),
            None => line.split_whitespace().next().unwrap_or(""),
        };
        out.push(norm_pk_str(first));
    }
    Ok(out)
}

fn parse_narr(path: &Path) -> Result<Vec<(String, String)>, String> {
    if !path.exists() {
        return Err(format!("叙述总表不存在：{}", path.display()));
    }
    let text = match fs::read_to_string(path) {
        Ok(t) => t,
        Err(e) => return Err(format!("叙述总表读取失败：{}", e)),
    };
    let mut out = Vec::new();
    for line in text.lines() {
        if line.trim().is_empty() {
            continue;
        }
        let parts: Vec<&str> = line.split('\t').collect();
        let pk = norm_pk_str(parts[0]);
        let txt = if parts.len() >= 3 {
            parts[2].to_string()
        } else {
            String::new()
        };
        out.push((pk, txt));
    }
    Ok(out)
}

fn parse_claim_map(path: &Path) -> Result<BTreeMap<String, String>, String> {
    if !path.exists() {
        return Err(format!("claim_map 不存在：{}", path.display()));
    }
    let text = match fs::read_to_string(path) {
        Ok(t) => t,
        Err(e) => return Err(format!("claim_map 解析失败：{}", e)),
    };
    let v: Value = match serde_json::from_str(&text) {
        Ok(v) => v,
        Err(e) => return Err(format!("claim_map 解析失败：{}", e)),
    };
    let mut out = BTreeMap::new();
    match v {
        Value::Object(m) => {
            for (k, val) in m {
                let vv = match &val {
                    Value::Object(o) => o.get("claim_id").cloned(),
                    _ => Some(val.clone()),
                };
                match vv {
                    None => return Err(format!("claim_map 键 {} 缺 claim_id", k)),
                    Some(c) => {
                        out.insert(norm_pk_str(&k), scalar_str(&c));
                    }
                }
            }
            Ok(out)
        }
        Value::Array(items) => {
            for (i, item) in items.iter().enumerate() {
                match item {
                    Value::Object(m) if m.contains_key("pk") && m.contains_key("claim_id") => {
                        out.insert(norm_pk(&m["pk"]), scalar_str(&m["claim_id"]));
                    }
                    _ => return Err(format!("claim_map 数组第 {} 项须含 pk 与 claim_id", i + 1)),
                }
            }
            Ok(out)
        }
        _ => Err("claim_map 顶层须为对象或数组".to_string()),
    }
}

fn scalar_str(v: &Value) -> String {
    match v {
        Value::String(s) => s.trim().to_string(),
        other => other.to_string().trim().to_string(),
    }
}

fn check_b1(tag: &str, spec_path: &Path, cand_path: Option<&Path>, sampled: bool) -> Row {
    let spec = match parse_spec(spec_path) {
        Ok(s) => s,
        Err(e) => return row("B1", "FAIL", e),
    };
    let (lo, hi) = match parse_range(&spec) {
        Ok(x) => x,
        Err(e) => return row("B1", "FAIL", format!("spec pk_range 不可用：{}", e)),
    };
    let n = match spec_int(&spec, "n") {
        Some(n) if n > 0 => n,
        _ => return row("B1", "FAIL", "spec n 缺失或非正整数".to_string()),
    };
    let span = hi - lo + 1;
    let missing = spec_int(&spec, "pk_missing_count");

    if sampled {
        let missing = match missing {
            Some(m) => m,
            None => {
                return row(
                    "B1",
                    "FAIL",
                    format!(
                        "sampled 模式要求 spec 提供 pk_missing_count（跨度 {}）",
                        span
                    ),
                );
            }
        };
        if missing < 0 {
            return row("B1", "FAIL", format!("pk_missing_count 为负：{}", missing));
        }
        let valid = span - missing;
        if valid < 0 {
            return row(
                "B1",
                "FAIL",
                format!("跨度({}) − 缺号({}) 为负，spec 不可用", span, missing),
            );
        }
        let cand_path = match cand_path {
            Some(p) => p,
            None => {
                return row(
                    "B1",
                    "FAIL",
                    "sampled 模式需提供 --candidates 以计未取行数".to_string(),
                );
            }
        };
        let cands = match parse_candidates(cand_path) {
            Ok(c) => c,
            Err(e) => return row("B1", "FAIL", format!("无法取得候选集：{}", e)),
        };
        let taken = cands.len() as i64;
        if taken > valid {
            return row(
                "B1",
                "FAIL",
                format!(
                    "实取 {} 行 > 有效窗口行数 {}（跨度 {} − 缺号 {}）",
                    taken, valid, span, missing
                ),
            );
        }
        let mut detail = format!(
            "sampled 模式；pk_range {}–{}（跨度 {}）；缺号 {}；有效窗口行数 = 跨度 − 缺号 = {}；实取 {}；未取行数 = {}",
            lo,
            hi,
            span,
            missing,
            valid,
            taken,
            valid - taken
        );
        if let Some(t) = spec.get("tag").and_then(|v| v.as_str()) {
            if t != tag {
                detail.push_str(&format!(
                    "；⚠ spec tag={} 与 --tag={} 不同（仅提示）",
                    t, tag
                ));
            }
        }
        return row("B1", "PASS", detail);
    }

    if n > span {
        return row(
            "B1",
            "FAIL",
            format!("n={} 大于区间跨度 {}（pk_range {}–{}）", n, span, lo, hi),
        );
    }
    if let Some(m) = missing {
        if n + m != span {
            return row(
                "B1",
                "FAIL",
                format!(
                    "n({}) + pk_missing_count({}) != 跨度({})（pk_range {}–{}）",
                    n, m, span, lo, hi
                ),
            );
        }
    }
    let mut detail = format!(
        "spec 存在；pk_range {}–{}（跨度 {}）；n={}",
        lo, hi, span, n
    );
    if missing.is_none() && span != n {
        detail.push_str(&format!("；未声明缺号，区间含 {} 个空位", span - n));
    }
    if let Some(t) = spec.get("tag").and_then(|v| v.as_str()) {
        if t != tag {
            detail.push_str(&format!(
                "；⚠ spec tag={} 与 --tag={} 不同（仅提示）",
                t, tag
            ));
        }
    }
    row("B1", "PASS", detail)
}

fn check_b2(spec_path: &Path, cand_path: &Path, srcdb_path: Option<&Path>) -> (Vec<Row>, bool) {
    let cands = match parse_candidates(cand_path) {
        Ok(c) => c,
        Err(e) => return (vec![row("B2", "FAIL", e)], false),
    };
    let spec = match parse_spec(spec_path) {
        Ok(s) => s,
        Err(e) => {
            return (
                vec![row("B2", "FAIL", format!("无法取得 pk_range：{}", e))],
                false,
            );
        }
    };
    let (lo, hi) = match parse_range(&spec) {
        Ok(x) => x,
        Err(e) => {
            return (
                vec![row("B2", "FAIL", format!("无法取得 pk_range：{}", e))],
                false,
            );
        }
    };
    let n = spec_int(&spec, "n");

    let mut seen: BTreeMap<String, usize> = BTreeMap::new();
    for pk in &cands {
        *seen.entry(pk.clone()).or_insert(0) += 1;
    }
    let dups: BTreeSet<String> = seen
        .iter()
        .filter(|(_, v)| **v > 1)
        .map(|(k, _)| k.clone())
        .collect();
    let out_of: BTreeSet<String> = seen
        .keys()
        .filter(|pk| {
            let re = Regex::new(r"^-?\d+$").unwrap();
            if !re.is_match(pk) {
                return true;
            }
            let num: i64 = pk.parse().unwrap_or(0);
            !(lo <= num && num <= hi)
        })
        .cloned()
        .collect();
    let mut bad = Vec::new();
    if !dups.is_empty() {
        bad.push(format!("重复 pk：{}", fmt_set(&dups, 8)));
    }
    if !out_of.is_empty() {
        bad.push(format!(
            "越界 pk：{}（区间 {}–{}）",
            fmt_set(&out_of, 8),
            lo,
            hi
        ));
    }
    if let Some(n) = n {
        if n > 0 && (cands.len() as i64) > n {
            bad.push(format!("候选 {} 行 > n={}", cands.len(), n));
        }
    }
    if !bad.is_empty() {
        return (vec![row("B2", "FAIL", bad.join("；"))], false);
    }

    let mut static_ = format!(
        "候选 {} 行；pk 唯一、全在 {}–{} 内、候选数 ≤ n",
        cands.len(),
        lo,
        hi
    );
    if let Some(n) = n {
        if (cands.len() as i64) < n {
            static_.push_str(&format!("（判读后子集：{} < {}）", cands.len(), n));
        }
    }

    let srcdb_path = match srcdb_path {
        Some(p) => p,
        None => {
            return (
                vec![row(
                    "B2",
                    "SKIP",
                    format!(
                        "{}；未提供 --srcdb，源库存在性未核（SKIP，不得视为 PASS）",
                        static_
                    ),
                )],
                false,
            );
        }
    };
    if !srcdb_path.exists() {
        return (
            vec![row(
                "B2",
                "SKIP",
                format!("依赖缺失：源库文件不存在 {}", srcdb_path.display()),
            )],
            true,
        );
    }
    // 探测正文字段名
    let cols = match query_rows(srcdb_path, "PRAGMA table_info('messages')") {
        Ok(r) => {
            let names: Vec<String> = r
                .iter()
                .filter_map(|x| {
                    x.get("name")
                        .and_then(|v| v.as_str())
                        .map(|s| s.to_string())
                })
                .collect();
            if names.is_empty() {
                // 表可能不存在：再用一次 select 探测以区分
                match query_rows(srcdb_path, "SELECT * FROM messages LIMIT 0") {
                    Ok(_) => Vec::new(),
                    Err(e) => return classify_err("B2", &e.to_string()),
                }
            } else {
                names
            }
        }
        Err(e) => return classify_err("B2", &e.to_string()),
    };
    let body_col = ["body", "text", "content"]
        .iter()
        .find(|c| cols.iter().any(|x| x == *c))
        .map(|c| c.to_string());
    let body_col = match body_col {
        Some(c) => c,
        None => {
            return (
                vec![row(
                    "B2",
                    "FAIL",
                    format!(
                        "源库 messages 表探测不到正文字段（候选列 body／text／content，实有：{}）",
                        fmt_vec(&cols, 12)
                    ),
                )],
                false,
            );
        }
    };

    let mut ghost: Vec<String> = Vec::new();
    let mut empty: Vec<String> = Vec::new();
    let mut trunc: Vec<String> = Vec::new();
    let uniq: BTreeSet<String> = cands.iter().cloned().collect();
    for pk in &uniq {
        let sql = format!(
            "SELECT length({}) AS n FROM messages WHERE id={} LIMIT 1",
            quote_ident(&body_col),
            pk
        );
        match query_rows(srcdb_path, &sql) {
            Ok(rows) => {
                if rows.is_empty() {
                    ghost.push(pk.clone());
                    continue;
                }
                let lnv = rows[0].get("n").cloned().unwrap_or(Value::Null);
                let ln = lnv.as_i64();
                match ln {
                    None => empty.push(pk.clone()),
                    Some(0) => empty.push(pk.clone()),
                    Some(65535) => trunc.push(pk.clone()),
                    _ => {}
                }
            }
            Err(e) => return classify_err("B2", &e.to_string()),
        }
    }

    let mut rows = Vec::new();
    if !ghost.is_empty() {
        rows.push(row(
            "B2",
            "FAIL",
            format!("幽灵 pk（源库 messages 表无该行）：{}", fmt_vec(&ghost, 20)),
        ));
    }
    if !empty.is_empty() {
        rows.push(row(
            "B2",
            "FAIL",
            format!(
                "空正文 pk（行存在但字段 {} 为空，共 {} 个）：{}",
                body_col,
                empty.len(),
                fmt_vec(&empty, 20)
            ),
        ));
    }
    if !rows.is_empty() {
        return (rows, false);
    }
    rows.push(row(
        "B2",
        "PASS",
        format!(
            "{}；源库 messages 逐 pk 命中 {} 个且字段 {} 正文非空",
            static_,
            uniq.len(),
            body_col
        ),
    ));
    if !trunc.is_empty() {
        rows.push(row(
            "B2",
            "WARN",
            format!(
                "抽样行中 {} 行 length({})==65535：疑源库字段截断（仅告警，不判 FAIL）：{}",
                trunc.len(),
                body_col,
                fmt_vec(&trunc, 20)
            ),
        ));
    }
    (rows, false)
}

fn classify_err(code: &'static str, text: &str) -> (Vec<Row>, bool) {
    let catalog = text.contains("Catalog") || text.contains("Binder") || text.contains("messages");
    if catalog {
        (
            vec![row(
                code,
                "FAIL",
                format!("源库 messages 表缺失或不可查询：{}", text),
            )],
            false,
        )
    } else {
        (
            vec![row(
                code,
                "SKIP",
                format!("依赖缺失：源库查询失败（{}）", text),
            )],
            true,
        )
    }
}

fn nar_tail(c: char) -> bool {
    matches!(c, '，' | '；' | '：' | '。' | '！' | '？' | ' ')
}

fn check_b3(
    cand_path: &Path,
    narr_path: &Path,
    narr_min: usize,
    narr_max: usize,
    semantics: bool,
) -> Row {
    let cands = match parse_candidates(cand_path) {
        Ok(c) => c,
        Err(e) => return row("B3", "FAIL", format!("无法取得候选集：{}", e)),
    };
    let nrows = match parse_narr(narr_path) {
        Ok(n) => n,
        Err(e) => return row("B3", "FAIL", e),
    };
    let narr: Vec<String> = nrows.iter().map(|(p, _)| p.clone()).collect();
    let cand_set: BTreeSet<String> = cands.iter().cloned().collect();
    let narr_set: BTreeSet<String> = narr.iter().cloned().collect();
    let mut bad = Vec::new();
    if narr.len() != cands.len() {
        bad.push(format!("narr {} 行 ≠ 候选 {} 行", narr.len(), cands.len()));
    }
    if narr_set != cand_set {
        let only_c: BTreeSet<String> = cand_set.difference(&narr_set).cloned().collect();
        let only_n: BTreeSet<String> = narr_set.difference(&cand_set).cloned().collect();
        bad.push(format!(
            "pk 集合不符：候选独有 {}；narr 独有 {}",
            fmt_set(&only_c, 8),
            fmt_set(&only_n, 8)
        ));
    }
    if semantics {
        let mut short = Vec::new();
        let mut over = Vec::new();
        let mut tail = Vec::new();
        for (pk, text) in &nrows {
            let ln = text.chars().count();
            if ln < narr_min {
                short.push(format!("{}({})", pk, ln));
            } else if ln > narr_max {
                over.push(format!("{}({})", pk, ln));
            }
            if let Some(last) = text.chars().last() {
                if nar_tail(last) {
                    tail.push(format!("{}('{}')", pk, last));
                }
            }
        }
        if !short.is_empty() {
            bad.push(format!("叙述过短 < {}：{}", narr_min, fmt_vec(&short, 8)));
        }
        if !over.is_empty() {
            bad.push(format!("叙述过长 > {}：{}", narr_max, fmt_vec(&over, 8)));
        }
        if !tail.is_empty() {
            bad.push(format!(
                "叙述句末带标点（H 线口径：句末不加标点）：{}",
                fmt_vec(&tail, 8)
            ));
        }
    }
    if !bad.is_empty() {
        return row("B3", "FAIL", bad.join("；"));
    }
    let mut detail = format!("narr {} 行；pk 集合与候选一致", narr.len());
    if semantics {
        detail.push_str(&format!(
            "；长度 {}–{} 合规、句末无标点",
            narr_min, narr_max
        ));
    }
    row("B3", "PASS", detail)
}

fn check_b4(cand_path: &Path, map_path: &Path) -> Row {
    let cands = match parse_candidates(cand_path) {
        Ok(c) => c,
        Err(e) => return row("B4", "FAIL", format!("无法取得候选集：{}", e)),
    };
    let cmap = match parse_claim_map(map_path) {
        Ok(m) => m,
        Err(e) => return row("B4", "FAIL", e),
    };
    let cand_set: BTreeSet<String> = cands.iter().cloned().collect();
    let key_set: BTreeSet<String> = cmap.keys().cloned().collect();
    if key_set != cand_set {
        let only_m: BTreeSet<String> = key_set.difference(&cand_set).cloned().collect();
        let only_c: BTreeSet<String> = cand_set.difference(&key_set).cloned().collect();
        return row(
            "B4",
            "FAIL",
            format!(
                "键集合不符：claim_map 独有 {}；候选独有 {}",
                fmt_set(&only_m, 8),
                fmt_set(&only_c, 8)
            ),
        );
    }
    row(
        "B4",
        "PASS",
        format!("claim_map {} 键；与候选 pk 集合一致", cmap.len()),
    )
}

fn check_b5(cand_path: &Path, map_path: &Path, db_path: &Path) -> (Row, bool) {
    let _cands = match parse_candidates(cand_path) {
        Ok(c) => c,
        Err(e) => return (row("B5", "FAIL", format!("无法取得候选集：{}", e)), false),
    };
    let cmap = match parse_claim_map(map_path) {
        Ok(m) => m,
        Err(e) => return (row("B5", "FAIL", e), false),
    };
    let ids: Vec<String> = cmap.values().cloned().collect();
    let pk_re = Regex::new(r"^CL-RM-(\d{6})$").unwrap();
    let malformed: Vec<String> = ids
        .iter()
        .filter(|cid| !pk_re.is_match(cid))
        .cloned()
        .collect();
    if !malformed.is_empty() {
        return (
            row(
                "B5",
                "FAIL",
                format!(
                    "claim_id 格式不符（应为 CL-RM-NNNNNN）：{}",
                    fmt_vec(&malformed, 8)
                ),
            ),
            false,
        );
    }
    if !db_path.exists() {
        return (
            row(
                "B5",
                "SKIP",
                format!("依赖缺失：库文件不存在 {}", db_path.display()),
            ),
            true,
        );
    }
    let uniq: Vec<String> = {
        let s: BTreeSet<String> = ids.iter().cloned().collect();
        s.into_iter().collect()
    };
    let mut found: BTreeSet<String> = BTreeSet::new();
    for chunk in uniq.chunks(400) {
        let in_list = chunk
            .iter()
            .map(|c| quote_literal(c))
            .collect::<Vec<_>>()
            .join(",");
        let sql = format!("SELECT claim_id FROM claim WHERE claim_id IN ({})", in_list);
        match query_rows(db_path, &sql) {
            Ok(rows) => {
                for r in rows {
                    if let Some(c) = r.get("claim_id").and_then(|v| v.as_str()) {
                        found.insert(c.to_string());
                    }
                }
            }
            Err(e) => {
                if e.to_string().contains("Catalog") {
                    return (
                        row("B5", "FAIL", format!("claim 表缺失或不可查询：{}", e)),
                        false,
                    );
                }
                return (
                    row("B5", "SKIP", format!("依赖缺失：查询失败（{}）", e)),
                    true,
                );
            }
        }
    }
    let uniq_set: BTreeSet<String> = uniq.iter().cloned().collect();
    let missing: BTreeSet<String> = uniq_set.difference(&found).cloned().collect();
    if !missing.is_empty() {
        return (
            row(
                "B5",
                "FAIL",
                format!("claim_id 库内不存在：{}", fmt_set(&missing, 8)),
            ),
            false,
        );
    }
    let mut nums: Vec<i64> = ids
        .iter()
        .map(|c| pk_re.captures(c).unwrap()[1].parse().unwrap_or(0))
        .collect();
    nums.sort();
    let mut dedup = nums.clone();
    dedup.dedup();
    if dedup.len() != nums.len() {
        let mut dup: Vec<i64> = Vec::new();
        for w in nums.windows(2) {
            if w[0] == w[1] && !dup.contains(&w[0]) {
                dup.push(w[0]);
            }
        }
        let dup_s: Vec<String> = dup.iter().map(|x| x.to_string()).collect();
        return (
            row(
                "B5",
                "FAIL",
                format!("claim_id 在本批重复：{}", fmt_vec(&dup_s, 8)),
            ),
            false,
        );
    }
    let mut holes: Vec<String> = Vec::new();
    for x in nums[0]..=nums[nums.len() - 1] {
        if !dedup.contains(&x) {
            holes.push(x.to_string());
        }
    }
    if !holes.is_empty() {
        return (
            row(
                "B5",
                "FAIL",
                format!(
                    "本批号段 {}–{} 有洞：{}",
                    nums[0],
                    nums[nums.len() - 1],
                    fmt_vec(&holes, 8)
                ),
            ),
            false,
        );
    }
    (
        row(
            "B5",
            "PASS",
            format!(
                "claim_id 库内命中 {}/{}；号段 {}–{} 连续（{} 号）",
                ids.len(),
                ids.len(),
                nums[0],
                nums[nums.len() - 1],
                nums.len()
            ),
        ),
        false,
    )
}

fn check_b6(spec_path: &Path, cand_path: &Path, host_paths: &[PathBuf]) -> Row {
    let cands = match parse_candidates(cand_path) {
        Ok(c) => c,
        Err(e) => return row("B6", "FAIL", format!("无法取得候选集：{}", e)),
    };
    let cand_set: BTreeSet<String> = cands.iter().cloned().collect();
    let want_lib = match parse_spec(spec_path) {
        Ok(spec) => spec
            .get("lib")
            .and_then(|v| v.as_str())
            .map(|s| s.to_string()),
        Err(_) => None,
    };
    let mark_re = Regex::new(r"ROW_MINE:\s*([^\s]+?)\.messages\.(\d+)").unwrap();
    let mut matched: BTreeMap<String, usize> = BTreeMap::new();
    let mut total_marks = 0usize;
    for host in host_paths {
        if !host.exists() {
            return row("B6", "FAIL", format!("宿主不存在：{}", host.display()));
        }
        let text = match fs::read_to_string(host) {
            Ok(t) => t,
            Err(e) => return row("B6", "FAIL", format!("宿主读取失败：{}", e)),
        };
        for c in mark_re.captures_iter(&text) {
            total_marks += 1;
            let lib = &c[1];
            if let Some(w) = &want_lib {
                if lib != w {
                    continue;
                }
            }
            let pk = norm_pk_str(&c[2]);
            if cand_set.contains(&pk) {
                *matched.entry(pk).or_insert(0) += 1;
            }
        }
    }
    let total: usize = matched.values().sum();
    if total != cands.len() {
        let extra: BTreeSet<String> = matched
            .iter()
            .filter(|(_, v)| **v > 1)
            .map(|(k, _)| k.clone())
            .collect();
        let extra_s = if extra.is_empty() {
            "无".to_string()
        } else {
            fmt_set(&extra, 8)
        };
        return row(
            "B6",
            "FAIL",
            format!(
                "宿主内本批 ROW_MINE 块 {} ≠ 候选 {} 行（宿主标记共 {}；重复块 {}）",
                total,
                cands.len(),
                total_marks,
                extra_s
            ),
        );
    }
    row(
        "B6",
        "PASS",
        format!(
            "宿主内本批 ROW_MINE 块 {} = 候选 {} 行（宿主标记共 {}）",
            total,
            cands.len(),
            total_marks
        ),
    )
}

fn check_b7_synthetic(
    cand_path: Option<&Path>,
    narr_path: Option<&Path>,
    map_path: Option<&Path>,
) -> Row {
    let synth = "pilot-synthetic";
    let mut bad = Vec::new();
    for (label, path) in [
        ("候选表", cand_path),
        ("叙述表", narr_path),
        ("claim_map", map_path),
    ] {
        let p = match path {
            Some(p) => p,
            None => continue,
        };
        let name = p.file_name().and_then(|s| s.to_str()).unwrap_or("");
        if name.to_lowercase().contains("pilot") {
            bad.push(format!("{} 文件名含 pilot：{}", label, name));
        }
        if p.exists() {
            if let Ok(text) = fs::read_to_string(p) {
                if text.contains(synth) {
                    bad.push(format!("{} 内容含 {}", label, synth));
                }
            }
        }
    }
    if !bad.is_empty() {
        return row("B7", "FAIL", bad.join("；"));
    }
    row(
        "B7",
        "PASS",
        "候选／叙述／claim_map 无 pilot 文件名或 pilot-synthetic 标记".to_string(),
    )
}

#[allow(clippy::too_many_arguments)]
fn run_checks(
    tag: &str,
    spec_path: &Path,
    cand_path: &Path,
    narr_path: Option<&Path>,
    map_path: Option<&Path>,
    db_path: Option<&Path>,
    host_paths: &[PathBuf],
    srcdb_path: Option<&Path>,
    narr_min: usize,
    narr_max: usize,
    narr_semantics: bool,
    reject_synthetic: bool,
    sampled: bool,
) -> (Vec<Row>, bool) {
    let mut rows = Vec::new();
    let mut dep = false;
    rows.push(check_b1(tag, spec_path, Some(cand_path), sampled));
    let (b2, d) = check_b2(spec_path, cand_path, srcdb_path);
    rows.extend(b2);
    dep = dep || d;
    if let Some(np) = narr_path {
        rows.push(check_b3(cand_path, np, narr_min, narr_max, narr_semantics));
    } else {
        rows.push(row("B3", "SKIP", "未提供 --narr".to_string()));
    }
    if let Some(mp) = map_path {
        rows.push(check_b4(cand_path, mp));
    } else {
        rows.push(row("B4", "SKIP", "未提供 --claim-map".to_string()));
    }
    match (db_path, map_path) {
        (Some(db), Some(mp)) => {
            let (r, d) = check_b5(cand_path, mp, db);
            rows.push(r);
            dep = dep || d;
        }
        (Some(_), None) => rows.push(row(
            "B5",
            "FAIL",
            "提供 --db 但未提供 --claim-map".to_string(),
        )),
        _ => rows.push(row("B5", "SKIP", "未提供 --db".to_string())),
    }
    if !host_paths.is_empty() {
        rows.push(check_b6(spec_path, cand_path, host_paths));
    } else {
        rows.push(row("B6", "SKIP", "未提供 --outline-host".to_string()));
    }
    if reject_synthetic {
        rows.push(check_b7_synthetic(Some(cand_path), narr_path, map_path));
    } else {
        rows.push(row(
            "B7",
            "PASS",
            "未启用 --reject-synthetic，跳过（默认关闭）".to_string(),
        ));
    }
    (rows, dep)
}

fn report(rows: &[Row], tag: &str) -> usize {
    println!("{}", "=".repeat(72));
    println!("mail2d 批次收口门禁 · tag={}", tag);
    println!("{}", "=".repeat(72));
    let mut fails = 0;
    for r in rows {
        println!("  [{}] {} {}", r.status, r.code, r.detail);
        if r.status == "FAIL" {
            fails += 1;
        }
    }
    println!("{}", "-".repeat(72));
    let warns = rows.iter().filter(|r| r.status == "WARN").count();
    let pass = rows.iter().filter(|r| r.status == "PASS").count();
    let skip = rows.iter().filter(|r| r.status == "SKIP").count();
    let mut line = format!(
        "  合计 {} 项：PASS {}／FAIL {}／SKIP {}",
        rows.len(),
        pass,
        fails,
        skip
    );
    if warns > 0 {
        line.push_str(&format!("／WARN {}", warns));
    }
    println!("{}", line);
    fails
}

// ── CLI ──────────────────────────────────────────────────────────────────────

struct Args {
    tag: Option<String>,
    spec: Option<PathBuf>,
    candidates: Option<PathBuf>,
    narr: Option<PathBuf>,
    claim_map: Option<PathBuf>,
    db: Option<PathBuf>,
    srcdb: Option<PathBuf>,
    sampled: bool,
    narr_min: usize,
    narr_max: usize,
    no_narr_semantics: bool,
    reject_synthetic: bool,
    outline_hosts: Vec<PathBuf>,
    selftest: bool,
}

fn parse_args(argv: &[String]) -> Result<Args, String> {
    let mut a = Args {
        tag: None,
        spec: None,
        candidates: None,
        narr: None,
        claim_map: None,
        db: None,
        srcdb: None,
        sampled: false,
        narr_min: 60,
        narr_max: 140,
        no_narr_semantics: false,
        reject_synthetic: false,
        outline_hosts: Vec::new(),
        selftest: false,
    };
    let mut i = 0;
    while i < argv.len() {
        let cur = argv[i].as_str();
        let next = |i: usize| -> Result<String, String> {
            argv.get(i + 1)
                .cloned()
                .ok_or_else(|| format!("{} 缺参数", argv[i]))
        };
        match cur {
            "--tag" => {
                a.tag = Some(next(i)?);
                i += 2;
            }
            "--spec" => {
                a.spec = Some(PathBuf::from(next(i)?));
                i += 2;
            }
            "--candidates" => {
                a.candidates = Some(PathBuf::from(next(i)?));
                i += 2;
            }
            "--narr" => {
                a.narr = Some(PathBuf::from(next(i)?));
                i += 2;
            }
            "--claim-map" => {
                a.claim_map = Some(PathBuf::from(next(i)?));
                i += 2;
            }
            "--db" => {
                a.db = Some(PathBuf::from(next(i)?));
                i += 2;
            }
            "--srcdb" => {
                a.srcdb = Some(PathBuf::from(next(i)?));
                i += 2;
            }
            "--outline-host" => {
                a.outline_hosts.push(PathBuf::from(next(i)?));
                i += 2;
            }
            "--narr-min" => {
                a.narr_min = next(i)?.parse().unwrap_or(60);
                i += 2;
            }
            "--narr-max" => {
                a.narr_max = next(i)?.parse().unwrap_or(140);
                i += 2;
            }
            "--sampled" => {
                a.sampled = true;
                i += 1;
            }
            "--no-narr-semantics" => {
                a.no_narr_semantics = true;
                i += 1;
            }
            "--reject-synthetic" => {
                a.reject_synthetic = true;
                i += 1;
            }
            "--selftest" => {
                a.selftest = true;
                i += 1;
            }
            _ => return Err(format!("未知参数：{}", cur)),
        }
    }
    Ok(a)
}

pub fn run(_root: &Path, argv: &[String]) -> Result<ExitCode> {
    let args = match parse_args(argv) {
        Ok(a) => a,
        Err(e) => {
            println!("{}", e);
            return Ok(ExitCode::from(2));
        }
    };
    if args.selftest {
        return Ok(ExitCode::from(selftest()));
    }
    let (tag, spec, cands) = match (&args.tag, &args.spec, &args.candidates) {
        (Some(t), Some(s), Some(c)) => (t.clone(), s.clone(), c.clone()),
        _ => {
            println!("需要 --tag／--spec／--candidates（或使用 --selftest）");
            return Ok(ExitCode::from(2));
        }
    };
    let (rows, dep) = run_checks(
        &tag,
        &spec,
        &cands,
        args.narr.as_deref(),
        args.claim_map.as_deref(),
        args.db.as_deref(),
        &args.outline_hosts,
        args.srcdb.as_deref(),
        args.narr_min,
        args.narr_max,
        !args.no_narr_semantics,
        args.reject_synthetic,
        args.sampled,
    );
    let fails = report(&rows, &tag);
    if dep {
        println!("  依赖缺失：退出码 2");
        return Ok(ExitCode::from(2));
    }
    Ok(ExitCode::from(if fails > 0 { 1 } else { 0 }))
}

// ── 自检 ──────────────────────────────────────────────────────────────────────

const POS_PKS: [&str; 4] = ["100", "101", "102", "103"];
const POS_IDS: [&str; 4] = [
    "CL-RM-000101",
    "CL-RM-000102",
    "CL-RM-000103",
    "CL-RM-000104",
];

fn narr_text(pk: &str) -> String {
    let head = format!(
        "合成叙述占位（{}）：用于校验批次收口门禁的 pk 对账与叙述长度尾标点判据",
        pk
    );
    let mut s: String = head
        .chars()
        .chain(std::iter::repeat('述').take(90))
        .take(80)
        .collect();
    if s.chars().count() < 80 {
        while s.chars().count() < 80 {
            s.push('述');
        }
    }
    s
}

struct Fixture {
    spec: PathBuf,
    cand: PathBuf,
    narr: PathBuf,
    map: PathBuf,
    db: Option<PathBuf>,
    hosts: Vec<PathBuf>,
}

fn write_fixture(root: &Path, with_db: bool) -> std::io::Result<Fixture> {
    fs::create_dir_all(root)?;
    let spec = r#"{"tag":"tst_b001","lib":"testlib","n":4,"pk_range":[100,103],"queued":true}"#;
    let spec_path = root.join("spec.json");
    fs::write(&spec_path, spec)?;
    let mut cand = String::new();
    for pk in POS_PKS {
        cand.push_str(&format!("{}\tL4\t摘要{}\n", pk, pk));
    }
    let cand_path = root.join("cand.tsv");
    fs::write(&cand_path, cand)?;
    let mut narr = String::new();
    for pk in POS_PKS {
        narr.push_str(&format!("{}\t881\t{}\n", pk, narr_text(pk)));
    }
    let narr_path = root.join("narr.tsv");
    fs::write(&narr_path, narr)?;
    let mut map = String::from("{\n");
    for (i, (pk, cid)) in POS_PKS.iter().zip(POS_IDS.iter()).enumerate() {
        map.push_str(&format!(
            " \"{}\": \"{}\"{}",
            pk,
            cid,
            if i + 1 < POS_PKS.len() { ",\n" } else { "\n" }
        ));
    }
    map.push('}');
    let map_path = root.join("map.json");
    fs::write(&map_path, map)?;
    let mut host = String::from("# 宿主\n\n");
    for pk in POS_PKS {
        host.push_str(&format!(
            "<!-- ROW_MINE: testlib.messages.{} -->\n**当事人自述**（证据等级：L4）\n\n正文{}\n\n",
            pk, pk
        ));
    }
    let host_path = root.join("host.md");
    fs::write(&host_path, host)?;
    let db = if with_db {
        let dbp = root.join("t.duckdb");
        let _ = fs::remove_file(&dbp);
        let sql = "CREATE TABLE claim(claim_id VARCHAR);\nCREATE TABLE messages(id BIGINT, body VARCHAR);";
        if crate::duck::run_sql_db(&dbp, sql).is_err() {
            None
        } else {
            for (pk, cid) in POS_PKS.iter().zip(POS_IDS.iter()) {
                let _ = crate::duck::run_sql_db(
                    &dbp,
                    &format!("INSERT INTO claim VALUES ({});", quote_literal(cid)),
                );
                let _ = crate::duck::run_sql_db(
                    &dbp,
                    &format!(
                        "INSERT INTO messages VALUES ({}, {});",
                        pk,
                        quote_literal(&format!("正文占位{}", pk))
                    ),
                );
            }
            Some(dbp)
        }
    } else {
        None
    };
    Ok(Fixture {
        spec: spec_path,
        cand: cand_path,
        narr: narr_path,
        map: map_path,
        db,
        hosts: vec![host_path],
    })
}

fn status_map(rows: &[Row]) -> HashMap<&'static str, &'static str> {
    let mut m = HashMap::new();
    for r in rows {
        if r.status != "WARN" {
            m.insert(r.code, r.status);
        }
    }
    m
}

fn selftest() -> u8 {
    let tmp = std::env::temp_dir().join(format!("mail2d_gate_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    let mut failures: Vec<String> = Vec::new();
    let has_db = crate::duck::cli_version().is_ok();

    let base = tmp.join("base");
    let fx = match write_fixture(&base, has_db) {
        Ok(f) => f,
        Err(e) => {
            println!("  夹具落盘失败：{}", e);
            let _ = fs::remove_dir_all(&tmp);
            return 1;
        }
    };

    // 正样本
    let (rows, dep) = run_checks(
        "tst_b001",
        &fx.spec,
        &fx.cand,
        Some(&fx.narr),
        Some(&fx.map),
        fx.db.as_deref(),
        &fx.hosts,
        fx.db.as_deref(),
        60,
        140,
        true,
        false,
        false,
    );
    let st = status_map(&rows);
    for (c, s) in &st {
        if *s == "FAIL" {
            failures.push(format!("正样本应 0 FAIL，实际 {}={}", c, s));
        }
    }
    if dep {
        failures.push("正样本不应报依赖缺失".to_string());
    }
    if has_db {
        if st.get("B2") != Some(&"PASS") {
            failures.push(format!(
                "有 srcdb 时正样本 B2 应 PASS，实际 {:?}",
                st.get("B2")
            ));
        }
        if st.get("B5") != Some(&"PASS") {
            failures.push(format!("正样本 B5 应 PASS，实际 {:?}", st.get("B5")));
        }
    }
    if st.get("B3") != Some(&"PASS") {
        failures.push(format!("正样本 B3 应 PASS，实际 {:?}", st.get("B3")));
    }
    if st.get("B6") != Some(&"PASS") {
        failures.push(format!("正样本 B6 应 PASS，实际 {:?}", st.get("B6")));
    }

    // 无 --srcdb：B2 须 SKIP
    let (rows_no, _d) = run_checks(
        "tst_b001",
        &fx.spec,
        &fx.cand,
        Some(&fx.narr),
        Some(&fx.map),
        fx.db.as_deref(),
        &fx.hosts,
        None,
        60,
        140,
        true,
        false,
        false,
    );
    if status_map(&rows_no).get("B2") != Some(&"SKIP") {
        failures.push(format!(
            "无 --srcdb 时 B2 应 SKIP，实际 {:?}",
            status_map(&rows_no).get("B2")
        ));
    }

    // 负向夹具：复制 base 并变异
    let mut run_neg =
        |name: &str, code: &'static str, need_src: bool, rej: bool, mutate: &dyn Fn(&Path)| {
            let d = tmp.join(name);
            let _ = fs::remove_dir_all(&d);
            copy_dir(&base, &d);
            mutate(&d);
            let nfx = Fixture {
                spec: d.join("spec.json"),
                cand: d.join("cand.tsv"),
                narr: d.join("narr.tsv"),
                map: d.join("map.json"),
                db: if has_db {
                    Some(d.join("t.duckdb"))
                } else {
                    None
                },
                hosts: vec![d.join("host.md")],
            };
            let src = if need_src && has_db {
                nfx.db.as_deref()
            } else {
                None
            };
            let (nrows, ndep) = run_checks(
                "tst_b001",
                &nfx.spec,
                &nfx.cand,
                Some(&nfx.narr),
                Some(&nfx.map),
                nfx.db.as_deref(),
                &nfx.hosts,
                src,
                60,
                140,
                true,
                rej,
                false,
            );
            let ns = status_map(&nrows);
            if ns.get(code) != Some(&"FAIL") {
                failures.push(format!(
                    "{} 负向夹具未命中（实际 {:?}）",
                    code,
                    ns.get(code)
                ));
            }
            let fails = nrows.iter().filter(|r| r.status == "FAIL").count();
            let rc = if ndep {
                2
            } else if fails > 0 {
                1
            } else {
                0
            };
            if rc != 1 {
                failures.push(format!("{} 负向夹具退出码应为 1，实际 {}", code, rc));
            }
            if code != "B1" && ns.get("B1") != Some(&"PASS") {
                failures.push(format!(
                    "{} 负向夹具不应连带 B1（实际 {:?}）",
                    code,
                    ns.get("B1")
                ));
            }
        };

    run_neg("neg_b1", "B1", false, false, &|d: &Path| {
        fs::write(
            d.join("spec.json"),
            r#"{"tag":"tst_b001","lib":"testlib","n":4,"pk_range":[]}"#,
        )
        .unwrap();
    });
    run_neg("neg_b2", "B2", true, false, &|d: &Path| {
        let t = fs::read_to_string(d.join("cand.tsv"))
            .unwrap()
            .replace("103\t", "104\t");
        fs::write(d.join("cand.tsv"), t).unwrap();
    });
    run_neg("neg_b3", "B3", false, false, &|d: &Path| {
        let t = fs::read_to_string(d.join("narr.tsv")).unwrap();
        let mut lines: Vec<&str> = t.lines().filter(|l| !l.trim().is_empty()).collect();
        lines.pop();
        fs::write(d.join("narr.tsv"), lines.join("\n") + "\n").unwrap();
    });
    run_neg("neg_b3_short", "B3", false, false, &|d: &Path| {
        let t = fs::read_to_string(d.join("narr.tsv")).unwrap();
        let mut lines: Vec<String> = t.lines().map(|s| s.to_string()).collect();
        let parts: Vec<&str> = lines[0].split('\t').collect();
        lines[0] = format!("{}\t{}\t短句", parts[0], parts[1]);
        fs::write(d.join("narr.tsv"), lines.join("\n") + "\n").unwrap();
    });
    run_neg("neg_b3_tail", "B3", false, false, &|d: &Path| {
        let t = fs::read_to_string(d.join("narr.tsv")).unwrap();
        let mut lines: Vec<String> = t.lines().map(|s| s.to_string()).collect();
        let parts: Vec<&str> = lines[0].split('\t').collect();
        let mut probe: String = "尾标点探针"
            .chars()
            .chain(std::iter::repeat('述').take(90))
            .take(80)
            .collect();
        probe.push('。');
        lines[0] = format!("{}\t{}\t{}", parts[0], parts[1], probe);
        fs::write(d.join("narr.tsv"), lines.join("\n") + "\n").unwrap();
    });
    run_neg("neg_b4", "B4", false, false, &|d: &Path| {
        fs::write(d.join("map.json"), "{\n \"100\": \"CL-RM-000101\",\n \"101\": \"CL-RM-000102\",\n \"102\": \"CL-RM-000103\"\n}").unwrap();
    });
    run_neg("neg_b6", "B6", false, false, &|d: &Path| {
        let t = fs::read_to_string(d.join("host.md")).unwrap();
        let idx = t.rfind("\n\n<!-- ROW_MINE:").unwrap_or(t.len());
        fs::write(d.join("host.md"), format!("{}\n", &t[..idx])).unwrap();
    });
    run_neg("neg_b7", "B7", false, true, &|d: &Path| {
        let t = fs::read_to_string(d.join("cand.tsv"))
            .unwrap()
            .replace("摘要100", "pilot-synthetic 摘要");
        fs::write(d.join("cand.tsv"), t).unwrap();
    });
    if has_db {
        run_neg("neg_b2_ghost", "B2", true, false, &|d: &Path| {
            let _ =
                crate::duck::run_sql_db(&d.join("t.duckdb"), "DELETE FROM messages WHERE id=103");
        });
        run_neg("neg_b2_empty", "B2", true, false, &|d: &Path| {
            let _ = crate::duck::run_sql_db(
                &d.join("t.duckdb"),
                "UPDATE messages SET body='' WHERE id=103",
            );
        });
    } else {
        println!("· 跳过幽灵 pk 夹具（无 duckdb CLI）");
        println!("· 跳过空正文 pk 夹具（无 duckdb CLI）");
    }

    // --sampled 宽窗口
    let wide = tmp.join("sampled_wide");
    let _ = fs::remove_dir_all(&wide);
    copy_dir(&base, &wide);
    fs::write(
        wide.join("spec.json"),
        r#"{"tag":"tst_b001","lib":"testlib","n":4,"pk_range":[100,10099],"pk_missing_count":2}"#,
    )
    .unwrap();
    let wrows = run_checks(
        "tst_b001",
        &wide.join("spec.json"),
        &wide.join("cand.tsv"),
        Some(&wide.join("narr.tsv")),
        Some(&wide.join("map.json")),
        None,
        &[wide.join("host.md")],
        None,
        60,
        140,
        true,
        false,
        true,
    );
    let ws = status_map(&wrows.0);
    let wdetail = wrows
        .0
        .iter()
        .find(|r| r.code == "B1")
        .map(|r| r.detail.clone())
        .unwrap_or_default();
    if ws.get("B1") != Some(&"PASS") {
        failures.push(format!(
            "--sampled 宽窗口 B1 应 PASS，实际 {:?}：{}",
            ws.get("B1"),
            wdetail
        ));
    }
    if !wdetail.contains("未取行数 = 9994") || !wdetail.contains("有效窗口行数") {
        failures.push(format!("--sampled 未按有效窗口口径报数：{}", wdetail));
    }
    let prow = run_checks(
        "tst_b001",
        &wide.join("spec.json"),
        &wide.join("cand.tsv"),
        Some(&wide.join("narr.tsv")),
        Some(&wide.join("map.json")),
        None,
        &[wide.join("host.md")],
        None,
        60,
        140,
        true,
        false,
        false,
    );
    if status_map(&prow.0).get("B1") != Some(&"FAIL") {
        failures.push("关 --sampled 时宽窗口应按旧口径判 FAIL".to_string());
    }

    let wide2 = tmp.join("sampled_nomissing");
    let _ = fs::remove_dir_all(&wide2);
    copy_dir(&base, &wide2);
    fs::write(
        wide2.join("spec.json"),
        r#"{"tag":"tst_b001","lib":"testlib","n":4,"pk_range":[100,10099]}"#,
    )
    .unwrap();
    let r2 = run_checks(
        "tst_b001",
        &wide2.join("spec.json"),
        &wide2.join("cand.tsv"),
        Some(&wide2.join("narr.tsv")),
        Some(&wide2.join("map.json")),
        None,
        &[wide2.join("host.md")],
        None,
        60,
        140,
        true,
        false,
        true,
    );
    if status_map(&r2.0).get("B1") != Some(&"FAIL") {
        failures.push(format!(
            "--sampled 缺 pk_missing_count 时应 FAIL，实际 {:?}",
            status_map(&r2.0).get("B1")
        ));
    }

    let wide3 = tmp.join("sampled_over");
    let _ = fs::remove_dir_all(&wide3);
    copy_dir(&base, &wide3);
    fs::write(wide3.join("spec.json"), r#"{"tag":"tst_b001","lib":"testlib","n":4,"pk_range":[100,10099],"pk_missing_count":9997}"#).unwrap();
    let r3 = run_checks(
        "tst_b001",
        &wide3.join("spec.json"),
        &wide3.join("cand.tsv"),
        Some(&wide3.join("narr.tsv")),
        Some(&wide3.join("map.json")),
        None,
        &[wide3.join("host.md")],
        None,
        60,
        140,
        true,
        false,
        true,
    );
    if status_map(&r3.0).get("B1") != Some(&"FAIL") {
        failures.push(format!(
            "--sampled 实取 > 有效窗口时应 FAIL，实际 {:?}",
            status_map(&r3.0).get("B1")
        ));
    }

    let _ = fs::remove_dir_all(&tmp);
    if !failures.is_empty() {
        println!("  ❌ 判据非空自检失败：");
        for f in &failures {
            println!("     - {}", f);
        }
        return 1;
    }
    println!(
        "  ✅ 判据非空自检通过：正样本全 PASS；B1／B2／B3／B3过短／B3尾标点／B4／B6／B7{} 负向夹具与 --sampled 宽窗口口径均命中且退出码 1",
        if has_db {
            "／B2幽灵 pk／B2空正文 pk"
        } else {
            ""
        }
    );
    0
}

fn copy_dir(src: &Path, dst: &Path) {
    let _ = fs::create_dir_all(dst);
    if let Ok(rd) = fs::read_dir(src) {
        for e in rd.flatten() {
            let p = e.path();
            let name = match p.file_name() {
                Some(n) => n,
                None => continue,
            };
            let target = dst.join(name);
            if p.is_dir() {
                copy_dir(&p, &target);
            } else {
                let _ = fs::copy(&p, &target);
            }
        }
    }
}
