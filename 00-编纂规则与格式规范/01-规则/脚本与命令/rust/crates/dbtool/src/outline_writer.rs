//! 入纲写入器（唯一实现；ADR-0010 执行件；替代 outline_writer.py）。
//!
//! 宿主权威解析（claim_map.hosts／outline_map／host_map，缺失／歧义／目标不存在即中止，
//! 禁止按文件名猜）＋块级锚点幂等（ROW_MINE 锚点判重，claim_id 不符可见告警）＋
//! 路径覆盖断言（写点落 --allow-root、读点落 --input-root）＋原子写（同目录临时件→
//! flush+fsync→replace）＋写后断言（append-only 前缀、块可回读、每键恰一次、锚点增量、编码）
//! ＋失败回滚（宿主还原、台账截断回基线、新建空台账清理）。
//!
//! `--root` 为大纲根（默认 `05-卷册大纲`），与全局 `--root`（仓库根）同名，见 main.rs 预剥离。

use anyhow::Result;
use regex::Regex;
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::Write;
use std::path::{Component, Path, PathBuf};
use std::process::ExitCode;
use std::sync::atomic::{AtomicUsize, Ordering};

use crate::cli_io::nl;

fn rx(pat: &str) -> Regex {
    Regex::new(pat).expect("内置正则应可编译")
}

const LEVELS: [&str; 4] = ["L1", "L2", "L3", "L4"];
const BANNED: [&str; 9] = [
    "\u{300c}", "\u{300d}", "\u{300e}", "\u{300f}", "*", "\\", "|", "\t", "\r",
];

/// 自检故障注入点（仅 --selftest 使用；0＝关闭）。写入台账第 N 行时模拟 IO 失败。
static LEDGER_FAIL_AT: AtomicUsize = AtomicUsize::new(0);
static LEDGER_ROWS_SEEN: AtomicUsize = AtomicUsize::new(0);

#[derive(Debug)]
struct Abort(String);

impl Abort {
    fn new(s: impl Into<String>) -> Self {
        Abort(s.into())
    }
}

thread_local! {
    static CAPTURE: std::cell::RefCell<Option<String>> = const { std::cell::RefCell::new(None) };
}

macro_rules! say {
    ($($t:tt)*) => {{
        let line = format!("{}{}", format!($($t)*), nl());
        CAPTURE.with(|c| {
            let mut c = c.borrow_mut();
            match &mut *c {
                Some(buf) => buf.push_str(&line),
                None => {
                    print!("{line}");
                    use std::io::Write as _;
                    let _ = std::io::stdout().flush();
                }
            }
        });
    }};
}

// ── Python 字符串工具 ────────────────────────────────────────────────────

/// Python `%r`（单引号优先；含 ' 且不含 " 时用双引号）。
fn py_repr(s: &str) -> String {
    let quote = if s.contains('\'') && !s.contains('"') {
        '"'
    } else {
        '\''
    };
    let mut out = String::new();
    out.push(quote);
    for c in s.chars() {
        match c {
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if c == quote => {
                out.push('\\');
                out.push(c);
            }
            c => out.push(c),
        }
    }
    out.push(quote);
    out
}

