//! `dbtool build-zola`：把卷册大纲转换为 Zola 站点内容。
//!
//! 2026-12-14 由 `05-卷册大纲/目录/zola/build.ts` 迁入 Rust（009），输出逐字节对照。
//! 数据源（只读）：`05-卷册大纲/目录/data/outline.txt`（显示真值）、
//! `05-卷册大纲/第NN卷-…/` 卷树（正文真值）、`05-卷册大纲/目录/assets/`（站点图标）、
//! `05-卷册大纲/目录/zola/site.json`（站点配置：标题、主题选项、站内文案；可用
//! `--site-config` 指定其他路径）。
//!
//! 产物：`content/`（首页、卷页、章页、小节页）、`toc.json` 与 `toc.doc.*` 侧栏数据、
//! `zola.toml`、`build.sh`、`themes/<theme.toml name>/` 主题运行期文件、`static/`。
//!
//! 站点身份、主题选项与站内文案全部来自站点配置，不在本生成器里硬编码。

use anyhow::{Context, Result};
use regex::Regex;
use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::sync::LazyLock;

// ── 数据模型 ──────────────────────────────────────────────────────────────
#[derive(Clone, Default)]
struct SubNode {
    num: String,
    title: String,
    notes: Vec<String>,
}

#[derive(Clone, Default)]
struct SecNode {
    num: String,
    title: String,
    notes: Vec<String>,
    subs: Vec<SubNode>,
}

#[derive(Clone, Default)]
struct ChNode {
    no: u32,
    title: String,
    secs: Vec<SecNode>,
}

#[derive(Clone, Default)]
struct VolNode {
    no: u32,
    title: String,
    intro: Vec<String>,
    posnotes: Vec<String>,
    chs: Vec<ChNode>,
}

static RE_VOL: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^第([一二三四五六七八九十百零\d]+)卷\s+(.*)$").unwrap());
static RE_CH: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^第\s*(\d+)\s*章\s+(.*)$").unwrap());
static RE_SEC: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^- (\d+(?:\.\d+)+)(?:\s+(.*))?$").unwrap());
static RE_SUB: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^  - (\d+(?:\.\d+)+)(?:\s+(.*))?$").unwrap());
static RE_NOTE: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"〔[^〕]*〕").unwrap());
static RE_LANG: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"⟦en:([^⟧]*)⟧").unwrap());
static RE_MD_ESC: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"([\\`*_\[\]<>|#])").unwrap());
static RE_CODE_SPAN: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"(?s)(```.*?```|`[^`\n]*`)").unwrap());
static RE_TAG: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^<[^\s<>]*>").unwrap());
static RE_AUTOLINK: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"(?i)^(https?://|mailto:)").unwrap());
static RE_EMAIL: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^[^\s<>]+@[^\s<>]+$").unwrap());
static RE_VOL_DIR: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^第(\d+)卷").unwrap());
static RE_CH_DIR: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^第(\d+)章").unwrap());
static RE_SEC_DIR: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^(\d+\.\d+)-").unwrap());
static RE_SUB_FILE: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^(\d+\.\d+\.\d+)-.*\.md$").unwrap());
static RE_FM_KEY: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^([A-Za-z_]+):\s*(.*)$").unwrap());
static RE_H1: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^\s*#\s").unwrap());

fn fail(msg: &str) -> Result<u8> {
    eprintln!("[outline2zola] {msg}");
    Ok(1)
}

fn arg(args: &[String], name: &str) -> Option<String> {
    let flag = format!("--{name}");
    args.iter()
        .position(|a| *a == flag)
        .and_then(|i| args.get(i + 1).cloned())
}

// ── outline.txt 解析（与 build.ts 同判据） ────────────────────────────────
fn cn_digit(s: &str) -> Option<u32> {
    match s {
        "零" => Some(0),
        "一" => Some(1),
        "二" => Some(2),
        "三" => Some(3),
        "四" => Some(4),
        "五" => Some(5),
        "六" => Some(6),
        "七" => Some(7),
        "八" => Some(8),
        "九" => Some(9),
        _ => None,
    }
}

fn cn_to_num(s: &str) -> u32 {
    if !s.is_empty() && s.chars().all(|c| c.is_ascii_digit()) {
        return s.parse().unwrap_or(0);
    }
    if s == "十" {
        return 10;
    }
    if s.contains('十') {
        let mut parts = s.splitn(2, '十');
        let a = parts.next().unwrap_or("");
        let b = parts.next().unwrap_or("");
        let av = if a.is_empty() {
            1
        } else {
            cn_digit(a).unwrap_or(1)
        };
        let bv = if b.is_empty() {
            0
        } else {
            cn_digit(b).unwrap_or(0)
        };
        return av * 10 + bv;
    }
    if s.contains('百') {
        let mut parts = s.splitn(2, '百');
        let a = parts.next().unwrap_or("");
        let rest = parts.next().unwrap_or("");
        let av = if a.is_empty() {
            1
        } else {
            cn_digit(a).unwrap_or(1)
        };
        let rv = if rest.is_empty() {
            0
        } else {
            cn_to_num(rest.strip_prefix('零').unwrap_or(rest))
        };
        return av * 100 + rv;
    }
    cn_digit(s).unwrap_or(0)
}

fn note_groups(tail: &str) -> Vec<String> {
    let mut out: Vec<String> = RE_NOTE
        .find_iter(tail)
        .map(|m| m.as_str().to_string())
        .collect();
    let rest = RE_NOTE.replace_all(tail, "").trim().to_string();
    if !rest.is_empty() {
        out.push(rest);
    }
    out
}

#[derive(Clone, Copy, PartialEq)]
enum Mode {
    None,
    Intro,
    Posnote,
}

fn parse_outline(text: &str) -> Vec<VolNode> {
    let mut vols: Vec<VolNode> = Vec::new();
    let mut vol: Option<VolNode> = None;
    let mut ch: Option<ChNode> = None;
    let mut sec: Option<SecNode> = None;
    let mut mode = Mode::None;

    fn flush_sec(sec: &mut Option<SecNode>, ch: &mut Option<ChNode>) {
        if let (Some(s), Some(c)) = (sec.take(), ch.as_mut()) {
            c.secs.push(s);
        }
    }
    fn flush_ch(ch: &mut Option<ChNode>, vol: &mut Option<VolNode>, sec: &mut Option<SecNode>) {
        flush_sec(sec, ch);
        if let (Some(c), Some(v)) = (ch.take(), vol.as_mut()) {
            v.chs.push(c);
        }
    }
    fn flush_vol(
        vol: &mut Option<VolNode>,
        ch: &mut Option<ChNode>,
        sec: &mut Option<SecNode>,
        vols: &mut Vec<VolNode>,
        mode: &mut Mode,
    ) {
        flush_ch(ch, vol, sec);
        if let Some(v) = vol.take() {
            vols.push(v);
        }
        *mode = Mode::None;
    }

    for raw in text.split('\n') {
        let line = raw.trim_end();
        if line.trim().is_empty() {
            continue;
        }
        if let Some(body) = line.strip_prefix("# ") {
            flush_vol(&mut vol, &mut ch, &mut sec, &mut vols, &mut mode);
            let body = body.trim();
            let (no, title) = match RE_VOL.captures(body) {
                Some(c) => (
                    cn_to_num(&c[1]),
                    c.get(2)
                        .map(|m| m.as_str())
                        .unwrap_or("")
                        .trim()
                        .to_string(),
                ),
                None => ((vols.len() + 1) as u32, body.to_string()),
            };
            vol = Some(VolNode {
                no,
                title,
                ..Default::default()
            });
            mode = Mode::Intro;
            continue;
        }
        if let Some(body) = line.strip_prefix("## ") {
            flush_ch(&mut ch, &mut vol, &mut sec);
            mode = Mode::None;
            let body = body.trim();
            let (no, title) = match RE_CH.captures(body) {
                Some(c) => (
                    c[1].parse::<u32>().unwrap_or(0),
                    c.get(2)
                        .map(|m| m.as_str())
                        .unwrap_or("")
                        .trim()
                        .to_string(),
                ),
                None => (
                    vol.as_ref().map(|v| v.chs.len() as u32 + 1).unwrap_or(1),
                    body.to_string(),
                ),
            };
            ch = Some(ChNode {
                no,
                title,
                secs: Vec::new(),
            });
            continue;
        }
        if let Some(c) = RE_SEC.captures(line) {
            flush_sec(&mut sec, &mut ch);
            mode = Mode::None;
            let rest = c.get(2).map(|m| m.as_str()).unwrap_or("").trim();
            let mut it = rest.splitn(2, "@@");
            let title = it.next().unwrap_or("").trim().to_string();
            let tail = it.next().unwrap_or("");
            sec = Some(SecNode {
                num: c[1].to_string(),
                title,
                notes: if tail.is_empty() {
                    Vec::new()
                } else {
                    note_groups(tail)
                },
                subs: Vec::new(),
            });
            continue;
        }
        if let Some(c) = RE_SUB.captures(line) {
            mode = Mode::None;
            let rest = c.get(2).map(|m| m.as_str()).unwrap_or("").trim();
            let mut it = rest.splitn(2, "@@");
            let title = it.next().unwrap_or("").trim().to_string();
            let tail = it.next().unwrap_or("");
            if let Some(s) = sec.as_mut() {
                s.subs.push(SubNode {
                    num: c[1].to_string(),
                    title,
                    notes: if tail.is_empty() {
                        Vec::new()
                    } else {
                        note_groups(tail)
                    },
                });
            }
            continue;
        }
        if let Some(rest) = line.strip_prefix("> ") {
            if let Some(v) = vol.as_mut() {
                v.intro.push(rest.trim().to_string());
            }
            mode = Mode::Intro;
            continue;
        }
        if let Some(rest) = line.strip_prefix("! ") {
            if let Some(v) = vol.as_mut() {
                v.posnotes.push(rest.trim().to_string());
            }
            mode = Mode::Posnote;
            continue;
        }
        match mode {
            Mode::Intro => {
                if let Some(v) = vol.as_mut() {
                    v.intro.push(line.trim().to_string());
                }
            }
            Mode::Posnote => {
                if let Some(v) = vol.as_mut() {
                    v.posnotes.push(line.trim().to_string());
                }
            }
            Mode::None => {}
        }
    }
    flush_vol(&mut vol, &mut ch, &mut sec, &mut vols, &mut mode);
    vols
}

