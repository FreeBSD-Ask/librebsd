//! `dbtool audit-memory` —— 记忆库轮替机检（ADR-0033；替代临时 bash 机检件）。
//!
//! 判据（A—L，与记忆库轮替总录卡“现行口径”一致）：
//! A 索引↔磁盘双向差集；B `name`＝文件名；C frontmatter 合规（`metadata`、合法 `type`、
//!   description 折行）；D description 超长（默认 120 字符，WARN）；E `[[wiki]]` 死链
//!   （反引号内与围栏代码块内不算链接；归档层按名可查；未指定归档层按 INFO 提示）；
//! F 直角引号 U+300C—U+300F（FAIL）；G CRLF（FAIL）；H BOM（FAIL）；I U+FFFD（INFO）；
//!   J 热卡清单（INFO，默认 48 小时）；K 索引预算（200 行／25 KiB，WARN；预算口径参照
//!   Claude Code 官方 memory 文档，超出部分下次载入即丢）；L `retired` 标记越界
//!   （只应出现在 `[Memory History]` 区，FAIL）。
//!
//! 用法：`dbtool audit-memory --dir <记忆库目录> [--archive <归档目录>] [--hot-hours N]
//!   [--max-desc N] [--json] [--selftest] [--list]`。
//! 退出码：0＝无 FAIL；1＝有 FAIL；2＝用法错误。只读工具（ADR-0033 §12）。

use anyhow::Result;
use serde_json::{Value, json};
use std::collections::BTreeSet;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::time::{Duration, SystemTime};

const HELP: &str = "usage: dbtool audit-memory [--dir DIR] [--archive DIR] [--hot-hours N]
                             [--max-desc N] [--json] [--selftest] [--list]

记忆库轮替机检（ADR-0033）

