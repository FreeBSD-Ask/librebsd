//! `dbtool audit-rust-unsafe` —— 第五十件：Rust 禁止 unsafe 门禁
//! （替代 `audit_rust_unsafe.py`，007-E-6B 批 43 移植；未退役）。
//!
//! 判据：U1 自有 `.rs` 出现 `unsafe` 关键字即 FAIL；U2 出现 `#[allow(unsafe_code)]`
//! 即 FAIL；U3 自有 crate 的 `Cargo.toml` 未设 `unsafe_code = "forbid"`（workspace 根须
//! `[workspace.lints.rust] unsafe_code = "forbid"`，成员须 `[lints] workspace = true`
//! 或各自 `[lints.rust] unsafe_code = "forbid"`）即 FAIL。注释与字符串／字符／raw
//! string 中的 “unsafe” 字样不计。
//!
//! 用法：默认 `--check`（退出码 0／1）／`--root`／`--selftest`／`--list`／`--json`。
//! 零态合法（无 Rust 源码时打印零态 PASS）。

use anyhow::Result;
use regex::Regex;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Component, Path, PathBuf};
use std::process::{Command, ExitCode};
use std::sync::OnceLock;

// Python 的 `print()`／`sys.stderr` 在 Windows 上按文本模式把 `\n` 翻译为 `\r\n`；
// 本门禁验收要求逐字节 parity，故复刻同一行为（非 Windows 平台仍为 `\n`）。
macro_rules! pln {
    ($($arg:tt)*) => {{
        let mut __s = format!($($arg)*);
        __s.push('\n');
        if cfg!(windows) {
            __s = __s.replace('\n', "\r\n");
        }
        print!("{}", __s);
    }};
}

macro_rules! epr {
    ($($arg:tt)*) => {{
        let mut __s = format!($($arg)*);
        __s.push('\n');
        if cfg!(windows) {
            __s = __s.replace('\n', "\r\n");
        }
        eprint!("{}", __s);
    }};
}

fn unsafe_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"\bunsafe\b").expect("UNSAFE_RE"))
}

fn allow_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"allow\s*\(\s*unsafe_code\s*\)").expect("ALLOW_RE"))
}

/// 对应 Python `CHAR_RE = r"'(?:\\.|\\u\{[0-9a-fA-F]+\}|[^'\\])'"`（re.S，锚定于 i）。
fn char_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"\A'(?:(?s:\\.)|\\u\{[0-9a-fA-F]+\}|[^'\\])'").expect("CHAR_RE"))
}

/// 剥掉 Rust 注释、字符串、字符字面量与 raw string；保留换行（逐字节复刻 Python）。
fn strip_rust(text: &str) -> String {
    let b = text.as_bytes();
    let n = b.len();
    let mut out: Vec<u8> = Vec::with_capacity(n);
    let mut i = 0usize;
    while i < n {
        let c = b[i];
        let nxt = if i + 1 < n { b[i + 1] } else { 0 };
        // 行注释
        if c == b'/' && nxt == b'/' {
            match b[i..].iter().position(|&x| x == b'\n') {
                Some(off) => {
                    let j = i + off;
                    out.push(b'\n');
                    i = j + 1;
                }
                None => break,
            }
            continue;
        }
        // 块注释（Rust 可嵌套）
        if c == b'/' && nxt == b'*' {
            let mut depth = 1usize;
            i += 2;
            while i < n && depth > 0 {
                if b[i..].starts_with(b"/*") {
                    depth += 1;
                    i += 2;
                } else if b[i..].starts_with(b"*/") {
                    depth -= 1;
                    i += 2;
                } else {
                    i += 1;
                }
            }
            out.push(b' ');
            continue;
        }
        // raw string：r"..."、r#"..."#、br#"..."#
        let start = if c == b'b' && nxt == b'r' {
            i + 2
        } else if c == b'r' {
            i + 1
        } else {
            0
        };
        if start > i {
            let mut j = start;
            let mut hashes = 0usize;
            while j < n && b[j] == b'#' {
                hashes += 1;
                j += 1;
            }
            if j < n && b[j] == b'"' {
                j += 1;
                let mut closing = vec![b'"'];
                closing.extend(std::iter::repeat_n(b'#', hashes));
                match find_sub(&b[j..], &closing) {
                    Some(off) => i = j + off + closing.len(),
                    None => i = n,
                }
                out.push(b' ');
                continue;
            }
        }
        // 普通字符串与 byte string
        if c == b'"' || (c == b'b' && nxt == b'"') {
            let mut j = if c == b'"' { i + 1 } else { i + 2 };
            while j < n {
                if b[j] == b'\\' {
                    j += 2;
                    continue;
                }
                if b[j] == b'"' {
                    j += 1;
                    break;
                }
                j += 1;
            }
            i = j;
            out.push(b' ');
            continue;
        }
        // 字符字面量；lifetime 不匹配则原样保留
        if c == b'\'' {
            if let Some(m) = char_re().find(&text[i..]) {
                i += m.end();
                out.push(b' ');
                continue;
            }
        }
        out.push(c);
        i += 1;
    }
    String::from_utf8(out).unwrap_or_default()
}