// ── Markdown 预处理 ──────────────────────────────────────────────────────
fn plain_title(t: &str) -> String {
    RE_LANG.replace_all(t, "$1").trim().to_string()
}

fn escape_md_inline(s: &str) -> String {
    RE_MD_ESC.replace_all(s, r"\$1").into_owned()
}

fn escape_angles_in_text(s: &str) -> String {
    let chars: Vec<char> = s.chars().collect();
    let mut out = String::new();
    let mut i = 0;
    while i < chars.len() {
        let ch = chars[i];
        if ch != '<' {
            out.push(ch);
            i += 1;
            continue;
        }
        let rest: String = chars[i..].iter().collect();
        if rest.starts_with("<!--") {
            out.push('<');
            i += 1;
            continue;
        }
        if let Some(m) = RE_TAG.find(&rest) {
            let tag = m.as_str();
            let inner = &tag[1..tag.len() - 1];
            if RE_AUTOLINK.is_match(inner) || RE_EMAIL.is_match(inner) {
                out.push_str(tag);
                i += tag.chars().count();
                continue;
            }
        }
        out.push_str("&lt;");
        i += 1;
    }
    out
}

fn escape_stray_angles(s: &str) -> String {
    let mut out = String::new();
    let mut last = 0;
    for m in RE_CODE_SPAN.find_iter(s) {
        out.push_str(&escape_angles_in_text(&s[last..m.start()]));
        out.push_str(m.as_str());
        last = m.end();
    }
    out.push_str(&escape_angles_in_text(&s[last..]));
    out
}

fn one_line(s: &str, max: usize) -> String {
    let t = s.split_whitespace().collect::<Vec<_>>().join(" ");
    if t.chars().count() > max {
        let mut cut: String = t.chars().take(max - 1).collect();
        cut.push('…');
        cut
    } else {
        t
    }
}

/// 去掉开头“空白行”：等价于 JS 的 `replace(/^\s*\n+/, "")`。
fn strip_leading_blank_lines(s: &str) -> &str {
    let end = s.find(|c: char| !c.is_whitespace()).unwrap_or(s.len());
    if s[..end].contains('\n') {
        &s[end..]
    } else {
        s
    }
}

fn note_line(notes: &[String]) -> String {
    notes
        .iter()
        .map(|n| n.trim())
        .filter(|n| !n.is_empty())
        .collect::<Vec<_>>()
        .join(" ")
}

fn parse_frontmatter(text: &str) -> (HashMap<String, String>, String) {
    let lines: Vec<&str> = text.split('\n').collect();
    let mut fm: HashMap<String, String> = HashMap::new();
    let first = lines
        .first()
        .map(|l| l.trim_start_matches('\u{feff}').trim())
        .unwrap_or("");
    if first != "---" {
        return (fm, text.to_string());
    }
    let mut i = 1;
    while i < lines.len() && lines[i].trim() != "---" {
        let Some(c) = RE_FM_KEY.captures(lines[i]) else {
            i += 1;
            continue;
        };
        let key = c[1].to_string();
        let mut val = c[2].to_string();
        if matches!(val.as_str(), "|" | "|-" | ">" | ">-") {
            let mut buf: Vec<String> = Vec::new();
            i += 1;
            while i < lines.len() && (lines[i].starts_with("  ") || lines[i].trim().is_empty()) {
                if lines[i].trim().is_empty() {
                    if !buf.is_empty() && buf.last().map(|s| !s.is_empty()).unwrap_or(false) {
                        buf.push(String::new());
                    }
                } else {
                    buf.push(lines[i].trim().to_string());
                }
                i += 1;
            }
            fm.insert(key, buf.join("\n").trim().to_string());
            continue;
        }
        if (val.starts_with('"') && val.ends_with('"'))
            || (val.starts_with('\'') && val.ends_with('\''))
        {
            val = val[1..val.len() - 1].to_string();
        }
        fm.insert(key, val.trim().to_string());
        i += 1;
    }
    (fm, lines[i + 1..].join("\n"))
}

// ── 有序 JSON（与 JSON.stringify(x, null, 2) 同形） ─────────────────────
#[derive(Clone)]
enum J {
    Obj(Vec<(String, J)>),
    Arr(Vec<J>),
    Str(String),
}

fn jkey(k: &str) -> String {
    serde_json::to_string(k).unwrap_or_else(|_| format!("\"{k}\""))
}

fn to_js_json(j: &J, level: usize) -> String {
    let pad = "  ".repeat(level + 1);
    let close = "  ".repeat(level);
    match j {
        J::Str(s) => serde_json::to_string(s).unwrap_or_default(),
        J::Arr(items) => {
            if items.is_empty() {
                return "[]".to_string();
            }
            let inner = items
                .iter()
                .map(|x| to_js_json(x, level + 1))
                .collect::<Vec<_>>()
                .join(&format!(",\n{pad}"));
            format!("[\n{pad}{inner}\n{close}]")
        }
        J::Obj(pairs) => {
            if pairs.is_empty() {
                return "{}".to_string();
            }
            let inner = pairs
                .iter()
                .map(|(k, v)| format!("{}: {}", jkey(k), to_js_json(v, level + 1)))
                .collect::<Vec<_>>()
                .join(&format!(",\n{pad}"));
            format!("{{\n{pad}{inner}\n{close}}}")
        }
    }
}

fn write_js_json(path: &Path, j: &J) -> Result<()> {
    let text = format!("{}\n", to_js_json(j, 0));
    write_file(path, &text)
}

fn write_file(path: &Path, text: &str) -> Result<()> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).with_context(|| format!("建目录失败：{}", parent.display()))?;
    }
    fs::write(path, text).with_context(|| format!("写文件失败：{}", path.display()))
}

// ── 树扫描 ──────────────────────────────────────────────────────────────
#[derive(Default)]
struct ChapterSource {
    sub_file_by_num: HashMap<String, PathBuf>,
}

struct VolumeSource {
    vol_dir: String,
    chapters: HashMap<u32, ChapterSource>,
}

fn scan_volume(
    vol: &VolNode,
    outline_root: &Path,
    vol_dir_by_no: &HashMap<u32, String>,
) -> Result<VolumeSource> {
    let Some(vol_dir) = vol_dir_by_no.get(&vol.no) else {
        anyhow::bail!("缺少卷目录 V{}", vol.no);
    };
    let vol_path = outline_root.join(vol_dir);
    let mut ch_dir_by_no: HashMap<u32, String> = HashMap::new();
    for e in fs::read_dir(&vol_path)
        .with_context(|| format!("读卷目录失败：{}", vol_path.display()))?
        .flatten()
    {
        let name = e.file_name().to_string_lossy().to_string();
        if let Some(c) = RE_CH_DIR.captures(&name) {
            ch_dir_by_no.insert(c[1].parse().unwrap_or(0), name);
        }
    }
    let mut chapters: HashMap<u32, ChapterSource> = HashMap::new();
    for ch in &vol.chs {
        let Some(ch_dir) = ch_dir_by_no.get(&ch.no) else {
            anyhow::bail!("缺少章目录 V{} C{}", vol.no, ch.no);
        };
        let ch_path = vol_path.join(ch_dir);
        let mut sec_dir_by_num: HashMap<String, String> = HashMap::new();
        for e in fs::read_dir(&ch_path)
            .with_context(|| format!("读章目录失败：{}", ch_path.display()))?
            .flatten()
        {
            let name = e.file_name().to_string_lossy().to_string();
            if let Some(c) = RE_SEC_DIR.captures(&name) {
                sec_dir_by_num.insert(c[1].to_string(), name);
            }
        }
        let mut sub_file_by_num: HashMap<String, PathBuf> = HashMap::new();
        for sec in &ch.secs {
            let Some(sec_dir) = sec_dir_by_num.get(&sec.num) else {
                anyhow::bail!("缺少节目录 V{} C{} S{}", vol.no, ch.no, sec.num);
            };
            let sec_path = ch_path.join(sec_dir);
            let mut files: HashMap<String, String> = HashMap::new();
            for e in fs::read_dir(&sec_path)
                .with_context(|| format!("读节目录失败：{}", sec_path.display()))?
                .flatten()
            {
                let name = e.file_name().to_string_lossy().to_string();
                if let Some(c) = RE_SUB_FILE.captures(&name) {
                    files.insert(c[1].to_string(), name);
                }
            }
            for sub in &sec.subs {
                let Some(f) = files.get(&sub.num) else {
                    anyhow::bail!("缺少小节文件 V{} {}", vol.no, sub.num);
                };
                sub_file_by_num.insert(sub.num.clone(), sec_path.join(f));
            }
        }
        chapters.insert(ch.no, ChapterSource { sub_file_by_num });
    }
    Ok(VolumeSource {
        vol_dir: vol_dir.clone(),
        chapters,
    })
}