options:
  --dir DIR        记忆库目录（含 MEMORY.md 与各卡 .md；缺省自动探测
                   <主目录>/.zcode/cli/memories/projects/*/memory，命中唯一者）
  --archive DIR    归档层目录；缺省取记忆库同级 memory-archived-*；不判归档命中
  --hot-hours N    热卡小时数（默认 48）
  --max-desc N     description 超长按 WARN（默认 120）
  --json           机器可读输出
  --selftest       正负夹具自检
  --list           列出记忆库内的卡文件
  -h, --help       显示本条帮助";

/// 索引载入预算参照 Claude Code 官方 memory 文档：MEMORY.md 只载入前 200 行或 25 KiB，
/// 超出部分下次载入即丢（2026-12-19 联网取证）。
const MAX_INDEX_LINES: usize = 200;
const MAX_INDEX_BYTES: usize = 25 * 1024;

const DEFAULT_HOT_HOURS: u64 = 48;
const DEFAULT_MAX_DESC: usize = 120;

#[derive(Clone)]
struct Finding {
    level: &'static str,
    path: String,
    msg: String,
}

impl Finding {
    fn new(level: &'static str, path: &str, msg: impl Into<String>) -> Self {
        Finding {
            level,
            path: path.to_string(),
            msg: msg.into(),
        }
    }
}

/// 剥掉围栏代码块（``` 成对）与行内代码（反引号成对，长度相同）；逐行处理，保留换行。
fn strip_code(text: &str) -> String {
    let mut out = String::with_capacity(text.len());
    let mut in_fence = false;
    for line in text.split_inclusive('\n') {
        if line.trim_start().starts_with("```") {
            in_fence = !in_fence;
            out.push('\n');
            continue;
        }
        if in_fence {
            out.push('\n');
            continue;
        }
        let b = line.as_bytes();
        let mut i = 0usize;
        let mut buf: Vec<u8> = Vec::with_capacity(b.len());
        while i < b.len() {
            if b[i] == b'`' {
                let mut k = 1usize;
                while i + k < b.len() && b[i + k] == b'`' {
                    k += 1;
                }
                if let Some(rel) = line[i + k..].find('`') {
                    let close = i + k + rel;
                    let mut close_k = 1usize;
                    while close + close_k < b.len() && b[close + close_k] == b'`' {
                        close_k += 1;
                    }
                    if close_k == k {
                        i = close + close_k;
                        buf.extend(std::iter::repeat_n(b' ', k));
                        continue;
                    }
                }
                buf.extend_from_slice(&b[i..(i + k).min(b.len())]);
                i += k;
                continue;
            }
            buf.push(b[i]);
            i += 1;
        }
        out.push_str(&String::from_utf8_lossy(&buf));
    }
    out
}

/// 从正文抽取 `[[target]]`（调用方须先剥代码；此处不再去码，便于测试）。
fn wiki_links(text: &str) -> Vec<String> {
    let mut out = Vec::new();
    let b = text.as_bytes();
    let n = b.len();
    let mut i = 0usize;
    while i + 3 < n {
        if b[i] == b'[' && b[i + 1] == b'[' {
            let start = i + 2;
            let mut j = start;
            while j < n
                && (b[j].is_ascii_alphanumeric() || b[j] == b'.' || b[j] == b'_' || b[j] == b'-')
            {
                j += 1;
            }
            if j > start && j + 1 < n && b[j] == b']' && b[j + 1] == b']' {
                out.push(text[start..j].to_string());
                i = j + 2;
                continue;
            }
        }
        i += 1;
    }
    out
}

/// 索引行中的链接 `(xxx.md)`：取 `](` 之后到 `)` 为止、以 `.md` 结尾且不含空白者。
fn index_links(index_text: &str) -> Vec<String> {
    let mut out = Vec::new();
    let b = index_text.as_bytes();
    let mut i = 0usize;
    while i + 1 < b.len() {
        if b[i] == b']' && b[i + 1] == b'(' {
            let start = i + 2;
            if let Some(rel) = index_text[start..].find(')') {
                let target = &index_text[start..start + rel];
                if target.ends_with(".md") && !target.contains(char::is_whitespace) {
                    out.push(target.to_string());
                }
                i = start + rel + 1;
                continue;
            }
        }
        i += 1;
    }
    out
}

/// 解析 frontmatter 的键值对（第一个 `---` 到第二个 `---` 之间）。
fn frontmatter_kv(text: &str) -> Option<Vec<(String, String)>> {
    let lines: Vec<&str> = text.lines().collect();
    let mut start = None;
    for (i, l) in lines.iter().enumerate() {
        if l.trim() == "---" {
            start = Some(i);
            break;
        }
    }
    let start = start?;
    let mut end = None;
    for (i, l) in lines.iter().enumerate().skip(start + 1) {
        if l.trim() == "---" {
            end = Some(i);
            break;
        }
    }
    let end = end?;
    let mut kv = Vec::new();
    for l in &lines[start + 1..end] {
        if let Some(pos) = l.find(':') {
            let key = l[..pos].trim().to_string();
            let val = l[pos + 1..].trim().to_string();
            if !key.is_empty() {
                kv.push((key, val));
            }
        }
    }
    Some(kv)
}

/// description 折行：description 行之后紧跟两空格缩进的非空行（YAML 续行）。
fn description_fold(text: &str) -> bool {
    let lines: Vec<&str> = text.lines().collect();
    let mut d = None;
    for (i, l) in lines.iter().enumerate() {
        if l.starts_with("description:") {
            d = Some(i);
            break;
        }
    }
    let d = match d {
        Some(v) => v,
        None => return false,
    };
    match lines.get(d + 1) {
        Some(next) => next.starts_with("  ") && !next.trim().is_empty(),
        None => false,
    }
}

fn retired_outside_history(text: &str) -> Vec<usize> {
    let mut out = Vec::new();
    let mut in_history = false;
    for (i, l) in text.lines().enumerate() {
        if l.trim() == "[Memory History]" {
            in_history = true;
        }
        if !in_history && l.starts_with("- [retired]") {
            out.push(i + 1);
        }
    }
    out
}

fn card_files(dir: &Path) -> Vec<PathBuf> {
    let mut out = Vec::new();
    if let Ok(rd) = fs::read_dir(dir) {
        for e in rd.flatten() {
            let p = e.path();
            if !p.is_file() {
                continue;
            }
            if p.extension().and_then(|x| x.to_str()) != Some("md") {
                continue;
            }
            if p.file_name().and_then(|x| x.to_str()) == Some("MEMORY.md") {
                continue;
            }
            out.push(p);
        }
    }
    out.sort();
    out
}

fn file_name_of(p: &Path) -> String {
    p.file_name()
        .and_then(|x| x.to_str())
        .unwrap_or("?")
        .to_string()
}

/// 一张卡的扫描中间态（供两遍扫描：第一遍取 name／stem 全集，第二遍做链接等判据）。
struct CardScan {
    rel: String,
    stem: String,
    text: String,
    kv: Option<Vec<(String, String)>>,
    bytes: Vec<u8>,
}

fn scan_cards(dir: &Path) -> Vec<CardScan> {
    let mut out = Vec::new();
    for c in card_files(dir) {
        let name = file_name_of(&c);
        let bytes = match fs::read(&c) {
            Ok(b) => b,
            Err(_) => continue,
        };
        let text = String::from_utf8_lossy(&bytes).into_owned();
        let kv = frontmatter_kv(&text);
        out.push(CardScan {
            rel: name.clone(),
            stem: name.trim_end_matches(".md").to_string(),
            text,
            kv,
            bytes,
        });
    }
    out
}

fn check(dir: &Path, archive: Option<&Path>, hot_hours: u64, max_desc: usize) -> Vec<Finding> {
    let mut f: Vec<Finding> = Vec::new();
    let cards = scan_cards(dir);
    let index_path = dir.join("MEMORY.md");
    let index_text = fs::read(&index_path)
        .ok()
        .map(|b| String::from_utf8_lossy(&b).into_owned());

    // A 索引↔磁盘双向差集
    let index_set: BTreeSet<String> = match &index_text {
        Some(t) => {
            let mut s = BTreeSet::new();
            for l in index_links(t) {
                s.insert(l);
            }
            s
        }
        None => {
            f.push(Finding::new("FAIL", "MEMORY.md", "索引文件缺失"));
            BTreeSet::new()
        }
    };
    for c in &cards {
        let name = format!("{}.md", c.stem);
        if !index_set.contains(&name) {
            f.push(Finding::new(
                "FAIL",
                &c.rel,
                format!("磁盘有而索引无：{name}"),
            ));
        }
    }
    for l in &index_set {
        let on_disk = cards.iter().any(|c| format!("{}.md", c.stem) == *l);
        if !on_disk {
            f.push(Finding::new(
                "FAIL",
                "MEMORY.md",
                format!("索引有而磁盘无：{l}"),
            ));
        }
    }

    // 第一遍：name 全集（供 E 判据）
    let mut card_names: BTreeSet<String> = BTreeSet::new();
    for c in &cards {
        if let Some(kv) = &c.kv {
            if let Some((_, v)) = kv.iter().find(|(k, _)| k == "name") {
                if !v.is_empty() {
                    card_names.insert(v.clone());
                }
            }
        }
    }

    // 第二遍：逐卡判据
    let now = SystemTime::now();
    let cutoff = now
        .checked_sub(Duration::from_secs(hot_hours.saturating_mul(3600)))
        .unwrap_or(SystemTime::UNIX_EPOCH);
    for c in &cards {
        // H BOM
        if c.bytes.starts_with(&[0xEF, 0xBB, 0xBF]) {
            f.push(Finding::new("FAIL", &c.rel, "BOM：UTF-8 BOM 不应存在"));
        }
        // G CRLF
        let cr = c.bytes.iter().filter(|&&x| x == b'\r').count();
        if cr > 0 {
            f.push(Finding::new(
                "FAIL",
                &c.rel,
                format!("CRLF：{cr} 个 CR 字节"),
            ));
        }
        // B／C 与 description 长度
        let name_of_card =
            c.kv.as_ref()
                .and_then(|kv| kv.iter().find(|(k, _)| k == "name").map(|(_, v)| v.clone()));
        match &c.kv {
            None => f.push(Finding::new("FAIL", &c.rel, "frontmatter 缺失或无定界")),
            Some(kv) => {
                if !kv.iter().any(|(k, _)| k == "metadata") {
                    f.push(Finding::new("FAIL", &c.rel, "frontmatter 无 metadata"));
                }
                let typ = kv
                    .iter()
                    .find(|(k, _)| k == "type")
                    .map(|(_, v)| v.as_str())
                    .unwrap_or("");
                if !matches!(typ, "user" | "feedback" | "project" | "reference") {
                    f.push(Finding::new(
                        "FAIL",
                        &c.rel,
                        format!("frontmatter 的 type 非法：{typ:?}"),
                    ));
                }
                let desc = kv
                    .iter()
                    .find(|(k, _)| k == "description")
                    .map(|(_, v)| v.clone())
                    .unwrap_or_default();
                if desc.is_empty() {
                    f.push(Finding::new("FAIL", &c.rel, "description 为空或缺失"));
                } else if desc.chars().count() > max_desc {
                    f.push(Finding::new(
                        "WARN",
                        &c.rel,
                        format!(
                            "description 超长：{} 字符（上限 {max_desc}）",
                            desc.chars().count()
                        ),
                    ));
                }
                if let Some(name) = &name_of_card {
                    if name != &c.stem {
                        f.push(Finding::new(
                            "FAIL",
                            &c.rel,
                            format!("name 与文件名不一致：{name} ≠ {}", c.stem),
                        ));
                    }
                }
            }
        }
        // C description 折行
        if description_fold(&c.text) {
            f.push(Finding::new(
                "FAIL",
                &c.rel,
                "description 折行（应为单行；生成器按首行统计会漏算）",
            ));
        }
        // F 直角引号
        let glyph_lines: Vec<usize> = c
            .text
            .lines()
            .enumerate()
            .filter(|(_, l)| l.chars().any(|ch| ('\u{300C}'..='\u{300F}').contains(&ch)))
            .map(|(i, _)| i + 1)
            .collect();
        if !glyph_lines.is_empty() {
            f.push(Finding::new(
                "FAIL",
                &c.rel,
                format!(
                    "直角引号 U+300C—U+300F：{} 处（首现行 {}）",
                    glyph_lines.len(),
                    glyph_lines[0]
                ),
            ));
        }
        // I U+FFFD（INFO）
        let fffd = c.text.matches('\u{FFFD}').count();
        if fffd > 0 {
            f.push(Finding::new(
                "INFO",
                &c.rel,
                format!("U+FFFD 编码损坏标记：{fffd} 处（只报告，按红线 5 明示处置）"),
            ));
        }
        // E wiki 死链
        let mut unresolved: Vec<String> = Vec::new();
        for l in wiki_links(&strip_code(&c.text)) {
            if card_names.contains(&l) || c.stem == l {
                continue;
            }
            let ok = match archive {
                Some(a) => a.join(format!("{l}.md")).is_file(),
                None => false,
            };
            if !ok && !unresolved.contains(&l) {
                unresolved.push(l);
            }
        }
        if !unresolved.is_empty() {
            match archive {
                Some(_) => f.push(Finding::new(
                    "FAIL",
                    &c.rel,
                    format!("死链 [[]]：{}（归档层亦无同名档）", unresolved.join("、")),
                )),
                None => f.push(Finding::new(
                    "INFO",
                    &c.rel,
                    format!(
                        "未指定归档层，{} 个 [[]] 目标未解析：{}",
                        unresolved.len(),
                        unresolved[0]
                    ),
                )),
            }
        }
        // L retired 越界
        let bad = retired_outside_history(&c.text);
        if !bad.is_empty() {
            f.push(Finding::new(
                "FAIL",
                &c.rel,
                format!(
                    "[retired] 标记出现在 [Memory History] 区外（行 {}）",
                    bad[0]
                ),
            ));
        }
        // J 热卡（INFO）
        let p = dir.join(&c.rel);
        if let Ok(m) = fs::metadata(&p) {
            if let Ok(mt) = m.modified() {
                if mt >= cutoff {
                    f.push(Finding::new("INFO", &c.rel, "近 48 小时有写入（热卡）"));
                }
            }
        }
    }

    // K 索引预算（WARN）
    if let Some(t) = &index_text {
        let lines = t.lines().count();
        let bytes = t.len();
        if lines > MAX_INDEX_LINES || bytes > MAX_INDEX_BYTES {
            f.push(Finding::new(
                "WARN",
                "MEMORY.md",
                format!(
                    "索引超预算：{lines} 行（上限 {MAX_INDEX_LINES}）／{bytes} B（上限 {MAX_INDEX_BYTES} B）"
                ),
            ));
        }
    }
    f
}

fn print_findings(f: &[Finding], dir: &Path, archive: Option<&Path>) {
    let n_fail = f.iter().filter(|x| x.level == "FAIL").count();
    let n_warn = f.iter().filter(|x| x.level == "WARN").count();
    let n_info = f.iter().filter(|x| x.level == "INFO").count();
    println!("记忆库轮替机检（audit-memory）");
    println!("============================================================");
    println!(
        "目录：{}（{} 张卡；归档层：{}）",
        dir.display(),
        card_files(dir).len(),
        archive
            .map(|a| a.display().to_string())
            .unwrap_or_else(|| "未指定".to_string())
    );
    for x in f {
        println!("[{}] {}：{}", x.level, x.path, x.msg);
    }
    println!(
        "合计 {} 项，FAIL {} 项，WARN {} 项，INFO {} 项",
        f.len(),
        n_fail,
        n_warn,
        n_info
    );
}

fn as_json(f: &[Finding], dir: &Path, archive: Option<&Path>) -> String {
    let arr: Vec<Value> = f
        .iter()
        .map(|x| json!({"level": x.level, "path": x.path, "msg": x.msg}))
        .collect();
    let doc = json!({
        "dir": dir.display().to_string(),
        "archive": archive.map(|a| Value::String(a.display().to_string())).unwrap_or(Value::Null),
        "findings": arr,
        "fail": f.iter().filter(|x| x.level == "FAIL").count(),
        "warn": f.iter().filter(|x| x.level == "WARN").count(),
        "info": f.iter().filter(|x| x.level == "INFO").count(),
    });
    serde_json::to_string_pretty(&doc).unwrap_or_default()
}

/// 自动探测记忆库目录：`<主目录>/.zcode/cli/memories/projects/*/memory`。
///
/// 优先按仓库目录名的 slug 前缀匹配（如 `librebsd` → `librebsd-<hash>`），
/// 唯一命中才返回；前缀无命中时若全库恰有一条含 `MEMORY.md` 的记忆库亦可用；
/// 其余情形应显式传 `--dir`。
fn autodetect_memory_dir(root: &Path) -> Option<PathBuf> {
    let home = std::env::var_os("USERPROFILE")
        .or_else(|| std::env::var_os("HOME"))
        .map(PathBuf::from)?;
    let projects = home
        .join(".zcode")
        .join("cli")
        .join("memories")
        .join("projects");
    let slug: String = root
        .file_name()
        .and_then(|x| x.to_str())
        .unwrap_or("")
        .to_lowercase()
        .chars()
        .map(|c| if c.is_ascii_alphanumeric() { c } else { '-' })
        .collect();
    let mut all: Vec<PathBuf> = Vec::new();
    let mut pref: Vec<PathBuf> = Vec::new();
    if let Ok(rd) = fs::read_dir(&projects) {
        for e in rd.flatten() {
            let p = e.path();
            let m = p.join("memory");
            if !m.join("MEMORY.md").is_file() {
                continue;
            }
            let name = file_name_of(&p);
            if !slug.is_empty() && name.starts_with(&format!("{slug}-")) {
                pref.push(m.clone());
            }
            all.push(m);
        }
    }
    if pref.len() == 1 {
        return pref.pop();
    }
    if all.len() == 1 {
        return all.pop();
    }
    None
}

/// 自动探测归档层：记忆库同级的 `memory-archived-*` 目录中取字典序最大者（日期后缀最大）。
fn autodetect_archive(dir: &Path) -> Option<PathBuf> {
    let parent = dir.parent()?;
    let mut hits: Vec<PathBuf> = Vec::new();
    if let Ok(rd) = fs::read_dir(parent) {
        for e in rd.flatten() {
            let p = e.path();
            let name = file_name_of(&p);
            if p.is_dir() && name.starts_with("memory-archived-") {
                hits.push(p);
            }
        }
    }
    hits.sort();
    hits.pop()
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut dir_arg: Option<String> = None;
    let mut archive_arg: Option<String> = None;
    let mut hot_hours = DEFAULT_HOT_HOURS;
    let mut max_desc = DEFAULT_MAX_DESC;
    let mut selftest_flag = false;
    let mut list_flag = false;
    let mut json_flag = false;
    let mut i = 0usize;
    while i < argv.len() {
        let take = |i: &mut usize| -> Option<String> {
            *i += 1;
            argv.get(*i).cloned()
        };
        let a = argv[i].as_str();
        match a {
            "-h" | "--help" => {
                println!("{HELP}");
                return Ok(ExitCode::SUCCESS);
            }
            "--dir" => match take(&mut i) {
                Some(v) => dir_arg = Some(v),
                None => {
                    eprintln!("audit-memory: error: argument --dir: expected one argument");
                    return Ok(ExitCode::from(2));
                }
            },
            "--archive" => match take(&mut i) {
                Some(v) => archive_arg = Some(v),
                None => {
                    eprintln!("audit-memory: error: argument --archive: expected one argument");
                    return Ok(ExitCode::from(2));
                }
            },
            "--hot-hours" => match take(&mut i) {
                Some(v) => match v.parse::<u64>() {
                    Ok(n) => hot_hours = n,
                    Err(_) => {
                        eprintln!("audit-memory: error: --hot-hours 须为整数：{v}");
                        return Ok(ExitCode::from(2));
                    }
                },
                None => {
                    eprintln!("audit-memory: error: argument --hot-hours: expected one argument");
                    return Ok(ExitCode::from(2));
                }
            },
            "--max-desc" => match take(&mut i) {
                Some(v) => match v.parse::<usize>() {
                    Ok(n) => max_desc = n,
                    Err(_) => {
                        eprintln!("audit-memory: error: --max-desc 须为整数：{v}");
                        return Ok(ExitCode::from(2));
                    }
                },
                None => {
                    eprintln!("audit-memory: error: argument --max-desc: expected one argument");
                    return Ok(ExitCode::from(2));
                }
            },
            "--json" => json_flag = true,
            "--selftest" => selftest_flag = true,
            "--list" => list_flag = true,
            other => {
                eprintln!("{HELP}");
                eprintln!("audit-memory: error: unrecognized arguments: {other}");
                return Ok(ExitCode::from(2));
            }
        }
        i += 1;
    }
    if selftest_flag {
        return Ok(ExitCode::from(selftest() as u8));
    }
    let dir = match dir_arg {
        Some(d) => PathBuf::from(d),
        None => match autodetect_memory_dir(root) {
            Some(d) => d,
            None => {
                eprintln!(
                    "audit-memory: error: 缺少必需参数 --dir（自动探测未命中唯一记忆库目录）"
                );
                return Ok(ExitCode::from(2));
            }
        },
    };
    let archive = match archive_arg {
        Some(a) => Some(PathBuf::from(a)),
        None => autodetect_archive(&dir),
    };
    if !dir.is_dir() {
        eprintln!("audit-memory: error: 记忆库目录不存在：{}", dir.display());
        return Ok(ExitCode::from(2));
    }
    if list_flag {
        for c in card_files(&dir) {
            println!("{}", c.display());
        }
        return Ok(ExitCode::SUCCESS);
    }
    let findings = check(&dir, archive.as_deref(), hot_hours, max_desc);
    if json_flag {
        println!("{}", as_json(&findings, &dir, archive.as_deref()));
    } else {
        print_findings(&findings, &dir, archive.as_deref());
    }
    let n_fail = findings.iter().filter(|x| x.level == "FAIL").count();
    Ok(ExitCode::from(if n_fail > 0 { 1 } else { 0 }))
}

pub(crate) fn selftest() -> i32 {
    let base = std::env::temp_dir().join(format!("auditmem_{}", std::process::id()));
    let _ = fs::remove_dir_all(&base);
    let mut passed = 0usize;
    let mut total = 0usize;

    // 夹具构造器：在 base 下建子目录并写入文件
    struct Case {
        name: &'static str,
        want_fail: bool,
        dir: &'static str,
        archive: Option<&'static str>,
        files: Vec<(&'static str, &'static str)>,
        /// 热卡判据的小时数（0＝全部视为热卡；极大值＝全部视为冷卡）。
        hot_hours: u64,
        /// WARN 最少条数（D／K 需断言 WARN 真的发出，而非仅“未升级 FAIL”）。
        want_warn_min: usize,
        /// 必须出现的 INFO 文案子串（I／J 正例）。
        want_info: Option<&'static str>,
        /// 不应出现的 INFO 文案子串（J 负例）。
        forbid_info: Option<&'static str>,
    }
    let mk = |c: &Case| -> bool {
        let d = base.join(c.dir);
        let _ = fs::remove_dir_all(&d);
        let _ = fs::create_dir_all(&d);
        if let Some(a) = c.archive {
            let _ = fs::create_dir_all(base.join(a));
        }
        for (name, text) in &c.files {
            let path = if let Some(rest) = name.strip_prefix("ARCHIVE::") {
                base.join(rest)
            } else {
                d.join(name)
            };
            if let Some(parent) = path.parent() {
                let _ = fs::create_dir_all(parent);
            }
            let _ = fs::write(&path, text);
        }
        // K 预算夹具：向索引追加 200 行引用已存在卡（A 判据集去重后干净，仅触发 K 的 WARN）。
        if c.name.starts_with("K ") {
            let idx = d.join("MEMORY.md");
            let mut s = fs::read_to_string(&idx).unwrap_or_default();
            for n in 0..200 {
                s.push_str(&format!("- [a](a.md) — 填充 {n}\n"));
            }
            let _ = fs::write(&idx, s);
        }
        let archive = c.archive.map(|a| base.join(a));
        let findings = check(&d, archive.as_deref(), c.hot_hours, 120);
        let fails = findings.iter().filter(|x| x.level == "FAIL").count();
        let warns = findings.iter().filter(|x| x.level == "WARN").count();
        let infos: Vec<&Finding> = findings.iter().filter(|x| x.level == "INFO").collect();
        let ok_fail = (fails > 0) == c.want_fail;
        let ok_warn = warns >= c.want_warn_min;
        let ok_info = c
            .want_info
            .is_none_or(|sub| infos.iter().any(|x| x.msg.contains(sub)));
        let ok_forbid = c
            .forbid_info
            .is_none_or(|sub| !infos.iter().any(|x| x.msg.contains(sub)));
        let ok = ok_fail && ok_warn && ok_info && ok_forbid;
        println!(
            "[{}] {}（FAIL {}／WARN {}／INFO {}）",
            if ok { "PASS" } else { "FAIL" },
            c.name,
            fails,
            warns,
            infos.len()
        );
        ok
    };

    let cases: Vec<Case> = vec![
        Case {
            name: "零态：合规卡＋索引，零 FAIL",
            want_fail: false,
            dir: "c_zero",
            archive: None,
            files: vec![
                (
                    "ok.md",
                    "---\nname: ok\ndescription: 一个合规的卡\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n[Current Memory]\n正文。\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "# 索引\n\n- [ok](ok.md) — 一个合规的卡\n"),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "B name 与文件名不一致",
            want_fail: true,
            dir: "c_name",
            archive: None,
            files: vec![
                (
                    "wrong.md",
                    "---\nname: right\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "- [wrong](wrong.md) — x\n"),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "C frontmatter 缺 metadata ／type 非法／description 折行",
            want_fail: true,
            dir: "c_front",
            archive: None,
            files: vec![
                (
                    "a.md",
                    "---\nname: a\ndescription: 一\ntype: project\n---\n\n[Memory History]\n",
                ),
                (
                    "b.md",
                    "---\nname: b\ndescription: 二\ntype: bogus\nmetadata:\n  node_type: memory\n---\n\n[Memory History]\n",
                ),
                (
                    "c.md",
                    "---\nname: c\ndescription: 三\n  type: reference\nmetadata:\n  node_type: memory\n---\n\n[Memory History]\n",
                ),
                (
                    "MEMORY.md",
                    "- [a](a.md) — 一\n- [b](b.md) — 二\n- [c](c.md) — 三\n",
                ),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "F 直角引号",
            want_fail: true,
            dir: "c_glyph",
            archive: None,
            files: vec![
                (
                    "g.md",
                    "---\nname: g\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n“弯引号应放行”\n「直角引号应拦截」\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "- [g](g.md) — x\n"),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "G CRLF ／H BOM",
            want_fail: true,
            dir: "c_eol",
            archive: None,
            files: vec![
                (
                    "crlf.md",
                    "---\r\nname: crlf\r\ndescription: x\r\ntype: reference\r\nmetadata:\r\n  node_type: memory\r\n---\r\n\r\n[Memory History]\r\n",
                ),
                (
                    "bom.md",
                    "---\u{FEFF}name: bom\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "- [crlf](crlf.md) — x\n- [bom](bom.md) — x\n"),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "A 索引↔磁盘双向差集（MEMORY.md 缺失与多余引用）",
            want_fail: true,
            dir: "c_index",
            archive: None,
            files: vec![
                (
                    "a.md",
                    "---\nname: a\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n[Memory History]\n",
                ),
                (
                    "MEMORY.md",
                    "- [a](a.md) — x\n- [gone](gone.md) — 磁盘无此卡\n",
                ),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "E 死链（归档层亦无同名档）",
            want_fail: true,
            dir: "c_link",
            archive: Some("arch"),
            files: vec![
                (
                    "a.md",
                    "---\nname: a\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n见 [[ghost]] 一处。\n\n[Memory History]\n",
                ),
                (
                    "ARCHIVE::arch/other.md",
                    "---\nname: other\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "- [a](a.md) — x\n"),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "E 反引号内文本不算链接",
            want_fail: false,
            dir: "c_code",
            archive: Some("arch"),
            files: vec![
                (
                    "a.md",
                    "---\nname: a\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n正文 `[[ghost]]` 在代码内。\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "- [a](a.md) — x\n"),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "E 归档层有同名档则放行",
            want_fail: false,
            dir: "c_arch",
            archive: Some("arch"),
            files: vec![
                (
                    "a.md",
                    "---\nname: a\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n见 [[old]] 一处。\n\n[Memory History]\n",
                ),
                (
                    "ARCHIVE::arch/old.md",
                    "---\nname: old\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "- [a](a.md) — x\n"),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "L [retired] 越界（History 区外）",
            want_fail: true,
            dir: "c_ret",
            archive: None,
            files: vec![
                (
                    "a.md",
                    "---\nname: a\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n[Current Memory]\n- [retired] 旧规则\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "- [a](a.md) — x\n"),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "L [retired] 在 History 区内放行",
            want_fail: false,
            dir: "c_ret_ok",
            archive: None,
            files: vec![
                (
                    "a.md",
                    "---\nname: a\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n[Current Memory]\n正文。\n\n[Memory History]\n- [retired] 旧规则\n",
                ),
                ("MEMORY.md", "- [a](a.md) — x\n"),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "D description 超长（WARN 计数）",
            want_fail: false,
            dir: "c_desc",
            archive: None,
            files: vec![
                (
                    "a.md",
                    "---\nname: a\ndescription: 一二三四五六七八九十 1111111111222222222233333333334444444444555555555566666666667777777777888888888899999999990000000000 一二三四五六七八九十 1111111111222222222233333333334444444444555555555566666666667777777777888888888899999999990000000000 一二三四五六七八九十 1111111111222222222233333333334444444444555555555566666666667777777777888888888899999999990\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "- [a](a.md) — 一\n"),
            ],
            hot_hours: 0,
            want_warn_min: 1,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "K 索引超预算（201 行，WARN 计数）",
            want_fail: false,
            dir: "c_budget",
            archive: None,
            files: vec![
                (
                    "a.md",
                    "---\nname: a\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "- [a](a.md) — x\n"),
            ],
            hot_hours: 0,
            want_warn_min: 1,
            want_info: None,
            forbid_info: None,
        },
        Case {
            name: "I U+FFFD 编码损坏标记（INFO）",
            want_fail: false,
            dir: "c_fffd",
            archive: None,
            files: vec![
                (
                    "a.md",
                    "---\nname: a\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n正文\u{FFFD}损坏。\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "- [a](a.md) — x\n"),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: Some("U+FFFD"),
            forbid_info: None,
        },
        Case {
            name: "J 热卡（hot-hours 极大，全部视为热卡）",
            want_fail: false,
            dir: "c_hot",
            archive: None,
            files: vec![
                (
                    "a.md",
                    "---\nname: a\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "- [a](a.md) — x\n"),
            ],
            hot_hours: 1_000_000,
            want_warn_min: 0,
            want_info: Some("热卡"),
            forbid_info: None,
        },
        Case {
            name: "J 冷卡（hot-hours 0，无热卡 INFO）",
            want_fail: false,
            dir: "c_cold",
            archive: None,
            files: vec![
                (
                    "a.md",
                    "---\nname: a\ndescription: x\ntype: reference\nmetadata:\n  node_type: memory\n---\n\n[Memory History]\n",
                ),
                ("MEMORY.md", "- [a](a.md) — x\n"),
            ],
            hot_hours: 0,
            want_warn_min: 0,
            want_info: None,
            forbid_info: Some("热卡"),
        },
    ];

    for c in &cases {
        total += 1;
        if mk(c) {
            passed += 1;
        }
    }
    let _ = fs::remove_dir_all(&base);
    println!(
        "[{}] selftest {}/{}",
        if passed == total { "PASS" } else { "FAIL" },
        passed,
        total
    );
    if passed == total { 0 } else { 1 }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn strips_fences_and_inline_code() {
        assert_eq!(
            strip_code("```\n[[ghost]]\n```\n正文 `[[also]]` 尾"),
            "\n\n\n正文   尾"
        );
    }

    #[test]
    fn wiki_targets_extracted() {
        assert_eq!(wiki_links("见 [[a-b]] 与 [[c_1]]"), vec!["a-b", "c_1"]);
        assert!(wiki_links("[[ghost]]").contains(&"ghost".to_string()));
        assert!(wiki_links("[[a b]]").is_empty());
        assert!(wiki_links("见 [[ghost]] 与 [[a]]").contains(&"ghost".to_string()));
    }

    #[test]
    fn detects_fold() {
        assert!(description_fold("description: 首行\n  续行\n"));
        assert!(!description_fold("description: 首行\n正文\n"));
    }
}
