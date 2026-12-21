//! `dbtool audit-outline-landing` —— 大纲落地一致性门禁 L1–L19（第三十七件；替代 audit_outline_landing.py）。
//!
//! 对 `05-卷册大纲/` 落地树做 L1–L19 全量一致性审计：目录真值／映射台账／磁盘落点／派生件四者是否自洽。
//! 依赖映射台账（mapping.tsv／layout.tsv）的判据在映射基础设施未建时标 SKIP（不计 FAIL）。
//!
//! 用法：`dbtool audit-outline-landing [--root <大纲根>] [--map <映射层>] [--json] [--selftest] [--check]`。
//! 退出码 0＝无 FAIL（可能有 SKIP）；1＝至少一条 FAIL；2＝致命错误（根或派生件缺失）。
//! 依赖：regex、serde_json、sha2、walkdir（均已在工作区依赖内）；无 unsafe。

use anyhow::Result;
use regex::Regex;
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet};
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

type Tsv = BTreeMap<String, String>;

/// `--json` 汇总输出：字段声明序即输出键序（results,fail,skip），复刻 Python dict 插入序。
#[derive(serde::Serialize)]
struct JsonOut {
    results: Vec<Vec<String>>,
    fail: usize,
    skip: usize,
}

fn vol_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^第(\d{1,3})卷(?:-(?P<slug>.+))?$").unwrap())
}
fn ch_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^第(\d{1,3})章(?:-(?P<slug>.+))?$").unwrap())
}
fn sec_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^(\d{1,3})\.(\d{1,3})-(?P<slug>.+)$").unwrap())
}
fn sub_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^(\d{1,3})\.(\d{1,3})\.(\d{1,4})-(?P<slug>.+\.md)$").unwrap())
}

const NEEDS_MAPPING: [&str; 10] = [
    "L2", "L3", "L5", "L6", "L7", "L11", "L12", "L13", "L15", "L16",
];
const ILLEGAL_NAME: &str = "<>:\"/\\|?*`";
const C_N2: &str = "一二三四五六七八九十";

fn old3_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"0\d{2}\.\d{1,2}\.\d{1,4}").unwrap())
}
fn old2_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"0\d{2}\.\d{1,2}").unwrap())
}

/// 复刻 `(?<![\d.])…(?![\d.])` 前后界（regex crate 不支持环视）：裸匹配后手工核边界。
fn old_ref_has(text: &str, re: &Regex) -> bool {
    for m in re.find_iter(text) {
        let s = m.start();
        let e = m.end();
        let before_ok = s == 0 || {
            let ch = text[..s].chars().last().unwrap();
            !(ch.is_ascii_digit() || ch == '.')
        };
        let after_ok = e >= text.len() || {
            let ch = text[e..].chars().next().unwrap();
            !(ch.is_ascii_digit() || ch == '.')
        };
        if before_ok && after_ok {
            return true;
        }
    }
    false
}

fn read_raw(path: &Path) -> Vec<u8> {
    std::fs::read(path).unwrap_or_default()
}

/// utf-8-sig：剥离前导 BOM 并转字符串（无效字节 lossy）。
fn read_bom_strip(path: &Path) -> String {
    let b = read_raw(path);
    let b = if b.starts_with(&[0xEF, 0xBB, 0xBF]) {
        &b[3..]
    } else {
        &b[..]
    };
    String::from_utf8_lossy(b).into_owned()
}

fn read_lossy(path: &Path) -> String {
    match std::fs::read(path) {
        Ok(b) => String::from_utf8_lossy(&b).into_owned(),
        Err(_) => String::new(),
    }
}

/// 读 TSV（首行表头）；不存在返回 None。等价 csv.DictReader(delimiter="\t")。
fn read_tsv(path: &Path) -> Option<Vec<Tsv>> {
    if !path.is_file() {
        return None;
    }
    let text = read_bom_strip(path);
    let mut it = text.split('\n');
    let head = it.next().unwrap_or("").trim_end_matches('\r');
    let header: Vec<String> = head.split('\t').map(|c| c.to_string()).collect();
    let mut rows = Vec::new();
    for line in it {
        let line = line.trim_end_matches('\r');
        if line.is_empty() {
            continue;
        }
        let fields: Vec<&str> = line.split('\t').collect();
        let mut row = Tsv::new();
        for (i, h) in header.iter().enumerate() {
            if let Some(v) = fields.get(i) {
                row.insert(h.clone(), v.to_string());
            }
        }
        rows.push(row);
    }
    Some(rows)
}

/// 表头契约：缺列即致命（空文件同样受检）。返回 Err(()) 时已打印 FATAL。
fn need_cols(path: &Path, need: &[&str], name: &str) -> std::result::Result<(), ()> {
    if !path.is_file() {
        return Ok(());
    }
    let text = read_bom_strip(path);
    let head = text.split('\n').next().unwrap_or("");
    let cols: BTreeSet<String> = head
        .trim_end_matches(['\r'])
        .trim_end_matches('\n')
        .split('\t')
        .map(|c| c.trim().to_string())
        .filter(|c| !c.is_empty())
        .collect();
    let miss: Vec<String> = need
        .iter()
        .filter(|n| !cols.contains(**n))
        .map(|n| n.to_string())
        .collect();
    if !miss.is_empty() {
        let mut miss_sorted = miss.clone();
        miss_sorted.sort();
        let cols_sorted: Vec<String> = cols.into_iter().collect();
        println!(
            "FATAL {} 缺列：{:?}（实有 {:?}）",
            name, miss_sorted, cols_sorted
        );
        return Err(());
    }
    Ok(())
}

fn norm_status(rows: &mut Option<Vec<Tsv>>) {
    if let Some(rs) = rows {
        for r in rs.iter_mut() {
            let s = r
                .get("status")
                .cloned()
                .unwrap_or_default()
                .trim()
                .to_string()
                .to_uppercase();
            r.insert("status".to_string(), s);
        }
    }
}

fn norm(p: &str) -> String {
    p.replace('\\', "/")
}

fn dest_ok(root: &Path, rel: &str) -> bool {
    if rel.is_empty() {
        return false;
    }
    if rel.starts_with('/') || rel.starts_with('\\') || regex_drive(rel) {
        return false;
    }
    let n = norm(rel);
    if n == ".." || n.starts_with("../") || n.contains("/../") {
        return false;
    }
    if !root.join(rel).is_file() {
        if let Some(rest) = n.strip_prefix("05-卷册大纲/") {
            if root.join(rest).is_file() {
                return true;
            }
        }
        return false;
    }
    true
}

fn regex_drive(s: &str) -> bool {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^[A-Za-z]:").unwrap())
        .is_match(s)
}

fn dest_rel05(rel: &str) -> String {
    let n = norm(rel);
    if let Some(rest) = n.strip_prefix("05-卷册大纲/") {
        rest.to_string()
    } else {
        n
    }
}

fn strip_code(text: &str) -> String {
    let mut out: Vec<&str> = Vec::new();
    let mut fence = false;
    for ln in text.split('\n') {
        let s = ln.trim_start();
        if s.starts_with("```") || s.starts_with("~~~") {
            fence = !fence;
            continue;
        }
        if fence {
            continue;
        }
        out.push(ln);
    }
    let mut text = out.join("\n");
    text = Regex::new(r"(?s)<!--.*?-->")
        .unwrap()
        .replace_all(&text, "")
        .into_owned();
    text = Regex::new(r"(?m)^(?: {4,}|\t).*$")
        .unwrap()
        .replace_all(&text, "")
        .into_owned();
    text = Regex::new(r"`[^`]*`")
        .unwrap()
        .replace_all(&text, "")
        .into_owned();
    text = Regex::new(r"\]\([^)]*\)")
        .unwrap()
        .replace_all(&text, "]")
        .into_owned();
    text = Regex::new(r"https?://\S+")
        .unwrap()
        .replace_all(&text, "")
        .into_owned();
    text
}

struct Tree {
    vols: Vec<String>,
    chs: Vec<String>,
    secs: Vec<String>,
    subs: Vec<String>,
    anomalies: Vec<(String, String, String)>,
}

fn listdir_sorted(p: &Path) -> Vec<String> {
    let mut v: Vec<String> = std::fs::read_dir(p)
        .into_iter()
        .flatten()
        .flatten()
        .filter_map(|e| e.file_name().to_str().map(|s| s.to_string()))
        .collect();
    v.sort();
    v
}

fn join(parts: &[&str]) -> String {
    parts.join("/")
}

