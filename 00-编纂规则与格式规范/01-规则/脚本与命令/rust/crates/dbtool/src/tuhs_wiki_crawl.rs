#![expect(
    missing_docs,
    clippy::needless_borrow,
    clippy::too_many_lines,
    clippy::format_push_string,
    clippy::get_first,
    clippy::struct_field_names,
    clippy::useless_borrows_in_formatting,
    clippy::match_same_arms,
    clippy::expect_used,
    clippy::format_collect,
    clippy::items_after_statements,
    clippy::missing_errors_doc,
    clippy::unused_self,
    clippy::unwrap_used,
    reason = "CLI/移植模块剩余风格 lint 不影响正确性，后续逐步收敛"
)]
//! TUHS Wiki 抓取器（替代 `tuhs_wiki_crawl.py`）。
//!
//! 递归抓取 `wiki.tuhs.org` 全站（14 命名空间＋子命名空间），双形态落盘
//! （`.wikitext`／`.md`），写独立 `DuckDB` 库，并抓取外链页／媒体。SSRF 防线：
//! 只放行 http/https、无内嵌凭据、全局地址；连接钉定已校验 IP。HTTPS 经 curl
//! 子进程（`--resolve` 钉定、`--noproxy`、禁自动重定向），零新 Rust TLS 依赖。
//!
//! `--selftest` 覆盖 Wikitext→Markdown 与 HTML→Markdown 两件转换器。

// 移植进行中：抓取编排面尚未接线，转换器／HTTP／DB 辅助件暂为未用。
// 编排面 `run()` 落地后应移除本豁免。
#![allow(dead_code)]

use anyhow::Result;
use regex::Regex;
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, HashMap, HashSet};
use std::fs;
use std::net::{IpAddr, Ipv4Addr, Ipv6Addr, SocketAddr, ToSocketAddrs};
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};
use std::time::{Duration, Instant};

macro_rules! say {
    ($($t:tt)*) => {{
        print!("{}{}", format!($($t)*), crate::cli_io::nl());
        use std::io::Write as _;
        let _ = std::io::stdout().flush();
    }};
}

fn rx(pat: &str) -> Regex {
    Regex::new(pat).expect("内置正则应可编译")
}

fn normalize_newlines(text: &str) -> String {
    text.replace("\r\n", "\n").replace('\r', "\n")
}

fn sha256_hex(data: &[u8]) -> String {
    let mut h = Sha256::new();
    h.update(data);
    h.finalize().iter().map(|x| format!("{x:02x}")).collect()
}

const DOKU: &str = "https://wiki.tuhs.org/doku.php";
const NAMESPACES: [&str; 14] = [
    "systems",
    "source",
    "features",
    "events",
    "people",
    "anecdotes",
    "images",
    "glossary",
    "publications",
    "misc",
    "wiki",
    "blog",
    "playground",
    "refnotes",
];
const NAMESPACE_SENTINEL: &str = "(top)";

fn namespace_of(page_id: &str, namespaces: &[String]) -> String {
    let mut best: Option<String> = None;
    for ns in namespaces {
        if (page_id == ns || page_id.starts_with(&format!("{ns}:")))
            && best.as_ref().is_none_or(|b| ns.len() > b.len())
        {
            best = Some(ns.clone());
        }
    }
    best.unwrap_or_else(|| NAMESPACE_SENTINEL.to_string())
}

fn doku_page_url(page_id: &str) -> String {
    format!("https://wiki.tuhs.org/doku.php?id={page_id}")
}

fn media_url(media_id: &str) -> String {
    format!("https://wiki.tuhs.org/lib/exe/fetch.php?media={media_id}")
}

#[derive(Debug)]
struct CrawlError(String);

impl std::fmt::Display for CrawlError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}", self.0)
    }
}

#[derive(Default, Clone)]
struct ConvertResult {
    markdown: String,
    warnings: Vec<String>,
    internal_links: Vec<(String, String, String)>,
    external_links: Vec<(String, String, String)>,
    images: Vec<(String, String, String)>,
    heading_count: usize,
    link_count: usize,
    code_blocks: usize,
    table_rows: usize,
}

// ── Wikitext → Markdown（DokuWiki 主页转换器）──────────────────────────

struct WikiTextToMarkdown {
    page_id: String,
    namespace: String,
    known_pages: HashSet<String>,
    result: ConvertResult,
    tokens: Vec<String>,
}

impl WikiTextToMarkdown {
    const TOKEN_OPEN: char = '\u{e000}';
    const TOKEN_CLOSE: char = '\u{e001}';

    fn new(page_id: &str, known_pages: Option<&HashSet<String>>) -> Self {
        let namespace = match page_id.rsplit_once(':') {
            Some((ns, _)) => ns.to_string(),
            None => String::new(),
        };
        WikiTextToMarkdown {
            page_id: page_id.to_string(),
            namespace,
            known_pages: known_pages.cloned().unwrap_or_default(),
            result: ConvertResult::default(),
            tokens: Vec::new(),
        }
    }

    fn token(&mut self, rendered: String) -> String {
        self.tokens.push(rendered);
        format!(
            "{}{}{}",
            Self::TOKEN_OPEN,
            (self.tokens.len()).saturating_sub(1),
            Self::TOKEN_CLOSE
        )
    }

    fn resolve_internal(&self, target: &str) -> Result<String, CrawlError> {
        let mut target = target.trim().to_string();
        if let Some(rest) = target.strip_prefix(':') {
            return Ok(rest.to_string());
        }
        if target.starts_with("this>") {
            return Err(CrawlError("interwiki-this".into()));
        }
        if target.starts_with("doku>") {
            return Err(CrawlError("interwiki-doku".into()));
        }
        let head = target.split(':').next().unwrap_or("");
        let before_gt = target.split('>').next().unwrap_or("");
        if head.contains('>') && before_gt.chars().all(char::is_alphabetic) {
            return Err(CrawlError("interwiki".into()));
        }
        if target.starts_with('.') {
            target = target.get(1..).unwrap_or("").to_string();
        }
        if !self.namespace.is_empty() && !target.contains(':') {
            return Ok(format!("{}:{}", self.namespace, target));
        }
        Ok(target)
    }

    fn wikilink(&mut self, inner: &str, context: &str) -> String {
        let (target, label) = match inner.split_once('|') {
            Some((t, l)) => (t.trim().to_string(), l.trim().to_string()),
            None => (inner.trim().to_string(), inner.trim().to_string()),
        };
        let label = if label.is_empty() {
            target.clone()
        } else {
            label
        };
        self.result.link_count = (self.result.link_count).saturating_add(1);
        if rx(r"(?i)^[a-z][a-z0-9+.-]*://").is_match(&target) {
            self.result
                .external_links
                .push((target.clone(), label.clone(), context.to_string()));
            return format!("[{label}]({target})");
        }
        match self.resolve_internal(&target) {
            Err(exc) => {
                self.result
                    .warnings
                    .push(format!("interwiki 未解析：[[{inner}]]（{exc}），原文保留"));
                format!("[[{inner}]]")
            }
            Ok(page_target) => {
                let url = doku_page_url(&page_target);
                self.result
                    .internal_links
                    .push((page_target, label.clone(), context.to_string()));
                format!("[{label}]({url})")
            }
        }
    }

    fn image(&mut self, inner: &str, context: &str) -> String {
        let parts: Vec<&str> = inner.splitn(2, '|').collect();
        let raw_target = parts.get(0).copied().unwrap_or_default().trim();
        let alt = if parts.len() > 1 {
            parts.get(1).copied().unwrap_or_default().trim()
        } else {
            ""
        };
        let target = raw_target.split('?').next().unwrap_or("");
        self.result.link_count = (self.result.link_count).saturating_add(1);
        let url = if rx(r"(?i)^[a-z][a-z0-9+.-]*://").is_match(target) {
            target.to_string()
        } else {
            let mut media_id = target.strip_prefix(':').unwrap_or(target).to_string();
            if !self.namespace.is_empty() && !media_id.contains(':') {
                media_id = format!("{}:{}", self.namespace, media_id);
            }
            media_url(&media_id)
        };
        self.result
            .images
            .push((url.clone(), alt.to_string(), context.to_string()));
        format!("![{alt}]({url})")
    }