fn py_list_str(items: &[String]) -> String {
    format!(
        "[{}]",
        items
            .iter()
            .map(|s| py_repr(s))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

/// Python `str(Path)` 口径：Windows 统一反斜杠。
fn py_path(p: &Path) -> String {
    if cfg!(windows) {
        p.display().to_string().replace('/', "\\")
    } else {
        p.display().to_string()
    }
}

// ── 路径安全 ────────────────────────────────────────────────────────────

fn abspath(p: &Path) -> PathBuf {
    let base = if p.is_absolute() {
        p.to_path_buf()
    } else {
        std::env::current_dir().unwrap_or_default().join(p)
    };
    normalize(&base)
}

fn normalize(p: &Path) -> PathBuf {
    let mut out = PathBuf::new();
    for c in p.components() {
        match c {
            Component::CurDir => {}
            Component::ParentDir => {
                out.pop();
            }
            other => out.push(other.as_os_str()),
        }
    }
    out
}

fn normcase(p: &Path) -> String {
    let s = p.to_string_lossy().to_string();
    if cfg!(windows) { s.to_lowercase() } else { s }
}

fn under(base: &Path, path: &Path, what: &str) -> std::result::Result<PathBuf, Abort> {
    let b = abspath(base);
    let p = abspath(path);
    let nb = normcase(&b);
    let np = normcase(&p);
    let sep = std::path::MAIN_SEPARATOR.to_string();
    if np == nb || np.starts_with(&(nb + &sep)) {
        Ok(p)
    } else {
        Err(Abort::new(format!(
            "[check] 路径越界：{what}={} 不在允许根 {} 内",
            p.display(),
            b.display()
        )))
    }
}

fn norm_host(repo: &Path, rel: &str, outline_prefix: &str) -> std::result::Result<String, Abort> {
    let mut s = rel.trim().replace('\\', "/");
    if Path::new(&s).is_absolute() {
        match Path::new(&s).strip_prefix(repo) {
            Ok(r) => s = r.to_string_lossy().replace('\\', "/"),
            Err(_) => {
                return Err(Abort::new(format!(
                    "[check] 宿主路径不可归一（跨盘/非法绝对路径）：{rel}"
                )));
            }
        }
    }
    while s.starts_with("./") {
        s = s[2..].to_string();
    }
    if let Some(rest) = s.strip_prefix(&format!("{outline_prefix}/")) {
        s = rest.to_string();
    }
    Ok(s)
}

fn looks_path(s: &str) -> bool {
    s.contains('/') || s.contains('\\') || s.ends_with(".md")
}

fn chapter_dir_of(host: &Path) -> PathBuf {
    let d = abspath(host)
        .parent()
        .map(|p| p.to_path_buf())
        .unwrap_or_default();
    let mut cur = d.clone();
    loop {
        let name = cur.file_name().and_then(|n| n.to_str()).unwrap_or("");
        if rx(r"^第\d+章").is_match(name) {
            return cur;
        }
        let parent = match cur.parent() {
            Some(p) => p.to_path_buf(),
            None => return d,
        };
        if parent == cur {
            return d;
        }
        cur = parent;
    }
}

/// 简易 relpath：`p` 在 `base` 下时返回相对路径（平台分隔符），否则回绝对路径。
fn relpath(p: &Path, base: &Path) -> String {
    match abspath(p).strip_prefix(abspath(base)) {
        Ok(r) => r.to_string_lossy().to_string(),
        Err(_) => abspath(p).to_string_lossy().to_string(),
    }
}

// ── 输入装载 ────────────────────────────────────────────────────────────

fn load_json(path: &Path, what: &str) -> std::result::Result<Value, Abort> {
    let text = fs::read_to_string(path)
        .map_err(|e| Abort::new(format!("[check] {what} 不可读：{}（{e}）", path.display())))?;
    serde_json::from_str(&text).map_err(|e| {
        Abort::new(format!(
            "[check] {what} 非合法 JSON：{}（{e}）",
            path.display()
        ))
    })
}

#[derive(Clone, Default)]
struct ClaimEntry {
    claim_id: String,
    hosts: Option<Vec<String>>,
    lib: Option<String>,
}

fn dedupe(seq: Vec<String>) -> Vec<String> {
    let mut seen: BTreeSet<String> = BTreeSet::new();
    let mut out = Vec::new();
    for x in seq {
        if seen.insert(x.clone()) {
            out.push(x);
        }
    }
    out
}

fn load_claim_map(path: &Path) -> std::result::Result<BTreeMap<String, ClaimEntry>, Abort> {
    let raw = load_json(path, "--claim-map")?;
    let mut out = BTreeMap::new();
    if let Value::Object(m) = raw {
        for (k, v) in m {
            if let Value::Object(obj) = &v {
                let hosts_val = obj.get("hosts");
                let hosts: Option<Vec<String>> = match hosts_val {
                    Some(Value::String(s)) => {
                        say!(
                            "[warn] claim_map[{}].hosts 非数组，按单值处理：{}",
                            k,
                            py_repr(&s.chars().take(80).collect::<String>())
                        );
                        Some(vec![s.clone()])
                    }
                    Some(Value::Array(a)) => Some(dedupe(a.iter().map(val_str).collect())),
                    Some(Value::Null) | None => None,
                    Some(other) => Some(vec![val_str(other)]),
                };
                out.insert(
                    k,
                    ClaimEntry {
                        claim_id: obj.get("claim_id").map(val_str).unwrap_or_default(),
                        hosts,
                        lib: obj.get("lib").map(val_str),
                    },
                );
            } else {
                out.insert(
                    k,
                    ClaimEntry {
                        claim_id: val_str(&v),
                        hosts: None,
                        lib: None,
                    },
                );
            }
        }
    }
    Ok(out)
}

fn val_str(v: &Value) -> String {
    match v {
        Value::String(s) => s.clone(),
        Value::Null => "None".into(),
        Value::Bool(b) => (if *b { "True" } else { "False" }).into(),
        Value::Number(n) => n.to_string(),
        other => other.to_string(),
    }
}

fn load_outline_map(path: &Path) -> std::result::Result<BTreeMap<String, Vec<String>>, Abort> {
    let raw = load_json(path, "--outline-map")?;
    let mut out = BTreeMap::new();
    if let Value::Object(m) = raw {
        for (k, v) in m {
            let list = match v {
                Value::Array(a) => dedupe(a.iter().map(val_str).collect()),
                other => dedupe(vec![val_str(&other)]),
            };
            out.insert(k, list);
        }
    }
    Ok(out)
}

fn load_host_map(path: &Path) -> std::result::Result<BTreeMap<String, String>, Abort> {
    let raw = load_json(path, "--host-map")?;
    let mut out = BTreeMap::new();
    if let Value::Object(m) = raw {
        for (k, v) in m {
            out.insert(k, val_str(&v));
        }
    }
    Ok(out)
}

fn load_narr(path: &Path) -> std::result::Result<Vec<(String, String, String)>, Abort> {
    let text = fs::read_to_string(path)
        .map_err(|e| Abort::new(format!("[check] narr 不可读：{}（{e}）", path.display())))?;
    let mut rows = Vec::new();
    for ln in text.split('\n') {
        if ln.trim().is_empty() {
            continue;
        }
        let parts: Vec<&str> = ln.split('\t').collect();
        if parts.len() != 3 {
            return Err(Abort::new(format!(
                "[check] narr 行字段数≠3（{}）：{}",
                parts.len(),
                py_repr(&ln.chars().take(80).collect::<String>())
            )));
        }
        rows.push((
            parts[0].trim().to_string(),
            parts[1].trim().to_string(),
            parts[2].to_string(),
        ));
    }
    Ok(rows)
}

fn load_candidates(path: &Path) -> std::result::Result<BTreeMap<String, String>, Abort> {
    let text = fs::read_to_string(path).map_err(|e| {
        Abort::new(format!(
            "[check] candidates 不可读：{}（{e}）",
            path.display()
        ))
    })?;
    let mut lv = BTreeMap::new();
    for ln in text.split('\n') {
        if ln.trim().is_empty() {
            continue;
        }
        let p: Vec<&str> = ln.splitn(3, '|').collect();
        if p.len() < 2 {
            return Err(Abort::new(format!(
                "[check] candidates 行字段数<2：{}",
                py_repr(&ln.chars().take(80).collect::<String>())
            )));
        }
        lv.insert(p[0].trim().to_string(), p[1].trim().to_string());
    }
    Ok(lv)
}

fn db_levels(
    db: &Path,
    cids: &BTreeSet<String>,
) -> std::result::Result<BTreeMap<String, (String, String)>, Abort> {
    let mut out = BTreeMap::new();
    let list: Vec<String> = cids.iter().cloned().collect();
    for chunk in list.chunks(500) {
        let in_list = chunk
            .iter()
            .map(|c| crate::duck::quote_literal(c))
            .collect::<Vec<_>>()
            .join(",");
        let sql = format!(
            "SELECT claim_id, evidence_level, status FROM claim WHERE claim_id IN ({in_list})"
        );
        let rows = crate::duck::query_rows(db, &sql)
            .map_err(|e| Abort::new(format!("[check] 读取 claim 库失败：{e}")))?;
        for r in rows {
            out.insert(
                r.get("claim_id").map(val_str).unwrap_or_default(),
                (
                    r.get("evidence_level").map(val_str).unwrap_or_default(),
                    r.get("status").map(val_str).unwrap_or_default(),
                ),
            );
        }
    }
    Ok(out)
}

// ── 块与锚点 ────────────────────────────────────────────────────────────

#[derive(Clone)]
struct Label {
    head: String,
    tail: String,
}

fn labels_for(kind: &str) -> BTreeMap<String, Label> {
    let mail2d: [(&str, &str, &str); 4] = [
        (
            "L4",
            "当事人自述",
            "引用时按 L4 纪律：以上为邮件列表当事人一手自述，属过程性证据，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。",
        ),
        (
            "L3",
            "当事人自述",
            "引用时按 L3 纪律：以上为邮件列表当事人陈述，属过程性证据，具体事实与量化结论仍须交叉复核，不得单独引为定论。",
        ),
        (
            "L2",
            "当事人自述",
            "引用时按 L2 纪律：以上为社区参与者转述或讨论，需以当事人或原始记录复核，仅作语境性参考。",
        ),
        (
            "L1",
            "当事人自述",
            "引用时按 L1 纪律：本条为背景线索，须持慎重态度，不单独支撑论点。",
        ),
    ];
    let rule: [(&str, &str, &str); 4] = [
        (
            "L4",
            "当事人自述",
            "引用时按 L4 纪律：以上为邮件列表当事人一手自述，属过程性证据，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。",
        ),
        (
            "L3",
            "二手转述",
            "引用时按 L3 纪律：以上为邮件列表二手转述，非当事人一手证词，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。",
        ),
        (
            "L2",
            "背景性材料",
            "引用时按 L2 纪律：以上为背景性材料，非当事人一手证词，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。",
        ),
        (
            "L1",
            "存疑材料",
            "引用时按 L1 纪律：以上为存疑材料，采信前须另行考据，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。",
        ),
    ];
    let table = if kind == "rule" { &rule } else { &mail2d };
    table
        .iter()
        .map(|(k, head, tail)| {
            (
                k.to_string(),
                Label {
                    head: head.to_string(),
                    tail: tail.to_string(),
                },
            )
        })
        .collect()
}

fn make_block(
    lib: &str,
    pk: &str,
    cid: &str,
    level: &str,
    nar: &str,
    tag: &str,
    labels: &BTreeMap<String, Label>,
) -> String {
    let mut body = nar.trim().to_string();
    if !body.is_empty() && !"。？！".contains(body.chars().last().unwrap_or(' ')) {
        body.push('。');
    }
    let lb = &labels[level];
    format!(
        "<!-- ROW_MINE: {lib}.messages.{pk} -->\n**{}**（证据等级：{level}，来源：`historical_claims.duckdb.claim.{cid}`；{tag} 全库行级遍历考据采纳）\n\n{body}{}",
        lb.head, lb.tail
    )
}

fn anchor_re() -> Regex {
    rx(r"<!-- ROW_MINE: *([A-Za-z0-9_.\-]+)\.messages\.(\d+) *-->")
}

struct Scan {
    counts: BTreeMap<(String, String), usize>,
    cids: BTreeMap<(String, String), Vec<String>>,
    where_: BTreeMap<(String, String), PathBuf>,
}

fn scan_anchors(scan_root: &Path) -> Scan {
    let mut files: Vec<PathBuf> = Vec::new();
    collect_md(scan_root, &mut files);
    files.sort_by_key(|p| relpath(p, scan_root).replace('\\', "/"));
    let mut counts: BTreeMap<(String, String), usize> = BTreeMap::new();
    let mut cids: BTreeMap<(String, String), Vec<String>> = BTreeMap::new();
    let mut where_: BTreeMap<(String, String), PathBuf> = BTreeMap::new();
    for p in files {
        let txt = match read_raw(&p) {
            Ok(t) => t,
            Err(_) => continue,
        };
        for m in anchor_re().captures_iter(&txt) {
            let k = (m[1].to_string(), m[2].to_string());
            *counts.entry(k.clone()).or_insert(0) += 1;
            where_.entry(k.clone()).or_insert_with(|| abspath(&p));
            let tail: String = txt[m.get(0).unwrap().end()..].chars().take(300).collect();
            if let Some(mc) = rx(r"claim\.(CL-RM-\d+)").captures(&tail) {
                cids.entry(k).or_default().push(mc[1].to_string());
            }
        }
    }
    Scan {
        counts,
        cids,
        where_,
    }
}

fn collect_md(dir: &Path, out: &mut Vec<PathBuf>) {
    let rd = match fs::read_dir(dir) {
        Ok(rd) => rd,
        Err(_) => return,
    };
    for e in rd.filter_map(|e| e.ok()) {
        let p = e.path();
        if p.is_dir() {
            collect_md(&p, out);
        } else if p.extension().and_then(|s| s.to_str()) == Some("md") {
            out.push(p);
        }
    }
}

fn read_raw(path: &Path) -> std::io::Result<String> {
    let bytes = fs::read(path)?;
    String::from_utf8(bytes).map_err(|e| std::io::Error::new(std::io::ErrorKind::InvalidData, e))
}

/// 入纲落盘：先经 WO-007 三合一归一（dbnames＋terms＋强制 LF）再写盘。
/// rollback 仍用原样 `atomic_write`（还原必须逐字，不得归一）。
fn atomic_write_normalized(path: &Path, text: &str, repo: &Path) -> std::io::Result<()> {
    let repo_str = repo.to_string_lossy();
    let (normalized, _applied) =
        crate::wo007_idempotency::compute_write_guard(text, Some(repo_str.as_ref()));
    atomic_write(path, &normalized)
}

fn atomic_write(path: &Path, text: &str) -> std::io::Result<()> {
    let d = path.parent().unwrap_or(Path::new("."));
    let name = path.file_name().and_then(|n| n.to_str()).unwrap_or("file");
    let tmp = d.join(format!(".{name}.tmp-{}", std::process::id()));
    let res = (|| -> std::io::Result<()> {
        let mut f = fs::File::create(&tmp)?;
        f.write_all(text.as_bytes())?;
        f.flush()?;
        f.sync_all()?;
        drop(f);
        fs::rename(&tmp, path)
    })();
    if res.is_err() {
        let _ = fs::remove_file(&tmp);
    }
    res
}

fn must_exist(path: &Path, what: &str) -> std::result::Result<PathBuf, Abort> {
    if !path.is_file() {
        return Err(Abort::new(format!(
            "[check] 输入文件不存在：{what}={}",
            path.display()
        )));
    }
    Ok(path.to_path_buf())
}

#[derive(Clone)]
struct Item {
    pk: String,
    claim_id: String,
    level: String,
    nar: String,
    host: PathBuf,
    lib: String,
}

type AnchorMaps = (
    BTreeMap<(String, String), usize>,
    BTreeMap<(String, String), Vec<String>>,
    BTreeMap<(String, String), PathBuf>,
);

struct State {
    root: PathBuf,
    ledger: Option<PathBuf>,
    labels: BTreeMap<String, Label>,
    lib: String,
    by_host: BTreeMap<PathBuf, Vec<Item>>,
    plan: Vec<Item>,
    have: usize,
    new_total: usize,
}

struct A {
    narr: String,
    claim_map: Option<String>,
    outline_map: Option<String>,
    host_map: Option<String>,
    candidates: Option<String>,
    db: Option<String>,
    lib: Option<String>,
    root: String,
    work: String,
    ledger: String,
    allow_root: String,
    input_root: String,
    scan_root: Option<String>,
    allow_empty_scan: bool,
    host: Option<String>,
    anchor: Option<String>,
    tag: Option<String>,
    ts: Option<String>,
    labels: String,
    label_map: Option<String>,
    allow_narr_host: bool,
    write: bool,
    check_only: bool,
    selftest: bool,
    repo: PathBuf,
}

fn abs_work(repo: &Path, p: &str) -> PathBuf {
    if Path::new(p).is_absolute() {
        abspath(Path::new(p))
    } else {
        abspath(&repo.join(p))
    }
}

fn build_plan(a: &A) -> std::result::Result<State, Abort> {
    let repo = &a.repo;
    let allow = abs_work(repo, &a.allow_root);
    let input_root = abs_work(repo, &a.input_root);
    let work = abs_work(repo, &a.work);
    under(&input_root, &work, "--work")?;

    let write_path = |p: &str, what: &str| -> std::result::Result<PathBuf, Abort> {
        let full = if Path::new(p).is_absolute() {
            PathBuf::from(p)
        } else {
            work.join(p)
        };
        under(&allow, &full, what)
    };
    let root = write_path(&a.root, "--root")?;
    let ledger = if a.ledger.is_empty() {
        None
    } else {
        Some(write_path(&a.ledger, "--ledger")?)
    };
    let scan_root_fixed = if let Some(sr) = &a.scan_root {
        Some(write_path(sr, "--scan-root")?)
    } else {
        None
    };
    let inp = |p: &str, what: &str| -> std::result::Result<PathBuf, Abort> {
        let full = if Path::new(p).is_absolute() {
            PathBuf::from(p)
        } else {
            work.join(p)
        };
        let full = under(&input_root, &full, what)?;
        must_exist(&full, what)
    };
    if let Some(sr) = &scan_root_fixed {
        if !sr.is_dir() {
            return Err(Abort::new(format!(
                "[check] --scan-root 不是目录：{}",
                py_path(sr)
            )));
        }
    }
    let narr_path = inp(&a.narr, "--narr")?;
    let cmap_path = match &a.claim_map {
        Some(p) => Some(inp(p, "--claim-map")?),
        None => None,
    };
    let omap_path = match &a.outline_map {
        Some(p) => Some(inp(p, "--outline-map")?),
        None => None,
    };
    let hmap_path = match &a.host_map {
        Some(p) => Some(inp(p, "--host-map")?),
        None => None,
    };
    let cand_path = match &a.candidates {
        Some(p) => Some(inp(p, "--candidates")?),
        None => None,
    };
    let db_path = match &a.db {
        Some(p) => Some(inp(p, "--db")?),
        None => None,
    };
    say!(
        "[paths] root={} work={} ledger={} scan-root={} allow-root={} write={}",
        py_path(&root),
        py_path(&work),
        ledger.as_deref().map(py_path).unwrap_or_else(|| "-".into()),
        scan_root_fixed
            .as_deref()
            .map(py_path)
            .unwrap_or_else(|| "(per-host chapter)".into()),
        py_path(&allow),
        a.write
    );
    say!(
        "[inputs] narr={} claim-map={} outline-map={} host-map={} candidates={} db={}",
        py_path(&narr_path),
        cmap_path
            .as_deref()
            .map(py_path)
            .unwrap_or_else(|| "-".into()),
        omap_path
            .as_deref()
            .map(py_path)
            .unwrap_or_else(|| "-".into()),
        hmap_path
            .as_deref()
            .map(py_path)
            .unwrap_or_else(|| "-".into()),
        cand_path
            .as_deref()
            .map(py_path)
            .unwrap_or_else(|| "-".into()),
        db_path
            .as_deref()
            .map(py_path)
            .unwrap_or_else(|| "-".into())
    );

    let mut labels = labels_for(&a.labels);
    if let Some(lm) = &a.label_map {
        let v = load_json(&inp(lm, "--label-map")?, "--label-map")?;
        if let Value::Object(m) = v {
            for (lvl, spec) in m {
                if !LEVELS.contains(&lvl.as_str()) {
                    return Err(Abort::new(format!(
                        "[check] --label-map 含未知等级键：{}（合法 {}）",
                        py_repr(&lvl),
                        py_list_str(&LEVELS.iter().map(|s| s.to_string()).collect::<Vec<_>>())
                    )));
                }
                let head = spec.get("head").map(val_str).unwrap_or_default();
                let tail = spec.get("tail").map(val_str).unwrap_or_default();
                if !spec.is_object() || head.trim().is_empty() || tail.trim().is_empty() {
                    return Err(Abort::new(format!(
                        "[check] --label-map[{lvl}] 缺 head 或 tail（须为非空字符串）"
                    )));
                }
                labels.insert(lvl, Label { head, tail });
            }
        }
    }
    say!(
        "[info] 标签表={}（L3→{}）",
        a.labels,
        labels.get("L3").map(|l| l.head.clone()).unwrap_or_default()
    );

    let cmap = match &cmap_path {
        Some(p) => load_claim_map(p)?,
        None => BTreeMap::new(),
    };
    let omap = match &omap_path {
        Some(p) => load_outline_map(p)?,
        None => BTreeMap::new(),
    };
    let hmap = match &hmap_path {
        Some(p) => load_host_map(p)?,
        None => BTreeMap::new(),
    };
    let narr = load_narr(&narr_path)?;
    let cand = match &cand_path {
        Some(p) => load_candidates(p)?,
        None => BTreeMap::new(),
    };

    if cmap.is_empty() && omap.is_empty() && hmap.is_empty() {
        return Err(Abort::new(
            "[check] 至少须提供 --claim-map／--outline-map／--host-map 之一作为宿主权威映射",
        ));
    }

    let mut lib = a.lib.clone().unwrap_or_default();
    if lib.is_empty() {
        let libs: BTreeSet<String> = cmap.values().filter_map(|v| v.lib.clone()).collect();
        if libs.len() == 1 {
            lib = libs.iter().next().cloned().unwrap_or_default();
        } else {
            return Err(Abort::new(format!(
                "[check] 无法唯一判定 --lib（claim_map.lib 取值 {}）；请显式指定",
                if libs.is_empty() {
                    "空".to_string()
                } else {
                    py_list_str(&libs.iter().cloned().collect::<Vec<_>>())
                }
            )));
        }
    }

    let cids_all: BTreeSet<String> = cmap
        .values()
        .map(|v| v.claim_id.clone())
        .filter(|c| !c.is_empty())
        .collect();
    let mut dlv: BTreeMap<String, (String, String)> = BTreeMap::new();
    if let Some(db) = &db_path {
        dlv = db_levels(db, &cids_all)?;
        say!(
            "[check] DB 真值：{} 条 claim_id 命中 {} 条",
            cids_all.len(),
            dlv.len()
        );
    }

    let mut ckeys: Vec<i64> = cmap
        .keys()
        .filter(|k| rx(r"^[0-9]+$").is_match(k))
        .filter_map(|k| k.parse().ok())
        .collect();
    ckeys.sort();
    let span = if ckeys.is_empty() {
        None
    } else {
        Some((*ckeys.first().unwrap(), *ckeys.last().unwrap()))
    };
    let narr_pks: BTreeSet<String> = narr.iter().map(|(p, _, _)| p.clone()).collect();

    let mut bad: Vec<(String, String)> = Vec::new();
    let mut plan: Vec<Item> = Vec::new();
    let mut unregistered: Vec<String> = Vec::new();
    macro_rules! add_bad {
        ($pk:expr, $why:expr $(,)?) => {{
            let why: String = $why;
            bad.push(($pk.to_string(), why.clone()));
            say!("[check] 坏件 {}：{}", $pk, why);
        }};
    }

    for (pk, col2, nar) in &narr {
        if !rx(r"^[0-9]+$").is_match(pk) {
            add_bad!(pk, "pk 非数字（须 ASCII 数字）".into());
            continue;
        }
        if nar.trim().is_empty() {
            add_bad!(pk, "正文为空".into());
            continue;
        }
        let mut banned_hit: Option<&str> = None;
        for ch in BANNED {
            if nar.contains(ch) {
                banned_hit = Some(ch);
                break;
            }
        }
        if let Some(ch) = banned_hit {
            add_bad!(pk, format!("正文含禁字符 {}", py_repr(ch)));
        }
        if bad.iter().any(|(p, _)| p == pk) {
            continue;
        }
        let pk_i: i64 = pk.parse().unwrap_or(0);
        if let Some((lo, hi)) = span {
            if !(lo <= pk_i && pk_i <= hi) {
                add_bad!(pk, format!("pk 越界（批号段 {lo}-{hi}）"));
                continue;
            }
        }
        let entry = match cmap.get(pk) {
            Some(e) => e,
            None => {
                unregistered.push(pk.clone());
                continue;
            }
        };
        let cid = entry.claim_id.clone();
        if !rx(r"^CL-RM-\d{6}$").is_match(&cid) {
            add_bad!(pk, format!("claim_id 形态非法：{}", py_repr(&cid)));
            continue;
        }
        if db_path.is_some() && !dlv.contains_key(&cid) {
            add_bad!(pk, format!("claim 不在库：{cid}"));
            continue;
        }
        let lv_c = cand.get(pk).cloned();
        let lv_d = if db_path.is_some() {
            dlv.get(&cid).map(|(l, _)| l.clone())
        } else {
            None
        };
        let lv = lv_d.clone().or(lv_c.clone());
        let lv = match lv {
            Some(l) => l,
            None => {
                add_bad!(pk, "等级来源缺失（须 --db 或 --candidates）".into());
                continue;
            }
        };
        if !LEVELS.contains(&lv.as_str()) {
            add_bad!(pk, format!("等级非法：{}", py_repr(&lv)));
            continue;
        }
        if let (Some(c), Some(d)) = (&lv_c, &lv_d) {
            if c != d {
                add_bad!(pk, format!("等级冲突：candidates={c}／db={d}"));
                continue;
            }
        }
        // ── 宿主权威解析
        let mut cands: Vec<String> = Vec::new();
        if let Some(hosts) = omap.get(pk) {
            cands = hosts.clone();
            if let Some(entry_hosts) = &entry.hosts {
                let other: Vec<String> = entry_hosts
                    .iter()
                    .map(|x| norm_host(repo, x, "05-卷册大纲").unwrap_or_default())
                    .collect();
                let mut o = other.clone();
                o.sort();
                let mut c = cands
                    .iter()
                    .map(|x| norm_host(repo, x, "05-卷册大纲").unwrap_or_default())
                    .collect::<Vec<_>>();
                c.sort();
                if o != c {
                    say!(
                        "[warn] 宿主映射分歧（outline_map vs claim_map.hosts）：pk {pk}，取 outline_map={}（claim_map={}）",
                        py_list_str(&cands),
                        py_list_str(&other)
                    );
                }
            }
        } else if let Some(entry_hosts) = &entry.hosts {
            cands = entry_hosts.clone();
        }
        cands = dedupe(
            cands
                .iter()
                .map(|x| {
                    norm_host(repo, x, "05-卷册大纲").unwrap_or_else(|e| {
                        let _ = e;
                        x.clone()
                    })
                })
                .collect(),
        );
        if cands.is_empty() {
            if hmap.contains_key(col2) {
                cands = vec![norm_host(repo, &hmap[col2], "05-卷册大纲").unwrap_or_default()];
            } else if looks_path(col2) && a.allow_narr_host {
                cands = vec![norm_host(repo, col2, "05-卷册大纲").unwrap_or_default()];
                say!(
                    "[info] pk {pk} 宿主映射缺失，按 --allow-narr-host 采用 narr 声明路径（host_via=narr.path）"
                );
            } else if looks_path(col2) {
                add_bad!(
                    pk,
                    "宿主未解析（无 claim_map.hosts／outline_map／host_map 映射；如确以 narr 宿主列为权威须显式 --allow-narr-host）".into(),
                );
                continue;
            } else {
                add_bad!(
                    pk,
                    format!(
                        "宿主未解析（映射缺失且 narr 宿主列非路径：{}）",
                        py_repr(col2)
                    ),
                );
                continue;
            }
        }
        let host_rel: String;
        if cands.len() > 1 {
            let c2: Option<String> = if looks_path(col2) {
                Some(norm_host(repo, col2, "05-卷册大纲").unwrap_or_default())
            } else if hmap.contains_key(col2) {
                Some(norm_host(repo, &hmap[col2], "05-卷册大纲").unwrap_or_default())
            } else {
                None
            };
            let picked: Vec<String> = c2
                .as_ref()
                .map(|x| cands.iter().filter(|c| *c == x).cloned().collect())
                .unwrap_or_default();
            if picked.len() != 1 {
                add_bad!(
                    pk,
                    format!(
                        "宿主歧义（multi={}，narr 宿主列未能唯一消歧：{}）",
                        cands.len(),
                        py_repr(col2)
                    ),
                );
                continue;
            }
            host_rel = picked[0].clone();
            say!(
                "[info] pk {pk} multi={}，按 narr 宿主列消歧 → {host_rel}",
                cands.len()
            );
        } else {
            host_rel = cands[0].clone();
            if looks_path(col2) {
                let nh = norm_host(repo, col2, "05-卷册大纲").unwrap_or_default();
                if nh != host_rel {
                    add_bad!(pk, format!("映射分歧（权威={host_rel}，narr={nh}）"));
                    continue;
                }
            }
        }
        let target = under(&root, &root.join(&host_rel), "--host")?;
        if !target.is_file() {
            add_bad!(pk, format!("宿主不存在：{host_rel}"));
            continue;
        }
        plan.push(Item {
            pk: pk.clone(),
            claim_id: cid,
            level: lv,
            nar: nar.clone(),
            host: target,
            lib: lib.clone(),
        });
    }

    let extra: Vec<String> = cmap
        .keys()
        .filter(|k| !narr_pks.contains(*k))
        .cloned()
        .collect();
    say!(
        "[check] 计划 {} | 通过 {} | 坏件 {} | 跳过（未登记，register 后剔除／跨批）{}",
        narr.len(),
        plan.len(),
        bad.len(),
        unregistered.len()
    );
    if !unregistered.is_empty() {
        let shown: Vec<String> = unregistered.iter().take(12).cloned().collect();
        say!(
            "[info] 跳过明细（不写入）：{}{}",
            shown.join(","),
            if unregistered.len() > 12 { "…" } else { "" }
        );
    }
    if !extra.is_empty() {
        say!(
            "[info] claim_map 多出 {} 条未入 narr：{}{}",
            extra.len(),
            extra.iter().take(12).cloned().collect::<Vec<_>>().join(","),
            if extra.len() > 12 { "…" } else { "" }
        );
    }
    if !bad.is_empty() {
        return Err(Abort::new(format!(
            "[abort] 坏件 {} | 已写 0 | 宿主停摆，未产生任何写入",
            bad.len()
        )));
    }

    // ── 幂等判重（块级锚点，按扫描面）
    let mut by_host: BTreeMap<PathBuf, Vec<Item>> = BTreeMap::new();
    for it in &plan {
        by_host.entry(it.host.clone()).or_default().push(it.clone());
    }
    let mut scan_cache: BTreeMap<PathBuf, Scan> = BTreeMap::new();
    let mut anchors_for = |host: &Path| -> AnchorMaps {
        let scope = scan_root_fixed
            .clone()
            .unwrap_or_else(|| chapter_dir_of(host));
        if !scan_cache.contains_key(&scope) {
            let sc = scan_anchors(&scope);
            let dups = sc.counts.values().filter(|v| **v > 1).count();
            say!(
                "[scan] 扫描面 {}：锚点 {} 个／distinct {}；既有重复锚 {}",
                py_path(&PathBuf::from(relpath(&scope, &root))),
                sc.counts.values().sum::<usize>(),
                sc.counts.len(),
                dups
            );
            scan_cache.insert(scope.clone(), sc);
        }
        let mut counts = scan_cache[&scope].counts.clone();
        let mut cids = scan_cache[&scope].cids.clone();
        let mut where_ = scan_cache[&scope].where_.clone();
        let scope_n = normcase(&abspath(&scope));
        let host_n = normcase(&abspath(host));
        let sep = std::path::MAIN_SEPARATOR.to_string();
        let covered =
            scope.is_dir() && (host_n == scope_n || host_n.starts_with(&(scope_n + &sep)));
        if !covered {
            let txt = read_raw(host).unwrap_or_default();
            for m in anchor_re().captures_iter(&txt) {
                let k = (m[1].to_string(), m[2].to_string());
                *counts.entry(k.clone()).or_insert(0) += 1;
                where_.entry(k.clone()).or_insert_with(|| abspath(host));
                let tail: String = txt[m.get(0).unwrap().end()..].chars().take(300).collect();
                if let Some(mc) = rx(r"claim\.(CL-RM-\d+)").captures(&tail) {
                    cids.entry(k).or_default().push(mc[1].to_string());
                }
            }
        }
        (counts, cids, where_)
    };

    let mut have = 0usize;
    let mut mismatch = 0usize;
    let mut new_total = 0usize;
    let mut crossfile = 0usize;
    let mut seen_keys: BTreeSet<(String, String)> = BTreeSet::new();
    let hosts: Vec<PathBuf> = by_host.keys().cloned().collect();
    for host in hosts {
        let items = by_host.get(&host).cloned().unwrap_or_default();
        let (counts, cids, where_) = anchors_for(&host);
        seen_keys.extend(counts.keys().cloned());
        let mut keep: Vec<Item> = Vec::new();
        for it in items {
            let k = (it.lib.clone(), it.pk.clone());
            if counts.contains_key(&k) {
                have += 1;
                let seen = cids.get(&k).cloned().unwrap_or_default();
                let loc = where_.get(&k).cloned().unwrap_or_default();
                if normcase(&loc) != normcase(&abspath(&host)) {
                    crossfile += 1;
                    if crossfile <= 8 {
                        say!(
                            "[info] 已存在锚点在非权威文件（跳过不写）：{}.messages.{} @ {}",
                            it.lib,
                            it.pk,
                            if loc.as_os_str().is_empty() {
                                "?".into()
                            } else {
                                relpath(&loc, &root).replace('\\', "/")
                            }
                        );
                    }
                }
                if seen.is_empty() {
                    say!(
                        "[warn] 已存在锚点但锚点后 300 字内未见 claim 引用（A 型块或格式差异）：{}.messages.{}",
                        it.lib,
                        it.pk
                    );
                } else if !seen.contains(&it.claim_id) {
                    mismatch += 1;
                    say!(
                        "[warn] 已存在锚点 claim_id 不符：{}.messages.{} 现存 {}／本批 {}",
                        it.lib,
                        it.pk,
                        py_list_str(&seen),
                        it.claim_id
                    );
                }
            } else {
                keep.push(it);
            }
        }
        new_total += keep.len();
        by_host.insert(host, keep);
    }
    say!(
        "[plan] 计划 {} | 已存在 {}（claim_id 不符 {}；非权威文件命中 {}）| 新增 {} | 判据=块级锚点(扫描面∪权威宿主)",
        plan.len(),
        have,
        mismatch,
        crossfile,
        new_total
    );
    let distinct_all = seen_keys.len();
    if distinct_all == 0 && new_total > 0 {
        let msg = format!(
            "[warn] 有效判重集合内 0 个既有锚点而本批新增 {new_total}——幂等判据无对照（首写章节目录属正常；若该章已有块，请检查 --scan-root 指向）"
        );
        if scan_root_fixed.is_some() && !a.allow_empty_scan {
            if a.write {
                return Err(Abort::new(format!(
                    "[check] --scan-root 扫描面内 0 个既有锚点（含权威宿主自身）而本批新增 {new_total}：显式扫描面无对照，拒绝写入（如确属首写章节目录，加 --allow-empty-scan）"
                )));
            }
            say!("{msg}");
            say!("[info] 该配置下 --write 将拒写（加 --allow-empty-scan 放行）");
        } else {
            say!("{msg}");
        }
    }

    if let Some(host_arg) = &a.host {
        let host_rel_want = norm_host(repo, host_arg, "05-卷册大纲")?;
        let mut matched = false;
        let keys: Vec<PathBuf> = by_host.keys().cloned().collect();
        for host in keys {
            if relpath(&host, &root).replace('\\', "/") == host_rel_want {
                matched = true;
            } else {
                by_host.insert(host, Vec::new());
            }
        }
        if !matched {
            return Err(Abort::new(format!(
                "[check] --host 指定的宿主不在本批计划中：{host_rel_want}（零写入）"
            )));
        }
        new_total = by_host.values().map(|v| v.len()).sum::<usize>();
        say!("[info] --host 过滤：{host_rel_want} → 本批实际写入 {new_total} 块");
    }

    Ok(State {
        root,
        ledger,
        labels,
        lib,
        by_host,
        plan,
        have,
        new_total,
    })
}

fn do_write(st: &State, a: &A) -> std::result::Result<i32, Abort> {
    let labels = &st.labels;
    let lib = &st.lib;
    let ts =
        a.ts.clone()
            .unwrap_or_else(|| chrono::Local::now().date_naive().to_string());
    let tag = a.tag.clone().unwrap_or_else(|| format!("{ts} {lib} 战线"));
    let mut total = 0usize;
    let mut hosts_written = 0usize;
    let mut originals: BTreeMap<PathBuf, String> = BTreeMap::new();
    let mut written: Vec<PathBuf> = Vec::new();
    let mut log_rows: Vec<Vec<(String, Value)>> = Vec::new();
    let ledger = st.ledger.clone();
    let mut ledger_fh: Option<fs::File> = None;
    let ledger_existed = ledger.as_deref().map(|p| p.exists()).unwrap_or(false);
    let ledger_size_before = if ledger_existed {
        ledger
            .as_deref()
            .and_then(|p| fs::metadata(p).ok())
            .map(|m| m.len())
            .unwrap_or(0)
    } else {
        0
    };
    if a.write {
        let lp = ledger.as_deref().unwrap_or(Path::new(""));
        match fs::OpenOptions::new().create(true).append(true).open(lp) {
            Ok(f) => ledger_fh = Some(f),
            Err(ex) => {
                return Err(Abort::new(format!(
                    "[check] 台账不可写：{}（{ex}）——零写入",
                    lp.display()
                )));
            }
        }
    }

    let close_ledger = |fh: &mut Option<fs::File>, failed: bool| {
        *fh = None;
        if !ledger_existed {
            if let Some(lp) = &ledger {
                if lp.exists() && fs::metadata(lp).map(|m| m.len()).unwrap_or(1) == 0 {
                    let _ = fs::remove_file(lp);
                    say!(
                        "[cleanup]{} 已删除本次运行新建且无记录的空台账：{}",
                        if failed { "（失败路径）" } else { "" },
                        lp.display()
                    );
                }
            }
        }
    };

    let result = (|| -> std::result::Result<(), Abort> {
        let hosts: Vec<PathBuf> = st.by_host.keys().cloned().collect();
        for host in hosts {
            let mut items: Vec<Item> = st.by_host[&host].clone();
            items.sort_by_key(|it| it.pk.parse::<i64>().unwrap_or(0));
            let txt = read_raw(&host).map_err(|e| {
                Abort::new(format!("[check] 宿主不可读：{}（{e}）", host.display()))
            })?;
            if txt.starts_with('\u{feff}') || txt.contains('\r') {
                return Err(Abort::new(format!(
                    "[check] 宿主编码违规（BOM／CRLF）：{}",
                    relpath(&host, &st.root)
                )));
            }
            let blocks: Vec<String> = items
                .iter()
                .map(|it| make_block(lib, &it.pk, &it.claim_id, &it.level, &it.nar, &tag, labels))
                .collect();
            let new_text = format!(
                "{}\n\n{}\n",
                txt.trim_end_matches('\n'),
                blocks.join("\n\n")
            );
            if !blocks.is_empty() {
                originals.insert(host.clone(), txt.clone());
            }
            if a.write && !blocks.is_empty() {
                atomic_write_normalized(&host, &new_text, &st.root).map_err(|ex| {
                    Abort::new(format!(
                        "[check] 写入失败：{}（{ex}）",
                        relpath(&host, &st.root)
                    ))
                })?;
                written.push(host.clone());
                post_assert(&host, &txt, &items, &blocks, &st.root, lib)?;
            }
            let rel = relpath(&host, &st.root).replace('\\', "/");
            let basename: String = {
                let b = host.file_name().and_then(|n| n.to_str()).unwrap_or("");
                b.chars().take(56).collect()
            };
            say!(
                "{:<58} +{:<3} total_refs={}",
                basename,
                blocks.len(),
                new_text.matches("<!-- ROW_MINE:").count()
            );
            total += blocks.len();
            if !blocks.is_empty() {
                hosts_written += 1;
            }
            for it in &items {
                log_rows.push(vec![
                    ("ts".into(), Value::from(ts.clone())),
                    ("db".into(), Value::from(lib.clone())),
                    (
                        "batch".into(),
                        Value::from(a.anchor.clone().unwrap_or_default()),
                    ),
                    (
                        "row_id".into(),
                        Value::from(it.pk.parse::<i64>().unwrap_or(0)),
                    ),
                    ("claim_id".into(), Value::from(it.claim_id.clone())),
                    ("target".into(), Value::from(rel.clone())),
                    ("block".into(), Value::from("ROW_MINE")),
                    ("kind".into(), Value::from(labels[&it.level].head.clone())),
                    ("level".into(), Value::from(it.level.clone())),
                    (
                        "note".into(),
                        Value::from(it.nar.trim().chars().take(80).collect::<String>()),
                    ),
                ]);
            }
        }
        Ok(())
    })();

    if let Err(e) = result {
        rollback(&originals, &written, &st.root);
        close_ledger(&mut ledger_fh, true);
        return Err(e);
    }
    say!("[assert] 新增锚点 {}／计划 {}", total, st.new_total);
    say!(
        "[done] 写入 {} 块／{} 宿主{}",
        total,
        hosts_written,
        if a.write {
            ""
        } else {
            "（dry-run 未写盘）"
        }
    );
    if let Some(fh) = ledger_fh.as_mut() {
        let mut buf = String::new();
        let mut injected = false;
        for r in &log_rows {
            LEDGER_ROWS_SEEN.fetch_add(1, Ordering::SeqCst);
            let fail_at = LEDGER_FAIL_AT.load(Ordering::SeqCst);
            if fail_at != 0 && LEDGER_ROWS_SEEN.load(Ordering::SeqCst) == fail_at {
                injected = true;
                break;
            }
            buf.push_str(&json_dump_ordered(r));
            buf.push('\n');
        }
        let werr: Option<std::io::Error> = if injected {
            Some(std::io::Error::other("injected ledger failure"))
        } else {
            fh.write_all(buf.as_bytes())
                .and_then(|_| fh.flush())
                .and_then(|_| fh.sync_all())
                .err()
        };
        if let Some(ex) = werr {
            rollback(&originals, &written, &st.root);
            let size_now = ledger
                .as_deref()
                .filter(|p| p.exists())
                .and_then(|p| fs::metadata(p).ok())
                .map(|m| m.len())
                .unwrap_or(0);
            close_ledger(&mut ledger_fh, true);
            if let Some(lp) = &ledger {
                if lp.exists() && ledger_size_before <= size_now {
                    match fs::OpenOptions::new().write(true).open(lp) {
                        Ok(f) => {
                            if f.set_len(ledger_size_before).is_ok() {
                                say!(
                                    "[rollback] 台账已截断回写前基线 {} B：{}",
                                    ledger_size_before,
                                    lp.display()
                                );
                            } else {
                                say!("[warn] 台账截断失败，请人工核对");
                            }
                        }
                        Err(e2) => say!("[warn] 台账截断失败，请人工核对：{e2}"),
                    }
                }
                if !ledger_existed
                    && lp.exists()
                    && fs::metadata(lp).map(|m| m.len()).unwrap_or(1) == 0
                {
                    let _ = fs::remove_file(lp);
                    say!(
                        "[cleanup]（失败路径）已删除被截断为空的本次新建台账：{}",
                        lp.display()
                    );
                }
            }
            return Err(Abort::new(format!(
                "[check] 台账写入失败并已回滚宿主：{}（{ex}）",
                ledger
                    .as_deref()
                    .map(|p| p.display().to_string())
                    .unwrap_or_default()
            )));
        }
        close_ledger(&mut ledger_fh, false);
        if !log_rows.is_empty() {
            say!(
                "ledger +{} → {}",
                log_rows.len(),
                ledger
                    .as_deref()
                    .map(|p| p.display().to_string())
                    .unwrap_or_default()
            );
        }
    }
    Ok(0)
}

fn json_dump_ordered(vals: &[(String, Value)]) -> String {
    let body: Vec<String> = vals
        .iter()
        .map(|(k, v)| format!("{}: {}", py_repr(k).replace('\'', "\""), json_val(v)))
        .collect();
    format!("{{{}}}", body.join(", "))
}

/// serde_json 紧凑输出（等效 json.dumps ensure_ascii=False 的值面）。
fn json_val(v: &Value) -> String {
    serde_json::to_string(v).unwrap_or_default()
}

fn post_assert(
    host: &Path,
    old_text: &str,
    items: &[Item],
    blocks: &[String],
    root: &Path,
    lib: &str,
) -> std::result::Result<(), Abort> {
    let now = read_raw(host).map_err(|e| Abort::new(format!("[check] 回读失败：{e}")))?;
    let rel = relpath(host, root);
    if now.starts_with('\u{feff}') || now.contains('\r') {
        return Err(Abort::new(format!("[check] 写后编码违规：{rel}")));
    }
    let prefix = format!("{}\n\n", old_text.trim_end_matches('\n'));
    if !now.starts_with(&prefix) {
        return Err(Abort::new(format!(
            "[check] 写后断言失败：{rel} 非 append-only（原内容前缀被改动）"
        )));
    }
    for blk in blocks {
        if !now.contains(blk.as_str()) {
            return Err(Abort::new(format!(
                "[check] 写后断块失败（块文本不可回读）：{rel}"
            )));
        }
    }
    let old_anchors: Vec<(String, String)> = anchor_re()
        .captures_iter(old_text)
        .map(|m| (m[1].to_string(), m[2].to_string()))
        .collect();
    let mut new_counts: BTreeMap<(String, String), usize> = BTreeMap::new();
    for m in anchor_re().captures_iter(&now) {
        *new_counts
            .entry((m[1].to_string(), m[2].to_string()))
            .or_insert(0) += 1;
    }
    for it in items {
        let n = new_counts
            .get(&(lib.to_string(), it.pk.clone()))
            .copied()
            .unwrap_or(0);
        if n != 1 {
            return Err(Abort::new(format!(
                "[check] 写后断言失败：{rel} 内 {lib}.messages.{} 出现 {n} 次（应恰 1）",
                it.pk
            )));
        }
    }
    let delta = new_counts.values().sum::<usize>() - old_anchors.len();
    if delta != blocks.len() {
        return Err(Abort::new(format!(
            "[check] 写后断言失败：{rel} 锚点增量 {delta}≠计划 {}",
            blocks.len()
        )));
    }
    Ok(())
}

fn rollback(originals: &BTreeMap<PathBuf, String>, written: &[PathBuf], root: &Path) {
    for host in written {
        match originals.get(host) {
            Some(orig) => match atomic_write(host, orig) {
                Ok(()) => say!("[rollback] 已还原 {}", relpath(host, root)),
                Err(ex) => say!("[rollback] 还原失败 {}：{ex}", relpath(host, root)),
            },
            None => say!("[rollback] 还原失败 {}：无原始副本", relpath(host, root)),
        }
    }
}

fn run_opts(a: &A) -> std::result::Result<i32, Abort> {
    let st = build_plan(a)?;
    if a.check_only {
        say!(
            "[check-only] 只读核查完成：计划 {} | 已存在 {} | 新增 {} | 未写盘",
            st.plan.len(),
            st.have,
            st.new_total
        );
        return Ok(0);
    }
    if st.plan.is_empty() {
        return Err(Abort::new(
            "[check] 计划为空（narr 全部未登记／映射缺失）——拒绝写入，零写入",
        ));
    }
    if a.write && a.anchor.is_none() {
        return Err(Abort::new(
            "[check] --write 须显式 --anchor（台账 batch 字段）",
        ));
    }
    do_write(&st, a)
}

// ── CLI ─────────────────────────────────────────────────────────────────

fn parse_args(repo: &Path, args: &[String]) -> std::result::Result<A, String> {
    let mut a = A {
        narr: String::new(),
        claim_map: None,
        outline_map: None,
        host_map: None,
        candidates: None,
        db: None,
        lib: None,
        root: "05-卷册大纲".into(),
        work: repo.to_string_lossy().to_string(),
        ledger: repo
            .join("script/_db_row_mining/supplement_log.jsonl")
            .to_string_lossy()
            .to_string(),
        allow_root: repo.to_string_lossy().to_string(),
        input_root: repo.to_string_lossy().to_string(),
        scan_root: None,
        allow_empty_scan: false,
        host: None,
        anchor: None,
        tag: None,
        ts: None,
        labels: "mail2d".into(),
        label_map: None,
        allow_narr_host: false,
        write: false,
        check_only: false,
        selftest: false,
        repo: repo.to_path_buf(),
    };
    let mut i = 0;
    while i < args.len() {
        let key = args[i].as_str();
        match key {
            "--narr" | "--claim-map" | "--outline-map" | "--host-map" | "--candidates" | "--db"
            | "--lib" | "--root" | "--work" | "--ledger" | "--allow-root" | "--input-root"
            | "--scan-root" | "--host" | "--anchor" | "--tag" | "--ts" | "--labels"
            | "--label-map" => {
                let v = match args.get(i + 1) {
                    Some(v) => v.clone(),
                    None => return Err(format!("argument {key}: expected one argument")),
                };
                match key {
                    "--narr" => a.narr = v,
                    "--claim-map" => a.claim_map = Some(v),
                    "--outline-map" => a.outline_map = Some(v),
                    "--host-map" => a.host_map = Some(v),
                    "--candidates" => a.candidates = Some(v),
                    "--db" => a.db = Some(v),
                    "--lib" => a.lib = Some(v),
                    "--root" => a.root = v,
                    "--work" => a.work = v,
                    "--ledger" => a.ledger = v,
                    "--allow-root" => a.allow_root = v,
                    "--input-root" => a.input_root = v,
                    "--scan-root" => a.scan_root = Some(v),
                    "--host" => a.host = Some(v),
                    "--anchor" => a.anchor = Some(v),
                    "--tag" => a.tag = Some(v),
                    "--ts" => a.ts = Some(v),
                    "--labels" => a.labels = v,
                    _ => a.label_map = Some(v),
                }
                i += 1;
            }
            "--allow-empty-scan" => a.allow_empty_scan = true,
            "--allow-narr-host" => a.allow_narr_host = true,
            "--write" => a.write = true,
            "--check-only" => a.check_only = true,
            "--selftest" => a.selftest = true,
            "-h" | "--help" => return Err(String::new()),
            other => return Err(format!("unrecognized arguments: {other}")),
        }
        i += 1;
    }
    Ok(a)
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let a = match parse_args(root, args) {
        Ok(a) => a,
        Err(msg) if msg.is_empty() => return Ok(ExitCode::SUCCESS),
        Err(msg) => {
            eprintln!("dbtool outline-writer: error: {msg}");
            return Ok(ExitCode::from(2));
        }
    };
    if a.selftest {
        return Ok(ExitCode::from(cmd_selftest(root) as u8));
    }
    if a.narr.is_empty() {
        eprintln!("[check] 缺少 --narr（或使用 --selftest）");
        return Ok(ExitCode::from(2));
    }
    if a.write && a.check_only {
        eprintln!("[check] --write 与 --check-only 互斥");
        return Ok(ExitCode::from(2));
    }
    match run_opts(&a) {
        Ok(c) => Ok(ExitCode::from(c as u8)),
        Err(ex) => {
            say!("{}", ex.0);
            Ok(ExitCode::from(2))
        }
    }
}

// ── 判据非空自检 ────────────────────────────────────────────────────────

fn cap_begin() {
    CAPTURE.with(|c| *c.borrow_mut() = Some(String::new()));
}

fn cap_end() -> String {
    CAPTURE.with(|c| c.borrow_mut().take().unwrap_or_default())
}

fn cmd_selftest(_repo: &Path) -> i32 {
    let ok = std::cell::Cell::new(true);
    let tmp = std::env::temp_dir().join(format!("outline_writer_st_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    let allow = tmp.join("allow");
    let outs = allow.join("05-卷册大纲");
    let chap = outs.join("第01卷-x").join("第001章-y");
    let sec = chap.join("001.1-z");
    let _ = fs::create_dir_all(&sec);
    let host_a = sec.join("001.1.1-a.md");
    let host_b = sec.join("001.1.2-b.md");
    let hostrel = "05-卷册大纲/第01卷-x/第001章-y/001.1-z/001.1.1-a.md";
    let _ = fs::write(&host_a, "正文 A。\n");
    let _ = fs::write(&host_b, "正文 B。\n");
    let inp = allow.join("_inputs");
    let _ = fs::create_dir_all(&inp);
    let n = 3;

    let write_inputs = |bad_key: bool, empty_narr: bool| {
        let mut cmap = serde_json::Map::new();
        for i in 1..=n {
            cmap.insert(
                (1000 + i).to_string(),
                serde_json::json!({
                    "claim_id": format!("CL-RM-{:06}", 900000 + i),
                    "hosts": [hostrel],
                    "lib": "stlib",
                }),
            );
        }
        let _ = fs::write(
            inp.join("claim_map.json"),
            serde_json::to_string_pretty(&Value::Object(cmap)).unwrap_or_default(),
        );
        let mut rows: Vec<String> = (1..=n)
            .map(|i| {
                format!(
                    "{}\t{}\t第 {} 条演练叙述，用于自检判据非空。",
                    1000 + i,
                    hostrel,
                    i
                )
            })
            .collect();
        if bad_key {
            rows.push(format!("9999999\t{hostrel}\t坏 key 演练叙述，claim 越界。"));
        }
        if empty_narr {
            if let Some(last) = rows.last_mut() {
                let pk = last.split('\t').next().unwrap_or("").to_string();
                *last = format!("{pk}\t{hostrel}\t");
            }
        }
        let _ = fs::write(inp.join("narr.tsv"), rows.join("\n") + "\n");
        let mut cands: Vec<String> = (1..=n)
            .map(|i| format!("{}|L4|第 {} 条演练候选摘要。", 1000 + i, i))
            .collect();
        if bad_key {
            cands.push("9999999|L4|坏 key 候选。".into());
        }
        let _ = fs::write(inp.join("candidates.txt"), cands.join("\n") + "\n");
    };

    let argv = |extra: &[String], kw: &[(&str, String)]| -> Vec<String> {
        let mut base: Vec<String> = [
            "--narr",
            &inp.join("narr.tsv").to_string_lossy(),
            "--claim-map",
            &inp.join("claim_map.json").to_string_lossy(),
            "--candidates",
            &inp.join("candidates.txt").to_string_lossy(),
            "--lib",
            "stlib",
            "--root",
            &outs.to_string_lossy(),
            "--work",
            &allow.to_string_lossy(),
            "--ledger",
            &allow.join("ledger.jsonl").to_string_lossy(),
            "--allow-root",
            &allow.to_string_lossy(),
            "--input-root",
            &allow.to_string_lossy(),
            "--anchor",
            "st_b001",
            "--ts",
            "2026-10-22",
        ]
        .iter()
        .map(|s| s.to_string())
        .collect();
        for x in extra {
            base.push(x.clone());
        }
        for (k, v) in kw {
            base.push(format!("--{}", k.replace('_', "-")));
            base.push(v.clone());
        }
        base
    };

    let run_case = |name: &str, args: Vec<String>, want_exit: i32, want_out: &[&str]| -> String {
        cap_begin();
        let code = match parse_args(&allow, &args) {
            Ok(a) => match run_opts(&a) {
                Ok(c) => c,
                Err(ex) => {
                    CAPTURE.with(|c| {
                        if let Some(buf) = &mut *c.borrow_mut() {
                            buf.push_str(&ex.0);
                            buf.push('\n');
                        }
                    });
                    2
                }
            },
            Err(_) => 2,
        };
        let out = cap_end();
        let hit = want_out.iter().all(|s| out.contains(s));
        if code != want_exit || !hit {
            ok.set(false);
            say!(
                "[selftest] {} FAIL（exit={} 期望 {}；缺失输出 {:?}）",
                name,
                code,
                want_exit,
                want_out
                    .iter()
                    .filter(|s| !out.contains(**s))
                    .collect::<Vec<_>>()
            );
        } else {
            say!("[selftest] {} PASS（exit={}）", name, code);
        }
        out
    };

    write_inputs(false, false);
    run_case(
        "T1 写入 +3",
        argv(&["--write".to_string()], &[]),
        0,
        &["[done] 写入 3 块／1 宿主", "ledger +3"],
    );
    let after1 = fs::read_to_string(&host_a).unwrap_or_default();
    if after1.matches("<!-- ROW_MINE:").count() != 3 {
        ok.set(false);
        say!(
            "[selftest] T1b 宿主块数=3 FAIL（实际 {}）",
            after1.matches("<!-- ROW_MINE:").count()
        );
    } else {
        say!("[selftest] T1b 宿主块数=3 PASS");
    }
    let o2 = run_case(
        "T2 幂等二跑 +0",
        argv(&["--write".to_string()], &[]),
        0,
        &["[plan] 计划 3 | 已存在 3", "[done] 写入 0 块／0 宿主"],
    );
    let o3 = run_case(
        "T3 三跑 +0",
        argv(&["--write".to_string()], &[]),
        0,
        &["[plan] 计划 3 | 已存在 3", "[done] 写入 0 块／0 宿主"],
    );
    if o2 == o3 && after1 == fs::read_to_string(&host_a).unwrap_or_default() {
        say!("[selftest] T4 幂等稳态（二跑≡三跑＋宿主字节不变）PASS");
    } else {
        ok.set(false);
        say!("[selftest] T4 幂等稳态 FAIL");
    }
    let before_bad = fs::read_to_string(&host_a).unwrap_or_default();
    write_inputs(true, false);
    run_case(
        "T5 坏 key（越界）→ exit 2",
        argv(&["--write".to_string()], &[]),
        2,
        &["pk 越界", "[abort] 坏件 1"],
    );
    if before_bad == fs::read_to_string(&host_a).unwrap_or_default() {
        say!("[selftest] T6 坏件零写入 PASS");
    } else {
        ok.set(false);
        say!("[selftest] T6 坏件零写入 FAIL");
    }
    write_inputs(false, true);
    run_case(
        "T7 空正文 → exit 2",
        argv(&["--write".to_string()], &[]),
        2,
        &["正文为空", "[abort] 坏件 1"],
    );
    write_inputs(false, false);
    run_case(
        "T8 台账越界 → exit 2",
        argv(
            &[
                "--write".to_string(),
                "--ledger".to_string(),
                tmp.join("escape.jsonl").to_string_lossy().to_string(),
            ],
            &[],
        ),
        2,
        &["路径越界"],
    );
    // T9 兄弟文件既有锚点：块级判据应识别
    {
        let mut f = fs::OpenOptions::new().append(true).open(&host_b).unwrap();
        let blk = make_block(
            "stlib",
            "1002",
            "CL-RM-900002",
            "L4",
            "占位叙述。",
            "2026-10-22 stlib 战线",
            &labels_for("mail2d"),
        );
        let _ = f.write_all(format!("{blk}\n\n").as_bytes());
    }
    let _ = fs::write(&host_a, "正文 A。\n");
    run_case(
        "T9 跨文件锚点判重（dry-run 新增 2）",
        argv(&[], &[]),
        0,
        &[
            "已存在 1（claim_id 不符 0；非权威文件命中 1）| 新增 2",
            "已存在锚点在非权威文件",
        ],
    );
    if fs::read_to_string(&host_a)
        .unwrap_or_default()
        .matches("ROW_MINE:")
        .count()
        == 0
    {
        say!("[selftest] T9b dry-run 零写入 PASS");
    } else {
        ok.set(false);
        say!("[selftest] T9b dry-run 零写入 FAIL");
    }
    // T10 claim_id 不符告警
    let _ = fs::write(
        &host_a,
        format!(
            "{}\n\n",
            make_block(
                "stlib",
                "1001",
                "CL-RM-111111",
                "L4",
                "异号叙述。",
                "2026-10-22 stlib 战线",
                &labels_for("mail2d")
            )
        ),
    );
    run_case(
        "T10 claim_id 不符告警",
        argv(&[], &[]),
        0,
        &[
            "[warn] 已存在锚点 claim_id 不符",
            "已存在 2（claim_id 不符 1；非权威文件命中 1）| 新增 1",
        ],
    );
    // T11 计划为空
    let _ = fs::write(
        inp.join("claim_map_gap.json"),
        serde_json::json!({
            "1001": {"claim_id": "CL-RM-900001", "hosts": [hostrel], "lib": "stlib"},
            "1003": {"claim_id": "CL-RM-900003", "hosts": [hostrel], "lib": "stlib"},
        })
        .to_string(),
    );
    let _ = fs::write(
        inp.join("narr_gap.tsv"),
        format!("1002\t{hostrel}\t批内未登记项（号段内、不在 claim_map）。\n"),
    );
    run_case(
        "T11 计划为空 → exit 2",
        argv(
            &[
                "--write".to_string(),
                "--narr".to_string(),
                inp.join("narr_gap.tsv").to_string_lossy().to_string(),
                "--claim-map".to_string(),
                inp.join("claim_map_gap.json").to_string_lossy().to_string(),
            ],
            &[],
        ),
        2,
        &["计划为空"],
    );
    // T12 CRLF 宿主 → 拒写
    let _ = fs::write(&host_a, "正文 A。\r\n第二行 A。\r\n");
    let before_crlf = fs::read(&host_a).unwrap_or_default();
    run_case(
        "T12 CRLF 宿主 → exit 2",
        argv(&["--write".to_string()], &[]),
        2,
        &["宿主编码违规"],
    );
    if fs::read(&host_a).unwrap_or_default() == before_crlf {
        say!("[selftest] T12b CRLF 宿主零写入 PASS");
    } else {
        ok.set(false);
        say!("[selftest] T12b CRLF 宿主零写入 FAIL");
    }
    // T13 台账不可写（指向目录）
    let _ = fs::write(&host_a, "正文 A。\n");
    let before_t13 = fs::read(&host_a).unwrap_or_default();
    run_case(
        "T13 台账不可写 → exit 2",
        argv(
            &[
                "--write".to_string(),
                "--ledger".to_string(),
                allow.to_string_lossy().to_string(),
            ],
            &[],
        ),
        2,
        &["台账不可写"],
    );
    if fs::read(&host_a).unwrap_or_default() == before_t13 {
        say!("[selftest] T13b 台账前置停摆零写入 PASS");
    } else {
        ok.set(false);
        say!("[selftest] T13b 台账前置停摆零写入 FAIL");
    }
    // T14 全角数字 pk
    let _ = fs::write(
        inp.join("narr_fullwidth.tsv"),
        format!("１００１\t{hostrel}\t全角数字 pk。\n"),
    );
    run_case(
        "T14 全角数字 pk → exit 2",
        argv(
            &[
                "--write".to_string(),
                "--narr".to_string(),
                inp.join("narr_fullwidth.tsv").to_string_lossy().to_string(),
            ],
            &[],
        ),
        2,
        &["pk 非数字"],
    );
    // T15 narr.path 未授权
    let cmap_nomap: Value = fs::read_to_string(inp.join("claim_map.json"))
        .ok()
        .and_then(|t| serde_json::from_str(&t).ok())
        .unwrap_or(Value::Null);
    let mut nm = serde_json::Map::new();
    if let Value::Object(m) = cmap_nomap {
        for (k, v) in m {
            nm.insert(k, serde_json::json!({"claim_id": v.get("claim_id").cloned().unwrap_or_default(), "lib": "stlib"}));
        }
    }
    let _ = fs::write(
        inp.join("claim_map_nomap.json"),
        Value::Object(nm).to_string(),
    );
    run_case(
        "T15 narr.path 未授权 → exit 2",
        argv(
            &[
                "--write".to_string(),
                "--claim-map".to_string(),
                inp.join("claim_map_nomap.json")
                    .to_string_lossy()
                    .to_string(),
            ],
            &[],
        ),
        2,
        &["宿主未解析"],
    );
    // T16 label-map 非 JSON
    let _ = fs::write(inp.join("labelmap_bad.json"), "not json {");
    run_case(
        "T16 label-map 非 JSON → exit 2",
        argv(
            &[
                "--label-map".to_string(),
                inp.join("labelmap_bad.json").to_string_lossy().to_string(),
            ],
            &[],
        ),
        2,
        &["非合法 JSON"],
    );
    // T17 scan-root 指文件
    run_case(
        "T17 scan-root 指文件 → exit 2",
        argv(
            &[
                "--scan-root".to_string(),
                inp.join("claim_map.json").to_string_lossy().to_string(),
            ],
            &[],
        ),
        2,
        &["--scan-root 不是目录"],
    );
    // T18 hosts 重复项去重
    let _ = fs::write(
        inp.join("claim_map_dup.json"),
        serde_json::json!({"1001": {"claim_id": "CL-RM-900001", "hosts": [hostrel, hostrel], "lib": "stlib"}}).to_string(),
    );
    let _ = fs::write(
        inp.join("narr_one.tsv"),
        format!("1001\t{hostrel}\t单条去重夹具叙述。\n"),
    );
    let before_t18 = fs::read_to_string(&host_a).unwrap_or_default();
    run_case(
        "T18 hosts 重复项去重（dry-run 新增 1）",
        argv(
            &[
                "--narr".to_string(),
                inp.join("narr_one.tsv").to_string_lossy().to_string(),
                "--claim-map".to_string(),
                inp.join("claim_map_dup.json").to_string_lossy().to_string(),
            ],
            &[],
        ),
        0,
        &["新增 1"],
    );
    if fs::read_to_string(&host_a).unwrap_or_default() == before_t18 {
        say!("[selftest] T18b dry-run 零写入 PASS");
    } else {
        ok.set(false);
        say!("[selftest] T18b dry-run 零写入 FAIL");
    }
    // T19 失败路径不留空台账
    let fresh_ledger = allow.join("fresh_ledger.jsonl");
    let _ = fs::remove_file(&fresh_ledger);
    let _ = fs::write(&host_a, "正文 A。\r\n");
    run_case(
        "T19 CRLF＋全新台账 → exit 2",
        argv(
            &[
                "--write".to_string(),
                "--ledger".to_string(),
                fresh_ledger.to_string_lossy().to_string(),
            ],
            &[],
        ),
        2,
        &["宿主编码违规"],
    );
    if !fresh_ledger.exists() {
        say!("[selftest] T19b 新建空台账已清理 PASS");
    } else {
        ok.set(false);
        say!("[selftest] T19b 新建空台账已清理 FAIL");
    }
    // T20 默认扫描面零锚 → warn
    let d2 = outs.join("第02卷-x").join("第002章-z").join("002.1-w");
    let _ = fs::create_dir_all(&d2);
    let host3 = d2.join("002.1.1-c.md");
    let host3rel = "05-卷册大纲/第02卷-x/第002章-z/002.1-w/002.1.1-c.md";
    let _ = fs::write(&host3, "正文 C（空扫描面）。\n");
    let _ = fs::write(
        inp.join("claim_map_ch2.json"),
        serde_json::json!({"2001": {"claim_id": "CL-RM-902001", "hosts": [host3rel], "lib": "stlib"}}).to_string(),
    );
    let _ = fs::write(
        inp.join("narr_ch2.tsv"),
        format!("2001\t{host3rel}\t空扫描面夹具叙述。\n"),
    );
    let _ = fs::write(
        inp.join("candidates_ch2.txt"),
        "2001|L4|空扫描面夹具候选。\n",
    );
    run_case(
        "T20 默认扫描面零锚 → warn",
        argv(
            &[
                "--narr".to_string(),
                inp.join("narr_ch2.tsv").to_string_lossy().to_string(),
                "--claim-map".to_string(),
                inp.join("claim_map_ch2.json").to_string_lossy().to_string(),
                "--candidates".to_string(),
                inp.join("candidates_ch2.txt").to_string_lossy().to_string(),
            ],
            &[],
        ),
        0,
        &["[warn] 有效判重集合内 0 个既有锚点而本批新增"],
    );
    // T21 显式空扫描面 → 拒写；--allow-empty-scan 放行
    let _ = fs::write(&host_a, "正文 A。\n");
    let empty_scan = allow.join("_empty_scan");
    let _ = fs::create_dir_all(&empty_scan);
    let before_t21 = fs::read_to_string(&host_a).unwrap_or_default();
    run_case(
        "T21 显式空扫描面 → exit 2",
        argv(
            &[
                "--scan-root".to_string(),
                empty_scan.to_string_lossy().to_string(),
                "--write".to_string(),
            ],
            &[],
        ),
        2,
        &["显式扫描面无对照，拒绝写入"],
    );
    if fs::read_to_string(&host_a).unwrap_or_default() == before_t21 {
        say!("[selftest] T21b 拒写零写入 PASS");
    } else {
        ok.set(false);
        say!("[selftest] T21b 拒写零写入 FAIL");
    }
    run_case(
        "T21c --allow-empty-scan 放行",
        argv(
            &[
                "--scan-root".to_string(),
                empty_scan.to_string_lossy().to_string(),
                "--allow-empty-scan".to_string(),
            ],
            &[],
        ),
        0,
        &["[warn] 有效判重集合内 0 个既有锚点而本批新增"],
    );
    // T22 台账中途失败 → 宿主回滚＋台账截断
    let _ = fs::write(&host_a, "正文 A。\n");
    let led_partial = allow.join("ledger_partial.jsonl");
    let _ = fs::write(&led_partial, "{\"pre\": 1}\n");
    let size_before = fs::metadata(&led_partial).map(|m| m.len()).unwrap_or(0);
    let before_t22 = fs::read(&host_a).unwrap_or_default();
    LEDGER_FAIL_AT.store(2, Ordering::SeqCst);
    LEDGER_ROWS_SEEN.store(0, Ordering::SeqCst);
    run_case(
        "T22 台账中途失败 → exit 2",
        argv(
            &[
                "--write".to_string(),
                "--ledger".to_string(),
                led_partial.to_string_lossy().to_string(),
            ],
            &[],
        ),
        2,
        &["台账写入失败并已回滚宿主", "台账已截断回写前基线"],
    );
    LEDGER_FAIL_AT.store(0, Ordering::SeqCst);
    let led_ok = fs::metadata(&led_partial).map(|m| m.len()).unwrap_or(0) == size_before
        && fs::read_to_string(&led_partial).unwrap_or_default() == "{\"pre\": 1}\n";
    let host_ok = fs::read(&host_a).unwrap_or_default() == before_t22;
    say!(
        "[selftest] T22b 台账截断＋宿主回滚 {}",
        if led_ok && host_ok { "PASS" } else { "FAIL" }
    );
    if !(led_ok && host_ok) {
        ok.set(false);
    }
    // T23 新建台账＋中途失败 → 不留 0 字节台账
    let _ = fs::write(&host_a, "正文 A。\n");
    let fresh2 = allow.join("ledger_fresh2.jsonl");
    let _ = fs::remove_file(&fresh2);
    let before_t23 = fs::read(&host_a).unwrap_or_default();
    LEDGER_FAIL_AT.store(2, Ordering::SeqCst);
    LEDGER_ROWS_SEEN.store(0, Ordering::SeqCst);
    run_case(
        "T23 新建台账中途失败 → exit 2",
        argv(
            &[
                "--write".to_string(),
                "--ledger".to_string(),
                fresh2.to_string_lossy().to_string(),
            ],
            &[],
        ),
        2,
        &["台账写入失败并已回滚宿主"],
    );
    LEDGER_FAIL_AT.store(0, Ordering::SeqCst);
    let gone = !fresh2.exists();
    let host_ok23 = fs::read(&host_a).unwrap_or_default() == before_t23;
    say!(
        "[selftest] T23b 新建空台账已清理＋宿主回滚 {}",
        if gone && host_ok23 { "PASS" } else { "FAIL" }
    );
    if !(gone && host_ok23) {
        ok.set(false);
    }
    // T24 入纲落盘归一：术语＋旧库名＋强制 LF（rollback 路径不受影响）
    let t24dir = tmp.join("t24");
    let _ = fs::create_dir_all(&t24dir);
    let t24 = t24dir.join("host.md");
    let _ = atomic_write_normalized(&t24, "基础系统 x\r\nfreebsd.db y\r\n", &tmp);
    let got24 = fs::read_to_string(&t24).unwrap_or_default();
    let t24_ok = !got24.contains("基础系统")
        && got24.contains("基本系统")
        && got24.contains("freebsd.duckdb")
        && !got24.contains("freebsd.db")
        && !got24.contains('\r');
    say!(
        "[selftest] T24 入纲落盘归一（术语＋库名＋LF） {}",
        if t24_ok { "PASS" } else { "FAIL" }
    );
    if !t24_ok {
        ok.set(false);
    }
    say!("[selftest] 合计 {}", if ok.get() { "PASS" } else { "FAIL" });
    let _ = fs::remove_dir_all(&tmp);
    if ok.get() { 0 } else { 1 }
}