fn scan_tree(root: &Path) -> Tree {
    let mut t = Tree {
        vols: vec![],
        chs: vec![],
        secs: vec![],
        subs: vec![],
        anomalies: vec![],
    };
    for vname in listdir_sorted(root) {
        let vfull = root.join(&vname);
        if !vfull.is_dir() || !vol_re().is_match(&vname) {
            continue;
        }
        t.vols.push(vname.clone());
        for cname in listdir_sorted(&vfull) {
            let cfull = vfull.join(&cname);
            if is_tool_cache(&cname) {
                continue;
            }
            if cname == "00-总览.md" && cfull.is_file() {
                continue;
            }
            if !cfull.is_dir() {
                t.anomalies.push((
                    "vol_file".into(),
                    join(&[&vname, &cname]),
                    "卷层散件".into(),
                ));
                continue;
            }
            if !ch_re().is_match(&cname) {
                t.anomalies.push((
                    "vol_baddir".into(),
                    join(&[&vname, &cname]),
                    "卷层非章目录".into(),
                ));
                continue;
            }
            t.chs.push(join(&[&vname, &cname]));
            for sname in listdir_sorted(&cfull) {
                let sfull = cfull.join(&sname);
                if is_tool_cache(&sname) {
                    continue;
                }
                if !sfull.is_dir() {
                    t.anomalies.push((
                        "ch_file".into(),
                        join(&[&vname, &cname, &sname]),
                        "章层散件".into(),
                    ));
                    continue;
                }
                if !sec_re().is_match(&sname) {
                    t.anomalies.push((
                        "ch_baddir".into(),
                        join(&[&vname, &cname, &sname]),
                        "章层非节目录".into(),
                    ));
                    continue;
                }
                let sec_rel = join(&[&vname, &cname, &sname]);
                t.secs.push(sec_rel.clone());
                for f in listdir_sorted(&sfull) {
                    let ff = sfull.join(&f);
                    if is_tool_cache(&f) {
                        continue;
                    }
                    if ff.is_dir() {
                        t.anomalies.push((
                            "sec_dir".into(),
                            join(&[&sec_rel, &f]),
                            "节层子目录".into(),
                        ));
                        continue;
                    }
                    if f == ".gitkeep" {
                        continue;
                    }
                    if !sub_re().is_match(&f) {
                        t.anomalies.push((
                            "sec_file".into(),
                            join(&[&sec_rel, &f]),
                            "节层散件".into(),
                        ));
                        continue;
                    }
                    t.subs.push(join(&[&sec_rel, &f]));
                }
            }
        }
    }
    t
}

/// 工具缓存目录（如 Mimosa 的 hook-state）：被 .gitignore 忽略，不属大纲内容。
fn is_tool_cache(name: &str) -> bool {
    name == ".mimosa"
}

fn count_active(targets: &[Tsv]) -> (i64, i64, i64, i64, Vec<Tsv>) {
    let active: Vec<Tsv> = targets
        .iter()
        .filter(|r| r.get("status").map(|s| s == "ACTIVE").unwrap_or(false))
        .cloned()
        .collect();
    let mut nv = 0;
    let mut nc = 0;
    let mut ns = 0;
    let mut nss = 0;
    for r in &active {
        match r.get("level").map(|s| s.as_str()) {
            Some("vol") => nv += 1,
            Some("ch") => nc += 1,
            Some("sec") => ns += 1,
            Some("subsec") => nss += 1,
            _ => {}
        }
    }
    (nv, nc, ns, nss, active)
}

fn cn2int(s: &str) -> Option<i32> {
    if !s.is_empty() && s.chars().all(|c| c.is_ascii_digit()) {
        return s.parse().ok();
    }
    let idx = |c: char| C_N2.chars().position(|x| x == c).map(|i| i as i32 + 1);
    if let Some(i) = idx(s.chars().next()?) {
        if s.chars().count() == 1 {
            return Some(i);
        }
    }
    if s == "十" {
        return Some(10);
    }
    if let Some(rest) = s.strip_prefix('十') {
        return Some(10 + idx(rest.chars().next()?)?);
    }
    if s.contains('十') {
        let parts: Vec<&str> = s.splitn(2, '十').collect();
        let a = parts[0];
        let b = parts.get(1).copied().unwrap_or("");
        let ai = if a.is_empty() {
            Some(1)
        } else {
            a.chars().next().and_then(idx)
        };
        if let Some(ai) = ai {
            let bi = if b.is_empty() {
                Some(0)
            } else {
                b.chars().next().and_then(idx)
            };
            if let Some(bi) = bi {
                return Some(ai * 10 + bi);
            }
        }
    }
    None
}

fn outline_sub_keys(path: &Path) -> BTreeSet<(i32, i32, i32, i32)> {
    let mut keys = BTreeSet::new();
    let mut v: Option<i32> = None;
    let mv = Regex::new(r"^#\s*第\s*([一二三四五六七八九十]+)卷").unwrap();
    let ms = Regex::new(r"^  -\s+(\d{1,3})\.(\d{1,3})\.(\d{1,4})\s").unwrap();
    for raw in read_lossy(path).split('\n') {
        let line = raw.trim_end_matches('\r').trim_end().to_string();
        if line.trim().is_empty() {
            continue;
        }
        if line.starts_with("## ") {
            continue;
        }
        if line.starts_with("# ") {
            v = mv
                .captures(&line)
                .and_then(|c| cn2int(c.get(1).unwrap().as_str()));
            continue;
        }
        if let Some(c) = ms.captures(&line) {
            if let Some(v) = v {
                keys.insert((
                    v,
                    c.get(1).unwrap().as_str().parse().unwrap(),
                    c.get(2).unwrap().as_str().parse().unwrap(),
                    c.get(3).unwrap().as_str().parse().unwrap(),
                ));
            }
        }
    }
    keys
}

fn summary_sub_keys(path: &Path) -> BTreeSet<(i32, i32, i32, i32)> {
    let mut keys = BTreeSet::new();
    let mut v: Option<i32> = None;
    let mv = Regex::new(r"^第(\d{1,3})卷").unwrap();
    let ms = Regex::new(r"^(\d+)\.(\d+)\.(\d+)-").unwrap();
    for raw in read_lossy(path).split('\n') {
        let line = raw.trim_end_matches('\r');
        if line.trim().is_empty() {
            continue;
        }
        let indent = line.len() - line.trim_start_matches(' ').len();
        let mut s = line.trim();
        if let Some(rest) = s.strip_prefix("- ") {
            s = rest;
        }
        if indent == 0 {
            v = mv
                .captures(s)
                .and_then(|c| c.get(1).unwrap().as_str().parse().ok());
        } else if indent >= 12 {
            if let Some(c) = ms.captures(s) {
                if let Some(v) = v {
                    keys.insert((
                        v,
                        c.get(1).unwrap().as_str().parse().unwrap(),
                        c.get(2).unwrap().as_str().parse().unwrap(),
                        c.get(3).unwrap().as_str().parse().unwrap(),
                    ));
                }
            }
        }
    }
    keys
}

struct Check {
    no: String,
    verdict: &'static str,
    detail: String,
}

struct FatalErr;
type GR = std::result::Result<Vec<Check>, FatalErr>;

