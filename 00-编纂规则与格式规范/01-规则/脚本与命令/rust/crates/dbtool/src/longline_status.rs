//! `dbtool longline-status` —— 全项目长线任务状态聚合器（替代 `_longline_status.py`）。
//!
//! 登记表 `01-项目管理/01-编纂规划与报告归档/长线任务总登记表.md` 的数字由本器派生；
//! 默认与 `--json`／`--emit-block`／`--check`／`--progress` 均**只读**。
//! 唯一写操作是 `--write-block`：仅重写登记表 `BEGIN…END` 之间的机读块，
//! 写前打印 SHA-256 与字节数（零副本），写后断言块外内容逐字节未变；
//! 原子替换失败则整份未动（临时件清理）。
//!
//! 口径与 Python 版逐项一致（数字、分隔符、顺序、⚠ 文案、退出码）；
//! `--deep` 的只读子进程白名单与 `_duck` 查询等价（改用 DuckDB CLI `-readonly`）。
//! 零 unsafe。

use anyhow::{Context, Result, bail};
use chrono::{Local, NaiveDateTime, TimeZone};
use regex::Regex;
use serde_json::{Map, Value};
use sha2::{Digest, Sha256};
use std::collections::BTreeSet;
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode, Stdio};
use std::time::{Duration, Instant, UNIX_EPOCH};

use crate::json_text::escape_json;

const BLOCK_BEGIN: &str = "<!-- LONGLINE_STATUS_BEGIN";
const BLOCK_END: &str = "LONGLINE_STATUS_END -->";
const PY: &str = "C:/Program Files/Python315/python.exe";

/// 已登记「权威源丢失」债务的线（源缺失时 WARN，否则 FAIL）。
const SOURCE_LOST_DEBT: &[(&str, &str)] = &[
    ("usenet7", "TD-033"),
    ("mail2d", "TD-033"),
    ("H1", "TD-033"),
    ("H2", "TD-033"),
    ("H3", "TD-033"),
    ("H4", "TD-033"),
    ("H5", "TD-033"),
];

const M2_SCOPE: &[&str] = &[
    "01-freebsd",
    "02-netbsd",
    "03-openbsd",
    "04-dragonfly",
    "06-other-bsd",
];
const H3_LIBS: &[&str] = &[
    "freebsd-hackers",
    "freebsd-current",
    "freebsd-doc",
    "freebsd-stable",
];
const H4_LIBS: &[&str] = &[
    "freebsd-gnome",
    "netbsd-bugs",
    "openbsd_mail",
    "pkgsrc-bugs",
    "tech-kern",
];
const H2_LIBS: &[&str] = &[
    "freebsd-ports",
    "freebsd-bugs",
    "freebsd-net",
    "freebsd-isp",
];

#[derive(Clone, Copy)]
pub struct Args {
    pub deep: bool,
    pub json: bool,
    pub emit_block: bool,
    pub write_block: bool,
    pub check: bool,
    pub progress: bool,
    pub max_age_days: i64,
}

pub fn run(root: &Path, args: Args) -> Result<ExitCode> {
    let ctx = Ctx::new(root);
    let lines = collect(&ctx);
    if args.json {
        print_json(&lines);
        return Ok(ExitCode::SUCCESS);
    }
    if args.emit_block {
        emit_block(&lines);
        return Ok(ExitCode::SUCCESS);
    }
    if args.write_block {
        return Ok(ExitCode::from(write_block(&ctx, &lines) as u8));
    }
    if args.progress {
        return Ok(ExitCode::from(progress_report(&ctx, &lines) as u8));
    }
    if args.check {
        return Ok(ExitCode::from(check(&ctx, &lines, args.max_age_days) as u8));
    }
    print_table(&lines);
    if args.deep {
        run_deep(&ctx, &lines);
    }
    Ok(ExitCode::SUCCESS)
}

// ---------------------------------------------------------------- 上下文
struct Ctx {
    root: PathBuf,
    drm: PathBuf,
    registry: PathBuf,
    debt_register: PathBuf,
    s64: PathBuf,
    trav: PathBuf,
}

impl Ctx {
    fn new(root: &Path) -> Self {
        Ctx {
            root: root.to_path_buf(),
            drm: root.join("script/_db_row_mining"),
            registry: root.join("01-项目管理/01-编纂规划与报告归档/长线任务总登记表.md"),
            debt_register: root.join("01-项目管理/02-工程决策与技术债/技术债登记.md"),
            s64: root.join("05-卷册大纲/目录/data/outline.txt"),
            trav: root.join("04-现代研究文献/rowmine_traversal.duckdb"),
        }
    }

    fn p(&self, parts: &[&str]) -> PathBuf {
        let mut p = self.root.clone();
        for x in parts {
            p = p.join(x);
        }
        p
    }
}

// ---------------------------------------------------------------- 有序 JSON
/// 保留插入顺序的 JSON 值（serde_json 默认按 BTreeMap 排序键，无法与 Python 逐字节对齐）。
#[derive(Clone)]
enum J {
    Null,
    Bool(bool),
    Int(i64),
    UInt(u64),
    Float(f64),
    Str(String),
    Arr(Vec<J>),
    Obj(Vec<(String, J)>),
}

fn obj(pairs: Vec<(&str, J)>) -> J {
    J::Obj(pairs.into_iter().map(|(k, v)| (k.to_string(), v)).collect())
}

fn s(v: impl Into<String>) -> J {
    J::Str(v.into())
}

fn arr_str(items: &[String]) -> J {
    J::Arr(items.iter().map(|x| J::Str(x.clone())).collect())
}

fn is_empty_j(v: &J) -> bool {
    match v {
        J::Obj(p) => p.is_empty(),
        J::Arr(a) => a.is_empty(),
        _ => false,
    }
}

fn fmt_float(x: f64) -> String {
    if x.is_nan() {
        "NaN".to_string()
    } else if x.is_infinite() {
        if x.is_sign_negative() {
            "-Infinity".to_string()
        } else {
            "Infinity".to_string()
        }
    } else {
        format!("{x:?}")
    }
}

fn indent(out: &mut String, level: usize) {
    for _ in 0..level {
        out.push(' ');
    }
}

fn write_j(out: &mut String, j: &J, level: usize) {
    match j {
        J::Null => out.push_str("null"),
        J::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
        J::Int(n) => out.push_str(&n.to_string()),
        J::UInt(n) => out.push_str(&n.to_string()),
        J::Float(x) => out.push_str(&fmt_float(*x)),
        J::Str(text) => {
            out.push('"');
            escape_json(out, text);
            out.push('"');
        }
        J::Arr(items) => {
            if items.is_empty() {
                out.push_str("[]");
                return;
            }
            out.push('[');
            for (i, item) in items.iter().enumerate() {
                if i > 0 {
                    out.push(',');
                }
                out.push('\n');
                indent(out, level + 1);
                write_j(out, item, level + 1);
            }
            out.push('\n');
            indent(out, level);
            out.push(']');
        }
        J::Obj(pairs) => {
            if pairs.is_empty() {
                out.push_str("{}");
                return;
            }
            out.push('{');
            for (i, (k, v)) in pairs.iter().enumerate() {
                if i > 0 {
                    out.push(',');
                }
                out.push('\n');
                indent(out, level + 1);
                out.push('"');
                escape_json(out, k);
                out.push_str("\": ");
                write_j(out, v, level + 1);
            }
            out.push('\n');
            indent(out, level);
            out.push('}');
        }
    }
}

fn to_pretty(j: &J) -> String {
    let mut out = String::new();
    write_j(&mut out, j, 0);
    out
}

fn j_num(j: &J) -> Option<f64> {
    match j {
        J::Int(n) => Some(*n as f64),
        J::UInt(n) => Some(*n as f64),
        J::Float(x) => Some(*x),
        _ => None,
    }
}

fn v_num(v: &Value) -> Option<f64> {
    match v {
        Value::Number(n) => n
            .as_i64()
            .map(|x| x as f64)
            .or_else(|| n.as_u64().map(|x| x as f64))
            .or_else(|| n.as_f64()),
        _ => None,
    }
}

/// Python 字典相等口径：对象键序无关，数值跨 int／float 相等。
fn jeq(a: &J, b: &Value) -> bool {
    match (a, b) {
        (J::Null, Value::Null) => true,
        (J::Bool(x), Value::Bool(y)) => x == y,
        (J::Str(x), Value::String(y)) => x == y,
        (J::Arr(xs), Value::Array(ys)) => {
            xs.len() == ys.len() && xs.iter().zip(ys.iter()).all(|(x, y)| jeq(x, y))
        }
        (J::Obj(xs), Value::Object(ys)) => {
            xs.len() == ys.len()
                && xs
                    .iter()
                    .all(|(k, x)| ys.get(k).map(|y| jeq(x, y)).unwrap_or(false))
        }
        _ => match (j_num(a), v_num(b)) {
            (Some(x), Some(y)) => x == y,
            _ => false,
        },
    }
}

