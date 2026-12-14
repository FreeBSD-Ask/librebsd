//! `dbtool build-zola`：把卷册大纲转换为 Zola 站点内容。
//!
//! 2026-12-14 由 `05-卷册大纲/目录/zola/build.ts` 迁入 Rust（009），输出逐字节对照。
//! 数据源（只读）：`05-卷册大纲/目录/data/outline.txt`（显示真值）、
//! `05-卷册大纲/第NN卷-…/` 卷树（正文真值）、`05-卷册大纲/目录/assets/`（站点图标）。
//!
//! 产物：`content/`（首页、卷页、章页、小节页）、`toc.json` 与 `toc.doc.*` 侧栏数据、
//! `zola.toml`、`build.sh`、`themes/` 主题副本、`static/`。

use anyhow::{Context, Result};
use regex::Regex;
use std::collections::{HashMap, HashSet};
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

fn copy_dir_filtered(src: &Path, dest: &Path, skip: &HashSet<&str>) -> Result<()> {
    fs::create_dir_all(dest)?;
    for entry in fs::read_dir(src)?.flatten() {
        let name = entry.file_name().to_string_lossy().to_string();
        if skip.contains(name.as_str()) {
            continue;
        }
        let s = src.join(&name);
        let d = dest.join(&name);
        if entry.file_type().map(|t| t.is_dir()).unwrap_or(false) {
            copy_dir_filtered(&s, &d, skip)?;
        } else if entry.file_type().map(|t| t.is_file()).unwrap_or(false) {
            fs::copy(&s, &d)?;
        }
    }
    Ok(())
}

const LIBREBSD_CSS: &str = r#"/* 首页卷目表：卷题左对齐，章／节／小节计数固定窄列。 */
.vp-doc.__index table {
  display: table;
  width: 100%;
  table-layout: fixed;
}
.vp-doc.__index table th:first-child,
.vp-doc.__index table td:first-child {
  text-align: left;
}
.vp-doc.__index table th:not(:first-child),
.vp-doc.__index table td:not(:first-child) {
  width: 6rem;
  text-align: center;
}

/* 全书书名较长：桌面端顶栏标题按内容宽度展开，不按侧栏列宽截断。 */
@media (min-width: 60rem) {
  .VPNavBar.has-sidebar > .wrapper > .container > .title {
    min-width: 0;
    max-width: none;
  }
  .VPNavBarTitle.has-sidebar {
    max-width: none;
  }
}

/* 左栏对齐 book.bsdcn.org：滚动条隐藏，桌面端从顶栏下沿开始。 */
.VPSidebar {
  scrollbar-width: none;
}
.VPSidebar::-webkit-scrollbar {
  display: none;
}
@media (min-width: 60rem) {
  .VPSidebar {
    top: var(--vp-nav-height);
    bottom: auto;
    height: calc(100vh - var(--vp-nav-height));
    padding-top: 2rem;
  }
  .VPSidebar > .curtain {
    display: none;
  }
}
"#;

