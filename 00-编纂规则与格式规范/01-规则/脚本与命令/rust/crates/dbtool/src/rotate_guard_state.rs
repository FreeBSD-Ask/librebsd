//! `dbtool rotate-guard-state` —— claimdb_guard 快照多槽轮换与污染识别（批 46；
//! 替代 `rotate_guard_state.py`）。
//!
//! 判据：只用快照 JSON 自带指标（`fact_max_pct`／`upd_max_pct`／`distinct/rows`）
//! 判定每个槽 `healthy`／`suspect`／`poisoned`／`unknown`；`pre`／`post` 存档、
//! `list`／`health` 列判定、`restore` 换回健康基线、`prune` 保留最近 N 槽。
//! 退出码：0 成功／1 判定失败／2 依赖或路径不可解析。
//!
//! 用法：`pre|post|list|health|restore|prune|selftest`（各带 `--base`；
//! `restore` 另有 `--slot/--best/--force/--dry-run`；`prune` 有 `--keep`；
//! `health` 有 `-v`）。输出 JSON 逐字节对齐 Python `json.dumps(indent=1,ensure_ascii=False)`。

use anyhow::Result;
use chrono::{Local, TimeZone};
use serde_json::Value;
use std::fs;
use std::path::Path;
use std::process::ExitCode;

const STATE_NAME: &str = "claimdb_guard_state.json";
const SLOT_PREFIX: &str = "claimdb_guard_state.slot-";
const DEFAULT_KEEP: i64 = 12;

const S1_FAIL: f64 = 0.25;
const S1_WARN: f64 = 0.05;
const S3_FAIL: f64 = 0.50;
const DISTINCT_FLOOR: f64 = 0.90;

const BASE_CANDIDATES: [&str; 2] = [r"D:\librebsd", r"\\DESKTOP-M5P610N\d\librebsd"];

// ---------------------------------------------------------------- 输出承载

struct Out {
    out: String,
    err: String,
    code: u8,
}

impl Out {
    fn ok() -> Self {
        Out {
            out: String::new(),
            err: String::new(),
            code: 0,
        }
    }
}

fn die2(msg: &str) -> Out {
    Out {
        out: String::new(),
        err: format!("[exit 2] {msg}\n"),
        code: 2,
    }
}

// ---------------------------------------------------------------- JSON 编码（对齐 Python）

#[derive(Clone)]
enum J {
    Null,
    Bool(bool),
    Int(i64),
    Float(f64),
    Str(String),
    Arr(Vec<J>),
    Obj(Vec<(String, J)>),
}

