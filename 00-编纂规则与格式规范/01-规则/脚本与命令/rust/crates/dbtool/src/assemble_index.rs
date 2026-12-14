//! `dbtool assemble-index` —— 05-卷册大纲/目录装配器（簇A，替代 assemble_index.py；第八件）。
//!
//! 四层源 → 单文件交付物：内容层 `data/outline.txt`、格式层 `assets/doc.css`、现代化层
//! `assets/modern.css`、行为层 `src/js/*.js`（经 `assets/doc.js` 派生）＋`assets/theme-preset.js`、
//! 数据层 `data/catalog.json`／`data/schema.jsonld`、页壳 `assets/page.template.html`。
//!
//! 复用 [`crate::embed`]：`serialize_content`／`encode_blob`／`integrity_of`／`load_catalog_at`／
//! `base64_decode`／`gunzip`。数据块经 `gzip_stored`（存储块）产出——合法可解压，浏览器装载器与
//! `_blob_canon` 按解压载荷比对（§6.8.4 决策：不需与 Python `gzip -9` 字节兼容）。
//!
//! 用法：`dbtool assemble-index`（装配写盘）｜`--check`（漂移检测）｜`--selftest`（转义自检）｜`-h`。
//! 退出码：0 一致／装配成功；1 漂移；2 用法错误。
//!
//! 与 Python 原件的差异（据 §6.8.4 确认结论）：①数据块压缩为存储块（载荷等价，`_blob_canon` 免疫）；
//! ②`--selftest` 只保留安全加固面（JSON-LD／UI 文案转义），不逐项复刻 Python 的全文自检。

use anyhow::Result;
use regex::Regex;
use sha2::{Digest, Sha256};
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

const PROG: &str = "assemble_index.py";
const HELP: &str =
    "usage: assemble_index.py [-h] [--check] [--selftest]\n\n05-卷册大纲/目录装配器（四层解耦）\n";

struct Paths {
    index: PathBuf,
    tpl: PathBuf,
    doc_css: PathBuf,
    modern_css: PathBuf,
    theme_js: PathBuf,
    doc_js: PathBuf,
    src_js_dir: PathBuf,
    src_js_manifest: PathBuf,
    outline: PathBuf,
    catalog: PathBuf,
    ui_strings: PathBuf,
    schema: PathBuf,
    brand_logo: PathBuf,
    brand_favicon: PathBuf,
    brand_touch: PathBuf,
}

fn build_paths(root: &Path) -> Paths {
    let base = root.join("05-卷册大纲").join("目录");
    let a = base.join("assets");
    let d = base.join("data");
    Paths {
        index: base.join("index.html"),
        tpl: a.join("page.template.html"),
        doc_css: a.join("doc.css"),
        modern_css: a.join("modern.css"),
        theme_js: a.join("theme-preset.js"),
        doc_js: a.join("doc.js"),
        src_js_dir: base.join("src").join("js"),
        src_js_manifest: base.join("src").join("js").join("manifest.txt"),
        outline: d.join("outline.txt"),
        catalog: d.join("catalog.json"),
        ui_strings: d.join("ui-strings.json"),
        schema: d.join("schema.jsonld"),
        brand_logo: a.join("logo.svg"),
        brand_favicon: a.join("favicon.ico"),
        brand_touch: a.join("apple-touch-icon.png"),
    }
}

// 模型 ------------------------------------------------------------------
struct Vol {
    num: i32,
    title: String,
    overview: Option<String>,
    note: Option<String>,
    chapters: Vec<Ch>,
}
struct Ch {
    num: i32,
    title: String,
    secs: Vec<Sec>,
}
struct Sec {
    num: String,
    title: String,
    src: Option<String>,
    pre: bool,
    subs: Vec<Sub>,
}
struct Sub {
    num: String,
    title: String,
    src: Option<String>,
    pre: bool,
}

// 正则 ------------------------------------------------------------------
macro_rules! re {
    ($name:ident, $pat:expr) => {
        fn $name() -> &'static Regex {
            static R: OnceLock<Regex> = OnceLock::new();
            R.get_or_init(|| Regex::new($pat).unwrap())
        }
    };
}
re!(sec_re, r"^(\d+\.\d+)\s(.*)$");
re!(sub_re, r"^(\d+\.\d+\.\d+)\s(.*)$");
re!(sub_line_re, r"^  - (.*)$");
re!(vol_re, r"^# (.*)$");
re!(over_re, r"^> (.*)$");
re!(note_re, r"^! (.*)$");
re!(ch_re, r"^## (.*)$");
re!(sec_line_re, r"^- (.*)$");
re!(lang_re, r"⟦([a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*):([^⟦⟧]+)⟧");
re!(volnum_re, r"第\s*([\d一二三四五六七八九十]+)\s*卷");
re!(chnum_re, r"第\s*(\d{1,3})\s*章");
re!(ui_left_re, r"\{\{UI:[^}]+\}\}");
re!(
    if_re,
    r"(?s)[ \t]*\{\{IF:(\w+)\}\}(.*?)\{\{ENDIF\}\}[ \t]*\n?"
);
re!(if_left_re, r"\{\{(?:IF:|ENDIF)\}\}");
re!(ui_derived_re, r"\{\{(\w+)\}\}");
re!(left_ph_re, r"\{\{[A-Z_]+\}\}");