const BUILD_SH: &str = "#!/bin/sh
# 站点构建脚本：zola 构建 → feed.rss 别名 → Pagefind 索引。
set -eu
zola build \"$@\"
if [ -f public/feed.xml ]; then cp public/feed.xml public/feed.rss; fi
pagefind --site public
";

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
    let catalog = root.join("05-卷册大纲").join("目录");
    let outline_root = root.join("05-卷册大纲");
    let repo_root = root.to_path_buf();
    let outline_path = catalog.join("data").join("outline.txt");
    if !outline_path.is_file() {
        return fail(&format!("缺少 outline.txt：{}", outline_path.display()));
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

    let theme_dest = out.join("themes").join("zola-vitepress-theme");
    let skip: HashSet<&str> = [
        ".git",
        ".github",
        ".cache",
        "node_modules",
        "demo",
        "docs",
        "tools",
        "bin",
        "content",
        "presets",
        "schema",
        "package.json",
        "bun.lock",
        "pagefind.yml",
        "build.ts",
    ]
    .into_iter()
    .collect();
    copy_dir_filtered(&theme, &theme_dest, &skip)?;
    for f in [
        "theme.toml",
        "LICENSE",
        "THIRD-PARTY-NOTICES.md",
        "README.md",
    ] {
        let p = theme.join(f);
        if p.is_file() {
            fs::copy(&p, theme_dest.join(f))?;
        }
    }

    let static_dir = out.join("static");
    fs::create_dir_all(&static_dir)?;
    for f in ["logo.svg", "favicon.ico", "apple-touch-icon.png"] {
        let p = catalog.join("assets").join(f);
        if p.is_file() {
            fs::copy(&p, static_dir.join(f))?;
        }
    }
    write_file(&static_dir.join("css").join("librebsd.css"), LIBREBSD_CSS)?;

    let zola_toml = format!(
        r#"base_url = {base}
title = "给我自由——一部 BSD 的历史"
description = "《给我自由——一部 BSD 的历史》卷章节目录与小节正文"
default_language = "zh-CN"
theme = "zola-vitepress-theme"
compile_sass = true
minify_html = true
build_search_index = false
generate_feeds = true
feed_filenames = ["feed.xml"]
feed_limit = 20
generate_sitemap = true
generate_robots_txt = true
skip_content_templating = ["**/*.md"]

[slugify]
paths = "safe"
taxonomies = "on"
anchors = "on"

[markdown]
smart_punctuation = false
bottom_footnotes = true
lazy_async_image = false
github_alerts = true
insert_anchor_links = "right"
external_links_target_blank = true
external_links_no_referrer = true
external_links_external = false

[markdown.highlighting]
style = "inline"
light_theme = "github-light"
dark_theme = "github-dark"
error_on_missing_language = false
data_attr_position = "pre"
add_color_scheme = false

[link_checker]
internal_level = "error"

[extra]
site_title = "给我自由——一部 BSD 的历史"
show_site_title = true
logo = "logo.svg"
logo_dark = ""
logo_alt = "《给我自由——一部 BSD 的历史》"
logo_link = "/"
logo_width = 28
logo_height = 28
favicon = "favicon.ico"
og_image = ""
og_locale = "zh_CN"
custom_css = "css/librebsd.css"
feed_url = {feed}

nav = [
  {{ text = "GitHub", link = "https://github.com/FreeBSD-Ask/librebsd" }}
]
social_links = [
  {{ icon = "rss", link = "/feed.rss", label = "RSS" }},
  {{ icon = "github", link = "https://github.com/FreeBSD-Ask/librebsd", label = "GitHub" }}
]
outline_level = "deep"
sidebar_menu_label = "目录"
edit_link_pattern = "https://github.com/FreeBSD-Ask/librebsd/edit/main/:path"
pagefind = true
"#,
        base = jkey(&base_url),
        feed = jkey(&format!("{base_url}/feed.rss")),
    );
    write_file(&out.join("zola.toml"), &zola_toml)?;
    write_file(&out.join("build.sh"), BUILD_SH)?;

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
        let vol_title = format!("第 {} 卷 {}", vol.no, plain_title(&vol.title));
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
        vol_body.push(format!(
            "本卷共 {ch_count} 章／{sec_count} 节／{sub_count} 小节。"
        ));
        vol_body.push(String::new());
        vol_body.push("## 章目".to_string());
        vol_body.push(String::new());

        let mut vol_chapter_items: Vec<J> = Vec::new();
        let mut vol_keys: Vec<J> = vec![J::Str(v_seg.clone())];
        for ch in &vol.chs {
            let c_seg = format!("{v_seg}/c{}", pad2(ch.no));
            let ch_title = format!("第 {} 章 {}", ch.no, plain_title(&ch.title));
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
            jkey(&format!(
                "《给我自由——一部 BSD 的历史》{vol_title}，共 {ch_count} 章／{sec_count} 节／{sub_count} 小节。"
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
            let ch_title = format!("第 {} 章 {}", ch.no, plain_title(&ch.title));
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
                    ("title".into(), J::Str("本卷目录".into())),
                    ("path".into(), J::Str(format!("@/{v_seg}/_index.md"))),
                    ("key".into(), J::Str(v_seg.clone())),
                    ("keys".into(), J::Arr(vec![J::Str(v_seg.clone())])),
                    ("children".into(), J::Arr(vec![])),
                ]),
                J::Obj(vec![
                    ("title".into(), J::Str("本章目录".into())),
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
                jkey(&format!(
                    "{ch_title}，共 {} 节／{ch_sub_count} 小节。",
                    ch.secs.len()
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

    let home_title = "给我自由——一部 BSD 的历史";
    let home_body = format!(
        "# {home_title}\n\n《给我自由——一部 BSD 的历史》的卷章节目录与小节正文。全书现为 **{} 卷／{total_chs} 章／{total_secs} 节／{total_subs} 小节**；站点由卷册大纲的树件直接生成，按卷、章、小节三级浏览。\n\n- 卷页：卷导言、卷级定位注与本卷全部章／节／小节目录\n- 章页：节标题（保留装配页锚点，如 `#vol-1-ch-1-sec-1-1`）与小节链接\n- 小节页：树件正文原样呈现，页脚可直达 GitHub 源文件\n\n## 卷目\n\n| 卷 | 章 | 节 | 小节 |\n| :-- | :--: | :--: | :--: |\n{}\n",
        selected.len(),
        volume_rows.join("\n")
    );
    write_file(
        &out.join("content").join("_index.md"),
        &format!(
            "+++\ntitle = {}\nsort_by = \"weight\"\n[extra]\nnav_key = \"_index\"\n+++\n\n{}\n",
            jkey(home_title),
            home_body.trim_end()
        ),
    )?;
    write_js_json(
        &out.join("toc.json"),
        &J::Obj(vec![(
            "groups".into(),
            J::Arr(vec![J::Obj(vec![
                ("title".into(), J::Str("卷目".into())),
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