    fn inline(&mut self, text: &str, context: &str) -> String {
        if text.is_empty() {
            return String::new();
        }
        let mut out = text.to_string();
        // 1. 图片 {{...}}
        let img_re = rx(r"\{\{([^{}]*)\}\}");
        out = img_re
            .replace_all(&out, |c: &regex::Captures<'_>| {
                let r = self.image(&c[1], context);
                self.token(r)
            })
            .to_string();
        // 2. 内链／外链 [[...]]
        let link_re = rx(r"\[\[([^\[\]]*)\]\]");
        out = link_re
            .replace_all(&out, |c: &regex::Captures<'_>| {
                let inner = &c[1];
                if inner.starts_with('(') || inner.contains("(:)") {
                    self.result
                        .warnings
                        .push(format!("插件宏未解析：[[{inner}]]，原文保留"));
                    return c[0].to_string();
                }
                let r = self.wikilink(inner, context);
                self.token(r)
            })
            .to_string();
        // 3. 等宽 ''...''
        let mono_re = rx(r"''([^'\n]+)''");
        out = mono_re
            .replace_all(&out, |c: &regex::Captures<'_>| {
                let body = &c[1];
                if body.trim().is_empty() {
                    return c[0].to_string();
                }
                self.token(format!("`{}`", body.replace('`', "\u{2018}")))
            })
            .to_string();
        // 4. 粗体／斜体／下划线／删除线
        out = rx(r"\*\*([^*\n]+)\*\*")
            .replace_all(&out, "**$1**")
            .to_string();
        out = rx(r"//([^/\n]+)//").replace_all(&out, "*$1*").to_string();
        out = rx(r"__([^_\n]+)__").replace_all(&out, "__$1__").to_string();
        out = rx(r"~~([^~\n]+)~~").replace_all(&out, "~~$1~~").to_string();
        // 5. 裸 URL（手工复刻 lookbehind）
        let bare = rx(r#"https?://[^\s\[\]{}<>"]+"#);
        let mut buf = String::new();
        let mut last = 0usize;
        for m in bare.find_iter(&out) {
            let prev = out.get(..m.start()).unwrap_or("").chars().next_back();
            let allowed = match prev {
                None => true,
                Some(c) => !(c.is_alphanumeric() || c == '_' || c == '"' || c == '\'' || c == '='),
            };
            buf.push_str(&out.get(last..m.start()).unwrap_or(""));
            if allowed {
                let mut url = m.as_str().to_string();
                let mut trailing = String::new();
                while let Some(c) = url.chars().next_back() {
                    if ".,;:!?".contains(c) {
                        trailing.insert(0, c);
                        url.pop();
                    } else {
                        break;
                    }
                }
                self.result
                    .external_links
                    .push((url.clone(), url.clone(), context.to_string()));
                self.result.link_count = (self.result.link_count).saturating_add(1);
                buf.push_str(&format!("<{url}>{trailing}"));
            } else {
                buf.push_str(m.as_str());
            }
            last = m.end();
        }
        buf.push_str(&out.get(last..).unwrap_or(""));
        out = buf;
        // 6. 换行 \\
        out = hard_breaks(&out);
        // 7. 还原 token
        let mut restored = String::new();
        let chars: Vec<char> = out.chars().collect();
        let mut i = 0;
        while i < chars.len() {
            if chars.get(i).copied().unwrap_or_default() == Self::TOKEN_OPEN {
                let mut j = (i).saturating_add(1);
                let mut digits = String::new();
                while j < chars.len() && chars.get(j).copied().unwrap_or_default().is_ascii_digit()
                {
                    digits.push(chars.get(j).copied().unwrap_or_default());
                    j = (j).saturating_add(1);
                }
                if j < chars.len()
                    && chars.get(j).copied().unwrap_or_default() == Self::TOKEN_CLOSE
                    && !digits.is_empty()
                {
                    let idx: usize = digits.parse().unwrap_or(usize::MAX);
                    if idx < self.tokens.len() {
                        restored.push_str(&self.tokens.get(idx).cloned().unwrap_or_default());
                    } else {
                        restored.extend(chars.get(i..=j).unwrap_or(&[]));
                    }
                    i = (j).saturating_add(1);
                    continue;
                }
            }
            restored.push(chars.get(i).copied().unwrap_or_default());
            i = (i).saturating_add(1);
        }
        restored
    }

    fn convert(&mut self, source: &str) -> ConvertResult {
        let text = normalize_newlines(source);
        let lines: Vec<String> = text.split('\n').map(ToString::to_string).collect();
        let mut out: Vec<String> = Vec::new();
        let mut i = 0usize;
        let n = lines.len();
        while i < n {
            let line = lines.get(i).cloned().unwrap_or_default().clone();
            // 代码块 <code> / <file>
            if let Some(m) = rx(r"(?i)^\s*<(code|file)([^>]*)>(.*)$").captures(&line) {
                let tag = m[1].to_lowercase();
                let attrs = m[2].to_string();
                let rest = m[3].to_string();
                let mut lang = String::new();
                if let Some(lm) =
                    rx(r#"(?i)(?:lang|language)\s*=\s*"?([\w+#.-]+)"#).captures(&attrs)
                {
                    lang = lm[1].to_string();
                } else if !attrs.trim().is_empty() {
                    let bare = attrs.split_whitespace().next().unwrap_or("");
                    if rx(r"^[\w+#.-]+$").is_match(bare) {
                        lang = bare.to_string();
                    }
                }
                let mut body_lines: Vec<String> = Vec::new();
                let close_re = rx(&format!(r"(?i)</{tag}>\s*$"));
                if close_re.is_match(&rest) {
                    body_lines.push(close_re.replace(&rest, "").to_string());
                } else {
                    if !rest.trim().is_empty() {
                        body_lines.push(rest.clone());
                    }
                    i = (i).saturating_add(1);
                    let mut closed = false;
                    while i < n {
                        let any_close = rx(&format!(r"(?i)</{tag}>"));
                        if any_close.is_match(&lines.get(i).cloned().unwrap_or_default()) {
                            let before = any_close
                                .replace(&lines.get(i).cloned().unwrap_or_default(), "")
                                .to_string();
                            if !before.is_empty() {
                                body_lines.push(before);
                            }
                            closed = true;
                            i = (i).saturating_add(1);
                            break;
                        }
                        body_lines.push(lines.get(i).cloned().unwrap_or_default().clone());
                        i = (i).saturating_add(1);
                    }
                    if !closed {
                        self.result
                            .warnings
                            .push(format!("<{tag}> 代码块未闭合，按到文末处理"));
                    }
                }
                out.push(String::new());
                out.push(format!("```{lang}"));
                out.extend(body_lines);
                out.push("```".into());
                out.push(String::new());
                self.result.code_blocks = (self.result.code_blocks).saturating_add(1);
                continue;
            }
            // nowiki（独占行）
            if let Some(m) = rx(r"(?i)^\s*<nowiki>(.*?)</nowiki>\s*$").captures(&line) {
                out.push(String::new());
                out.push(m[1].to_string());
                out.push(String::new());
                i = (i).saturating_add(1);
                continue;
            }
            // 标题
            if let Some((level, title)) = wikitext_heading(&line)
                && !title.is_empty()
            {
                let heading = self.inline(&title, &title);
                out.push(String::new());
                out.push(format!("{} {}", "#".repeat(level), heading));
                out.push(String::new());
                self.result.heading_count = (self.result.heading_count).saturating_add(1);
                i = (i).saturating_add(1);
                continue;
            }
            // 表格
            if rx(r"^\s*[|^]").is_match(&line) {
                let mut table_lines: Vec<String> = Vec::new();
                while i < n && rx(r"^\s*[|^]").is_match(&lines.get(i).cloned().unwrap_or_default())
                {
                    table_lines.push(lines.get(i).cloned().unwrap_or_default().clone());
                    i = (i).saturating_add(1);
                }
                let (md_table, rows) = self.convert_table(&table_lines);
                out.push(String::new());
                out.extend(md_table);
                out.push(String::new());
                self.result.table_rows = (self.result.table_rows).saturating_add(rows);
                continue;
            }
            // 列表
            if rx(r"^\s*(?:\*|-)\s+").is_match(&line) || rx(r"^\s{0,2}\d+\.\s+").is_match(&line) {
                let mut list_lines: Vec<String> = Vec::new();
                while i < n
                    && (rx(r"^\s*(?:\*|-)\s+").is_match(&lines.get(i).cloned().unwrap_or_default())
                        || rx(r"^\s{0,2}\d+\.\s+")
                            .is_match(&lines.get(i).cloned().unwrap_or_default()))
                {
                    list_lines.push(lines.get(i).cloned().unwrap_or_default().clone());
                    i = (i).saturating_add(1);
                }
                out.push(String::new());
                out.extend(self.convert_list(&list_lines));
                out.push(String::new());
                continue;
            }
            // 预格式化（行首 ≥2 空格）
            if rx(r"^ {2,}\S").is_match(&line) {
                let mut pre_lines: Vec<String> = Vec::new();
                while i < n
                    && (rx(r"^ {2,}\S").is_match(&lines.get(i).cloned().unwrap_or_default())
                        || lines.get(i).cloned().unwrap_or_default().trim().is_empty())
                {
                    if lines.get(i).cloned().unwrap_or_default().trim().is_empty() {
                        break;
                    }
                    pre_lines.push(
                        lines
                            .get(i)
                            .cloned()
                            .unwrap_or_default()
                            .chars()
                            .skip(2)
                            .collect(),
                    );
                    i = (i).saturating_add(1);
                }
                out.push(String::new());
                out.push("```".into());
                out.extend(pre_lines);
                out.push("```".into());
                out.push(String::new());
                self.result.code_blocks = (self.result.code_blocks).saturating_add(1);
                continue;
            }
            // 空行
            if line.trim().is_empty() {
                out.push(String::new());
                i = (i).saturating_add(1);
                continue;
            }
            // 段落
            let mut para: Vec<String> = Vec::new();
            while i < n
                && !lines.get(i).cloned().unwrap_or_default().trim().is_empty()
                && !rx(r"^\s*(?:={2,6}|<(?:code|file|nowiki)\b|[|^]|(?:\*|-)\s+)")
                    .is_match(&lines.get(i).cloned().unwrap_or_default())
                && !rx(r"^\s{0,2}\d+\.\s+").is_match(&lines.get(i).cloned().unwrap_or_default())
                && !rx(r"^ {2,}\S").is_match(&lines.get(i).cloned().unwrap_or_default())
            {
                para.push(lines.get(i).cloned().unwrap_or_default().clone());
                i = (i).saturating_add(1);
            }
            if para.is_empty() {
                para.push(line.clone());
                i = (i).saturating_add(1);
            }
            let joined = para.join("\n");
            let ctx: String = para.join(" ").chars().take(200).collect();
            let rendered = self.inline(&joined, &ctx);
            out.push(String::new());
            out.push(rendered);
            out.push(String::new());
        }
        let mut markdown = out.join("\n");
        markdown = rx(r"\n{3,}").replace_all(&markdown, "\n\n").to_string();
        markdown = format!("{}\n", markdown.trim());
        self.detect_residue(&markdown);
        self.result.markdown = markdown;
        self.result.clone()
    }

    fn convert_list(&mut self, lines: &[String]) -> Vec<String> {
        let mut rendered: Vec<String> = Vec::new();
        for line in lines {
            if let Some(m) = rx(r"^(\s*)(?:\*|-)\s+(.*)$").captures(line) {
                let depth = (m[1].chars().count()).div_euclid(2).saturating_sub(1);
                let ctx: String = line.trim().chars().take(200).collect();
                let content = self.inline(&m[2], &ctx);
                rendered.push(format!("{}- {}", "  ".repeat(depth), content));
                continue;
            }
            if let Some(m) = rx(r"^(\s{0,2})(\d+)\.\s+(.*)$").captures(line) {
                let ctx: String = line.trim().chars().take(200).collect();
                let content = self.inline(&m[3], &ctx);
                rendered.push(format!("- {content}"));
            }
        }
        rendered
    }

    fn convert_table(&mut self, lines: &[String]) -> (Vec<String>, usize) {
        let mut rows: Vec<(bool, Vec<String>)> = Vec::new();
        for line in lines {
            let stripped = line.trim().to_string();
            if stripped.is_empty() {
                continue;
            }
            let is_header = stripped.starts_with('^');
            let sep = if is_header { '^' } else { '|' };
            let mut body = if stripped.starts_with('|') || stripped.starts_with('^') {
                stripped.get(1..).unwrap_or("").to_string()
            } else {
                stripped.clone()
            };
            if body.ends_with('|') || body.ends_with('^') {
                body.pop();
            }
            let mut cells: Vec<String> = body.split(sep).map(|c| c.trim().to_string()).collect();
            if cells.len() == 1 && sep == '|' {
                cells = body.split('|').map(|c| c.trim().to_string()).collect();
            }
            if cells.is_empty() || cells.iter().all(|c| c.is_empty() || c == "-") {
                continue;
            }
            let ctx: String = stripped.chars().take(200).collect();
            let rendered: Vec<String> = cells.iter().map(|c| self.inline(c, &ctx)).collect();
            rows.push((is_header, rendered));
        }
        if rows.is_empty() {
            return (Vec::new(), 0);
        }
        let ncol = rows.iter().map(|r| r.1.len()).max().unwrap_or(0);
        let norm: Vec<Vec<String>> = rows
            .iter()
            .map(|r| {
                let mut v = r.1.clone();
                v.extend(std::iter::repeat_n(
                    String::new(),
                    (ncol).saturating_sub(v.len()),
                ));
                v
            })
            .collect();
        let header = &norm.get(0).cloned().unwrap_or_default();
        let mut out = vec![
            format!("| {} |", header.join(" | ")),
            format!("| {} |", vec!["---"; ncol].join(" | ")),
        ];
        for row in norm.get(1..).unwrap_or(&[]) {
            out.push(format!("| {} |", row.join(" | ")));
        }
        (out, norm.len())
    }

    fn detect_residue(&mut self, markdown: &str) {
        let patterns = [
            (r"\{\{[^{}]*\}\}", "未转换的 {{...}} 宏"),
            (r"\[\[[^\[\]]*\]\]", "未转换的 [[...]] 链接"),
            (r"\[\(:[^\[\]]*\)\]", "biblio 类插件宏 [(:...:)]"),
            (r"~~[A-Za-z_]+~~", "DokuWiki 占位宏 ~~...~~"),
            (r"<nowiki>|</nowiki>", "nowiki 标签残留"),
        ];
        for (pattern, label) in patterns {
            let hits: Vec<String> = rx(pattern)
                .find_iter(markdown)
                .map(|m| m.as_str().to_string())
                .collect();
            if !hits.is_empty() {
                let sample: String = hits
                    .get(0)
                    .cloned()
                    .unwrap_or_default()
                    .chars()
                    .take(120)
                    .collect();
                self.result.warnings.push(format!(
                    "{label} × {}，原文保留；示例：{sample}",
                    hits.len()
                ));
            }
        }
    }
}

/// Wikitext 标题行（手工复刻 `^\s*(={2,6})\s*(.*?)\s*\1\s*$`，返回 (级, 题)）。
fn wikitext_heading(line: &str) -> Option<(usize, String)> {
    let t = line.trim();
    let lead = t.chars().take_while(|c| *c == '=').count();
    if !(2..=6).contains(&lead) {
        return None;
    }
    let trail = t.chars().rev().take_while(|c| *c == '=').count();
    if trail < lead {
        return None;
    }
    let inner = &t.get(lead..(t.len()).saturating_sub(trail)).unwrap_or("");
    Some(((7usize).saturating_sub(lead), inner.trim().to_string()))
}

/// `\\\\[ \t]*(\n|$)` → `  \1`（Python `$` 兼作文末与末尾换行前）。
fn hard_breaks(s: &str) -> String {
    let chars: Vec<char> = s.chars().collect();
    let mut out = String::new();
    let mut i = 0;
    while i < chars.len() {
        if chars.get(i).copied().unwrap_or_default() == '\\'
            && (i).saturating_add(1) < chars.len()
            && chars
                .get((i).saturating_add(1))
                .copied()
                .unwrap_or_default()
                == '\\'
        {
            let mut j = (i).saturating_add(2);
            while j < chars.len()
                && (chars.get(j).copied().unwrap_or_default() == ' '
                    || chars.get(j).copied().unwrap_or_default() == '\t')
            {
                j = (j).saturating_add(1);
            }
            if j < chars.len() && chars.get(j).copied().unwrap_or_default() == '\n' {
                out.push_str("  \n");
                i = (j).saturating_add(1);
                continue;
            }
            if j >= chars.len() {
                out.push_str("  ");
                i = j;
                continue;
            }
        }
        out.push(chars.get(i).copied().unwrap_or_default());
        i = (i).saturating_add(1);
    }
    out
}

// ── HTML → Markdown（对应 stdlib HTMLParser 的事件语义）────────────────

enum Ev {
    Start(String, Vec<(String, String)>),
    End(String),
    Data(String),
}

const VOID_TAGS: [&str; 14] = [
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source",
    "track", "wbr",
];

#[expect(
    clippy::many_single_char_names,
    reason = "词法分析器按算法步骤命名局部变量"
)]
fn html_events(src: &str) -> Vec<Ev> {
    let b: Vec<char> = src.chars().collect();
    let mut out: Vec<Ev> = Vec::new();
    let mut i = 0usize;
    let mut text = String::new();
    let n = b.len();
    while i < n {
        if b.get(i).copied().unwrap_or_default() != '<' {
            text.push(b.get(i).copied().unwrap_or_default());
            i = (i).saturating_add(1);
            continue;
        }
        if b.get(i..).unwrap_or(&[]).starts_with(&['<', '!', '-', '-']) {
            if let Some(end) = src.get((i).saturating_add(4)..).unwrap_or("").find("-->") {
                i = i.saturating_add(4).saturating_add(end).saturating_add(3);
            } else {
                i = n;
            }
            continue;
        }
        if b.get(i..).unwrap_or(&[]).starts_with(&['<', '!'])
            || b.get(i..).unwrap_or(&[]).starts_with(&['<', '?'])
        {
            match b.get(i..).unwrap_or(&[]).iter().position(|c| *c == '>') {
                Some(off) => i = (i).saturating_add((off).saturating_add(1)),
                None => i = n,
            }
            continue;
        }
        let closing = b.get((i).saturating_add(1)) == Some(&'/');
        let mut j = i.saturating_add(1).saturating_add(usize::from(closing));
        let name_start = j;
        while j < n
            && (b
                .get(j)
                .copied()
                .unwrap_or_default()
                .is_ascii_alphanumeric()
                || b.get(j).copied().unwrap_or_default() == '-')
        {
            j = (j).saturating_add(1);
        }
        let name: String = b
            .get(name_start..j)
            .unwrap_or(&[])
            .iter()
            .collect::<String>()
            .to_lowercase();
        // 解析属性到标签结束
        let mut attrs: Vec<(String, String)> = Vec::new();
        let mut k = j;
        let mut self_closing = false;
        loop {
            while k < n && b.get(k).copied().unwrap_or_default().is_whitespace() {
                k = (k).saturating_add(1);
            }
            if k >= n {
                break;
            }
            if b.get(k).copied().unwrap_or_default() == '>' {
                break;
            }
            if b.get(k).copied().unwrap_or_default() == '/' {
                self_closing = true;
                k = (k).saturating_add(1);
                continue;
            }
            let an_start = k;
            while k < n
                && !b.get(k).copied().unwrap_or_default().is_whitespace()
                && !['=', '>', '/'].contains(&b.get(k).copied().unwrap_or_default())
            {
                k = (k).saturating_add(1);
            }
            let an: String = b
                .get(an_start..k)
                .unwrap_or(&[])
                .iter()
                .collect::<String>()
                .to_lowercase();
            while k < n && b.get(k).copied().unwrap_or_default().is_whitespace() {
                k = (k).saturating_add(1);
            }
            let mut av = String::new();
            if k < n && b.get(k).copied().unwrap_or_default() == '=' {
                k = (k).saturating_add(1);
                while k < n && b.get(k).copied().unwrap_or_default().is_whitespace() {
                    k = (k).saturating_add(1);
                }
                if k < n
                    && (b.get(k).copied().unwrap_or_default() == '"'
                        || b.get(k).copied().unwrap_or_default() == '\'')
                {
                    let q = b.get(k).copied().unwrap_or_default();
                    k = (k).saturating_add(1);
                    let vs = k;
                    while k < n && b.get(k).copied().unwrap_or_default() != q {
                        k = (k).saturating_add(1);
                    }
                    av = b.get(vs..k).unwrap_or(&[]).iter().collect();
                    if k < n {
                        k = (k).saturating_add(1);
                    }
                } else {
                    let vs = k;
                    while k < n
                        && !b.get(k).copied().unwrap_or_default().is_whitespace()
                        && b.get(k).copied().unwrap_or_default() != '>'
                    {
                        k = (k).saturating_add(1);
                    }
                    av = b.get(vs..k).unwrap_or(&[]).iter().collect();
                }
            }
            attrs.push((an, http_unescape(&av)));
        }
        let tag_end = k;
        if !text.is_empty() {
            out.push(Ev::Data(http_unescape(&text)));
            text.clear();
        }
        if closing {
            out.push(Ev::End(name));
            i = (tag_end).saturating_add(1);
            continue;
        }
        out.push(Ev::Start(name.clone(), attrs));
        i = (tag_end).saturating_add(1);
        if (name == "script" || name == "style") && !self_closing {
            let close = format!("</{name}");
            if let Some(off) = src.get(i..).unwrap_or("").to_lowercase().find(&close) {
                out.push(Ev::Data(
                    src.get(i..(i).saturating_add(off))
                        .unwrap_or("")
                        .to_string(),
                ));
                i = (i).saturating_add((off).saturating_add(close.len()));
                while i < n && b.get(i).copied().unwrap_or_default() != '>' {
                    i = (i).saturating_add(1);
                }
                out.push(Ev::End(name));
                i = (i).saturating_add(1);
            } else {
                out.push(Ev::Data(src.get(i..).unwrap_or("").to_string()));
                i = n;
            }
        } else if (name == "title" || name == "textarea") && !self_closing {
            let close = format!("</{name}");
            if let Some(off) = src.get(i..).unwrap_or("").to_lowercase().find(&close) {
                out.push(Ev::Data(http_unescape(
                    &src.get(i..(i).saturating_add(off)).unwrap_or(""),
                )));
                i = (i).saturating_add((off).saturating_add(close.len()));
                while i < n && b.get(i).copied().unwrap_or_default() != '>' {
                    i = (i).saturating_add(1);
                }
                out.push(Ev::End(name));
                i = (i).saturating_add(1);
            } else {
                out.push(Ev::Data(http_unescape(&src.get(i..).unwrap_or(""))));
                i = n;
            }
        }
        // 自闭合与 void 元素：HTMLParser 只发开始事件（startendtag 在 HtmlToMarkdown
        // 中同样只走开始标签逻辑），不得补发结束事件（否则会误弹 skip_stack）。
    }
    if !text.is_empty() {
        out.push(Ev::Data(http_unescape(&text)));
    }
    out
}

