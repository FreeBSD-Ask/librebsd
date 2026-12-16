//! `dbtool md-bold-spacing` —— 第二十八件门禁：Markdown 加粗定界符外侧空格
//! （替代 `audit_md_bold_spacing.py`；只读，Python 版无 `--fix`，本件亦不写盘）。
//!
//! 判据（与 Python 版逐项一致）：
//!   T1 左边界：首 `**` 前为行首空白（段落开头例外）、恰好一个半角空格、或
//!      Unicode `P*`／`S*`（标点／符号，豁免）→ PASS；紧贴汉字／字母／数字
//!      或其他非标点字符 → FAIL；多空格、全角空格、TAB → FAIL（要求“有且
//!      只有一个半角空格”）。
//!   T2 右边界：尾 `**` 后为行尾、恰好一个半角空格、或标点／符号 → PASS；
//!      紧贴非标点字符 → FAIL；多空格／全角空格 → FAIL。
//!
//! 豁免（与 Python `skip_span` 同口径）：围栏代码块（``` / ~~~）与行内代码段内
//! 的 `**` 不判；行内 `**` 计数为奇数、出现 `***`、内容含 `*`、含 `…` 或半角
//! 双引号、含“词> 空格”、以开括号结尾、ASCII 词内伪标记（`a**b**c`、`U**X`）
//! 均不判；以 “” 或 "" 成对起止的完整引文除外（纳入判据）。
//!
//! 扫描面：默认 `05-卷册大纲/`；`--scan-root <目录>` 限定子树（模块内 argv 名仍为
//! `--root`，与 Python 版同名；因 clap 全局 `--root` 表示仓库根，CLI 面改称
//! `--scan-root`）；`--all` 扫仓库根，
//! 额外豁免 `04-现代研究文献/03-文献下载/`（OCR 逐字保真档案）。不入库工作区
//! （`script/` 顶层整树、`_tmp/`、`specs/`、`.trae/` 等）与大纲树内的目录源
//! （`目录/`、`映射/`）跳过。只扫 `*.md`。
//!
//! 输出与退出码对齐 Python：默认中文摘要（PASS／FAIL），`--json` 采用
//! `json.dumps(ensure_ascii=False, indent=1)` 版式；`bad_items == 0` 退出码 0，
//! 否则 1。
//!
//! 实现说明：Python 的 `INLINE_CODE_RE`／`BOLD_RE` 依赖反向引用与前后瞻，
//! `regex` crate 不支持，故按 Python `re` 的左最优先、非重叠扫描语义手写等价
//! 匹配器；全文以 `Vec<char>` 处理，字符下标与 Python 字符串下标一一对应。
//! `P*`／`S*` 判定借 `regex` 的 `\p{P}`／`\p{S}` Unicode 类别（与
//! `unicodedata.category` 同源），不引入新依赖。

use anyhow::{Result, bail};
use regex::Regex;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

/// 不参与扫描的目录（任意层）：与 Python 版 `SKIP_DIRS` 同口径。
const SKIP_DIRS: &[&str] = &[
    ".git",
    "node_modules",
    ".venv",
    "__pycache__",
    ".workbuddy",
    ".workbuddy-ai",
    ".trae",
    ".zcode",
    ".github",
    ".gitbook",
    "_tmp",
    "specs",
    "review_logs",
    // 2026-10-23 搬迁批：目录源与历史映射参考不是大纲内容树（同 Python 版）。
    "目录",
    "映射",
];

/// 顶层 `script/` 整树不入库，只在根层跳过。
const SKIP_TOPLEVEL_ONLY: &[&str] = &["script"];

/// `--all` 时的额外豁免面（相对仓库根，正斜杠）。
const ALL_EXEMPT_PREFIXES: &[&str] = &["04-现代研究文献/03-文献下载/"];

/// 默认扫描子树（相对仓库根）。
const DEFAULT_SUBDIR: &str = "05-卷册大纲";

struct Args {
    root: Option<String>,
    all: bool,
    json: bool,
    selftest: bool,
}