fn find_sub(hay: &[u8], needle: &[u8]) -> Option<usize> {
    if needle.is_empty() {
        return Some(0);
    }
    if hay.len() < needle.len() {
        return None;
    }
    (0..=hay.len() - needle.len()).find(|&k| &hay[k..k + needle.len()] == needle)
}

/// 返回 `[(line, kind, snippet)]`；kind 为 U1／U2。U1 全部在前、U2 在后（同 Python）。
fn scan_text(text: &str) -> Vec<(usize, &'static str, &'static str)> {
    let stripped = strip_rust(text);
    let mut hits = Vec::new();
    for m in unsafe_re().find_iter(&stripped) {
        let line = stripped.as_bytes()[..m.start()]
            .iter()
            .filter(|&&x| x == b'\n')
            .count()
            + 1;
        hits.push((line, "U1", "unsafe"));
    }
    for m in allow_re().find_iter(&stripped) {
        let line = stripped.as_bytes()[..m.start()]
            .iter()
            .filter(|&&x| x == b'\n')
            .count()
            + 1;
        hits.push((line, "U2", "allow(unsafe_code)"));
    }
    hits
}

/// `read_text(encoding="utf-8-sig", errors="replace")` 等价。
fn read_text_lossy(path: &Path) -> std::io::Result<String> {
    let bytes = fs::read(path)?;
    let bytes = bytes.strip_prefix(&[0xEF, 0xBB, 0xBF]).unwrap_or(&bytes);
    Ok(String::from_utf8_lossy(bytes).into_owned())
}

fn scan_file(path: &Path) -> Vec<(usize, &'static str, &'static str)> {
    match read_text_lossy(path) {
        Ok(text) => scan_text(&text),
        Err(_) => vec![(0, "U0", "unreadable")],
    }
}

/// `git ls-files -z --cached --others --exclude-standard -- <pattern>`；失败回退 None。
fn git_ls(root: &Path, pattern: &str) -> Option<Vec<PathBuf>> {
    let out = Command::new(exe_resolve::resolve("git"))
        .arg("-C")
        .arg(root)
        .args([
            "ls-files",
            "-z",
            "--cached",
            "--others",
            "--exclude-standard",
            "--",
            pattern,
        ])
        .output()
        .ok()?;
    if !out.status.success() {
        return None;
    }
    let raw = String::from_utf8_lossy(&out.stdout).into_owned();
    let mut files: Vec<PathBuf> = raw
        .split('\0')
        .filter(|p| !p.is_empty())
        .map(|p| root.join(p))
        .filter(|p| p.is_file())
        .collect();
    sort_dedup(&mut files);
    Some(files)
}

/// Python `sorted(set(paths))`：Windows 下按 casefold 字符串比较、去重。
fn sort_dedup(files: &mut Vec<PathBuf>) {
    files.sort_by_key(|p| p.to_string_lossy().to_lowercase());
    files.dedup_by_key(|p| p.to_string_lossy().to_lowercase());
}