#[derive(Default)]
struct HtmlToMarkdown {
    parts: Vec<String>,
    skip_stack: Vec<String>,
    pre_depth: usize,
    pre_buf: Vec<String>,
    list_stack: Vec<(String, usize)>,
    link_stack: Vec<(String, Vec<String>)>,
    links: Vec<(String, String, String)>,
    images: Vec<(String, String, String)>,
    rows: Vec<(Vec<bool>, Vec<String>)>,
    row: Option<(Vec<bool>, Vec<String>)>,
    cell: Option<Vec<String>>,
    in_title: bool,
    title_parts: Vec<String>,
    table_depth: usize,
    warnings: Vec<String>,
    heading_count: usize,
    code_blocks: usize,
    table_rows: usize,
    recent_text: Vec<String>,
}

const HTML_SKIP_TAGS: [&str; 16] = [
    "script", "style", "nav", "header", "footer", "aside", "form", "noscript", "svg", "iframe",
    "button", "select", "input", "template", "link", "meta",
];

impl HtmlToMarkdown {
    fn new() -> Self {
        HtmlToMarkdown::default()
    }

    fn emit(&mut self, text: &str) {
        self.parts.push(text.to_string());
    }

    fn blank(&mut self) {
        if let Some(last) = self.parts.last()
            && !last.ends_with("\n\n")
        {
            if last.ends_with('\n') {
                self.parts.push("\n".into());
            } else {
                self.parts.push("\n\n".into());
            }
        }
    }

    fn recent(&self) -> String {
        let s = self.recent_text.concat();
        s.chars()
            .rev()
            .take(160)
            .collect::<Vec<_>>()
            .into_iter()
            .rev()
            .collect()
    }

    fn start(&mut self, tag: &str, attrs_list: &[(String, String)]) {
        let tag = tag.to_lowercase();
        let attrs: HashMap<String, String> = attrs_list.iter().cloned().collect();
        if !self.skip_stack.is_empty() {
            if !["br", "img", "hr", "meta", "link", "input"].contains(&tag.as_str()) {
                self.skip_stack.push(tag);
            }
            return;
        }
        if HTML_SKIP_TAGS.contains(&tag.as_str()) {
            self.skip_stack.push(tag);
            return;
        }
        let skip_div_classes = [
            "docinfo",
            "no",
            "a11y",
            "breadcrumbs",
            "trace",
            "pageid",
            "tools",
        ];
        if tag == "div"
            && skip_div_classes.contains(
                &attrs
                    .get("class")
                    .map_or_default(|s| s.to_lowercase())
                    .as_str(),
            )
        {
            self.skip_stack.push(tag);
            return;
        }
        if tag == "title" {
            self.in_title = true;
            return;
        }
        if ["h1", "h2", "h3", "h4", "h5", "h6"].contains(&tag.as_str()) {
            let level: usize = tag.get(1..).unwrap_or("").parse().unwrap_or(1);
            self.blank();
            self.emit(&format!("{} ", "#".repeat(level)));
            self.heading_count = (self.heading_count).saturating_add(1);
            return;
        }
        match tag.as_str() {
            "p" => {
                self.blank();
            }
            "br" => self.emit("  \n"),
            "hr" => {
                self.blank();
                self.emit("---");
                self.blank();
            }
            "ul" | "ol" => self.list_stack.push((tag.clone(), 0)),
            "li" => {
                let depth = self.list_stack.len().saturating_sub(1);
                let mut marker = "-".to_string();
                if let Some((typ, counter)) = self.list_stack.last_mut()
                    && typ == "ol"
                {
                    *counter = (*counter).saturating_add(1);
                    marker = format!("{counter}.");
                }
                self.emit(&format!("\n{}{} ", "  ".repeat(depth), marker));
            }
            "pre" => {
                self.pre_depth = (self.pre_depth).saturating_add(1);
                self.pre_buf = Vec::new();
                self.blank();
                self.emit("```\n");
                self.code_blocks = (self.code_blocks).saturating_add(1);
            }
            "code" => {
                if self.pre_depth == 0 {
                    self.emit("`");
                }
            }
            "table" => {
                self.table_depth = (self.table_depth).saturating_add(1);
                self.rows = Vec::new();
            }
            "tr" => self.row = Some((Vec::new(), Vec::new())),
            "td" | "th" => {
                self.cell = Some(Vec::new());
                if let Some(row) = &mut self.row {
                    row.0.push(tag == "th");
                }
            }
            "blockquote" => {
                self.blank();
                self.emit("> ");
            }
            "a" => {
                let href = attrs.get("href").cloned().unwrap_or_default();
                self.link_stack.push((href, Vec::new()));
                self.emit("[");
            }
            "img" => {
                let src = attrs.get("src").cloned().unwrap_or_default();
                let alt = attrs.get("alt").cloned().unwrap_or_default();
                self.emit(&format!("![{alt}]({src})"));
                let ctx = self.recent();
                self.images.push((src, alt, ctx));
            }
            "strong" | "b" => self.emit("**"),
            "em" | "i" => self.emit("*"),
            "div" | "section" | "article" | "main" | "figure" | "figcaption" => self.blank(),
            "dd" | "dt" => self.emit("\n- "),
            _ => {}
        }
    }

    fn end(&mut self, tag: &str) {
        let tag = tag.to_lowercase();
        if !self.skip_stack.is_empty() {
            self.skip_stack.pop();
            return;
        }
        match tag.as_str() {
            "title" => self.in_title = false,
            "h1" | "h2" | "h3" | "h4" | "h5" | "h6" => self.blank(),
            "p" => self.blank(),
            "ul" | "ol" => {
                self.list_stack.pop();
                self.blank();
            }
            "li" => {}
            "pre" => {
                let body = self.pre_buf.concat();
                self.emit(&body);
                if !body.ends_with('\n') {
                    self.emit("\n");
                }
                self.emit("```\n\n");
                self.pre_depth = self.pre_depth.saturating_sub(1);
            }
            "code" => {
                if self.pre_depth == 0 {
                    self.emit("`");
                }
            }
            "table" => {
                let t = self.flush_table();
                self.emit(&t);
                self.table_depth = self.table_depth.saturating_sub(1);
            }
            "tr" => {
                if let Some(row) = self.row.take() {
                    self.rows.push(row);
                }
            }
            "td" | "th" => {
                if let (Some(cell), Some(row)) = (self.cell.take(), self.row.as_mut()) {
                    let text = clean_cell(&cell.concat());
                    row.1.push(text);
                }
            }
            "a" => {
                if let Some((href, text_parts)) = self.link_stack.pop() {
                    let text = text_parts.concat().trim().to_string();
                    let text = if text.is_empty() { href.clone() } else { text };
                    self.emit(&format!("]({href})"));
                    let ctx = self.recent();
                    self.links.push((href, text, ctx));
                }
            }
            "strong" | "b" => self.emit("**"),
            "em" | "i" => self.emit("*"),
            "div" | "section" | "article" | "main" | "figure" | "figcaption" => self.blank(),
            "blockquote" => self.blank(),
            _ => {}
        }
    }

    fn data(&mut self, data: &str) {
        if !self.skip_stack.is_empty() {
            return;
        }
        if self.in_title {
            self.title_parts.push(data.to_string());
            return;
        }
        if self.pre_depth > 0 {
            self.pre_buf.push(data.to_string());
            return;
        }
        if let Some(cell) = &mut self.cell {
            cell.push(data.to_string());
            self.recent_text.push(data.to_string());
            return;
        }
        if let Some((_href, text)) = self.link_stack.last_mut() {
            text.push(data.to_string());
            self.recent_text.push(data.to_string());
            let t = rx(r"\s+").replace_all(data, " ");
            if !t.trim().is_empty() {
                let t = if self.parts.last().is_some_and(|x| x.ends_with("\n\n")) {
                    t.trim_start().to_string()
                } else {
                    t.to_string()
                };
                self.emit(&t);
            }
            return;
        }
        let text = rx(r"\s+").replace_all(data, " ");
        if !text.trim().is_empty() {
            let text = if self.parts.last().is_some_and(|x| x.ends_with("\n\n")) {
                text.trim_start().to_string()
            } else {
                text.to_string()
            };
            self.emit(&text);
            self.recent_text.push(text);
            if self.recent_text.len() > 40 {
                let keep: Vec<String> = self
                    .recent_text
                    .iter()
                    .rev()
                    .take(20)
                    .cloned()
                    .collect::<Vec<_>>()
                    .into_iter()
                    .rev()
                    .collect();
                self.recent_text = keep;
            }
        }
    }

    fn flush_table(&mut self) -> String {
        let rows: Vec<&(Vec<bool>, Vec<String>)> =
            self.rows.iter().filter(|(_, c)| !c.is_empty()).collect();
        if rows.is_empty() {
            return "\n".to_string();
        }
        let ncol = rows.iter().map(|(_, c)| c.len()).max().unwrap_or(0);
        let norm: Vec<Vec<String>> = rows
            .iter()
            .map(|(_, c)| {
                let mut v = c.clone();
                v.extend(std::iter::repeat_n(
                    String::new(),
                    (ncol).saturating_sub(v.len()),
                ));
                v
            })
            .collect();
        let mut out = String::from("\n\n");
        out.push_str(&format!(
            "| {} |",
            norm.get(0).cloned().unwrap_or_default().join(" | ")
        ));
        out.push('\n');
        out.push_str(&format!("| {} |", vec!["---"; ncol].join(" | ")));
        out.push('\n');
        for row in norm.get(1..).unwrap_or(&[]) {
            out.push_str(&format!("| {} |", row.join(" | ")));
            out.push('\n');
        }
        out.push('\n');
        self.table_rows = norm.len();
        out
    }

    fn title(&self) -> String {
        rx(r"\s+")
            .replace_all(&self.title_parts.concat(), " ")
            .trim()
            .to_string()
    }

    fn markdown(&self) -> String {
        let mut text = self.parts.concat();
        text = text.replace('\u{a0}', " ");
        text = rx(r"\n{3,}").replace_all(&text, "\n\n").to_string();
        let mut lines: Vec<String> = Vec::new();
        for line in text.split('\n') {
            let mut stripped = line.trim_end_matches([' ', '\t']).to_string();
            if line.ends_with("  ") && !stripped.is_empty() {
                stripped.push_str("  ");
            }
            lines.push(stripped);
        }
        let mut cleaned = lines.join("\n").trim().to_string();
        if !cleaned.is_empty() {
            cleaned.push('\n');
        }
        cleaned
    }
}

fn clean_cell(text: &str) -> String {
    let t = rx(r"\s+").replace_all(text, " ").trim().to_string();
    t.replace('|', "\\|")
}

fn html_to_markdown(html_text: &str) -> HtmlToMarkdown {
    let mut parser = HtmlToMarkdown::new();
    for ev in html_events(html_text) {
        match ev {
            Ev::Start(tag, attrs) => parser.start(&tag, &attrs),
            Ev::End(tag) => parser.end(&tag),
            Ev::Data(d) => parser.data(&d),
        }
    }
    parser
}

// ── 基础工具（守卫、路径、命名）────────────────────────────────────────