fn run_gate(root: &Path, mapdir: &Path) -> GR {
    if !root.is_dir() {
        println!("FATAL 大纲根不存在或不是目录：{}", root.display());
        return Err(FatalErr);
    }
    let mapdir = mapdir.to_path_buf();
    let targets_raw = read_tsv(&mapdir.join("targets.tsv"));
    let targets = match targets_raw {
        Some(t) => t,
        None => {
            println!(
                "FATAL 缺 {}/targets.tsv（目标注册表；先跑 outline_registry.py --write）",
                mapdir.display()
            );
            return Err(FatalErr);
        }
    };
    let mut mapping = read_tsv(&mapdir.join("mapping.tsv"));
    let layout = read_tsv(&mapdir.join("layout.tsv"));
    if need_cols(
        &mapdir.join("mapping.tsv"),
        &["source_id", "status"],
        "mapping.tsv",
    )
    .is_err()
    {
        return Err(FatalErr);
    }
    if need_cols(
        &mapdir.join("layout.tsv"),
        &["source_id", "dest_relpath"],
        "layout.tsv",
    )
    .is_err()
    {
        return Err(FatalErr);
    }
    norm_status(&mut mapping);
    if mapping.is_none() != layout.is_none() {
        println!(
            "FATAL 映射台账半损：mapping.tsv={}、layout.tsv={}（两件须同存同缺，防半损被判绿）",
            if mapping.is_some() { "在" } else { "缺" },
            if layout.is_some() { "在" } else { "缺" }
        );
        return Err(FatalErr);
    }
    let has_map = mapping.is_some() && layout.is_some();

    let tree = scan_tree(root);
    let mut targets_norm = targets.clone();
    for r in targets_norm.iter_mut() {
        let s = r
            .get("status")
            .cloned()
            .unwrap_or_default()
            .trim()
            .to_string()
            .to_uppercase();
        r.insert("status".to_string(), s);
    }
    let (nv, nc, ns, nss, active) = count_active(&targets_norm);
    let vols = &tree.vols;
    let chs = &tree.chs;
    let secs = &tree.secs;
    let subs = &tree.subs;
    let anomalies = &tree.anomalies;
    let mut res: Vec<Check> = Vec::new();

    // L1
    res.push(Check {
        no: "L1".into(),
        verdict: if (vols.len(), chs.len(), secs.len(), subs.len())
            == (nv as usize, nc as usize, ns as usize, nss as usize)
        {
            "PASS"
        } else {
            "FAIL"
        },
        detail: format!(
            "tree={}/{}/{}/{} targets={}/{}/{}/{}",
            vols.len(),
            chs.len(),
            secs.len(),
            subs.len(),
            nv,
            nc,
            ns,
            nss
        ),
    });

    let lay: BTreeMap<String, Tsv> = layout
        .clone()
        .unwrap_or_default()
        .into_iter()
        .filter_map(|r| r.get("source_id").cloned().map(|k| (k, r)))
        .collect();
    let confirmed: Vec<Tsv> = mapping
        .clone()
        .unwrap_or_default()
        .into_iter()
        .filter(|r| r.get("status").map(|s| s == "CONFIRMED").unwrap_or(false))
        .collect();

    // L2
    if !has_map {
        res.push(skip(
            "L2",
            "映射基础设施未建（mapping.tsv／layout.tsv 不存在）",
        ));
    } else {
        let mut miss = 0;
        for r in &confirmed {
            let rel = lay
                .get(&r.get("source_id").cloned().unwrap_or_default())
                .and_then(|x| x.get("dest_relpath").cloned())
                .unwrap_or_default();
            if !dest_ok(root, &rel) {
                miss += 1;
            }
        }
        res.push(Check {
            no: "L2".into(),
            verdict: if miss == 0 { "PASS" } else { "FAIL" },
            detail: format!("confirmed={} missing={}", confirmed.len(), miss),
        });
    }

    // design 台账
    let mut dsign: BTreeSet<(i32, i32, i32, i32)> = BTreeSet::new();
    let ddir = mapdir.join("design");
    if ddir.is_dir() {
        let mv = Regex::new(r"^V(\d{1,3})\.tsv$").unwrap();
        let mm = Regex::new(r"^V\d+\.(\d{1,3})\.(\d{1,3})\.(\d{1,4})$").unwrap();
        for fnm in listdir_sorted(&ddir) {
            let vn = match mv.captures(&fnm) {
                Some(c) => c.get(1).unwrap().as_str().parse::<i32>().unwrap(),
                None => continue,
            };
            let ldr = read_lossy(&ddir.join(&fnm));
            let mut lines = ldr.split('\n');
            let hdr: Vec<&str> = lines
                .next()
                .unwrap_or("")
                .trim_end_matches('\r')
                .split('\t')
                .collect();
            let ix = match hdr.iter().position(|h| *h == "subsection_id") {
                Some(i) => i,
                None => continue,
            };
            for ln in lines {
                let cells: Vec<&str> = ln.trim_end_matches('\r').split('\t').collect();
                if ix >= cells.len() {
                    continue;
                }
                if let Some(c) = mm.captures(cells[ix].trim()) {
                    dsign.insert((
                        vn,
                        c.get(1).unwrap().as_str().parse().unwrap(),
                        c.get(2).unwrap().as_str().parse().unwrap(),
                        c.get(3).unwrap().as_str().parse().unwrap(),
                    ));
                }
            }
        }
    }
    let is_design_sub = |rel: &str| -> bool {
        let mv = Regex::new(r"^第(\d{1,3})卷").unwrap();
        let ms = Regex::new(r"[/\\](\d{1,3})\.(\d{1,3})\.(\d{1,4})-").unwrap();
        let mv = mv.captures(rel);
        let ms = ms.captures(rel);
        if let (Some(mv), Some(ms)) = (mv, ms) {
            return dsign.contains(&(
                mv.get(1).unwrap().as_str().parse().unwrap(),
                ms.get(1).unwrap().as_str().parse().unwrap(),
                ms.get(2).unwrap().as_str().parse().unwrap(),
                ms.get(3).unwrap().as_str().parse().unwrap(),
            ));
        }
        false
    };
    let dest_md: Vec<PathBuf> = subs
        .iter()
        .filter(|p| !is_design_sub(p))
        .map(|p| root.join(p))
        .collect();

    // L3
    if !has_map {
        res.push(skip("L3", "映射基础设施未建"));
    } else {
        let mapped: BTreeSet<String> = confirmed
            .iter()
            .filter_map(|r| {
                let sid = r.get("source_id").cloned().unwrap_or_default();
                lay.get(&sid)
                    .map(|x| dest_rel05(&x.get("dest_relpath").cloned().unwrap_or_default()))
            })
            .collect();
        let extra = dest_md
            .iter()
            .filter(|p| !mapped.contains(&norm(&relpath(p, root))))
            .count();
        res.push(Check {
            no: "L3".into(),
            verdict: if extra == 0 { "PASS" } else { "FAIL" },
            detail: format!(
                "dest_md={} mapped={} extra={}",
                dest_md.len(),
                mapped.len(),
                extra
            ),
        });
    }

    // L4
    let mut h1bad = 0;
    let mut empty = 0;
    for p in subs.iter().map(|x| root.join(x)) {
        let base = p.file_name().and_then(|n| n.to_str()).unwrap_or("");
        let m = match sub_re().captures(base) {
            Some(c) => c,
            None => continue,
        };
        let content = read_lossy(&p);
        let lines: Vec<&str> = content.split('\n').collect();
        if lines.join("").trim().is_empty() {
            empty += 1;
            continue;
        }
        let mut start = 0;
        if !lines.is_empty() && lines[0].trim() == "---" {
            if let Some(off) = lines.iter().skip(1).position(|ln| ln.trim() == "---") {
                start = off + 2;
            }
        }
        let h1 = lines[start..]
            .iter()
            .find(|ln| ln.starts_with("# "))
            .copied()
            .unwrap_or("");
        let want = format!(
            "# {}.{}.{}",
            m.get(1).unwrap().as_str(),
            m.get(2).unwrap().as_str(),
            m.get(3).unwrap().as_str()
        );
        if !h1.starts_with(&want)
            || h1[want.len()..]
                .chars()
                .next()
                .map(|c| c.is_ascii_digit())
                .unwrap_or(false)
        {
            h1bad += 1;
        }
    }
    res.push(Check {
        no: "L4".into(),
        verdict: if h1bad == 0 && empty == 0 {
            "PASS"
        } else {
            "FAIL"
        },
        detail: format!(
            "subs={} h1/path mismatch={} empty={}",
            subs.len(),
            h1bad,
            empty
        ),
    });

    // L5/L16
    let mut unresolved: BTreeSet<String> = BTreeSet::new();
    if let Some(up) = read_tsv(&mapdir.join("ref-unresolved.tsv")) {
        for r in up {
            if let Some(s) = r.get("source_id") {
                if !s.is_empty() {
                    unresolved.insert(s.clone());
                }
            }
        }
    }
    let src_by_dest: BTreeMap<String, String> = confirmed
        .iter()
        .filter_map(|r| {
            let sid = r.get("source_id").cloned().unwrap_or_default();
            lay.get(&sid).map(|x| {
                (
                    dest_rel05(&x.get("dest_relpath").cloned().unwrap_or_default()),
                    sid,
                )
            })
        })
        .collect();
    let oldref_hits = |re: &Regex| -> Vec<String> {
        let mut hits = Vec::new();
        for p in &dest_md {
            let rel = norm(&relpath(p, root));
            let text = strip_code(&read_lossy(p));
            if old_ref_has(&text, re)
                && !src_by_dest
                    .get(&rel)
                    .map(|s| unresolved.contains(s))
                    .unwrap_or(false)
            {
                hits.push(rel);
            }
        }
        hits
    };
    if !has_map {
        res.push(skip("L5", "映射基础设施未建"));
        res.push(skip("L16", "映射基础设施未建"));
    } else {
        let h5 = oldref_hits(old3_re());
        res.push(Check {
            no: "L5".into(),
            verdict: if h5.is_empty() { "PASS" } else { "FAIL" },
            detail: format!("ledger={} unlisted old3={}", unresolved.len(), h5.len()),
        });
        let h16 = oldref_hits(old2_re());
        res.push(Check {
            no: "L16".into(),
            verdict: if h16.is_empty() { "PASS" } else { "FAIL" },
            detail: format!("ledger={} unlisted old2={}", unresolved.len(), h16.len()),
        });
    }

    // L6
    if !has_map {
        res.push(skip("L6", "映射基础设施未建"));
    } else {
        let mut seen: BTreeMap<String, Vec<String>> = BTreeMap::new();
        for p in &dest_md {
            let h = sha256_hex(&read_raw(p));
            seen.entry(h).or_default().push(relpath(p, root));
        }
        let dups = seen.values().filter(|v| v.len() > 1).count();
        res.push(Check {
            no: "L6".into(),
            verdict: if dups == 0 { "PASS" } else { "FAIL" },
            detail: format!("duplicate hash groups={}", dups),
        });
    }

    // L7
    if !has_map {
        res.push(skip("L7", "映射基础设施未建"));
    } else {
        let sp = root.join("SUMMARY.md");
        let summary = if sp.is_file() {
            read_lossy(&sp)
        } else {
            String::new()
        };
        let mut missline = 0;
        let mut emptydest = 0;
        for r in &confirmed {
            let rel = lay
                .get(&r.get("source_id").cloned().unwrap_or_default())
                .and_then(|x| x.get("dest_relpath").cloned())
                .unwrap_or_default();
            if rel.is_empty() {
                emptydest += 1;
                continue;
            }
            let n = norm(&rel);
            let parts: Vec<&str> = n.split('/').collect();
            let secdir = if parts.len() >= 2 {
                parts[parts.len() - 2]
            } else {
                ""
            };
            let pat = Regex::new(&format!(r"(?m)^\s*- {}\s*$", regex::escape(secdir))).unwrap();
            if !pat.is_match(&summary) {
                missline += 1;
            }
        }
        let ok = missline == 0 && emptydest == 0 && !summary.is_empty();
        res.push(Check {
            no: "L7".into(),
            verdict: if ok { "PASS" } else { "FAIL" },
            detail: format!(
                "summary={} confirmed={} missing={} emptydest={}",
                if summary.is_empty() {
                    "缺失"
                } else {
                    "存在"
                },
                confirmed.len(),
                missline,
                emptydest
            ),
        });
    }

    // L8
    let kwp = root.join("chapter_keywords.json");
    let mut sec_keys: BTreeSet<String> = BTreeSet::new();
    for r in &active {
        if r.get("level").map(|s| s == "sec").unwrap_or(false) {
            let vol = r.get("vol_no").and_then(|s| s.parse::<i64>().ok());
            let ch = r.get("ch_no").and_then(|s| s.parse::<i64>().ok());
            let secno = r
                .get("sec_no")
                .cloned()
                .unwrap_or_default()
                .trim()
                .to_string();
            if let (Some(vol), Some(ch)) = (vol, ch) {
                sec_keys.insert(format!("V{:02}-C{:03}-{}", vol, ch, secno));
            }
        }
    }
    if !kwp.is_file() {
        if nv == 0 && nc == 0 && ns == 0 {
            res.push(skip("L8", "空树且缺 chapter_keywords.json"));
        } else {
            res.push(Check {
                no: "L8".into(),
                verdict: "FAIL",
                detail: "缺 chapter_keywords.json".into(),
            });
        }
    } else {
        match serde_json::from_str::<Value>(&read_lossy(&kwp)) {
            Ok(doc) => {
                let meta = doc.get("meta").cloned().unwrap_or(Value::Null);
                let kset: BTreeSet<String> = doc
                    .get("sections")
                    .and_then(|v| v.as_object())
                    .map(|o| o.keys().cloned().collect())
                    .unwrap_or_default();
                let nsec = kset.len();
                let schema = meta.get("schema").and_then(|v| v.as_str()).unwrap_or("");
                let mv = meta.get("volumes").and_then(|v| v.as_i64());
                let mc = meta.get("chapters").and_then(|v| v.as_i64());
                let ms = meta.get("sections").and_then(|v| v.as_i64());
                let ok8 = schema == "theme-index/4"
                    && (mv, mc, ms) == (Some(nv), Some(nc), Some(ns))
                    && kset == sec_keys;
                res.push(Check {
                    no: "L8".into(),
                    verdict: if ok8 { "PASS" } else { "FAIL" },
                    detail: format!(
                        "schema={} meta={}/{}/{} keys={} keyset={} tree={}/{}/{}",
                        schema,
                        opt_i(mv),
                        opt_i(mc),
                        opt_i(ms),
                        nsec,
                        if kset == sec_keys { "同" } else { "异" },
                        nv,
                        nc,
                        ns
                    ),
                });
            }
            Err(e) => res.push(Check {
                no: "L8".into(),
                verdict: "FAIL",
                detail: format!("解析失败：{}", e),
            }),
        }
    }

    // L9
    let mut encbad = 0;
    for p in &dest_md {
        let b = read_raw(p);
        if b.starts_with(&[0xEF, 0xBB, 0xBF]) || b.windows(2).any(|w| w == b"\r\n") {
            encbad += 1;
        }
    }
    res.push(Check {
        no: "L9".into(),
        verdict: if encbad == 0 { "PASS" } else { "FAIL" },
        detail: format!("encoding bad={}", encbad),
    });

    // L10
    let l10_detail = if anomalies.is_empty() {
        "stray=0".to_string()
    } else {
        format!(
            "stray={}（首项：{} {}）",
            anomalies.len(),
            anomalies[0].1,
            anomalies[0].2
        )
    };
    res.push(Check {
        no: "L10".into(),
        verdict: if anomalies.is_empty() { "PASS" } else { "FAIL" },
        detail: l10_detail,
    });

    // L11
    if !has_map {
        res.push(skip("L11", "映射基础设施未建"));
    } else {
        let mut drift = 0;
        for r in layout.clone().unwrap_or_default() {
            let rel = r.get("dest_relpath").cloned().unwrap_or_default();
            if !dest_ok(root, &rel) {
                drift += 1;
            }
        }
        res.push(Check {
            no: "L11".into(),
            verdict: if drift == 0 { "PASS" } else { "FAIL" },
            detail: format!(
                "layout={} drift={}",
                layout.as_ref().map(|l| l.len()).unwrap_or(0),
                drift
            ),
        });
    }

    // L12
    if !has_map {
        res.push(skip("L12", "映射基础设施未建"));
    } else {
        let lost_ledger: BTreeSet<String> = read_tsv(&mapdir.join("target-lost.tsv"))
            .map(|rows| {
                rows.into_iter()
                    .filter_map(|r| r.get("source_id").cloned())
                    .collect()
            })
            .unwrap_or_default();
        let lost = mapping
            .clone()
            .unwrap_or_default()
            .into_iter()
            .filter(|r| {
                r.get("status").map(|s| s == "TARGET_LOST").unwrap_or(false)
                    && !lost_ledger.contains(&r.get("source_id").cloned().unwrap_or_default())
            })
            .count();
        res.push(Check {
            no: "L12".into(),
            verdict: if lost == 0 { "PASS" } else { "FAIL" },
            detail: format!("unlisted target_lost={} ledger={}", lost, lost_ledger.len()),
        });
    }

    // L13
    if !has_map {
        res.push(skip("L13", "映射基础设施未建"));
    } else {
        // 复刻 Python `{r.get("source_id") for r in rows}`：缺 source_id 列时集合含一个 None
        // （len 计 1，但真 sid 永不命中），故以 over_has_none 单列。
        let over_rows = read_tsv(&mapdir.join("path-overlong.tsv")).unwrap_or_default();
        let mut over_ledger: BTreeSet<String> = BTreeSet::new();
        let mut over_has_none = false;
        for rr in &over_rows {
            match rr.get("source_id").cloned() {
                Some(s) => {
                    over_ledger.insert(s);
                }
                None => over_has_none = true,
            }
        }
        let over_ledger_len = over_ledger.len() + usize::from(over_has_none);
        let mut over = 0;
        let mut badname = 0;
        for r in layout.clone().unwrap_or_default() {
            let rel = r.get("dest_relpath").cloned().unwrap_or_default();
            let n = norm(&rel);
            let unsafe_ = rel.is_empty()
                || rel.starts_with('/')
                || rel.starts_with('\\')
                || regex_drive(&rel)
                || n == ".."
                || n.starts_with("../")
                || n.contains("/../");
            if unsafe_ {
                badname += 1;
            } else {
                let base = Path::new(&rel)
                    .file_name()
                    .and_then(|n| n.to_str())
                    .unwrap_or("");
                if base.chars().any(|c| ILLEGAL_NAME.contains(c)) {
                    badname += 1;
                } else if root.join(dest_rel05(&rel)).to_string_lossy().len() > 260
                    && !over_ledger.contains(&r.get("source_id").cloned().unwrap_or_default())
                {
                    over += 1;
                }
            }
        }
        res.push(Check {
            no: "L13".into(),
            verdict: if over == 0 && badname == 0 {
                "PASS"
            } else {
                "FAIL"
            },
            detail: format!(
                "over260={} ledger={} badpath={}",
                over, over_ledger_len, badname
            ),
        });
    }

    // L14
    let mut keys: Vec<String> = Vec::new();
    let mut badnum = 0;
    for r in &active {
        if r.get("level").map(|s| s == "sec").unwrap_or(false) {
            let vol = r.get("vol_no").and_then(|s| s.parse::<i64>().ok());
            let ch = r.get("ch_no").and_then(|s| s.parse::<i64>().ok());
            let secno = r
                .get("sec_no")
                .cloned()
                .unwrap_or_default()
                .trim()
                .to_string();
            match (vol, ch) {
                (Some(vol), Some(ch)) if !secno.is_empty() => {
                    keys.push(format!("V{:02}-C{:03}-{}", vol, ch, secno))
                }
                _ => badnum += 1,
            }
        }
    }
    let mut counts: BTreeMap<String, usize> = BTreeMap::new();
    for k in &keys {
        *counts.entry(k.clone()).or_insert(0) += 1;
    }
    let dupk = counts.values().filter(|n| **n > 1).count();
    res.push(Check {
        no: "L14".into(),
        verdict: if dupk == 0 && badnum == 0 {
            "PASS"
        } else {
            "FAIL"
        },
        detail: format!(
            "active sec keys={} dup={} badnum={}",
            keys.len(),
            dupk,
            badnum
        ),
    });

    // L15
    if !has_map {
        res.push(skip("L15", "映射基础设施未建"));
    } else {
        let remap_ledger: BTreeMap<String, Tsv> = read_tsv(&mapdir.join("remap.tsv"))
            .map(|rows| {
                rows.into_iter()
                    .filter_map(|r| r.get("source_id").cloned().map(|k| (k, r)))
                    .collect()
            })
            .unwrap_or_default();
        let by_id: BTreeMap<String, Tsv> = targets_norm
            .iter()
            .filter_map(|r| r.get("node_id").cloned().map(|k| (k, r.clone())))
            .collect();
        let mut bad_succ = 0;
        let sep_re = Regex::new(r"[,;\s]+").unwrap();
        for row in remap_ledger.values() {
            let ids: Vec<String> = sep_re
                .split(row.get("successor_ids").cloned().unwrap_or_default().trim())
                .filter(|x| !x.is_empty())
                .map(|x| x.to_string())
                .collect();
            let bad = ids.is_empty()
                || ids.iter().any(|x| {
                    by_id
                        .get(x)
                        .and_then(|r2| r2.get("status"))
                        .map(|s| s != "ACTIVE")
                        .unwrap_or(true)
                });
            if bad {
                bad_succ += 1;
            }
        }
        let remap = mapping
            .clone()
            .unwrap_or_default()
            .into_iter()
            .filter(|r| {
                r.get("status").map(|s| s == "REMAP").unwrap_or(false)
                    && !remap_ledger.contains_key(&r.get("source_id").cloned().unwrap_or_default())
            })
            .count();
        res.push(Check {
            no: "L15".into(),
            verdict: if remap == 0 && bad_succ == 0 {
                "PASS"
            } else {
                "FAIL"
            },
            detail: format!(
                "unlisted remap={} ledger={} bad successors={}",
                remap,
                remap_ledger.len(),
                bad_succ
            ),
        });
    }

    // L17
    let mut both = 0;
    let mut nogk = 0;
    for rel in secs {
        let sp = root.join(rel);
        let names = listdir_sorted(&sp);
        let has_md = names.iter().any(|n| n.ends_with(".md"));
        let has_gk = names.iter().any(|n| n == ".gitkeep");
        if has_md && has_gk {
            both += 1;
        } else if !has_md && !has_gk {
            nogk += 1;
        }
    }
    res.push(Check {
        no: "L17".into(),
        verdict: if both == 0 && nogk == 0 {
            "PASS"
        } else {
            "FAIL"
        },
        detail: format!(
            "secs={} md+gitkeep={} empty_without_gitkeep={}",
            secs.len(),
            both,
            nogk
        ),
    });

    // L18
    let mut n_md = 0;
    let mut overname: Vec<(usize, String)> = Vec::new();
    for entry in walkdir::WalkDir::new(root).into_iter().flatten() {
        if !entry.file_type().is_file() {
            continue;
        }
        let fname = entry.file_name().to_string_lossy().to_string();
        if !fname.ends_with(".md") {
            continue;
        }
        n_md += 1;
        let nb = fname.len();
        if nb > 255 {
            overname.push((nb, norm(&relpath(entry.path(), root))));
        }
    }
    overname.sort_by_key(|x| std::cmp::Reverse(x.0));
    let l18_detail = if overname.is_empty() {
        format!("md={} over255=0", n_md)
    } else {
        format!(
            "md={} over255={} 首例={}B {}",
            n_md,
            overname.len(),
            overname[0].0,
            overname[0].1
        )
    };
    res.push(Check {
        no: "L18".into(),
        verdict: if overname.is_empty() { "PASS" } else { "FAIL" },
        detail: l18_detail,
    });

    // L19
    let outline_p = root.join("目录").join("data").join("outline.txt");
    let summary_p = root.join("SUMMARY.md");
    if !outline_p.exists() || !summary_p.exists() {
        res.push(skip(
            "L19",
            "outline.txt 或 SUMMARY.md 缺（四级三向不可判）",
        ));
    } else {
        let okeys = outline_sub_keys(&outline_p);
        let mut tkeys: BTreeSet<(i32, i32, i32, i32)> = BTreeSet::new();
        for rel in subs {
            let parts: Vec<&str> = rel.split('/').collect();
            if parts.len() < 4 {
                continue;
            }
            let mv = vol_re().captures(parts[0]);
            let mc = ch_re().captures(parts[1]);
            let mm = sub_re().captures(parts[3]);
            if let (Some(mv), Some(mc), Some(mm)) = (mv, mc, mm) {
                let _ = mc;
                tkeys.insert((
                    mv.get(1).unwrap().as_str().parse().unwrap(),
                    mm.get(1).unwrap().as_str().parse().unwrap(),
                    mm.get(2).unwrap().as_str().parse().unwrap(),
                    mm.get(3).unwrap().as_str().parse().unwrap(),
                ));
            }
        }
        let skeys = summary_sub_keys(&summary_p);
        let o_no_t: Vec<_> = okeys.difference(&tkeys).cloned().collect();
        let t_no_o: Vec<_> = tkeys.difference(&okeys).cloned().collect();
        let s_sym: BTreeSet<_> = skeys.symmetric_difference(&okeys).cloned().collect();
        let s_diff: Vec<_> = s_sym.into_iter().collect();
        let ok19 = okeys == tkeys && tkeys == skeys;
        let first = o_no_t.first().or(t_no_o.first()).or(s_diff.first());
        let l19_detail = if ok19 {
            format!(
                "outline={} tree={} summary={} ghost_row=0 orphan_md=0 summary_diff=0",
                okeys.len(),
                tkeys.len(),
                skeys.len()
            )
        } else {
            format!(
                "outline={} tree={} summary={} ghost_row={} orphan_md={} summary_diff={} 首例={}",
                okeys.len(),
                tkeys.len(),
                skeys.len(),
                o_no_t.len(),
                t_no_o.len(),
                s_diff.len(),
                first.map(|x| format!("({:?},)", x)).unwrap_or_default()
            )
        };
        res.push(Check {
            no: "L19".into(),
            verdict: if ok19 { "PASS" } else { "FAIL" },
            detail: l19_detail,
        });
    }

    // 按 L1..L19 顺序
    res.sort_by_key(|c| c.no[1..].parse::<usize>().unwrap_or(99));
    Ok(res)
}

