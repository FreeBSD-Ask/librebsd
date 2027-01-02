//! `dbtool build-theme-index` —— 大纲主题词索引生成器（簇B；替代 `build_theme_index.py，G3`）。
//!
//! 扫描 `05-卷册大纲/` 四层树，按受控词表 `主题词表.json` 取词，生成 `chapter_keywords.json`
//! （theme-index/4）与 `theme_index.json`（theme-reverse/2）。写盘复用 `wo007_idempotency`。
//!
//! ⚠️ **浮点 parity 风险（用户 2026-12-05 批准“先试全量 + `--deep` 实测定成败”）**：IDF 权重用
//! `f64::ln`（≈Python `math.log`/平台 libm）。近分并列时排序可能与 Python 差 1 ULP → 选词漂移。
//! 成败由真实树 `--check --deep`（Rust 重算 vs Python 磁盘）逐字节实测；失败即 §6.8.3 回退 + ADR。
//!
//! 退出码：0 通过；1 漂移/校验失败；2 致命（Fatal）。

use regex::Regex;
use sha2::{Digest, Sha256};
use std::collections::{HashMap, HashSet};
use std::path::Path;
use std::process::ExitCode;

use anyhow::Result;

const TREE: &str = "05-卷册大纲";
pub(crate) const KW: &str = "chapter_keywords.json";
pub(crate) const REV: &str = "theme_index.json";
pub(crate) const SCHEMA_KW: &str = "theme-index/4";
pub(crate) const SCHEMA_REV: &str = "theme-reverse/2";
pub(crate) const VOCAB: &str = "00-编纂规则与格式规范/01-规则/脚本与命令/主题词表.json";

pub(crate) const MIN_T: i64 = 3;
pub(crate) const MAX_T: i64 = 6;
pub(crate) const META_MIN: i64 = 1;
pub(crate) const META_MAX: i64 = 3;
const MAX_TECH: usize = 8;
const MAX_PROJ: usize = 3;
const MAX_BODY_COUNT: i64 = 10;
const TRIM_RATIO: f64 = 0.12;
pub(crate) const META_DOMAIN: &str = "TH-HIS-000";

#[derive(Debug)]
pub(crate) struct Fatal(pub String);

// ------------------------------------------------------------------ 纯 Rust SHA1（无 dep、无 unsafe）
pub(crate) fn sha1_hex(data: &[u8]) -> String {
    let mut h: [u32; 5] = [
        0x6745_2301,
        0xEFCD_AB89,
        0x98BA_DCFE,
        0x1032_5476,
        0xC3D2_E1F0,
    ];
    let ml = (data.len() as u64).saturating_mul(8);
    let mut msg = data.to_vec();
    msg.push(0x80);
    while msg.len() % 64 != 56 {
        msg.push(0);
    }
    msg.extend_from_slice(&ml.to_be_bytes());
    for chunk in msg.chunks(64) {
        let mut w = [0u32; 80];
        for i in 0..16 {
            w[i] = u32::from_be_bytes([
                chunk[i.saturating_mul(4)],
                chunk[i.saturating_mul(4).saturating_add(1)],
                chunk[i.saturating_mul(4).saturating_add(2)],
                chunk[i.saturating_mul(4).saturating_add(3)],
            ]);
        }
        for i in 16..80 {
            w[i] = (w[i.saturating_sub(3)]
                ^ w[i.saturating_sub(8)]
                ^ w[i.saturating_sub(14)]
                ^ w[i.saturating_sub(16)])
            .rotate_left(1);
        }
        let (mut a, mut b, mut c, mut d, mut e) = (h[0], h[1], h[2], h[3], h[4]);
        for (i, &wi) in w.iter().enumerate() {
            let (f, k) = match i {
                0..=19 => ((b & c) | ((!b) & d), 0x5A82_7999u32),
                20..=39 => (b ^ c ^ d, 0x6ED9_EBA1),
                40..=59 => ((b & c) | (b & d) | (c & d), 0x8F1B_BCDC),
                _ => (b ^ c ^ d, 0xCA62_C1D6),
            };
            let tmp = a
                .rotate_left(5)
                .wrapping_add(f)
                .wrapping_add(e)
                .wrapping_add(k)
                .wrapping_add(wi);
            e = d;
            d = c;
            c = b.rotate_left(30);
            b = a;
            a = tmp;
        }
        h[0] = h[0].wrapping_add(a);
        h[1] = h[1].wrapping_add(b);
        h[2] = h[2].wrapping_add(c);
        h[3] = h[3].wrapping_add(d);
        h[4] = h[4].wrapping_add(e);
    }
    let mut s = String::with_capacity(40);
    for x in &h {
        s.push_str(&format!("{x:08x}"));
    }
    s
}

pub(crate) fn sha256_hex(data: &[u8]) -> String {
    let d = Sha256::digest(data);
    let mut s = String::with_capacity(64);
    for b in d {
        s.push_str(&format!("{b:02x}"));
    }
    s
}

// ------------------------------------------------------------------ JVal 访问器与 Python indent 序列化
use crate::embed::JVal;

pub(crate) fn as_obj(v: &JVal) -> Option<&Vec<(String, JVal)>> {
    if let JVal::Obj(o) = v { Some(o) } else { None }
}
pub(crate) fn as_obj_mut(v: &mut JVal) -> Option<&mut Vec<(String, JVal)>> {
    if let JVal::Obj(o) = v { Some(o) } else { None }
}
pub(crate) fn as_arr(v: &JVal) -> Option<&Vec<JVal>> {
    if let JVal::Arr(a) = v { Some(a) } else { None }
}
pub(crate) fn as_str(v: &JVal) -> Option<&str> {
    if let JVal::Str(s) = v { Some(s) } else { None }
}
pub(crate) fn as_int(v: &JVal) -> Option<i64> {
    if let JVal::Int(i) = v { Some(*i) } else { None }
}
pub(crate) fn as_bool(v: &JVal) -> Option<bool> {
    if let JVal::Bool(b) = v {
        Some(*b)
    } else {
        None
    }
}
pub(crate) fn obj_get<'a>(o: &'a [(String, JVal)], k: &str) -> Option<&'a JVal> {
    o.iter().find(|(kk, _)| kk == k).map(|(_, v)| v)
}