const ALLOWED_TEXT_EXT: [&str; 2] = ["md", "wikitext"];
const MAGIC_SIGNATURES: [(&[u8], &str); 5] = [
    (b"%PDF-", "pdf"),
    (b"PK\x03\x04", "zip"),
    (b"\x89PNG", "png"),
    (b"GIF8", "gif"),
    (b"\xff\xd8\xff", "jpeg"),
];

fn guard_magic(data: &[u8], label: &str) -> Result<(), CrawlError> {
    for (magic, kind) in MAGIC_SIGNATURES {
        if data.starts_with(magic) {
            return Err(CrawlError(format!(
                "二进制守卫命中：{label} 头部为 {kind}（{magic:?}），拒绝落盘"
            )));
        }
    }
    Ok(())
}

fn write_text_guard(path: &Path, text: &str) -> Result<usize, CrawlError> {
    let suffix = path
        .extension()
        .and_then(|s| s.to_str())
        .unwrap_or("")
        .to_lowercase();
    if !ALLOWED_TEXT_EXT.contains(&suffix.as_str()) {
        return Err(CrawlError(format!(
            "扩展名不允许落盘：{}（只允许 .md／.wikitext）",
            path.display()
        )));
    }
    let mut text = normalize_newlines(text);
    if text.starts_with('\u{feff}') {
        text = text.trim_start_matches('\u{feff}').to_string();
    }
    let data = text.into_bytes();
    guard_magic(&data, &path.display().to_string())?;
    if let Some(d) = path.parent() {
        let _ = fs::create_dir_all(d);
    }
    fs::write(path, &data)
        .map_err(|e| CrawlError(format!("写入失败：{}（{e}）", path.display())))?;
    Ok(data.len())
}