fn py_json_str(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\u{08}' => out.push_str("\\b"),
            '\u{0c}' => out.push_str("\\f"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

/// 复刻 Python `repr(float)`（最短往返 + 定点/科学计数阈值 -4 < decpt <= 16）。
fn py_float_repr(x: f64) -> String {
    if x.is_nan() {
        return "NaN".to_string();
    }
    if x.is_infinite() {
        return if x > 0.0 {
            "Infinity".to_string()
        } else {
            "-Infinity".to_string()
        };
    }
    if x == 0.0 {
        return if x.is_sign_negative() {
            "-0.0".to_string()
        } else {
            "0.0".to_string()
        };
    }
    let neg = x < 0.0;
    let a = x.abs();
    let s = format!("{a:e}");
    let (mant, exp_str) = s.split_once('e').expect("sci");
    let exp: i32 = exp_str.parse().expect("exp");
    let digits: String = mant.chars().filter(|c| *c != '.').collect();
    let digits = digits.trim_end_matches('0');
    let digits = if digits.is_empty() { "0" } else { digits };
    let ndigits = digits.len() as i32;
    let decpt = exp + 1;
    let mut body = String::new();
    if decpt > -4 && decpt <= 16 {
        if decpt <= 0 {
            body.push_str("0.");
            for _ in 0..(-decpt) {
                body.push('0');
            }
            body.push_str(digits);
        } else if decpt >= ndigits {
            body.push_str(digits);
            for _ in 0..(decpt - ndigits) {
                body.push('0');
            }
            body.push_str(".0");
        } else {
            let d = decpt as usize;
            body.push_str(&digits[..d]);
            body.push('.');
            body.push_str(&digits[d..]);
        }
    } else {
        body.push_str(&digits[..1]);
        if digits.len() > 1 {
            body.push('.');
            body.push_str(&digits[1..]);
        }
        let e = decpt - 1;
        let sign = if e < 0 { '-' } else { '+' };
        let mag = e.unsigned_abs();
        body.push('e');
        body.push(sign);
        body.push_str(&format!("{mag:02}"));
    }
    if neg { format!("-{body}") } else { body }
}

fn encode(j: &J, level: usize, out: &mut String) {
    match j {
        J::Null => out.push_str("null"),
        J::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
        J::Int(i) => out.push_str(&i.to_string()),
        J::Float(f) => out.push_str(&py_float_repr(*f)),
        J::Str(s) => out.push_str(&py_json_str(s)),
        J::Arr(items) => {
            if items.is_empty() {
                out.push_str("[]");
            } else {
                out.push_str("[\n");
                for (i, item) in items.iter().enumerate() {
                    for _ in 0..(level + 1) {
                        out.push(' ');
                    }
                    encode(item, level + 1, out);
                    if i + 1 < items.len() {
                        out.push(',');
                    }
                    out.push('\n');
                }
                for _ in 0..level {
                    out.push(' ');
                }
                out.push(']');
            }
        }
        J::Obj(pairs) => {
            if pairs.is_empty() {
                out.push_str("{}");
            } else {
                out.push_str("{\n");
                for (i, (k, v)) in pairs.iter().enumerate() {
                    for _ in 0..(level + 1) {
                        out.push(' ');
                    }
                    out.push_str(&py_json_str(k));
                    out.push_str(": ");
                    encode(v, level + 1, out);
                    if i + 1 < pairs.len() {
                        out.push(',');
                    }
                    out.push('\n');
                }
                for _ in 0..level {
                    out.push(' ');
                }
                out.push('}');
            }
        }
    }
}

fn jstr(s: impl Into<String>) -> J {
    J::Str(s.into())
}

fn push_json(o: &mut Out, j: &J) {
    let mut s = String::new();
    encode(j, 0, &mut s);
    o.out.push_str(&s);
    o.out.push('\n');
}

fn v2j(v: &Value) -> J {
    match v {
        Value::Null => J::Null,
        Value::Bool(b) => J::Bool(*b),
        Value::Number(n) => {
            if let Some(i) = n.as_i64() {
                J::Int(i)
            } else if let Some(u) = n.as_u64() {
                J::Int(u as i64)
            } else {
                J::Float(n.as_f64().unwrap_or(0.0))
            }
        }
        Value::String(s) => J::Str(s.clone()),
        Value::Array(a) => J::Arr(a.iter().map(v2j).collect()),
        Value::Object(m) => J::Obj(m.iter().map(|(k, v)| (k.clone(), v2j(v))).collect()),
    }
}

// ---------------------------------------------------------------- 数值辅助

fn py_round(x: f64, nd: usize) -> f64 {
    let s = format!("{x:.nd$}");
    s.parse::<f64>().unwrap_or(x)
}

fn fmt_pct2(x: f64) -> String {
    format!("{:.2}%", x * 100.0)
}
fn fmt_pct0(x: f64) -> String {
    format!("{:.0}%", x * 100.0)
}
fn fmt_f3(x: f64) -> String {
    format!("{x:.3}")
}
fn fmt_f2(x: f64) -> String {
    format!("{x:.2}")
}

enum Num {
    Int(i64),
    Float(f64),
}

fn truthy(v: &Value) -> bool {
    match v {
        Value::Null => false,
        Value::Bool(b) => *b,
        Value::Number(n) => n.as_f64().map(|f| f != 0.0).unwrap_or(false),
        Value::String(s) => !s.is_empty(),
        Value::Array(a) => !a.is_empty(),
        Value::Object(m) => !m.is_empty(),
    }
}

fn truthy_num(v: Option<&Value>) -> Num {
    match v {
        None | Some(Value::Null) => Num::Int(0),
        Some(Value::Bool(b)) => Num::Int(if *b { 1 } else { 0 }),
        Some(Value::Number(n)) => {
            if let Some(i) = n.as_i64() {
                Num::Int(i)
            } else if let Some(u) = n.as_u64() {
                Num::Int(u as i64)
            } else {
                let f = n.as_f64().unwrap_or(0.0);
                if f == 0.0 { Num::Int(0) } else { Num::Float(f) }
            }
        }
        _ => Num::Int(0),
    }
}

fn round_num(v: Option<&Value>, nd: usize) -> J {
    match truthy_num(v) {
        Num::Int(i) => J::Int(i),
        Num::Float(f) => J::Float(py_round(f, nd)),
    }
}

fn distinct_ratio(claims: &Value) -> Option<f64> {
    let obj = claims.as_object()?;
    let rows_v = obj.get("rows");
    let rows_truthy = rows_v.map(truthy).unwrap_or(false);
    if !rows_truthy {
        return None;
    }
    let rows = rows_v.and_then(|v| v.as_f64()).unwrap_or(0.0);
    if rows == 0.0 {
        return None;
    }
    let dd = obj
        .get("fact_distinct")
        .filter(|v| truthy(v))
        .and_then(|v| v.as_f64())
        .unwrap_or(0.0);
    Some(py_round(dd / rows, 6))
}

fn verdict(claims: &Value) -> (String, Vec<String>) {
    let obj = match claims.as_object() {
        Some(o) => o,
        None => {
            return (
                "unknown".to_string(),
                vec!["无 claims 深度指标（非 claims 门禁快照）".to_string()],
            );
        }
    };
    let rows_truthy = obj.get("rows").map(truthy).unwrap_or(false);
    if !rows_truthy {
        return (
            "unknown".to_string(),
            vec!["无 claims 深度指标（非 claims 门禁快照）".to_string()],
        );
    }
    let fmp = obj
        .get("fact_max_pct")
        .filter(|v| !v.is_null())
        .and_then(|v| v.as_f64());
    let ump = obj
        .get("upd_max_pct")
        .filter(|v| !v.is_null())
        .and_then(|v| v.as_f64());
    let dr = distinct_ratio(claims);
    let mut notes: Vec<String> = Vec::new();
    if let Some(f) = fmp {
        if f > S1_FAIL {
            notes.push(format!(
                "fact 单值占比 {} > {}（S1 FAIL）",
                fmt_pct2(f),
                fmt_pct0(S1_FAIL)
            ));
        }
    }
    if let Some(u) = ump {
        if u > S3_FAIL {
            notes.push(format!(
                "updated_at 单值占比 {} > {}（S3 FAIL）",
                fmt_pct2(u),
                fmt_pct0(S3_FAIL)
            ));
        }
    }
    if !notes.is_empty() {
        return ("poisoned".to_string(), notes);
    }
    if let Some(f) = fmp {
        if f > S1_WARN {
            notes.push(format!(
                "fact 单值占比 {} > {}（S1 WARN）",
                fmt_pct2(f),
                fmt_pct0(S1_WARN)
            ));
        }
    }
    if let Some(d) = dr {
        if d < DISTINCT_FLOOR {
            notes.push(format!(
                "distinct/rows {} < {}",
                fmt_f3(d),
                fmt_f2(DISTINCT_FLOOR)
            ));
        }
    }
    if !notes.is_empty() {
        return ("suspect".to_string(), notes);
    }
    let note = match dr {
        Some(d) if d != 0.0 => format!("distinct/rows {}", fmt_f3(d)),
        _ => "distinct 计数字段缺失".to_string(),
    };
    ("healthy".to_string(), vec![note])
}

// ---------------------------------------------------------------- MD5

fn md5_hex(data: &[u8]) -> String {
    const S: [u32; 64] = [
        7, 12, 17, 22, 7, 12, 17, 22, 7, 12, 17, 22, 7, 12, 17, 22, 5, 9, 14, 20, 5, 9, 14, 20, 5,
        9, 14, 20, 5, 9, 14, 20, 4, 11, 16, 23, 4, 11, 16, 23, 4, 11, 16, 23, 4, 11, 16, 23, 6, 10,
        15, 21, 6, 10, 15, 21, 6, 10, 15, 21, 6, 10, 15, 21,
    ];
    const K: [u32; 64] = [
        0xd76aa478, 0xe8c7b756, 0x242070db, 0xc1bdceee, 0xf57c0faf, 0x4787c62a, 0xa8304613,
        0xfd469501, 0x698098d8, 0x8b44f7af, 0xffff5bb1, 0x895cd7be, 0x6b901122, 0xfd987193,
        0xa679438e, 0x49b40821, 0xf61e2562, 0xc040b340, 0x265e5a51, 0xe9b6c7aa, 0xd62f105d,
        0x02441453, 0xd8a1e681, 0xe7d3fbc8, 0x21e1cde6, 0xc33707d6, 0xf4d50d87, 0x455a14ed,
        0xa9e3e905, 0xfcefa3f8, 0x676f02d9, 0x8d2a4c8a, 0xfffa3942, 0x8771f681, 0x6d9d6122,
        0xfde5380c, 0xa4beea44, 0x4bdecfa9, 0xf6bb4b60, 0xbebfbc70, 0x289b7ec6, 0xeaa127fa,
        0xd4ef3085, 0x04881d05, 0xd9d4d039, 0xe6db99e5, 0x1fa27cf8, 0xc4ac5665, 0xf4292244,
        0x432aff97, 0xab9423a7, 0xfc93a039, 0x655b59c3, 0x8f0ccc92, 0xffeff47d, 0x85845dd1,
        0x6fa87e4f, 0xfe2ce6e0, 0xa3014314, 0x4e0811a1, 0xf7537e82, 0xbd3af235, 0x2ad7d2bb,
        0xeb86d391,
    ];
    let mut a0: u32 = 0x67452301;
    let mut b0: u32 = 0xefcdab89;
    let mut c0: u32 = 0x98badcfe;
    let mut d0: u32 = 0x10325476;
    let mut msg = data.to_vec();
    let bit_len = (data.len() as u64).wrapping_mul(8);
    msg.push(0x80);
    while msg.len() % 64 != 56 {
        msg.push(0);
    }
    msg.extend_from_slice(&bit_len.to_le_bytes());
    for chunk in msg.chunks(64) {
        let mut m = [0u32; 16];
        for i in 0..16 {
            m[i] = u32::from_le_bytes([
                chunk[i * 4],
                chunk[i * 4 + 1],
                chunk[i * 4 + 2],
                chunk[i * 4 + 3],
            ]);
        }
        let (mut a, mut b, mut c, mut d) = (a0, b0, c0, d0);
        for i in 0..64 {
            let (f, g) = match i {
                0..=15 => ((b & c) | ((!b) & d), i),
                16..=31 => ((d & b) | ((!d) & c), (5 * i + 1) % 16),
                32..=47 => (b ^ c ^ d, (3 * i + 5) % 16),
                _ => (c ^ (b | (!d)), (7 * i) % 16),
            };
            let tmp = d;
            d = c;
            c = b;
            let sum = a.wrapping_add(f).wrapping_add(K[i]).wrapping_add(m[g]);
            b = b.wrapping_add(sum.rotate_left(S[i]));
            a = tmp;
        }
        a0 = a0.wrapping_add(a);
        b0 = b0.wrapping_add(b);
        c0 = c0.wrapping_add(c);
        d0 = d0.wrapping_add(d);
    }
    let mut out = String::with_capacity(32);
    for v in [a0, b0, c0, d0] {
        for byte in v.to_le_bytes() {
            out.push_str(&format!("{byte:02x}"));
        }
    }
    out
}

// ---------------------------------------------------------------- 路径与行记录

fn os_join(a: &str, b: &str) -> String {
    if b.starts_with('/') || b.starts_with('\\') || (b.len() >= 2 && b.as_bytes()[1] == b':') {
        return b.to_string();
    }
    if a.is_empty() {
        return b.to_string();
    }
    if a.ends_with('/') || a.ends_with('\\') {
        format!("{a}{b}")
    } else {
        format!("{a}\\{b}")
    }
}

fn basename(p: &str) -> String {
    match p.rfind(['/', '\\']) {
        Some(i) => p[i + 1..].to_string(),
        None => p.to_string(),
    }
}

fn resolve_base(explicit: Option<&str>) -> Option<String> {
    if let Some(e) = explicit {
        return if Path::new(e).is_dir() {
            Some(e.to_string())
        } else {
            None
        };
    }
    for c in BASE_CANDIDATES {
        if Path::new(c).is_dir() {
            return Some(c.to_string());
        }
    }
    None
}

fn backup_root(base: &str) -> String {
    os_join(base, "12-数据库备份")
}

fn state_path(base: &str) -> String {
    os_join(&backup_root(base), STATE_NAME)
}

fn at_from_meta(path: &str) -> String {
    let Ok(md) = fs::metadata(path) else {
        return String::new();
    };
    let Ok(modified) = md.modified() else {
        return String::new();
    };
    let secs: i64 = match modified.duration_since(std::time::UNIX_EPOCH) {
        Ok(d) => d.as_secs() as i64,
        Err(e) => -(e.duration().as_secs() as i64),
    };
    match Local.timestamp_opt(secs, 0).single() {
        Some(dt) => dt.format("%Y-%m-%dT%H:%M:%S").to_string(),
        None => String::new(),
    }
}

struct Row {
    unreadable: bool,
    name: String,
    path: String,
    source: String,
    size: u64,
    md5: String,
    at: String,
    schema: Option<String>,
    updated_at: J,
    claim_rows: J,
    fact_distinct: J,
    distinct_ratio: Option<f64>,
    fact_max_pct: J,
    upd_max_pct: J,
    dbs: Vec<String>,
    verdict: String,
    notes: Vec<String>,
}

impl Row {
    fn name(&self) -> &str {
        &self.name
    }
    fn md5(&self) -> &str {
        &self.md5
    }
    fn verdict(&self) -> &str {
        &self.verdict
    }

    fn to_json(&self) -> J {
        if self.unreadable {
            return J::Obj(vec![
                ("name".into(), jstr(&self.name)),
                ("path".into(), jstr(&self.path)),
                ("source".into(), jstr(&self.source)),
                ("verdict".into(), jstr("unreadable")),
                (
                    "notes".into(),
                    J::Arr(self.notes.iter().map(|s| jstr(s.as_str())).collect()),
                ),
            ]);
        }
        J::Obj(vec![
            ("name".into(), jstr(&self.name)),
            ("path".into(), jstr(&self.path)),
            ("source".into(), jstr(&self.source)),
            ("size".into(), J::Int(self.size as i64)),
            ("md5".into(), jstr(&self.md5)),
            ("at".into(), jstr(&self.at)),
            (
                "schema".into(),
                self.schema
                    .as_ref()
                    .map(|s| jstr(s.as_str()))
                    .unwrap_or(J::Null),
            ),
            ("updated_at".into(), self.updated_at.clone()),
            ("claim_rows".into(), self.claim_rows.clone()),
            ("fact_distinct".into(), self.fact_distinct.clone()),
            (
                "distinct_ratio".into(),
                self.distinct_ratio.map(J::Float).unwrap_or(J::Null),
            ),
            ("fact_max_pct".into(), self.fact_max_pct.clone()),
            ("upd_max_pct".into(), self.upd_max_pct.clone()),
            (
                "dbs".into(),
                J::Arr(self.dbs.iter().map(|s| jstr(s.as_str())).collect()),
            ),
            ("verdict".into(), jstr(&self.verdict)),
            (
                "notes".into(),
                J::Arr(self.notes.iter().map(|s| jstr(s.as_str())).collect()),
            ),
        ])
    }
}

fn unreadable_row(path: &str, source: &str, note: String) -> Row {
    Row {
        unreadable: true,
        name: basename(path),
        path: path.to_string(),
        source: source.to_string(),
        size: 0,
        md5: String::new(),
        at: String::new(),
        schema: None,
        updated_at: J::Null,
        claim_rows: J::Null,
        fact_distinct: J::Null,
        distinct_ratio: None,
        fact_max_pct: J::Null,
        upd_max_pct: J::Null,
        dbs: Vec::new(),
        verdict: "unreadable".to_string(),
        notes: vec![note],
    }
}

fn row_for(path: &str, source: &str) -> Row {
    let raw = match fs::read(path) {
        Ok(b) => b,
        Err(e) => {
            return unreadable_row(
                path,
                source,
                format!("OSError: {}", truncate(&e.to_string(), 120)),
            );
        }
    };
    let d: Value = match serde_json::from_slice(&raw) {
        Ok(v) => v,
        Err(e) => {
            return unreadable_row(
                path,
                source,
                format!("JSONDecodeError: {}", truncate(&e.to_string(), 120)),
            );
        }
    };
    let claims_v = d.get("claims").cloned().unwrap_or(Value::Null);
    let claims = if truthy(&claims_v) {
        claims_v
    } else {
        Value::Object(serde_json::Map::new())
    };
    if !claims.is_object() && truthy(&claims) {
        return unreadable_row(
            path,
            source,
            "AttributeError: 'list' object has no attribute 'get'".to_string(),
        );
    }
    let (v, notes) = verdict(&claims);
    let schema = match d.get("v") {
        Some(Value::String(s)) => Some(s.clone()),
        _ => None,
    };
    let updated_at = v2j(d.get("updated_at").unwrap_or(&Value::Null));
    let claim_rows = v2j(claims.get("rows").unwrap_or(&Value::Null));
    let fact_distinct = v2j(claims.get("fact_distinct").unwrap_or(&Value::Null));
    let dr = distinct_ratio(&claims);
    let fmp = round_num(claims.get("fact_max_pct"), 8);
    let ump = round_num(claims.get("upd_max_pct"), 8);
    let mut dbs: Vec<String> = Vec::new();
    if let Some(Value::Object(m)) = d.get("dbs") {
        dbs = m.keys().cloned().collect();
        dbs.sort();
    }
    let size = fs::metadata(path).map(|m| m.len()).unwrap_or(0);
    let md5 = md5_hex(&raw);
    let at = at_from_meta(path);
    Row {
        unreadable: false,
        name: basename(path),
        path: path.to_string(),
        source: source.to_string(),
        size,
        md5,
        at,
        schema,
        updated_at,
        claim_rows,
        fact_distinct,
        distinct_ratio: dr,
        fact_max_pct: fmp,
        upd_max_pct: ump,
        dbs,
        verdict: v,
        notes,
    }
}

fn truncate(s: &str, n: usize) -> String {
    s.chars().take(n).collect()
}

fn all_slots(base: &str) -> Vec<Row> {
    let root = backup_root(base);
    let mut names: Vec<String> = Vec::new();
    if let Ok(rd) = fs::read_dir(&root) {
        for e in rd.flatten() {
            let name = e.file_name().to_string_lossy().into_owned();
            if name.starts_with(SLOT_PREFIX) && name.ends_with(".json") {
                names.push(name);
            }
        }
    }
    names.sort();
    names
        .iter()
        .map(|n| row_for(&os_join(&root, n), "slot"))
        .collect()
}

fn dump(o: &mut Out, rows: &[Row]) {
    let arr = J::Arr(rows.iter().map(|r| r.to_json()).collect());
    push_json(o, &arr);
}

fn next_slot_path(base: &str, md5hex: &str) -> String {
    let root = backup_root(base);
    let now = Local::now();
    let ts = format!(
        "{}{:06}",
        now.format("%Y%m%dT%H%M%S"),
        now.timestamp_subsec_micros()
    );
    let md5_8 = &md5hex[..8.min(md5hex.len())];
    let mut p = os_join(&root, &format!("{SLOT_PREFIX}{ts}-{md5_8}.json"));
    let mut k = 2;
    while Path::new(&p).exists() {
        p = os_join(&root, &format!("{SLOT_PREFIX}{ts}-{md5_8}_{k}.json"));
        k += 1;
    }
    p
}

fn atomic_copy(src: &str, dst: &str) {
    // 对齐 Python `atomic_copy`：同目录临时件写入内容（mtime=当前时间）+ 原子替换，
    // 故目的件 mtime 为「复制时刻」而非源件 mtime。`std::fs::copy` 在 Windows 上会
    // 保留源 mtime（CopyFileEx 语义），会让 `at` 字段与 Python 不一致。
    let data = match fs::read(src) {
        Ok(d) => d,
        Err(_) => return,
    };
    let dst_path = Path::new(dst);
    let dir = dst_path.parent().unwrap_or_else(|| Path::new("."));
    let uniq = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let tmp = dir.join(format!(".rgs_tmp_{}_{}", std::process::id(), uniq));
    if fs::write(&tmp, &data).is_ok() && fs::rename(&tmp, dst_path).is_err() {
        let _ = fs::remove_file(&tmp);
    }
}

// ---------------------------------------------------------------- 子命令

fn cmd_adopt(base_arg: Option<&str>, label: &str) -> Out {
    let base = match resolve_base(base_arg) {
        Some(b) => b,
        None => {
            return die2(&format!(
                "仓库根不可解析：{} 均不可达；请用 --base 显式指定",
                BASE_CANDIDATES.join("、")
            ));
        }
    };
    let sp = state_path(&base);
    if !Path::new(&sp).is_file() {
        return die2(&format!(
            "无快照可存档：{sp} 不存在（先跑一次 claimdb_guard 生成基线）"
        ));
    }
    let cur = row_for(&sp, "live");
    let dup = all_slots(&base).iter().any(|r| r.md5() == cur.md5());
    let dst = next_slot_path(&base, cur.md5());
    atomic_copy(&sp, &dst);
    let row = row_for(&dst, label);
    let mut o = Out::ok();
    let mut obj = match row.to_json() {
        J::Obj(p) => p,
        _ => Vec::new(),
    };
    obj.push(("duplicated".into(), J::Bool(dup)));
    obj.push((
        "note".into(),
        jstr(if dup {
            "与既有槽内容相同，轮换未推进基线"
        } else {
            "已存档"
        }),
    ));
    push_json(&mut o, &J::Arr(vec![J::Obj(obj)]));
    o
}

fn cmd_list(base_arg: Option<&str>) -> Out {
    let base = match resolve_base(base_arg) {
        Some(b) => b,
        None => return die2("仓库根不可解析"),
    };
    let mut rows = all_slots(&base);
    let sp = state_path(&base);
    let live = if Path::new(&sp).is_file() {
        vec![row_for(&sp, "live")]
    } else {
        Vec::new()
    };
    let mut all = live;
    all.append(&mut rows);
    let mut o = Out::ok();
    dump(&mut o, &all);
    o
}

fn cmd_health(base_arg: Option<&str>, verbose: bool) -> Out {
    let base = match resolve_base(base_arg) {
        Some(b) => b,
        None => return die2("仓库根不可解析"),
    };
    let rows = all_slots(&base);
    let good: Vec<&Row> = rows.iter().filter(|r| r.verdict() == "healthy").collect();
    let bad = rows
        .iter()
        .filter(|r| matches!(r.verdict(), "poisoned" | "suspect" | "unreadable"))
        .count();
    let newest_healthy = good.last().map(|r| jstr(r.name())).unwrap_or(J::Null);
    let newest_slot = rows.last().map(|r| jstr(r.name())).unwrap_or(J::Null);
    let summary = J::Obj(vec![
        ("total".into(), J::Int(rows.len() as i64)),
        ("healthy".into(), J::Int(good.len() as i64)),
        ("bad".into(), J::Int(bad as i64)),
        ("newest_healthy".into(), newest_healthy),
        ("newest_slot".into(), newest_slot),
    ]);
    let mut o = Out::ok();
    push_json(&mut o, &summary);
    if verbose {
        dump(&mut o, &rows);
    }
    o.code = if good.is_empty() { 1 } else { 0 };
    o
}

fn python_list_repr(names: &[String]) -> String {
    let inner: Vec<String> = names.iter().map(|n| format!("'{n}'")).collect();
    format!("[{}]", inner.join(", "))
}

fn cmd_restore(base_arg: Option<&str>, slot: Option<&str>, force: bool, dry_run: bool) -> Out {
    let base = match resolve_base(base_arg) {
        Some(b) => b,
        None => return die2("仓库根不可解析"),
    };
    let rows = all_slots(&base);
    if rows.is_empty() {
        return die2("无槽可恢复（先 pre/post 存档）");
    }
    let t: &Row;
    if let Some(s) = slot {
        let target: Vec<&Row> = rows
            .iter()
            .filter(|r| r.name() == s || r.name().ends_with(s))
            .collect();
        if target.is_empty() {
            let names: Vec<String> = rows.iter().map(|r| r.name().to_string()).collect();
            return die2(&format!(
                "找不到槽：{s}；现有：{}",
                python_list_repr(&names)
            ));
        }
        t = target[target.len() - 1];
    } else {
        let good: Vec<&Row> = rows.iter().filter(|r| r.verdict() == "healthy").collect();
        if good.is_empty() {
            let slots = J::Arr(
                rows.iter()
                    .map(|r| {
                        J::Obj(vec![
                            ("name".into(), jstr(r.name())),
                            ("verdict".into(), jstr(r.verdict())),
                            (
                                "notes".into(),
                                J::Arr(r.notes.iter().map(|s| jstr(s.as_str())).collect()),
                            ),
                        ])
                    })
                    .collect(),
            );
            let doc = J::Obj(vec![
                ("ok".into(), J::Bool(false)),
                ("error".into(), jstr("无健康槽可恢复")),
                ("slots".into(), slots),
            ]);
            let mut o = Out::ok();
            push_json(&mut o, &doc);
            o.code = 1;
            return o;
        }
        t = good[good.len() - 1];
    }
    if t.verdict() != "healthy" && !force {
        let doc = J::Obj(vec![
            ("ok".into(), J::Bool(false)),
            ("slot".into(), jstr(t.name())),
            ("verdict".into(), jstr(t.verdict())),
            (
                "notes".into(),
                J::Arr(t.notes.iter().map(|s| jstr(s.as_str())).collect()),
            ),
            (
                "hint".into(),
                jstr("污染／可疑槽会污染门禁基线；确认无误后加 --force"),
            ),
        ]);
        let mut o = Out::ok();
        push_json(&mut o, &doc);
        o.code = 1;
        return o;
    }
    let sp = state_path(&base);
    if dry_run {
        let cur = if Path::new(&sp).is_file() {
            Some(row_for(&sp, "live"))
        } else {
            None
        };
        let current = match &cur {
            None => J::Null,
            Some(c) => J::Obj(vec![
                ("md5".into(), jstr(c.md5())),
                ("at".into(), jstr(&c.at)),
                ("verdict".into(), jstr(c.verdict())),
                (
                    "distinct_ratio".into(),
                    c.distinct_ratio.map(J::Float).unwrap_or(J::Null),
                ),
            ]),
        };
        let changed = cur.as_ref().map(|c| c.md5() != t.md5()).unwrap_or(false);
        let doc = J::Obj(vec![
            ("ok".into(), J::Bool(true)),
            ("dry_run".into(), J::Bool(true)),
            ("would_restore".into(), jstr(t.name())),
            ("verdict".into(), jstr(t.verdict())),
            ("slot_at".into(), jstr(&t.at)),
            (
                "slot_distinct_ratio".into(),
                t.distinct_ratio.map(J::Float).unwrap_or(J::Null),
            ),
            ("current".into(), current),
            ("changed".into(), J::Bool(changed)),
            ("into".into(), jstr(&sp)),
            ("note".into(), jstr("未写入。去掉 --dry-run 执行真实替换")),
        ]);
        let mut o = Out::ok();
        push_json(&mut o, &doc);
        return o;
    }
    let pre: Option<String> = if Path::new(&sp).is_file() {
        let p = os_join(&backup_root(&base), &format!("{STATE_NAME}.pre_restore"));
        atomic_copy(&sp, &p);
        let _prev = row_for(&p, "pre_restore");
        Some(p)
    } else {
        None
    };
    atomic_copy(&t.path, &sp);
    let doc = J::Obj(vec![
        ("ok".into(), J::Bool(true)),
        ("restored".into(), jstr(t.name())),
        ("verdict".into(), jstr(t.verdict())),
        (
            "distinct_ratio".into(),
            t.distinct_ratio.map(J::Float).unwrap_or(J::Null),
        ),
        ("fact_max_pct".into(), t.fact_max_pct.clone()),
        ("into".into(), jstr(&sp)),
        (
            "previous_backup".into(),
            pre.as_ref().map(|p| jstr(basename(p))).unwrap_or(J::Null),
        ),
        (
            "next".into(),
            jstr("重跑 claimdb_guard.py 即对该基线比对（S2/S4 重新有效）"),
        ),
    ]);
    let mut o = Out::ok();
    push_json(&mut o, &doc);
    o
}

fn cmd_prune(base_arg: Option<&str>, keep_arg: i64) -> Out {
    let base = match resolve_base(base_arg) {
        Some(b) => b,
        None => return die2("仓库根不可解析"),
    };
    let rows = all_slots(&base);
    let keep = keep_arg.max(1) as usize;
    let start = rows.len().saturating_sub(keep);
    let mut keep_set: Vec<String> = rows[start..].iter().map(|r| r.name().to_string()).collect();
    let healthy: Vec<String> = rows
        .iter()
        .filter(|r| r.verdict() == "healthy")
        .map(|r| r.name().to_string())
        .collect();
    for h in healthy.iter().rev() {
        if !keep_set.contains(h) {
            keep_set.push(h.clone());
            break;
        }
    }
    let mut removed: Vec<J> = Vec::new();
    for r in &rows {
        if keep_set.contains(&r.name) {
            continue;
        }
        let _ = fs::remove_file(Path::new(&r.path));
        removed.push(J::Obj(vec![
            ("name".into(), jstr(r.name())),
            ("verdict".into(), jstr(r.verdict())),
        ]));
    }
    keep_set.sort();
    let remaining = rows.iter().filter(|r| keep_set.contains(&r.name)).count();
    let doc = J::Obj(vec![
        (
            "kept".into(),
            J::Arr(keep_set.iter().map(|s| jstr(s.as_str())).collect()),
        ),
        ("removed".into(), J::Arr(removed)),
        ("remaining".into(), J::Int(remaining as i64)),
    ]);
    let mut o = Out::ok();
    push_json(&mut o, &doc);
    o
}

// ---------------------------------------------------------------- 帮助文本

const TOP_USAGE: &str = "usage: rotate_guard_state.py [-h]\n                             {pre,post,list,health,restore,prune,selftest} ...\n";

const TOP_HELP: &str = "usage: rotate_guard_state.py [-h]\n                             {pre,post,list,health,restore,prune,selftest} ...\n\nclaimdb_guard 快照多槽轮换与污染识别（不修改 claimdb_guard.py）\n\npositional arguments:\n  {pre,post,list,health,restore,prune,selftest}\n    pre                 运行前门禁运行后存档当前快照\n    post                运行门禁运行后存档当前快照\n    list                全部槽＋健康判定\n    health              只报判定；无健康槽 exit 1\n    restore             把单槽基线换回指定槽／最近健康槽\n    prune               保留最近 N 个槽（健康槽兜底保留 1 个）\n    selftest            判据非空自检\n\noptions:\n  -h, --help            show this help message and exit\n";

fn sub_help(cmd: &str) -> String {
    match cmd {
        "pre" => "usage: rotate_guard_state.py pre [-h] [--base <仓库根>]\n\noptions:\n  -h, --help    show this help message and exit\n  --base <仓库根>\n".to_string(),
        "post" => "usage: rotate_guard_state.py post [-h] [--base <仓库根>]\n\noptions:\n  -h, --help    show this help message and exit\n  --base <仓库根>\n".to_string(),
        "list" => "usage: rotate_guard_state.py list [-h] [--base <仓库根>]\n\noptions:\n  -h, --help    show this help message and exit\n  --base <仓库根>\n".to_string(),
        "health" => "usage: rotate_guard_state.py health [-h] [--base <仓库根>] [-v]\n\noptions:\n  -h, --help     show this help message and exit\n  --base <仓库根>\n  -v, --verbose\n".to_string(),
        "restore" => "usage: rotate_guard_state.py restore [-h] [--base <仓库根>] [--slot <槽名>]\n                                     [--best] [--force] [--dry-run]\n\noptions:\n  -h, --help    show this help message and exit\n  --base <仓库根>\n  --slot <槽名>\n  --best        取最近的健康槽（默认）\n  --force       允许恢复污染／可疑槽\n  --dry-run     只打印将替换的槽，不写入\n".to_string(),
        "prune" => "usage: rotate_guard_state.py prune [-h] [--base <仓库根>] [--keep KEEP]\n\noptions:\n  -h, --help    show this help message and exit\n  --base <仓库根>\n  --keep KEEP\n".to_string(),
        _ => "usage: rotate_guard_state.py selftest [-h]\n\noptions:\n  -h, --help  show this help message and exit\n".to_string(),
    }
}

fn sub_usage(cmd: &str) -> String {
    let h = sub_help(cmd);
    h.lines().next().unwrap_or("").to_string()
}

fn arg_err(usage: &str, prog: &str, msg: &str) -> Out {
    Out {
        out: String::new(),
        err: format!("{usage}\n{prog}: error: {msg}\n"),
        code: 2,
    }
}

// ---------------------------------------------------------------- 参数解析

struct Parsed {
    base: Option<String>,
    slot: Option<String>,
    force: bool,
    dry_run: bool,
    verbose: bool,
    keep: i64,
}

fn parse_sub(cmd: &str, rest: &[String]) -> std::result::Result<Parsed, Out> {
    let mut p = Parsed {
        base: None,
        slot: None,
        force: false,
        dry_run: false,
        verbose: false,
        keep: DEFAULT_KEEP,
    };
    let usage = sub_usage(cmd);
    let prog = format!("rotate_guard_state.py {cmd}");
    let mut unrecognized: Vec<String> = Vec::new();
    let mut i = 0;
    while i < rest.len() {
        let a = rest[i].as_str();
        if a == "-h" || a == "--help" {
            return Err(Out {
                out: sub_help(cmd),
                err: String::new(),
                code: 0,
            });
        }
        if let Some(v) = a.strip_prefix("--base=") {
            p.base = Some(v.to_string());
        } else if a == "--base" {
            if i + 1 >= rest.len() || rest[i + 1].starts_with('-') {
                return Err(arg_err(
                    &usage,
                    &prog,
                    "argument --base: expected one argument",
                ));
            }
            i += 1;
            p.base = Some(rest[i].clone());
        } else if let Some(v) = a.strip_prefix("--slot=") {
            p.slot = Some(v.to_string());
        } else if a == "--slot" {
            if i + 1 >= rest.len() || rest[i + 1].starts_with('-') {
                return Err(arg_err(
                    &usage,
                    &prog,
                    "argument --slot: expected one argument",
                ));
            }
            i += 1;
            p.slot = Some(rest[i].clone());
        } else if let Some(v) = a.strip_prefix("--keep=") {
            match v.trim().parse::<i64>() {
                Ok(n) => p.keep = n,
                Err(_) => {
                    return Err(arg_err(
                        &usage,
                        &prog,
                        &format!("argument --keep: invalid int value: '{v}'"),
                    ));
                }
            }
        } else if a == "--keep" {
            if i + 1 >= rest.len() || rest[i + 1].starts_with('-') {
                return Err(arg_err(
                    &usage,
                    &prog,
                    "argument --keep: expected one argument",
                ));
            }
            i += 1;
            let v = rest[i].clone();
            match v.trim().parse::<i64>() {
                Ok(n) => p.keep = n,
                Err(_) => {
                    return Err(arg_err(
                        &usage,
                        &prog,
                        &format!("argument --keep: invalid int value: '{v}'"),
                    ));
                }
            }
        } else if a == "--best" {
            // 默认即取最近健康槽
        } else if a == "--force" {
            p.force = true;
        } else if a == "--dry-run" {
            p.dry_run = true;
        } else if a == "-v" || a == "--verbose" {
            p.verbose = true;
        } else {
            unrecognized.push(a.to_string());
        }
        i += 1;
    }
    if !unrecognized.is_empty() {
        return Err(arg_err(
            &usage,
            &prog,
            &format!("unrecognized arguments: {}", unrecognized.join(" ")),
        ));
    }
    Ok(p)
}

// ---------------------------------------------------------------- 自检

fn selftest() -> Out {
    let base_dir = std::env::temp_dir().join(format!(
        "rgs_selftest_{}_{}",
        std::process::id(),
        std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0)
    ));
    let _ = fs::create_dir_all(&base_dir);
    let mut fails: Vec<String> = Vec::new();

    macro_rules! chk {
        ($name:expr, $cond:expr, $detail:expr) => {
            if !$cond {
                let d: String = $detail;
                fails.push(if d.is_empty() {
                    $name.to_string()
                } else {
                    format!("{}　{}", $name, d)
                });
            }
        };
    }

    fn mk(base_dir: &Path, name: &str, claims: &Value) -> String {
        let b = base_dir.join(name);
        let r = b.join("12-数据库备份");
        let _ = fs::create_dir_all(&r);
        let _ = fs::create_dir_all(b.join("04-现代研究文献"));
        let d = serde_json::json!({
            "v": "1.0",
            "updated_at": "2026-10-17T00:00:00",
            "claims": claims,
            "dbs": {"historical_claims": {"total_rows": 2000000, "tables": {}, "at": "x"}}
        });
        let _ = fs::write(r.join(STATE_NAME), serde_json::to_string(&d).unwrap());
        b.to_string_lossy().into_owned()
    }

    let healthy = serde_json::json!({"rows": 490449, "fact_distinct": 487325,
        "fact_max_pct": 0.0001733, "upd_max_pct": 0.0531});
    let poisoned = serde_json::json!({"rows": 484684, "fact_distinct": 12166,
        "fact_max_pct": 0.974883, "upd_max_pct": 0.974883});
    let suspect = serde_json::json!({"rows": 490449, "fact_distinct": 300000,
        "fact_max_pct": 0.08, "upd_max_pct": 0.1});

    // T1 健康判定
    chk!(
        "T1 健康判定",
        verdict(&healthy).0 == "healthy",
        verdict(&healthy).0.clone()
    );
    // T2 污染判定
    let (v2, n2) = verdict(&poisoned);
    chk!(
        "T2 污染判定",
        v2 == "poisoned" && n2.iter().any(|x| x.contains("S1 FAIL")),
        format!("{v2} {n2:?}")
    );
    // T3 可疑判定
    chk!(
        "T3 可疑判定",
        verdict(&suspect).0 == "suspect",
        String::new()
    );
    // T4 缺指标
    let empty = serde_json::json!({});
    chk!(
        "T4 缺指标",
        verdict(&empty).0 == "unknown" && verdict(&Value::Null).0 == "unknown",
        String::new()
    );

    // T5/T6 pre 健康槽 -> post 污染槽
    let b1 = mk(&base_dir, "r1", &healthy);
    let o = cmd_adopt(Some(&b1), "pre");
    chk!("T5 pre 建槽", o.code == 0, String::new());
    let sp1 = state_path(&b1);
    let mut d: Value = serde_json::from_slice(&fs::read(&sp1).unwrap()).unwrap();
    d["claims"] = poisoned.clone();
    fs::write(&sp1, serde_json::to_string(&d).unwrap()).unwrap();
    let o = cmd_adopt(Some(&b1), "post");
    chk!("T6 post 建槽", o.code == 0, String::new());
    let o = cmd_list(Some(&b1));
    let j: Value = serde_json::from_str(o.out.trim()).unwrap();
    let arr = j.as_array().unwrap();
    let names: Vec<String> = arr
        .iter()
        .map(|r| r["name"].as_str().unwrap_or("").to_string())
        .collect();
    chk!(
        "T7 两槽＋live",
        o.code == 0
            && arr.len() == 3
            && names
                .last()
                .map(|n| n.starts_with(SLOT_PREFIX))
                .unwrap_or(false),
        format!("{} {names:?}", o.code)
    );

    // T8 health
    let o = cmd_health(Some(&b1), false);
    let h: Value = serde_json::from_str(o.out.trim()).unwrap();
    chk!(
        "T8 health 计数",
        o.code == 0 && h["total"].as_i64() == Some(2) && h["healthy"].as_i64() == Some(1),
        h.to_string()
    );
    // T8b 最新槽＝刚建的污染槽
    let o = cmd_list(Some(&b1));
    let ls: Value = serde_json::from_str(o.out.trim()).unwrap();
    let lsarr = ls.as_array().unwrap();
    let slots: Vec<&Value> = lsarr
        .iter()
        .filter(|r| r["source"].as_str() == Some("slot"))
        .collect();
    let newest = slots.last().unwrap();
    chk!(
        "T8b 最新槽＝刚建的污染槽",
        newest["verdict"].as_str() == Some("poisoned"),
        newest.to_string()
    );
    // T8c 最新健康槽≠最新槽
    chk!(
        "T8c 最新健康槽≠最新槽",
        h["newest_healthy"].as_str() != newest["name"].as_str(),
        h.to_string()
    );

    // T9 restore --best
    let o = cmd_restore(Some(&b1), None, false, false);
    let j: Value = serde_json::from_str(o.out.trim()).unwrap();
    chk!(
        "T9 restore --best 选健康槽",
        o.code == 0 && j["verdict"].as_str() == Some("healthy"),
        j.to_string()
    );
    let restored: Value = serde_json::from_slice(&fs::read(&sp1).unwrap()).unwrap();
    chk!(
        "T9b 内容确已换回健康基线",
        restored["claims"]["fact_distinct"].as_i64() == healthy["fact_distinct"].as_i64(),
        restored["claims"].to_string()
    );

    let poison_name = all_slots(&b1)
        .iter()
        .filter(|r| r.verdict() == "poisoned")
        .map(|r| r.name().to_string())
        .next_back()
        .unwrap();
    // T10 污染槽拒恢复
    let o = cmd_restore(Some(&b1), Some(&poison_name), false, false);
    let j: Value = serde_json::from_str(o.out.trim()).unwrap();
    chk!(
        "T10 污染槽拒恢复",
        o.code == 1 && j["verdict"].as_str() == Some("poisoned"),
        j.to_string()
    );
    // T11 --force 放行
    let o = cmd_restore(Some(&b1), Some(&poison_name), true, false);
    let j: Value = serde_json::from_str(o.out.trim()).unwrap();
    chk!(
        "T11 --force 放行",
        o.code == 0 && j["verdict"].as_str() == Some("poisoned"),
        j.to_string()
    );
    // T16 dry-run
    let o = cmd_restore(Some(&b1), None, false, true);
    let j: Value = serde_json::from_str(o.out.trim()).unwrap();
    let after: Value = serde_json::from_slice(&fs::read(&sp1).unwrap()).unwrap();
    chk!(
        "T16a dry-run 不写入（live 仍为污染态）",
        o.code == 0
            && j["dry_run"].as_bool() == Some(true)
            && j["verdict"].as_str() == Some("healthy")
            && after["claims"]["fact_distinct"].as_i64() == poisoned["fact_distinct"].as_i64(),
        j.to_string()
    );
    chk!(
        "T16b dry-run 报出当前态与待换槽",
        j["changed"].as_bool() == Some(true)
            && j["current"]["verdict"].as_str() == Some("poisoned")
            && j["would_restore"].as_str() != Some(STATE_NAME),
        j.to_string()
    );

    // T12 prune --keep 1
    let b2 = mk(&base_dir, "r2", &healthy);
    let _ = cmd_adopt(Some(&b2), "pre");
    let o = cmd_prune(Some(&b2), 1);
    let rem = all_slots(&b2);
    chk!(
        "T12 prune 后仍有槽",
        o.code == 0 && !rem.is_empty(),
        format!("{rem:?}", rem = rem.len())
    );

    // T13 无快照 exit 2
    let b3 = mk(&base_dir, "r3", &healthy);
    let _ = fs::remove_file(state_path(&b3));
    let o = cmd_adopt(Some(&b3), "pre");
    chk!("T13 无快照 exit 2", o.code == 2, String::new());

    // T14 不可达 base exit 2
    let not_exist = base_dir.join("not_exist");
    let o = cmd_adopt(Some(&not_exist.to_string_lossy()), "pre");
    chk!("T14 不可达 base exit 2", o.code == 2, String::new());

    // T15 md5 去重
    let b4 = mk(&base_dir, "r4", &healthy);
    let _ = cmd_adopt(Some(&b4), "pre");
    let o = cmd_adopt(Some(&b4), "pre");
    let j: Value = serde_json::from_str(o.out.trim()).unwrap();
    chk!(
        "T15 内容未变标记 duplicated",
        o.code == 0 && j[0]["duplicated"].as_bool() == Some(true),
        j.to_string()
    );

    let _ = fs::remove_dir_all(&base_dir);
    let mut o = Out::ok();
    if fails.is_empty() {
        o.out.push_str("PASS\n");
    } else {
        o.out.push_str("FAIL\n");
        for f in &fails {
            o.out.push_str("  FAIL | ");
            o.out.push_str(f);
            o.out.push('\n');
        }
    }
    o.out.push_str(&format!(
        "自检结论：{}\n",
        if fails.is_empty() {
            "全部通过".to_string()
        } else {
            format!("{} 项未通过", fails.len())
        }
    ));
    o.code = if fails.is_empty() { 0 } else { 1 };
    o
}

// ---------------------------------------------------------------- 入口

pub fn run(_root: &Path, argv: &[String]) -> Result<ExitCode> {
    let cmds = [
        "pre", "post", "list", "health", "restore", "prune", "selftest",
    ];
    if argv.is_empty() {
        let o = arg_err(
            TOP_USAGE,
            "rotate_guard_state.py",
            "the following arguments are required: cmd",
        );
        return emit(o);
    }
    let cmd = argv[0].as_str();
    if cmd == "-h" || cmd == "--help" {
        print!("{}", translate_newlines(TOP_HELP));
        return Ok(ExitCode::from(0));
    }
    if !cmds.contains(&cmd) {
        let o = arg_err(
            TOP_USAGE,
            "rotate_guard_state.py",
            &format!(
                "argument cmd: invalid choice: '{cmd}' (choose from 'pre', 'post', 'list', 'health', 'restore', 'prune', 'selftest')"
            ),
        );
        return emit(o);
    }
    let rest = &argv[1..];
    if cmd == "selftest" {
        if rest.iter().any(|a| a == "-h" || a == "--help") {
            print!("{}", translate_newlines(&sub_help("selftest")));
            return Ok(ExitCode::from(0));
        }
        return emit(selftest());
    }
    let p = match parse_sub(cmd, rest) {
        Ok(p) => p,
        Err(o) => return emit(o),
    };
    let o = match cmd {
        "pre" => cmd_adopt(p.base.as_deref(), "pre"),
        "post" => cmd_adopt(p.base.as_deref(), "post"),
        "list" => cmd_list(p.base.as_deref()),
        "health" => cmd_health(p.base.as_deref(), p.verbose),
        "restore" => cmd_restore(p.base.as_deref(), p.slot.as_deref(), p.force, p.dry_run),
        "prune" => cmd_prune(p.base.as_deref(), p.keep),
        _ => unreachable!(),
    };
    emit(o)
}

fn emit(o: Out) -> Result<ExitCode> {
    let out = translate_newlines(&o.out);
    let err = translate_newlines(&o.err);
    if !out.is_empty() {
        print!("{out}");
    }
    if !err.is_empty() {
        eprint!("{err}");
    }
    Ok(ExitCode::from(o.code))
}

/// 复刻 Python 文本模式（newline=None）在 Windows 上把 `\n` 译为 `\r\n`。
fn translate_newlines(s: &str) -> String {
    if cfg!(windows) {
        s.replace('\n', "\r\n")
    } else {
        s.to_string()
    }
}