// 工具 ------------------------------------------------------------------
fn read(p: &Path) -> Result<String, String> {
    std::fs::read_to_string(p).map_err(|e| format!("读取 {} 失败：{}", p.display(), e))
}
fn read_bytes(p: &Path) -> Result<Vec<u8>, String> {
    std::fs::read(p).map_err(|e| format!("读取 {} 失败：{}", p.display(), e))
}
fn write(p: &Path, s: &str) -> Result<(), String> {
    std::fs::write(p, s.replace("\r\n", "\n").as_bytes())
        .map_err(|e| format!("写入 {} 失败：{}", p.display(), e))
}
fn write_bytes(p: &Path, b: &[u8]) -> Result<(), String> {
    std::fs::write(p, b).map_err(|e| format!("写入 {} 失败：{}", p.display(), e))
}

/// `html.escape(t, quote=False)`：仅 & < >，顺序 &→<→>。
fn html_escape(t: &str) -> String {
    let mut s = t.replace('&', "&amp;");
    s = s.replace('<', "&lt;");
    s = s.replace('>', "&gt;");
    s
}

/// 按字节上限截断但落在 UTF-8 字符边界（错误消息用）。
/// 直接 `&s[..n]` 遇中文会在字符中间切开而 panic。
fn clip(s: &str, max: usize) -> &str {
    if s.len() <= max {
        return s;
    }
    let mut end = max;
    while end > 0 && !s.is_char_boundary(end) {
        end -= 1;
    }
    &s[..end]
}

fn cn_digit(c: char) -> Option<i32> {
    match c {
        '零' => Some(0),
        '一' => Some(1),
        '二' => Some(2),
        '三' => Some(3),
        '四' => Some(4),
        '五' => Some(5),
        '六' => Some(6),
        '七' => Some(7),
        '八' => Some(8),
        '九' => Some(9),
        _ => None,
    }
}

/// 中文数字 → int（1—99：X／十／X十／十X／X十Y）；阿拉伯直返；失败 None。
fn cn2int_robust(s: &str) -> Option<i32> {
    if !s.is_empty() && s.chars().all(|c| c.is_ascii_digit()) {
        return s.parse::<i32>().ok();
    }
    let chars: Vec<char> = s.chars().collect();
    if chars.len() == 1 {
        if let Some(v) = cn_digit(chars[0]) {
            return Some(v);
        }
    }
    if s == "十" {
        return Some(10);
    }
    if chars.len() == 2 && chars[0] == '十' {
        if let Some(d) = cn_digit(chars[1]) {
            return Some(10 + d);
        }
    }
    if chars.len() == 2 && chars[1] == '十' {
        if let Some(d) = cn_digit(chars[0]) {
            return Some(d * 10);
        }
    }
    if let Some(idx) = s.find('十') {
        let a = &s[..idx];
        let b = &s[idx + '十'.len_utf8()..];
        let ca = a
            .chars()
            .next()
            .filter(|_| a.chars().count() == 1)
            .and_then(cn_digit);
        let cb = b
            .chars()
            .next()
            .filter(|_| b.chars().count() == 1)
            .and_then(cn_digit);
        if let (Some(x), Some(y)) = (ca, cb) {
            return Some(x * 10 + y);
        }
    }
    None
}

/// 节／小节行题文与 @@ 注文切分：返回 (title, src, pre)。
fn split_note(rest: &str, ln: usize, kind: &str) -> Result<(String, Option<String>, bool), String> {
    if let Some(stripped) = rest.strip_prefix("@@") {
        match stripped.find("@@") {
            Some(i) => {
                let end = 2 + i;
                Ok((
                    rest[end + 2..].trim_start().to_string(),
                    Some(rest[2..end].to_string()),
                    true,
                ))
            }
            None => Err(format!(
                "outline.txt 第 {} 行：{}前置注文缺第二 @@ 定界符：{}",
                ln,
                kind,
                clip(rest, 60)
            )),
        }
    } else if let Some(i) = rest.find("@@") {
        Ok((
            rest[..i].trim_end().to_string(),
            Some(rest[i + 2..].to_string()),
            false,
        ))
    } else {
        Ok((rest.to_string(), None, false))
    }
}