fn py_str_repr(text: &str) -> String {
    let mut out = String::new();
    out.push('\'');
    for ch in text.chars() {
        match ch {
            '\\' => out.push_str("\\\\"),
            '\'' => out.push_str("\\'"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c => out.push(c),
        }
    }
    out.push('\'');
    out
}

fn py_repr_v(v: &Value) -> String {
    match v {
        Value::Null => "None".to_string(),
        Value::Bool(b) => (if *b { "True" } else { "False" }).to_string(),
        Value::Number(n) => n.to_string(),
        Value::String(x) => py_str_repr(x),
        Value::Array(items) => format!(
            "[{}]",
            items.iter().map(py_repr_v).collect::<Vec<_>>().join(", ")
        ),
        Value::Object(m) => format!(
            "{{{}}}",
            m.iter()
                .map(|(k, v)| format!("{}: {}", py_str_repr(k), py_repr_v(v)))
                .collect::<Vec<_>>()
                .join(", ")
        ),
    }
}

fn py_repr_j(j: &J) -> String {
    match j {
        J::Null => "None".to_string(),
        J::Bool(b) => (if *b { "True" } else { "False" }).to_string(),
        J::Int(n) => n.to_string(),
        J::UInt(n) => n.to_string(),
        J::Float(x) => fmt_float(*x),
        J::Str(text) => py_str_repr(text),
        J::Arr(items) => format!(
            "[{}]",
            items.iter().map(py_repr_j).collect::<Vec<_>>().join(", ")
        ),
        J::Obj(pairs) => format!(
            "{{{}}}",
            pairs
                .iter()
                .map(|(k, v)| format!("{}: {}", py_str_repr(k), py_repr_j(v)))
                .collect::<Vec<_>>()
                .join(", ")
        ),
    }
}

// ---------------------------------------------------------------- 读盘与格式化
fn read_required(path: &Path) -> Result<String> {
    let bytes = fs::read(path).with_context(|| format!("无法读取 {}", path.display()))?;
    Ok(String::from_utf8_lossy(&bytes).into_owned())
}

fn read_strict(path: &Path) -> Result<String> {
    let bytes = fs::read(path).with_context(|| format!("无法读取 {}", path.display()))?;
    String::from_utf8(bytes).with_context(|| format!("{} 不是合法 UTF-8", path.display()))
}

fn load_json(path: &Path) -> Result<Value> {
    let text = read_required(path)?;
    let text = text.trim_start_matches('\u{feff}');
    serde_json::from_str(text).with_context(|| format!("JSON 解析失败：{}", path.display()))
}

fn src_stat(path: &Path) -> Option<(String, u64)> {
    let meta = fs::metadata(path).ok()?;
    let modified = meta.modified().ok()?;
    let dur = modified.duration_since(UNIX_EPOCH).ok()?;
    let dt = Local
        .timestamp_opt(dur.as_secs() as i64, dur.subsec_nanos())
        .single()?;
    Some((dt.format("%Y-%m-%dT%H:%M").to_string(), meta.len()))
}

fn now_stamp(fmt: &str) -> String {
    Local::now().format(fmt).to_string()
}

fn comma(n: i64) -> String {
    let neg = n < 0;
    let digits = n.unsigned_abs().to_string();
    let mut out = String::new();
    for (i, ch) in digits.chars().enumerate() {
        if i > 0 && (digits.len() - i) % 3 == 0 {
            out.push(',');
        }
        out.push(ch);
    }
    if neg { format!("-{out}") } else { out }
}

fn to_int(v: Option<&Value>) -> i64 {
    match v {
        None | Some(Value::Null) => 0,
        Some(Value::Number(n)) => n
            .as_i64()
            .or_else(|| n.as_u64().map(|x| x as i64))
            .or_else(|| n.as_f64().map(|x| x as i64))
            .unwrap_or(0),
        Some(Value::String(x)) => x
            .trim()
            .parse::<i64>()
            .unwrap_or_else(|_| x.trim().parse::<f64>().map(|f| f as i64).unwrap_or(0)),
        Some(Value::Bool(b)) => i64::from(*b),
        _ => 0,
    }
}

fn disp(v: Option<&Value>) -> String {
    match v {
        None | Some(Value::Null) => "None".to_string(),
        Some(Value::String(x)) => x.clone(),
        Some(Value::Number(n)) => n.to_string(),
        Some(Value::Bool(b)) => (if *b { "True" } else { "False" }).to_string(),
        Some(other) => other.to_string(),
    }
}

fn trunc_chars(text: &str, n: usize) -> String {
    text.chars().take(n).collect()
}

fn pad(text: &str, width: usize) -> String {
    let len = text.chars().count();
    if len >= width {
        text.to_string()
    } else {
        format!("{text}{}", " ".repeat(width - len))
    }
}

fn py_round2(x: f64) -> f64 {
    (x * 100.0).round_ties_even() / 100.0
}

// ---------------------------------------------------------------- DuckDB CLI
fn duck_bin() -> String {
    if let Ok(v) = std::env::var("DUCKDB_BIN") {
        if Path::new(&v).is_absolute() {
            return v;
        }
    }
    exe_resolve::resolve("duckdb")
        .to_string_lossy()
        .into_owned()
}

fn duck_rows(db: &Path, sql: &str) -> Result<Vec<Value>> {
    let out = Command::new(duck_bin())
        .arg("-readonly")
        .arg("-json")
        .arg("-c")
        .arg(sql)
        .arg(db)
        .output()
        .with_context(|| format!("无法执行 {} 查询 {}", duck_bin(), db.display()))?;
    if !out.status.success() {
        bail!(
            "duckdb 查询失败（{}）：{}",
            db.display(),
            String::from_utf8_lossy(&out.stderr).trim()
        );
    }
    let text = String::from_utf8_lossy(&out.stdout);
    let text = text.trim();
    if text.is_empty() {
        return Ok(Vec::new());
    }
    match serde_json::from_str::<Value>(text)? {
        Value::Array(rows) => Ok(rows),
        other => bail!("期望 JSON 数组，实得：{other}"),
    }
}

fn ledger_frontier(rec: &Value) -> Option<String> {
    let records = rec.get("records").and_then(|r| r.as_array())?;
    for r in records.iter().rev() {
        let tags = r.get("tags").and_then(|t| t.as_array());
        if let Some(tags) = tags {
            if let Some(last) = tags.last().and_then(|x| x.as_str()) {
                return Some(last.to_string());
            }
        }
    }
    None
}

// ---------------------------------------------------------------- 探针类型
struct Probe {
    status: String,
    progress: String,
    values: J,
    sources: Vec<PathBuf>,
}

fn probe(status: &str, progress: String, values: J, sources: Vec<PathBuf>) -> Option<Probe> {
    Some(Probe {
        status: status.to_string(),
        progress,
        values,
        sources,
    })
}

type ProbeFn = fn(&Ctx) -> Result<Option<Probe>>;

#[derive(Clone, Copy, PartialEq, Eq)]
enum DeepKind {
    None,
    Usenet7,
    Mail2d,
    H5,
}

// ---------------------------------------------------------------- 各线探针
fn probe_usenet7(c: &Ctx) -> Result<Option<Probe>> {
    // 原机读源在 script/_db_row_mining/（临时目录，可被清理）；缺失时回退读归档重建件
    // （TD-033 偿还：2026-12-09 从 usenet_mail.duckdb 逐组对账重建并入库）。
    let live = c.drm.join("_PROGRESS_AUDIT_7GROUPS_20260915.json");
    let rebuilt = c.p(&[
        "01-项目管理",
        "01-编纂规划与报告归档",
        "长线任务归档总登记表",
        "01-usenet行级挖掘7组",
        "progress_audit_7groups_rebuilt-20261209.json",
    ]);
    let p = if live.exists() {
        live
    } else if rebuilt.exists() {
        rebuilt
    } else {
        return Ok(None);
    };
    let d = load_json(&p)?;
    let map = d
        .as_object()
        .ok_or_else(|| anyhow::anyhow!("根节点不是对象"))?;
    let (mut tot, mut read, mut rem, mut segs) = (0i64, 0i64, 0i64, 0i64);
    let mut open_ids: Vec<String> = Vec::new();
    for (k, v) in map {
        tot += to_int(v.get("total"));
        read += to_int(v.get("read"));
        rem += to_int(v.get("remaining"));
        segs += to_int(v.get("segs_rem"));
        if to_int(v.get("remaining")) > 0 {
            open_ids.push(k.clone());
        }
    }
    open_ids.sort();
    if tot == 0 {
        bail!("division by zero");
    }
    let pct = read as f64 / tot as f64 * 100.0;
    let open_text = if open_ids.is_empty() {
        "无".to_string()
    } else {
        open_ids.join(",")
    };
    // 只列实际存在的源：long_task_state.json 的 by_list 细账若尚缺，不冒充为已读源。
    let mut srcs = vec![p.clone()];
    let lts = c.drm.join("long_task_state.json");
    if lts.exists() {
        srcs.push(lts);
    }
    Ok(probe(
        if open_ids.is_empty() {
            "CLOSED"
        } else {
            "ACTIVE"
        },
        format!(
            "七组已读 {}/{}（{:.2}%）｜剩余段 {}｜开放组 {}",
            comma(read),
            comma(tot),
            pct,
            segs,
            open_text
        ),
        obj(vec![
            ("total", J::Int(tot)),
            ("read", J::Int(read)),
            ("remaining", J::Int(rem)),
            ("segments_remaining", J::Int(segs)),
            ("open_lists", arr_str(&open_ids)),
        ]),
        srcs,
    ))
}

fn probe_mail2d(c: &Ctx) -> Result<Option<Probe>> {
    let p = c.drm.join("mail2d_read_ledger.json");
    if !p.exists() {
        return Ok(None);
    }
    let d = load_json(&p)?;
    let vals: Vec<&Value> = match d.get("items") {
        Some(Value::Object(m)) => m.values().collect(),
        Some(Value::Array(a)) => a.iter().collect(),
        _ => Vec::new(),
    };
    let n = vals.len() as i64;
    let mut tot = 0i64;
    let mut read = 0i64;
    let (mut comp, mut inprog, mut pending, mut comp_msgs) = (0i64, 0i64, 0i64, 0i64);
    for v in &vals {
        let msgs = to_int(v.get("messages"));
        tot += msgs;
        read += to_int(v.get("read_effective"));
        match v.get("status").and_then(|x| x.as_str()) {
            Some("completed") => {
                comp += 1;
                comp_msgs += msgs;
            }
            Some("in_progress") => inprog += 1,
            Some("pending") => pending += 1,
            _ => {}
        }
    }
    let cp = c.drm.join("mail2d_catalog_by_size.json");
    let mut note = String::new();
    let mut srcs = vec![p.clone()];
    if cp.exists() {
        let cd = load_json(&cp)?;
        let citems: Vec<&Value> = cd
            .get("items")
            .and_then(|x| x.as_array())
            .map(|a| {
                a.iter()
                    .filter(|x| {
                        let path = x.get("path").and_then(|p| p.as_str()).unwrap_or("");
                        M2_SCOPE.iter().any(|s| path.contains(s))
                    })
                    .collect()
            })
            .unwrap_or_default();
        let ccomp = citems
            .iter()
            .filter(|x| x.get("traversal_status").and_then(|t| t.as_str()) == Some("completed"))
            .count();
        note = format!("｜catalog 下界 {}/{}", ccomp, citems.len());
        srcs.push(cp);
    }
    let n_pct = if n > 0 {
        comp as f64 / n as f64 * 100.0
    } else {
        0.0
    };
    let r_pct = if tot > 0 {
        read as f64 / tot as f64 * 100.0
    } else {
        0.0
    };
    Ok(probe(
        if comp < n { "ACTIVE" } else { "CLOSED" },
        format!(
            "闭环库 {}/{}（{:.2}%）｜全库 {} 封｜已判读 {}（{:.2}%）｜completed {}／in_progress {}／pending {}{}",
            comp,
            n,
            n_pct,
            comma(tot),
            comma(read),
            r_pct,
            comp,
            inprog,
            pending,
            note
        ),
        obj(vec![
            ("libs", J::Int(n)),
            ("closed_libs", J::Int(comp)),
            ("total_msgs", J::Int(tot)),
            ("read_effective", J::Int(read)),
            ("in_progress", J::Int(inprog)),
            ("pending", J::Int(pending)),
            ("completed_msgs", J::Int(comp_msgs)),
        ]),
        srcs,
    ))
}

fn probe_h1(c: &Ctx) -> Result<Option<Probe>> {
    let p = c.drm.join("_h1_state.json");
    if !p.exists() {
        return Ok(None);
    }
    let d = load_json(&p)?;
    let t = d.get("totals").cloned().unwrap_or(Value::Null);
    let mut batches: Vec<&Value> = Vec::new();
    if let Some(libs) = d.get("libs").and_then(|x| x.as_array()) {
        for lib in libs {
            if let Some(bs) = lib.get("batches").and_then(|x| x.as_array()) {
                batches.extend(bs.iter());
            }
        }
    }
    let state = |b: &Value| {
        b.get("state")
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .to_string()
    };
    let done = batches.iter().filter(|b| state(b) == "committed").count() as i64;
    let inprog = batches
        .iter()
        .filter(|b| {
            matches!(
                state(b).as_str(),
                "dumped" | "split" | "cand" | "registered"
            )
        })
        .count() as i64;
    let read_rows: i64 = batches
        .iter()
        .filter(|b| {
            matches!(
                state(b).as_str(),
                "committed" | "dumped" | "cand" | "registered" | "narrated" | "outlined"
            )
        })
        .map(|b| to_int(b.get("n")))
        .sum();
    let tot_v = if !batches.is_empty() {
        Some(Value::from(batches.len() as i64))
    } else {
        t.get("batches").cloned()
    };
    let tot = to_int(tot_v.as_ref());
    let mut stale: Vec<String> = Vec::new();
    if let Some(Value::Number(_) | Value::String(_)) = t.get("done_batches") {
        if to_int(t.get("done_batches")) != done {
            stale.push(format!(
                "totals.done_batches={}≠明细 {}",
                disp(t.get("done_batches")),
                done
            ));
        }
    }
    let mut prog = format!(
        "{} 库（freebsd-questions）｜{} 行｜批 {}/{} 闭环",
        disp(t.get("libs")),
        comma(to_int(t.get("rows"))),
        done,
        disp(tot_v.as_ref())
    );
    if inprog > 0 {
        prog.push_str(&format!("｜在途 {inprog}"));
    }
    if !stale.is_empty() {
        prog.push_str(&format!("｜⚠ {}（已按明细取值）", stale.join("、")));
    }
    Ok(probe(
        if tot > done { "ACTIVE" } else { "CLOSED" },
        prog,
        obj(vec![
            ("libs", j_from_opt(t.get("libs"))),
            ("rows", j_from_opt(t.get("rows"))),
            ("read_rows", J::Int(read_rows)),
            ("batches", j_from_opt(tot_v.as_ref())),
            ("done_batches", J::Int(done)),
            ("in_progress", J::Int(inprog)),
        ]),
        vec![p],
    ))
}

fn j_from_opt(v: Option<&Value>) -> J {
    match v {
        None | Some(Value::Null) => J::Null,
        Some(Value::Bool(b)) => J::Bool(*b),
        Some(Value::Number(n)) => {
            if let Some(i) = n.as_i64() {
                J::Int(i)
            } else if let Some(u) = n.as_u64() {
                J::UInt(u)
            } else {
                J::Float(n.as_f64().unwrap_or(0.0))
            }
        }
        Some(Value::String(x)) => J::Str(x.clone()),
        Some(Value::Array(items)) => J::Arr(items.iter().map(|x| j_from_opt(Some(x))).collect()),
        Some(Value::Object(m)) => J::Obj(
            m.iter()
                .map(|(k, v)| (k.clone(), j_from_opt(Some(v))))
                .collect(),
        ),
    }
}

fn probe_h2(c: &Ctx) -> Result<Option<Probe>> {
    let p = c.drm.join("mail2d_read_ledger.json");
    if !p.exists() {
        return Ok(None);
    }
    let d = load_json(&p)?;
    let empty = Map::new();
    let items = d.get("items").and_then(|x| x.as_object()).unwrap_or(&empty);
    let (mut n, mut eff, mut jud, mut tot) = (0i64, 0i64, 0i64, 0i64);
    let mut closed: Vec<String> = Vec::new();
    let mut missing: Vec<String> = Vec::new();
    let mut last_batch: Vec<(String, String)> = Vec::new();
    let mut ports_rem = 0i64;
    for lib in H2_LIBS {
        let Some(rec) = items.get(*lib) else {
            missing.push(lib.to_string());
            continue;
        };
        n += 1;
        let m = to_int(rec.get("messages"));
        eff += to_int(rec.get("read_effective"));
        jud += to_int(rec.get("read_judged"));
        tot += m;
        if *lib == "freebsd-ports" {
            ports_rem = m - to_int(rec.get("read_effective"));
        }
        if rec.get("status").and_then(|x| x.as_str()) == Some("completed") {
            closed.push(lib.to_string());
        }
        if let Some(tag) = ledger_frontier(rec) {
            if !tag.is_empty() {
                last_batch.push((lib.to_string(), tag));
            }
        }
    }
    let pct = if tot > 0 {
        eff as f64 / tot as f64 * 100.0
    } else {
        0.0
    };
    let mut prog = format!(
        "{} 库｜已读 {}/{}（{:.2}%，台账口径）",
        n,
        comma(eff),
        comma(tot),
        pct
    );
    if !closed.is_empty() {
        prog.push_str(&format!(
            "｜已 completed {}（{}）",
            closed.len(),
            closed.join("、")
        ));
    }
    if ports_rem != 0 {
        prog.push_str(&format!("｜ports 余 {}", comma(ports_rem)));
    }
    if !last_batch.is_empty() {
        let mut sorted = last_batch.clone();
        sorted.sort_by(|a, b| a.0.cmp(&b.0));
        prog.push_str("｜前沿 ");
        prog.push_str(
            &sorted
                .iter()
                .map(|(k, v)| format!("{k}@{v}"))
                .collect::<Vec<_>>()
                .join("、"),
        );
    }
    if !missing.is_empty() {
        prog.push_str(&format!("｜⚠ 台账缺库 {}", missing.join("、")));
    }
    let status = if closed.is_empty() {
        "ACTIVE"
    } else if closed.len() as i64 == n {
        "CLOSED"
    } else {
        "ACTIVE"
    };
    Ok(probe(
        status,
        prog,
        obj(vec![
            ("libs", J::Int(n)),
            ("libs_found", J::Int(n)),
            ("libs_missing", arr_str(&missing)),
            ("closed_libs", J::Int(closed.len() as i64)),
            ("messages", J::Int(tot)),
            ("read_effective", J::Int(eff)),
            ("read_judged", J::Int(jud)),
            ("ports_remaining", J::Int(ports_rem)),
            (
                "last_batch",
                J::Obj(
                    last_batch
                        .into_iter()
                        .map(|(k, v)| (k, J::Str(v)))
                        .collect(),
                ),
            ),
        ]),
        vec![p],
    ))
}

fn probe_h3(c: &Ctx) -> Result<Option<Probe>> {
    let p = c.drm.join("mail2d_read_ledger.json");
    if !p.exists() {
        return Ok(None);
    }
    let d = load_json(&p)?;
    let empty = Map::new();
    let items = d.get("items").and_then(|x| x.as_object()).unwrap_or(&empty);
    let (mut tot, mut eff, mut jud) = (0i64, 0i64, 0i64);
    let mut closed: Vec<String> = Vec::new();
    let mut missing: Vec<String> = Vec::new();
    let mut last_tag: Vec<(String, String)> = Vec::new();
    for lib in H3_LIBS {
        let Some(rec) = items.get(*lib) else {
            missing.push(lib.to_string());
            continue;
        };
        tot += to_int(rec.get("messages"));
        eff += to_int(rec.get("read_effective"));
        jud += to_int(rec.get("read_judged"));
        if rec.get("status").and_then(|x| x.as_str()) == Some("completed") {
            closed.push(lib.to_string());
        }
        if let Some(tag) = ledger_frontier(rec) {
            if !tag.is_empty() {
                last_tag.push((lib.to_string(), tag));
            }
        }
    }
    let n = H3_LIBS.len() as i64 - missing.len() as i64;
    let pct = if tot > 0 {
        eff as f64 / tot as f64 * 100.0
    } else {
        0.0
    };
    let mut prog = format!("{} 库｜{}/{}（{:.2}%）", n, comma(eff), comma(tot), pct);
    if !closed.is_empty() {
        prog.push_str(&format!(
            "｜已 completed {}（{}）",
            closed.len(),
            closed.join("、")
        ));
    } else {
        prog.push_str("｜0 库 completed（四库均 in_progress）");
    }
    if !last_tag.is_empty() {
        let mut sorted = last_tag.clone();
        sorted.sort_by(|a, b| a.0.cmp(&b.0));
        prog.push_str("｜前沿 ");
        prog.push_str(
            &sorted
                .iter()
                .map(|(k, v)| format!("{k}@{v}"))
                .collect::<Vec<_>>()
                .join("、"),
        );
    }
    if !missing.is_empty() {
        prog.push_str(&format!("｜⚠ 台账缺库 {}", missing.join("、")));
    }
    let status = if closed.is_empty() {
        "ACTIVE"
    } else if closed.len() as i64 == n {
        "CLOSED"
    } else {
        "ACTIVE"
    };
    Ok(probe(
        status,
        prog,
        obj(vec![
            ("libs", J::Int(n)),
            ("libs_found", J::Int(n)),
            ("libs_missing", arr_str(&missing)),
            ("closed_libs", J::Int(closed.len() as i64)),
            ("messages", J::Int(tot)),
            ("read_effective", J::Int(eff)),
            ("read_judged", J::Int(jud)),
            (
                "last_batch",
                J::Obj(last_tag.into_iter().map(|(k, v)| (k, J::Str(v))).collect()),
            ),
        ]),
        vec![p],
    ))
}

fn probe_h4(c: &Ctx) -> Result<Option<Probe>> {
    let p = c.drm.join("mail2d_read_ledger.json");
    if !p.exists() {
        return Ok(None);
    }
    let d = load_json(&p)?;
    let empty = Map::new();
    let items = d.get("items").and_then(|x| x.as_object()).unwrap_or(&empty);
    let (mut n, mut eff, mut jud, mut tot, mut nseg) = (0i64, 0i64, 0i64, 0i64, 0i64);
    let mut closed: Vec<String> = Vec::new();
    let mut missing: Vec<String> = Vec::new();
    let mut last_tag: Vec<(String, String)> = Vec::new();
    for lib in H4_LIBS {
        let Some(rec) = items.get(*lib) else {
            missing.push(lib.to_string());
            continue;
        };
        n += 1;
        tot += to_int(rec.get("messages"));
        eff += to_int(rec.get("read_effective"));
        jud += to_int(rec.get("read_judged"));
        nseg += rec
            .get("records")
            .and_then(|x| x.as_array())
            .map(|a| a.len() as i64)
            .unwrap_or(0);
        if rec.get("status").and_then(|x| x.as_str()) == Some("completed") {
            closed.push(lib.to_string());
        }
        if let Some(tag) = ledger_frontier(rec) {
            if !tag.is_empty() {
                last_tag.push((lib.to_string(), tag));
            }
        }
    }
    let pct = if tot > 0 {
        eff as f64 / tot as f64 * 100.0
    } else {
        0.0
    };
    let mut prog = format!(
        "{} 库｜台账 {} 段｜已读 {}/{}（{:.2}%，台账口径）",
        n,
        nseg,
        comma(eff),
        comma(tot),
        pct
    );
    if !closed.is_empty() {
        prog.push_str(&format!(
            "｜已 completed {}（{}）",
            closed.len(),
            closed.join("、")
        ));
    }
    if !last_tag.is_empty() {
        let mut sorted = last_tag.clone();
        sorted.sort_by(|a, b| a.0.cmp(&b.0));
        prog.push_str("｜前沿 ");
        prog.push_str(
            &sorted
                .iter()
                .map(|(k, v)| format!("{k}@{v}"))
                .collect::<Vec<_>>()
                .join("、"),
        );
    }
    if !missing.is_empty() {
        prog.push_str(&format!("｜⚠ 台账缺库 {}", missing.join("、")));
    }
    let status = if closed.is_empty() {
        "ACTIVE"
    } else if closed.len() as i64 == n {
        "CLOSED"
    } else {
        "ACTIVE"
    };
    Ok(probe(
        status,
        prog,
        obj(vec![
            ("libs", J::Int(n)),
            ("libs_found", J::Int(n)),
            ("libs_missing", arr_str(&missing)),
            ("segments", J::Int(nseg)),
            ("closed_libs", J::Int(closed.len() as i64)),
            ("messages", J::Int(tot)),
            ("read", J::Int(eff)),
            ("read_judged", J::Int(jud)),
            (
                "last_batch",
                J::Obj(last_tag.into_iter().map(|(k, v)| (k, J::Str(v))).collect()),
            ),
        ]),
        vec![p],
    ))
}

fn probe_h5(c: &Ctx) -> Result<Option<Probe>> {
    let p = c.drm.join("_h5_state.json");
    if !p.exists() {
        return Ok(None);
    }
    let d = load_json(&p)?;
    let libs = d
        .get("libs")
        .and_then(|x| x.as_array())
        .cloned()
        .unwrap_or_default();
    let mut tot = 0i64;
    let mut st_off = 0i64;
    let mut nb = 0i64;
    let mut nb_done = 0i64;
    for e in &libs {
        tot += to_int(e.get("total"));
        st_off += to_int(e.get("offset"));
        let batches = e.get("batches").and_then(|x| x.as_array());
        if let Some(bs) = batches {
            nb += bs.len() as i64;
            nb_done += bs
                .iter()
                .filter(|b| b.get("state").and_then(|x| x.as_str()) == Some("committed"))
                .count() as i64;
        }
    }
    let lp = c.drm.join("mail2d_read_ledger.json");
    let mut rj = 0i64;
    let mut closed = 0i64;
    let mut srcs = vec![p.clone()];
    if lp.exists() {
        let ld = load_json(&lp)?;
        let empty = Map::new();
        let items = ld
            .get("items")
            .and_then(|x| x.as_object())
            .unwrap_or(&empty);
        for e in &libs {
            let name = e.get("name").and_then(|x| x.as_str()).unwrap_or("");
            let Some(it) = items.get(name) else { continue };
            rj += to_int(it.get("read_judged"));
            if it.get("status").and_then(|x| x.as_str()) == Some("completed") {
                closed += 1;
            }
        }
        srcs.push(lp.clone());
    }
    let t = d.get("totals").cloned().unwrap_or(Value::Null);
    let mut stale: Vec<String> = Vec::new();
    if t.get("rows").is_some_and(|v| !v.is_null()) && to_int(t.get("rows")) != tot {
        stale.push(format!(
            "totals.rows={}≠逐库合计{}",
            disp(t.get("rows")),
            comma(tot)
        ));
    }
    if t.get("batches").is_some_and(|v| !v.is_null()) && to_int(t.get("batches")) != nb {
        stale.push(format!(
            "totals.batches={}≠明细{}",
            disp(t.get("batches")),
            nb
        ));
    }
    if rj > st_off {
        stale.push(format!("lib offset 合计落后台账{}行", comma(rj - st_off)));
    }
    let pct = if tot > 0 {
        rj as f64 * 100.0 / tot as f64
    } else {
        0.0
    };
    let mut prog = format!(
        "{} 库｜已读 {}/{}（{:.2}%，台账口径）｜批 {}/{} 闭环",
        libs.len(),
        comma(rj),
        comma(tot),
        pct,
        nb_done,
        nb
    );
    if srcs.last() == Some(&lp) {
        prog.push_str(&format!("｜台账 closed {}/{}", closed, libs.len()));
    }
    if !stale.is_empty() {
        prog.push_str(&format!("｜⚠ {}（已按逐库＋台账取值）", stale.join("、")));
    }
    Ok(probe(
        if libs.is_empty() { "CLOSED" } else { "ACTIVE" },
        prog,
        obj(vec![
            ("libs", J::Int(libs.len() as i64)),
            ("rows", J::Int(tot)),
            ("read_rows", J::Int(rj)),
            ("state_offset_sum", J::Int(st_off)),
            ("batches", J::Int(nb)),
            ("done_batches", J::Int(nb_done)),
            ("closed_libs_ledger", J::Int(closed)),
        ]),
        srcs,
    ))
}

fn probe_t1(c: &Ctx) -> Result<Option<Probe>> {
    if !c.trav.exists() {
        return Ok(None);
    }
    let rows = duck_rows(
        &c.trav,
        "SELECT COUNT(*) AS n, CAST(SUM(CASE WHEN status='done' THEN 1 ELSE 0 END) AS BIGINT) AS done \
         FROM event_window WHERE tier='T1'",
    )?;
    let row = rows.first().ok_or_else(|| anyhow::anyhow!("无返回行"))?;
    let n = to_int(row.get("n"));
    let done = to_int(row.get("done"));
    Ok(probe(
        if n == done { "CLOSED" } else { "ACTIVE" },
        format!("事件窗 T1 {done}/{n} done"),
        obj(vec![("windows", J::Int(n)), ("done", J::Int(done))]),
        vec![c.trav.clone()],
    ))
}

fn probe_t2(c: &Ctx) -> Result<Option<Probe>> {
    if !c.trav.exists() {
        return Ok(None);
    }
    let rows = duck_rows(
        &c.trav,
        "SELECT surveyed, claims FROM db_progress WHERE lower(db) LIKE '%dragonfly%'",
    )?;
    let Some(row) = rows.first() else {
        return Ok(None);
    };
    let surveyed = to_int(row.get("surveyed"));
    let claims = to_int(row.get("claims"));
    Ok(probe(
        "DORMANT",
        format!(
            "dragonfly_mail：已 survey {}｜claim {}（窗口级进度见 R2_TASK 文档）",
            comma(surveyed),
            claims
        ),
        obj(vec![
            ("surveyed", J::Int(surveyed)),
            ("claims", J::Int(claims)),
        ]),
        vec![c.trav.clone()],
    ))
}

fn probe_s64(c: &Ctx) -> Result<Option<Probe>> {
    if !c.s64.exists() {
        return Ok(None);
    }
    let (mut vol, mut ch, mut sec) = (0i64, 0i64, 0i64);
    for ln in read_required(&c.s64)?.split('\n') {
        if ln.starts_with("## ") {
            ch += 1;
        } else if ln.starts_with("# ") {
            vol += 1;
        } else if ln.starts_with("- ") {
            sec += 1;
        }
    }
    Ok(probe(
        "ACTIVE",
        format!("{vol} 卷 {ch} 章 {sec} 节"),
        obj(vec![
            ("volumes", J::Int(vol)),
            ("chapters", J::Int(ch)),
            ("sections", J::Int(sec)),
        ]),
        vec![c.s64.clone()],
    ))
}

fn probe_landing05(c: &Ctx) -> Result<Option<Probe>> {
    let mp = c.p(&["05-卷册大纲", "映射", "mapping.tsv"]);
    let inv = c.p(&["05-卷册大纲", "映射", "inventory.tsv"]);
    let total = read_required(&inv)?
        .split('\n')
        .skip(1)
        .filter(|ln| ln.matches('/').count() >= 3)
        .count() as i64;
    let mut srcs = vec![inv];
    if mp.exists() {
        let text = read_required(&mp)?;
        let mut counts: Vec<(String, i64)> = Vec::new();
        let mut hdr: Option<Vec<String>> = None;
        for ln in text.split('\n') {
            let cols: Vec<&str> = ln.split('\t').collect();
            match &hdr {
                None => hdr = Some(cols.iter().map(|x| x.to_string()).collect()),
                Some(h) => {
                    if cols.len() == h.len() {
                        if let Some(pos) = h.iter().position(|x| x == "status") {
                            let k = cols[pos].to_string();
                            if let Some(e) = counts.iter_mut().find(|(kk, _)| *kk == k) {
                                e.1 += 1;
                            } else {
                                counts.push((k, 1));
                            }
                        }
                    }
                }
            }
        }
        srcs.push(mp);
        let done = counts
            .iter()
            .find(|(k, _)| k == "CONFIRMED")
            .map(|(_, v)| *v)
            .unwrap_or(0);
        let mut sorted = counts.clone();
        sorted.sort_by(|a, b| a.0.cmp(&b.0));
        let parts = sorted
            .iter()
            .map(|(k, v)| format!("{k} {v}"))
            .collect::<Vec<_>>()
            .join("／");
        let mut values = counts
            .iter()
            .map(|(k, v)| (k.clone(), J::Int(*v)))
            .collect::<Vec<_>>();
        values.push(("total".to_string(), J::Int(total)));
        return Ok(probe(
            "ACTIVE",
            format!("映射 {done}/{total}（{parts}）"),
            J::Obj(values),
            srcs,
        ));
    }
    Ok(probe(
        "ACTIVE",
        format!(
            "Task 4 未开工：mapping.tsv 未生成（映射 0/{total}；沙箱第一卷 1,934 子节全链试毕）"
        ),
        obj(vec![("total", J::Int(total))]),
        srcs,
    ))
}

fn probe_bline(c: &Ctx) -> Result<Option<Probe>> {
    let qp = c.p(&["script", "_bline_queue_20260915", "queue.tsv"]);
    let pp = c.p(&["script", "_bline_queue_20260915", "progress.tsv"]);
    if !(qp.exists() && pp.exists()) {
        return Ok(None);
    }
    let qu: Vec<String> = read_required(&qp)?
        .split('\n')
        .skip(1)
        .filter(|ln| !ln.trim().is_empty())
        .map(|ln| ln.split('\t').next().unwrap_or("").to_string())
        .collect();
    let mut done: BTreeSet<String> = BTreeSet::new();
    for ln in read_required(&pp)?.split('\n').skip(1) {
        let cols: Vec<&str> = ln.split('\t').collect();
        if cols.len() > 1 && cols[1] == "DONE" {
            done.insert(cols[0].to_string());
        }
    }
    let inn = qu.iter().filter(|u| done.contains(*u)).count() as i64;
    let n = qu.len() as i64;
    let d = inn;
    let hist = done.iter().filter(|x| !qu.contains(x)).count() as i64;
    let pct = if n > 0 {
        d as f64 / n as f64 * 100.0
    } else {
        0.0
    };
    Ok(probe(
        if d < n { "DORMANT" } else { "CLOSED" },
        format!(
            "队列 {}/{} 单元 DONE（{:.1}%）｜另有 {} 个历史 DONE 单元不在现行队列",
            d, n, pct, hist
        ),
        obj(vec![
            ("queue_units", J::Int(n)),
            ("done_in_queue", J::Int(d)),
            ("done_historical", J::Int(hist)),
        ]),
        vec![qp, pp],
    ))
}

fn probe_shenyue(c: &Ctx) -> Result<Option<Probe>> {
    let ledger = c.p(&["shenyue", "review", "_ledger.json"]);
    let rows_p = c.p(&["shenyue", "review", "_ledger.jsonl"]);
    let review = c.p(&["shenyue", "review"]);
    if !ledger.exists() {
        return Ok(None);
    }
    let led = load_json(&ledger)?;
    let bc = led
        .get("by_class")
        .and_then(|x| x.as_object())
        .cloned()
        .unwrap_or_default();
    let rows = if rows_p.exists() {
        read_required(&rows_p)?
            .split('\n')
            .filter(|ln| !ln.trim().is_empty())
            .count() as i64
    } else {
        0
    };
    let mut total = 0i64;
    let mut done = 0i64;
    for v in bc.values() {
        total += to_int(v.get("total"));
        done += to_int(v.get("done_pos"));
    }
    let mut keys: Vec<&String> = bc.keys().collect();
    keys.sort();
    let per = keys
        .iter()
        .map(|k| {
            let v = &bc[k.as_str()];
            format!(
                "{} {}/{}",
                k,
                to_int(v.get("done_pos")),
                to_int(v.get("total"))
            )
        })
        .collect::<Vec<_>>()
        .join("｜");
    let bn = led.get("next_batch_no").cloned().unwrap_or(Value::Null);
    let bn_set = to_int(Some(&bn)) != 0;
    let mut inflight = String::new();
    let mut if_batch: Option<i64> = None;
    if bn_set {
        for cls in &keys {
            let p = review.join(format!(
                ".partial-{}-BATCH-{:04}.md",
                cls,
                to_int(Some(&bn))
            ));
            if p.exists() {
                let re = Regex::new(r"(?m)^### R-\d{4} \| 原条目 O-\d{4}\s*$")?;
                let n = re.find_iter(&read_required(&p)?).count() as i64;
                if_batch = Some(to_int(Some(&bn)));
                inflight = format!(
                    "｜在途 BATCH {:04}（{} 类 {} 条已落未收口）",
                    to_int(Some(&bn)),
                    cls,
                    n
                );
                break;
            }
        }
    }
    let mut srcs = vec![ledger.clone(), rows_p.clone()];
    if let Some(ib) = if_batch {
        for cls in &keys {
            let p = review.join(format!(".partial-{cls}-BATCH-{ib:04}.md"));
            if p.exists() {
                srcs.push(p);
                break;
            }
        }
    }
    let open_: Vec<String> = bc
        .iter()
        .filter(|(_, v)| v.get("next_pos").is_some_and(|x| !x.is_null()))
        .map(|(k, _)| k.clone())
        .collect();
    let pct = if total > 0 {
        done as f64 / total as f64 * 100.0
    } else {
        0.0
    };
    Ok(probe(
        if open_.is_empty() { "CLOSED" } else { "ACTIVE" },
        format!(
            "{}｜合计 {}/{}（{:.2}%）｜台账 {} 行{}",
            per,
            comma(done),
            comma(total),
            pct,
            rows,
            inflight
        ),
        obj(vec![
            ("total", J::Int(total)),
            ("done", J::Int(done)),
            ("ledger_rows", J::Int(rows)),
            ("next_batch_no", j_from_opt(Some(&bn))),
            ("open_classes", arr_str(&open_)),
        ]),
        srcs.into_iter().filter(|p| p.exists()).collect(),
    ))
}

fn probe_doc(rel: &[&str], note: &str, c: &Ctx) -> Option<Probe> {
    let p = c.p(rel);
    if !p.exists() {
        return None;
    }
    let meta = fs::metadata(&p).ok()?;
    let modified = meta.modified().ok()?;
    let dur = modified.duration_since(UNIX_EPOCH).ok()?;
    let dt = Local
        .timestamp_opt(dur.as_secs() as i64, dur.subsec_nanos())
        .single()?;
    probe(
        "文档源",
        format!("{}（mtime {}）", note, dt.format("%m-%d %H:%M")),
        J::Obj(Vec::new()),
        vec![p],
    )
}

fn manual(note: String) -> Option<Probe> {
    probe("人工维护", note, J::Obj(Vec::new()), Vec::new())
}

fn doc_resilient(rel: &[&str], note: &str, last: &str, c: &Ctx) -> Option<Probe> {
    let p = c.p(rel);
    if !p.exists() {
        return manual(format!(
            "{note}（机读源目录已按临时件规则清理；最后记录：{last}；数字以登记表为准）"
        ));
    }
    probe_doc(rel, note, c)
}

fn probe_title_design(c: &Ctx) -> Result<Option<Probe>> {
    let dd = c.p(&["05-卷册大纲", "映射", "title-design"]);
    let ed = c.p(&["05-卷册大纲", "映射", "title-evidence"]);
    let mut srcs: Vec<PathBuf> = Vec::new();
    let (mut titles, mut ledgers) = (0i64, 0i64);
    if dd.is_dir() {
        let mut names: Vec<String> = fs::read_dir(&dd)?
            .flatten()
            .filter_map(|e| e.file_name().to_str().map(|x| x.to_string()))
            .collect();
        names.sort();
        for name in names {
            if name.starts_with('V') && name.ends_with(".tsv") && name.chars().count() == 7 {
                let p = dd.join(&name);
                // Python 口径 len(splitlines())：末行换行不额外计一行。
                let n = read_required(&p)?.lines().count() as i64 - 1;
                titles += n.max(0);
                ledgers += 1;
                srcs.push(p);
            }
        }
    }
    let style = dd.join("风格规范.md");
    if style.exists() {
        srcs.push(style);
    }
    let okd = dd.join("approved");
    let mut approved = 0i64;
    if okd.is_dir() {
        approved = fs::read_dir(&okd)?
            .flatten()
            .filter(|e| {
                e.file_name()
                    .to_str()
                    .is_some_and(|x| x.ends_with(".title.ok"))
            })
            .count() as i64;
    }
    let exd = dd.join("exceptions");
    let mut exc = 0i64;
    if exd.is_dir() {
        let mut names: Vec<String> = fs::read_dir(&exd)?
            .flatten()
            .filter_map(|e| e.file_name().to_str().map(|x| x.to_string()))
            .collect();
        names.sort();
        for name in names {
            if name.ends_with(".tsv") {
                let n = read_required(&exd.join(&name))?.lines().count() as i64 - 1;
                exc += n.max(0);
            }
        }
    }
    let mut evid = 0i64;
    if ed.is_dir() {
        evid = fs::read_dir(&ed)?
            .flatten()
            .filter(|e| {
                e.file_name()
                    .to_str()
                    .is_some_and(|x| x.starts_with('V') && x.ends_with(".tsv"))
            })
            .count() as i64;
    }
    Ok(probe(
        "ACTIVE",
        format!(
            "标题 {titles} 条（{ledgers} 卷台账）／已批 {approved}/76 卷／例外 {exc} 条／证据 {evid} 卷"
        ),
        obj(vec![
            ("titles", J::Int(titles)),
            ("ledgers", J::Int(ledgers)),
            ("approved_volumes", J::Int(approved)),
            ("volumes", J::Int(76)),
            ("exceptions", J::Int(exc)),
            ("evidence_volumes", J::Int(evid)),
        ]),
        srcs,
    ))
}

fn probe_ddj(c: &Ctx) -> Result<Option<Probe>> {
    let base = c.p(&["03-原始史料库", "17-DDJ期刊史料", "dvd6", "ddj"]);
    if !base.is_dir() {
        return Ok(manual(
            "03-原始史料库/17-DDJ期刊史料/dvd6/ddj 落点不可达（D: 与 UNC 均打不开）".to_string(),
        ));
    }
    let work = base.join("ddj_fill_work");
    let man_p = work.join("manifest.json");
    let st_p = work.join("state.json");
    if !(man_p.is_file() && st_p.is_file()) {
        return Ok(manual(
            "ddj_fill_work/manifest.json 或 state.json 缺失".to_string(),
        ));
    }
    let man = load_json(&man_p)?;
    let st = load_json(&st_p)?;
    let res_dir = work.join("results");
    let mut res: BTreeSet<String> = BTreeSet::new();
    if res_dir.is_dir() {
        for e in fs::read_dir(&res_dir)?.flatten() {
            if let Some(name) = e.file_name().to_str() {
                if let Some(stem) = name.strip_suffix(".jsonl") {
                    res.insert(stem.to_string());
                }
            }
        }
    }
    let man_keys: Vec<String> = match &man {
        Value::Object(m) => m.keys().cloned().collect(),
        _ => Vec::new(),
    };
    let done = man_keys.iter().filter(|k| res.contains(*k)).count() as i64;
    let pending = man_keys.len() as i64 - done;
    let (mut tot_a, mut tot_s, mut tot_k) = (0i64, 0i64, 0i64);
    if let Some(cov) = st.get("coverage").and_then(|x| x.as_object()) {
        for v in cov.values() {
            tot_a += to_int(v.get("articles"));
            tot_s += to_int(v.get("summaries"));
            tot_k += to_int(v.get("kf_articles"));
        }
    }
    let pct = if tot_a > 0 {
        100.0 * tot_s as f64 / tot_a as f64
    } else {
        0.0
    };
    let fill_pct = 100.0 * done as f64 / man_keys.len().max(1) as f64;
    Ok(probe(
        "ACTIVE",
        format!(
            "填充 {}/{} 批（{:.1}%）｜DB 覆盖 summaries {}/{}（{:.2}%）｜kf 篇 {}｜待判 {} 批",
            done,
            man_keys.len(),
            fill_pct,
            tot_s,
            tot_a,
            pct,
            tot_k,
            pending
        ),
        obj(vec![
            ("fill_batches_total", J::Int(man_keys.len() as i64)),
            ("fill_batches_done", J::Int(done)),
            ("fill_batches_pending", J::Int(pending)),
            ("articles", J::Int(tot_a)),
            ("summaries", J::Int(tot_s)),
            ("summary_pct", J::Float(py_round2(pct))),
            ("kf_articles", J::Int(tot_k)),
        ]),
        vec![st_p, man_p, base.join("README.md")],
    ))
}

fn probe_claim008(c: &Ctx) -> Result<Option<Probe>> {
    let spec_dir = c.p(&["specs", "008-claim-doubt-evidence-base"]);
    let tasks_p = spec_dir.join("tasks.md");
    let chk_p = spec_dir.join("checklist.md");
    if !(tasks_p.is_file() && chk_p.is_file()) {
        return Ok(None);
    }
    let t = read_required(&tasks_p)?;
    let ck = read_required(&chk_p)?;
    let count = |pat: &str, text: &str| -> i64 {
        Regex::new(pat)
            .map(|re| re.find_iter(text).count() as i64)
            .unwrap_or(0)
    };
    let t_done = count(r"(?m)^- \[x\] T\d+", &t);
    let t_all = count(r"(?m)^- \[[ x]\] T\d+", &t);
    let c_done = count(r"(?m)^- \[x\] Check \d{3}", &ck);
    let c_all = count(r"(?m)^- \[[ x]\] Check \d{3}", &ck);
    // Wave 1 收尾与 Wave 2 二十组：状态从任务书／收尾记录派生
    let w1_dir = spec_dir.join("wave1");
    let w2_dir = spec_dir.join("wave2");
    let mut w1_closed: i64 = 0;
    if let Ok(rd) = fs::read_dir(&w1_dir) {
        for e in rd.flatten() {
            let name = e.file_name().to_string_lossy().to_string();
            if name.starts_with("008-") && name.ends_with("-卷域综合组任务书.md") {
                if fs::read_to_string(e.path())
                    .map(|s| s.contains("**状态**：CLOSED"))
                    .unwrap_or(false)
                {
                    w1_closed += 1;
                }
            }
        }
    }
    if fs::read_to_string(c.p(&[
        "05-卷册大纲",
        "映射",
        "parallel",
        "content",
        "00-008-3-批记-T301-20261206.md",
    ]))
    .map(|s| s.contains("**状态**：CLOSED"))
    .unwrap_or(false)
    {
        w1_closed += 1;
    }
    if fs::read_to_string(c.p(&[
        "01-项目管理",
        "01-编纂规划与报告归档",
        "008-5-卷域组台账-20261206.md",
    ]))
    .map(|s| s.contains("`CLOSED`（2026-12-21 Wave 1 收尾"))
    .unwrap_or(false)
    {
        w1_closed += 1;
    }
    let mut w2_total: i64 = 0;
    let mut w2_active: i64 = 0;
    let mut w2_ready: i64 = 0;
    if let Ok(rd) = fs::read_dir(&w2_dir) {
        for e in rd.flatten() {
            let name = e.file_name().to_string_lossy().to_string();
            if name.starts_with("008-") && name.ends_with("-卷域综合组任务书.md") {
                w2_total += 1;
                if let Ok(t) = fs::read_to_string(e.path()) {
                    if t.contains("**状态**：ACTIVE") {
                        w2_active += 1;
                    }
                    if t.contains("**状态**：READY") {
                        w2_ready += 1;
                    }
                }
            }
        }
    }
    let rotation_ok = fs::read_to_string(w2_dir.join("00-总览与卷域划分-20261221.md"))
        .map(|s| s.contains("20 线并行轮转支持"))
        .unwrap_or(false);
    let hc = c.p(&["04-现代研究文献", "historical_claims.duckdb"]);
    let db = c.p(&[
        "04-现代研究文献",
        "06-存疑数据库",
        "doubts_standalone.duckdb",
    ]);
    let mut claims: Option<i64> = None;
    let mut doubts: Option<i64> = None;
    if hc.exists() {
        if let Ok(rows) = duck_rows(&hc, "SELECT COUNT(*) AS n FROM claim") {
            claims = rows.first().map(|r| to_int(r.get("n")));
        }
    }
    if db.exists() {
        if let Ok(rows) = duck_rows(&db, "SELECT COUNT(*) AS n FROM doubts_to_resolve") {
            doubts = rows.first().map(|r| to_int(r.get("n")));
        }
    }
    let fmt_opt = |v: Option<i64>| match v {
        Some(n) => comma(n),
        None => "?".to_string(),
    };
    let status = if w2_total > 0 { "ACTIVE" } else { "DORMANT" };
    Ok(probe(
        status,
        format!(
            "Wave 1 收尾 {}/10｜Wave 2 二十组 008-1—008-20（已建账 {}，READY {}，ACTIVE {}）｜20 线轮转支持{}｜tasks {}/{}｜checklist {}/{}｜claim {}｜doubts {}",
            w1_closed,
            w2_total,
            w2_ready,
            w2_active,
            if rotation_ok { "已批准" } else { "未批准" },
            t_done,
            t_all,
            c_done,
            c_all,
            fmt_opt(claims),
            fmt_opt(doubts)
        ),
        obj(vec![
            ("wave1_closed", J::Int(w1_closed)),
            ("wave2_groups", J::Int(w2_total)),
            ("wave2_ready", J::Int(w2_ready)),
            ("wave2_active", J::Int(w2_active)),
            ("rotation_approved", J::Int(if rotation_ok { 1 } else { 0 })),
            ("tasks_done", J::Int(t_done)),
            ("tasks_total", J::Int(t_all)),
            ("checks_done", J::Int(c_done)),
            ("checks_total", J::Int(c_all)),
            ("claims", claims.map(J::Int).unwrap_or(J::Null)),
            ("doubts", doubts.map(J::Int).unwrap_or(J::Null)),
        ]),
        vec![
            tasks_p.clone(),
            chk_p.clone(),
            hc.clone(),
            db.clone(),
            w2_dir.join("00-总览与卷域划分-20261221.md"),
            w1_dir.join("00-008-wave1-收尾与进度复核-20261221.md"),
        ],
    ))
}

fn probe_aline_line(c: &Ctx) -> Result<Option<Probe>> {
    Ok(doc_resilient(
        &["script", "_outline_audit_20260906"],
        "见该目录 PROGRESS/HANDOFF",
        "97.87%（3,215/3,285 权威覆盖率）",
        c,
    ))
}

fn probe_bline_line(c: &Ctx) -> Result<Option<Probe>> {
    if let Some(p) = probe_bline(c)? {
        return Ok(Some(p));
    }
    Ok(doc_resilient(
        &["script", "_bline_queue_20260915"],
        "队列口径（queue.tsv／progress.tsv）",
        "DORMANT 40.0%（22/55 队列单元）",
        c,
    ))
}

fn probe_tri_line(c: &Ctx) -> Result<Option<Probe>> {
    Ok(doc_resilient(
        &["script", "_outline_consistency_20260914", "out"],
        "见 out/*.json",
        "见登记表 §九",
        c,
    ))
}

fn probe_mig_line(_c: &Ctx) -> Result<Option<Probe>> {
    Ok(manual(
        "无机器可读源；见 `01-项目管理/01-编纂规划与报告归档/长线任务交接书-20260915.md` §十二"
            .to_string(),
    ))
}

fn probe_podcast_line(c: &Ctx) -> Result<Option<Probe>> {
    Ok(doc_resilient(
        &["script", "_podcast_semantic_review", "HANDOFF.md"],
        "见 HANDOFF.md",
        "见登记表 §十一",
        c,
    ))
}

fn probe_linux3_line(_c: &Ctx) -> Result<Option<Probe>> {
    Ok(manual("无机器可读源；已由 ykla 移出长线范围".to_string()))
}

fn probe_shenyue_line(c: &Ctx) -> Result<Option<Probe>> {
    if let Some(p) = probe_shenyue(c)? {
        return Ok(Some(p));
    }
    Ok(manual(
        "已收官归档（CLOSED 3,412/3,412，2026-10-17 实测台账全读）；工程目录已由 ykla \
         2026-10-17 裁决删除（提交 5ec23ec5136c），终态凭证＝changelog＋该提交；数字以登记表为准"
            .to_string(),
    ))
}

// ---------------------------------------------------------------- 线定义
const LINES: &[(&str, &str, ProbeFn, DeepKind)] = &[
    (
        "usenet7",
        "usenet 行级挖掘（7 组）",
        probe_usenet7,
        DeepKind::Usenet7,
    ),
    (
        "mail2d",
        "mail2d 邮件列表挖掘（257 库）",
        probe_mail2d,
        DeepKind::Mail2d,
    ),
    (
        "H1",
        "mail2d · H1 巨型问答库（freebsd-questions）",
        probe_h1,
        DeepKind::None,
    ),
    (
        "H2",
        "mail2d · H2 ports/缺陷/网络（4 库）",
        probe_h2,
        DeepKind::None,
    ),
    (
        "H3",
        "mail2d · H3 开发者社群/分支/文档",
        probe_h3,
        DeepKind::None,
    ),
    (
        "H4",
        "mail2d · H4 NetBSD/OpenBSD/pkgsrc/桌面",
        probe_h4,
        DeepKind::None,
    ),
    (
        "H5",
        "mail2d · H5 小库收尾（27 库）",
        probe_h5,
        DeepKind::H5,
    ),
    ("T1", "事件窗线 T1（九窗）", probe_t1, DeepKind::None),
    ("T2", "dragonfly 邮件窗口 T2", probe_t2, DeepKind::None),
    ("s64", "05-卷册大纲/目录", probe_s64, DeepKind::None),
    (
        "landing05",
        "05 大纲落地（旧树→新树迁移施工）",
        probe_landing05,
        DeepKind::None,
    ),
    (
        "claim008",
        "008 claim 库与释疑库证据基座重建",
        probe_claim008,
        DeepKind::None,
    ),
    (
        "title3a",
        "小节标题设计（Task 3A）",
        probe_title_design,
        DeepKind::None,
    ),
    (
        "aline",
        "A 线 大纲逐文件核查报告",
        probe_aline_line,
        DeepKind::None,
    ),
    (
        "bline",
        "B 线 核查报告整改 / 大纲专项治理",
        probe_bline_line,
        DeepKind::None,
    ),
    ("tri", "三方一致性核查", probe_tri_line, DeepKind::None),
    ("mig", "迁移准备层 T1–T10", probe_mig_line, DeepKind::None),
    (
        "podcast",
        "播客语义复核",
        probe_podcast_line,
        DeepKind::None,
    ),
    (
        "linux3",
        "Linux 战线 Phase 3",
        probe_linux3_line,
        DeepKind::None,
    ),
    (
        "shenyue",
        "shenyue 目录复核（3412 条）",
        probe_shenyue_line,
        DeepKind::None,
    ),
    (
        "ddj",
        "DDJ 线（dvd6 期刊库：DDJ/CUJ/SA/TPJ）",
        probe_ddj,
        DeepKind::None,
    ),
];

struct Line {
    id: &'static str,
    name: &'static str,
    status: String,
    progress: String,
    values: J,
    sources: Vec<(String, Option<(String, u64)>)>,
    deep: DeepKind,
}

fn relpath(root: &Path, p: &Path) -> String {
    p.strip_prefix(root)
        .unwrap_or(p)
        .to_string_lossy()
        .replace('\\', "/")
}

fn collect(c: &Ctx) -> Vec<Line> {
    let mut out = Vec::with_capacity(LINES.len());
    for &(id, name, f, deep) in LINES {
        let r = match f(c) {
            Ok(Some(p)) => p,
            Ok(None) => Probe {
                status: "源缺失".to_string(),
                progress: "权威源不存在".to_string(),
                values: J::Obj(Vec::new()),
                sources: Vec::new(),
            },
            Err(e) => Probe {
                status: "探针失败".to_string(),
                progress: trunc_chars(&format!("{e}"), 80),
                values: J::Obj(Vec::new()),
                sources: Vec::new(),
            },
        };
        let sources = r
            .sources
            .iter()
            .map(|p| (relpath(&c.root, p), src_stat(p)))
            .collect();
        out.push(Line {
            id,
            name,
            status: r.status,
            progress: r.progress,
            values: r.values,
            sources,
            deep,
        });
    }
    out
}

// ---------------------------------------------------------------- 输出
fn json_lines(lines: &[Line]) -> J {
    obj(lines
        .iter()
        .map(|l| {
            (
                l.id,
                obj(vec![
                    ("name", s(l.name)),
                    ("status", s(l.status.clone())),
                    ("progress", s(l.progress.clone())),
                    ("values", l.values.clone()),
                ]),
            )
        })
        .collect())
}

fn print_json(lines: &[Line]) {
    println!("{}", to_pretty(&json_lines(lines)));
}

fn block_json(lines: &[Line], generated: &str) -> J {
    let body = obj(lines
        .iter()
        .map(|l| {
            let sources = J::Obj(
                l.sources
                    .iter()
                    .map(|(path, stat)| {
                        let v = match stat {
                            None => J::Null,
                            Some((mtime, size)) => {
                                obj(vec![("mtime", s(mtime.clone())), ("size", J::UInt(*size))])
                            }
                        };
                        (path.clone(), v)
                    })
                    .collect(),
            );
            (
                l.id,
                obj(vec![
                    ("name", s(l.name)),
                    ("status", s(l.status.clone())),
                    ("progress", s(l.progress.clone())),
                    ("values", l.values.clone()),
                    ("sources", sources),
                ]),
            )
        })
        .collect());
    obj(vec![("generated", s(generated)), ("lines", body)])
}

fn emit_block(lines: &[Line]) {
    let generated = now_stamp("%Y-%m-%dT%H:%M");
    println!("{BLOCK_BEGIN}");
    println!("{}", to_pretty(&block_json(lines, &generated)));
    println!("{BLOCK_END}");
}

fn print_table(lines: &[Line]) {
    println!("{}", "=".repeat(132));
    println!("全项目长线任务总表  {}", now_stamp("%Y-%m-%d %H:%M:%S"));
    println!("{}", "=".repeat(132));
    println!(
        "{} {} {} 进度（权威源实测）",
        pad("id", 10),
        pad("线", 34),
        pad("状态", 10)
    );
    println!("{}", "-".repeat(132));
    for l in lines {
        println!(
            "{} {} {} {}",
            pad(l.id, 10),
            pad(&trunc_chars(l.name, 34), 34),
            pad(&l.status, 10),
            l.progress
        );
    }
    println!("{}", "-".repeat(132));
    let n_ok = lines
        .iter()
        .filter(|l| l.status != "源缺失" && l.status != "探针失败")
        .count();
    println!(
        "共 {} 条线｜权威源可用 {}｜源缺失/失败 {}",
        LINES.len(),
        n_ok,
        LINES.len() - n_ok
    );
}

fn capture_with_timeout(cmd: &mut Command, secs: u64) -> Result<String> {
    let mut child = cmd
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .context("子进程启动失败")?;
    let start = Instant::now();
    loop {
        if let Some(status) = child.try_wait()? {
            let out = child.wait_with_output()?;
            let mut text = String::from_utf8_lossy(&out.stdout).into_owned();
            text.push_str(&String::from_utf8_lossy(&out.stderr));
            let _ = status;
            return Ok(text);
        }
        if start.elapsed() > Duration::from_secs(secs) {
            let _ = child.kill();
            let _ = child.wait();
            bail!("子进程超时（{secs}s）");
        }
        std::thread::sleep(Duration::from_millis(100));
    }
}

fn deep_command(c: &Ctx, kind: DeepKind) -> Option<Vec<String>> {
    match kind {
        DeepKind::None => None,
        DeepKind::Usenet7 => Some(vec![
            PY.to_string(),
            c.drm
                .join("_progress_audit_7groups.py")
                .display()
                .to_string(),
            "--check-state".to_string(),
        ]),
        DeepKind::Mail2d => Some(vec![
            PY.to_string(),
            c.drm.join("_report_today_total.py").display().to_string(),
        ]),
        DeepKind::H5 => Some(vec![
            PY.to_string(),
            c.drm.join("_h5_resume.py").display().to_string(),
            "--status".to_string(),
        ]),
    }
}

fn run_deep(c: &Ctx, lines: &[Line]) {
    println!("\n{}", "=".repeat(132));
    println!("深档探针（各线自带只读状态命令）");
    println!("{}", "=".repeat(132));
    for l in lines {
        let Some(argv) = deep_command(c, l.deep) else {
            println!("[{}] （无深档探针）", pad(l.id, 8));
            continue;
        };
        let mut cmd = Command::new(&argv[0]);
        cmd.args(&argv[1..]).current_dir(&c.drm);
        match capture_with_timeout(&mut cmd, 300) {
            Ok(text) => {
                let tail: Vec<&str> = text.split('\n').filter(|x| !x.trim().is_empty()).collect();
                let last = tail
                    .last()
                    .map(|x| trunc_chars(x, 110))
                    .unwrap_or_else(|| "(无输出)".to_string());
                println!("[{}] {}", pad(l.id, 8), last);
            }
            Err(e) => println!(
                "[{}] 深档失败：{}",
                pad(l.id, 8),
                trunc_chars(&format!("{e}"), 80)
            ),
        }
    }
}

// ---------------------------------------------------------------- check
fn find_block_bounds(text: &str) -> Result<(usize, usize, usize)> {
    let i = text
        .find(BLOCK_BEGIN)
        .ok_or_else(|| anyhow::anyhow!("登记表未含机读块（{BLOCK_BEGIN} … {BLOCK_END}）"))?;
    let j = text
        .find(BLOCK_END)
        .ok_or_else(|| anyhow::anyhow!("登记表未含机读块（{BLOCK_BEGIN} … {BLOCK_END}）"))?;
    let nl = text[i..]
        .find('\n')
        .map(|k| i + k)
        .ok_or_else(|| anyhow::anyhow!("机读块标记行未换行"))?;
    if j < nl {
        bail!("机读块标记顺序异常（END 在 BEGIN 行之前）");
    }
    Ok((i, nl + 1, j))
}

fn parse_stamp(text: &str) -> Option<NaiveDateTime> {
    NaiveDateTime::parse_from_str(text, "%Y-%m-%dT%H:%M").ok()
}

fn debt_ok(c: &Ctx, td: &str) -> bool {
    read_required(&c.debt_register)
        .map(|t| t.contains(td))
        .unwrap_or(false)
}

fn check(c: &Ctx, lines: &[Line], max_age_days: i64) -> i32 {
    if !c.registry.exists() {
        println!("✗ 登记表不存在：{}", c.registry.display());
        return 1;
    }
    let text = match read_required(&c.registry) {
        Ok(t) => t,
        Err(e) => {
            println!("✗ 登记表读取失败：{e}");
            return 1;
        }
    };
    let (_, body_start, j) = match find_block_bounds(&text) {
        Ok(v) => v,
        Err(e) => {
            println!("✗ {e}");
            return 1;
        }
    };
    let blk: Value = match serde_json::from_str(text[body_start..j].trim()) {
        Ok(v) => v,
        Err(e) => {
            println!("✗ 机读块 JSON 解析失败：{e}");
            return 1;
        }
    };
    let gen_text = blk.get("generated").and_then(|x| x.as_str()).unwrap_or("");
    let Some(gen_at) = parse_stamp(gen_text) else {
        println!("✗ 机读块 generated 无法解析：{gen_text}");
        return 1;
    };
    let null_map = Value::Object(Map::new());
    let old_lines = blk.get("lines").unwrap_or(&null_map);

    let mut fails: Vec<String> = Vec::new();
    let mut warns: Vec<String> = Vec::new();
    let mut stale: Vec<String> = Vec::new();

    for l in lines {
        let Some(old) = old_lines.get(l.id) else {
            fails.push(format!("{}：登记表缺该线", l.id));
            continue;
        };
        if l.status == "源缺失" || l.status == "探针失败" {
            let td = SOURCE_LOST_DEBT
                .iter()
                .find(|(k, _)| *k == l.id)
                .map(|(_, v)| *v);
            if let Some(td) = td {
                if debt_ok(c, td) {
                    warns.push(format!(
                        "{}：{}（权威源丢失已登记 {}，恢复条件见技术债登记；以 WARN 放行）",
                        l.id, l.status, td
                    ));
                } else {
                    fails.push(format!("{}：{}", l.id, l.status));
                }
            } else {
                fails.push(format!("{}：{}", l.id, l.status));
            }
            continue;
        }
        if l.status == "人工维护" {
            println!("  ⚠ {}：人工维护，仅查源存在性（见登记表 §十三）", l.id);
            continue;
        }
        let mut newer: Vec<String> = Vec::new();
        for (sp, st) in &l.sources {
            match st {
                None => fails.push(format!("{}：源缺失 {}", l.id, sp)),
                Some((mtime, _)) => {
                    if parse_stamp(mtime).is_some_and(|m| m > gen_at) {
                        newer.push(sp.clone());
                    }
                }
            }
        }
        if !newer.is_empty() {
            stale.push(format!(
                "{}：源已更新（{}），登记表数值可能过期 → 重跑 --emit-block 刷新",
                l.id,
                newer.join("、")
            ));
            continue;
        }
        if !is_empty_j(&l.values) {
            let old_values = old.get("values").unwrap_or(&Value::Null);
            if !jeq(&l.values, old_values) {
                fails.push(format!(
                    "{}：数值不一致（源未变，故属真不一致）\n      登记表 {}\n      实  测 {}",
                    l.id,
                    py_repr_v(old_values),
                    py_repr_j(&l.values)
                ));
            }
        }
    }
    for w in warns.iter().chain(stale.iter()) {
        println!("  ⚠ {w}");
    }
    let age = Local::now().naive_local() - gen_at;
    if age.num_days() > max_age_days {
        println!(
            "  ⚠ 登记表机读块生成于 {}，已超 {} 天，建议刷新",
            gen_text, max_age_days
        );
    }
    if !fails.is_empty() {
        println!("\n✗ 一致性检查 FAIL（{} 项）：", fails.len());
        for f in &fails {
            println!("   · {f}");
        }
        return 1;
    }
    let tail = if stale.is_empty() {
        String::new()
    } else {
        format!("（另有 {} 条过期告警）", stale.len())
    };
    println!(
        "\n✓ 一致性检查 PASS：{} 条线数值与登记表一致{}",
        lines.len(),
        tail
    );
    0
}

// ---------------------------------------------------------------- write-block
fn replace_block(old: &str, body: &str) -> std::result::Result<String, String> {
    let nb = old.matches(BLOCK_BEGIN).count();
    let ne = old.matches(BLOCK_END).count();
    if nb != 1 || ne != 1 {
        return Err(format!("BEGIN/END 标记数异常（{nb}/{ne}），拒绝写入"));
    }
    let i = old.find(BLOCK_BEGIN).unwrap_or(0);
    let j = old.find(BLOCK_END).unwrap_or(0);
    let new = format!("{}{}\n{}\n{}", &old[..i], BLOCK_BEGIN, body, &old[j..]);
    let new_j = new.find(BLOCK_END).unwrap_or(0);
    let outside_old = format!("{}{}", &old[..i], &old[j..]);
    let outside_new = format!("{}{}", &new[..i], &new[new_j..]);
    if outside_old != outside_new {
        return Err("块外内容自检失败，拒绝写入".to_string());
    }
    Ok(new)
}

fn write_block(c: &Ctx, lines: &[Line]) -> i32 {
    if !c.registry.exists() {
        println!("✗ 登记表不存在：{}", c.registry.display());
        return 1;
    }
    let old = match read_strict(&c.registry) {
        Ok(t) => t,
        Err(e) => {
            println!("✗ 登记表读取失败：{e}");
            return 1;
        }
    };
    let generated = now_stamp("%Y-%m-%dT%H:%M");
    let blk = block_json(lines, &generated);
    let body = to_pretty(&blk);
    if serde_json::from_str::<Value>(&body).is_err() {
        println!("✗ 机读块 JSON 自检失败，拒绝写入");
        return 1;
    }
    let new = match replace_block(&old, &body) {
        Ok(v) => v,
        Err(e) => {
            println!("✗ {e}");
            return 1;
        }
    };
    // 幂等：仅当 lines 内容变化才写盘；generated 不构成变更。
    if let Ok((_, body_start, j)) = find_block_bounds(&old) {
        if let Ok(old_blk) = serde_json::from_str::<Value>(old[body_start..j].trim()) {
            let null_map = Value::Object(Map::new());
            let old_lines = old_blk.get("lines").unwrap_or(&null_map);
            let new_lines = blk
                .clone()
                .into_obj_get("lines")
                .unwrap_or(J::Obj(Vec::new()));
            if jeq(&new_lines, old_lines) {
                println!(
                    "  [write-block] 内容（lines）无变化，未写盘（幂等）；generated 保持 {}",
                    old_blk
                        .get("generated")
                        .and_then(|x| x.as_str())
                        .unwrap_or("")
                );
                return 0;
            }
        }
    }
    let bytes = old.as_bytes();
    let mut hasher = Sha256::new();
    hasher.update(bytes);
    println!(
        "  [write-block] sha-before {}（{} 字节，零副本）",
        hex(&hasher.finalize()),
        bytes.len()
    );
    let tmp = tmp_path(&c.registry);
    let mut err: Option<String> = None;
    for attempt in [0u64, 1, 3, 7, 15, 30] {
        if attempt > 0 {
            std::thread::sleep(Duration::from_secs(attempt));
        }
        let written = (|| -> Result<()> {
            let mut f = fs::File::create(&tmp)?;
            f.write_all(new.as_bytes())?;
            f.flush()?;
            f.sync_all()?;
            Ok(())
        })();
        if let Err(e) = written {
            err = Some(e.to_string());
            continue;
        }
        match fs::read_to_string(&tmp) {
            Ok(back) if back == new => {}
            Ok(_) => {
                err = Some("临时件回读不符".to_string());
                continue;
            }
            Err(e) => {
                err = Some(e.to_string());
                continue;
            }
        }
        match fs::rename(&tmp, &c.registry) {
            Ok(()) => {
                err = None;
                break;
            }
            Err(e) => err = Some(e.to_string()),
        }
    }
    if let Some(e) = err {
        let _ = fs::remove_file(&tmp);
        println!("✗ 原子替换失败（{e}）；登记表未改动，临时件已清理");
        return 1;
    }
    let chk = match read_strict(&c.registry) {
        Ok(t) => t,
        Err(e) => {
            println!("✗ 写入后回读失败：{e}");
            return 1;
        }
    };
    let j = old.find(BLOCK_END).unwrap_or(0);
    let chk_j = chk.find(BLOCK_END).unwrap_or(0);
    if format!("{}{}", &chk[..i_of(&chk)], &chk[chk_j..])
        != format!("{}{}", &old[..i_of(&old)], &old[j..])
    {
        println!("✗ 块外内容被改动");
        return 1;
    }
    if chk.matches(BLOCK_BEGIN).count() != 1 || chk.matches(BLOCK_END).count() != 1 {
        println!("✗ 写入后 BEGIN/END 标记数异常");
        return 1;
    }
    println!(
        "  [write-block] 已刷新机读块（{} 条线，generated={}）；零副本，回滚见写前打印的 SHA-256／Git 提交",
        lines.len(),
        generated
    );
    println!("  [write-block] 块外内容逐字节未变 ✓");
    0
}

fn i_of(text: &str) -> usize {
    text.find(BLOCK_BEGIN).unwrap_or(0)
}

fn tmp_path(registry: &Path) -> PathBuf {
    let dir = registry.parent().unwrap_or(Path::new("."));
    let name = registry
        .file_name()
        .map(|x| x.to_string_lossy().into_owned())
        .unwrap_or_else(|| "registry".to_string());
    dir.join(format!("{name}.tmp-block-{}", std::process::id()))
}

fn hex(bytes: &[u8]) -> String {
    let mut out = String::with_capacity(bytes.len() * 2);
    for b in bytes {
        out.push_str(&format!("{:02x}", *b));
    }
    out
}

impl J {
    fn into_obj_get(self, key: &str) -> Option<J> {
        match self {
            J::Obj(pairs) => pairs.into_iter().find(|(k, _)| k == key).map(|(_, v)| v),
            _ => None,
        }
    }
}

// ---------------------------------------------------------------- progress
fn run_py_capture(argv: &[String], cwd: &Path, secs: u64) -> Result<String> {
    let mut cmd = Command::new(&argv[0]);
    cmd.args(&argv[1..]).current_dir(cwd);
    capture_with_timeout(&mut cmd, secs)
}

fn mail2d_cov(c: &Ctx) -> Option<(i64, f64)> {
    let p = c.drm.join("_report_today_total.py");
    if !p.exists() {
        return None;
    }
    let out = run_py_capture(&[PY.to_string(), p.display().to_string()], &c.drm, 900).ok()?;
    let re = Regex::new(r"已覆盖\s+(\d+)（([\d.]+)%；completed 库按全库计").ok()?;
    let caps = re.captures(&out)?;
    Some((
        caps.get(1)?.as_str().parse().ok()?,
        caps.get(2)?.as_str().parse().ok()?,
    ))
}

fn usenet43(c: &Ctx) -> Option<(i64, i64, f64, i64, i64)> {
    let p = c.drm.join("_plan_sync_dbtruth.py");
    let out = run_py_capture(&[PY.to_string(), p.display().to_string()], &c.drm, 900).ok()?;
    let re = Regex::new(r"total=(\d+)\s+done=(\d+)\s+\(([\d.]+)%\)\s+closed=(\d+)/(\d+)").ok()?;
    let caps = re.captures(&out)?;
    Some((
        caps.get(1)?.as_str().parse().ok()?,
        caps.get(2)?.as_str().parse().ok()?,
        caps.get(3)?.as_str().parse().ok()?,
        caps.get(4)?.as_str().parse().ok()?,
        caps.get(5)?.as_str().parse().ok()?,
    ))
}

fn aline(c: &Ctx) -> Option<(i64, i64, f64)> {
    let p = c.p(&["script", "_outline_audit_20260906", "coverage_check.py"]);
    if !p.exists() {
        return None;
    }
    let dir = p.parent()?.to_path_buf();
    let out = run_py_capture(&[PY.to_string(), p.display().to_string()], &dir, 900).ok()?;
    let re = Regex::new(r"权威覆盖率:\s*(\d+)\s*/\s*(\d+)\s*=\s*([\d.]+)%").ok()?;
    let caps = re.captures(&out)?;
    Some((
        caps.get(1)?.as_str().parse().ok()?,
        caps.get(2)?.as_str().parse().ok()?,
        caps.get(3)?.as_str().parse().ok()?,
    ))
}

fn line_of<'a>(lines: &'a [Line], id: &str) -> &'a Line {
    lines.iter().find(|l| l.id == id).expect("线定义缺失")
}