// ── 站点配置（zola/site.json）与 TOML 渲染 ──────────────────────────────

fn toml_key(key: &str) -> String {
    if !key.is_empty()
        && key
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '-')
    {
        key.to_string()
    } else {
        jkey(key)
    }
}

fn is_safe_feed_file_name(text: &str) -> bool {
    !text.is_empty()
        && !text.starts_with('.')
        && text
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '-' || c == '.')
}

fn is_safe_content_glob(text: &str) -> bool {
    !text.is_empty()
        && !text.starts_with('/')
        && !text.starts_with('\\')
        && !text.contains("..")
        && !text.contains(':')
        && text
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || matches!(c, '*' | '?' | '.' | '/' | '_' | '-'))
}

fn has_control_char(text: &str) -> bool {
    text.chars().any(|c| {
        let cp = c as u32;
        cp < 0x20 || (0x7f..=0x9f).contains(&cp)
    })
}

fn json_has_control(value: &serde_json::Value) -> bool {
    match value {
        serde_json::Value::String(text) => has_control_char(text),
        serde_json::Value::Array(items) => items.iter().any(json_has_control),
        serde_json::Value::Object(map) => map
            .iter()
            .any(|(key, item)| key.is_empty() || has_control_char(key) || json_has_control(item)),
        _ => false,
    }
}

// ── Zola 0.23.6 配置子表的严格校验 ──────────────────────────────────────────
//
// Zola 的 Markdown / Highlighting 结构带 `#[serde(deny_unknown_fields)]`，
// Slugify / LinkChecker / Search 也只接受固定字段与取值：写错一个键或类型，
// `zola build` 会在读配置时直接报错退出。这里在生成期就按 0.23.6 源码校验，
// 与主题多书构建器（`gitbook2zola-core::multidoc::site`）的口径保持一致，
// 让站点配置的错误在生成阶段以中文信息报出，而不是等到构建才失败。

const ZOLA_SLUGIFY_STRATEGIES: &[&str] = &["on", "safe", "off"];
const ZOLA_LINK_CHECKER_LEVELS: &[&str] = &["error", "warn"];
const ZOLA_INSERT_ANCHORS: &[&str] = &["left", "right", "heading", "none"];
const ZOLA_SEARCH_INDEX_FORMATS: &[&str] = &[
    "elasticlunr_json",
    "elasticlunr_javascript",
    "fuse_json",
    "fuse_javascript",
];
const ZOLA_DATA_ATTR_POSITIONS: &[&str] = &["pre", "code", "both", "none"];
const ZOLA_HIGHLIGHT_STYLES: &[&str] = &["inline", "class"];

fn zola_error(errors: &mut Vec<String>, message: String) {
    errors.push(message);
}

fn zola_enum(
    errors: &mut Vec<String>,
    name: &str,
    value: &serde_json::Value,
    allowed: &[&str],
) {
    match value.as_str() {
        Some(text) if allowed.contains(&text) => {}
        _ => zola_error(errors, format!("{name} 的取值必须是 {allowed:?} 之一")),
    }
}

fn zola_bool(errors: &mut Vec<String>, name: &str, value: &serde_json::Value) {
    if value.as_bool().is_none() {
        zola_error(errors, format!("{name} 必须是布尔值"));
    }
}

fn zola_string(errors: &mut Vec<String>, name: &str, value: &serde_json::Value) {
    match value.as_str() {
        Some(text) if !text.is_empty() && !has_control_char(text) => {}
        _ => zola_error(
            errors,
            format!("{name} 必须是非空且无控制字符的字符串"),
        ),
    }
}

fn zola_string_array(errors: &mut Vec<String>, name: &str, value: &serde_json::Value) {
    let Some(items) = value.as_array() else {
        zola_error(errors, format!("{name} 必须是字符串数组"));
        return;
    };
    for item in items {
        zola_string(errors, name, item);
    }
}

fn validate_zola_slugify(value: &serde_json::Value, errors: &mut Vec<String>) {
    let Some(table) = value.as_object() else {
        zola_error(errors, "zola.slugify 必须是对象".to_string());
        return;
    };
    for (key, item) in table {
        match key.as_str() {
            "paths" | "taxonomies" | "anchors" => zola_enum(
                errors,
                &format!("zola.slugify.{key}"),
                item,
                ZOLA_SLUGIFY_STRATEGIES,
            ),
            "paths_keep_dates" => zola_bool(errors, "zola.slugify.paths_keep_dates", item),
            other => zola_error(errors, format!("不支持的 [zola.slugify] 键：{other}")),
        }
    }
}

fn validate_zola_link_checker(value: &serde_json::Value, errors: &mut Vec<String>) {
    let Some(table) = value.as_object() else {
        zola_error(errors, "zola.link_checker 必须是对象".to_string());
        return;
    };
    for (key, item) in table {
        match key.as_str() {
            "internal_level" | "external_level" => zola_enum(
                errors,
                &format!("zola.link_checker.{key}"),
                item,
                ZOLA_LINK_CHECKER_LEVELS,
            ),
            "skip_prefixes" | "skip_anchor_prefixes" | "ignored_files" => {
                zola_string_array(errors, &format!("zola.link_checker.{key}"), item)
            }
            other => zola_error(
                errors,
                format!("不支持的 [zola.link_checker] 键：{other}"),
            ),
        }
    }
}

fn validate_zola_search(value: &serde_json::Value, errors: &mut Vec<String>) {
    let Some(table) = value.as_object() else {
        zola_error(errors, "zola.search 必须是对象".to_string());
        return;
    };
    for (key, item) in table {
        match key.as_str() {
            "include_title"
            | "include_content"
            | "include_description"
            | "include_date"
            | "include_path" => zola_bool(errors, &format!("zola.search.{key}"), item),
            "truncate_content_length" => match item.as_i64() {
                Some(length) if length >= 0 => {}
                _ => zola_error(
                    errors,
                    "zola.search.truncate_content_length 必须是非负整数".to_string(),
                ),
            },
            "index_format" => zola_enum(
                errors,
                "zola.search.index_format",
                item,
                ZOLA_SEARCH_INDEX_FORMATS,
            ),
            other => zola_error(errors, format!("不支持的 [zola.search] 键：{other}")),
        }
    }
}

fn validate_zola_highlighting(value: &serde_json::Value, errors: &mut Vec<String>) {
    let Some(table) = value.as_object() else {
        zola_error(
            errors,
            "zola.markdown.highlighting 必须是对象".to_string(),
        );
        return;
    };
    let mut has_theme = false;
    let mut has_light = false;
    let mut has_dark = false;
    for (key, item) in table {
        match key.as_str() {
            "error_on_missing_language" | "add_color_scheme" => zola_bool(
                errors,
                &format!("zola.markdown.highlighting.{key}"),
                item,
            ),
            "style" => zola_enum(
                errors,
                "zola.markdown.highlighting.style",
                item,
                ZOLA_HIGHLIGHT_STYLES,
            ),
            "data_attr_position" => zola_enum(
                errors,
                "zola.markdown.highlighting.data_attr_position",
                item,
                ZOLA_DATA_ATTR_POSITIONS,
            ),
            "theme" => {
                has_theme = true;
                zola_string(errors, "zola.markdown.highlighting.theme", item);
            }
            "light_theme" => {
                has_light = true;
                zola_string(errors, "zola.markdown.highlighting.light_theme", item);
            }
            "dark_theme" => {
                has_dark = true;
                zola_string(errors, "zola.markdown.highlighting.dark_theme", item);
            }
            "extra_grammars" | "extra_themes" => zola_string_array(
                errors,
                &format!("zola.markdown.highlighting.{key}"),
                item,
            ),
            other => zola_error(
                errors,
                format!("不支持的 [zola.markdown.highlighting] 键：{other}"),
            ),
        }
    }
    if has_theme && (has_light || has_dark) {
        zola_error(
            errors,
            "zola.markdown.highlighting.theme 与 light_theme/dark_theme 不能同时设置"
                .to_string(),
        );
    }
}

fn validate_zola_markdown(value: &serde_json::Value, errors: &mut Vec<String>) {
    let Some(table) = value.as_object() else {
        zola_error(errors, "zola.markdown 必须是对象".to_string());
        return;
    };
    const BOOLS: &[&str] = &[
        "render_emoji",
        "external_links_target_blank",
        "external_links_no_follow",
        "external_links_no_referrer",
        "external_links_external",
        "smart_punctuation",
        "definition_list",
        "bottom_footnotes",
        "lazy_async_image",
        "github_alerts",
    ];
    for (key, item) in table {
        match key.as_str() {
            k if BOOLS.contains(&k) => zola_bool(errors, &format!("zola.markdown.{k}"), item),
            "external_links_class" => {
                match item.as_str() {
                    Some(text) if !has_control_char(text) => {}
                    _ => zola_error(
                        errors,
                        "zola.markdown.external_links_class 必须是无控制字符的字符串"
                            .to_string(),
                    ),
                }
            }
            "insert_anchor_links" => zola_enum(
                errors,
                "zola.markdown.insert_anchor_links",
                item,
                ZOLA_INSERT_ANCHORS,
            ),
            "highlighting" => validate_zola_highlighting(item, errors),
            other => zola_error(errors, format!("不支持的 [zola.markdown] 键：{other}")),
        }
    }
}