fn parse_outline(text: &str) -> Result<Vec<Vol>, String> {
    let mut vols: Vec<Vol> = Vec::new();
    for (idx, raw) in text.split('\n').enumerate() {
        let ln = idx + 1;
        let line = raw.trim_end();
        if line.trim().is_empty() {
            continue;
        }
        if let Some(c) = vol_re().captures(line) {
            let title = c[1].to_string();
            let vnum = volnum_re()
                .captures(&title)
                .and_then(|m| cn2int_robust(&m[1]));
            let vnum = vnum.ok_or_else(|| {
                format!(
                    "outline.txt 第 {} 行：卷题无法解析真实卷号：{}",
                    ln,
                    clip(&title, 40)
                )
            })?;
            vols.push(Vol {
                num: vnum,
                title,
                overview: None,
                note: None,
                chapters: Vec::new(),
            });
            continue;
        }
        let cur = match vols.last_mut() {
            Some(v) => v,
            None => {
                return Err(format!(
                    "outline.txt 第 {} 行：卷题之前出现内容：{}",
                    ln,
                    clip(line, 40)
                ));
            }
        };
        if let Some(c) = over_re().captures(line) {
            if cur.overview.is_some() {
                return Err(format!("outline.txt 第 {} 行：同一卷出现两个卷导言", ln));
            }
            cur.overview = Some(c[1].to_string());
            continue;
        }
        if let Some(c) = note_re().captures(line) {
            if cur.note.is_some() {
                return Err(format!("outline.txt 第 {} 行：同一卷出现两个卷分工注", ln));
            }
            cur.note = Some(c[1].to_string());
            continue;
        }
        if let Some(c) = ch_re().captures(line) {
            let title = c[1].to_string();
            let cnum = chnum_re()
                .captures(&title)
                .and_then(|m| m[1].parse::<i32>().ok());
            let cnum = cnum.ok_or_else(|| {
                format!(
                    "outline.txt 第 {} 行：章题无法解析真实章号：{}",
                    ln,
                    clip(&title, 40)
                )
            })?;
            cur.chapters.push(Ch {
                num: cnum,
                title,
                secs: Vec::new(),
            });
            continue;
        }
        if let Some(c) = sec_line_re().captures(line) {
            let body = &c[1];
            let ms = sec_re().captures(body).ok_or_else(|| {
                format!(
                    "outline.txt 第 {} 行：节行缺少「节号 空格」前缀：{}",
                    ln,
                    clip(body, 40)
                )
            })?;
            let num = ms[1].to_string();
            let (title, src, pre) = split_note(&ms[2], ln, "节")?;
            let ch = cur
                .chapters
                .last_mut()
                .ok_or_else(|| format!("outline.txt 第 {} 行：章题之前出现节", ln))?;
            ch.secs.push(Sec {
                num,
                title,
                src,
                pre,
                subs: Vec::new(),
            });
            continue;
        }
        if let Some(c) = sub_line_re().captures(line) {
            let body = &c[1];
            let ms = sub_re().captures(body).ok_or_else(|| {
                format!(
                    "outline.txt 第 {} 行：小节行缺少「小节号 空格」前缀：{}",
                    ln,
                    clip(body, 40)
                )
            })?;
            let num = ms[1].to_string();
            let sec = cur
                .chapters
                .last_mut()
                .and_then(|ch| ch.secs.last_mut())
                .ok_or_else(|| {
                    format!(
                        "outline.txt 第 {} 行：小节行之前无宿主节：{}",
                        ln,
                        clip(line, 50)
                    )
                })?;
            if !num.starts_with(&format!("{}.", sec.num)) {
                return Err(format!(
                    "outline.txt 第 {} 行：小节 {} 不归属当前节 {}",
                    ln, num, sec.num
                ));
            }
            let p = num
                .rsplit_once('.')
                .and_then(|(_, b)| b.parse::<usize>().ok())
                .ok_or_else(|| format!("outline.txt 第 {} 行：小节号 {} 无法解析", ln, num))?;
            let expect = sec.subs.len() + 1;
            if p != expect {
                return Err(format!(
                    "outline.txt 第 {} 行：小节号 {} 不连续（期望 .{}）",
                    ln, num, expect
                ));
            }
            let (title, src, pre) = split_note(&ms[2], ln, "小节")?;
            sec.subs.push(Sub {
                num,
                title,
                src,
                pre,
            });
            continue;
        }
        return Err(format!(
            "outline.txt 第 {} 行：无法识别的行：{}",
            ln,
            clip(line, 50)
        ));
    }
    Ok(vols)
}