pub fn run(repo: &Path, argv: &[String]) -> Result<ExitCode> {
    let args = parse(argv)?;
    if args.selftest {
        return selftest();
    }
    let root: PathBuf = match &args.root {
        Some(r) => PathBuf::from(r),
        None if args.all => repo.to_path_buf(),
        None => repo.join(DEFAULT_SUBDIR),
    };
    let scan = scan(&root, args.all)?;
    let ok = scan.bad_items == 0;
    if args.json {
        print!("{}", json_report(&scan, &root));
    } else {
        print_report(&scan, &root, ok);
    }
    Ok(ExitCode::from(if ok { 0 } else { 1 }))
}

fn parse(argv: &[String]) -> Result<Args> {
    let mut args = Args {
        root: None,
        all: false,
        json: false,
        selftest: false,
    };
    let mut it = argv.iter();
    while let Some(a) = it.next() {
        match a.as_str() {
            "--root" => {
                let v = it
                    .next()
                    .ok_or_else(|| anyhow::anyhow!("--root 需要参数"))?;
                args.root = Some(v.clone());
            }
            "--all" => args.all = true,
            "--json" => args.json = true,
            "--selftest" => args.selftest = true,
            other => bail!("未知参数：{other}"),
        }
    }
    Ok(args)
}

struct Sample {
    file: String,
    line: usize,
    kind: &'static str,
    snippet: String,
}

#[derive(Default)]
struct Scan {
    files: usize,
    bad_files: usize,
    bad_items: usize,
    /// 插入序（与 Python dict 一致；非 JSON 输出再排序）。
    kinds: Vec<(&'static str, usize)>,
    samples: Vec<Sample>,
}

impl Scan {
    fn bump(&mut self, kind: &'static str) {
        if let Some(slot) = self.kinds.iter_mut().find(|(k, _)| *k == kind) {
            slot.1 += 1;
        } else {
            self.kinds.push((kind, 1));
        }
    }
}

fn scan(root: &Path, all_mode: bool) -> Result<Scan> {
    let root_abs = std::path::absolute(root)?;
    let mut paths = Vec::new();
    collect_md(&root_abs, true, &mut paths);
    let mut out = Scan::default();
    for path in paths {
        let rel = path.strip_prefix(&root_abs).unwrap_or(&path);
        let rel_norm = rel.to_string_lossy().replace('\\', "/");
        if all_mode && ALL_EXEMPT_PREFIXES.iter().any(|p| rel_norm.starts_with(p)) {
            continue;
        }
        out.files += 1;
        let Ok(raw) = fs::read(&path) else {
            continue;
        };
        let body = raw.strip_prefix(b"\xef\xbb\xbf").unwrap_or(&raw);
        let Ok(text) = std::str::from_utf8(body) else {
            continue;
        };
        let rel_display = rel.to_string_lossy().into_owned();
        let normalized = text.replace("\r\n", "\n").replace('\r', "\n");
        let (mut in_fence, mut fence_char) = (false, '\0');
        let mut file_bad = 0usize;
        for (idx, line) in normalized.split('\n').enumerate() {
            let line_no = idx + 1;
            if let Some(mark) = fence_marker(line) {
                if !in_fence {
                    in_fence = true;
                    fence_char = mark;
                } else if mark == fence_char {
                    in_fence = false;
                }
                continue;
            }
            if in_fence {
                continue;
            }
            let chars: Vec<char> = line.chars().collect();
            for (kind, snippet) in check_line(&chars) {
                file_bad += 1;
                out.bad_items += 1;
                out.bump(kind);
                if out.samples.len() < 60 {
                    out.samples.push(Sample {
                        file: rel_display.clone(),
                        line: line_no,
                        kind,
                        snippet,
                    });
                }
            }
        }
        if file_bad > 0 {
            out.bad_files += 1;
        }
    }
    Ok(out)
}

/// 围栏行标记符（``` 或 ~~~），返回其首字符。
fn fence_marker(line: &str) -> Option<char> {
    static RE: OnceLock<Regex> = OnceLock::new();
    let re = RE.get_or_init(|| Regex::new(r"^\s{0,3}(`{3,}|~{3,})").expect("静态围栏正则"));
    let caps = re.captures(line)?;
    caps.get(1).and_then(|m| m.as_str().chars().next())
}

fn collect_md(dir: &Path, top: bool, out: &mut Vec<PathBuf>) {
    let Ok(entries) = fs::read_dir(dir) else {
        return;
    };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            let name = entry.file_name();
            let name = name.to_string_lossy();
            let skip = SKIP_DIRS.contains(&name.as_ref())
                || (top && SKIP_TOPLEVEL_ONLY.contains(&name.as_ref()));
            if !skip {
                collect_md(&path, false, out);
            }
        } else if is_md(&path) {
            out.push(path);
        }
    }
}