fn walk_filtered(root: &Path, name: &str, extra_skip: &[&str]) -> Vec<PathBuf> {
    let mut files: Vec<PathBuf> = Vec::new();
    for entry in walkdir::WalkDir::new(root)
        .into_iter()
        .filter_map(|e| e.ok())
    {
        if !entry.file_type().is_file() {
            continue;
        }
        let p = entry.path();
        if p.file_name().and_then(|s| s.to_str()) != Some(name) {
            continue;
        }
        let parts: Vec<String> = p
            .components()
            .filter_map(|c| match c {
                Component::Normal(s) => Some(s.to_string_lossy().into_owned()),
                _ => None,
            })
            .collect();
        if parts
            .iter()
            .any(|s| s == ".git" || s == "node_modules" || s == "target")
        {
            continue;
        }
        if parts.iter().any(|s| extra_skip.contains(&s.as_str())) {
            continue;
        }
        files.push(p.to_path_buf());
    }
    sort_dedup(&mut files);
    files
}

fn walk_rs(root: &Path) -> Vec<PathBuf> {
    let mut files: Vec<PathBuf> = Vec::new();
    for entry in walkdir::WalkDir::new(root)
        .into_iter()
        .filter_map(|e| e.ok())
    {
        if !entry.file_type().is_file() {
            continue;
        }
        let p = entry.path();
        if p.extension().and_then(|s| s.to_str()) != Some("rs") {
            continue;
        }
        let parts: Vec<String> = p
            .components()
            .filter_map(|c| match c {
                Component::Normal(s) => Some(s.to_string_lossy().into_owned()),
                _ => None,
            })
            .collect();
        if parts
            .iter()
            .any(|s| s == ".git" || s == "node_modules" || s == "target")
        {
            continue;
        }
        files.push(p.to_path_buf());
    }
    sort_dedup(&mut files);
    files
}

/// tracked＋未跟踪非忽略 `.rs`；git 不可用时回退磁盘遍历。
fn list_rust_files(root: &Path) -> Vec<PathBuf> {
    if let Some(files) = git_ls(root, "*.rs") {
        return files;
    }
    walk_rs(root)
}

/// tracked＋未跟踪非忽略 `Cargo.toml`；git 不可用时回退磁盘遍历（跳过临时区）。
fn cargo_tomls(root: &Path) -> Vec<PathBuf> {
    if let Some(files) = git_ls(root, "*Cargo.toml") {
        return files;
    }
    walk_filtered(root, "Cargo.toml", &["script", "_tmp", "review_logs"])
}

fn under(path: &Path, parent: &Path) -> bool {
    path.starts_with(parent)
}

// ── 极简 TOML 子集解析（只取本门禁所需的表／字符串／布尔） ──────────────
//
// 不新增依赖：`toml` crate 不可用，故手写最小解析器。语义覆盖 Cargo.toml 常用面
// （`[table]`／`[table.sub]`／`[[array]]`／`k = "s"`／`k = true`／内联表／数组），
// 解析失败给出与 tomllib 同形的报错文案（常见类）。

#[derive(Debug, Default)]
struct TomlDoc {
    tables: BTreeSet<String>,
    scalars: BTreeMap<String, TomlScalar>,
}

#[derive(Clone, Debug)]
enum TomlScalar {
    Str(String),
    Bool(bool),
    Other,
}

#[derive(Debug)]
struct TomlError {
    msg: String,
    line: usize,
    col: usize,
}

impl std::fmt::Display for TomlError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(
            f,
            "{} (at line {}, column {})",
            self.msg, self.line, self.col
        )
    }
}

fn split_key(key: &str) -> Vec<String> {
    key.split('.')
        .map(|s| s.trim().trim_matches('"').trim_matches('\'').to_string())
        .filter(|s| !s.is_empty())
        .collect()
}