/// 输出 `[markdown.highlighting]`：默认写双主题 `light_theme`/`dark_theme`；
/// 站点显式覆盖 `theme` 时不能再补写这两个默认值（Zola 要求 `theme` 与
/// 双主题字段互斥，同时出现会让配置初始化直接失败）。
fn emit_highlighting_table(
    out: &mut String,
    overrides: &Option<serde_json::Value>,
    base_url: &str,
) {
    let uses_theme = cfg_object_value(overrides, "theme").is_some();
    let mut defaults: Vec<(&str, &str)> = vec![("style", "\"inline\"")];
    if !uses_theme {
        defaults.push(("light_theme", "\"github-light\""));
        defaults.push(("dark_theme", "\"github-dark\""));
    }
    defaults.push(("error_on_missing_language", "false"));
    defaults.push(("data_attr_position", "\"pre\""));
    defaults.push(("add_color_scheme", "false"));
    emit_cfg_table(
        out,
        "markdown.highlighting",
        overrides,
        &defaults,
        base_url,
    );
}

/// 把字符串中的全部 `{base_url}` 换成命令行给定的站点基址。
fn replace_all_text(text: &str, needle: &str, replacement: &str) -> String {
    let mut out = String::new();
    let mut rest = text;
    while let Some(pos) = rest.find(needle) {
        out.push_str(&rest[..pos]);
        out.push_str(replacement);
        rest = &rest[pos + needle.len()..];
    }
    out.push_str(rest);
    out
}

/// 按配置模板替换 `{name}` 占位符（只替换一次一遍，不递归展开替换值）。
fn fill_template(template: &str, values: &[(&str, String)]) -> String {
    let mut out = template.to_string();
    for (needle, value) in values {
        out = replace_all_text(&out, needle, value.as_str());
    }
    out
}

/// 把 JSON 值渲染为 TOML 内联表达式；嵌套对象与对象数组都保持内联形态。
fn toml_inline(value: &serde_json::Value, base_url: &str) -> String {
    match value {
        serde_json::Value::Null => "\"\"".to_string(),
        serde_json::Value::Bool(flag) => flag.to_string(),
        serde_json::Value::Number(n) => n
            .as_i64()
            .map(|i| i.to_string())
            .unwrap_or_else(|| {
                n.as_f64()
                    .map(|f| format!("{f}"))
                    .unwrap_or_else(|| "0".to_string())
            }),
        serde_json::Value::String(text) => {
            jkey(&replace_all_text(text, "{base_url}", base_url))
        }
        serde_json::Value::Array(items) => {
            let parts: Vec<String> = items
                .iter()
                .map(|item| toml_inline(item, base_url))
                .collect();
            format!("[{}]", parts.join(", "))
        }
        serde_json::Value::Object(map) => {
            if map.is_empty() {
                "{}".to_string()
            } else {
                let parts: Vec<String> = map
                    .iter()
                    .map(|(key, item)| {
                        format!("{} = {}", toml_key(key), toml_inline(item, base_url))
                    })
                    .collect();
                format!("{{ {} }}", parts.join(", "))
            }
        }
    }
}

/// 读取站点配置的 `zola.<key>`。
fn zola_value(site: &serde_json::Value, key: &str) -> Option<serde_json::Value> {
    site.get("zola")
        .and_then(serde_json::Value::as_object)
        .and_then(|map| map.get(key))
        .cloned()
}

fn cfg_object_value(
    overrides: &Option<serde_json::Value>,
    key: &str,
) -> Option<serde_json::Value> {
    if let Some(value) = overrides {
        if let Some(map) = value.as_object() {
            return map.get(key).cloned();
        }
    }
    None
}

/// 输出一个 `[header]` 表：默认值保持文档顺序，`overrides` 覆盖同名键，
/// 其他标量/数组键按名补出（嵌套对象由调用方单独输出）。
fn emit_cfg_table(
    out: &mut String,
    header: &str,
    overrides: &Option<serde_json::Value>,
    defaults: &[(&str, &str)],
    base_url: &str,
) {
    out.push_str(&format!("\n[{header}]\n"));
    let mut seen: Vec<String> = Vec::new();
    for (key, fallback) in defaults {
        seen.push((*key).to_string());
        let value = cfg_object_value(overrides, key)
            .map(|item| toml_inline(&item, base_url))
            .unwrap_or_else(|| (*fallback).to_string());
        out.push_str(&format!("{key} = {value}\n"));
    }
    if let Some(value) = overrides {
        if let Some(map) = value.as_object() {
            for (key, item) in map.iter() {
                if seen.iter().any(|k| k.as_str() == key.as_str()) || item.is_object() {
                    continue;
                }
                out.push_str(&format!(
                    "{} = {}\n",
                    toml_key(key),
                    toml_inline(item, base_url)
                ));
            }
        }
    }
}

// ── 主题运行期文件复制与主题名 ──────────────────────────────────────────

/// 复制主题运行期需要的目录（只复制普通文件与目录，跳过符号链接，按规范化
/// 已访问目录集合防重解析环）。
fn copy_dir_safe(src: &Path, dest: &Path) -> Result<()> {
    let root = fs::canonicalize(src)?;
    let mut visited: Vec<PathBuf> = vec![root.clone()];
    copy_dir_safe_walk(&root, dest, &root, &mut visited)
}

fn copy_dir_safe_walk(
    src: &Path,
    dest: &Path,
    root: &Path,
    visited: &mut Vec<PathBuf>,
) -> Result<()> {
    fs::create_dir_all(dest)?;
    for entry in fs::read_dir(src)?.flatten() {
        let name = entry.file_name().to_string_lossy().to_string();
        let s = src.join(&name);
        let d = dest.join(&name);
        let metadata = fs::symlink_metadata(&s)?;
        if metadata.file_type().is_symlink() {
            continue;
        }
        if metadata.is_dir() {
            let real = fs::canonicalize(&s)?;
            if !real.starts_with(root) || visited.contains(&real) {
                continue;
            }
            visited.push(real.clone());
            copy_dir_safe_walk(&real, &d, root, visited)?;
        } else if metadata.is_file() {
            let real = fs::canonicalize(&s)?;
            if !real.starts_with(root) {
                continue;
            }
            fs::copy(&real, &d)?;
        }
    }
    Ok(())
}

/// 读取主题 `theme.toml` 顶层的 `name = "..."`，作为生成配置的主题名与
/// `themes/<name>` 挂载目录名；不在生成器里硬编码主题名。
fn read_theme_name(theme: &Path) -> Option<String> {
    let Ok(text) = fs::read_to_string(theme.join("theme.toml")) else {
        return None;
    };
    for raw in text.split('\n') {
        let line = raw.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        if line.starts_with('[') {
            break;
        }
        if let Some(rest) = line.strip_prefix("name") {
            if let Some(rest) = rest.trim().strip_prefix("=") {
                let value = rest.trim();
                if value.starts_with('"') && value.ends_with('"') && value.len() >= 2 {
                    let name = &value[1..value.len() - 1];
                    if !name.is_empty()
                        && name != "."
                        && name != ".."
                        && name
                            .chars()
                            .all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_' || c == '.')
                    {
                        return Some(name.to_string());
                    }
                }
            }
        }
    }
    None
}