fn is_md(path: &Path) -> bool {
    path.file_name()
        .and_then(|n| n.to_str())
        .is_some_and(|n| n.to_lowercase().ends_with(".md"))
}

/// Unicode 一般类别 `P*`／`S*`（与 Python `unicodedata.category(ch)[0]` 同判）。
fn is_punct_or_symbol(ch: char) -> bool {
    static RE: OnceLock<Regex> = OnceLock::new();
    let re = RE.get_or_init(|| Regex::new(r"^[\p{P}\p{S}]$").expect("静态类别正则"));
    let mut buf = [0u8; 4];
    re.is_match(ch.encode_utf8(&mut buf))
}

fn is_ascii_word(ch: char) -> bool {
    ch.is_ascii() && (ch.is_ascii_alphanumeric() || ch == '_')
}

/// 行内代码段掩蔽：等价 Python `INLINE_CODE_RE.sub`（替换为等长 `\0`）。
fn mask_inline_code(line: &[char]) -> Vec<char> {
    let n = line.len();
    let mut masked = line.to_vec();
    let mut i = 0;
    while i < n {
        if line[i] != '`' {
            i += 1;
            continue;
        }
        let mut j = i;
        while j < n && line[j] == '`' {
            j += 1;
        }
        let k = j - i;
        let mut close = None;
        let mut t = j + 1;
        while t + k <= n {
            if (0..k).all(|x| line[t + x] == '`') {
                close = Some(t);
                break;
            }
            t += 1;
        }
        match close {
            Some(t) => {
                let end = t + k;
                for slot in masked.iter_mut().take(end).skip(i) {
                    *slot = '\0';
                }
                i = end;
            }
            None => i += 1,
        }
    }
    masked
}

/// `**` 的非重叠计数（等价 Python `str.count("**")`）。
fn count_pairs(s: &[char]) -> usize {
    let mut n = 0;
    let mut i = 0;
    while i + 1 < s.len() {
        if s[i] == '*' && s[i + 1] == '*' {
            n += 1;
            i += 2;
        } else {
            i += 1;
        }
    }
    n
}

fn has_triple_star(s: &[char]) -> bool {
    s.windows(3).any(|w| w.iter().all(|c| *c == '*'))
}

struct Bold {
    start: usize,
    end: usize,
    inner: Vec<char>,
}

/// 等价 Python `BOLD_RE.finditer`：`(?<!\*)\*\*(?!\*)(.+?)(?<!\*)\*\*(?!\*)`。
fn find_bold(masked: &[char]) -> Vec<Bold> {
    let n = masked.len();
    let mut out = Vec::new();
    let mut pos = 0;
    while pos + 1 < n {
        let open = masked[pos] == '*'
            && masked[pos + 1] == '*'
            && (pos == 0 || masked[pos - 1] != '*')
            && (pos + 2 >= n || masked[pos + 2] != '*');
        if open {
            let inner_start = pos + 2;
            let mut close = None;
            let mut c = inner_start + 1;
            while c + 1 < n {
                if masked[c] == '*'
                    && masked[c + 1] == '*'
                    && masked[c - 1] != '*'
                    && (c + 2 >= n || masked[c + 2] != '*')
                {
                    close = Some(c);
                    break;
                }
                c += 1;
            }
            if let Some(c) = close {
                out.push(Bold {
                    start: pos,
                    end: c + 2,
                    inner: masked[inner_start..c].to_vec(),
                });
                pos = c + 2;
                continue;
            }
        }
        pos += 1;
    }
    out
}