fn parse_toml(text: &str) -> Result<TomlDoc, TomlError> {
    let mut doc = TomlDoc::default();
    let mut prefix: Vec<String> = Vec::new();
    let lines: Vec<&str> = text.split('\n').collect();
    let mut li = 0usize;
    while li < lines.len() {
        let lineno = li + 1;
        let line = lines[li].trim_end_matches('\r');
        let t = line.trim();
        if t.is_empty() || t.starts_with('#') {
            li += 1;
            continue;
        }
        if t.starts_with('[') {
            let array = t.starts_with("[[");
            let (open, close) = if array { (2, "]]") } else { (1, "]") };
            let body_start = open;
            if let Some(pos) = t[body_start..].find(close) {
                let name = &t[body_start..body_start + pos];
                let parts = split_key(name);
                // TOML 表头是绝对路径：直接替换当前前缀，不拼接
                let full = parts;
                prefix = full.clone();
                for k in 1..=full.len() {
                    doc.tables.insert(full[..k].join("."));
                }
                li += 1;
                continue;
            }
            // 未闭合：列号对齐 tomllib（数组表取首个 ']'，否则取行尾）
            let col = if array {
                match t.find(']') {
                    Some(p) => p + 1,
                    None => line.chars().count() + 1,
                }
            } else {
                line.chars().count() + 1
            };
            return Err(TomlError {
                msg: if array {
                    "Expected ']]' at the end of an array declaration".to_string()
                } else {
                    "Expected ']' at the end of a table declaration".to_string()
                },
                line: lineno,
                col,
            });
        }
        // 键值对
        let Some(eq) = find_eq(line) else {
            return Err(TomlError {
                msg: "Invalid statement".to_string(),
                line: lineno,
                col: line.chars().count() + 1,
            });
        };
        let key = line[..eq].trim();
        let key_parts = split_key(key);
        if key_parts.is_empty() {
            return Err(TomlError {
                msg: "Invalid statement".to_string(),
                line: lineno,
                col: 1,
            });
        }
        let rest = &line[eq + 1..];
        let leading = rest.len() - rest.trim_start().len();
        let val_start = eq + 1 + leading;
        let val = rest.trim_start();
        let mut full = prefix.clone();
        full.extend(key_parts.iter().cloned());
        let full_name = full.join(".");
        if val.is_empty() || val.starts_with('#') {
            return Err(TomlError {
                msg: "Invalid value".to_string(),
                line: lineno,
                col: val_start + 1,
            });
        }
        // 数组可跨行：先拼到括号平衡
        let mut val_owned = val.to_string();
        if val.starts_with('[') && !brackets_balanced(&val_owned) {
            li += 1;
            while li < lines.len() {
                val_owned.push('\n');
                val_owned.push_str(lines[li].trim_end_matches('\r'));
                if brackets_balanced(&val_owned) {
                    break;
                }
                li += 1;
            }
        }
        match parse_value(&val_owned) {
            Ok(v) => {
                if matches!(v, TomlScalar::Other) {
                    doc.scalars.insert(full_name, TomlScalar::Other);
                } else {
                    doc.scalars.insert(full_name, v);
                }
            }
            Err(kind) => {
                let msg = match kind {
                    ValErr::IllegalNewline => "Illegal character '\\n'".to_string(),
                    ValErr::Invalid => "Invalid value".to_string(),
                };
                let col = if matches!(kind, ValErr::IllegalNewline) {
                    line.chars().count() + 1
                } else {
                    val_start + 1
                };
                return Err(TomlError {
                    msg,
                    line: lineno,
                    col,
                });
            }
        }
        li += 1;
    }
    Ok(doc)
}

fn find_eq(line: &str) -> Option<usize> {
    let b = line.as_bytes();
    let mut in_str: Option<u8> = None;
    let mut i = 0usize;
    while i < b.len() {
        let c = b[i];
        if let Some(q) = in_str {
            if c == b'\\' && q == b'"' {
                i += 2;
                continue;
            }
            if c == q {
                in_str = None;
            }
            i += 1;
            continue;
        }
        if c == b'"' || c == b'\'' {
            in_str = Some(c);
            i += 1;
            continue;
        }
        if c == b'=' {
            return Some(i);
        }
        if c == b'#' {
            return None;
        }
        i += 1;
    }
    None
}