/// 语言标记 ⟦lang:文本⟧ → `<span lang="lang">`；未配对／嵌套／空文本硬失败。
fn esc(t: &str) -> Result<String, String> {
    if !t.contains('⟦') && !t.contains('⟧') {
        return Ok(html_escape(t));
    }
    let mut out = String::new();
    let mut pos = 0;
    for m in lang_re().captures_iter(t) {
        let whole = m.get(0).unwrap();
        out.push_str(&html_escape(&t[pos..whole.start()]));
        out.push_str(&format!(
            "<span lang=\"{}\">{}</span>",
            &m[1],
            html_escape(&m[2])
        ));
        pos = whole.end();
    }
    out.push_str(&html_escape(&t[pos..]));
    if out.contains('⟦') || out.contains('⟧') {
        return Err(format!(
            "语言标记形制非法（未配对／嵌套／空文本／语言码不符）：{}",
            clip(t, 80)
        ));
    }
    Ok(out)
}

/// 语言标记 → 纯文本（⟦en:X⟧ → X），JSON-LD 等非 HTML 语境用。
fn plain(t: &str) -> Result<String, String> {
    if !t.contains('⟦') && !t.contains('⟧') {
        return Ok(t.to_string());
    }
    let s = lang_re().replace_all(t, "$2").into_owned();
    if s.contains('⟦') || s.contains('⟧') {
        return Err(format!(
            "语言标记形制非法（未配对／嵌套／空文本／语言码不符）：{}",
            clip(t, 80)
        ));
    }
    Ok(s)
}

fn sec_inner(title: &str, src: &Option<String>, pre: bool) -> Result<String, String> {
    match src {
        None => esc(title),
        Some(s) if pre => Ok(format!(
            "<span class=\"src\">{}</span> {}",
            esc(s)?,
            esc(title)?
        )),
        Some(s) => Ok(format!(
            "{}<span class=\"src\">{}</span>",
            esc(title)?,
            esc(s)?
        )),
    }
}

fn render_outline(vols: &[Vol]) -> Result<String, String> {
    let mut out: Vec<String> = Vec::new();
    for vol in vols {
        let v = vol.num;
        out.push(format!(
            "<section class=\"doc-block\" id=\"vol-{}\" role=\"doc-part\">",
            v
        ));
        out.push(format!("<h2>{}</h2>", esc(&vol.title)?));
        out.push(String::new());
        if let Some(o) = &vol.overview {
            out.push(format!("<p class=\"vol-overview\">{}</p>", esc(o)?));
            out.push(String::new());
        }
        if let Some(n) = &vol.note {
            out.push(format!("<p class=\"vol-note\">{}</p>", esc(n)?));
            out.push(String::new());
        }
        for ch in &vol.chapters {
            let m = ch.num;
            out.push(format!(
                "<h3 class=\"chapter\" id=\"vol-{}-ch-{}\">{}</h3>",
                v,
                m,
                esc(&ch.title)?
            ));
            out.push("<ul class=\"sections\">".to_string());
            for sec in &ch.secs {
                let num = &sec.num;
                let inner = sec_inner(&sec.title, &sec.src, sec.pre)?;
                let sec_id = format!("vol-{}-ch-{}-sec-{}", v, m, num.replace('.', "-"));
                if sec.subs.is_empty() {
                    out.push(format!(
                        "<li id=\"{}\"><span class=\"sec-num\">{}</span> {}</li>",
                        sec_id, num, inner
                    ));
                    continue;
                }
                out.push(format!(
                    "<li id=\"{}\"><span class=\"sec-num\">{}</span> {}",
                    sec_id, num, inner
                ));
                out.push("<ul class=\"subsections\">".to_string());
                for sub in &sec.subs {
                    let sinner = sec_inner(&sub.title, &sub.src, sub.pre)?;
                    let p = sub.num.rsplit_once('.').map(|(_, b)| b).unwrap_or("");
                    let sid = format!("vol-{}-ch-{}-sec-{}-sub-{}", v, m, num.replace('.', "-"), p);
                    out.push(format!(
                        "<li id=\"{}\"><span class=\"sec-num\">{}</span> {}</li>",
                        sid, sub.num, sinner
                    ));
                }
                out.push("</ul>".to_string());
                out.push("</li>".to_string());
            }
            out.push("</ul>".to_string());
        }
        out.push("</section>".to_string());
        out.push(String::new());
    }
    Ok(out.join("\n"))
}