fn contains(s: &[char], target: char) -> bool {
    s.contains(&target)
}

fn contains_double(s: &[char]) -> bool {
    s.windows(2).any(|w| w[0] == '*' && w[1] == '*')
}

/// 等价 Python `skip_span`（畸形星号豁免；完整引文不豁免）。
fn skip_span(
    inner: &[char],
    pre: Option<char>,
    post: Option<char>,
    line: &[char],
    s: usize,
    e: usize,
) -> bool {
    let first = inner[0];
    let last = inner[inner.len() - 1];
    let is_full_quote =
        (first == '\u{201c}' && last == '\u{201d}') || (first == '"' && last == '"');
    if contains(inner, '*') && !(is_full_quote && !contains_double(inner)) {
        return true;
    }
    if s >= 2 && line[s - 2] == '*' && line[s - 1] == '*' {
        return true;
    }
    if e + 1 < line.len() && line[e] == '*' && line[e + 1] == '*' {
        return true;
    }
    if inner
        .windows(2)
        .any(|w| w[0] == '>' && (w[1] == ' ' || ('\u{4e00}'..='\u{9fff}').contains(&w[1])))
    {
        return true;
    }
    if (contains(inner, '\u{2026}') || contains(inner, '"')) && !is_full_quote {
        return true;
    }
    if "（([【《{<".contains(last) {
        return true;
    }
    let opener_ok = s == 0
        || line[..s].iter().all(|c| c.is_whitespace())
        || pre.is_some_and(|c| c.is_whitespace() || is_punct_or_symbol(c));
    if !opener_ok {
        if let Some(p) = pre {
            if p.is_ascii() && is_ascii_word(p) && first.is_ascii() && is_ascii_word(first) {
                return true;
            }
        }
        if is_punct_or_symbol(first) && !is_full_quote {
            return true;
        }
    }
    if let (Some(p), Some(q)) = (pre, post) {
        let ascii_word_seq = inner.iter().all(|c| c.is_ascii_alphanumeric() || *c == '_');
        if is_ascii_word(p) && is_ascii_word(q) && ascii_word_seq {
            return true;
        }
    }
    false
}

/// 返回违规列表 `[(kind, snippet)]`（等价 Python `check_line`）。
fn check_line(line: &[char]) -> Vec<(&'static str, String)> {
    let masked = mask_inline_code(line);
    let n_star = count_pairs(&masked);
    if n_star == 0 || n_star % 2 == 1 || has_triple_star(&masked) {
        return Vec::new();
    }
    let mut out = Vec::new();
    for m in find_bold(&masked) {
        let inner = &m.inner;
        if inner.iter().all(|c| c.is_whitespace()) || inner.iter().all(|c| *c == '*') {
            continue;
        }
        if inner[0].is_whitespace() || inner[inner.len() - 1].is_whitespace() {
            continue;
        }
        let s = m.start;
        let e = m.end;
        let pre = if s > 0 { Some(line[s - 1]) } else { None };
        let post = if e < line.len() { Some(line[e]) } else { None };
        if skip_span(inner, pre, post, line, s, e) {
            continue;
        }
        let snippet: String = line[s.saturating_sub(30)..(e + 30).min(line.len())]
            .iter()
            .collect();
        // T1 左边界
        if s > 0 && !line[..s].iter().all(|c| c.is_whitespace()) {
            if let Some(pre_ch) = pre {
                if pre_ch.is_whitespace() {
                    let mut j = s;
                    while j > 0 && line[j - 1].is_whitespace() {
                        j -= 1;
                    }
                    if !(s - j == 1 && line[j] == ' ') {
                        out.push(("left_multi_space", snippet.clone()));
                    }
                } else if !is_punct_or_symbol(pre_ch) {
                    out.push(("left_missing_space", snippet.clone()));
                }
            }
        }
        // T2 右边界（行尾空白不属本件，交 MD009）
        if e < line.len() {
            if let Some(post_ch) = post {
                if post_ch.is_whitespace() {
                    let mut k = e;
                    while k < line.len() && line[k].is_whitespace() {
                        k += 1;
                    }
                    if k < line.len() && !(k - e == 1 && line[e] == ' ') {
                        out.push(("right_multi_space", snippet.clone()));
                    }
                } else if !is_punct_or_symbol(post_ch) {
                    out.push(("right_missing_space", snippet.clone()));
                }
            }
        }
    }
    out
}