fn j_int(v: &J, key: &str) -> Option<i64> {
    match v {
        J::Obj(pairs) => pairs
            .iter()
            .find(|(k, _)| k == key)
            .and_then(|(_, x)| match x {
                J::Int(n) => Some(*n),
                J::UInt(n) => Some(*n as i64),
                J::Float(x) => Some(*x as i64),
                _ => None,
            }),
        _ => None,
    }
}

fn progress_report(c: &Ctx, lines: &[Line]) -> i32 {
    println!("{}", "=".repeat(118));
    println!("全项目总进度  {}", now_stamp("%Y-%m-%d %H:%M:%S"));
    println!("{}", "=".repeat(118));
    println!(
        "【口径说明】各线单位不可通约（消息数 / 文件数 / 单元数 / 卷章节），故**分档呈现，不强行合并为单一数字**。"
    );
    println!(
        "            唯「行级史料挖掘」一档内两语料互不重叠，可相加。子集行以 `└` 标注，**不并入合计**。"
    );
    println!();
    println!("一、行级史料挖掘（按消息数；体量主导）");
    println!("{}", "-".repeat(118));
    println!(
        "{} {:>12} {:>12} {:>10}",
        pad("语料", 46),
        "已读",
        "总量",
        "完成率"
    );

    let u43 = usenet43(c);
    let m2 = &line_of(lines, "mail2d").values;
    let m2c = mail2d_cov(c);
    let v7 = &line_of(lines, "usenet7").values;
    let (Some(v7_read), Some(v7_total)) = (j_int(v7, "read"), j_int(v7, "total")) else {
        eprintln!(
            "✗ --progress 无法计算：usenet7 权威源缺失（values 无 read/total），与 Python KeyError 同因；退出码 1"
        );
        return 1;
    };

    let mut tot_d = 0i64;
    let mut tot_n = 0i64;
    if let Some((done, total, pct, _, _)) = u43 {
        tot_d += done;
        tot_n += total;
        println!(
            "{} {:>12} {:>12} {:>9.2}%",
            pad("usenet 全库（43 组 newsgroups）", 46),
            comma(done),
            comma(total),
            pct
        );
    }
    println!(
        "{} {:>12} {:>12} {:>9.2}%",
        pad("  └ 本线七组（子集，不并入）", 46),
        comma(v7_read),
        comma(v7_total),
        v7_read as f64 / v7_total as f64 * 100.0
    );
    let m2_total = j_int(m2, "total_msgs");
    let m2_done = m2c.map(|x| x.0);
    if let (Some(total), Some(done)) = (m2_total, m2_done) {
        tot_d += done;
        tot_n += total;
        println!(
            "{} {:>12} {:>12} {:>9.2}%",
            pad("mail2d（257 库，含 dragonfly 72,062）", 46),
            comma(done),
            comma(total),
            done as f64 / total as f64 * 100.0
        );
        let closed = j_int(m2, "closed_libs").unwrap_or(0);
        let libs = j_int(m2, "libs").unwrap_or(0);
        println!(
            "{} {:>12} {:>12}",
            pad("  （闭环库比）", 46),
            format!("{closed}/{libs}"),
            format!(
                "{:.1}%",
                if libs > 0 {
                    closed as f64 / libs as f64 * 100.0
                } else {
                    0.0
                }
            )
        );
    }
    println!("{}", "-".repeat(118));
    let tot_pct = if tot_n > 0 {
        tot_d as f64 / tot_n as f64 * 100.0
    } else {
        0.0
    };
    println!(
        "{} {:>12} {:>12} {:>9.2}%",
        pad("合计（usenet 全库 ＋ mail2d）", 46),
        comma(tot_d),
        comma(tot_n),
        tot_pct
    );
    println!("{} {:>12}", pad("剩余待读", 46), comma(tot_n - tot_d));
    println!(
        "  注：mail2d 覆盖数取自 `_report_today_total.py`（现跑）；其口径为\
         「completed 库按全库计 ＋ 非闭环库按现存 spec 区间」（后者为**下界**）。"
    );
    println!(
        "      🔴 `_MAIL2D_PLAN_HANDOFF.md` 的「已覆盖 268,724（9.1%）／闭环库 205/257」已**过期**\
         （停于 2026-09-17，需重跑 `_gen_plan_handoff_merged.py` 刷新）。"
    );
    println!();
    println!("  子线明细（均为 mail2d 子集，已含于上行合计）：");
    for k in ["H1", "H2", "H3", "H4", "H5"] {
        println!("    {} {}", pad(k, 4), line_of(lines, k).progress);
    }
    println!();

    // 二、结构 / 编纂线
    let al = aline(c);
    let bl = &line_of(lines, "bline").values;
    println!("二、结构 / 编纂线（各自单元，**不与上表相加**）");
    println!("{}", "-".repeat(118));
    println!(
        "{} {:>12} {:>12} {:>10}",
        pad("线", 46),
        "已完成",
        "总量",
        "完成率"
    );
    let mut rat: Vec<f64> = Vec::new();
    if let Some((done, total, pct, _, _)) = u43 {
        rat.push(pct);
        println!(
            "{} {:>12} {:>12} {:>9.2}%",
            pad("usenet 全库（43 组）", 46),
            comma(done),
            comma(total),
            pct
        );
    }
    if let (Some(total), Some(done)) = (m2_total, m2_done) {
        let p = done as f64 / total as f64 * 100.0;
        rat.push(p);
        println!(
            "{} {:>12} {:>12} {:>9.2}%",
            pad("mail2d（257 库）", 46),
            comma(done),
            comma(total),
            p
        );
    }
    if let Some((done, total, pct)) = al {
        rat.push(pct);
        println!(
            "{} {:>12} {:>12} {:>9.2}%",
            pad("A 线 大纲逐文件核查报告（权威覆盖率）", 46),
            comma(done),
            comma(total),
            pct
        );
    }
    if let (Some(q), Some(d)) = (j_int(bl, "queue_units"), j_int(bl, "done_in_queue")) {
        if q > 0 {
            let r = d as f64 / q as f64 * 100.0;
            rat.push(r);
            println!(
                "{} {:>12} {:>12} {:>9.2}%",
                pad("B 线 核查报告整改（队列单元口径）", 46),
                d,
                q,
                r
            );
        }
    }
    let t1 = &line_of(lines, "T1").values;
    if let (Some(w), Some(d)) = (j_int(t1, "windows"), j_int(t1, "done")) {
        if w > 0 {
            let r = d as f64 / w as f64 * 100.0;
            rat.push(r);
            println!(
                "{} {:>12} {:>12} {:>9.2}%",
                pad("T1 事件窗线（九窗）", 46),
                d,
                w,
                r
            );
        }
    }
    let s64 = &line_of(lines, "s64").values;
    println!(
        "{} {:>12}",
        pad("05-卷册大纲/目录", 46),
        format!(
            "不可计量（目录已装配：{} 卷 {} 章 {} 节；余为述评撰写，无既定完成率）",
            j_int(s64, "volumes").unwrap_or(0),
            j_int(s64, "chapters").unwrap_or(0),
            j_int(s64, "sections").unwrap_or(0)
        )
    );
    println!(
        "{} {:>12}",
        pad("T2 dragonfly 窗口线", 46),
        "不可计量（窗口级进度仅存于 R2_TASK 文档）"
    );
    println!(
        "{} {:>12}",
        pad("迁移准备层 T1–T10", 46),
        "人工维护（约 4.5/10，见长线任务交接书 §十二）"
    );
    println!(
        "{} {:>12}",
        pad("播客语义复核 / 三方一致性", 46),
        "CLOSED（638/638 卡片 / 16 份报告，已收官）"
    );
    println!();

    // 三、等权平均
    println!("三、等权平均（**仅计有既定完成率的线**，各线一票）");
    println!("{}", "-".repeat(118));
    if !rat.is_empty() {
        let avg = rat.iter().sum::<f64>() / rat.len() as f64;
        println!("  可计量 {} 条 → 等权平均 **{:.2}%**", rat.len(), avg);
    }
    println!(
        "  不可计量 {} 条：05-卷册大纲/目录／T2／迁移／播客／三方／H2／H3（无既定完成率或已收官）",
        7
    );
    println!();
    println!("{}", "=".repeat(118));
    println!("【结论】不提供「单一总进度」——它取决于口径：");
    println!(
        "  · **消息口径（体量主导）**：{:.2}%（{} / {} 封）",
        tot_d as f64 / tot_n as f64 * 100.0,
        comma(tot_d),
        comma(tot_n)
    );
    if !rat.is_empty() {
        let avg = rat.iter().sum::<f64>() / rat.len() as f64;
        println!(
            "  · **等权口径（各线一票，仅 {} 条可计量）**：{:.2}%",
            rat.len(),
            avg
        );
    }
    let m2_total = m2_total.unwrap_or(0);
    let m2_done = m2_done.unwrap_or(0);
    println!(
        "  两者差异极大，原因是 mail2d（{:.1} 万封，占语料 {:.1}%）已读仅 {:.2}%，",
        m2_total as f64 / 10000.0,
        m2_total as f64 / tot_n as f64 * 100.0,
        if m2_total > 0 {
            m2_done as f64 / m2_total as f64 * 100.0
        } else {
            0.0
        }
    );
    println!("  故消息口径被 mail2d 主导，等权口径则被已收官的小线抬高。");
    println!(
        "  剩余量的 {:.1}% 集中在 mail2d。",
        (m2_total - m2_done) as f64 / (tot_n - tot_d) as f64 * 100.0
    );
    println!("{}", "=".repeat(118));
    0
}