// ── 主流程 ──────────────────────────────────────────────────────────────
pub fn run(root: &Path, args: &[String]) -> Result<u8> {
    let out_dir = arg(args, "out");
    let theme_dir = arg(args, "theme");
    let base_url_raw = arg(args, "base-url");
    let limit_vol: u32 = arg(args, "limit-vol")
        .and_then(|v| v.parse().ok())
        .unwrap_or(0);
    let (Some(out_dir), Some(theme_dir), Some(base_url_raw)) = (out_dir, theme_dir, base_url_raw)
    else {
        if arg(args, "out").is_none() {
            return fail("缺少 --out");
        }
        if arg(args, "theme").is_none() {
            return fail("缺少 --theme");
        }
        return fail("缺少 --base-url");
    };
    let base_url = base_url_raw.trim_end_matches('/').to_string();
    let theme = PathBuf::from(&theme_dir);
    if !theme.join("theme.toml").is_file() {
        return fail(&format!("主题目录无效：{theme_dir}"));
    }
    let build_script_path = theme.join("scripts").join("build-site.sh");
    let build_script = fs::read_to_string(&build_script_path)
        .with_context(|| format!("主题缺少统一构建脚本：{}", build_script_path.display()))?;
    let catalog = root.join("05-卷册大纲").join("目录");
    let outline_root = root.join("05-卷册大纲");
    let repo_root = root.to_path_buf();
    let outline_path = catalog.join("data").join("outline.txt");
    if !outline_path.is_file() {
        return fail(&format!("缺少 outline.txt：{}", outline_path.display()));
    }

    // 站点配置：标题、主题选项（[extra] 通用透传与 [zola] 顶层覆盖）、站内文案模板
    // 与站点资源文件名全部来自 site.json；默认位于 05-卷册大纲/目录/zola/site.json。
    let site_config_path = arg(args, "site-config")
        .map(|path| PathBuf::from(&path))
        .unwrap_or_else(|| catalog.join("zola").join("site.json"));
    let site_text = fs::read_to_string(&site_config_path)
        .with_context(|| format!("读站点配置失败：{}", site_config_path.display()))?;
    let site: serde_json::Value = match serde_json::from_str(&site_text) {
        Ok(value) => value,
        Err(_) => {
            return fail(&format!(
                "站点配置不是合法 JSON：{}",
                site_config_path.display()
            ))
        }
    };
    let Some(site_map) = site.as_object() else {
        return fail("站点配置顶层必须是 JSON 对象");
    };
    let Some(title) = site_map
        .get("title")
        .and_then(serde_json::Value::as_str)
        .map(|text| text.to_string())
    else {
        return fail("站点配置缺少字符串键 title");
    };
    let Some(description) = site_map
        .get("description")
        .and_then(serde_json::Value::as_str)
        .map(|text| text.to_string())
    else {
        return fail("站点配置缺少字符串键 description");
    };
    let Some(default_language) = site_map
        .get("default_language")
        .and_then(serde_json::Value::as_str)
        .map(|text| text.to_string())
    else {
        return fail("站点配置缺少字符串键 default_language");
    };
    let content_map = site_map
        .get("content")
        .and_then(serde_json::Value::as_object);
    let content_text = |key: &str| -> String {
        content_map
            .and_then(|map| map.get(key))
            .and_then(serde_json::Value::as_str)
            .map(|text| text.to_string())
            .unwrap_or_default()
    };
    let volume_heading = content_text("volume_heading");
    let chapter_heading = content_text("chapter_heading");
    let volume_summary = content_text("volume_summary");
    let chapter_index_heading = content_text("chapter_index_heading");
    let volume_description = content_text("volume_description");
    let chapter_description = content_text("chapter_description");
    let volume_toc_label = content_text("volume_toc_label");
    let chapter_toc_label = content_text("chapter_toc_label");
    let root_toc_label = content_text("root_toc_label");
    let home_body_template = content_text("home_body");
    if volume_heading.is_empty()
        || chapter_heading.is_empty()
        || volume_summary.is_empty()
        || chapter_index_heading.is_empty()
        || volume_description.is_empty()
        || chapter_description.is_empty()
        || volume_toc_label.is_empty()
        || chapter_toc_label.is_empty()
        || root_toc_label.is_empty()
        || home_body_template.is_empty()
    {
        return fail("站点配置 content 缺少必需的文案模板键");
    }
    let Some(theme_name) = read_theme_name(&theme) else {
        return fail(&format!(
            "theme.toml 缺少合法的顶层 name：{}",
            theme.join("theme.toml").display()
        ));
    };
    if let Some(value) = site_map.get("zola") {
        if json_has_control(value) {
            return fail("站点配置 zola 不能包含控制字符或空键名");
        }
        let Some(table) = value.as_object() else {
            return fail("站点配置 zola 必须是对象");
        };
        for (key, item) in table.iter() {
            if matches!(
                key.as_str(),
                "compile_sass"
                    | "minify_html"
                    | "build_search_index"
                    | "generate_feeds"
                    | "feed_filenames"
                    | "feed_limit"
                    | "generate_sitemap"
                    | "generate_robots_txt"
                    | "skip_content_templating"
                    | "hard_link_static"
                    | "slugify"
                    | "markdown"
                    | "link_checker"
                    | "search"
            ) {
                if matches!(
                    key.as_str(),
                    "compile_sass"
                        | "minify_html"
                        | "build_search_index"
                        | "generate_feeds"
                        | "generate_sitemap"
                        | "generate_robots_txt"
                        | "hard_link_static"
                ) {
                    if item.as_bool().is_none() {
                        return fail(&format!("zola.{key} 必须是布尔值"));
                    }
                } else if key.as_str() == "feed_limit" {
                    if item.as_i64().is_none() {
                        return fail("zola.feed_limit 必须是整数");
                    }
                } else if matches!(key.as_str(), "feed_filenames" | "skip_content_templating")
                {
                    let Some(items) = item.as_array() else {
                        return fail(&format!("zola.{key} 必须是字符串数组"));
                    };
                    for entry in items {
                        let Some(text) = entry.as_str() else {
                            return fail(&format!("zola.{key} 的每一项必须是字符串"));
                        };
                        let safe = if key.as_str() == "feed_filenames" {
                            is_safe_feed_file_name(text)
                        } else {
                            is_safe_content_glob(text)
                        };
                        if !safe {
                            return fail(&format!(
                                "zola.{key} 含不安全的路径形态：{text}"
                            ));
                        }
                    }
                } else if item.as_object().is_none() {
                    return fail(&format!("zola.{key} 必须是对象"));
                } else {
                    let mut errors: Vec<String> = Vec::new();
                    match key.as_str() {
                        "slugify" => validate_zola_slugify(item, &mut errors),
                        "markdown" => validate_zola_markdown(item, &mut errors),
                        "link_checker" => validate_zola_link_checker(item, &mut errors),
                        "search" => validate_zola_search(item, &mut errors),
                        _ => {}
                    }
                    if let Some(first) = errors.first() {
                        return fail(first);
                    }
                }
            } else {
                return fail(&format!("不支持的站点配置 zola 键：{key}"));
            }
        }
    }
    let out_given = PathBuf::from(&out_dir);
    let out_abs = std::path::absolute(&out_given).unwrap_or(out_given.clone());
    for p in [&repo_root, &outline_root, &catalog] {
        let p = std::path::absolute(p).unwrap_or(p.clone());
        if out_abs == p || out_abs.parent().is_none() {
            return fail(&format!("拒绝把输出目录设为 {}", out_abs.display()));
        }
    }
    // --check：生成到临时目录，与 --out 现有内容逐文件比对，不写目标。
    let check_only = args.iter().any(|a| a == "--check");
    let out = if check_only {
        let tmp =
            std::env::temp_dir().join(format!("dbtool_build_zola_check_{}", std::process::id()));
        let _ = fs::remove_dir_all(&tmp);
        tmp
    } else {
        out_given.clone()
    };

    let text = fs::read_to_string(&outline_path)
        .with_context(|| format!("读 outline.txt 失败：{}", outline_path.display()))?;
    let outline = parse_outline(&text);
    if outline.is_empty() {
        return fail("outline.txt 未解析出任何卷");
    }
    let selected: Vec<VolNode> = if limit_vol > 0 {
        outline
            .iter()
            .filter(|v| v.no <= limit_vol)
            .cloned()
            .collect()
    } else {
        outline.clone()
    };
    if selected.is_empty() {
        return fail(&format!("--limit-vol {limit_vol} 没有匹配的卷"));
    }

    let mut vol_dir_by_no: HashMap<u32, String> = HashMap::new();
    for e in fs::read_dir(&outline_root)? {
        let e = e?;
        let name = e.file_name().to_string_lossy().to_string();
        if let Some(c) = RE_VOL_DIR.captures(&name) {
            vol_dir_by_no.insert(c[1].parse().unwrap_or(0), name);
        }
    }

    // 输出目录整体重建（与 TS 版一致）。
    let _ = fs::remove_dir_all(&out);
    fs::create_dir_all(&out)?;

    // 主题运行期文件：只复制 Zola 构建需要的目录与主题声明文件，不做整仓复制
    // 也不需要维护会过时的跳过清单。
    let theme_dest = out.join("themes").join(&theme_name);
    fs::create_dir_all(&theme_dest)?;
    for name in ["templates", "sass", "static"] {
        let src = theme.join(name);
        if src.is_dir() {
            copy_dir_safe(&src, &theme_dest.join(name))?;
        }
    }
    for name in [
        "theme.toml",
        "LICENSE",
        "THIRD-PARTY-NOTICES.md",
        "README.md",
    ] {
        let src = theme.join(name);
        if src.is_file() {
            fs::copy(&src, theme_dest.join(name))?;
        }
    }

    // 站点图标等静态资源文件名由 site.json 指定，源目录固定为目录/assets/。
    let static_dir = out.join("static");
    fs::create_dir_all(&static_dir)?;
    if let Some(assets_value) = site_map.get("site_assets") {
        let Some(assets) = assets_value.as_array() else {
            return fail("站点配置 site_assets 必须是数组");
        };
        for item in assets {
            let Some(name) = item.as_str() else {
                return fail("站点配置 site_assets 的每一项必须是字符串");
            };
            if !is_safe_feed_file_name(name) {
                return fail(&format!("站点配置 site_assets 含不安全文件名：{name}"));
            }
            let p = catalog.join("assets").join(name);
            if p.is_file() {
                fs::copy(&p, static_dir.join(name))?;
            }
        }
    }

    // 生成 zola.toml：身份来自 site.json，主题名来自 theme.toml；Zola 顶层设置
    // 有通用默认值，site.json 的 zola 对象可覆盖；extra 对象全部键原样透传到
    // [extra]（嵌套对象与数组转成 TOML 内联形态，字符串里的 {base_url} 替换为
    // 命令行基址）。
    let zola_bool = |key: &str, fallback: bool| -> bool {
        zola_value(&site, key)
            .and_then(|value| value.as_bool())
            .unwrap_or(fallback)
    };
    let zola_json_or = |key: &str, fallback: &str| -> String {
        zola_value(&site, key)
            .map(|value| toml_inline(&value, &base_url))
            .unwrap_or_else(|| fallback.to_string())
    };
    let mut zola_toml = String::new();
    zola_toml.push_str(&format!("base_url = {}\n", jkey(&base_url)));
    zola_toml.push_str(&format!("title = {}\n", jkey(&title)));
    zola_toml.push_str(&format!("description = {}\n", jkey(&description)));
    zola_toml.push_str(&format!(
        "default_language = {}\n",
        jkey(&default_language)
    ));
    zola_toml.push_str(&format!("theme = {}\n", jkey(&theme_name)));
    zola_toml.push_str(&format!("compile_sass = {}\n", zola_bool("compile_sass", false)));
    zola_toml.push_str(&format!("minify_html = {}\n", zola_bool("minify_html", true)));
    zola_toml.push_str(&format!(
        "build_search_index = {}\n",
        zola_bool("build_search_index", false)
    ));
    zola_toml.push_str(&format!(
        "generate_feeds = {}\n",
        zola_bool("generate_feeds", true)
    ));
    zola_toml.push_str(&format!(
        "feed_filenames = {}\n",
        zola_json_or("feed_filenames", "[\"feed.xml\"]")
    ));
    zola_toml.push_str(&format!(
        "feed_limit = {}\n",
        zola_json_or("feed_limit", "20")
    ));
    zola_toml.push_str(&format!(
        "generate_sitemap = {}\n",
        zola_bool("generate_sitemap", true)
    ));
    zola_toml.push_str(&format!(
        "generate_robots_txt = {}\n",
        zola_bool("generate_robots_txt", true)
    ));
    if let Some(value) = zola_value(&site, "hard_link_static") {
        zola_toml.push_str(&format!(
            "hard_link_static = {}\n",
            toml_inline(&value, &base_url)
        ));
    }
    zola_toml.push_str(&format!(
        "skip_content_templating = {}\n",
        zola_json_or("skip_content_templating", "[\"**/*.md\"]")
    ));

    let slugify_over = zola_value(&site, "slugify");
    emit_cfg_table(
        &mut zola_toml,
        "slugify",
        &slugify_over,
        &[
            ("paths", "\"safe\""),
            ("taxonomies", "\"on\""),
            ("anchors", "\"on\""),
        ],
        &base_url,
    );
    let markdown_over = zola_value(&site, "markdown");
    emit_cfg_table(
        &mut zola_toml,
        "markdown",
        &markdown_over,
        &[
            ("smart_punctuation", "false"),
            ("bottom_footnotes", "true"),
            ("lazy_async_image", "false"),
            ("github_alerts", "true"),
            ("insert_anchor_links", "\"right\""),
            ("external_links_target_blank", "true"),
            ("external_links_no_referrer", "true"),
            ("external_links_external", "false"),
        ],
        &base_url,
    );
    let highlighting_over = cfg_object_value(&markdown_over, "highlighting");
    emit_highlighting_table(&mut zola_toml, &highlighting_over, &base_url);
    let link_checker_over = zola_value(&site, "link_checker");
    emit_cfg_table(
        &mut zola_toml,
        "link_checker",
        &link_checker_over,
        &[("internal_level", "\"error\"")],
        &base_url,
    );
    if let Some(search_over) = zola_value(&site, "search") {
        emit_cfg_table(
            &mut zola_toml,
            "search",
            &Some(search_over),
            &[],
            &base_url,
        );
    }

    zola_toml.push_str("\n[extra]\n");
    if let Some(extra_value) = site_map.get("extra") {
        if json_has_control(extra_value) {
            return fail("站点配置 extra 不能包含控制字符或空键名");
        }
        let Some(extra_map) = extra_value.as_object() else {
            return fail("站点配置 extra 必须是对象");
        };
        for (key, item) in extra_map.iter() {
            zola_toml.push_str(&format!(
                "{} = {}\n",
                toml_key(key),
                toml_inline(item, &base_url)
            ));
        }
    }
    write_file(&out.join("zola.toml"), &zola_toml)?;
    write_file(&out.join("build.sh"), &build_script)?;
    let pagefind_config = theme.join("pagefind.yml");
    if pagefind_config.is_file() {
        fs::copy(&pagefind_config, out.join("pagefind.yml")).with_context(|| {
            format!(
                "复制主题 pagefind.yml 失败：{}",
                pagefind_config.display()
            )
        })?;
    }

    let pad2 = |n: u32| format!("{n:02}");

    // 全书页序（上一页／下一页）。
    let mut page_order: Vec<(String, String, String)> = Vec::new(); // key,title,path
    for vol in &selected {
        for ch in &vol.chs {
            for sec in &ch.secs {
                for sub in &sec.subs {
                    let slug = sub.num.replace('.', "-");
                    page_order.push((
                        format!("{}/{}", vol.no, sub.num),
                        format!("{} {}", sub.num, plain_title(&sub.title)),
                        format!("@/v{}/c{}/{slug}.md", pad2(vol.no), pad2(ch.no)),
                    ));
                }
            }
        }
    }
    let page_order_index: HashMap<String, usize> = page_order
        .iter()
        .enumerate()
        .map(|(i, p)| (p.0.clone(), i))
        .collect();

    let mut total_chs: u64 = 0;
    let mut total_secs: u64 = 0;
    let mut total_subs: u64 = 0;
    let mut volume_rows: Vec<String> = Vec::new();
    let mut root_items: Vec<J> = Vec::new();
    let mut root_keys: Vec<J> = Vec::new();

    for vol in &selected {
        let src = scan_volume(vol, &outline_root, &vol_dir_by_no)?;
        let v_seg = format!("v{}", pad2(vol.no));
        let vol_title = fill_template(
            &volume_heading,
            &[
                ("{no}", format!("{}", vol.no)),
                ("{title}", plain_title(&vol.title)),
            ],
        );
        let ch_count = vol.chs.len() as u64;
        let sec_count: u64 = vol.chs.iter().map(|c| c.secs.len() as u64).sum();
        let sub_count: u64 = vol
            .chs
            .iter()
            .map(|c| c.secs.iter().map(|s| s.subs.len() as u64).sum::<u64>())
            .sum();
        total_chs += ch_count;
        total_secs += sec_count;
        total_subs += sub_count;

        let mut vol_body: Vec<String> = vec![
            format!("# {} {{#vol-{}}}", escape_md_inline(&vol_title), vol.no),
            String::new(),
        ];
        for line in &vol.intro {
            vol_body.push(format!("> {line}"));
        }
        if !vol.intro.is_empty() {
            vol_body.push(String::new());
        }
        for line in &vol.posnotes {
            vol_body.push(format!("> {line}"));
        }
        if !vol.posnotes.is_empty() {
            vol_body.push(String::new());
        }
        vol_body.push(fill_template(
            &volume_summary,
            &[
                ("{ch_count}", format!("{ch_count}")),
                ("{sec_count}", format!("{sec_count}")),
                ("{sub_count}", format!("{sub_count}")),
            ],
        ));
        vol_body.push(String::new());
        vol_body.push(format!("## {chapter_index_heading}"));
        vol_body.push(String::new());

        let mut vol_chapter_items: Vec<J> = Vec::new();
        let mut vol_keys: Vec<J> = vec![J::Str(v_seg.clone())];
        for ch in &vol.chs {
            let c_seg = format!("{v_seg}/c{}", pad2(ch.no));
            let ch_title = fill_template(
                &chapter_heading,
                &[
                    ("{no}", format!("{}", ch.no)),
                    ("{title}", plain_title(&ch.title)),
                ],
            );
            vol_body.push(format!(
                "### [{}](@/{c_seg}/_index.md) {{#vol-{}-ch-{}}}",
                escape_md_inline(&ch_title),
                vol.no,
                ch.no
            ));
            vol_body.push(String::new());
            let mut ch_keys: Vec<J> = vec![J::Str(c_seg.clone())];
            for sec in &ch.secs {
                let sec_slug = sec.num.replace('.', "-");
                let sec_anchor = format!("vol-{}-ch-{}-sec-{sec_slug}", vol.no, ch.no);
                vol_body.push(format!(
                    "- **[{}](@/{c_seg}/_index.md#{sec_anchor})**",
                    escape_md_inline(&format!("{} {}", sec.num, plain_title(&sec.title)))
                ));
                for sub in &sec.subs {
                    let slug = sub.num.replace('.', "-");
                    vol_body.push(format!(
                        "  - [{}](@/{c_seg}/{slug}.md)",
                        escape_md_inline(&format!("{} {}", sub.num, plain_title(&sub.title)))
                    ));
                    ch_keys.push(J::Str(format!("{c_seg}/{slug}")));
                }
            }
            if !ch.secs.is_empty() {
                vol_body.push(String::new());
            }
            vol_keys.extend(ch_keys.clone());
            vol_chapter_items.push(J::Obj(vec![
                ("title".into(), J::Str(ch_title)),
                ("path".into(), J::Str(format!("@/{c_seg}/_index.md"))),
                ("key".into(), J::Str(c_seg.clone())),
                ("keys".into(), J::Arr(ch_keys)),
                ("children".into(), J::Arr(vec![])),
            ]));
        }
        let vol_index_text = format!(
            "+++\ntitle = {}\ndescription = {}\nweight = {}\nsort_by = \"weight\"\n[extra]\nnav_key = {}\nedit_path = {}\n+++\n\n{}\n",
            jkey(&vol_title),
            jkey(&fill_template(
                &volume_description,
                &[
                    ("{title}", title.clone()),
                    ("{vol_title}", vol_title.clone()),
                    ("{ch_count}", format!("{ch_count}")),
                    ("{sec_count}", format!("{sec_count}")),
                    ("{sub_count}", format!("{sub_count}")),
                ],
            )),
            vol.no,
            jkey(&v_seg),
            jkey(&format!("05-卷册大纲/{}/00-总览.md", src.vol_dir)),
            vol_body.join("\n").trim_end(),
        );
        write_file(
            &out.join("content").join(&v_seg).join("_index.md"),
            &vol_index_text,
        )?;

        write_js_json(
            &out.join(format!("toc.doc.{v_seg}.json")),
            &J::Obj(vec![(
                "groups".into(),
                J::Arr(vec![J::Obj(vec![
                    ("title".into(), J::Str(vol_title.clone())),
                    ("keys".into(), J::Arr(vol_keys)),
                    ("items".into(), J::Arr(vol_chapter_items)),
                ])]),
            )]),
        )?;

        for ch in &vol.chs {
            let Some(chapter) = src.chapters.get(&ch.no) else {
                anyhow::bail!("缺少章源 V{} C{}", vol.no, ch.no);
            };
            let c_seg = format!("{v_seg}/c{}", pad2(ch.no));
            let ch_title = fill_template(
                &chapter_heading,
                &[
                    ("{no}", format!("{}", ch.no)),
                    ("{title}", plain_title(&ch.title)),
                ],
            );
            let ch_sub_count: u64 = ch.secs.iter().map(|s| s.subs.len() as u64).sum();
            let mut ch_body: Vec<String> = vec![
                format!(
                    "# {} {{#vol-{}-ch-{}}}",
                    escape_md_inline(&ch_title),
                    vol.no,
                    ch.no
                ),
                String::new(),
            ];
            let mut ch_toc_items: Vec<J> = vec![
                J::Obj(vec![
                    ("title".into(), J::Str(volume_toc_label.clone())),
                    ("path".into(), J::Str(format!("@/{v_seg}/_index.md"))),
                    ("key".into(), J::Str(v_seg.clone())),
                    ("keys".into(), J::Arr(vec![J::Str(v_seg.clone())])),
                    ("children".into(), J::Arr(vec![])),
                ]),
                J::Obj(vec![
                    ("title".into(), J::Str(chapter_toc_label.clone())),
                    ("path".into(), J::Str(format!("@/{c_seg}/_index.md"))),
                    ("key".into(), J::Str(c_seg.clone())),
                    ("keys".into(), J::Arr(vec![J::Str(c_seg.clone())])),
                    ("children".into(), J::Arr(vec![])),
                ]),
            ];
            let mut ch_toc_keys: Vec<J> = vec![J::Str(c_seg.clone())];
            let mut page_weight: u64 = 0;
            for sec in &ch.secs {
                let sec_anchor = format!(
                    "vol-{}-ch-{}-sec-{}",
                    vol.no,
                    ch.no,
                    sec.num.replace('.', "-")
                );
                ch_body.push(format!(
                    "## {} {{#{sec_anchor}}}",
                    escape_md_inline(&format!("{} {}", sec.num, plain_title(&sec.title)))
                ));
                ch_body.push(String::new());
                let notes = note_line(&sec.notes);
                if !notes.is_empty() {
                    ch_body.push(format!("> {notes}"));
                    ch_body.push(String::new());
                }
                let mut sec_sub_keys: Vec<J> = Vec::new();
                let mut children: Vec<J> = Vec::new();
                for sub in &sec.subs {
                    let slug = sub.num.replace('.', "-");
                    let key = format!("{c_seg}/{slug}");
                    sec_sub_keys.push(J::Str(key.clone()));
                    let sub_title = format!("{} {}", sub.num, plain_title(&sub.title));
                    let sub_notes = note_line(&sub.notes);
                    ch_body.push(format!(
                        "- [{}](@/{c_seg}/{slug}.md){}",
                        escape_md_inline(&sub_title),
                        if sub_notes.is_empty() {
                            String::new()
                        } else {
                            format!(" {sub_notes}")
                        }
                    ));
                    children.push(J::Obj(vec![
                        ("title".into(), J::Str(sub_title)),
                        ("path".into(), J::Str(format!("@/{c_seg}/{slug}.md"))),
                        ("key".into(), J::Str(key.clone())),
                        ("keys".into(), J::Arr(vec![J::Str(key)])),
                        ("children".into(), J::Arr(vec![])),
                    ]));
                }
                if !sec.subs.is_empty() {
                    ch_body.push(String::new());
                }
                ch_toc_keys.extend(sec_sub_keys.clone());
                ch_toc_items.push(J::Obj(vec![
                    (
                        "title".into(),
                        J::Str(format!("{} {}", sec.num, plain_title(&sec.title))),
                    ),
                    ("keys".into(), J::Arr(sec_sub_keys)),
                    ("children".into(), J::Arr(children)),
                ]));
            }
            let ch_index_text = format!(
                "+++\ntitle = {}\ndescription = {}\nweight = {}\nsort_by = \"weight\"\n[extra]\nnav_key = {}\n+++\n\n{}\n",
                jkey(&ch_title),
                jkey(&fill_template(
                    &chapter_description,
                    &[
                        ("{chapter_title}", ch_title.clone()),
                        ("{sec_count}", format!("{}", ch.secs.len())),
                        ("{sub_count}", format!("{ch_sub_count}")),
                    ],
                )),
                ch.no,
                jkey(&c_seg),
                ch_body.join("\n").trim_end(),
            );
            write_file(
                &out.join("content").join(&c_seg).join("_index.md"),
                &ch_index_text,
            )?;
            write_js_json(
                &out.join(format!("toc.doc.{v_seg}.c{}.json", pad2(ch.no))),
                &J::Obj(vec![(
                    "groups".into(),
                    J::Arr(vec![J::Obj(vec![
                        ("title".into(), J::Str(ch_title.clone())),
                        ("keys".into(), J::Arr(ch_toc_keys)),
                        ("items".into(), J::Arr(ch_toc_items)),
                    ])]),
                )]),
            )?;

            for sec in &ch.secs {
                for sub in &sec.subs {
                    page_weight += 1;
                    let slug = sub.num.replace('.', "-");
                    let Some(src_file) = chapter.sub_file_by_num.get(&sub.num) else {
                        anyhow::bail!("缺少小节文件 V{} {}", vol.no, sub.num);
                    };
                    let raw = fs::read_to_string(src_file)
                        .with_context(|| format!("读小节失败：{}", src_file.display()))?;
                    let (fm, body) = parse_frontmatter(&raw);
                    let body = strip_leading_blank_lines(body.trim_start_matches('\u{feff}'));
                    let mut text = escape_stray_angles(body.trim_end());
                    if !RE_H1.is_match(&text) {
                        text = format!(
                            "# {}\n\n{text}",
                            escape_md_inline(&format!("{} {}", sub.num, plain_title(&sub.title)))
                        );
                    }
                    let thesis = one_line(fm.get("thesis").map(|s| s.as_str()).unwrap_or(""), 180);
                    let edit_path = pathdiff(&repo_root, src_file);
                    let desc = if thesis.is_empty() {
                        format!("{} {}", sub.num, plain_title(&sub.title))
                    } else {
                        thesis
                    };
                    let self_idx = page_order_index
                        .get(&format!("{}/{}", vol.no, sub.num))
                        .copied();
                    let prev =
                        self_idx.and_then(|i| if i > 0 { page_order.get(i - 1) } else { None });
                    let next = self_idx.and_then(|i| page_order.get(i + 1));
                    let mut extra_lines: Vec<String> =
                        vec![format!("edit_path = {}", jkey(&edit_path))];
                    if let Some(p) = prev {
                        extra_lines.push(format!(
                            "prev = {{ title = {}, path = {} }}",
                            jkey(&p.1),
                            jkey(&p.2)
                        ));
                    }
                    if let Some(n) = next {
                        extra_lines.push(format!(
                            "next = {{ title = {}, path = {} }}",
                            jkey(&n.1),
                            jkey(&n.2)
                        ));
                    }
                    let page_text = format!(
                        "+++\ntitle = {}\ndescription = {}\nweight = {page_weight}\n[extra]\n{}\n+++\n\n{text}\n",
                        jkey(&format!("{} {}", sub.num, plain_title(&sub.title))),
                        jkey(&desc),
                        extra_lines.join("\n"),
                    );
                    write_file(
                        &out.join("content").join(&c_seg).join(format!("{slug}.md")),
                        &page_text,
                    )?;
                }
            }
        }

        volume_rows.push(format!(
            "| [{}](@/{v_seg}/_index.md) | {ch_count} | {sec_count} | {sub_count} |",
            escape_md_inline(&vol_title)
        ));
        root_items.push(J::Obj(vec![
            ("title".into(), J::Str(vol_title)),
            ("path".into(), J::Str(format!("@/{v_seg}/_index.md"))),
            ("key".into(), J::Str(v_seg.clone())),
            ("keys".into(), J::Arr(vec![J::Str(v_seg.clone())])),
            ("children".into(), J::Arr(vec![])),
        ]));
        root_keys.push(J::Str(v_seg));
    }

    let home_body = fill_template(
        &home_body_template,
        &[
            ("{title}", title.clone()),
            ("{vol_count}", format!("{}", selected.len())),
            ("{ch_count}", format!("{total_chs}")),
            ("{sec_count}", format!("{total_secs}")),
            ("{sub_count}", format!("{total_subs}")),
            ("{volume_rows}", volume_rows.join("\n")),
        ],
    );
    write_file(
        &out.join("content").join("_index.md"),
        &format!(
            "+++\ntitle = {}\nsort_by = \"weight\"\n[extra]\nnav_key = \"_index\"\n+++\n\n{}\n",
            jkey(&title),
            home_body.trim_end()
        ),
    )?;
    write_js_json(
        &out.join("toc.json"),
        &J::Obj(vec![(
            "groups".into(),
            J::Arr(vec![J::Obj(vec![
                ("title".into(), J::Str(root_toc_label.clone())),
                ("keys".into(), J::Arr(root_keys)),
                ("items".into(), J::Arr(root_items)),
            ])]),
        )]),
    )?;

    if check_only {
        let diffs = compare_dirs(&out, &out_given)?;
        let _ = fs::remove_dir_all(&out);
        if diffs.is_empty() {
            println!(
                "[outline2zola] --check：输出与 {} 一致",
                out_given.display()
            );
            return Ok(0);
        }
        println!(
            "[outline2zola] --check：与 {} 不一致 {} 处",
            out_given.display(),
            diffs.len()
        );
        for d in diffs.iter().take(50) {
            println!("  {d}");
        }
        return Ok(1);
    }
    println!("[outline2zola] 输出 {out_dir}");
    println!(
        "[outline2zola] {} 卷／{total_chs} 章／{total_secs} 节／{total_subs} 小节",
        selected.len()
    );
    println!("[outline2zola] base_url {base_url}");
    Ok(0)
}