fn sorted_kinds(scan: &Scan) -> Vec<(&'static str, usize)> {
    let mut kinds = scan.kinds.clone();
    kinds.sort_by(|a, b| a.0.cmp(b.0));
    kinds
}

fn print_report(scan: &Scan, root: &Path, ok: bool) {
    println!("root={}", root.display());
    println!("扫描 .md {} 个", scan.files);
    println!(
        "加粗空格违规：{} 处 / {} 文件 -> {}",
        scan.bad_items,
        scan.bad_files,
        if ok { "PASS" } else { "FAIL" }
    );
    for (kind, n) in sorted_kinds(scan) {
        println!("  {kind}={n}");
    }
    for s in scan.samples.iter().take(30) {
        println!("  FAIL {}:{} [{}] {}", s.file, s.line, s.kind, s.snippet);
    }
}

/// Python `json.dumps(..., ensure_ascii=False, indent=1)` 版式。
fn json_report(scan: &Scan, root: &Path) -> String {
    let mut s = String::from("{\n");
    s.push_str(&format!(
        " \"gate\": {},\n",
        jstr("第二十八件 audit_md_bold_spacing")
    ));
    s.push_str(&format!(" \"root\": {},\n", jstr(&root.to_string_lossy())));
    s.push_str(&format!(" \"md_files\": {},\n", scan.files));
    s.push_str(&format!(" \"bad_files\": {},\n", scan.bad_files));
    s.push_str(&format!(" \"bad_items\": {},\n", scan.bad_items));
    if scan.kinds.is_empty() {
        s.push_str(" \"kinds\": {},\n");
    } else {
        s.push_str(" \"kinds\": {\n");
        for (i, (kind, n)) in scan.kinds.iter().enumerate() {
            s.push_str(&format!(
                "  {}: {}{}\n",
                jstr(kind),
                n,
                if i + 1 == scan.kinds.len() { "" } else { "," }
            ));
        }
        s.push_str(" },\n");
    }
    if scan.samples.is_empty() {
        s.push_str(" \"samples\": [],\n");
    } else {
        s.push_str(" \"samples\": [\n");
        for (i, sm) in scan.samples.iter().enumerate() {
            s.push_str("  {\n");
            s.push_str(&format!("   \"file\": {},\n", jstr(&sm.file)));
            s.push_str(&format!("   \"line\": {},\n", sm.line));
            s.push_str(&format!("   \"kind\": {},\n", jstr(sm.kind)));
            s.push_str(&format!("   \"snippet\": {}\n", jstr(&sm.snippet)));
            s.push_str(&format!(
                "  }}{}\n",
                if i + 1 == scan.samples.len() { "" } else { "," }
            ));
        }
        s.push_str(" ],\n");
    }
    s.push_str(&format!(
        " \"rule\": {},\n",
        jstr(
            "首 ** 前恰好一个半角空格（段落行首例外）；尾 ** 后恰好一个半角空格（行尾例外）；\
             P*/S* 标点符号紧邻豁免"
        )
    ));
    s.push_str(&format!(
        " \"exempt\": {}\n",
        jstr("--all 时豁免 04-现代研究文献/03-文献下载/（OCR 逐字保真）")
    ));
    s.push_str("}\n");
    s
}