fn brackets_balanced(s: &str) -> bool {
    let b = s.as_bytes();
    let mut depth = 0i32;
    let mut in_str: Option<u8> = None;
    let mut i = 0usize;
    while i < b.len() {
        let c = b[i];
        if let Some(q) = in_str {
            if c == b'\\' && q == b'"' {
                i += 2;
                continue;
            }
            if c == q {
                in_str = None;
            }
            i += 1;
            continue;
        }
        if c == b'"' || c == b'\'' {
            in_str = Some(c);
        } else if c == b'[' || c == b'{' {
            depth += 1;
        } else if c == b']' || c == b'}' {
            depth -= 1;
        } else if c == b'#' {
            // 行内注释：跳到行尾
            match b[i..].iter().position(|&x| x == b'\n') {
                Some(off) => {
                    i += off;
                    continue;
                }
                None => break,
            }
        }
        i += 1;
    }
    depth == 0
}

enum ValErr {
    IllegalNewline,
    Invalid,
}

fn parse_value(s: &str) -> Result<TomlScalar, ValErr> {
    let t = s.trim();
    if t.starts_with('"') {
        let mut out = String::new();
        let b = t.as_bytes();
        let mut i = 1usize;
        while i < b.len() {
            let c = b[i];
            if c == b'\\' && i + 1 < b.len() {
                let e = b[i + 1];
                match e {
                    b'n' => out.push('\n'),
                    b't' => out.push('\t'),
                    b'r' => out.push('\r'),
                    b'"' => out.push('"'),
                    b'\\' => out.push('\\'),
                    _ => {
                        out.push('\\');
                        out.push(e as char);
                    }
                }
                i += 2;
                continue;
            }
            if c == b'"' {
                return Ok(TomlScalar::Str(out));
            }
            if c == b'\n' {
                return Err(ValErr::IllegalNewline);
            }
            out.push(c as char);
            i += 1;
        }
        return Err(ValErr::IllegalNewline);
    }
    if let Some(lit) = t.strip_prefix('\'') {
        if let Some(end) = lit.find('\'') {
            return Ok(TomlScalar::Str(lit[..end].to_string()));
        }
        return Err(ValErr::IllegalNewline);
    }
    if t.starts_with('{') {
        return Ok(TomlScalar::Other);
    }
    if t.starts_with('[') {
        return Ok(TomlScalar::Other);
    }
    let head: String = t
        .chars()
        .take_while(|c| !c.is_whitespace() && *c != '#')
        .collect();
    match head.as_str() {
        "true" => return Ok(TomlScalar::Bool(true)),
        "false" => return Ok(TomlScalar::Bool(false)),
        _ => {}
    }
    let cleaned = head.replace('_', "");
    if cleaned.parse::<i64>().is_ok() || cleaned.parse::<f64>().is_ok() {
        return Ok(TomlScalar::Other);
    }
    Err(ValErr::Invalid)
}

fn lookup_str<'a>(doc: &'a TomlDoc, key: &str) -> Option<&'a str> {
    match doc.scalars.get(key) {
        Some(TomlScalar::Str(s)) => Some(s),
        _ => None,
    }
}

fn is_true(doc: &TomlDoc, key: &str) -> bool {
    matches!(doc.scalars.get(key), Some(TomlScalar::Bool(true)))
}