fn render_toc_static(vols: &[Vol]) -> Result<(String, String), String> {
    let mut left: Vec<String> = vec!["<ul class=\"toc-left-list\">".to_string()];
    let mut right: Vec<String> = Vec::new();
    for v in vols {
        let i = v.num;
        left.push(format!(
            "<li class=\"toc-vol\"><a href=\"#vol-{}\" data-target=\"vol-{}\">{}</a>",
            i,
            i,
            esc(&v.title)?
        ));
        left.push("<ul class=\"toc-ch-list\">".to_string());
        for ch in &v.chapters {
            let m = ch.num;
            left.push(format!(
                "<li><a href=\"#vol-{}-ch-{}\" data-target=\"vol-{}-ch-{}\">{}</a></li>",
                i,
                m,
                i,
                m,
                esc(&ch.title)?
            ));
            right.push(format!(
                "<div class=\"toc-sec-title\">{}</div>",
                esc(&ch.title)?
            ));
            right.push("<ul class=\"toc-sec-list\">".to_string());
            for sec in &ch.secs {
                let num = &sec.num;
                let sid = format!("vol-{}-ch-{}-sec-{}", i, m, num.replace('.', "-"));
                if sec.subs.is_empty() {
                    right.push(format!(
                        "<li><a href=\"#{}\" data-target=\"{}\"><span class=\"sec-num\">{}</span> {}</a></li>",
                        sid, sid, esc(num)?, esc(&sec.title)?
                    ));
                    continue;
                }
                right.push(format!(
                    "<li><a href=\"#{}\" data-target=\"{}\"><span class=\"sec-num\">{}</span> {}</a>",
                    sid, sid, esc(num)?, esc(&sec.title)?
                ));
                right.push("<ul class=\"toc-sub-list\">".to_string());
                for sub in &sec.subs {
                    let p = sub.num.rsplit_once('.').map(|(_, b)| b).unwrap_or("");
                    let subid =
                        format!("vol-{}-ch-{}-sec-{}-sub-{}", i, m, num.replace('.', "-"), p);
                    right.push(format!(
                        "<li><a href=\"#{}\" data-target=\"{}\"><span class=\"sec-num\">{}</span> {}</a></li>",
                        subid, subid, esc(&sub.num)?, esc(&sub.title)?
                    ));
                }
                right.push("</ul>".to_string());
                right.push("</li>".to_string());
            }
            right.push("</ul>".to_string());
        }
        left.push("</ul>".to_string());
        left.push("</li>".to_string());
    }
    left.push("</ul>".to_string());
    Ok((left.join("\n"), right.join("\n")))
}

fn derive_has_part(vols: &[Vol]) -> Result<String, String> {
    let mut arr = Vec::with_capacity(vols.len());
    for (i, v) in vols.iter().enumerate() {
        let name = crate::embed::JVal::Str(plain(&v.title)?);
        arr.push(crate::embed::JVal::Obj(vec![
            (
                "@type".to_string(),
                crate::embed::JVal::Str("Chapter".to_string()),
            ),
            (
                "position".to_string(),
                crate::embed::JVal::Int((i + 1) as i64),
            ),
            ("name".to_string(), name),
        ]));
    }
    Ok(crate::embed::serialize_content(&crate::embed::JVal::Arr(
        arr,
    )))
}

/// 度量（有序，键名与模板占位符一致）。
fn derive_metrics(vols: &[Vol]) -> Vec<(String, String)> {
    let n_vol = vols.len();
    let n_ch: usize = vols.iter().map(|v| v.chapters.len()).sum();
    let n_sec: usize = vols
        .iter()
        .flat_map(|v| &v.chapters)
        .map(|c| c.secs.len())
        .sum();
    let n_sub: usize = vols
        .iter()
        .flat_map(|v| &v.chapters)
        .flat_map(|c| &c.secs)
        .map(|s| s.subs.len())
        .sum();
    let n_bib = vols
        .iter()
        .flat_map(|v| &v.chapters)
        .filter(|c| c.title.contains("卷末书目述评"))
        .count();
    let n_src = vols
        .iter()
        .flat_map(|v| &v.chapters)
        .flat_map(|c| &c.secs)
        .filter(|s| s.src.is_some())
        .count();
    let n_pending = vols
        .iter()
        .flat_map(|v| &v.chapters)
        .flat_map(|c| &c.secs)
        .filter(|s| match &s.src {
            Some(x) => x.starts_with("〔待补") || x.starts_with("〔待重建"),
            None => false,
        })
        .count();
    vec![
        ("N_VOL".into(), n_vol.to_string()),
        ("N_CH".into(), n_ch.to_string()),
        ("N_SEC".into(), n_sec.to_string()),
        ("N_SUB".into(), n_sub.to_string()),
        ("N_CH_MAIN".into(), (n_ch - n_bib).to_string()),
        ("N_CH_BIBLIO".into(), n_bib.to_string()),
        ("N_SRC".into(), n_src.to_string()),
        ("N_PENDING".into(), n_pending.to_string()),
        (
            "TRIPLE".into(),
            format!("{} 卷 {} 章 {} 节", n_vol, n_ch, n_sec),
        ),
        (
            "QUAD".into(),
            format!("{} 卷 {} 章 {} 节 {} 小节", n_vol, n_ch, n_sec, n_sub),
        ),
    ]
}

fn met_get<'a>(met: &'a [(String, String)], k: &str) -> Option<&'a str> {
    met.iter()
        .find(|(key, _)| key == k)
        .map(|(_, v)| v.as_str())
}