fn snapshot(root: &Path) -> Result<HashMap<String, [u8; 32]>> {
    use sha2::{Digest, Sha256};
    let mut map: HashMap<String, [u8; 32]> = HashMap::new();
    if !root.exists() {
        return Ok(map);
    }
    let mut stack = vec![root.to_path_buf()];
    while let Some(dir) = stack.pop() {
        for e in fs::read_dir(&dir)? {
            let e = e?;
            let p = e.path();
            let ft = e.file_type()?;
            if ft.is_dir() {
                stack.push(p);
            } else if ft.is_file() {
                let rel = p
                    .strip_prefix(root)
                    .unwrap_or(&p)
                    .to_string_lossy()
                    .replace('\\', "/");
                let mut h = Sha256::new();
                h.update(fs::read(&p)?);
                map.insert(rel, h.finalize().into());
            }
        }
    }
    Ok(map)
}

/// 逐文件比对两棵树，返回差异描述（内容不同／仅一侧存在）。
fn compare_dirs(a: &Path, b: &Path) -> Result<Vec<String>> {
    let sa = snapshot(a)?;
    let sb = snapshot(b)?;
    let mut diffs = Vec::new();
    for (k, v) in &sa {
        match sb.get(k) {
            Some(w) if w == v => {}
            Some(_) => diffs.push(format!("内容不同：{k}")),
            None => diffs.push(format!("仅在生成侧：{k}")),
        }
    }
    for k in sb.keys() {
        if !sa.contains_key(k) {
            diffs.push(format!("仅在目标侧：{k}"));
        }
    }
    diffs.sort();
    Ok(diffs)
}