/// U3：自有 crate 必须 unsafe_code = forbid（workspace 或 crate 级）。
fn check_cargo_lints(root: &Path) -> Vec<(PathBuf, &'static str, String)> {
    let mut problems: Vec<(PathBuf, &'static str, String)> = Vec::new();
    let tomls = cargo_tomls(root);
    if tomls.is_empty() {
        return problems;
    }
    let mut data: Vec<(PathBuf, TomlDoc)> = Vec::new();
    for p in tomls {
        match read_text_lossy(&p) {
            Ok(text) => match parse_toml(&text) {
                Ok(d) => data.push((p, d)),
                Err(e) => problems.push((p, "U3", format!("Cargo.toml 不可解析：{e}"))),
            },
            Err(e) => problems.push((p, "U3", format!("Cargo.toml 不可解析：{e}"))),
        }
    }
    let mut workspace_roots: Vec<PathBuf> = Vec::new();
    for (p, d) in &data {
        if !d.tables.contains("workspace") {
            continue;
        }
        if lookup_str(d, "workspace.lints.rust.unsafe_code") == Some("forbid") {
            workspace_roots.push(resolve_path(p.parent().unwrap_or(Path::new("."))));
        } else {
            problems.push((
                p.clone(),
                "U3",
                "workspace 缺 [workspace.lints.rust] unsafe_code = \"forbid\"".to_string(),
            ));
        }
    }
    for (p, d) in &data {
        if !d.tables.contains("package") {
            continue;
        }
        let has_lints = d.tables.contains("lints");
        if has_lints && is_true(d, "lints.workspace") {
            let here = resolve_path(p.parent().unwrap_or(Path::new(".")));
            if !workspace_roots.iter().any(|ws| under(&here, ws)) {
                problems.push((
                    p.clone(),
                    "U3",
                    "crate 继承 workspace lints，但 workspace 未设 forbid".to_string(),
                ));
            }
        } else {
            let lint = lookup_str(d, "lints.rust.unsafe_code");
            if lint != Some("forbid") {
                problems.push((
                    p.clone(),
                    "U3",
                    "crate 缺 [lints.rust] unsafe_code = \"forbid\"，也未 [lints] workspace = true"
                        .to_string(),
                ));
            }
        }
    }
    problems
}

fn resolve_path(p: &Path) -> PathBuf {
    let abs = if p.is_absolute() {
        p.to_path_buf()
    } else {
        std::env::current_dir()
            .unwrap_or_else(|_| PathBuf::from("."))
            .join(p)
    };
    let mut out = PathBuf::new();
    for c in abs.components() {
        match c {
            Component::CurDir => {}
            Component::ParentDir => {
                out.pop();
            }
            Component::Prefix(pre) => {
                let s = pre.as_os_str().to_string_lossy().to_uppercase();
                out.push(s);
            }
            other => out.push(other.as_os_str()),
        }
    }
    out
}

fn rel_posix(path: &Path, root: &Path) -> String {
    match path.strip_prefix(root) {
        Ok(r) => r
            .components()
            .filter_map(|c| match c {
                Component::Normal(s) => Some(s.to_string_lossy().into_owned()),
                _ => None,
            })
            .collect::<Vec<_>>()
            .join("/"),
        Err(_) => path.to_string_lossy().into_owned(),
    }
}

/// Python `str(Path)` 在 Windows 上统一用反斜杠（`Path("D:/x")` → `D:\x`）。
fn py_str(p: &Path) -> String {
    let s = p.to_string_lossy().into_owned();
    if cfg!(windows) {
        s.replace('/', "\\")
    } else {
        s
    }
}

#[derive(serde::Serialize)]
struct Hit {
    file: String,
    line: usize,
    kind: String,
    snippet: String,
}

#[derive(serde::Serialize)]
struct JsonOut {
    root: String,
    files: usize,
    cargo_tomls: usize,
    hits: Vec<Hit>,
}

fn run_check(root: &Path, as_json: bool) -> i32 {
    let files = list_rust_files(root);
    let mut hits: Vec<Hit> = Vec::new();
    let mut total = 0usize;
    for path in &files {
        for (line, kind, snippet) in scan_file(path) {
            total += 1;
            hits.push(Hit {
                file: rel_posix(path, root),
                line,
                kind: kind.to_string(),
                snippet: snippet.to_string(),
            });
        }
    }
    let cargo = check_cargo_lints(root);
    for (p, kind, msg) in cargo {
        total += 1;
        hits.push(Hit {
            file: rel_posix(&p, root),
            line: 0,
            kind: kind.to_string(),
            snippet: msg,
        });
    }
    let n_cargo = cargo_tomls(root).len();
    if as_json {
        let out = JsonOut {
            root: py_str(root),
            files: files.len(),
            cargo_tomls: n_cargo,
            hits,
        };
        pln!("{}", serde_json::to_string_pretty(&out).expect("json"));
    } else if total > 0 {
        for r in &hits {
            let loc = if r.line > 0 {
                format!("{}:{}", r.file, r.line)
            } else {
                r.file.clone()
            };
            pln!("[FAIL] {} {} {}", r.kind, loc, r.snippet);
        }
        pln!(
            "[FAIL] 第五十件：{} 处 Rust unsafe／allow(unsafe_code)／Cargo lint 缺失",
            total
        );
    } else {
        pln!(
            "[PASS] 第五十件：扫描 {} 个 .rs、{} 个 Cargo.toml；unsafe 0；allow(unsafe_code) 0；unsafe_code=forbid 全设",
            files.len(),
            n_cargo
        );
        if files.is_empty() {
            pln!("       （零态：本仓库当前无自有 Rust 源码；新增源码即受本门禁约束）");
        }
    }
    if total == 0 { 0 } else { 1 }
}

// ── selftest ─────────────────────────────────────────────────────────────
fn tmpdir(prefix: &str) -> PathBuf {
    let mut base = std::env::temp_dir();
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let pid = std::process::id();
    for k in 0..1000u32 {
        let name = format!("{prefix}{pid}_{nanos}_{k}");
        base.push(name);
        if fs::create_dir_all(&base).is_ok() {
            return base;
        }
        base.pop();
    }
    base
}

fn write_file(path: &Path, text: &str) {
    if let Some(parent) = path.parent() {
        let _ = fs::create_dir_all(parent);
    }
    let _ = fs::write(path, text);
}

fn selftest() -> i32 {
    let base = tmpdir("rust_unsafe_");
    let cases: [(&str, &str, i32); 10] = [
        ("safe.rs", "fn main() { let x = 1; }\n", 0),
        (
            "unsafe_block.rs",
            "fn main() { unsafe { let _ = 1; } }\n",
            1,
        ),
        ("unsafe_fn.rs", "unsafe fn f() {}\n", 1),
        (
            "unsafe_impl.rs",
            "struct X;\nunsafe impl Send for X {}\n",
            1,
        ),
        ("unsafe_trait.rs", "unsafe trait T {}\n", 1),
        ("unsafe_extern.rs", "unsafe extern \"C\" { fn f(); }\n", 1),
        ("allow.rs", "#[allow(unsafe_code)]\nfn f() {}\n", 1),
        ("comment.rs", "// unsafe\n/* unsafe */\nfn f() {}\n", 0),
        (
            "string.rs",
            "fn f() { let s = \"unsafe\"; let r = r#\"unsafe\"#; }\n",
            0,
        ),
        ("char.rs", "fn f() { let c = 'u'; }\n", 0),
    ];
    let mut passed = 0usize;
    for (name, text, want) in cases {
        let p = base.join(name);
        write_file(&p, text);
        let got = scan_file(&p).len();
        let ok = (got > 0) == (want > 0);
        pln!(
            "[{}] {} 期望{}，实得 {} 处",
            if ok { "PASS" } else { "FAIL" },
            name,
            if want > 0 { "命中" } else { "零命中" },
            got
        );
        if ok {
            passed += 1;
        }
    }
    // 目录级：零态与混合
    write_file(&base.join("nested").join("bad.rs"), "unsafe {}\n");
    let files = list_rust_files(&base);
    let total: usize = files.iter().map(|p| scan_file(p).len()).sum();
    let ok = total >= 1;
    pln!(
        "[{}] 目录扫描 命中 {} 处",
        if ok { "PASS" } else { "FAIL" },
        total
    );
    if ok {
        passed += 1;
    }

    // U3 Cargo lint：workspace forbid＋成员继承／缺省／缺继承／不可解析
    let cargo_case = |name: &str, root_text: &str, member_text: &str, want: bool| -> bool {
        let d = base.join(format!("cargo_{name}"));
        write_file(&d.join("Cargo.toml"), root_text);
        write_file(&d.join("crates").join("x").join("Cargo.toml"), member_text);
        write_file(
            &d.join("crates").join("x").join("src").join("lib.rs"),
            "pub fn f() {}\n",
        );
        let got = check_cargo_lints(&d).len();
        let ok = (got > 0) == want;
        pln!(
            "[{}] Cargo {} 期望{}，实得 {} 项",
            if ok { "PASS" } else { "FAIL" },
            name,
            if want { "有 U3" } else { "无 U3" },
            got
        );
        ok
    };
    let ws_ok = "[workspace]\nmembers = [\"crates/x\"]\n\n[workspace.lints.rust]\nunsafe_code = \"forbid\"\n";
    let ws_missing = "[workspace]\nmembers = [\"crates/x\"]\n";
    let member_ok = "[package]\nname = \"x\"\nversion = \"0.1.0\"\n\n[lints]\nworkspace = true\n";
    let member_missing = "[package]\nname = \"x\"\nversion = \"0.1.0\"\n";
    let table: [(&str, &str, &str, bool); 4] = [
        ("workspace+inherit", ws_ok, member_ok, false),
        ("workspace-missing", ws_missing, member_ok, true),
        ("member-missing", ws_ok, member_missing, true),
        ("malformed", "[workspace\n", member_ok, true),
    ];
    for (name, rt, mt, want) in table {
        if cargo_case(name, rt, mt, want) {
            passed += 1;
        }
    }
    let _ = fs::remove_dir_all(&base);
    let total_cases = 10 + 1 + 4;
    pln!(
        "[{}] selftest {}/{}",
        if passed == total_cases {
            "PASS"
        } else {
            "FAIL"
        },
        passed,
        total_cases
    );
    if passed == total_cases { 0 } else { 1 }
}

const HELP: &str = "usage: audit_rust_unsafe.py [-h] [--root ROOT] [--check] [--selftest] [--list]
                            [--json]

Rust 禁止 unsafe 门禁（第五十件）

options:
  -h, --help   show this help message and exit
  --root ROOT  仓库根；默认由脚本位置上溯 3 层
  --check      默认行为；显式指定亦兼容
  --selftest   正负夹具自检
  --list       列出扫描的 .rs
  --json       机器可读输出";

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut root_arg: Option<String> = None;
    let mut selftest_flag = false;
    let mut list_flag = false;
    let mut json_flag = false;
    let mut i = 0usize;
    while i < argv.len() {
        match argv[i].as_str() {
            "-h" | "--help" => {
                pln!("{HELP}");
                return Ok(ExitCode::SUCCESS);
            }
            "--root" => {
                i += 1;
                match argv.get(i) {
                    Some(v) => root_arg = Some(v.clone()),
                    None => {
                        epr!("audit_rust_unsafe.py: error: argument --root: expected one argument");
                        return Ok(ExitCode::from(2));
                    }
                }
            }
            "--check" => {}
            "--selftest" => selftest_flag = true,
            "--list" => list_flag = true,
            "--json" => json_flag = true,
            other => {
                epr!("{HELP}");
                epr!("audit_rust_unsafe.py: error: unrecognized arguments: {other}");
                return Ok(ExitCode::from(2));
            }
        }
        i += 1;
    }
    if selftest_flag {
        return Ok(ExitCode::from(selftest() as u8));
    }
    let target = match root_arg {
        Some(r) => resolve_path(Path::new(&r)),
        None => root.to_path_buf(),
    };
    if list_flag {
        for p in list_rust_files(&target) {
            pln!("{}", rel_posix(&p, &target));
        }
        return Ok(ExitCode::SUCCESS);
    }
    Ok(ExitCode::from(run_check(&target, json_flag) as u8))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn strips_comments_and_strings() {
        assert!(scan_text("// unsafe\nfn f() {}\n").is_empty());
        assert!(scan_text("/* unsafe */\n").is_empty());
        assert!(scan_text("let s = \"unsafe\";").is_empty());
        assert!(scan_text("let r = r#\"unsafe\"#;").is_empty());
        assert_eq!(scan_text("unsafe {}\n").len(), 1);
    }

    #[test]
    fn finds_allow_attr() {
        let hits = scan_text("#[allow(unsafe_code)]\nfn f() {}\n");
        assert_eq!(hits.len(), 1);
        assert_eq!(hits[0].1, "U2");
    }

    #[test]
    fn toml_minimal() {
        let d = parse_toml(
            "[workspace]\nmembers = [\"x\"]\n\n[workspace.lints.rust]\nunsafe_code = \"forbid\"\n",
        )
        .unwrap();
        assert!(d.tables.contains("workspace"));
        assert!(d.tables.contains("workspace.lints.rust"));
        assert_eq!(
            lookup_str(&d, "workspace.lints.rust.unsafe_code"),
            Some("forbid")
        );
        let e = parse_toml("[workspace\n").unwrap_err();
        assert_eq!(
            e.to_string(),
            "Expected ']' at the end of a table declaration (at line 1, column 11)"
        );
    }
}