// ---------------------------------------------------------------- 单测
#[cfg(test)]
mod tests {
    use super::*;

    fn sample_doc() -> String {
        format!(
            "# 标题\n\n前文\n{BLOCK_BEGIN}\n{{\n \"generated\": \"2026-01-01T00:00\",\n \"lines\": {{}}\n}}\n{BLOCK_END}\n\n后文\n"
        )
    }

    #[test]
    fn replace_block_keeps_outside_bytes() {
        let old = sample_doc();
        let before = format!(
            "{}{}",
            &old[..old.find(BLOCK_BEGIN).unwrap()],
            &old[old.find(BLOCK_END).unwrap()..]
        );
        let new = replace_block(
            &old,
            "{\n \"generated\": \"2026-02-02T02:02\",\n \"lines\": {}\n}",
        )
        .unwrap();
        let after = format!(
            "{}{}",
            &new[..new.find(BLOCK_BEGIN).unwrap()],
            &new[new.find(BLOCK_END).unwrap()..]
        );
        assert_eq!(before, after);
        assert!(new.contains("\"2026-02-02T02:02\""));
    }

    #[test]
    fn replace_block_rejects_missing_marker() {
        let old = "没有标记的文档\n";
        assert!(replace_block(old, "{}").is_err());
    }

    #[test]
    fn replace_block_rejects_duplicate_marker() {
        let old = format!("{BLOCK_BEGIN}\n{{}}\n{BLOCK_END}\n{BLOCK_BEGIN}\n{{}}\n{BLOCK_END}\n");
        let err = replace_block(&old, "{}").err().unwrap();
        assert!(err.contains("标记数异常"));
    }

    #[test]
    fn pretty_matches_python_indent_one() {
        let j = obj(vec![
            ("generated", s("2026-01-01T00:00")),
            ("lines", obj(vec![("x", obj(vec![("a", J::Int(1))]))])),
        ]);
        let text = to_pretty(&j);
        assert_eq!(
            text,
            "{\n \"generated\": \"2026-01-01T00:00\",\n \"lines\": {\n  \"x\": {\n   \"a\": 1\n  }\n }\n}"
        );
    }

    #[test]
    fn jeq_is_order_insensitive() {
        let a = obj(vec![("a", J::Int(1)), ("b", J::Str("x".to_string()))]);
        let b: Value = serde_json::from_str("{\"b\": \"x\", \"a\": 1}").unwrap();
        assert!(jeq(&a, &b));
    }
}