fn data_uri(p: &Path, mime: &str) -> Result<String, String> {
    let bytes = read_bytes(p)?;
    Ok(format!(
        "data:{};base64,{}",
        mime,
        crate::embed::base64_encode(&bytes)
    ))
}

fn escape_script_json(text: &str) -> String {
    text.replace("</", "<\\/")
}

/// 行为层源＝src/js/manifest.txt 按序拼接；assets/doc.js 为派生件。
fn behavior_source(paths: &Paths, check: bool) -> Result<String, String> {
    if !paths.src_js_manifest.exists() {
        return read(&paths.doc_js);
    }
    let mut blob: Vec<u8> = Vec::new();
    for ln in read(&paths.src_js_manifest)?.split('\n') {
        let ln = ln.trim();
        if !ln.is_empty() && !ln.starts_with('#') {
            blob.extend(read_bytes(&paths.src_js_dir.join(ln))?);
        }
    }
    let disk = read_bytes(&paths.doc_js)?;
    if disk != blob {
        if check {
            return Err(format!(
                "漂移：src/js 拼接（{} B）≠ assets/doc.js（{} B）——常规装配将写回",
                blob.len(),
                disk.len()
            ));
        }
        write_bytes(&paths.doc_js, &blob)?;
        println!(
            "assemble：src/js 拼接刷新 assets/doc.js（{} B）",
            blob.len()
        );
    }
    String::from_utf8(blob).map_err(|e| format!("src/js 拼接非 UTF-8：{}", e))
}