/// 相对路径（正斜杠分隔）。
fn pathdiff(base: &Path, target: &Path) -> String {
    let base = std::path::absolute(base).unwrap_or_else(|_| base.to_path_buf());
    let target = std::path::absolute(target).unwrap_or_else(|_| target.to_path_buf());
    let b: Vec<_> = base.components().collect();
    let t: Vec<_> = target.components().collect();
    let mut i = 0;
    while i < b.len() && i < t.len() && b[i] == t[i] {
        i += 1;
    }
    let mut out: Vec<String> = Vec::new();
    for _ in i..b.len() {
        out.push("..".to_string());
    }
    for c in &t[i..] {
        out.push(c.as_os_str().to_string_lossy().to_string());
    }
    out.join("/")
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    fn errors_of(key: &str, value: serde_json::Value) -> Vec<String> {
        let mut errors = Vec::new();
        match key {
            "slugify" => validate_zola_slugify(&value, &mut errors),
            "markdown" => validate_zola_markdown(&value, &mut errors),
            "link_checker" => validate_zola_link_checker(&value, &mut errors),
            "search" => validate_zola_search(&value, &mut errors),
            other => panic!("unknown table {other}"),
        }
        errors
    }

    #[test]
    fn accepts_all_official_markdown_and_highlighting_fields() {
        let value = json!({
            "highlighting": {
                "error_on_missing_language": true,
                "style": "class",
                "light_theme": "github-light",
                "dark_theme": "github-dark",
                "add_color_scheme": false,
                "extra_grammars": ["grammars/x.json"],
                "extra_themes": ["themes/x.json"],
                "data_attr_position": "both"
            },
            "render_emoji": true,
            "external_links_class": "ext",
            "external_links_target_blank": true,
            "external_links_no_follow": true,
            "external_links_no_referrer": true,
            "external_links_external": false,
            "smart_punctuation": false,
            "definition_list": true,
            "bottom_footnotes": true,
            "lazy_async_image": false,
            "insert_anchor_links": "right",
            "github_alerts": true
        });
        assert_eq!(errors_of("markdown", value), Vec::<String>::new());
    }

    #[test]
    fn rejects_the_old_non_zola_markdown_keys() {
        for key in [
            "definition_lists",
            "superscript",
            "subscript",
            "strikethrough",
            "task_lists",
            "footnotes",
            "emoji",
        ] {
            let errors = errors_of("markdown", json!({ key: true }));
            assert_eq!(errors.len(), 1, "{key}: {errors:?}");
            assert!(
                errors[0].contains("不支持的 [zola.markdown] 键"),
                "{key}: {errors:?}"
            );
        }
    }

    #[test]
    fn rejects_mistyped_markdown_values() {
        assert!(!errors_of("markdown", json!({"smart_punctuation": "yes"})).is_empty());
        assert!(!errors_of("markdown", json!({"insert_anchor_links": "middle"})).is_empty());
        assert!(!errors_of("markdown", json!({"highlighting": {"style": "fancy"}})).is_empty());
        assert!(!errors_of(
            "markdown",
            json!({"highlighting": {"data_attr_position": "top"}})
        )
        .is_empty());
        assert!(!errors_of(
            "markdown",
            json!({"highlighting": {"theme": "x", "light_theme": "y"}})
        )
        .is_empty());
        assert!(!errors_of("markdown", json!({"highlighting": {"extra_grammars": [1]}})).is_empty());
    }

    #[test]
    fn validates_slugify_link_checker_and_search_values() {
        assert!(
            errors_of(
                "slugify",
                json!({"paths": "safe", "taxonomies": "on", "anchors": "off", "paths_keep_dates": true})
            )
            .is_empty()
        );
        assert!(!errors_of("slugify", json!({"paths": "loud"})).is_empty());
        assert!(!errors_of("slugify", json!({"paths_keep_dates": "yes"})).is_empty());
        assert!(!errors_of("slugify", json!({"unknown": "x"})).is_empty());

        assert!(
            errors_of(
                "link_checker",
                json!({
                    "internal_level": "error",
                    "external_level": "warn",
                    "skip_prefixes": ["https://"],
                    "skip_anchor_prefixes": [],
                    "ignored_files": ["a/**"]
                })
            )
            .is_empty()
        );
        assert!(!errors_of("link_checker", json!({"internal_level": "fatal"})).is_empty());
        assert!(!errors_of("link_checker", json!({"skip_prefixes": [1]})).is_empty());
        assert!(!errors_of("link_checker", json!({"unknown": []})).is_empty());

        assert!(
            errors_of(
                "search",
                json!({
                    "include_title": true,
                    "include_content": false,
                    "include_description": true,
                    "include_date": false,
                    "include_path": true,
                    "truncate_content_length": 200,
                    "index_format": "fuse_json"
                })
            )
            .is_empty()
        );
        assert!(!errors_of("search", json!({"truncate_content_length": -1})).is_empty());
        assert!(!errors_of("search", json!({"index_format": "xml"})).is_empty());
        assert!(!errors_of("search", json!({"unknown": true})).is_empty());
    }

    #[test]
    fn highlighting_theme_override_skips_dual_theme_defaults() {
        let overrides = Some(json!({"theme": "github-light"}));
        let mut out = String::new();
        emit_highlighting_table(&mut out, &overrides, "https://example.com");
        assert!(out.contains("theme = \"github-light\""), "{out}");
        assert!(!out.contains("light_theme"), "{out}");
        assert!(!out.contains("dark_theme"), "{out}");
        assert!(out.contains("style = \"inline\""), "{out}");
        assert!(out.contains("data_attr_position = \"pre\""), "{out}");
    }

    #[test]
    fn highlighting_defaults_still_emit_both_themes_without_override() {
        let mut out = String::new();
        emit_highlighting_table(&mut out, &None, "https://example.com");
        assert!(out.contains("light_theme = \"github-light\""), "{out}");
        assert!(out.contains("dark_theme = \"github-dark\""), "{out}");
        assert!(
            !out.lines().any(|line| line.starts_with("theme =")),
            "{out}"
        );
    }
}