fn opt_i(v: Option<i64>) -> String {
    match v {
        Some(x) => x.to_string(),
        None => "None".to_string(),
    }
}

fn skip(no: &str, reason: &str) -> Check {
    Check {
        no: no.to_string(),
        verdict: "SKIP",
        detail: reason.to_string(),
    }
}

fn sha256_hex(b: &[u8]) -> String {
    let mut h = Sha256::new();
    h.update(b);
    h.finalize().iter().map(|x| format!("{:02x}", x)).collect()
}

fn relpath(p: &Path, root: &Path) -> String {
    match p.strip_prefix(root) {
        Ok(r) => r.to_string_lossy().to_string(),
        Err(_) => p.to_string_lossy().to_string(),
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let mut outline_root = root.join("05-卷册大纲");
    let mut mapdir: Option<PathBuf> = None;
    let mut json = false;
    let mut selftest = false;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--selftest" => selftest = true,
            "--json" => json = true,
            "--check" => {}
            "--root" => {
                i += 1;
                if i < args.len() {
                    outline_root = PathBuf::from(&args[i]);
                }
            }
            "--map" => {
                i += 1;
                if i < args.len() {
                    mapdir = Some(PathBuf::from(&args[i]));
                }
            }
            _ => {}
        }
        i += 1;
    }
    if selftest {
        return Ok(ExitCode::from(selftest_impl() as u8));
    }
    let mapdir = mapdir.unwrap_or_else(|| outline_root.join("映射"));
    match run_gate(&outline_root, &mapdir) {
        Err(_) => Ok(ExitCode::from(2)),
        Ok(res) => {
            let fails = res.iter().filter(|c| c.verdict == "FAIL").count();
            let skips = res.iter().filter(|c| c.verdict == "SKIP").count();
            println!("{}", "=".repeat(72));
            println!("大纲落地一致性门禁 L1–L19");
            println!("{}", "=".repeat(72));
            for c in &res {
                println!("  {:<4} {:<4} {}", c.no, c.verdict, c.detail);
            }
            println!("{}", "-".repeat(72));
            println!(
                "合计 {} 条：PASS {}／FAIL {}／SKIP {}",
                res.len(),
                res.len().saturating_sub(fails).saturating_sub(skips),
                fails,
                skips
            );
            if json {
                let results: Vec<Vec<String>> = res
                    .iter()
                    .map(|c| vec![c.no.clone(), c.verdict.to_string(), c.detail.clone()])
                    .collect();
                let out = JsonOut {
                    results,
                    fail: fails,
                    skip: skips,
                };
                println!("{}", serde_json::to_string_pretty(&out).unwrap_or_default());
            }
            Ok(ExitCode::from(if fails > 0 { 1 } else { 0 }))
        }
    }
}