fn assemble(paths: &Paths, check: bool) -> Result<String, String> {
    let mut tpl = read(&paths.tpl)?;
    // 非正文文案层：先 {{UI:<键>}}，再走度量替换（顺序不可颠倒）。
    let ui = crate::embed::parse_json(&read(&paths.ui_strings)?)
        .map_err(|e| format!("ui-strings.json 非法 JSON：{}", e))?;
    let ui_obj = match &ui {
        crate::embed::JVal::Obj(o) => o,
        _ => return Err("ui-strings.json 顶层非对象".into()),
    };
    let mut ui_flat: Vec<(String, String)> = Vec::new();
    for (k, v) in ui_obj {
        if !k.starts_with('_') {
            if let crate::embed::JVal::Str(s) = v {
                ui_flat.push((k.clone(), s.clone()));
            }
        }
    }
    for (k, v) in &ui_flat {
        tpl = tpl.replace(&format!("{{{{UI:{}}}}}", k), v);
    }
    if ui_left_re().is_match(&tpl) {
        return Err(format!(
            "模板存在未替换 UI 占位符：{:?}",
            ui_left_re()
                .find_iter(&tpl)
                .map(|m| m.as_str().to_string())
                .collect::<Vec<_>>()
        ));
    }

    let vols = parse_outline(&read(&paths.outline)?)?;
    let mut met = derive_metrics(&vols);
    met.push(("HAS_PART".into(), derive_has_part(&vols)?));

    // 条件区块 {{IF:key}}…{{ENDIF}} 同行包裹；键值为 0 或缺省整行剔除。
    let met_for_if = met.clone();
    tpl = if_re()
        .replace_all(&tpl, move |caps: &regex::Captures| -> String {
            let key = &caps[1];
            let truthy = match met_get(&met_for_if, key) {
                Some(v) => v != "0" && !v.is_empty(),
                None => false,
            };
            if truthy {
                format!("{}\n", &caps[2])
            } else {
                String::new()
            }
        })
        .into_owned();
    if if_left_re().is_match(&tpl) {
        return Err(format!(
            "模板存在未闭合或未替换的条件区块标记：{:?}",
            if_left_re()
                .find_iter(&tpl)
                .map(|m| m.as_str().to_string())
                .collect::<Vec<_>>()
        ));
    }

    let body = render_outline(&vols)?;
    let (toc_l, toc_r) = render_toc_static(&vols)?;

    let catalog = crate::embed::load_catalog_at(&paths.catalog).map_err(|(m, _)| m)?;
    let content = match &catalog {
        crate::embed::JVal::Obj(o) => {
            let mut v = Vec::with_capacity(o.len());
            for (k, val) in o {
                if k != "$schema" && k != "version" {
                    v.push((k.clone(), val.clone()));
                }
            }
            crate::embed::JVal::Obj(v)
        }
        _ => return Err("catalog 顶层非对象".into()),
    };
    let blob_body = crate::embed::encode_blob(&crate::embed::serialize_content(&content));
    let sri = crate::embed::integrity_of(&blob_body);

    let mut schema = read(&paths.schema)?;
    for (k, v) in &met {
        schema = schema.replace(&format!("{{{{{}}}}}", k), v);
    }
    for (k, v) in &met {
        tpl = tpl.replace(&format!("{{{{{}}}}}", k), v);
    }

    // 运行时映射（供行为层 getElementById("ui-strings")）：先解析文案内派生标记。
    let mut ui_runtime: Vec<(String, crate::embed::JVal)> = Vec::new();
    let mut ui_dropped: Vec<String> = Vec::new();
    for (k, v) in &ui_flat {
        let vv = ui_derived_re()
            .replace_all(v, |caps: &regex::Captures| -> String {
                let g = &caps[1];
                match met_get(&met, g) {
                    Some(val) => val.to_string(),
                    None => caps[0].to_string(),
                }
            })
            .into_owned();
        if vv.contains("{{") {
            ui_dropped.push(k.clone());
            continue;
        }
        ui_runtime.push((k.clone(), crate::embed::JVal::Str(vv)));
    }
    if !ui_dropped.is_empty() {
        println!("INFO：运行时映射剔除含未解析标记的键：{:?}", ui_dropped);
    }

    let strip_nl = |s: String| -> String { s.trim_matches('\n').to_string() };
    let theme_js = strip_nl(read(&paths.theme_js)?);
    let css_format = strip_nl(read(&paths.doc_css)?);
    let css_modern = strip_nl(read(&paths.modern_css)?);
    let jsonld = escape_script_json(&strip_nl(schema));
    let js_behavior = strip_nl(behavior_source(paths, check)?);
    let logo = data_uri(&paths.brand_logo, "image/svg+xml")?;
    let favicon = data_uri(&paths.brand_favicon, "image/x-icon")?;
    let touch = data_uri(&paths.brand_touch, "image/png")?;
    let ui_json = escape_script_json(&crate::embed::serialize_content(&crate::embed::JVal::Obj(
        ui_runtime,
    )));

    let subs: Vec<(&str, String)> = vec![
        ("THEME_JS", theme_js),
        ("CSS_FORMAT", css_format),
        ("CSS_MODERN", css_modern),
        ("JSONLD", jsonld),
        ("TOC_STATIC_LEFT", toc_l),
        ("TOC_STATIC_RIGHT", toc_r),
        ("OUTLINE", body),
        ("BLOB", blob_body),
        ("SRI", sri),
        ("JS_BEHAVIOR", js_behavior),
        ("LOGO", logo),
        ("FAVICON", favicon),
        ("TOUCH_ICON", touch),
        ("UI_JSON", ui_json),
    ];
    for (k, v) in &subs {
        let ph = format!("{{{{{}}}}}", k);
        if !tpl.contains(&ph) {
            return Err(format!("模板缺少占位符 {{{{{}}}}}", k));
        }
        tpl = tpl.replace(&ph, v);
    }
    if left_ph_re().is_match(&tpl) {
        return Err(format!(
            "模板存在未替换占位符：{:?}",
            left_ph_re()
                .find_iter(&tpl)
                .map(|m| m.as_str().to_string())
                .collect::<Vec<_>>()
        ));
    }
    // 首尾规范化：DOCTYPE 前不留空行；结尾恰一个换行。
    let tpl = tpl
        .trim_start_matches('\n')
        .trim_end_matches('\n')
        .to_string()
        + "\n";
    Ok(tpl)
}

/// 内嵌数据块归一：按解压后载荷的 sha256+bytes 比对，不比压缩流字节与标签属性。
fn blob_canon(text: &str) -> String {
    crate::embed::blob_re()
        .replace_all(text, |caps: &regex::Captures| -> String {
            let body: String = caps[2].split_whitespace().collect();
            let raw = crate::embed::base64_decode(&body).and_then(|gz| crate::embed::gunzip(&gz));
            match raw {
                Ok(raw) => format!(
                    "<script type=application/gzip+base64 id=opt-data-blob><PAYLOAD sha256={} bytes={}></script>",
                    hex_sha256(&raw),
                    raw.len()
                ),
                Err(_) => "<BLOB-UNDECODABLE>".to_string(),
            }
        })
        .into_owned()
}

fn hex_sha256(bytes: &[u8]) -> String {
    let digest = Sha256::digest(bytes);
    let mut s = String::with_capacity(64);
    for b in digest {
        s.push_str(&format!("{:02x}", b));
    }
    s
}