fn sanitize_component(name: &str, limit: usize) -> String {
    let mut cleaned = rx(r#"[<>:"\\|?*\x00-\x1f]"#)
        .replace_all(name, "_")
        .trim()
        .to_string();
    cleaned = cleaned.trim_end_matches([' ', '.']).to_string();
    if cleaned.is_empty() {
        cleaned = "_".into();
    }
    if cleaned.chars().count() > limit {
        let head: String = cleaned.chars().take(limit.saturating_sub(9)).collect();
        cleaned = format!(
            "{}-{}",
            head,
            &crate::build_theme_index::sha1_hex(name.as_bytes())
                .get(..8)
                .unwrap_or("")
        );
    }
    cleaned
}

fn wiki_rel_paths(page_id: &str, _namespace: &str) -> (String, String) {
    let segments: Vec<&str> = page_id.split(':').collect();
    let ns_parts: &[&str] = segments
        .get(..(segments.len()).saturating_sub(1))
        .unwrap_or(&[]);
    let leaf_raw = segments
        .get((segments.len()).saturating_sub(1))
        .copied()
        .unwrap_or_default();
    let mut leaf = sanitize_component(leaf_raw, 80);
    if leaf != leaf_raw {
        let short: String = leaf_raw.chars().take(60).collect();
        leaf = sanitize_component(
            &format!(
                "{}-{}",
                sanitize_component(&short, 80),
                &crate::build_theme_index::sha1_hex(page_id.as_bytes())
                    .get(..8)
                    .unwrap_or("")
            ),
            80,
        );
    }
    let mut prefix = "raw/wiki".to_string();
    for part in ns_parts {
        prefix.push('/');
        prefix.push_str(&sanitize_component(part, 40));
    }
    (
        format!("{prefix}/{leaf}.wikitext"),
        format!("{prefix}/{leaf}.md"),
    )
}

fn url_host(url: &str) -> String {
    let after = url.split_once("://").map_or(url, |x| x.1);
    let authority = after.split(['/', '?', '#']).next().unwrap_or("");
    authority
        .rsplit_once('@')
        .map_or(authority, |x| x.1)
        .to_string()
}

fn url_path(url: &str) -> String {
    let after = url.split_once("://").map_or(url, |x| x.1);
    let rest = match after.find('/') {
        Some(i) => &after.get(i..).unwrap_or(""),
        None => return String::new(),
    };
    rest.split(['?', '#']).next().unwrap_or("").to_string()
}

fn url_query(url: &str) -> String {
    url.split_once('?')
        .map_or_default(|x| x.1.split('#').next().unwrap_or("").to_string())
}

fn external_rel_path(canonical_url: &str) -> String {
    let sha = crate::build_theme_index::sha1_hex(canonical_url.as_bytes());
    let digest = sha.get(..16).unwrap_or("");
    let host = {
        let h = url_host(canonical_url).to_lowercase();
        if h.is_empty() {
            "unknown-host".to_string()
        } else {
            h
        }
    };
    let host_dir = sanitize_component(&host.replace(':', "_"), 60);
    format!("raw/external/{host_dir}/{digest}.md")
}

fn external_page_key(canonical_url: &str) -> String {
    format!(
        "ext:{}",
        &crate::build_theme_index::sha1_hex(canonical_url.as_bytes())
            .get(..16)
            .unwrap_or("")
    )
}

fn title_from_wikitext(text: &str, page_id: &str) -> String {
    for line in normalize_newlines(text).split('\n') {
        if let Some(m) = rx(r"^\s*={2,6}\s*(.+?)\s*={2,6}\s*$").captures(line) {
            return m[1].trim().to_string();
        }
    }
    page_id.rsplit(':').next().unwrap_or(page_id).to_string()
}

// ── URL 规范化与分类 ──────────────────────────────────────────────────

const TRAILING_PUNCT: &str = ".,;:!?'\")]}";
const SITE_HOSTS: [&str; 1] = ["wiki.tuhs.org"];
const MEDIA_EXT: [&str; 24] = [
    ".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".ico", ".bmp", ".tif", ".tiff", ".mp3",
    ".mp4", ".ogg", ".oga", ".ogv", ".webm", ".mov", ".avi", ".wav", ".m4v", ".m4a", ".flac",
    ".mpg", ".mpeg",
];
const BOOK_EXT: [&str; 7] = [".epub", ".mobi", ".azw", ".azw3", ".djvu", ".fb2", ".lit"];
const ARCHIVE_EXT: [&str; 15] = [
    ".tar", ".tgz", ".zip", ".gz", ".bz2", ".xz", ".7z", ".iso", ".img", ".dmg", ".tbz2", ".txz",
    ".tar.gz", ".tar.bz2", ".tar.xz",
];
const NON_CONTENT_DO: [&str; 26] = [
    "login",
    "edit",
    "revisions",
    "backlink",
    "media",
    "index",
    "recent",
    "search",
    "admin",
    "export_raw",
    "export_xhtml",
    "diff",
    "info",
    "subscribe",
    "unsubscribe",
    "denied",
    "preview",
    "conflict",
    "save",
    "draft",
    "recover",
    "cancel",
    "check",
    "source",
    "show",
    "locked",
];

fn parse_query(query: &str) -> BTreeMap<String, Vec<String>> {
    let mut out: BTreeMap<String, Vec<String>> = BTreeMap::new();
    for pair in query.split('&') {
        if pair.is_empty() {
            continue;
        }
        let (k, v) = pair.split_once('=').unwrap_or((pair, ""));
        out.entry(percent_decode(k))
            .or_default()
            .push(percent_decode(v));
    }
    out
}

fn percent_decode(s: &str) -> String {
    let b = s.as_bytes();
    let mut out: Vec<u8> = Vec::new();
    let mut i = 0;
    while i < b.len() {
        if b.get(i).copied().unwrap_or_default() == b'%'
            && (i).saturating_add(2) < b.len()
            && let Ok(v) = u8::from_str_radix(
                &s.get((i).saturating_add(1)..(i).saturating_add(3))
                    .unwrap_or(""),
                16,
            )
        {
            out.push(v);
            i = (i).saturating_add(3);
            continue;
        }
        if b.get(i).copied().unwrap_or_default() == b'+' {
            out.push(b' ');
        } else {
            out.push(b.get(i).copied().unwrap_or_default());
        }
        i = (i).saturating_add(1);
    }
    String::from_utf8_lossy(&out).to_string()
}

fn urlunsplit(scheme: &str, netloc: &str, path: &str, query: &str) -> String {
    let mut out = String::new();
    if !scheme.is_empty() {
        out.push_str(scheme);
        out.push(':');
    }
    if !netloc.is_empty() || !scheme.is_empty() {
        out.push_str("//");
        out.push_str(netloc);
    }
    out.push_str(path);
    if !query.is_empty() {
        out.push('?');
        out.push_str(query);
    }
    out
}

fn urljoin(base: &str, loc: &str) -> String {
    if loc.contains("://") {
        return loc.to_string();
    }
    let scheme = base.split_once("://").map_or("https", |x| x.0);
    if let Some(rest) = loc.strip_prefix("//") {
        return format!("{scheme}://{rest}");
    }
    let after = base.split_once("://").map_or("", |x| x.1);
    let authority = after.split('/').next().unwrap_or("");
    if loc.starts_with('/') {
        return format!("{scheme}://{authority}{loc}");
    }
    let path = after.split_once('/').map_or("", |x| x.1);
    let dir = match path.rfind('/') {
        Some(i) => &path.get(..=i).unwrap_or(""),
        None => "",
    };
    format!("{scheme}://{authority}/{dir}{loc}")
}

fn http_unescape(s: &str) -> String {
    let mut out = String::new();
    let mut it = s.chars().peekable();
    while let Some(c) = it.next() {
        if c != '&' {
            out.push(c);
            continue;
        }
        let mut ent = String::new();
        while let Some(&n) = it.peek() {
            if n == ';' {
                it.next();
                break;
            }
            if ent.len() > 10 || n.is_whitespace() {
                break;
            }
            ent.push(n);
            it.next();
        }
        let rep: Option<String> = match ent.as_str() {
            "amp" => Some("&".into()),
            "lt" => Some("<".into()),
            "gt" => Some(">".into()),
            "quot" => Some("\"".into()),
            "apos" => Some("'".into()),
            "nbsp" => Some("\u{a0}".into()),
            e if e.starts_with("#x") || e.starts_with("#X") => {
                u32::from_str_radix(&e.get(2..).unwrap_or(""), 16)
                    .ok()
                    .and_then(char::from_u32)
                    .map(|c| c.to_string())
            }
            e if e.starts_with('#') => e
                .get(1..)
                .unwrap_or("")
                .parse::<u32>()
                .ok()
                .and_then(char::from_u32)
                .map(|c| c.to_string()),
            _ => None,
        };
        if let Some(r) = rep {
            out.push_str(&r)
        } else {
            out.push('&');
            out.push_str(&ent);
        }
    }
    out
}

fn canonicalize_url(url: &str, base_url: &str) -> String {
    let mut u = http_unescape(url.trim());
    u = u
        .trim_end_matches(|c| TRAILING_PUNCT.contains(c))
        .to_string();
    if u.is_empty() {
        return String::new();
    }
    let mut full = u.clone();
    if !full.contains("://") {
        full = urljoin(base_url, &full);
    }
    let scheme = full
        .split_once("://")
        .map_or_default(|x| x.0.to_lowercase());
    let after = full.split_once("://").map_or("", |x| x.1);
    let authority_end = after.find(['/', '?', '#']).unwrap_or(after.len());
    let mut netloc = after.get(..authority_end).unwrap_or("").to_lowercase();
    if scheme == "http" && netloc.ends_with(":80") {
        netloc.truncate((netloc.len()).saturating_sub(3));
    }
    if scheme == "https" && netloc.ends_with(":443") {
        netloc.truncate((netloc.len()).saturating_sub(4));
    }
    let rest = &after.get(authority_end..).unwrap_or("");
    let path_raw = rest.split(['?', '#']).next().unwrap_or("");
    let mut path = if path_raw.is_empty() {
        "/".to_string()
    } else {
        path_raw.to_string()
    };
    while path.chars().count() > 1
        && path
            .chars()
            .next_back()
            .is_some_and(|c| TRAILING_PUNCT.contains(c))
    {
        path.pop();
    }
    let query = rest
        .split_once('?')
        .map_or_default(|x| x.1.split('#').next().unwrap_or("").to_string());
    let trimmed = path.trim_end_matches('/');
    let path = if trimmed.is_empty() { "/" } else { trimmed };
    urlunsplit(&scheme, &netloc, path, &query)
}

fn alternate_url(url: &str) -> Option<String> {
    let host = url_host(url).to_lowercase();
    let path = url_path(url);
    let query = url_query(url);
    let scheme = url.split_once("://").map_or("https", |x| x.0).to_string();
    if (host == "www.freebsd.org" || host == "freebsd.org") && path.starts_with("/cgi/man.cgi") {
        return Some(urlunsplit(&scheme, "man.freebsd.org", &path, &query));
    }
    if host == "minnie.cs.adfa.oz.au" && path.starts_with("/PUPS") {
        return Some(urlunsplit("https", "minnie.tuhs.org", &path, &query));
    }
    None
}

fn url_extension(canonical: &str) -> String {
    let path = url_path(canonical).to_lowercase();
    let name = path.rsplit('/').next().unwrap_or("");
    for ext in [".tar.gz", ".tar.bz2", ".tar.xz"] {
        if name.ends_with(ext) {
            return ext.to_string();
        }
    }
    match name.rsplit_once('.') {
        Some((_, e)) => format!(".{e}"),
        None => String::new(),
    }
}

#[derive(Clone, Default)]
struct Classified {
    raw: String,
    canonical: String,
    kind: String,
    target_page_key: Option<String>,
    resolution_status: String,
    exclude_kind: Option<String>,
    reason: Option<String>,
    review_flag: i64,
    content_length: Option<i64>,
    content_type: Option<String>,
}

struct UrlClassifier {
    known_pages: HashSet<String>,
}

impl UrlClassifier {
    fn new(known_pages: &HashSet<String>) -> Self {
        UrlClassifier {
            known_pages: known_pages.clone(),
        }
    }

    fn classify(&mut self, raw_url: &str, anchor: &str, page_url: &str) -> Classified {
        if raw_url.trim().starts_with('#') {
            return Classified {
                raw: raw_url.to_string(),
                canonical: raw_url.trim().to_string(),
                kind: "non_content".into(),
                resolution_status: "skipped".into(),
                reason: Some("锚点链接".into()),
                ..Default::default()
            };
        }
        let canonical = canonicalize_url(raw_url, page_url);
        let mut result = Classified {
            raw: raw_url.to_string(),
            canonical: canonical.clone(),
            kind: "external".into(),
            resolution_status: "queued".into(),
            ..Default::default()
        };
        if canonical.is_empty() {
            result.kind = "non_content".into();
            result.resolution_status = "skipped".into();
            result.reason = Some("空链接".into());
            return result;
        }
        let scheme = canonical
            .split_once("://")
            .map_or_default(|x| x.0.to_lowercase());
        let host = url_host(&canonical).to_lowercase();
        let path = url_path(&canonical);
        let ext = url_extension(&canonical);
        let anchor_l = anchor.to_lowercase();
        let query = parse_query(&url_query(&canonical));

        if ["mailto", "javascript", "tel", "data", "irc", "news"].contains(&scheme.as_str()) {
            result.kind = "non_content".into();
            result.resolution_status = "skipped".into();
            result.reason = Some(format!("非内容协议 {scheme}:"));
            return result;
        }
        if canonical.starts_with('#') || scheme.is_empty() {
            result.kind = "non_content".into();
            result.resolution_status = "skipped".into();
            result.reason = Some("锚点链接".into());
            return result;
        }
        if ["feed.php", "opensearch.php", "manifest.php"]
            .iter()
            .any(|s| path.ends_with(s))
        {
            result.kind = "non_content".into();
            result.resolution_status = "skipped".into();
            result.reason = Some("站点导出／订阅接口".into());
            return result;
        }
        if rx(r"(?i)/lib/exe/(css|js|indexer|img|taskrunner)\.php").is_match(&path) {
            result.kind = "non_content".into();
            result.resolution_status = "skipped".into();
            result.reason = Some("站点静态资源接口".into());
            return result;
        }
        if path.starts_with("/lib/tpl/") || path.starts_with("/lib/images/") {
            result.kind = "non_content".into();
            result.resolution_status = "skipped".into();
            result.reason = Some("站点模板资源".into());
            return result;
        }
        if let Some(do_vals) = query.get("do") {
            let do_value = do_vals.first().map_or_default(|s| s.to_lowercase());
            if !do_value.is_empty() && do_value != "show" {
                result.kind = "non_content".into();
                result.resolution_status = "skipped".into();
                result.reason = Some(format!("站点动作 URL（do={do_value}）"));
                return result;
            }
        }
        if MEDIA_EXT.contains(&ext.as_str())
            || (path.contains("fetch.php") && url_query(&canonical).contains("media="))
            || path.contains("/_media/")
        {
            result.kind = "media".into();
            result.resolution_status = "registered".into();
            result.reason = Some("图片／音视频本体，仅登记不下载".into());
            return result;
        }
        if BOOK_EXT.contains(&ext.as_str()) {
            result.kind = "excluded_book".into();
            result.resolution_status = "excluded".into();
            result.exclude_kind = Some("book".into());
            result.reason = Some(format!("电子书扩展名 {ext}"));
            return result;
        }
        if rx(r"(?i)/books?/").is_match(&path) {
            result.kind = "excluded_book".into();
            result.resolution_status = "excluded".into();
            result.exclude_kind = Some("book".into());
            result.reason = Some("URL 路径属书库目录（/Books/）".into());
            result.review_flag = 1;
            return result;
        }
        if ext == ".pdf" {
            let name_hint = format!(
                "{anchor_l} {}",
                path.rsplit('/').next().unwrap_or("").to_lowercase()
            );
            if name_hint.contains("book") {
                result.kind = "excluded_book".into();
                result.resolution_status = "excluded".into();
                result.exclude_kind = Some("book".into());
                result.reason = Some("PDF 链接文本／文件名含 book".into());
                result.review_flag = 1;
                return result;
            }
        }
        if ARCHIVE_EXT.contains(&ext.as_str()) {
            result.kind = "excluded_source".into();
            result.resolution_status = "excluded".into();
            result.exclude_kind = Some("source_code".into());
            result.reason = Some(format!("源码／镜像压缩包扩展名 {ext}"));
            return result;
        }
        if path.contains("cgi-bin/utree.pl") {
            result.kind = "excluded_source".into();
            result.resolution_status = "excluded".into();
            result.exclude_kind = Some("source_code".into());
            result.reason = Some("Unix Tree 源码浏览入口".into());
            return result;
        }
        if host == "raw.githubusercontent.com" || host.ends_with(".raw.githubusercontent.com") {
            result.kind = "excluded_source".into();
            result.resolution_status = "excluded".into();
            result.exclude_kind = Some("source_code".into());
            result.reason = Some("GitHub raw 文件直链".into());
            return result;
        }
        if SITE_HOSTS.contains(&host.as_str()) {
            let mut target: Option<String> = None;
            if let Some(ids) = query.get("id") {
                target = ids.first().cloned();
            } else if ["/", "/doku.php", "/index.php"].contains(&path.as_str())
                && !query.contains_key("id")
            {
                target = Some("start".into());
            }
            if let Some(t) = target {
                let t = t.replace(' ', "_");
                result.kind = "internal".into();
                result.target_page_key = Some(t.clone());
                result.resolution_status = if self.known_pages.contains(&t) {
                    "queued"
                } else {
                    "broken_internal"
                }
                .into();
                result.reason = None;
                return result;
            }
            result.kind = "non_content".into();
            result.resolution_status = "skipped".into();
            result.reason = Some("站内非页面 URL".into());
            return result;
        }
        if scheme == "http" || scheme == "https" {
            result.kind = "external".into();
            result.resolution_status = "queued".into();
            return result;
        }
        result.kind = "non_content".into();
        result.resolution_status = "skipped".into();
        result.reason = Some(format!("未支持的协议 {scheme}"));
        result
    }
}

fn extract_wikitext_urls(source: &str) -> Vec<(String, String, String)> {
    let mut out = Vec::new();
    let mut cleaned = rx(r"\[\[[^\[\]]*\]\]")
        .replace_all(&normalize_newlines(source), " ")
        .to_string();
    cleaned = rx(r"\{\{[^{}]*\}\}").replace_all(&cleaned, " ").to_string();
    let chars: Vec<char> = cleaned.chars().collect();
    for m in rx(r#"https?://[^\s\[\]{}<>"|]+"#).find_iter(&cleaned) {
        let url = m.as_str().to_string();
        // 字符偏移
        let start = cleaned
            .get(..m.start())
            .unwrap_or("")
            .chars()
            .count()
            .saturating_sub(60);
        let end = (cleaned.get(..m.end()).unwrap_or("").chars().count()).saturating_add(60);
        let context: String = chars
            .get(start.min(chars.len())..end.min(chars.len()))
            .unwrap_or(&[])
            .iter()
            .collect::<String>()
            .trim()
            .to_string();
        out.push((url.clone(), url, context));
    }
    out
}

// ── Markdown 块解析 ───────────────────────────────────────────────────

#[derive(Clone)]
struct Block {
    block_type: String,
    block_level: Option<i64>,
    heading_path: String,
    block_content: String,
    block_page: Option<i64>,
    start: usize,
    end: usize,
}

fn parse_markdown_blocks(markdown: &str) -> Vec<Block> {
    let text = normalize_newlines(markdown);
    let lines: Vec<&str> = text.split('\n').collect();
    let mut blocks: Vec<Block> = Vec::new();
    let mut heading_stack: Vec<(usize, String)> = Vec::new();
    let mut offset = 0usize;
    let mut idx = 0usize;
    let n = lines.len();
    macro_rules! hpath {
        () => {
            heading_stack
                .iter()
                .map(|(_, t)| t.clone())
                .collect::<Vec<_>>()
                .join(" > ")
        };
    }
    while idx < n {
        let line = lines.get(idx).copied().unwrap_or_default();
        let line_start = offset;
        let stripped = line.trim();
        if stripped.starts_with("```") {
            offset = (offset).saturating_add((line.chars().count()).saturating_add(1));
            idx = (idx).saturating_add(1);
            let mut code_lines: Vec<&str> = Vec::new();
            while idx < n {
                if lines
                    .get(idx)
                    .copied()
                    .unwrap_or_default()
                    .trim()
                    .starts_with("```")
                {
                    offset = offset
                        .saturating_add(lines.get(idx).copied().unwrap_or_default().chars().count())
                        .saturating_add(1);
                    idx = idx.saturating_add(1);
                    break;
                }
                code_lines.push(lines.get(idx).copied().unwrap_or_default());
                offset = offset
                    .saturating_add(lines.get(idx).copied().unwrap_or_default().chars().count())
                    .saturating_add(1);
                idx = idx.saturating_add(1);
            }
            blocks.push(Block {
                block_type: "code_block".into(),
                block_level: None,
                heading_path: hpath!(),
                block_content: code_lines.join("\n"),
                block_page: None,
                start: line_start,
                end: offset,
            });
            continue;
        }
        if stripped.is_empty() {
            offset = (offset).saturating_add((line.chars().count()).saturating_add(1));
            idx = (idx).saturating_add(1);
            continue;
        }
        if let Some(m) = rx(r"^\[\[page=(\d+)\]\]$").captures(stripped) {
            blocks.push(Block {
                block_type: "page_break".into(),
                block_level: None,
                heading_path: hpath!(),
                block_content: stripped.to_string(),
                block_page: m[1].parse().ok(),
                start: line_start,
                end: (line_start).saturating_add(line.chars().count()),
            });
            offset = (offset).saturating_add((line.chars().count()).saturating_add(1));
            idx = (idx).saturating_add(1);
            continue;
        }
        if let Some(m) = rx(r"^(#{1,6})\s+(.*)$").captures(line) {
            let level = m[1].chars().count();
            let text = m[2].trim().to_string();
            while let Some((l, _)) = heading_stack.last() {
                if *l >= level {
                    heading_stack.pop();
                } else {
                    break;
                }
            }
            heading_stack.push((level, text.clone()));
            blocks.push(Block {
                block_type: "heading".into(),
                block_level: Some(i64::try_from(level).unwrap_or_default()),
                heading_path: hpath!(),
                block_content: text,
                block_page: None,
                start: line_start,
                end: (line_start).saturating_add(line.chars().count()),
            });
            offset = (offset).saturating_add((line.chars().count()).saturating_add(1));
            idx = (idx).saturating_add(1);
            continue;
        }
        if rx(r"^\s*\|").is_match(line) {
            if rx(r"^\s*\|[\s:\-|]+\|\s*$").is_match(line) {
                offset = (offset).saturating_add((line.chars().count()).saturating_add(1));
                idx = (idx).saturating_add(1);
                continue;
            }
            blocks.push(Block {
                block_type: "table_row".into(),
                block_level: Some(0),
                heading_path: hpath!(),
                block_content: stripped.to_string(),
                block_page: None,
                start: line_start,
                end: (line_start).saturating_add(line.chars().count()),
            });
            offset = (offset).saturating_add((line.chars().count()).saturating_add(1));
            idx = (idx).saturating_add(1);
            continue;
        }
        if let Some(m) = rx(r"^(\s*)([-*+]|\d+\.)\s+(.*)$").captures(line) {
            let level = (m[1].chars().count()).div_euclid(2);
            blocks.push(Block {
                block_type: "list_item".into(),
                block_level: Some(i64::try_from(level).unwrap_or_default()),
                heading_path: hpath!(),
                block_content: m[3].trim().to_string(),
                block_page: None,
                start: line_start,
                end: (line_start).saturating_add(line.chars().count()),
            });
            offset = (offset).saturating_add((line.chars().count()).saturating_add(1));
            idx = (idx).saturating_add(1);
            continue;
        }
        if stripped.starts_with('>') {
            let mut quote_lines: Vec<String> = Vec::new();
            while idx < n
                && lines
                    .get(idx)
                    .copied()
                    .unwrap_or_default()
                    .trim()
                    .starts_with('>')
            {
                let t = lines.get(idx).copied().unwrap_or_default().trim();
                quote_lines.push(t.get(1..).unwrap_or("").trim().to_string());
                offset = offset
                    .saturating_add(lines.get(idx).copied().unwrap_or_default().chars().count())
                    .saturating_add(1);
                idx = (idx).saturating_add(1);
            }
            blocks.push(Block {
                block_type: "quote".into(),
                block_level: None,
                heading_path: hpath!(),
                block_content: quote_lines
                    .into_iter()
                    .filter(|q| !q.is_empty())
                    .collect::<Vec<_>>()
                    .join(" "),
                block_page: None,
                start: line_start,
                end: offset,
            });
            continue;
        }
        if rx(r"^!\[[^\]]*\]\([^)]*\)\s*$").is_match(stripped) {
            blocks.push(Block {
                block_type: "image_placeholder".into(),
                block_level: None,
                heading_path: hpath!(),
                block_content: stripped.to_string(),
                block_page: None,
                start: line_start,
                end: (line_start).saturating_add(line.chars().count()),
            });
            offset = (offset).saturating_add((line.chars().count()).saturating_add(1));
            idx = (idx).saturating_add(1);
            continue;
        }
        let mut para_lines: Vec<String> = Vec::new();
        while idx < n {
            let current = lines.get(idx).copied().unwrap_or_default();
            if current.trim().is_empty() {
                break;
            }
            if rx(r"^(#{1,6})\s+").is_match(current) || current.trim().starts_with("```") {
                break;
            }
            if rx(r"^\s*\|").is_match(current) || rx(r"^(\s*)([-*+]|\d+\.)\s+").is_match(current) {
                break;
            }
            if current.trim().starts_with('>') || rx(r"^\[\[page=\d+\]\]$").is_match(current.trim())
            {
                break;
            }
            para_lines.push(current.trim().to_string());
            offset = (offset).saturating_add((current.chars().count()).saturating_add(1));
            idx = (idx).saturating_add(1);
        }
        if para_lines.is_empty() {
            offset = (offset).saturating_add((line.chars().count()).saturating_add(1));
            idx = (idx).saturating_add(1);
        } else {
            blocks.push(Block {
                block_type: "paragraph".into(),
                block_level: None,
                heading_path: hpath!(),
                block_content: para_lines.join(" "),
                block_page: None,
                start: line_start,
                end: if offset > line_start {
                    (offset).saturating_sub(1)
                } else {
                    line_start
                },
            });
        }
    }
    blocks
}

// ── 自检（离线）──────────────────────────────────────────────────────

const WIKITEXT_FIXTURE: &str = r#"====== Main Title ======

Intro paragraph with **bold**, //italic//, ''mono'' and a [[:people:dennis_ritchie|Dennis]] link, external [[https://example.org/page|Example]] and bare https://example.org/bare.

===== Section A =====

  * first item
  * second item
    * nested item

  - dash item
  - another

1. ordered one
2. ordered two

<code python>
print("hello")
</code>

^ Head 1 ^ Head 2 ^
| cell 1 | cell 2 |
| cell 3 | cell 4 |

{{:images:photo.jpg?direct&400|A photo}}

Text with line break\\
next line

~~REFNOTES~~

<nowiki>**not bold**</nowiki>

    indented preformatted
    second line

[(:biblio:prog:KnuthLCE1985Knuth, Jan 1985.)]
"#;

const HTML_FIXTURE: &str = r#"<!DOCTYPE html><html><head><title>Fixture Title</title>
<style>.x{color:red}</style><script>var a=1;</script></head>
<body><header><h1>Header junk</h1></header><nav><a href="/nav">Nav</a></nav>
<main><h1>Main Heading</h1><p>Paragraph with <strong>bold</strong> and
<em>italic</em> and a <a href="https://example.org/x">link</a>.<br>Second line.</p>
<h2>Sub Heading</h2><ul><li>Item one</li><li>Item two<ul><li>Nested</li></ul></li></ul>
<ol><li>First</li><li>Second</li></ol>
<pre class="code">code line 1
code line 2</pre>
<table><tr><th>H1</th><th>H2</th></tr><tr><td>c1</td><td>c2</td></tr></table>
<img src="https://example.org/pic.png" alt="Pic">
<blockquote>Quoted text</blockquote>
<form><input name="q"></form></main>
<footer>Footer junk</footer><aside>Aside junk</aside></body></html>"#;

const MD_FIXTURE: &str = r"# Top

Paragraph one.

## Child

- item a
- item b

```text
code line
```

| Head | Value |
| --- | --- |
| a | 1 |

> quoted

[[page=2]]

![alt](https://example.org/img.png)
";

/// Python bytes repr（b'...'）。
fn py_bytes_repr(b: &[u8]) -> String {
    let mut out = String::from("b'");
    for &c in b {
        match c {
            b'\\' => out.push_str("\\\\"),
            b'\'' => out.push_str("\\'"),
            b'\n' => out.push_str("\\n"),
            b'\r' => out.push_str("\\r"),
            b'\t' => out.push_str("\\t"),
            0x20..=0x7e => out.push(char::from(c)),
            _ => out.push_str(&format!("\\x{c:02x}")),
        }
    }
    out.push('\'');
    out
}

fn cmd_selftest(repo: &Path) -> i32 {
    let mut failures: Vec<String> = Vec::new();
    let mut checks = 0usize;
    macro_rules! check {
        ($label:expr, $cond:expr, $detail:expr) => {{
            checks = (checks).saturating_add(1);
            if $cond {
                say!("  PASS {}", $label);
            } else {
                say!("  FAIL {} {}", $label, $detail);
                failures.push($label.to_string());
            }
        }};
    }

    say!("[selftest] Wikitext → Markdown");
    let known: HashSet<String> = ["people:dennis_ritchie".to_string()].into_iter().collect();
    let conv = WikiTextToMarkdown::new("people:tester", Some(&known)).convert(WIKITEXT_FIXTURE);
    let md = &conv.markdown;
    check!("h1", md.contains("# Main Title"), "");
    check!("h2", md.contains("## Section A"), "");
    check!("bold", md.contains("**bold**"), "");
    check!("italic", md.contains("*italic*"), "");
    check!("mono", md.contains("`mono`"), "");
    check!(
        "internal link",
        md.contains("[Dennis](https://wiki.tuhs.org/doku.php?id=people:dennis_ritchie)"),
        ""
    );
    check!(
        "external link",
        md.contains("[Example](https://example.org/page)"),
        ""
    );
    check!("bare url", md.contains("<https://example.org/bare>"), "");
    check!("list item", md.contains("- first item"), "");
    check!("nested list", md.contains("  - nested item"), "");
    check!(
        "ordered list",
        md.contains("- ordered one") && md.contains("- ordered two"),
        ""
    );
    check!(
        "code fence",
        md.contains("```python") && md.contains("print(\"hello\")"),
        ""
    );
    check!("table header", md.contains("| Head 1 | Head 2 |"), "");
    check!("table separator", md.contains("| --- | --- |"), "");
    check!("table row", md.contains("| cell 1 | cell 2 |"), "");
    check!(
        "image",
        md.contains("![A photo](https://wiki.tuhs.org/lib/exe/fetch.php?media=images:photo.jpg)"),
        ""
    );
    check!(
        "hard break",
        md.contains("Text with line break  \nnext line"),
        ""
    );
    check!("nowiki", md.contains("**not bold**"), "");
    check!("preformatted", md.contains("indented preformatted"), "");
    check!(
        "warnings non-empty",
        !conv.warnings.is_empty(),
        format!("warnings={:?}", conv.warnings)
    );
    check!(
        "macro warning",
        conv.warnings.iter().any(|w| w.contains("REFNOTES")),
        ""
    );
    check!(
        "biblio warning",
        conv.warnings.iter().any(|w| w.contains("biblio")),
        ""
    );
    check!(
        "heading count",
        conv.heading_count == 2,
        conv.heading_count.to_string()
    );
    check!(
        "link collected",
        conv.internal_links
            .iter()
            .any(|(t, _, _)| t == "people:dennis_ritchie"),
        ""
    );

    say!("[selftest] HTML → Markdown");
    let hp = html_to_markdown(HTML_FIXTURE);
    let hmd = hp.markdown();
    check!("title", hp.title() == "Fixture Title", hp.title());
    check!("h1", hmd.contains("# Main Heading"), "");
    check!("h2", hmd.contains("## Sub Heading"), "");
    check!(
        "paragraph",
        hmd.contains("Paragraph with **bold** and *italic*"),
        ""
    );
    check!("link", hmd.contains("[link](https://example.org/x)"), "");
    check!("br", hmd.contains("Second line."), "");
    check!("ul item", hmd.contains("- Item one"), "");
    check!("nested ul", hmd.contains("  - Nested"), "");
    check!("ol item", hmd.contains("1. First"), "");
    check!(
        "code",
        hmd.contains("code line 1") && hmd.contains("```"),
        ""
    );
    check!("table header", hmd.contains("| H1 | H2 |"), "");
    check!("table cell", hmd.contains("| c1 | c2 |"), "");
    check!(
        "image",
        hmd.contains("![Pic](https://example.org/pic.png)"),
        ""
    );
    check!("quote", hmd.contains("Quoted text"), "");
    check!("skip script", !hmd.contains("var a=1"), "");
    check!("skip style", !hmd.contains("color:red"), "");
    check!("skip nav", !hmd.contains("Nav"), "");
    check!(
        "skip header/footer",
        !hmd.contains("Header junk") && !hmd.contains("Footer junk"),
        ""
    );
    check!("skip aside/form", !hmd.contains("Aside junk"), "");

    say!("[selftest] 链接分类");
    let mut clf = UrlClassifier::new(&known);
    let cases: [(&str, &str, Option<&str>); 15] = [
        (
            "https://wiki.tuhs.org/doku.php?id=people:dennis_ritchie",
            "internal",
            None,
        ),
        (
            "https://wiki.tuhs.org/doku.php?id=people:nobody",
            "internal",
            Some("broken_internal"),
        ),
        ("https://example.org/paper.html", "external", None),
        (
            "https://wiki.tuhs.org/lib/exe/fetch.php?media=images:x.jpg",
            "media",
            None,
        ),
        (
            "https://example.org/book.epub",
            "excluded_book",
            Some("excluded"),
        ),
        (
            "http://www.tuhs.org/Archive/Documentation/Books/Life_with_Unix.pdf",
            "excluded_book",
            Some("excluded"),
        ),
        (
            "https://example.org/src.tar.gz",
            "excluded_source",
            Some("excluded"),
        ),
        (
            "http://www.tuhs.org/cgi-bin/utree.pl?file=32V",
            "excluded_source",
            Some("excluded"),
        ),
        (
            "https://raw.githubusercontent.com/a/b/c",
            "excluded_source",
            Some("excluded"),
        ),
        ("mailto:a@b.c", "non_content", Some("skipped")),
        ("javascript:void(0)", "non_content", Some("skipped")),
        (
            "https://wiki.tuhs.org/doku.php?id=start&do=login",
            "non_content",
            Some("skipped"),
        ),
        (
            "https://wiki.tuhs.org/feed.php",
            "non_content",
            Some("skipped"),
        ),
        ("https://example.org/pic.png", "media", None),
        ("#section", "non_content", Some("skipped")),
    ];
    for (raw, want_kind, want_status) in cases {
        let item = clf.classify(raw, "", &format!("{DOKU}?id=start"));
        let mut ok = item.kind == want_kind;
        if let Some(st) = want_status {
            ok = ok && item.resolution_status == st;
        }
        check!(
            format!("classify {raw} -> {want_kind}"),
            ok,
            format!("got {}/{}", item.kind, item.resolution_status)
        );
    }

    say!("[selftest] 二进制守卫");
    for magic in [
        &b"%PDF-1.7"[..],
        b"PK\x03\x04",
        b"\x89PNG\r\n",
        b"GIF89a",
        b"\xff\xd8\xff\xe0",
    ] {
        let blocked = guard_magic(magic, "fixture").is_err();
        check!(
            format!(
                "guard blocks {}",
                py_bytes_repr(&magic.get(..4).unwrap_or(&[]))
            ),
            blocked,
            ""
        );
    }
    check!(
        "guard allows text",
        guard_magic(b"# heading\n", "ok").is_ok(),
        ""
    );
    let tmp_dir = repo
        .join("script")
        .join(format!("_tuhs_crawl_selftest_{}", std::process::id()));
    let _ = fs::create_dir_all(&tmp_dir);
    let bad_path = tmp_dir.join("guard_test.html");
    let blocked = write_text_guard(&bad_path, "<html></html>").is_err();
    check!("ext guard blocks .html", blocked, "");
    let _ = fs::remove_file(&bad_path);
    let good_path = tmp_dir.join("guard_test.md");
    if let Ok(n) = write_text_guard(&good_path, "# 标题\r\n正文 \u{feff}。\r\n") {
        let data = fs::read(&good_path).unwrap_or_default();
        check!(
            "write guard LF/no BOM",
            !data.contains(&b'\r') && !data.starts_with(&[0xef, 0xbb, 0xbf]),
            ""
        );
        check!("write guard bytes", n == data.len(), "");
    } else {
        check!("write guard LF/no BOM", false, "");
        check!("write guard bytes", false, "");
    }
    let _ = fs::remove_file(&good_path);

    say!("[selftest] 块解析");
    let blocks = parse_markdown_blocks(MD_FIXTURE);
    let types: Vec<String> = blocks.iter().map(|b| b.block_type.clone()).collect();
    let cnt = |t: &str| types.iter().filter(|x| *x == t).count();
    check!("block heading", cnt("heading") == 2, format!("{types:?}"));
    check!(
        "block paragraph",
        cnt("paragraph") == 1,
        format!("{types:?}")
    );
    check!("block list", cnt("list_item") == 2, format!("{types:?}"));
    check!("block code", cnt("code_block") == 1, format!("{types:?}"));
    check!("block table", cnt("table_row") == 2, format!("{types:?}"));
    check!("block quote", cnt("quote") == 1, format!("{types:?}"));
    check!(
        "block page break",
        cnt("page_break") == 1,
        format!("{types:?}")
    );
    check!(
        "block image",
        cnt("image_placeholder") == 1,
        format!("{types:?}")
    );
    let child = blocks
        .iter()
        .find(|b| b.block_type == "heading" && b.block_content == "Child")
        .cloned();
    check!(
        "heading_path",
        child.as_ref().map(|c| c.heading_path.clone()) == Some("Top > Child".into()),
        child.map_or_default(|c| c.heading_path)
    );
    check!(
        "page marker",
        blocks
            .iter()
            .find(|b| b.block_type == "page_break")
            .and_then(|b| b.block_page)
            == Some(2),
        ""
    );
    check!("block offsets", blocks.iter().all(|b| b.end >= b.start), "");

    say!("[selftest] 页面集合口径工具");
    let nss: Vec<String> = ["publications", "publications:manuals"]
        .iter()
        .map(ToString::to_string)
        .collect();
    check!(
        "namespace longest prefix",
        namespace_of("publications:manuals:cb", &nss) == "publications:manuals",
        ""
    );
    let all_ns: Vec<String> = NAMESPACES.iter().map(ToString::to_string).collect();
    check!(
        "namespace top",
        namespace_of("start", &all_ns) == "(top)",
        ""
    );
    check!(
        "wiki path",
        wiki_rel_paths("people:dennis_ritchie", "people").0
            == "raw/wiki/people/dennis_ritchie.wikitext",
        ""
    );
    check!(
        "external key",
        external_page_key("https://example.org/x").starts_with("ext:"),
        ""
    );
    check!(
        "external path",
        external_rel_path("https://example.org/a/b").starts_with("raw/external/example.org/"),
        ""
    );
    check!(
        "sanitize",
        sanitize_component("a<b>c:d|e?f*g\"h", 80) == "a_b_c_d_e_f_g_h",
        ""
    );
    check!(
        "canonicalize fragment",
        canonicalize_url("https://x.org/a#b", "https://x.org/") == "https://x.org/a",
        ""
    );
    check!(
        "canonicalize punctuation",
        canonicalize_url("https://x.org/a.", "https://x.org/") == "https://x.org/a",
        ""
    );

    let _ = fs::remove_dir(&tmp_dir);
    say!("[selftest] 共 {checks} 项，失败 {} 项", failures.len());
    if !failures.is_empty() {
        for name in &failures {
            say!("  - {name}");
        }
        return 1;
    }
    0
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    if args.iter().any(|a| a == "--selftest") {
        return Ok(ExitCode::from(
            u8::try_from(cmd_selftest(root)).unwrap_or_default(),
        ));
    }
    say!("tuhs-wiki-crawl：完整抓取面移植进行中（当前提供 --selftest）");
    Ok(ExitCode::from(2))
}

// ── 抓取常量 ────────────────────────────────────────────────────────────

const MIN_HOST_INTERVAL: f64 = 1.5;
const HTTP_TIMEOUT: u64 = 30;
const RETRY_DELAYS: [u64; 3] = [2, 4, 8];
const DNS_TIMEOUT: f64 = 5.0;
const MAX_REDIRECTS: usize = 5;

#[derive(Debug)]
struct SsrfBlocked(String);

impl std::fmt::Display for SsrfBlocked {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}", self.0)
    }
}