fn jstr(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\u{8}' => out.push_str("\\b"),
            '\u{c}' => out.push_str("\\f"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

pub(crate) fn selftest() -> Result<ExitCode> {
    let dir = std::env::temp_dir().join(format!("mdbold_selftest_{}", std::process::id()));
    let _ = fs::remove_dir_all(&dir);
    fs::create_dir_all(&dir)?;
    let good = "\
**段落开头** 与文字
中文 **加粗** 中文
中文 **要点**：标点豁免
中文 **加粗**（括号豁免）
中文 **加粗**，逗号豁免
路径 `**代码**` 不判
幂运算 a**b**c 不判
";
    let bad = "\
中文**缺左空格**
中文 **缺右空格**中文
中文  **多空格**  中文
";
    let code = "\
```
中文**代码块内**不判
```
行内 `中文**代码**` 不判
";
    fs::write(dir.join("good.md"), good)?;
    fs::write(dir.join("bad.md"), bad)?;
    fs::write(dir.join("code.md"), code)?;

    let first = scan(&dir, false)?;
    let kinds: Vec<(&str, usize)> = first.kinds.clone();
    let get = |k: &str| {
        kinds
            .iter()
            .find(|(name, _)| *name == k)
            .map(|(_, n)| *n)
            .unwrap_or(0)
    };
    if first.files != 3
        || first.bad_files != 1
        || first.bad_items != 4
        || get("left_missing_space") != 1
        || get("right_missing_space") != 1
        || get("left_multi_space") != 1
        || get("right_multi_space") != 1
    {
        bail!(
            "selftest 夹具命中不符：files={} bf={} bi={} kinds={:?}",
            first.files,
            first.bad_files,
            first.bad_items,
            first.kinds
        );
    }
    // 负向自证：删坏夹具后须 PASS。
    fs::remove_file(dir.join("bad.md"))?;
    let second = scan(&dir, false)?;
    if second.bad_files != 0 || second.bad_items != 0 {
        bail!(
            "selftest 删坏夹具后应 PASS：bf={} bi={}",
            second.bad_files,
            second.bad_items
        );
    }
    let _ = fs::remove_dir_all(&dir);
    println!("selftest PASS（正例 7 项、负例 4 项命中、代码／伪标记豁免、删除坏夹具后归零）");
    Ok(ExitCode::SUCCESS)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn kinds_of(line: &str) -> Vec<&'static str> {
        let chars: Vec<char> = line.chars().collect();
        check_line(&chars).into_iter().map(|(k, _)| k).collect()
    }

    #[test]
    fn left_missing_space_detected() {
        assert_eq!(kinds_of("中文**缺左空格**"), vec!["left_missing_space"]);
    }

    #[test]
    fn right_missing_space_detected() {
        assert_eq!(
            kinds_of("中文 **缺右空格**中文"),
            vec!["right_missing_space"]
        );
    }

    #[test]
    fn multi_space_both_sides_detected() {
        let mut got = kinds_of("中文  **多空格**  中文");
        got.sort_unstable();
        assert_eq!(got, vec!["left_multi_space", "right_multi_space"]);
    }

    #[test]
    fn paragraph_start_and_punct_adjacency_pass() {
        assert!(kinds_of("**段落开头** 与文字").is_empty());
        assert!(kinds_of("中文 **要点**：标点").is_empty());
        assert!(kinds_of("中文 **加粗**（括号）").is_empty());
        assert!(kinds_of("中文 **加粗**，逗号").is_empty());
    }

    #[test]
    fn inline_code_and_pseudo_markers_exempt() {
        assert!(kinds_of("路径 `**代码**` 不判").is_empty());
        assert!(kinds_of("幂运算 a**b**c 不判").is_empty());
        assert!(kinds_of("U**X** 伪标记").is_empty());
    }

    #[test]
    fn fenced_code_block_exempt() {
        let dir = std::env::temp_dir().join(format!("mdbold_unit_{}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        fs::write(
            dir.join("f.md"),
            "```\n中文**代码块内**不判\n```\n行内 `**x**` 不判\n",
        )
        .unwrap();
        let s = scan(&dir, false).unwrap();
        assert_eq!(s.files, 1);
        assert_eq!(s.bad_items, 0);
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn clean_line_has_no_hits() {
        assert!(kinds_of("普通一行文字，没有加粗。").is_empty());
        assert!(kinds_of("中文 **加粗** 中文").is_empty());
    }
}