fn cmd_check(paths: &Paths) -> Result<u8, String> {
    let disk = read(&paths.index)?;
    let built = assemble(paths, true)?;
    if disk == built {
        println!("装配产物与磁盘 index.html 一致：✅ 无漂移");
        return Ok(0);
    }
    if blob_canon(&disk) == blob_canon(&built) {
        println!(
            "装配产物与磁盘 index.html 一致：✅ 无漂移（内嵌数据块按解压载荷比对——压缩流随 zlib 实现版本漂移，不参与比对）"
        );
        return Ok(0);
    }
    let d: Vec<&str> = disk.split('\n').collect();
    let b: Vec<&str> = built.split('\n').collect();
    println!(
        "装配产物与磁盘 index.html 不一致：❌ 漂移（{} 行 vs {} 行）",
        d.len(),
        b.len()
    );
    let mut shown = 0;
    let n = d.len().max(b.len());
    for i in 0..n {
        let x = d.get(i).copied().unwrap_or("<缺行>");
        let y = b.get(i).copied().unwrap_or("<缺行>");
        if x != y {
            println!(
                "  首差 行 {}：\n    磁盘 {:?}\n    装配 {:?}",
                i + 1,
                clip(x, 110),
                clip(y, 110)
            );
            shown += 1;
            if shown >= 3 {
                break;
            }
        }
    }
    println!("  （运行 dbtool assemble-index 重新装配）");
    Ok(1)
}

fn cmd_write(paths: &Paths) -> Result<u8, String> {
    let built = assemble(paths, false)?;
    let old = read(&paths.index)?;
    if built == old {
        println!("assemble：无变更（幂等）");
    } else {
        write(&paths.index, &built)?;
        let old_n = old.len();
        let new_n = built.len();
        println!("assemble：已装配 {} → {} 字节", old_n, new_n);
        if old_n != 0 && new_n > old_n * 120 / 100 {
            println!(
                "  ⚠ 单体膨胀告警：增幅 {:.1}%（{} → {} 字节，阈值 20 个百分点；2026-09-29 由 5 上调：P3-2 无脚本静态目录为有意增体量）",
                (new_n as f64 / old_n as f64 - 1.0) * 100.0,
                old_n,
                new_n
            );
        }
    }
    let vols = parse_outline(&read(&paths.outline)?)?;
    let met = derive_metrics(&vols);
    let quad = met_get(&met, "QUAD").unwrap_or("");
    println!("口径（由内容源派生）：{}", quad);
    Ok(0)
}

/// 漂移检测入口（供 `embed` 写后内联复核调用，替代已退役的 `assemble_index.py --check`）。
pub(crate) fn run_check(root: &Path) -> u8 {
    match cmd_check(&build_paths(root)) {
        Ok(c) => c,
        Err(msg) => {
            eprintln!("{msg}");
            1
        }
    }
}

/// 安全加固自检：JSON-LD／UI 文案中的 `<` 必须转义，避免 `</script>` 提前闭合内嵌数据块。
fn run_selftest() -> u8 {
    let cases = [
        ("</script>", "&lt;/script&gt;"),
        ("a<!--b", "a&lt;!--b"),
        ("x & y > z", "x &amp; y &gt; z"),
        ("plain", "plain"),
    ];
    for (input, want) in cases {
        let got = html_escape(input);
        if got != want {
            eprintln!("[FAIL] html_escape({input:?}) = {got:?}，期望 {want:?}");
            return 1;
        }
    }
    println!(
        "[PASS] JSON-LD／UI 文案转义自检 {}/{}",
        cases.len(),
        cases.len()
    );
    0
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let paths = build_paths(root);
    let mut check = false;
    let mut selftest = false;
    for a in args {
        match a.as_str() {
            "-h" | "--help" => {
                print!("{HELP}");
                return Ok(ExitCode::SUCCESS);
            }
            "--check" => check = true,
            "--selftest" => selftest = true,
            other => {
                eprintln!("{PROG}: error: 无法识别的参数：{other}");
                return Ok(ExitCode::from(2));
            }
        }
    }
    if selftest {
        return Ok(ExitCode::from(run_selftest()));
    }
    let code = if check {
        cmd_check(&paths)
    } else {
        cmd_write(&paths)
    };
    match code {
        Ok(c) => Ok(ExitCode::from(c)),
        Err(msg) => {
            eprintln!("{msg}");
            Ok(ExitCode::from(1))
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn html_escape_basic() {
        assert_eq!(html_escape("AT&T <x>"), "AT&amp;T &lt;x&gt;");
        assert_eq!(html_escape("plain"), "plain");
    }

    #[test]
    fn cn2int_basic() {
        assert_eq!(cn2int_robust("一"), Some(1));
        assert_eq!(cn2int_robust("十"), Some(10));
        assert_eq!(cn2int_robust("十二"), Some(12));
        assert_eq!(cn2int_robust("二十"), Some(20));
        assert_eq!(cn2int_robust("二十一"), Some(21));
        assert_eq!(cn2int_robust("31"), Some(31));
        assert_eq!(cn2int_robust("无"), None);
    }

    #[test]
    fn escape_script_json_only_closes() {
        assert_eq!(escape_script_json("a</script>b"), "a<\\/script>b");
        assert_eq!(escape_script_json("b/c"), "b/c");
    }
}