struct Target {
    host: String,
    port: u16,
}

fn parse_target(url: &str) -> std::result::Result<Target, SsrfBlocked> {
    let (rest, scheme) = match url.split_once("://") {
        Some((s, r)) => (r, s.to_lowercase()),
        None => return Err(SsrfBlocked("malformed_url:no scheme".into())),
    };
    if scheme != "http" && scheme != "https" {
        return Err(SsrfBlocked("scheme_not_allowed".into()));
    }
    let authority_end = rest.find(['/', '?', '#']).unwrap_or(rest.len());
    let authority = rest.get(..authority_end).unwrap_or("");
    let (userinfo, hostport) = match authority.rsplit_once('@') {
        Some((u, h)) => (Some(u), h),
        None => (None, authority),
    };
    if let Some(ui) = userinfo
        && !ui.is_empty()
    {
        return Err(SsrfBlocked("credentials_in_url".into()));
    }
    let (host, port_str) = if hostport.starts_with('[') {
        match hostport.find(']') {
            Some(end) => {
                let host = hostport.get(1..end).unwrap_or("");
                let after = hostport.get(end.saturating_add(1usize)..).unwrap_or("");
                let port = after.strip_prefix(':').map(ToString::to_string);
                (host.to_string(), port)
            }
            None => return Err(SsrfBlocked("malformed_url:Invalid IPv6 URL".into())),
        }
    } else {
        match hostport.rsplit_once(':') {
            Some((h, p)) => (h.to_string(), Some(p.to_string())),
            None => (hostport.to_string(), None),
        }
    };
    if host.is_empty() {
        return Err(SsrfBlocked("empty_host".into()));
    }
    let port: u16 = match port_str.as_deref() {
        None | Some("") => {
            if scheme == "https" {
                443
            } else {
                80
            }
        }
        Some(p) => match p.parse::<u16>() {
            Ok(v) => v,
            Err(_) => return Err(SsrfBlocked("invalid_port".into())),
        },
    };
    Ok(Target { host, port })
}