// ── 合成夹具与自检 ──
fn mk(path: &Path, text: &str) {
    if let Some(parent) = path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let _ = std::fs::write(path, text);
}

fn write_tsv(path: &Path, header: &[&str], rows: &[Vec<String>]) {
    if let Some(parent) = path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let mut s = header.join("\t");
    s.push('\n');
    for r in rows {
        s.push_str(&r.join("\t"));
        s.push('\n');
    }
    let _ = std::fs::write(path, s);
}

fn build_fixture(base: &Path) -> PathBuf {
    let root = base.join("05-卷册大纲");
    let mapdir = root.join("映射");
    let v1 = root.join("第01卷-合成甲");
    let v2 = root.join("第02卷-合成乙");
    mk(
        &v1.join("第1章-甲一/1.1-甲一节/1.1.1-甲一一.md"),
        "# 1.1.1 甲一一\n",
    );
    mk(
        &v1.join("第2章-甲二/2.1-甲二节/2.1.1-甲二一.md"),
        "# 2.1.1 甲二一\n",
    );
    mk(
        &v2.join("第1章-乙一/1.1-乙一节/1.1.1-乙一一.md"),
        "# 1.1.1 乙一一\n",
    );
    mk(&v2.join("第1章-乙一/1.2-乙一二节/.gitkeep"), "");
    let targets: Vec<Vec<String>> = [
        ("V-001", "vol", "", "1", "", ""),
        ("V-002", "vol", "", "2", "", ""),
        ("C-0001", "ch", "V-001", "1", "1", ""),
        ("C-0002", "ch", "V-001", "1", "2", ""),
        ("C-0003", "ch", "V-002", "2", "1", ""),
        ("S-000001", "sec", "C-0001", "1", "1", "1.1"),
        ("S-000002", "sec", "C-0002", "1", "2", "2.1"),
        ("S-000003", "sec", "C-0003", "2", "1", "1.1"),
        ("S-000004", "sec", "C-0003", "2", "1", "1.2"),
        ("SS-0000001", "subsec", "S-000001", "1", "1", "1.1.1"),
        ("SS-0000002", "subsec", "S-000002", "1", "2", "2.1.1"),
        ("SS-0000003", "subsec", "S-000003", "2", "1", "1.1.1"),
    ]
    .iter()
    .map(|r| {
        vec![
            r.0.to_string(),
            r.1.to_string(),
            r.2.to_string(),
            r.3.to_string(),
            r.4.to_string(),
            r.5.to_string(),
            "t".into(),
            "t".into(),
            "active".into(),
            "2026-10-23".into(),
            "2026-10-23".into(),
            "".into(),
        ]
    })
    .collect();
    write_tsv(
        &mapdir.join("targets.tsv"),
        &[
            "node_id",
            "level",
            "parent_id",
            "vol_no",
            "ch_no",
            "sec_no",
            "title",
            "path_title",
            "status",
            "first_seen",
            "last_seen",
            "renamed_from",
        ],
        &targets,
    );
    let srcs = [
        (
            "S-900001",
            "第01卷-合成甲/第1章-甲一/1.1-甲一节/1.1.1-甲一一.md",
            "CONFIRMED",
        ),
        (
            "S-900002",
            "第01卷-合成甲/第2章-甲二/2.1-甲二节/2.1.1-甲二一.md",
            "CONFIRMED",
        ),
        (
            "S-900003",
            "第02卷-合成乙/第1章-乙一/1.1-乙一节/1.1.1-乙一一.md",
            "CONFIRMED",
        ),
    ];
    let mrows: Vec<Vec<String>> = srcs
        .iter()
        .map(|r| vec![r.0.into(), r.1.into(), r.2.into()])
        .collect();
    write_tsv(
        &mapdir.join("mapping.tsv"),
        &["source_id", "source_relpath", "status"],
        &mrows,
    );
    let lrows: Vec<Vec<String>> = srcs.iter().map(|r| vec![r.0.into(), r.1.into()]).collect();
    write_tsv(
        &mapdir.join("layout.tsv"),
        &["source_id", "dest_relpath"],
        &lrows,
    );
    let summary = "# Summary\n\n- 第01卷-合成甲\n    - 第1章-甲一\n        - 1.1-甲一节\n                            - 1.1.1-甲一一.md\n    - 第2章-甲二\n        - 2.1-甲二节\n                            - 2.1.1-甲二一.md\n- 第02卷-合成乙\n    - 第1章-乙一\n        - 1.1-乙一节\n                            - 1.1.1-乙一一.md\n        - 1.2-乙一二节";
    mk(&root.join("SUMMARY.md"), &format!("{}\n", summary));
    mk(
        &root.join("目录/data/outline.txt"),
        "# 第一卷  合成甲\n> 本卷所书皆为形式主义化的重构。\n## 第 1 章 甲一\n- 1.1 甲一节\n  - 1.1.1 甲一一\n## 第 2 章 甲二\n- 2.1 甲二节\n  - 2.1.1 甲二一\n# 第二卷  合成乙\n## 第 1 章 乙一\n- 1.1 乙一节\n  - 1.1.1 乙一一\n",
    );
    let kw = serde_json::json!({
        "meta": {"schema": "theme-index/4", "volumes": 2, "chapters": 3, "sections": 4},
        "chapters": {},
        "sections": {"V01-C001-1.1": {}, "V01-C002-2.1": {}, "V02-C001-1.1": {}, "V02-C001-1.2": {}}
    });
    mk(
        &root.join("chapter_keywords.json"),
        &format!("{}\n", serde_json::to_string_pretty(&kw).unwrap()),
    );
    root
}