/// 复刻 `json.dumps(ensure_ascii=False, indent=N)`：逐字节。
pub(crate) fn py_dumps_indent(v: &JVal, indent: usize) -> String {
    let mut out = String::new();
    ser(v, 0, indent, &mut out);
    out
}
fn pad(out: &mut String, level: usize, indent: usize) {
    for _ in 0..(level.saturating_mul(indent)) {
        out.push(' ');
    }
}
fn ser(v: &JVal, level: usize, indent: usize, out: &mut String) {
    match v {
        JVal::Null => out.push_str("null"),
        JVal::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
        JVal::Int(i) => out.push_str(&i.to_string()),
        JVal::Float(f) => out.push_str(&format!("{f}")),
        JVal::Str(s) => out.push_str(&py_str(s)),
        JVal::Arr(a) => {
            if a.is_empty() {
                out.push_str("[]");
            } else {
                out.push_str("[\n");
                for (i, item) in a.iter().enumerate() {
                    if i > 0 {
                        out.push_str(",\n");
                    }
                    pad(out, level.saturating_add(1), indent);
                    ser(item, level.saturating_add(1), indent, out);
                }
                out.push('\n');
                pad(out, level, indent);
                out.push(']');
            }
        }
        JVal::Obj(o) => {
            if o.is_empty() {
                out.push_str("{}");
            } else {
                out.push_str("{\n");
                for (i, (k, val)) in o.iter().enumerate() {
                    if i > 0 {
                        out.push_str(",\n");
                    }
                    pad(out, level.saturating_add(1), indent);
                    out.push_str(&py_str(k));
                    out.push_str(": ");
                    ser(val, level.saturating_add(1), indent, out);
                }
                out.push('\n');
                pad(out, level, indent);
                out.push('}');
            }
        }
    }
}
fn py_str(s: &str) -> String {
    let mut out = String::with_capacity(s.len().saturating_add(2));
    out.push('"');
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\u{0008}' => out.push_str("\\b"),
            '\u{000C}' => out.push_str("\\f"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

// ------------------------------------------------------------------ 正则
macro_rules! re_once {
    ($name:ident, $pat:expr) => {
        fn $name() -> &'static Regex {
            use std::sync::OnceLock;
            static R: OnceLock<Regex> = OnceLock::new();
            R.get_or_init(|| Regex::new($pat).unwrap())
        }
    };
}
re_once!(vol_re, r"^第(\d{1,3})卷");
re_once!(ch_re, r"^第(\d{1,3})章(?:-(.+))?$");
re_once!(sec_re, r"^(\d{1,3})\.(\d{1,3})-(.+)$");
re_once!(sub_re, r"^(\d{1,3})\.(\d{1,3})\.(\d{1,4})-(.+)\.md$");
re_once!(h1_re, r"(?s)^#\s+(?:\d+(?:\.\d+){0,2}\s*)?(.*)$");
re_once!(
    yd_re,
    r"(?s)\*\*要点\*\*\s*[：:]\s*(.*?)(?:\n\s*\n|\n\s*\*\*|$)"
);
re_once!(lat_re, r"[A-Za-z][A-Za-z0-9.+_-]*");
re_once!(auto_run_re, r"[一-鿿]{2,6}");
re_once!(ch_key_re, r"^V(\d+)-C(\d+)$");
re_once!(sec_key_re, r"^V(\d+)-C(\d+)-(\d+)\.(\d+)$");
re_once!(sub_key_re, r"^V(\d+)-C(\d+)-(\d+)\.(\d+)\.(\d+)$");
re_once!(
    his_title_re,
    "史料|证据|叙事|采访|编纂|书目|索引|元数据|方法论|史学|哲学|反思|形式主义|辩证|自反|争议|传说"
);

// ------------------------------------------------------------------ 词表加载
pub(crate) fn load_vocab(path: &Path) -> Result<(JVal, String), Fatal> {
    if !path.is_file() {
        return Err(Fatal(format!("词表不存在：{}", path.display())));
    }
    let raw = std::fs::read(path).map_err(|e| Fatal(format!("读词表失败：{e}")))?;
    let text = String::from_utf8_lossy(&raw);
    let doc = crate::embed::parse_json(&text).map_err(|e| Fatal(format!("词表解析失败：{e}")))?;
    let schema = as_obj(&doc)
        .and_then(|o| obj_get(o, "schema"))
        .and_then(as_str)
        .unwrap_or("");
    if schema != "theme-vocab/1" {
        return Err(Fatal(format!("词表 schema 不符：{schema:?}")));
    }
    Ok((doc, sha256_hex(&raw)))
}

// ------------------------------------------------------------------ 树扫描
struct Sub {
    key: String,
    slug: String,
    rel: String,
    path: String,
    title: String,
}
struct Sec {
    key: String,
    m: i64,
    slug: String,
    subs: Vec<Sub>,
}
struct Ch {
    key: String,
    slug: String,
    first: bool,
    last: bool,
    sections: Vec<Sec>,
}
struct Vol {
    name: String,
    chapters: Vec<Ch>,
}
struct Volumes(Vec<Vol>);

fn h1_title(path: &Path, fallback: &str) -> String {
    if let Ok(text) = std::fs::read_to_string(path) {
        for ln in text.split('\n') {
            let s = ln.trim_end_matches(['\n', '\r']);
            if s.trim().is_empty() {
                continue;
            }
            if let Some(rest) = s.strip_prefix("# ") {
                if let Some(c) = h1_re().captures(rest) {
                    let t = c[1].trim();
                    return if t.is_empty() {
                        fallback.to_string()
                    } else {
                        t.to_string()
                    };
                }
                let t = rest.trim();
                return if t.is_empty() {
                    fallback.to_string()
                } else {
                    t.to_string()
                };
            }
            break;
        }
    }
    fallback.to_string()
}

fn scan_tree(root: &Path) -> Result<Volumes, Fatal> {
    if !root.is_dir() {
        return Err(Fatal(format!("大纲树不存在：{}", root.display())));
    }
    let mut vnames: Vec<String> = std::fs::read_dir(root)
        .map_err(|e| Fatal(format!("读树失败：{e}")))?
        .flatten()
        .map(|e| e.file_name().to_string_lossy().into_owned())
        .filter(|n| root.join(n).is_dir() && vol_re().is_match(n))
        .collect();
    vnames.sort();
    let mut vols = Vec::new();
    for vname in vnames {
        let vnum: i64 = vol_re().captures(&vname).unwrap()[1].parse().unwrap();
        let vdir = root.join(&vname);
        let mut chdirs: Vec<String> = std::fs::read_dir(&vdir)
            .map_err(|e| Fatal(format!("读卷失败：{e}")))?
            .flatten()
            .map(|e| e.file_name().to_string_lossy().into_owned())
            .filter(|d| vdir.join(d).is_dir() && ch_re().is_match(d))
            .collect();
        chdirs.sort_by_key(|x| ch_re().captures(x).unwrap()[1].parse::<i64>().unwrap());
        let mut chapters = Vec::new();
        for (ci, cname) in chdirs.iter().enumerate() {
            let m = ch_re().captures(cname).unwrap();
            let chnum: i64 = m[1].parse().unwrap();
            let slug = m.get(2).map_or("", |x| x.as_str()).to_string();
            let cdir = vdir.join(cname);
            let mut secdirs: Vec<String> = std::fs::read_dir(&cdir)
                .map_err(|e| Fatal(format!("读章失败：{e}")))?
                .flatten()
                .map(|e| e.file_name().to_string_lossy().into_owned())
                .filter(|d| cdir.join(d).is_dir() && sec_re().is_match(d))
                .collect();
            secdirs.sort_by(|a, b| {
                let ma = sec_re().captures(a).unwrap();
                let mb = sec_re().captures(b).unwrap();
                (ma[1].parse::<i64>().unwrap(), ma[2].parse::<i64>().unwrap())
                    .cmp(&(mb[1].parse::<i64>().unwrap(), mb[2].parse::<i64>().unwrap()))
            });
            let mut sections = Vec::new();
            for sname in &secdirs {
                let sm = sec_re().captures(sname).unwrap();
                let s1: i64 = sm[1].parse().unwrap();
                let s2: i64 = sm[2].parse().unwrap();
                let sslug = sm[3].to_string();
                let sdir = cdir.join(sname);
                let sec_key = format!("V{vnum:02}-C{chnum:03}-{s1}.{s2}");
                let mut subfiles: Vec<String> = std::fs::read_dir(&sdir)
                    .map_err(|e| Fatal(format!("读节失败：{e}")))?
                    .flatten()
                    .map(|e| e.file_name().to_string_lossy().into_owned())
                    .filter(|f| sub_re().is_match(f))
                    .collect();
                subfiles.sort();
                let mut subs = Vec::new();
                for f in &subfiles {
                    let fm = sub_re().captures(f).unwrap();
                    let fg3 = fm[3].to_string();
                    let fg4 = fm[4].to_string();
                    let path = sdir.join(f);
                    let rel = format!("{vname}/{cname}/{sname}/{f}");
                    let fullpath = format!("{TREE}/{vname}/{cname}/{sname}/{f}");
                    subs.push(Sub {
                        key: format!("{sec_key}.{fg3}"),
                        slug: fg4.clone(),
                        rel,
                        path: fullpath,
                        title: h1_title(&path, &fg4),
                    });
                }
                sections.push(Sec {
                    key: sec_key,
                    m: s2,
                    slug: sslug,
                    subs,
                });
            }
            chapters.push(Ch {
                key: format!("V{vnum:02}-C{chnum:03}"),
                slug: slug.clone(),
                first: ci == 0,
                last: ci == chdirs.len().saturating_sub(1),
                sections,
            });
        }
        vols.push(Vol {
            name: vname,
            chapters,
        });
    }
    Ok(Volumes(vols))
}

fn tree_stats(vols: &Volumes) -> (usize, usize, usize, usize) {
    let ch = vols.0.iter().map(|v| v.chapters.len()).sum();
    let sec = vols
        .0
        .iter()
        .flat_map(|v| &v.chapters)
        .map(|c| c.sections.len())
        .sum();
    let sub = vols
        .0
        .iter()
        .flat_map(|v| &v.chapters)
        .flat_map(|c| &c.sections)
        .map(|s| s.subs.len())
        .sum();
    (vols.0.len(), ch, sec, sub)
}

fn content_sha(vols: &Volumes, root: &Path) -> String {
    let mut rows: Vec<(String, String)> = Vec::new();
    for v in &vols.0 {
        for c in &v.chapters {
            for s in &c.sections {
                for x in &s.subs {
                    let raw = std::fs::read(root.join(&x.rel)).unwrap_or_default();
                    rows.push((x.rel.clone(), sha256_hex(&raw)));
                }
            }
        }
    }
    rows.sort();
    let mut h: Vec<u8> = Vec::new();
    for (rel, sha) in &rows {
        h.extend_from_slice(rel.as_bytes());
        h.push(0);
        h.extend_from_slice(sha.as_bytes());
        h.push(b'\n');
    }
    sha256_hex(&h)
}

fn subs_sha1(section: &Sec) -> String {
    let mut h: Vec<u8> = Vec::new();
    for x in &section.subs {
        let line = format!("{}-{}-{}\n", x.key, x.slug, x.title);
        h.extend_from_slice(line.as_bytes());
    }
    sha1_hex(&h)
}

// ------------------------------------------------------------------ 取词
fn is_meta(chapter: &Ch, section: &Sec) -> bool {
    section.m == 0 || chapter.first || chapter.last
}

fn domain_of(cid: &str, by_id: &HashMap<String, JVal>) -> Option<String> {
    let c = by_id.get(cid)?;
    let o = as_obj(c)?;
    let level = obj_get(o, "level").and_then(as_str).unwrap_or("");
    if level == "domain" {
        Some(cid.to_string())
    } else {
        obj_get(o, "broader")
            .and_then(as_str)
            .map(ToString::to_string)
    }
}
fn label_of(cid: &str, by_id: &HashMap<String, JVal>) -> String {
    by_id
        .get(cid)
        .and_then(as_obj)
        .and_then(|o| obj_get(o, "prefLabel"))
        .and_then(as_str)
        .map_or_else(|| cid.to_string(), ToString::to_string)
}

fn pick_themes(
    cands: &[(String, f64)],
    kmin: i64,
    kmax: i64,
    by_id: &HashMap<String, JVal>,
    mandatory: Option<&[String]>,
    his_cap: Option<i64>,
) -> Vec<String> {
    let _ = kmin;
    if cands.is_empty() {
        return Vec::new();
    }
    let top = cands.iter().map(|x| x.1).fold(f64::NEG_INFINITY, f64::max);
    let mand: HashSet<String> = mandatory.unwrap_or(&[]).iter().cloned().collect();
    let mut arr: Vec<(String, f64)> = cands.to_vec();
    arr.sort_by(|a, b| {
        b.1.partial_cmp(&a.1)
            .unwrap_or(std::cmp::Ordering::Equal)
            .then(a.0.cmp(&b.0))
    });
    let mut out: Vec<String> = Vec::new();
    for (cid, _) in &arr {
        if mand.contains(cid) && (out.len() as i64) < kmax {
            take_theme(cid, by_id, &mut out);
        }
    }
    for (cid, score) in &arr {
        if (out.len() as i64) >= kmax {
            break;
        }
        if out.contains(cid) {
            continue;
        }
        if *score < top * TRIM_RATIO {
            continue;
        }
        if let Some(hc) = his_cap
            && domain_of(cid, by_id).as_deref() == Some(META_DOMAIN)
            && !mand.contains(cid)
        {
            let n_his = out
                .iter()
                .filter(|o| domain_of(o, by_id).as_deref() == Some(META_DOMAIN))
                .count() as i64;
            if n_his >= hc {
                continue;
            }
        }
        take_theme(cid, by_id, &mut out);
    }
    out
}
fn take_theme(cid: &str, by_id: &HashMap<String, JVal>, out: &mut Vec<String>) {
    let lab = label_of(cid, by_id);
    for o in out.iter() {
        let ol = label_of(o, by_id);
        if lab.contains(&ol) || ol.contains(&lab) {
            return;
        }
    }
    out.push(cid.to_string());
}

fn extract_projects(text: &str, vocab: &JVal) -> Vec<String> {
    let low = text.to_lowercase();
    let mut counts: Vec<(String, i64)> = Vec::new();
    if let Some(projects) = as_obj(vocab)
        .and_then(|o| obj_get(o, "projects"))
        .and_then(as_obj)
    {
        for (pid, aliases) in projects {
            let mut n = 0i64;
            if let Some(arr) = as_arr(aliases) {
                for a in arr {
                    if let Some(as_) = as_str(a) {
                        n = n.saturating_add(low.matches(&as_.to_lowercase()).count() as i64);
                    }
                }
            }
            if n > 0 {
                counts.push((pid.clone(), n));
            }
        }
    }
    counts.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    counts.truncate(MAX_PROJ);
    counts.into_iter().map(|(p, _)| p).collect()
}

fn tech_boundary_match(low: &str, tl: &str) -> bool {
    // 复刻 Python `(?<![a-z0-9])tl(?![a-z0-9])`（regex crate 不支持环视，手动边界判定）
    let chars: Vec<char> = low.chars().collect();
    let tlc: Vec<char> = tl.chars().collect();
    if tlc.is_empty() || tlc.len() > chars.len() {
        return false;
    }
    let is_alnum = |c: char| c.is_ascii_lowercase() || c.is_ascii_digit();
    for i in 0..=(chars.len().saturating_sub(tlc.len())) {
        if chars[i..i.saturating_add(tlc.len())] == tlc[..] {
            let before_ok = i == 0 || !is_alnum(chars[i.saturating_sub(1)]);
            let after = i.saturating_add(tlc.len());
            let after_ok = after >= chars.len() || !is_alnum(chars[after]);
            if before_ok && after_ok {
                return true;
            }
        }
    }
    false
}

fn extract_tech(text: &str, themes: &[String], by_id: &HashMap<String, JVal>) -> Vec<String> {
    let low = text.to_lowercase();
    let mut seen: HashSet<String> = HashSet::new();
    let mut out = Vec::new();
    for cid in themes {
        if let Some(tech) = by_id
            .get(cid)
            .and_then(as_obj)
            .and_then(|o| obj_get(o, "techTerms"))
            .and_then(as_arr)
        {
            for t in tech {
                if let Some(ts) = as_str(t) {
                    let tl = ts.to_lowercase();
                    if seen.contains(&tl) {
                        continue;
                    }
                    if tech_boundary_match(&low, &tl) {
                        seen.insert(tl.clone());
                        out.push(tl);
                    }
                }
            }
        }
    }
    out.truncate(MAX_TECH);
    out
}

fn auto_terms(
    title: &str,
    existing: &[String],
    banned: &HashSet<String>,
    vocab_labels: &HashSet<String>,
) -> Vec<String> {
    let mut out = Vec::new();
    for m in auto_run_re().find_iter(title) {
        let run = m.as_str().to_string();
        if banned.contains(&run)
            || vocab_labels.contains(&run)
            || existing.contains(&run)
            || out.contains(&run)
        {
            continue;
        }
        out.push(run);
        if out.len() >= 2 {
            break;
        }
    }
    out
}

fn doc_counts(
    path: &Path,
    title: &str,
    trie: &Node,
    latin: &HashMap<String, Vec<String>>,
) -> (HashMap<String, i64>, HashSet<String>) {
    let text = std::fs::read_to_string(path).unwrap_or_default();
    let yao = yd_re().captures(&text).map_or_default(|c| c[1].to_string());
    let t = cap(scan_text(title, trie, latin), 3);
    let y = cap(scan_text(&yao, trie, latin), 3);
    let b = cap(scan_text(&text, trie, latin), MAX_BODY_COUNT);
    let mut merged: HashMap<String, i64> = HashMap::new();
    for cid in t.keys().chain(y.keys()).chain(b.keys()) {
        let tv = t.get(cid).copied().unwrap_or(0);
        let bv = b.get(cid).copied().unwrap_or(0);
        let yv = y.get(cid).copied().unwrap_or(0);
        merged.insert(
            cid.clone(),
            3_i64
                .saturating_mul(tv)
                .saturating_add(bv)
                .saturating_add(yv),
        );
    }
    let tset: HashSet<String> = t.into_keys().collect();
    (merged, tset)
}

fn cap(counts: HashMap<String, i64>, limit: i64) -> HashMap<String, i64> {
    counts.into_iter().map(|(k, v)| (k, v.min(limit))).collect()
}

// ------------------------------------------------------------------ 键排序
fn ch_key(cid: &str) -> Result<(i64, i64, i64, i64, i64), Fatal> {
    let m = ch_key_re()
        .captures(cid)
        .ok_or_else(|| Fatal(format!("非法章键：{cid}")))?;
    Ok((m[1].parse().unwrap(), m[2].parse().unwrap(), 0, 0, 0))
}
fn sec_key(sid: &str) -> Result<(i64, i64, i64, i64, i64), Fatal> {
    let m = sec_key_re()
        .captures(sid)
        .ok_or_else(|| Fatal(format!("非法节键：{sid}")))?;
    Ok((
        m[1].parse().unwrap(),
        m[2].parse().unwrap(),
        m[3].parse().unwrap(),
        m[4].parse().unwrap(),
        0,
    ))
}
fn sub_key(sid: &str) -> Result<(i64, i64, i64, i64, i64), Fatal> {
    let m = sub_key_re()
        .captures(sid)
        .ok_or_else(|| Fatal(format!("非法小节键：{sid}")))?;
    Ok((
        m[1].parse().unwrap(),
        m[2].parse().unwrap(),
        m[3].parse().unwrap(),
        m[4].parse().unwrap(),
        m[5].parse().unwrap(),
    ))
}

// ------------------------------------------------------------------ 匹配器（trie）
#[derive(Default)]
struct Node {
    children: HashMap<char, Node>,
    term: Vec<String>,
}

fn build_matcher(vocab: &JVal) -> (Node, HashMap<String, Vec<String>>, HashMap<String, JVal>) {
    let mut trie = Node::default();
    let mut latin: HashMap<String, Vec<String>> = HashMap::new();
    let mut by_id: HashMap<String, JVal> = HashMap::new();
    let banned: HashSet<String> = as_obj(vocab)
        .and_then(|o| obj_get(o, "banned"))
        .and_then(as_arr)
        .map_or_default(|a| {
            a.iter()
                .filter_map(as_str)
                .map(|w| w.trim().to_lowercase())
                .filter(|w| !w.is_empty())
                .collect()
        });
    let _ = &banned;
    if let Some(concepts) = as_obj(vocab)
        .and_then(|o| obj_get(o, "concepts"))
        .and_then(as_arr)
    {
        for c in concepts {
            let o = match as_obj(c) {
                Some(o) => o,
                None => continue,
            };
            let cid = obj_get(o, "id").and_then(as_str).unwrap_or("").to_string();
            if cid.is_empty() {
                continue;
            }
            let is_banned = {
                let mut labels = vec![
                    obj_get(o, "prefLabel")
                        .and_then(as_str)
                        .unwrap_or("")
                        .to_string(),
                ];
                if let Some(alts) = obj_get(o, "altLabels").and_then(as_arr) {
                    for a in alts {
                        if let Some(s) = as_str(a) {
                            labels.push(s.to_string());
                        }
                    }
                }
                labels.iter().any(|l| {
                    let lt = l.trim().to_lowercase();
                    !lt.is_empty() && banned.contains(&lt)
                })
            };
            by_id.insert(cid.clone(), c.clone());
            if is_banned {
                continue;
            }
            let o = match as_obj(c) {
                Some(o) => o,
                None => continue,
            };
            let pref = obj_get(o, "prefLabel")
                .and_then(as_str)
                .unwrap_or("")
                .to_string();
            let mut labels = vec![pref];
            if let Some(alts) = obj_get(o, "altLabels").and_then(as_arr) {
                for a in alts {
                    if let Some(s) = as_str(a) {
                        labels.push(s.to_string());
                    }
                }
            }
            for p in labels {
                let p = p.trim().to_string();
                if p.is_empty() {
                    continue;
                }
                let mut node = &mut trie;
                for ch in p.chars() {
                    node = node.children.entry(ch).or_default();
                }
                node.term.push(cid.clone());
            }
            if let Some(tech) = obj_get(o, "techTerms").and_then(as_arr) {
                for t in tech {
                    if let Some(ts) = as_str(t) {
                        latin
                            .entry(ts.to_lowercase())
                            .or_default()
                            .push(cid.clone());
                    }
                }
            }
        }
    }
    (trie, latin, by_id)
}

fn scan_text(
    text: &str,
    trie: &Node,
    latin: &HashMap<String, Vec<String>>,
) -> HashMap<String, i64> {
    let mut ids: HashMap<String, i64> = HashMap::new();
    scan_text_rec(text, trie, latin, &mut ids);
    ids
}

fn scan_text_rec(
    text: &str,
    trie: &Node,
    latin: &HashMap<String, Vec<String>>,
    ids: &mut HashMap<String, i64>,
) {
    let chars: Vec<char> = text.chars().collect();
    let n = chars.len();
    for i in 0..n {
        let mut cur = match trie.children.get(&chars[i]) {
            Some(x) => x,
            None => continue,
        };
        let mut j = i;
        loop {
            for cid in &cur.term {
                *ids.entry(cid.clone()).or_insert(0) =
                    (*ids.entry(cid.clone()).or_insert(0)).saturating_add(1);
            }
            j = j.saturating_add(1);
            if j >= n {
                break;
            }
            match cur.children.get(&chars[j]) {
                Some(nxt) => cur = nxt,
                None => break,
            }
        }
    }
    for m in lat_re().find_iter(text) {
        if let Some(cids) = latin.get(&m.as_str().to_lowercase()) {
            for cid in cids {
                *ids.entry(cid.clone()).or_insert(0) =
                    (*ids.entry(cid.clone()).or_insert(0)).saturating_add(1);
            }
        }
    }
}

// ------------------------------------------------------------------ 索引构建
struct SecRow {
    chapter: String,
    title: String,
    meta: bool,
    domains: Vec<String>,
    themes: Vec<String>,
    projects: Vec<String>,
    tech: Vec<String>,
    subs: usize,
    subs_sha1: String,
    auto: Vec<String>,
}
struct ChRow {
    volume: String,
    title: String,
    domains: Vec<String>,
    themes: Vec<String>,
    sections: usize,
}

struct SubDoc {
    vi: usize,
    ci: usize,
    si: usize,
    xi: usize,
    key: String,
    raw: HashMap<String, i64>,
}

fn build_docs(
    vols: &Volumes,
    vocab: &JVal,
    vocab_sha: &str,
    content_hash: &str,
) -> Result<(JVal, JVal), Fatal> {
    let (trie, latin, by_id) = build_matcher(vocab);
    let banned: HashSet<String> = as_obj(vocab)
        .and_then(|o| obj_get(o, "banned"))
        .and_then(as_arr)
        .map_or_default(|a| {
            a.iter()
                .filter_map(as_str)
                .map(|w| w.trim().to_lowercase())
                .filter(|w| !w.is_empty())
                .collect()
        });
    let vocab_labels: HashSet<String> = as_obj(vocab)
        .and_then(|o| obj_get(o, "concepts"))
        .and_then(as_arr)
        .map_or_default(|a| {
            a.iter()
                .filter_map(|c| {
                    as_obj(c)
                        .and_then(|o| obj_get(o, "prefLabel"))
                        .and_then(as_str)
                        .map(ToString::to_string)
                })
                .collect()
        });

    // ---- Pass 0：子文档权重与小节选词
    let mut sub_docs: Vec<SubDoc> = Vec::new();
    let mut df: HashMap<String, i64> = HashMap::new();
    for (vi, v) in vols.0.iter().enumerate() {
        for (ci, c) in v.chapters.iter().enumerate() {
            for (si, s) in c.sections.iter().enumerate() {
                for (xi, x) in s.subs.iter().enumerate() {
                    let (raw, _tids) = doc_counts(Path::new(&x.path), &x.title, &trie, &latin);
                    let raw: HashMap<String, i64> =
                        raw.into_iter().filter(|(_, n)| *n > 0).collect();
                    for cid in raw.keys() {
                        *df.entry(cid.clone()).or_insert(0) =
                            (*df.entry(cid.clone()).or_insert(0)).saturating_add(1);
                    }
                    sub_docs.push(SubDoc {
                        vi,
                        ci,
                        si,
                        xi,
                        key: x.key.clone(),
                        raw,
                    });
                }
            }
        }
    }
    let n_docs = sub_docs.len().max(1) as f64;
    let mut weights: HashMap<String, HashMap<String, f64>> = HashMap::new();
    for sd in &sub_docs {
        let mut wm: HashMap<String, f64> = HashMap::new();
        for (cid, n) in &sd.raw {
            let idf =
                ((n_docs + 1.0) / (df.get(cid).copied().unwrap_or(1) as f64 + 0.5)).ln() + 1.0;
            wm.insert(cid.clone(), (*n as f64) * idf);
        }
        weights.insert(sd.key.clone(), wm);
    }
    let mut sub_pick: HashMap<String, Vec<String>> = HashMap::new();
    for sd in &sub_docs {
        let v = &vols.0[sd.vi];
        let c = &v.chapters[sd.ci];
        let s = &c.sections[sd.si];
        let cands_vec: Vec<(String, f64)> = weights
            .get(&sd.key)
            .cloned()
            .unwrap_or_default()
            .into_iter()
            .collect();
        // Python: mandatory=title_ids.get(x["id"]) —— title_ids 以 key 存、以 id 取，恒为 None
        let pick = if is_meta(c, s) {
            let f: Vec<(String, f64)> = cands_vec
                .into_iter()
                .filter(|(cid, _)| domain_of(cid, &by_id).as_deref() == Some(META_DOMAIN))
                .collect();
            pick_themes(&f, META_MIN, META_MAX, &by_id, None, None)
        } else {
            let capn: i64 = if his_title_re().is_match(&s.subs[sd.xi].title) {
                3
            } else {
                1
            };
            pick_themes(&cands_vec, MIN_T, MAX_T, &by_id, None, Some(capn))
        };
        sub_pick.insert(sd.key.clone(), pick);
    }

    // ---- Pass 1：节（首遍选词，domains 空）+ 章聚合（用首遍 themes）
    let mut sections_out: HashMap<String, SecRow> = HashMap::new();
    for v in &vols.0 {
        for c in &v.chapters {
            for s in &c.sections {
                let mut sec_df: HashMap<String, i64> = HashMap::new();
                let mut sec_score: HashMap<String, f64> = HashMap::new();
                for x in &s.subs {
                    for cid in sub_pick.get(&x.key).cloned().unwrap_or_default() {
                        *sec_df.entry(cid.clone()).or_insert(0) =
                            (*sec_df.entry(cid.clone()).or_insert(0)).saturating_add(1);
                        *sec_score.entry(cid.clone()).or_insert(0.0) += weights
                            .get(&x.key)
                            .and_then(|w| w.get(&cid))
                            .copied()
                            .unwrap_or(0.0);
                    }
                }
                let mut cands: HashMap<String, f64> = HashMap::new();
                for (cid, d) in &sec_df {
                    cands.insert(
                        cid.clone(),
                        (*d as f64) * 1e6 + sec_score.get(cid).copied().unwrap_or(0.0),
                    );
                }
                let sec_tids: HashSet<String> =
                    scan_text(&s.slug, &trie, &latin).into_keys().collect();
                for cid in &sec_tids {
                    let e = cands.entry(cid.clone()).or_insert(0.0);
                    if 1e9 > *e {
                        *e = 1e9;
                    }
                }
                let meta = is_meta(c, s);
                let themes = if meta {
                    let f: Vec<(String, f64)> = cands
                        .iter()
                        .filter(|(cid, _)| domain_of(cid, &by_id).as_deref() == Some(META_DOMAIN))
                        .map(|(k, v)| (k.clone(), *v))
                        .collect();
                    let t = pick_themes(&f, META_MIN, META_MAX, &by_id, None, None);
                    if t.is_empty() {
                        default_meta(&by_id)
                    } else {
                        t
                    }
                } else {
                    let capn: i64 = if his_title_re().is_match(&s.slug) {
                        3
                    } else {
                        1
                    };
                    pick_themes(
                        &cands
                            .iter()
                            .map(|(k, v)| (k.clone(), *v))
                            .collect::<Vec<_>>(),
                        MIN_T,
                        MAX_T,
                        &by_id,
                        Some(&sec_tids.iter().cloned().collect::<Vec<_>>()),
                        Some(capn),
                    )
                };
                let mut proj_n: HashMap<String, i64> = HashMap::new();
                let mut tech_n: HashMap<String, i64> = HashMap::new();
                for x in &s.subs {
                    for p in extract_projects(&x.title, vocab) {
                        let e = proj_n.entry(p).or_insert(0);
                        *e = e.saturating_add(1);
                    }
                    for t in extract_tech(
                        &x.title,
                        sub_pick.get(&x.key).map(Vec::as_slice).unwrap_or(&[]),
                        &by_id,
                    ) {
                        let e = tech_n.entry(t).or_insert(0);
                        *e = e.saturating_add(1);
                    }
                }
                let projects = topn(proj_n, MAX_PROJ);
                let tech = topn(tech_n, MAX_TECH);
                sections_out.insert(
                    s.key.clone(),
                    SecRow {
                        chapter: c.key.clone(),
                        title: s.slug.clone(),
                        meta,
                        domains: Vec::new(),
                        themes,
                        projects,
                        tech,
                        subs: s.subs.len(),
                        subs_sha1: subs_sha1(s),
                        auto: Vec::new(),
                    },
                );
            }
        }
    }
    // 章聚合（用首遍节 themes）
    let mut chapters_out: HashMap<String, ChRow> = HashMap::new();
    for v in &vols.0 {
        for c in &v.chapters {
            let mut themes: HashMap<String, i64> = HashMap::new();
            let mut doms: HashMap<String, i64> = HashMap::new();
            let mut proj: HashMap<String, i64> = HashMap::new();
            for s in &c.sections {
                if let Some(row) = sections_out.get(&s.key) {
                    for cid in &row.themes {
                        *themes.entry(cid.clone()).or_insert(0) =
                            (*themes.entry(cid.clone()).or_insert(0)).saturating_add(1);
                    }
                    for d in &row.domains {
                        *doms.entry(d.clone()).or_insert(0) =
                            (*doms.entry(d.clone()).or_insert(0)).saturating_add(1);
                    }
                    for p in &row.projects {
                        *proj.entry(p.clone()).or_insert(0) =
                            (*proj.entry(p.clone()).or_insert(0)).saturating_add(1);
                    }
                }
            }
            let ch_themes = topn(themes, 8);
            let ch_domains = topn(doms, 3);
            chapters_out.insert(
                c.key.clone(),
                ChRow {
                    volume: v.name.clone(),
                    title: if c.slug.is_empty() {
                        c.key.clone()
                    } else {
                        c.slug.clone()
                    },
                    domains: ch_domains,
                    themes: ch_themes,
                    sections: c.sections.len(),
                },
            );
        }
    }
    // 卷级主题（用章 themes）
    let mut vol_themes: HashMap<String, Vec<String>> = HashMap::new();
    for v in &vols.0 {
        let mut agg: HashMap<String, i64> = HashMap::new();
        for c in &v.chapters {
            if let Some(ch) = chapters_out.get(&c.key) {
                for cid in &ch.themes {
                    *agg.entry(cid.clone()).or_insert(0) =
                        (*agg.entry(cid.clone()).or_insert(0)).saturating_add(1);
                }
            }
        }
        vol_themes.insert(v.name.clone(), topn(agg, 8));
    }

    // ---- Pass 2：节级补位 + domains
    for v in &vols.0 {
        for c in &v.chapters {
            for s in &c.sections {
                let row = sections_out.get_mut(&s.key).unwrap();
                let need = if row.meta { META_MIN } else { MIN_T };
                let allow_his = his_title_re().is_match(&row.title) || row.meta;
                let mut his_n = row
                    .themes
                    .iter()
                    .filter(|cid| domain_of(cid, &by_id).as_deref() == Some(META_DOMAIN))
                    .count() as i64;
                if (row.themes.len() as i64) < need {
                    let ch_themes = chapters_out
                        .get(&c.key)
                        .map_or_default(|ch| ch.themes.clone());
                    for cid in ch_themes {
                        if row.themes.contains(&cid) {
                            continue;
                        }
                        if domain_of(&cid, &by_id).as_deref() == Some(META_DOMAIN)
                            && !allow_his
                            && his_n >= 1
                        {
                            continue;
                        }
                        row.themes.push(cid.clone());
                        if domain_of(row.themes.last().unwrap(), &by_id).as_deref()
                            == Some(META_DOMAIN)
                        {
                            his_n = his_n.saturating_add(1);
                        }
                        if (row.themes.len() as i64) >= need {
                            break;
                        }
                    }
                }
                if (row.themes.len() as i64) < need {
                    let vt = vol_themes.get(&v.name).cloned().unwrap_or_default();
                    for cid in vt {
                        if row.themes.contains(&cid) {
                            continue;
                        }
                        if domain_of(&cid, &by_id).as_deref() == Some(META_DOMAIN)
                            && !allow_his
                            && his_n >= 1
                        {
                            continue;
                        }
                        row.themes.push(cid.clone());
                        if domain_of(row.themes.last().unwrap(), &by_id).as_deref()
                            == Some(META_DOMAIN)
                        {
                            his_n = his_n.saturating_add(1);
                        }
                        if (row.themes.len() as i64) >= need {
                            break;
                        }
                    }
                }
                let mut doms: Vec<String> = Vec::new();
                for cid in &row.themes {
                    if let Some(d) = domain_of(cid, &by_id)
                        && !doms.contains(&d)
                    {
                        doms.push(d);
                    }
                }
                if doms.is_empty() {
                    doms = chapters_out
                        .get(&c.key)
                        .map_or_default(|ch| ch.domains.iter().take(3).cloned().collect());
                }
                if (row.themes.len() as i64) < need {
                    for d in &doms {
                        let dids = default_ids_of(d, &by_id);
                        for cid in dids {
                            if !row.themes.contains(&cid) {
                                row.themes.push(cid.clone());
                            }
                            if (row.themes.len() as i64) >= need {
                                break;
                            }
                        }
                        if (row.themes.len() as i64) >= need {
                            break;
                        }
                    }
                }
                if !row.meta && (row.themes.len() as i64) < MIN_T {
                    let mut auto = auto_terms(&s.slug, &row.themes, &banned, &vocab_labels);
                    auto.truncate((MIN_T.saturating_sub(row.themes.len() as i64)) as usize);
                    if !auto.is_empty() {
                        row.auto = auto;
                    }
                }
                while ((row.themes.len() as i64).saturating_add(row.auto.len() as i64)) < need {
                    let before = row.themes.len();
                    let ch_themes = chapters_out
                        .get(&c.key)
                        .map_or_default(|ch| ch.themes.clone());
                    for cid in ch_themes {
                        if !row.themes.contains(&cid) {
                            row.themes.push(cid.clone());
                        }
                        if ((row.themes.len() as i64).saturating_add(row.auto.len() as i64)) >= need
                        {
                            break;
                        }
                    }
                    if row.themes.len() == before {
                        break;
                    }
                }
                let capn = if row.meta { META_MAX } else { MAX_T };
                row.themes.truncate(capn as usize);
                row.domains = if !doms.is_empty() {
                    doms.iter().take(3).cloned().collect()
                } else if row.meta {
                    vec![META_DOMAIN.to_string()]
                } else {
                    Vec::new()
                };
            }
        }
    }

    // ---- 小节差分
    let mut delta: HashMap<String, Vec<(String, JVal)>> = HashMap::new();
    for sd in &sub_docs {
        let v = &vols.0[sd.vi];
        let s = &v.chapters[sd.ci].sections[sd.si];
        let own = sub_pick.get(&sd.key).cloned().unwrap_or_default();
        let sec = sections_out.get(&s.key).unwrap();
        let add: Vec<String> = own
            .iter()
            .filter(|c| !sec.themes.contains(*c))
            .cloned()
            .collect();
        let own_p = extract_projects(&s.subs[sd.xi].title, vocab);
        let dp: Vec<String> = own_p
            .iter()
            .filter(|p| !sec.projects.contains(*p))
            .cloned()
            .collect();
        let own_t = extract_tech(&s.subs[sd.xi].title, &own, &by_id);
        let dt: Vec<String> = own_t
            .iter()
            .filter(|t| !sec.tech.contains(*t))
            .cloned()
            .collect();
        if !add.is_empty() || !dp.is_empty() || !dt.is_empty() {
            let mut row: Vec<(String, JVal)> = Vec::new();
            if !add.is_empty() {
                row.push((
                    "add".into(),
                    JVal::Arr(add.into_iter().map(JVal::Str).collect()),
                ));
            }
            if !dp.is_empty() {
                row.push((
                    "projects".into(),
                    JVal::Arr(dp.into_iter().map(JVal::Str).collect()),
                ));
            }
            if !dt.is_empty() {
                row.push((
                    "technical_terms".into(),
                    JVal::Arr(dt.into_iter().map(JVal::Str).collect()),
                ));
            }
            delta.insert(sd.key.clone(), row);
        }
    }

    // ---- used 集
    let mut used: HashSet<String> = HashSet::new();
    for row in sections_out.values() {
        for cid in &row.themes {
            used.insert(cid.clone());
        }
        for d in &row.domains {
            used.insert(d.clone());
        }
    }
    for row in delta.values() {
        for (k, v) in row {
            if k == "add"
                && let Some(a) = as_arr(v)
            {
                for c in a {
                    if let Some(s) = as_str(c) {
                        used.insert(s.to_string());
                    }
                }
            }
        }
    }
    let mut used_sorted: Vec<String> = used.iter().cloned().collect();
    used_sorted.sort();

    // ---- 组装 kw_doc
    let chapters_jval = {
        let m: HashMap<String, JVal> = chapters_out
            .iter()
            .map(|(k, ch)| (k.clone(), ch_to_jval(ch)))
            .collect();
        sorted_obj(m, ch_key)
    };
    let sections_jval = {
        let m: HashMap<String, JVal> = sections_out
            .iter()
            .map(|(k, r)| (k.clone(), sec_to_jval(r)))
            .collect();
        sorted_obj(m, sec_key)
    };
    let delta_jval = {
        let m: HashMap<String, JVal> = delta
            .iter()
            .map(|(k, v)| (k.clone(), JVal::Obj(v.clone())))
            .collect();
        sorted_obj(m, sub_key)
    };
    let themes_jval = {
        let mut items: Vec<(String, JVal)> = Vec::new();
        for cid in &used_sorted {
            if let Some(c) = by_id.get(cid) {
                let o = as_obj(c).cloned().unwrap_or_default();
                let tech: JVal = o
                    .iter()
                    .find(|(k, _)| k == "techTerms")
                    .map_or(JVal::Arr(vec![]), |(_, v)| v.clone());
                items.push((
                    cid.clone(),
                    JVal::Obj(vec![
                        (
                            "label".into(),
                            o.iter()
                                .find(|(k, _)| k == "prefLabel")
                                .map_or(JVal::Null, |(_, v)| v.clone()),
                        ),
                        (
                            "level".into(),
                            o.iter()
                                .find(|(k, _)| k == "level")
                                .map_or(JVal::Null, |(_, v)| v.clone()),
                        ),
                        (
                            "broader".into(),
                            o.iter()
                                .find(|(k, _)| k == "broader")
                                .map_or(JVal::Null, |(_, v)| v.clone()),
                        ),
                        ("tech".into(), tech),
                    ]),
                ));
            }
        }
        JVal::Obj(items)
    };
    let vols_n = vols.0.len();
    let chs_n = chapters_out.len();
    let secs_n = sections_out.len();
    let subs_n = sub_docs.len();
    let kw_doc = JVal::Obj(vec![
        (
            "meta".into(),
            JVal::Obj(vec![
                ("schema".into(), JVal::Str(SCHEMA_KW.into())),
                ("tree".into(), JVal::Str("05-卷册大纲".into())),
                ("volumes".into(), JVal::Int(vols_n as i64)),
                ("chapters".into(), JVal::Int(chs_n as i64)),
                ("sections".into(), JVal::Int(secs_n as i64)),
                ("subsections".into(), JVal::Int(subs_n as i64)),
                ("vocab_sha256".into(), JVal::Str(vocab_sha.to_string())),
                ("content_sha256".into(), JVal::Str(content_hash.to_string())),
                ("extract".into(), JVal::Str("title+body".into())),
                ("generated_at".into(), JVal::Str(String::new())),
            ]),
        ),
        ("themes".into(), themes_jval),
        ("chapters".into(), chapters_jval),
        ("sections".into(), sections_jval),
        ("subsection_delta".into(), delta_jval),
    ]);

    // ---- 反查
    let rev_doc = reverse_index(&kw_doc, &by_id, &used_sorted)?;
    Ok((kw_doc, rev_doc))
}

fn topn(m: HashMap<String, i64>, n: usize) -> Vec<String> {
    let mut v: Vec<(String, i64)> = m.into_iter().collect();
    v.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    v.truncate(n);
    v.into_iter().map(|(k, _)| k).collect()
}

fn default_meta(by_id: &HashMap<String, JVal>) -> Vec<String> {
    let mut out = Vec::new();
    for lab in ["编纂体例", "史料等级", "索引与元数据"] {
        for (cid, c) in by_id {
            let o = as_obj(c).cloned().unwrap_or_default();
            if o.iter()
                .find(|(k, _)| k == "prefLabel")
                .and_then(|(_, v)| as_str(v))
                == Some(lab)
            {
                out.push(cid.clone());
                break;
            }
        }
    }
    out.truncate(META_MAX as usize);
    out
}
fn default_ids_of(d: &str, by_id: &HashMap<String, JVal>) -> Vec<String> {
    let lab = match d {
        "TH-OS-000" => "进程管理",
        "TH-FS-000" => "虚拟文件系统",
        "TH-NET-000" => "TCP/IP 网络协议栈",
        "TH-SEC-000" => "访问控制",
        "TH-HW-000" => "设备驱动",
        "TH-VM-000" => "虚拟机",
        "TH-LANG-000" => "编译器",
        "TH-REL-000" => "版本发布",
        "TH-LAW-000" => "BSD 许可证",
        "TH-GOV-000" => "治理模式",
        "TH-BIZ-000" => "商业模式",
        "TH-HIS-000" => "编纂体例",
        _ => return Vec::new(),
    };
    for (cid, c) in by_id {
        let o = as_obj(c).cloned().unwrap_or_default();
        if o.iter()
            .find(|(k, _)| k == "prefLabel")
            .and_then(|(_, v)| as_str(v))
            == Some(lab)
        {
            return vec![cid.clone()];
        }
    }
    Vec::new()
}

fn sec_to_jval(r: &SecRow) -> JVal {
    let mut o: Vec<(String, JVal)> = vec![
        ("chapter".into(), JVal::Str(r.chapter.clone())),
        ("title".into(), JVal::Str(r.title.clone())),
        ("meta".into(), JVal::Bool(r.meta)),
        (
            "domains".into(),
            JVal::Arr(r.domains.iter().map(|d| JVal::Str(d.clone())).collect()),
        ),
        (
            "themes".into(),
            JVal::Arr(r.themes.iter().map(|c| JVal::Str(c.clone())).collect()),
        ),
        (
            "projects".into(),
            JVal::Arr(r.projects.iter().map(|p| JVal::Str(p.clone())).collect()),
        ),
        (
            "technical_terms".into(),
            JVal::Arr(r.tech.iter().map(|t| JVal::Str(t.clone())).collect()),
        ),
        ("subs".into(), JVal::Int(r.subs as i64)),
        ("subs_sha1".into(), JVal::Str(r.subs_sha1.clone())),
    ];
    if !r.auto.is_empty() {
        o.push((
            "auto".into(),
            JVal::Arr(r.auto.iter().map(|a| JVal::Str(a.clone())).collect()),
        ));
    }
    JVal::Obj(o)
}
fn ch_to_jval(ch: &ChRow) -> JVal {
    JVal::Obj(vec![
        ("volume".into(), JVal::Str(ch.volume.clone())),
        ("title".into(), JVal::Str(ch.title.clone())),
        (
            "domains".into(),
            JVal::Arr(ch.domains.iter().map(|d| JVal::Str(d.clone())).collect()),
        ),
        (
            "themes".into(),
            JVal::Arr(ch.themes.iter().map(|c| JVal::Str(c.clone())).collect()),
        ),
        ("sections".into(), JVal::Int(ch.sections as i64)),
    ])
}

fn sorted_obj(
    m: HashMap<String, JVal>,
    keyf: impl Fn(&str) -> Result<(i64, i64, i64, i64, i64), Fatal>,
) -> JVal {
    let mut keys: Vec<String> = m.keys().cloned().collect();
    keys.sort_by_key(|a| keyf(a).unwrap());
    let mut items: Vec<(String, JVal)> = Vec::new();
    for k in keys {
        if let Some(v) = m.get(&k) {
            items.push((k, v.clone()));
        }
    }
    JVal::Obj(items)
}

fn reverse_index(
    kw_doc: &JVal,
    by_id: &HashMap<String, JVal>,
    used_sorted: &[String],
) -> Result<JVal, Fatal> {
    struct R {
        chapters: Vec<String>,
        sections: Vec<String>,
        delta_subsections: Vec<String>,
    }
    let mut themes: HashMap<String, R> = HashMap::new();
    for cid in used_sorted {
        let c = by_id.get(cid);
        let label = c
            .and_then(as_obj)
            .and_then(|o| obj_get(o, "prefLabel"))
            .and_then(as_str)
            .unwrap_or("")
            .to_string();
        let broader = c
            .and_then(as_obj)
            .and_then(|o| obj_get(o, "broader"))
            .cloned()
            .unwrap_or(JVal::Null);
        let level = c
            .and_then(as_obj)
            .and_then(|o| obj_get(o, "level"))
            .cloned()
            .unwrap_or(JVal::Null);
        themes.insert(
            cid.clone(),
            R {
                chapters: Vec::new(),
                sections: Vec::new(),
                delta_subsections: Vec::new(),
            },
        );
        let _ = (&label, &broader, &level);
    }
    let kw_obj = as_obj(kw_doc).cloned().unwrap_or_default();
    if let Some(sections) = obj_get(&kw_obj, "sections").and_then(as_obj) {
        for (sid, row) in sections {
            let r = as_obj(row).cloned().unwrap_or_default();
            let chapter = obj_get(&r, "chapter")
                .and_then(as_str)
                .unwrap_or("")
                .to_string();
            let ths = arr_strings(&r, "themes");
            let dms = arr_strings(&r, "domains");
            for cid in ths.iter().chain(dms.iter()) {
                if let Some(rr) = themes.get_mut(cid) {
                    rr.sections.push(sid.clone());
                    rr.chapters.push(chapter.clone());
                }
            }
        }
    }
    if let Some(delta) = obj_get(&kw_obj, "subsection_delta").and_then(as_obj) {
        for (sid, row) in delta {
            let sec = sid.rsplit_once('.').map_or("", |x| x.0).to_string();
            let chapter = obj_get(&kw_obj, "sections")
                .and_then(as_obj)
                .and_then(|o| obj_get(o, &sec))
                .and_then(as_obj)
                .and_then(|o| obj_get(o, "chapter"))
                .and_then(as_str)
                .unwrap_or("")
                .to_string();
            for cid in arr_strings(as_obj(row).unwrap_or(&Vec::new()), "add") {
                if let Some(rr) = themes.get_mut(&cid) {
                    rr.chapters.push(chapter.clone());
                    rr.delta_subsections.push(sid.clone());
                }
            }
        }
    }
    let mut items: Vec<(String, JVal)> = Vec::new();
    for cid in used_sorted {
        let rr = themes.get(cid).unwrap();
        let label = by_id
            .get(cid)
            .and_then(as_obj)
            .and_then(|o| obj_get(o, "prefLabel"))
            .and_then(as_str)
            .unwrap_or("")
            .to_string();
        let broader = by_id
            .get(cid)
            .and_then(as_obj)
            .and_then(|o| obj_get(o, "broader"))
            .cloned()
            .unwrap_or(JVal::Null);
        let level = by_id
            .get(cid)
            .and_then(as_obj)
            .and_then(|o| obj_get(o, "level"))
            .cloned()
            .unwrap_or(JVal::Null);
        let chapters = sort_dedup(&rr.chapters, ch_key);
        let sections = sort_dedup(&rr.sections, sec_key);
        let dsub = sort_dedup(&rr.delta_subsections, sub_key);
        items.push((
            cid.clone(),
            JVal::Obj(vec![
                ("label".into(), JVal::Str(label)),
                ("broader".into(), broader),
                ("level".into(), level),
                (
                    "chapters".into(),
                    JVal::Arr(chapters.into_iter().map(JVal::Str).collect()),
                ),
                (
                    "sections".into(),
                    JVal::Arr(sections.into_iter().map(JVal::Str).collect()),
                ),
                (
                    "delta_subsections".into(),
                    JVal::Arr(dsub.into_iter().map(JVal::Str).collect()),
                ),
            ]),
        ));
    }
    Ok(JVal::Obj(vec![
        (
            "meta".into(),
            JVal::Obj(vec![
                ("schema".into(), JVal::Str(SCHEMA_REV.into())),
                ("source".into(), JVal::Str(KW.into())),
                ("source_sha256".into(), JVal::Str(String::new())),
                (
                    "subsection_policy".into(),
                    JVal::Str("sections+delta".into()),
                ),
                ("generated_at".into(), JVal::Str(String::new())),
            ]),
        ),
        ("themes".into(), JVal::Obj(items)),
    ]))
}

fn sort_dedup(
    v: &[String],
    mut keyf: impl FnMut(&str) -> Result<(i64, i64, i64, i64, i64), Fatal>,
) -> Vec<String> {
    let mut u: Vec<String> = v.to_vec();
    u.sort();
    u.dedup();
    u.sort_by_key(|a| keyf(a).unwrap());
    u
}

// ------------------------------------------------------------------ 序列化与检查
pub(crate) fn dumps(doc: &JVal) -> String {
    py_dumps_indent(doc, 1) + "\n"
}
pub(crate) fn dumps_rev(doc: &JVal) -> String {
    py_dumps_indent(doc, 0) + "\n"
}
fn strip_ts(doc: &JVal) -> JVal {
    // 复刻 Python strip_ts：只移除 meta.generated_at（嵌套），source_sha256 属内容须参与比较
    if let JVal::Obj(o) = doc {
        let o2: Vec<(String, JVal)> = o
            .iter()
            .map(|(k, v)| {
                if k == "meta"
                    && let JVal::Obj(m) = v
                {
                    let m2: Vec<(String, JVal)> = m
                        .iter()
                        .filter(|(kk, _)| kk != "generated_at")
                        .cloned()
                        .collect();
                    return (k.clone(), JVal::Obj(m2));
                }
                (k.clone(), v.clone())
            })
            .collect();
        JVal::Obj(o2)
    } else {
        doc.clone()
    }
}
pub(crate) fn load_disk(dir: &Path, name: &str) -> Result<Option<JVal>, Fatal> {
    let p = dir.join(name);
    if !p.is_file() {
        return Ok(None);
    }
    let text =
        std::fs::read_to_string(&p).map_err(|e| Fatal(format!("磁盘 {name} 无法解析：{e}")))?;
    let doc =
        crate::embed::parse_json(&text).map_err(|e| Fatal(format!("磁盘 {name} 无法解析：{e}")))?;
    Ok(Some(doc))
}
pub(crate) fn arr_strings(o: &[(String, JVal)], k: &str) -> Vec<String> {
    obj_get(o, k).and_then(as_arr).map_or_default(|a| {
        a.iter()
            .filter_map(|c| as_str(c).map(ToString::to_string))
            .collect()
    })
}

pub(crate) fn check_all(out_dir: &Path, deep: bool) -> Result<Vec<String>, Fatal> {
    let mut problems = Vec::new();
    let kw = match load_disk(out_dir, KW)? {
        Some(x) => x,
        None => return Ok(vec![format!("缺 {}", KW)]),
    };
    let rev = match load_disk(out_dir, REV)? {
        Some(x) => x,
        None => return Ok(vec![format!("缺 {}", REV)]),
    };
    if problems.is_empty() {
        // (kw/rev 均已加载)
    }
    let (vocab, vsha) = load_vocab(Path::new(VOCAB))?;
    let volumes = scan_tree(out_dir)?;
    let (vols, chs, secs, subs) = tree_stats(&volumes);
    let kw_obj = as_obj(&kw).cloned().unwrap_or_default();
    let rev_obj = as_obj(&rev).cloned().unwrap_or_default();
    let meta = obj_get(&kw_obj, "meta")
        .and_then(as_obj)
        .cloned()
        .unwrap_or_default();
    let meta_str = |k: &str| obj_get(&meta, k).and_then(as_str).unwrap_or("").to_string();
    let meta_int = |k: &str| obj_get(&meta, k).and_then(as_int).unwrap_or(-1);
    if meta_str("schema") != SCHEMA_KW {
        problems.push(format!("keywords schema 不符：{}", meta_str("schema")));
    }
    for (k, v) in [
        ("volumes", vols),
        ("chapters", chs),
        ("sections", secs),
        ("subsections", subs),
    ] {
        if meta_int(k) != v as i64 {
            problems.push(format!("meta.{}={:?}，树实况 {}", k, meta_int(k), v));
        }
    }
    if meta_str("vocab_sha256") != vsha {
        problems.push("vocab_sha256 不符".into());
    }
    let csha = content_sha(&volumes, out_dir);
    if meta_str("content_sha256") != csha {
        problems.push("content_sha256 不符（树内容已变）".into());
    }
    let disk_ch: HashSet<String> = obj_get(&kw_obj, "chapters")
        .and_then(as_obj)
        .map_or_default(|o| o.iter().map(|(k, _)| k.clone()).collect());
    let tree_ch: HashSet<String> = volumes
        .0
        .iter()
        .flat_map(|v| &v.chapters)
        .map(|c| c.key.clone())
        .collect();
    if disk_ch != tree_ch {
        problems.push(format!(
            "章键不符：缺 {:?}／多 {:?}",
            sd(&tree_ch, &disk_ch),
            sd(&disk_ch, &tree_ch)
        ));
    }
    let disk_sec: HashSet<String> = obj_get(&kw_obj, "sections")
        .and_then(as_obj)
        .map_or_default(|o| o.iter().map(|(k, _)| k.clone()).collect());
    let tree_sec: HashSet<String> = volumes
        .0
        .iter()
        .flat_map(|v| &v.chapters)
        .flat_map(|c| &c.sections)
        .map(|s| s.key.clone())
        .collect();
    if disk_sec != tree_sec {
        problems.push(format!(
            "节键不符：缺 {:?}／多 {:?}",
            sd(&tree_sec, &disk_sec),
            sd(&disk_sec, &tree_sec)
        ));
    }
    for v in &volumes.0 {
        for c in &v.chapters {
            for s in &c.sections {
                let row = obj_get(&kw_obj, "sections")
                    .and_then(as_obj)
                    .and_then(|o| obj_get(o, &s.key));
                let ro = row.and_then(as_obj).cloned().unwrap_or_default();
                if obj_get(&ro, "title").and_then(as_str) != Some(s.slug.as_str()) {
                    problems.push(format!("节 {} 题面不符", s.key));
                    break;
                }
                if obj_get(&ro, "subs").and_then(as_int) != Some(s.subs.len() as i64) {
                    problems.push(format!("节 {} 小节数不符", s.key));
                    break;
                }
                if obj_get(&ro, "subs_sha1").and_then(as_str) != Some(subs_sha1(s).as_str()) {
                    problems.push(format!("节 {} subs_sha1 不符", s.key));
                    break;
                }
            }
        }
    }
    if obj_get(&rev_obj, "meta")
        .and_then(as_obj)
        .and_then(|o| obj_get(o, "schema"))
        .and_then(as_str)
        != Some(SCHEMA_REV)
    {
        problems.push("theme_index schema 不符".into());
    }
    let kw_sha = sha256_hex(dumps(&kw).as_bytes());
    if obj_get(&rev_obj, "meta")
        .and_then(as_obj)
        .and_then(|o| obj_get(o, "source_sha256"))
        .and_then(as_str)
        != Some(kw_sha.as_str())
    {
        problems.push("theme_index source_sha256 不符".into());
    }
    let mut used: HashSet<String> = HashSet::new();
    if let Some(sections) = obj_get(&kw_obj, "sections").and_then(as_obj) {
        for (_, row) in sections {
            let ro = as_obj(row).cloned().unwrap_or_default();
            for cid in arr_strings(&ro, "themes")
                .into_iter()
                .chain(arr_strings(&ro, "domains"))
            {
                used.insert(cid);
            }
        }
    }
    if let Some(delta) = obj_get(&kw_obj, "subsection_delta").and_then(as_obj) {
        for (_, row) in delta {
            for cid in arr_strings(as_obj(row).unwrap_or(&Vec::new()), "add") {
                used.insert(cid);
            }
        }
    }
    let rev_keys: HashSet<String> = obj_get(&rev_obj, "themes")
        .and_then(as_obj)
        .map_or_default(|o| o.iter().map(|(k, _)| k.clone()).collect());
    if rev_keys != used {
        problems.push("反查主题集与 keywords 使用集不符".into());
    }
    let mut sec_by_theme: HashMap<String, HashSet<String>> = HashMap::new();
    if let Some(sections) = obj_get(&kw_obj, "sections").and_then(as_obj) {
        for (sid, row) in sections {
            let ro = as_obj(row).cloned().unwrap_or_default();
            for cid in arr_strings(&ro, "themes")
                .into_iter()
                .chain(arr_strings(&ro, "domains"))
            {
                sec_by_theme.entry(cid).or_default().insert(sid.clone());
            }
        }
    }
    let mut delta_by_theme: HashMap<String, HashSet<String>> = HashMap::new();
    if let Some(delta) = obj_get(&kw_obj, "subsection_delta").and_then(as_obj) {
        for (sid, row) in delta {
            for cid in arr_strings(as_obj(row).unwrap_or(&Vec::new()), "add") {
                delta_by_theme.entry(cid).or_default().insert(sid.clone());
            }
        }
    }
    if let Some(themes) = obj_get(&rev_obj, "themes").and_then(as_obj) {
        for (cid, row) in themes {
            let ro = as_obj(row).cloned().unwrap_or_default();
            let secs: HashSet<String> = arr_strings(&ro, "sections").into_iter().collect();
            let dsub: HashSet<String> = arr_strings(&ro, "delta_subsections").into_iter().collect();
            if secs != *sec_by_theme.get(cid).unwrap_or(&HashSet::new()) {
                problems.push(format!("反查节集不符：{cid}"));
            }
            if dsub != *delta_by_theme.get(cid).unwrap_or(&HashSet::new()) {
                problems.push(format!("反查差分小节集不符：{cid}"));
            }
        }
    }
    if deep {
        let (kw2, rev2) = build_docs(&volumes, &vocab, &vsha, &csha)?;
        let mut rev2 = rev2;
        if let JVal::Obj(o) = &mut rev2 {
            let kw_sha2 = sha256_hex(dumps(&kw).as_bytes());
            if let Some(JVal::Obj(m)) = o.iter_mut().find(|(k, _)| k == "meta").map(|(_, v)| v) {
                for (k, v) in m.iter_mut() {
                    if k == "source_sha256" {
                        *v = JVal::Str(kw_sha2.clone());
                    }
                }
            }
        }
        if !jval_eq(&strip_ts(&kw2), &strip_ts(&kw)) {
            problems.push("deep：keywords 全量重算不一致".into());
        }
        if !jval_eq(&strip_ts(&rev2), &strip_ts(&rev)) {
            problems.push("deep：theme_index 全量重算不一致".into());
        }
    }
    Ok(problems)
}

fn sd(a: &HashSet<String>, b: &HashSet<String>) -> Vec<String> {
    let mut v: Vec<String> = a.difference(b).cloned().collect();
    v.sort();
    v
}
fn jval_eq(a: &JVal, b: &JVal) -> bool {
    match (a, b) {
        (JVal::Null, JVal::Null) => true,
        (JVal::Bool(x), JVal::Bool(y)) => x == y,
        (JVal::Int(x), JVal::Int(y)) => x == y,
        (JVal::Str(x), JVal::Str(y)) => x == y,
        (JVal::Arr(x), JVal::Arr(y)) => {
            x.len() == y.len() && x.iter().zip(y).all(|(a, b)| jval_eq(a, b))
        }
        (JVal::Obj(x), JVal::Obj(y)) => {
            x.len() == y.len()
                && x.iter()
                    .all(|(k, v)| obj_get(y, k).is_some_and(|vv| jval_eq(v, vv)))
        }
        _ => false,
    }
}

pub(crate) fn write_all(out_dir: &Path) -> Result<Vec<String>, Fatal> {
    let (vocab, vsha) = load_vocab(Path::new(VOCAB))?;
    let volumes = scan_tree(out_dir)?;
    let csha = content_sha(&volumes, out_dir);
    let (kw_new, rev_new) = build_docs(&volumes, &vocab, &vsha, &csha)?;
    let kw_disk = load_disk(out_dir, KW)?;
    let rev_disk = load_disk(out_dir, REV)?;
    let kw_changed = kw_disk
        .as_ref()
        .is_none_or(|d| !jval_eq(&strip_ts(&kw_new), &strip_ts(d)));
    let kw_final = if kw_changed {
        kw_new.clone()
    } else {
        kw_disk.unwrap()
    };
    let kw_text = dumps(&kw_final);
    let kw_sha = sha256_hex(kw_text.as_bytes());
    let mut rev_new = rev_new;
    if let JVal::Obj(o) = &mut rev_new
        && let Some(JVal::Obj(m)) = o.iter_mut().find(|(k, _)| k == "meta").map(|(_, v)| v)
    {
        for (k, v) in m.iter_mut() {
            if k == "source_sha256" {
                *v = JVal::Str(kw_sha.clone());
            }
        }
    }
    let rev_changed = rev_disk
        .as_ref()
        .is_none_or(|d| !jval_eq(&strip_ts(&rev_new), &strip_ts(d)));
    let mut written = Vec::new();
    if kw_changed {
        crate::wo007_idempotency::write_text_lf(&out_dir.join(KW), &kw_text);
        written.push(KW.to_string());
    }
    if rev_changed {
        crate::wo007_idempotency::write_text_lf(&out_dir.join(REV), &dumps_rev(&rev_new));
        written.push(REV.to_string());
    }
    if written.is_empty() {
        println!("[skip] 内容未变，不写盘");
    } else {
        println!("[written] {}", written.join("、"));
    }
    Ok(written)
}

pub(crate) fn list_stats(out_dir: &Path) -> Result<i32, Fatal> {
    let kw = if let Some(x) = load_disk(out_dir, KW)? {
        x
    } else {
        println!("缺派生件：先跑 --write");
        return Ok(1);
    };
    let rev = if let Some(x) = load_disk(out_dir, REV)? {
        x
    } else {
        println!("缺派生件：先跑 --write");
        return Ok(1);
    };
    let _ = rev;
    let kw_obj = as_obj(&kw).cloned().unwrap_or_default();
    let meta = obj_get(&kw_obj, "meta")
        .and_then(as_obj)
        .cloned()
        .unwrap_or_default();
    let meta_int = |k: &str| obj_get(&meta, k).and_then(as_int).unwrap_or(0);
    let sections = obj_get(&kw_obj, "sections")
        .and_then(as_obj)
        .cloned()
        .unwrap_or_default();
    let delta = obj_get(&kw_obj, "subsection_delta")
        .and_then(as_obj)
        .cloned()
        .unwrap_or_default();
    let themes = obj_get(&kw_obj, "themes")
        .and_then(as_obj)
        .cloned()
        .unwrap_or_default();
    let counts: Vec<usize> = sections
        .iter()
        .map(|(_, r)| {
            let ro = as_obj(r).cloned().unwrap_or_default();
            arr_strings(&ro, "themes")
                .len()
                .saturating_add(arr_strings(&ro, "auto").len())
        })
        .collect();
    let mut share: HashMap<String, i64> = HashMap::new();
    for (_, r) in &sections {
        let ro = as_obj(r).cloned().unwrap_or_default();
        for cid in arr_strings(&ro, "themes") {
            let e = share.entry(cid).or_insert(0);
            *e = e.saturating_add(1);
        }
    }
    let mut top: Vec<(String, i64)> = share.into_iter().collect();
    top.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    let top = top.into_iter().take(5).collect::<Vec<_>>();
    let mut used: HashSet<String> = HashSet::new();
    for (_, r) in &sections {
        let ro = as_obj(r).cloned().unwrap_or_default();
        for cid in arr_strings(&ro, "themes")
            .into_iter()
            .chain(arr_strings(&ro, "domains"))
        {
            used.insert(cid);
        }
    }
    for (_, r) in &delta {
        for cid in arr_strings(as_obj(r).unwrap_or(&Vec::new()), "add") {
            used.insert(cid);
        }
    }
    let unused: Vec<String> = themes
        .iter()
        .filter(|(k, _)| !used.contains(k))
        .map(|(k, _)| k.clone())
        .collect();
    println!(
        "口径：卷 {}｜章 {}｜节 {}｜小节 {}",
        meta_int("volumes"),
        meta_int("chapters"),
        meta_int("sections"),
        meta_int("subsections")
    );
    println!(
        "词表概念 {}｜使用 {}｜未用 {}",
        themes.len(),
        used.len(),
        unused.len()
    );
    if !counts.is_empty() {
        println!(
            "节词数 min {}／max {}／均 {:.2}",
            counts.iter().min().unwrap(),
            counts.iter().max().unwrap(),
            counts.iter().sum::<usize>() as f64 / counts.len() as f64
        );
    }
    println!(
        "差分小节 {}（{:.1}%）",
        delta.len(),
        100.0 * delta.len() as f64 / (meta_int("subsections")).max(1) as f64
    );
    if let Some((cid, n)) = top.first() {
        let lab = themes
            .iter()
            .find(|(k, _)| k == cid)
            .and_then(|(_, v)| as_obj(v))
            .and_then(|o| obj_get(o, "label"))
            .and_then(as_str)
            .unwrap_or(cid);
        println!(
            "单主题最大占比 {:.1}%（{}）",
            100.0 * *n as f64 / (sections.len().max(1)) as f64,
            lab
        );
    }
    for (cid, n) in &top {
        let lab = themes
            .iter()
            .find(|(k, _)| k == cid)
            .and_then(|(_, v)| as_obj(v))
            .and_then(|o| obj_get(o, "label"))
            .and_then(as_str)
            .unwrap_or(cid)
            .to_string();
        println!(
            "  {:5.1}%  {}",
            100.0 * *n as f64 / (sections.len().max(1)) as f64,
            lab
        );
    }
    for name in [KW, REV] {
        let p = out_dir.join(name);
        if p.is_file() {
            println!(
                "{} {:.2} MB",
                name,
                p.metadata().map_or(0.0, |m| m.len() as f64 / 1048576.0)
            );
        }
    }
    Ok(0)
}

const HELP: &str = "usage: build-theme-index [--check] [--deep] [--write] [--list] [--selftest] [--help]\n\n大纲主题词索引生成器（theme-index/4）\n";

pub(crate) fn run_selftest(root: &Path) -> i32 {
    let tmp = root.join("script").join("_theme_selftest");
    let _ = std::fs::remove_dir_all(&tmp);
    let v = "第01卷-测试卷";
    let (c1, s1) = ("第001章-卷总览", "001.0-章级综合");
    let (c2, s2) = ("第002章-进程与文件系统", "002.1-进程管理");
    let (c3, s3) = ("第003章-卷末书目述评", "003.0-章级综合");
    let mkdir = |sub: String| {
        let _ = std::fs::create_dir_all(tmp.join(sub));
    };
    let wf = |sub: String, text: &str| {
        let _ = std::fs::write(tmp.join(sub), text);
    };
    mkdir(format!("{v}/{c1}/{s1}"));
    mkdir(format!("{v}/{c2}/{s2}"));
    mkdir(format!("{v}/{c3}/{s3}"));
    wf(
        format!("{v}/{c1}/{s1}/001.0.1-卷级导言.md"),
        "# 001.0.1 卷级导言\n\n**要点**：史料等级与编纂体例说明。\n",
    );
    wf(
        format!("{v}/{c2}/{s2}/002.1.1-进程调度与fork.md"),
        "# 002.1.1 进程调度与fork\n\n**要点**：进程管理中的调度器与 fork 系统调用。\n",
    );
    wf(
        format!("{v}/{c2}/{s2}/002.1.2-ZFS快照.md"),
        "# 002.1.2 ZFS快照\n\n**要点**：ZFS 文件系统的写时复制与快照。\n",
    );
    wf(
        format!("{v}/{c3}/{s3}/003.0.1-书目述评.md"),
        "# 003.0.1 书目述评\n\n**要点**：文献综述与书目述评。\n",
    );

    let rt: std::result::Result<(), String> = (|| {
        let volumes = scan_tree(&tmp).map_err(|e| e.0)?;
        let stats = tree_stats(&volumes);
        if stats != (1, 3, 3, 4) {
            return Err(format!("tree_stats={stats:?}"));
        }
        if volumes.0.first().map(|x| x.name.clone()) != Some(v.to_string()) {
            return Err("卷名".into());
        }
        let (vocab, vsha) = load_vocab(Path::new(VOCAB)).map_err(|e| e.0)?;
        let csha = content_sha(&volumes, &tmp);
        let (kw, rev) = build_docs(&volumes, &vocab, &vsha, &csha).map_err(|e| e.0)?;
        let kw_obj = as_obj(&kw).ok_or("kw 非对象")?;
        let meta = obj_get(kw_obj, "meta").and_then(as_obj).ok_or("缺 meta")?;
        if obj_get(meta, "schema").and_then(as_str) != Some(SCHEMA_KW) {
            return Err("schema".into());
        }
        let chapters = obj_get(kw_obj, "chapters")
            .and_then(as_obj)
            .ok_or("缺 chapters")?;
        let sections = obj_get(kw_obj, "sections")
            .and_then(as_obj)
            .ok_or("缺 sections")?;
        if !(chapters.len() == 3 && sections.len() == 3) {
            return Err(format!("ch={} sec={}", chapters.len(), sections.len()));
        }
        let sec_10 = obj_get(sections, "V01-C001-1.0")
            .and_then(as_obj)
            .ok_or("缺 1.0")?;
        if obj_get(sec_10, "meta").and_then(as_bool) != Some(true) {
            return Err("1.0 meta".into());
        }
        let sec_21 = obj_get(sections, "V01-C002-2.1")
            .and_then(as_obj)
            .ok_or("缺 2.1")?;
        if obj_get(sec_21, "meta").and_then(as_bool) != Some(false) {
            return Err("2.1 meta".into());
        }
        let n21 = arr_strings(sec_21, "themes")
            .len()
            .saturating_add(arr_strings(sec_21, "auto").len());
        if !(3..=6).contains(&n21) {
            return Err(format!("2.1 n={n21}"));
        }
        let rev_themes = obj_get(as_obj(&rev).ok_or("rev 非对象")?, "themes")
            .and_then(as_obj)
            .ok_or("缺 rev.themes")?;
        if rev_themes.is_empty() {
            return Err("反查为空".into());
        }
        // 负向：改字而计数不变
        wf(
            format!("{v}/{c2}/{s2}/002.1.1-进程调度与fork.md"),
            "# 002.1.1 进程调度与fork 改\n\n**要点**：进程管理中的调度器与 fork 系统调用。\n",
        );
        let volumes2 = scan_tree(&tmp).map_err(|e| e.0)?;
        let csha2 = content_sha(&volumes2, &tmp);
        let (kw2, _) = build_docs(&volumes2, &vocab, &vsha, &csha2).map_err(|e| e.0)?;
        let sections2 = obj_get(as_obj(&kw2).ok_or("kw2")?, "sections")
            .and_then(as_obj)
            .ok_or("sec2")?;
        let s2row = obj_get(sections2, "V01-C002-2.1")
            .and_then(as_obj)
            .ok_or("2.1b")?;
        let sa = obj_get(s2row, "subs_sha1")
            .and_then(as_str)
            .unwrap_or("")
            .to_string();
        let sb = obj_get(sec_21, "subs_sha1")
            .and_then(as_str)
            .unwrap_or("")
            .to_string();
        if sa == sb {
            return Err("subs_sha1 未随题面变化".into());
        }
        Ok(())
    })();
    let _ = std::fs::remove_dir_all(&tmp);
    match rt {
        Ok(()) => {
            println!("selftest: PASS（结构／元节／词数／反查／题面漂移均命中）");
            0
        }
        Err(e) => {
            println!("selftest: FAIL {e}");
            1
        }
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let out_dir = root.join(TREE);
    let mut deep = false;
    let mut write = false;
    let mut list = false;
    let mut selftest = false;
    for a in args {
        match a.as_str() {
            "--check" => {}
            "--deep" => deep = true,
            "--write" => write = true,
            "--list" => list = true,
            "--selftest" => selftest = true,
            "-h" | "--help" => {
                print!("{HELP}");
                return Ok(ExitCode::SUCCESS);
            }
            other => {
                eprintln!("build_theme_index.py: error: 无法识别的参数：{other}");
                return Ok(ExitCode::from(2));
            }
        }
    }
    if selftest {
        return Ok(ExitCode::from(run_selftest(root) as u8));
    }
    let code: i32 = if write {
        match write_all(&out_dir) {
            Ok(_) => match check_all(&out_dir, false) {
                Ok(problems) => {
                    if problems.is_empty() {
                        println!("写后复核 PASS");
                        0
                    } else {
                        println!("写后复核 FAIL {} 项：", problems.len());
                        for p in problems.iter().take(20) {
                            println!("  {p}");
                        }
                        1
                    }
                }
                Err(Fatal(m)) => {
                    eprintln!("FATAL {m}");
                    2
                }
            },
            Err(Fatal(m)) => {
                eprintln!("FATAL {m}");
                2
            }
        }
    } else if list {
        match list_stats(&out_dir) {
            Ok(c) => c,
            Err(Fatal(m)) => {
                eprintln!("FATAL {m}");
                2
            }
        }
    } else {
        match check_all(&out_dir, deep) {
            Ok(problems) => {
                if problems.is_empty() {
                    println!(
                        "主题词索引校验 PASS（schema {SCHEMA_KW}／{SCHEMA_REV}{}）",
                        if deep { "，deep" } else { "" }
                    );
                    0
                } else {
                    println!("主题词索引校验 FAIL {} 项：", problems.len());
                    for p in problems.iter().take(40) {
                        println!("  {p}");
                    }
                    1
                }
            }
            Err(Fatal(m)) => {
                eprintln!("FATAL {m}");
                2
            }
        }
    };
    Ok(ExitCode::from(code as u8))
}