/// IPv4 是否全局地址（IANA 特殊用途段之外）。
fn is_global_v4(a: Ipv4Addr) -> bool {
    let o = a.octets();
    let in_net = |net: [u8; 4], prefix: u32| -> bool {
        let ip = u32::from(a);
        let n = u32::from(Ipv4Addr::from(net));
        let mask = if prefix == 0 {
            0
        } else {
            u32::MAX << (32usize.saturating_sub(usize::try_from(prefix).unwrap_or(usize::MAX)))
        };
        ip & mask == n & mask
    };
    !(in_net([0, 0, 0, 0], 8)
        || in_net([10, 0, 0, 0], 8)
        || in_net([100, 64, 0, 0], 10)
        || in_net([127, 0, 0, 0], 8)
        || in_net([169, 254, 0, 0], 16)
        || in_net([172, 16, 0, 0], 12)
        || in_net([192, 0, 0, 0], 24)
        || in_net([192, 0, 2, 0], 24)
        || in_net([192, 168, 0, 0], 16)
        || in_net([198, 18, 0, 0], 15)
        || in_net([198, 51, 100, 0], 24)
        || in_net([203, 0, 113, 0], 24)
        || in_net([224, 0, 0, 0], 4)
        || o[0] >= 240)
}

/// IPv6 是否全局地址（对齐 ipaddress 的 _`private_networks` 口径）。
fn is_global_v6(a: Ipv6Addr) -> bool {
    let seg = a.segments();
    let in_prefix = |net: [u16; 8], prefix: u32| -> bool {
        let ip = u128::from(a);
        let n = u128::from(Ipv6Addr::from(net));
        let mask = if prefix == 0 {
            0
        } else {
            u128::MAX << (128usize.saturating_sub(usize::try_from(prefix).unwrap_or(usize::MAX)))
        };
        ip & mask == n & mask
    };
    if a.is_loopback() || a.is_unspecified() || a.is_multicast() {
        return false;
    }
    if in_prefix([0x100, 0, 0, 0, 0, 0, 0, 0], 64) // 100::/64 黑洞
        || in_prefix([0xfc00, 0, 0, 0, 0, 0, 0, 0], 7) // ULA
        || in_prefix([0xfe80, 0, 0, 0, 0, 0, 0, 0], 10) // 链路本地
        || in_prefix([0x2001, 0xdb8, 0, 0, 0, 0, 0, 0], 32) // 文档
        || in_prefix([0x2001, 0x10, 0, 0, 0, 0, 0, 0], 28)
        || in_prefix([0x2001, 0, 0, 0, 0, 0, 0, 0], 23) // 含 2001::/32 等
        || (seg[0] == 0 && seg[1] == 0 && seg[2] == 0 && seg[3] == 0 && seg[4] == 0xffff)
    // ::ffff:0:0/96
    {
        return false;
    }
    true
}

fn is_global(ip: IpAddr) -> bool {
    match ip {
        IpAddr::V4(a) => is_global_v4(a),
        IpAddr::V6(a) => is_global_v6(a),
    }
}

fn embedded_ipv4(a: Ipv6Addr) -> Option<Ipv4Addr> {
    let seg = a.segments();
    let val = u128::from(a);
    // 64:ff9b::/96 与 64:ff9b:1::/48 取低 32 位；2002::/16 取第 2、3 段。
    let nat64_known = seg[0] == 0x64 && seg[1] == 0xff9b && seg[2..6].iter().all(|x| *x == 0);
    let nat64_local = seg[0] == 0x64 && seg[1] == 0xff9b && seg[2] == 1;
    if nat64_known || nat64_local {
        return Some(Ipv4Addr::from(
            u32::try_from(val & 0xFFFF_FFFF).unwrap_or_default(),
        ));
    }
    if seg[0] == 0x2002 {
        let v4 = (u32::from(seg[1]) << 16) | u32::from(seg[2]);
        return Some(Ipv4Addr::from(v4));
    }
    None
}

fn parse_ip_literal(host: &str) -> Option<IpAddr> {
    host.parse::<IpAddr>().ok().or_else(|| {
        // 去除 IPv6 zone id
        host.split('%')
            .next()
            .and_then(|h| h.parse::<IpAddr>().ok())
    })
}

fn resolve_global(
    host: &str,
    port: u16,
    timeout: f64,
) -> std::result::Result<Vec<String>, SsrfBlocked> {
    // 字面量地址直接判，不经 DNS。
    if let Some(ip) = parse_ip_literal(host) {
        if !is_global(ip) {
            return Err(SsrfBlocked(format!("non_global_address:{ip}")));
        }
        if let IpAddr::V6(v6) = ip
            && let Some(emb) = embedded_ipv4(v6)
            && !is_global_v4(emb)
        {
            return Err(SsrfBlocked(format!("non_global_embedded:{emb}")));
        }
        return Ok(vec![ip.to_string()]);
    }
    let (tx, rxch) = std::sync::mpsc::channel();
    let host_owned = host.to_string();
    std::thread::spawn(move || {
        let res = (host_owned.as_str(), port)
            .to_socket_addrs()
            .map(Iterator::collect::<Vec<SocketAddr>>)
            .map_err(|e| e.to_string());
        let _ = tx.send(res);
    });
    let infos = match rxch.recv_timeout(Duration::from_secs_f64(timeout)) {
        Ok(Ok(v)) => v,
        Ok(Err(e)) => return Err(SsrfBlocked(format!("dns_error:{e}"))),
        Err(_) => return Err(SsrfBlocked("dns_timeout".into())),
    };
    let mut addresses: Vec<String> = Vec::new();
    for info in infos {
        let ip = info.ip();
        if !is_global(ip) {
            return Err(SsrfBlocked(format!("non_global_address:{ip}")));
        }
        if let IpAddr::V6(v6) = ip
            && let Some(emb) = embedded_ipv4(v6)
            && !is_global_v4(emb)
        {
            return Err(SsrfBlocked(format!("non_global_embedded:{emb}")));
        }
        if !addresses.contains(&ip.to_string()) {
            addresses.push(ip.to_string());
        }
    }
    if addresses.is_empty() {
        return Err(SsrfBlocked("dns_no_address".into()));
    }
    Ok(addresses)
}

fn ssrf_rejection(url: &str, timeout: f64) -> Option<String> {
    match parse_target(url) {
        Ok(t) => match resolve_global(&t.host, t.port, timeout) {
            Ok(_) => None,
            Err(e) => Some(e.0),
        },
        Err(e) => Some(e.0),
    }
}

// ── 抓取日志与 HTTP 客户端（curl 承载，逐跳 SSRF 校验）──────────────────

#[derive(Clone)]
struct LogRow {
    run_id: String,
    url: String,
    url_kind: String,
    attempt: i64,
    http_status: Option<i64>,
    nbytes: Option<i64>,
    error_type: Option<String>,
    error_detail: Option<String>,
    started_at: String,
    finished_at: String,
    duration_ms: i64,
}

struct CrawlLog {
    run_id: String,
    rows: Vec<LogRow>,
    flush_size: usize,
}

impl CrawlLog {
    fn new(run_id: &str) -> Self {
        CrawlLog {
            run_id: run_id.to_string(),
            rows: Vec::new(),
            flush_size: 120,
        }
    }

    #[expect(
        clippy::too_many_arguments,
        reason = "URL 抓取参数集，拆分反而增加调用复杂度"
    )]
    fn add(
        &mut self,
        url: &str,
        url_kind: &str,
        attempt: i64,
        http_status: Option<i64>,
        nbytes: Option<i64>,
        error_type: Option<&str>,
        error_detail: Option<&str>,
        started_at: &str,
        finished_at: &str,
        duration_ms: i64,
    ) {
        self.rows.push(LogRow {
            run_id: self.run_id.clone(),
            url: url.to_string(),
            url_kind: url_kind.to_string(),
            attempt,
            http_status,
            nbytes,
            error_type: error_type.map(ToString::to_string),
            error_detail: error_detail
                .map(|s| {
                    let t: String = s.chars().take(500).collect();
                    if t.is_empty() { String::new() } else { t }
                })
                .filter(|s| !s.is_empty()),
            started_at: started_at.to_string(),
            finished_at: finished_at.to_string(),
            duration_ms,
        });
    }

    fn summary(&self) -> BTreeMap<String, usize> {
        let mut out: BTreeMap<String, usize> = BTreeMap::new();
        for r in &self.rows {
            *out.entry(r.url_kind.clone()).or_insert(0) =
                (*out.entry(r.url_kind.clone()).or_insert(0)).saturating_add(1usize);
        }
        out
    }
}

#[derive(Clone)]
struct HttpResp {
    status: u16,
    headers: BTreeMap<String, String>,
    body: Vec<u8>,
}

impl HttpResp {
    fn header(&self, name: &str) -> Option<String> {
        self.headers.get(&name.to_lowercase()).cloned()
    }
}

struct HttpClient {
    log: CrawlLog,
    last_host: HashMap<String, Instant>,
    requests: usize,
    failures: usize,
}

const HTTP_USER_AGENT: &str = "librebsd-tuhs-wiki-crawl/1.0 (+https://wiki.tuhs.org; academic corpus collection for a BSD history project; contact: ykla)";

impl HttpClient {
    fn new(log: CrawlLog) -> Self {
        HttpClient {
            log,
            last_host: HashMap::new(),
            requests: 0,
            failures: 0,
        }
    }

    fn throttle(&mut self, host: &str) {
        if let Some(last) = self.last_host.get(host).copied() {
            let wait = MIN_HOST_INTERVAL - last.elapsed().as_secs_f64();
            if wait > 0.0 {
                std::thread::sleep(Duration::from_secs_f64(wait));
            }
        }
        self.last_host.insert(host.to_string(), Instant::now());
    }

    /// 请求入口：逐跳校验 SSRF 防线，手工跟随重定向（每跳重新校验）。
    fn request(
        &mut self,
        url: &str,
        url_kind: &str,
        attempts: usize,
    ) -> (Option<HttpResp>, Option<String>, Option<HttpResp>) {
        let mut hop = url.to_string();
        for _ in 0..=MAX_REDIRECTS {
            if let Some(reason) = ssrf_rejection(&hop, DNS_TIMEOUT) {
                let stamp = now_iso();
                self.failures = (self.failures).saturating_add(1);
                self.log.add(
                    &hop,
                    url_kind,
                    0,
                    None,
                    None,
                    Some("ssrf_blocked"),
                    Some(&reason),
                    &stamp,
                    &stamp,
                    0,
                );
                return (None, Some(format!("ssrf_blocked:{reason}")), None);
            }
            let (resp, err, retry_resp) = self.request_once(&hop, url_kind, attempts);
            let Some(resp) = resp else {
                return (None, err, retry_resp);
            };
            let location = resp.header("Location");
            if [301u16, 302, 303, 307, 308].contains(&resp.status)
                && let Some(loc) = location
            {
                hop = urljoin(&hop, &loc);
                continue;
            }
            return (Some(resp), None, None);
        }
        (None, Some("redirect_limit".into()), None)
    }