fn selftest_impl() -> i32 {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let base = std::env::temp_dir().join(format!("landing_gate_{}_{}", std::process::id(), nanos));
    let _ = std::fs::create_dir_all(&base);
    let mut ok: Vec<String> = Vec::new();
    let mut bad: Vec<String> = Vec::new();
    macro_rules! chk {
        ($name:expr, $cond:expr, $detail:expr) => {
            if $cond {
                ok.push(format!("{} {}", $name, $detail));
            } else {
                bad.push(format!("{} {}", $name, $detail));
            }
        };
    }
    let root = build_fixture(&base);
    let mp = root.join("映射");
    let g = || -> BTreeMap<String, (String, String)> {
        match run_gate(&root, &mp) {
            Ok(res) => res
                .into_iter()
                .map(|c| (c.no, (c.verdict.to_string(), c.detail)))
                .collect(),
            Err(_) => BTreeMap::new(),
        }
    };
    let r = g();
    let fails = r.values().filter(|v| v.0 == "FAIL").count();
    chk!("正例全 PASS", fails == 0, format!("{} 项 FAIL", fails));
    chk!(
        "L1–L19 齐 19 条",
        r.iter().filter(|(k, _)| k.starts_with('L')).count() == 19,
        ""
    );

    // L17 .md+.gitkeep 并存
    let gk = root.join("第01卷-合成甲/第1章-甲一/1.1-甲一节/.gitkeep");
    mk(&gk, "");
    chk!(
        "负向 L17 并存",
        g().get("L17").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    let _ = std::fs::remove_file(&gk);

    // L18 >255 字节
    let longname = format!("9.9.9-{}.md", "长".repeat(88));
    let p18 = root
        .join("第01卷-合成甲/第2章-甲二/2.1-甲二节")
        .join(&longname);
    mk(&p18, "# 9.9.9 长名\n");
    chk!(
        "负向 L18 超 255 字节",
        g().get("L18").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    let _ = std::fs::remove_file(&p18);

    // L19 幽灵小节行
    let op = root.join("目录/data/outline.txt");
    let orig = read_lossy(&op);
    mk(&op, &format!("{}  - 1.1.2 幽灵小节\n", orig));
    chk!(
        "负向 L19 幽灵行",
        g().get("L19").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&op, &orig);

    // L19 树缺 .md
    let miss = root.join("第02卷-合成乙/第1章-乙一/1.1-乙一节/1.1.1-乙一一.md");
    let _ = std::fs::rename(&miss, miss.with_extension("md.tmp"));
    chk!(
        "负向 L19 缺 .md",
        g().get("L19").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    let _ = std::fs::rename(miss.with_extension("md.tmp"), &miss);

    // L4 H1 不符
    let p4 = root.join("第01卷-合成甲/第2章-甲二/2.1-甲二节/2.1.1-甲二一.md");
    mk(&p4, "# 9.9.9 错号\n");
    chk!(
        "负向 L4 H1 不符",
        g().get("L4").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&p4, "# 2.1.1 甲二一\n");

    // L9 CRLF
    let p9 = root.join("第02卷-合成乙/第1章-乙一/1.1-乙一节/1.1.1-乙一一.md");
    let _ = std::fs::write(&p9, "# 1.1.1 乙一一\r\n");
    chk!(
        "负向 L9 CRLF",
        g().get("L9").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&p9, "# 1.1.1 乙一一\n");

    // L1 多一节
    mk(
        &root.join("第02卷-合成乙/第1章-乙一/1.3-多余节/.gitkeep"),
        "",
    );
    chk!(
        "负向 L1 计数不符",
        g().get("L1").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    let _ = std::fs::remove_dir_all(root.join("第02卷-合成乙/第1章-乙一/1.3-多余节"));

    // L3 多余 .md
    let extra = root.join("第01卷-合成甲/第1章-甲一/1.1-甲一节/1.1.2-多出.md");
    mk(&extra, "# 1.1.2 多出\n");
    chk!(
        "负向 L3 多余落点",
        g().get("L3").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    let _ = std::fs::remove_file(&extra);

    // L2 落点缺失
    let lay_path = mp.join("layout.tsv");
    let mut rows = read_tsv(&lay_path).unwrap_or_default();
    let mut grow: Vec<Vec<String>> = rows
        .iter()
        .map(|r| {
            vec![
                r.get("source_id").cloned().unwrap_or_default(),
                r.get("dest_relpath").cloned().unwrap_or_default(),
            ]
        })
        .collect();
    grow.push(vec![
        "S-900009".into(),
        "第01卷-合成甲/第1章-甲一/1.1-甲一节/1.1.9-缺.md".into(),
    ]);
    write_tsv(&lay_path, &["source_id", "dest_relpath"], &grow);
    let mpath = mp.join("mapping.tsv");
    let mrows = read_tsv(&mpath).unwrap_or_default();
    let mut gm: Vec<Vec<String>> = mrows
        .iter()
        .map(|r| {
            vec![
                r.get("source_id").cloned().unwrap_or_default(),
                r.get("source_relpath").cloned().unwrap_or_default(),
                r.get("status").cloned().unwrap_or_default(),
            ]
        })
        .collect();
    gm.push(vec![
        "S-900009".into(),
        "旧/缺.md".into(),
        "CONFIRMED".into(),
    ]);
    write_tsv(&mpath, &["source_id", "source_relpath", "status"], &gm);
    chk!(
        "负向 L2 落点缺失",
        g().get("L2").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    write_tsv(
        &lay_path,
        &["source_id", "dest_relpath"],
        &grow[..grow.len() - 1],
    );
    write_tsv(
        &mpath,
        &["source_id", "source_relpath", "status"],
        &gm[..gm.len() - 1],
    );
    rows.clear();

    // L5 旧三段号 / L5 日期
    let p5 = root.join("第01卷-合成甲/第1章-甲一/1.1-甲一节/1.1.1-甲一一.md");
    mk(&p5, "# 1.1.1 甲一一\n\n参见 005.2.1 旧节。\n");
    chk!(
        "负向 L5 旧三段号",
        g().get("L5").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&p5, "# 1.1.1 甲一一\n\n日期 2024.1.20 不应命中。\n");
    chk!(
        "负向 L5 日期不误判",
        g().get("L5").map(|v| v.0 == "PASS").unwrap_or(false),
        ""
    );

    // L16 旧二段号
    mk(&p5, "# 1.1.1 甲一一\n\n参见 003.8 旧节。\n");
    chk!(
        "负向 L16 旧二段号",
        g().get("L16").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&p5, "# 1.1.1 甲一一\n");

    // L6 重复内容
    let p6 = root.join("第01卷-合成甲/第2章-甲二/2.1-甲二节/2.1.1-甲二一.md");
    mk(&p6, "# 1.1.1 甲一一\n");
    chk!(
        "负向 L6 重复内容",
        g().get("L6").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&p6, "# 2.1.1 甲二一\n");

    // L12 TARGET_LOST
    let mrows2 = read_tsv(&mpath).unwrap_or_default();
    let mut gm2: Vec<Vec<String>> = mrows2
        .iter()
        .map(|r| {
            vec![
                r.get("source_id").cloned().unwrap_or_default(),
                r.get("source_relpath").cloned().unwrap_or_default(),
                r.get("status").cloned().unwrap_or_default(),
            ]
        })
        .collect();
    gm2.push(vec![
        "S-900010".into(),
        "旧/丢.md".into(),
        "TARGET_LOST".into(),
    ]);
    write_tsv(&mpath, &["source_id", "source_relpath", "status"], &gm2);
    chk!(
        "负向 L12 缺挂账",
        g().get("L12").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    write_tsv(
        &mpath,
        &["source_id", "source_relpath", "status"],
        &gm2[..gm2.len() - 1],
    );

    // L15 后继无效
    write_tsv(
        &mp.join("remap.tsv"),
        &["source_id", "successor_ids"],
        &[vec!["S-900001".into(), "S-不存在".into()]],
    );
    chk!(
        "负向 L15 后继无效",
        g().get("L15").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    let _ = std::fs::remove_file(mp.join("remap.tsv"));

    // L8 schema 不符
    mk(&root.join("chapter_keywords.json"), &format!("{}\n", serde_json::to_string_pretty(&serde_json::json!({"meta":{"schema":"theme-index/3","volumes":2,"chapters":3,"sections":4},"chapters":{},"sections":{}})).unwrap()));
    chk!(
        "负向 L8 schema 不符",
        g().get("L8").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );

    // L4 数字边界
    let p4b = root.join("第01卷-合成甲/第1章-甲一/1.1-甲一节/1.1.1-甲一一.md");
    mk(&p4b, "# 1.1.10 冒充\n");
    chk!(
        "负向 L4 数字边界",
        g().get("L4").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&p4b, "# 1.1.1 甲一一\n");
    // L4 空落点
    mk(&p4b, "");
    chk!(
        "负向 L4 空落点",
        g().get("L4").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&p4b, "# 1.1.1 甲一一\n");

    // L7 缺行不崩
    let rows7 = read_tsv(&lay_path).unwrap_or_default();
    let r7v: Vec<Vec<String>> = rows7
        .iter()
        .filter(|r| r.get("source_id").map(|s| s != "S-900002").unwrap_or(true))
        .map(|r| {
            vec![
                r.get("source_id").cloned().unwrap_or_default(),
                r.get("dest_relpath").cloned().unwrap_or_default(),
            ]
        })
        .collect();
    write_tsv(&lay_path, &["source_id", "dest_relpath"], &r7v);
    chk!(
        "负向 L7 缺行 FAIL 且不崩",
        g().get("L7").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    let r7all: Vec<Vec<String>> = rows7
        .iter()
        .map(|r| {
            vec![
                r.get("source_id").cloned().unwrap_or_default(),
                r.get("dest_relpath").cloned().unwrap_or_default(),
            ]
        })
        .collect();
    write_tsv(&lay_path, &["source_id", "dest_relpath"], &r7all);

    // L7 SUMMARY 空 / 缺节条目
    let sp = root.join("SUMMARY.md");
    let good_summary = read_lossy(&sp);
    mk(&sp, "");
    chk!(
        "负向 L7 SUMMARY 空",
        g().get("L7").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&sp, &good_summary);
    let cut: String = good_summary
        .split('\n')
        .filter(|ln| ln.trim() != "- 2.1-甲二节")
        .collect::<Vec<_>>()
        .join("\n");
    mk(&sp, &cut);
    chk!(
        "负向 L7 缺节条目",
        g().get("L7").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&sp, &good_summary);

    // L2/L11 空 dest
    let rows_e = read_tsv(&lay_path).unwrap_or_default();
    let re_v: Vec<Vec<String>> = rows_e
        .iter()
        .map(|r| {
            let sid = r.get("source_id").cloned().unwrap_or_default();
            if sid == "S-900001" {
                vec![sid, "".into()]
            } else {
                vec![sid, r.get("dest_relpath").cloned().unwrap_or_default()]
            }
        })
        .collect();
    write_tsv(&lay_path, &["source_id", "dest_relpath"], &re_v);
    let re = g();
    chk!(
        "负向 L2 空 dest",
        re.get("L2").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    chk!(
        "负向 L11 空 dest",
        re.get("L11").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    let rl_all: Vec<Vec<String>> = rows_e
        .iter()
        .map(|r| {
            vec![
                r.get("source_id").cloned().unwrap_or_default(),
                r.get("dest_relpath").cloned().unwrap_or_default(),
            ]
        })
        .collect();
    write_tsv(&lay_path, &["source_id", "dest_relpath"], &rl_all);

    // L11 漂移
    let mut rl_drift = rl_all.clone();
    rl_drift.push(vec![
        "S-900030".into(),
        "第01卷-合成甲/第1章-甲一/1.1-甲一节/1.1.8-无.md".into(),
    ]);
    write_tsv(&lay_path, &["source_id", "dest_relpath"], &rl_drift);
    chk!(
        "负向 L11 漂移",
        g().get("L11").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    write_tsv(&lay_path, &["source_id", "dest_relpath"], &rl_all);

    // L10 卷头放行 / 散件
    mk(&root.join("第01卷-合成甲/00-总览.md"), "# 卷头\n");
    chk!(
        "正向 L10 卷头 00-总览.md 放行",
        g().get("L10").map(|v| v.0 == "PASS").unwrap_or(false),
        ""
    );
    // 工具缓存（.mimosa）不属大纲内容，不得判 stray。
    let tool_dir = root.join("第01卷-合成甲/.mimosa/hook-status");
    let _ = std::fs::create_dir_all(&tool_dir);
    mk(&tool_dir.join("sess.json"), "{}\n");
    chk!(
        "正向 L10 工具缓存 .mimosa 放行",
        g().get("L10").map(|v| v.0 == "PASS").unwrap_or(false),
        ""
    );
    let _ = std::fs::remove_dir_all(root.join("第01卷-合成甲/.mimosa"));
    mk(&root.join("第01卷-合成甲/stray.txt"), "x\n");
    chk!(
        "负向 L10 卷层散件",
        g().get("L10").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    let _ = std::fs::remove_file(root.join("第01卷-合成甲/stray.txt"));
    let _ = std::fs::remove_file(root.join("第01卷-合成甲/00-总览.md"));

    // L13 非法名 / 超长
    let mut rl_bad = rl_all.clone();
    rl_bad.push(vec![
        "S-900031".into(),
        "第01卷-合成甲/第1章-甲一/1.1-甲一节/1.1.9-a*b.md".into(),
    ]);
    write_tsv(&lay_path, &["source_id", "dest_relpath"], &rl_bad);
    chk!(
        "负向 L13 非法字符",
        g().get("L13").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    let longdest = format!(
        "第01卷-合成甲/第1章-甲一/1.1-甲一节/{}.md",
        "超".repeat(200)
    );
    let mut rl_long = rl_all.clone();
    rl_long.push(vec!["S-900032".into(), longdest.clone()]);
    write_tsv(&lay_path, &["source_id", "dest_relpath"], &rl_long);
    chk!(
        "负向 L13 超长路径",
        g().get("L13").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    write_tsv(&lay_path, &["source_id", "dest_relpath"], &rl_all);
    write_tsv(
        &mp.join("path-overlong.tsv"),
        &["source_id"],
        &[vec!["S-900032".into()]],
    );
    write_tsv(&lay_path, &["source_id", "dest_relpath"], &rl_long);
    chk!(
        "正向 L13 已挂账豁免",
        g().get("L13").map(|v| v.0 == "PASS").unwrap_or(false),
        ""
    );
    write_tsv(&lay_path, &["source_id", "dest_relpath"], &rl_all);
    let _ = std::fs::remove_file(mp.join("path-overlong.tsv"));

    // L14 复合键重复 / 坏行
    let tp = mp.join("targets.tsv");
    let trows = read_tsv(&tp).unwrap_or_default();
    let tcols: Vec<String> = trows
        .first()
        .map(|r| r.keys().cloned().collect())
        .unwrap_or_default();
    let tc_ref: Vec<&str> = tcols.iter().map(|s| s.as_str()).collect();
    let trow_all: Vec<Vec<String>> = trows
        .iter()
        .map(|r| {
            tcols
                .iter()
                .map(|c| r.get(c).cloned().unwrap_or_default())
                .collect()
        })
        .collect();
    let mut dup_row = trows.clone();
    if dup_row.len() > 5 {
        dup_row[5].insert("node_id".into(), "S-000099".into());
    }
    let mut t14 = trow_all.clone();
    if trows.len() > 5 {
        let dr: Vec<String> = tcols
            .iter()
            .map(|c| dup_row[5].get(c).cloned().unwrap_or_default())
            .collect();
        t14.push(dr);
    }
    write_tsv(&tp, &tc_ref, &t14);
    chk!(
        "负向 L14 复合键重复",
        g().get("L14").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    let mut bad_row = trows.clone();
    let mut t14b = trow_all.clone();
    if bad_row.len() > 5 {
        bad_row[5].insert("node_id".into(), "S-000098".into());
        bad_row[5].insert("vol_no".into(), "".into());
        let dr: Vec<String> = tcols
            .iter()
            .map(|c| bad_row[5].get(c).cloned().unwrap_or_default())
            .collect();
        t14b.push(dr);
    }
    write_tsv(&tp, &tc_ref, &t14b);
    chk!(
        "负向 L14 坏行",
        g().get("L14").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    write_tsv(&tp, &tc_ref, &trow_all);

    // L15 REMAP 未挂账 / 后继空
    let mcols: Vec<String> = mrows2
        .first()
        .map(|r| r.keys().cloned().collect())
        .unwrap_or_default();
    let mc_ref: Vec<&str> = mcols.iter().map(|s| s.as_str()).collect();
    let mrow_all: Vec<Vec<String>> = mrows2
        .iter()
        .map(|r| {
            mcols
                .iter()
                .map(|c| r.get(c).cloned().unwrap_or_default())
                .collect()
        })
        .collect();
    let mut remap_row = mrows2.clone();
    let mut m15 = mrow_all.clone();
    if !remap_row.is_empty() {
        remap_row[0].insert("source_id".into(), "S-900040".into());
        remap_row[0].insert("status".into(), "REMAP".into());
        let dr: Vec<String> = mcols
            .iter()
            .map(|c| remap_row[0].get(c).cloned().unwrap_or_default())
            .collect();
        m15.push(dr);
    }
    write_tsv(&mpath, &mc_ref, &m15);
    chk!(
        "负向 L15 REMAP 未挂账",
        g().get("L15").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    write_tsv(
        &mp.join("remap.tsv"),
        &["source_id", "successor_ids"],
        &[vec!["S-900040".into(), "".into()]],
    );
    chk!(
        "负向 L15 后继为空",
        g().get("L15").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    let _ = std::fs::remove_file(mp.join("remap.tsv"));
    write_tsv(&mpath, &mc_ref, &mrow_all);

    // L8 键集不符
    mk(&root.join("chapter_keywords.json"), &format!("{}\n", serde_json::to_string_pretty(&serde_json::json!({"meta":{"schema":"theme-index/4","volumes":2,"chapters":3,"sections":4},"chapters":{},"sections":{"V01-C001-1.1":{},"V01-C002-2.1":{},"V02-C001-1.1":{},"V02-C001-9.9":{}}})).unwrap()));
    chk!(
        "负向 L8 键集不符",
        g().get("L8").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&root.join("chapter_keywords.json"), &format!("{}\n", serde_json::to_string_pretty(&serde_json::json!({"meta":{"schema":"theme-index/4","volumes":2,"chapters":3,"sections":4},"chapters":{},"sections":{"V01-C001-1.1":{},"V01-C002-2.1":{},"V02-C001-1.1":{},"V02-C001-1.2":{}}})).unwrap()));

    // L9 BOM
    let p9b = root.join("第01卷-合成甲/第1章-甲一/1.1-甲一节/1.1.1-甲一一.md");
    let _ = std::fs::write(
        &p9b,
        b"\xEF\xBB\xBF# 1.1.1 \xE7\x94\xB2\xE4\xB8\x80\xE4\xB8\x80\n",
    );
    chk!(
        "负向 L9 BOM",
        g().get("L9").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&p9b, "# 1.1.1 甲一一\n");

    // L17 空节缺 gitkeep
    let gk2 = root.join("第02卷-合成乙/第1章-乙一/1.2-乙一二节/.gitkeep");
    let _ = std::fs::remove_file(&gk2);
    chk!(
        "负向 L17 空节缺 gitkeep",
        g().get("L17").map(|v| v.0 == "FAIL").unwrap_or(false),
        ""
    );
    mk(&gk2, "");

    // L16 仅日期不误判
    mk(&p9b, "# 1.1.1 甲一一\n\n日期 2024.1.20。\n");
    chk!(
        "正向 L16 日期不误判",
        g().get("L16").map(|v| v.0 == "PASS").unwrap_or(false),
        ""
    );
    mk(&p9b, "# 1.1.1 甲一一\n");

    // L5 代码块豁免
    mk(&p9b, "# 1.1.1 甲一一\n\n```\n旧号 005.2.1 在代码里\n```\n");
    chk!(
        "正向 L5 代码块豁免",
        g().get("L5").map(|v| v.0 == "PASS").unwrap_or(false),
        ""
    );
    mk(&p9b, "# 1.1.1 甲一一\n");

    // 表头契约缺 status 致命
    let mcols3: Vec<String> = mrows2
        .first()
        .map(|r| r.keys().cloned().collect())
        .unwrap_or_default();
    let m2_head: Vec<String> = mcols3.iter().filter(|c| *c != "status").cloned().collect();
    let m2_ref: Vec<&str> = m2_head.iter().map(|s| s.as_str()).collect();
    let m2_rows: Vec<Vec<String>> = mrows2
        .iter()
        .map(|r| {
            m2_head
                .iter()
                .map(|c| r.get(c).cloned().unwrap_or_default())
                .collect()
        })
        .collect();
    write_tsv(&mpath, &m2_ref, &m2_rows);
    let fatal2 = run_gate(&root, &mp).is_err();
    chk!("表头契约 缺 status 致命", fatal2, "");
    write_tsv(&mpath, &mc_ref, &mrow_all);

    // 缺 mapping → SKIP，无 FAIL
    let good = serde_json::json!({"meta":{"schema":"theme-index/4","volumes":2,"chapters":3,"sections":4},"chapters":{},"sections":{"V01-C001-1.1":{},"V01-C002-2.1":{},"V02-C001-1.1":{},"V02-C001-1.2":{}}});
    mk(
        &root.join("chapter_keywords.json"),
        &format!("{}\n", serde_json::to_string_pretty(&good).unwrap()),
    );
    let src_rows = read_tsv(&mp.join("targets.tsv")).unwrap_or_default();
    let cols: Vec<String> = src_rows
        .first()
        .map(|r| r.keys().cloned().collect())
        .unwrap_or_default();
    let col_ref: Vec<&str> = cols.iter().map(|s| s.as_str()).collect();
    let src_all: Vec<Vec<String>> = src_rows
        .iter()
        .map(|r| {
            cols.iter()
                .map(|c| r.get(c).cloned().unwrap_or_default())
                .collect()
        })
        .collect();
    let _ = std::fs::remove_dir_all(&mp);
    let _ = std::fs::create_dir_all(&mp);
    write_tsv(&mp.join("targets.tsv"), &col_ref, &src_all);
    let r2s = run_gate(&root, &mp).unwrap_or_else(|_| Vec::new());
    let skips: BTreeSet<String> = r2s
        .iter()
        .filter(|c| c.verdict == "SKIP")
        .map(|c| c.no.clone())
        .collect();
    let dep_fails: Vec<String> = r2s
        .iter()
        .filter(|c| c.verdict == "FAIL" && NEEDS_MAPPING.contains(&c.no.as_str()))
        .map(|c| c.no.clone())
        .collect();
    let need_set: BTreeSet<String> = NEEDS_MAPPING.iter().map(|s| s.to_string()).collect();
    chk!(
        "缺 mapping → 依赖判据 SKIP",
        need_set.is_subset(&skips),
        format!("缺 {:?}", need_set.difference(&skips).collect::<Vec<_>>())
    );
    chk!(
        "缺 mapping → 依赖判据无 FAIL",
        dep_fails.is_empty(),
        format!("FAIL：{:?}", dep_fails)
    );
    chk!(
        "缺 mapping → 非依赖判据仍 PASS",
        r2s.iter().all(|c| c.verdict != "FAIL"),
        ""
    );

    let _ = std::fs::remove_dir_all(&base);
    println!("{}", "=".repeat(72));
    println!("audit_outline_landing --selftest");
    println!("{}", "=".repeat(72));
    for s in &ok {
        println!("  [PASS] {}", s);
    }
    for s in &bad {
        println!("  [FAIL] {}", s);
    }
    println!("{}", "-".repeat(72));
    println!("自检 {} 项，失败 {} 项", ok.len() + bad.len(), bad.len());
    if bad.is_empty() { 0 } else { 1 }
}