    fn request_once(
        &mut self,
        url: &str,
        url_kind: &str,
        attempts: usize,
    ) -> (Option<HttpResp>, Option<String>, Option<HttpResp>) {
        let host = url_host(url).to_lowercase();
        let mut last_error: Option<String> = None;
        for attempt in 1..=attempts {
            self.throttle(&host);
            let started_at = now_iso();
            let t0 = Instant::now();
            match self.curl_get(url, None) {
                Ok(resp) => {
                    self.requests = (self.requests).saturating_add(1);
                    let nbytes = i64::try_from(resp.body.len()).unwrap_or_default();
                    let duration = i64::try_from(t0.elapsed().as_millis()).unwrap_or_default();
                    let status = resp.status;
                    let retry_after = resp.header("Retry-After");
                    self.log.add(
                        url,
                        url_kind,
                        i64::try_from(attempt).unwrap_or_default(),
                        Some(i64::from(status)),
                        Some(nbytes),
                        None,
                        None,
                        &started_at,
                        &now_iso(),
                        duration,
                    );
                    if status == 429 || status == 503 {
                        let mut wait = RETRY_DELAYS
                            .get(
                                attempt
                                    .saturating_sub(1)
                                    .min((RETRY_DELAYS.len()).saturating_sub(1)),
                            )
                            .copied()
                            .unwrap_or_default();
                        if let Some(ra) = retry_after.and_then(|x| x.parse::<u64>().ok()) {
                            wait = wait.max(ra);
                        }
                        last_error = Some(format!("http_{status}"));
                        if attempt < attempts {
                            std::thread::sleep(Duration::from_secs(wait.min(60)));
                            continue;
                        }
                        return (None, Some(format!("http_{status}")), Some(resp));
                    }
                    return (Some(resp), None, None);
                }
                Err(exc) => {
                    let duration = i64::try_from(t0.elapsed().as_millis()).unwrap_or_default();
                    self.failures = (self.failures).saturating_add(1);
                    self.log.add(
                        url,
                        url_kind,
                        i64::try_from(attempt).unwrap_or_default(),
                        None,
                        None,
                        Some(&exc),
                        Some(&exc),
                        &started_at,
                        &now_iso(),
                        duration,
                    );
                    last_error = Some(exc);
                    if attempt < attempts {
                        std::thread::sleep(Duration::from_secs(
                            RETRY_DELAYS
                                .get((attempt).saturating_sub(1))
                                .copied()
                                .unwrap_or_default(),
                        ));
                    }
                }
            }
        }
        (
            None,
            Some(last_error.unwrap_or_else(|| "unknown_error".into())),
            None,
        )
    }

    /// 单次 GET：钉定已校验 IP，禁环境代理，不自动重定向。
    fn curl_get(&mut self, url: &str, extra: Option<&[&str]>) -> Result<HttpResp, String> {
        let target = parse_target(url).map_err(|e| e.0)?;
        let addresses = resolve_global(&target.host, target.port, DNS_TIMEOUT).map_err(|e| e.0)?;
        let mut last: Option<String> = None;
        for addr in &addresses {
            let stamp = format!(
                "{}_{}",
                std::process::id(),
                chrono::Local::now().timestamp_nanos_opt().unwrap_or(0)
            );
            let hdr = std::env::temp_dir().join(format!(".tuhs_h_{stamp}"));
            let body = std::env::temp_dir().join(format!(".tuhs_b_{stamp}"));
            // O_EXCL 原子占位：curl 只会写入我们刚创建的普通文件，不跟随预置符号链接。
            let prep = (|| -> std::io::Result<()> {
                fs::OpenOptions::new()
                    .write(true)
                    .create_new(true)
                    .open(&hdr)?;
                fs::OpenOptions::new()
                    .write(true)
                    .create_new(true)
                    .open(&body)?;
                Ok(())
            })();
            if let Err(e) = prep {
                let _ = fs::remove_file(&hdr);
                let _ = fs::remove_file(&body);
                last = Some(format!("临时文件创建失败：{e}"));
                continue;
            }
            let mut cmd = Command::new("curl");
            cmd.arg("-s").arg("-S")
                .arg("--noproxy").arg("*")
                .arg("--proto").arg("=http,https")
                .arg("--max-redirs").arg("0")
                .arg("--max-time").arg(HTTP_TIMEOUT.to_string())
                .arg("-D").arg(&hdr)
                .arg("-o").arg(&body)
                .arg("--resolve").arg(format!("{}:{}:{}", target.host, target.port, addr))
                .arg("-A").arg(HTTP_USER_AGENT)
                .arg("-H").arg("Accept: text/html,application/xhtml+xml,text/plain,application/pdf;q=0.9,*/*;q=0.8");
            if let Some(ex) = extra {
                for x in ex {
                    cmd.arg(x);
                }
            }
            cmd.arg(url);
            let out = cmd.output().map_err(|e| format!("curl 不可用：{e}"))?;
            let (status, headers) = read_curl_headers(&hdr);
            let data = fs::read(&body).unwrap_or_default();
            let _ = fs::remove_file(&hdr);
            let _ = fs::remove_file(&body);
            if !out.status.success() {
                last = Some(String::from_utf8_lossy(&out.stderr).trim().to_string());
                continue;
            }
            return Ok(HttpResp {
                status: status.unwrap_or(0),
                headers,
                body: data,
            });
        }
        Err(last.unwrap_or_else(|| "no_address_succeeded".into()))
    }

    fn get_bytes(
        &mut self,
        url: &str,
        url_kind: &str,
    ) -> (Option<Vec<u8>>, Option<String>, Option<HttpResp>) {
        let (resp, err, _) =
            self.request(url, url_kind, (1usize).saturating_add(RETRY_DELAYS.len()));
        match resp {
            None => (None, err, None),
            Some(r) => (Some(r.body.clone()), None, Some(r)),
        }
    }

    fn head(&mut self, url: &str, url_kind: &str) -> (Option<i64>, Option<String>) {
        if let Some(reason) = ssrf_rejection(url, DNS_TIMEOUT) {
            let stamp = now_iso();
            self.log.add(
                url,
                url_kind,
                0,
                None,
                None,
                Some("ssrf_blocked"),
                Some(&reason),
                &stamp,
                &stamp,
                0,
            );
            return (None, None);
        }
        let host = url_host(url).to_lowercase();
        self.throttle(&host);
        let started_at = now_iso();
        let t0 = Instant::now();
        match self.curl_get(url, Some(&["-I"])) {
            Ok(resp) => {
                let duration = i64::try_from(t0.elapsed().as_millis()).unwrap_or_default();
                self.log.add(
                    url,
                    url_kind,
                    1,
                    Some(i64::from(resp.status)),
                    None,
                    None,
                    None,
                    &started_at,
                    &now_iso(),
                    duration,
                );
                let length = resp
                    .header("Content-Length")
                    .and_then(|x| x.parse::<i64>().ok());
                (length, resp.header("Content-Type"))
            }
            Err(exc) => {
                let duration = i64::try_from(t0.elapsed().as_millis()).unwrap_or_default();
                self.log.add(
                    url,
                    url_kind,
                    1,
                    None,
                    None,
                    Some(&exc),
                    Some(&exc),
                    &started_at,
                    &now_iso(),
                    duration,
                );
                (None, None)
            }
        }
    }
}

fn read_curl_headers(path: &Path) -> (Option<u16>, BTreeMap<String, String>) {
    let text = fs::read_to_string(path).unwrap_or_default();
    let mut status: Option<u16> = None;
    let mut headers: BTreeMap<String, String> = BTreeMap::new();
    for line in text.lines() {
        if let Some(rest) = line.strip_prefix("HTTP/") {
            status = rest.split_whitespace().nth(1).and_then(|x| x.parse().ok());
            headers.clear();
        } else if let Some((k, v)) = line.split_once(':') {
            headers.insert(k.trim().to_lowercase(), v.trim().to_string());
        }
    }
    (status, headers)
}

// ── 数据库工具（duckdb CLI）────────────────────────────────────────────

fn qident(name: &str) -> String {
    format!("\"{}\"", name.replace('"', "\"\""))
}

#[derive(Clone)]
enum DbVal {
    Null,
    Int(i64),
    Real(f64),
    Text(String),
    Bool(bool),
}

impl From<&str> for DbVal {
    fn from(s: &str) -> Self {
        DbVal::Text(s.to_string())
    }
}
impl From<String> for DbVal {
    fn from(s: String) -> Self {
        DbVal::Text(s)
    }
}
impl From<i64> for DbVal {
    fn from(n: i64) -> Self {
        DbVal::Int(n)
    }
}
impl From<Option<String>> for DbVal {
    fn from(o: Option<String>) -> Self {
        o.map_or(DbVal::Null, DbVal::Text)
    }
}
impl From<Option<i64>> for DbVal {
    fn from(o: Option<i64>) -> Self {
        o.map_or(DbVal::Null, DbVal::Int)
    }
}

fn sql_val(v: &DbVal) -> String {
    match v {
        DbVal::Null => "NULL".into(),
        DbVal::Int(n) => n.to_string(),
        DbVal::Real(f) => format!("{f}"),
        DbVal::Text(s) => format!("'{}'", s.replace('\'', "''")),
        DbVal::Bool(b) => (if *b { "TRUE" } else { "FALSE" }).into(),
    }
}

#[derive(Clone)]
struct Db {
    path: PathBuf,
}

impl Db {
    fn exec(&self, sql: &str) -> Result<(), String> {
        let out = Command::new(crate::duck::cli_exe())
            .arg("-c")
            .arg(sql)
            .arg(&self.path)
            .output()
            .map_err(|e| format!("无法执行 duckdb：{e}"))?;
        if !out.status.success() {
            return Err(format!(
                "SQL 失败：{}",
                String::from_utf8_lossy(&out.stderr).trim()
            ));
        }
        Ok(())
    }

    fn query(&self, sql: &str) -> Result<Vec<Value>, String> {
        let out = Command::new(crate::duck::cli_exe())
            .arg("-readonly")
            .arg("-json")
            .arg("-c")
            .arg(sql)
            .arg(&self.path)
            .output()
            .map_err(|e| format!("无法执行 duckdb：{e}"))?;
        if !out.status.success() {
            return Err(format!(
                "SQL 失败：{}",
                String::from_utf8_lossy(&out.stderr).trim()
            ));
        }
        let t = String::from_utf8_lossy(&out.stdout).trim().to_string();
        if t.is_empty() {
            return Ok(Vec::new());
        }
        match serde_json::from_str::<Value>(&t) {
            Ok(Value::Array(a)) => Ok(a),
            Ok(other) => Err(format!("期望 JSON 数组，实得：{other}")),
            Err(e) => Err(format!("JSON 解析失败：{e}")),
        }
    }
}

struct IdSeq {
    cache: HashMap<String, i64>,
}

impl IdSeq {
    fn new() -> Self {
        IdSeq {
            cache: HashMap::new(),
        }
    }

    fn next(&mut self, db: &Db, table: &str) -> Result<i64, String> {
        if !self.cache.contains_key(table) {
            let rows = db.query(&format!(
                "SELECT COALESCE(MAX(id), 0) AS m FROM {}",
                qident(table)
            ))?;
            let value = rows
                .first()
                .and_then(|r| r.get("m"))
                .and_then(Value::as_i64)
                .unwrap_or(0);
            self.cache.insert(table.to_string(), value);
        }
        let e = self.cache.get_mut(table).unwrap();
        *e = (*e).saturating_add(1);
        Ok(*e)
    }
}

/// 先查后写：返回（id，是否新增）。
fn upsert(
    db: &Db,
    table: &str,
    key_cols: &[&str],
    row: &[(&str, DbVal)],
    id_col: Option<&str>,
    seq: Option<&mut IdSeq>,
) -> Result<(Option<i64>, bool), String> {
    let where_sql = key_cols
        .iter()
        .map(|k| format!("{} = {}", qident(k), sql_val(row_value(row, k))))
        .collect::<Vec<_>>()
        .join(" AND ");
    let existing = if let Some(idc) = id_col {
        db.query(&format!(
            "SELECT {} FROM {} WHERE {}",
            qident(idc),
            qident(table),
            where_sql
        ))?
    } else {
        db.query(&format!(
            "SELECT 1 FROM {} WHERE {}",
            qident(table),
            where_sql
        ))?
    };
    if let Some(first) = existing.first() {
        let set_cols: Vec<&str> = row
            .iter()
            .map(|(c, _)| *c)
            .filter(|c| !key_cols.contains(c) && Some(*c) != id_col)
            .collect();
        if !set_cols.is_empty() {
            let assignments = set_cols
                .iter()
                .map(|c| format!("{} = {}", qident(c), sql_val(row_value(row, c))))
                .collect::<Vec<_>>()
                .join(", ");
            db.exec(&format!(
                "UPDATE {} SET {} WHERE {}",
                qident(table),
                assignments,
                where_sql
            ))?;
        }
        let id = if id_col.is_some() {
            first
                .as_object()
                .and_then(|m| m.values().next())
                .and_then(Value::as_i64)
        } else {
            None
        };
        return Ok((id, false));
    }
    let mut data: Vec<(String, DbVal)> = Vec::new();
    if let Some(idc) = id_col {
        if let Some(s) = seq {
            data.push((idc.to_string(), DbVal::Int(s.next(db, table)?)))
        } else {
            let mut s = IdSeq::new();
            data.push((idc.to_string(), DbVal::Int(s.next(db, table)?)));
        }
    }
    for (k, v) in row {
        data.push((k.to_string(), v.clone()));
    }
    let cols = data
        .iter()
        .map(|(k, _)| qident(k))
        .collect::<Vec<_>>()
        .join(", ");
    let vals = data
        .iter()
        .map(|(_, v)| sql_val(v))
        .collect::<Vec<_>>()
        .join(", ");
    db.exec(&format!(
        "INSERT INTO {} ({}) SELECT {} WHERE NOT EXISTS (SELECT 1 FROM {} WHERE {})",
        qident(table),
        cols,
        vals,
        qident(table),
        where_sql
    ))?;
    let id = if let Some(idc) = id_col {
        data.iter()
            .find(|(k, _)| k == idc)
            .and_then(|(_, v)| match v {
                DbVal::Int(n) => Some(*n),
                _ => None,
            })
    } else {
        None
    };
    Ok((id, true))
}

fn row_value<'a>(row: &'a [(&str, DbVal)], key: &str) -> &'a DbVal {
    row.iter()
        .find(|(k, _)| *k == key)
        .map_or(&DbVal::Null, |(_, v)| v)
}

fn now_iso() -> String {
    chrono::Local::now().to_rfc3339_opts(chrono::SecondsFormat::Secs, false)
}
