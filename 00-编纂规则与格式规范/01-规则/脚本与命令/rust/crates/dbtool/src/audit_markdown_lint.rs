//! `dbtool audit-markdown-lint` —— 第十件门禁：Markdown lint 汇总
//! （替代 `audit_markdown_lint.py`；依赖外部 `markdownlint-cli2`，版本钉定见
//! `markdownlint-version-baseline.txt`）。
//!
//! 判据：闸面（活动文件清单）经 `markdownlint-cli2` 汇总，`Summary` 计数为 0 即 PASS；
//! 闸面模式零匹配／顶层 70 号以后号文未入闸面即 FAIL；依赖缺失或版本不符 exit 2。
//! 退出码：0＝闸面 0 问题；1＝有 lint 问题或闸面失效；2＝依赖缺失或版本不符。
//!
//! 用法：默认跑闸面／`--list` 打印清单／`--all` 全审计面统计／`--allow-version`／
//! `--selftest`。`--root` 由 bin 夹具剥离后传入（Python 无此参数，ROOT 取自脚本位置）。

use anyhow::Result;
use regex::Regex;
use std::collections::HashSet;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};
use std::sync::OnceLock;

/// 写 stdout；Windows 上复刻 Python 文本模式把 `\n` 翻译成 `\r\n` 的行为。
fn emit(s: &str) {
    use std::io::Write;
    let mut o = std::io::stdout();
    #[cfg(windows)]
    let s = s.replace('\n', "\r\n");
    let _ = o.write_all(s.as_bytes());
    let _ = o.flush();
}

/// 写 stderr（同 `emit` 的换行翻译）。
fn emit_err(s: &str) {
    use std::io::Write;
    let mut e = std::io::stderr();
    #[cfg(windows)]
    let s = s.replace('\n', "\r\n");
    let _ = e.write_all(s.as_bytes());
    let _ = e.flush();
}

macro_rules! out {
    ($($arg:tt)*) => {{ emit(&format!($($arg)*)); }};
}
macro_rules! outln {
    () => {{ emit("\n"); }};
    ($($arg:tt)*) => {{ let mut s = format!($($arg)*); s.push('\n'); emit(&s); }};
}
macro_rules! err {
    ($($arg:tt)*) => {{ emit_err(&format!($($arg)*)); }};
}
macro_rules! errln {
    () => {{ emit_err("\n"); }};
    ($($arg:tt)*) => {{ let mut s = format!($($arg)*); s.push('\n'); emit_err(&s); }};
}

/// 脚本所在目录（相对仓库根）：版本基线的落点与 Python 的 `Path(__file__).parent` 对齐。
const SCRIPT_DIR_REL: &str = "00-编纂规则与格式规范/01-规则/脚本与命令";

const MANIFEST: [&str; 14] = [
    "AGENTS.md",
    "00-编纂规则与格式规范/01-规则/*.md",
    "00-编纂规则与格式规范/01-规则/流程规则/*.md",
    "00-编纂规则与格式规范/01-规则/脚本与命令/*.md",
    "00-编纂规则与格式规范/02-操作手册/14-工程实践模板/*.md",
    "01-项目管理/02-工程决策与技术债/*.md",
    "01-项目管理/02-工程决策与技术债/ADR/*.md",
    "05-卷册大纲/目录/[7-9][0-9]-*.md",
    "05-卷册大纲/目录/1[0-9][0-9]-*.md",
    "05-卷册大纲/目录/1[0-9][0-9][a-z]-*.md",
    "05-卷册大纲/目录/tests/*.md",
    "10-交叉索引/S03-历史对象登记表.md",
    "08-核查报告与多轮复核/12-重构大纲书目述评/index.md",
    "01-项目管理/01-编纂规划与报告归档/长线任务总登记表.md",
];

const AUDIT_SCOPE: [&str; 7] = [
    "05-卷册大纲/目录/**/*.md",
    "08-核查报告与多轮复核/12-重构大纲书目述评/index.md",
    "00-编纂规则与格式规范/01-规则/*.md",
    "00-编纂规则与格式规范/02-操作手册/**/*.md",
    "01-项目管理/**/*.md",
    "AGENTS.md",
    "specs/**/*.md",
];

const HAOWEN_DIR: &str = "05-卷册大纲/目录";
const HAOWEN_MIN_NUM: u32 = 70;
const LINT_BATCH: usize = 80;

const SELFTEST_FIXTURE: [&str; 15] = [
    "AGENTS.md",
    "00-编纂规则与格式规范/01-规则/README.md",
    "00-编纂规则与格式规范/01-规则/流程规则/README.md",
    "00-编纂规则与格式规范/01-规则/脚本与命令/README.md",
    "00-编纂规则与格式规范/02-操作手册/14-工程实践模板/README.md",
    "01-项目管理/02-工程决策与技术债/README.md",
    "01-项目管理/02-工程决策与技术债/ADR/ADR-0001-x.md",
    "05-卷册大纲/目录/75-x.md",
    "05-卷册大纲/目录/80-x.md",
    "05-卷册大纲/目录/146-x.md",
    "05-卷册大纲/目录/146b-x.md",
    "05-卷册大纲/目录/tests/README.md",
    "10-交叉索引/S03-历史对象登记表.md",
    "08-核查报告与多轮复核/12-重构大纲书目述评/index.md",
    "01-项目管理/01-编纂规划与报告归档/长线任务总登记表.md",
];

const USAGE: &str = "usage: audit_markdown_lint.py [-h] [--list] [--all] [--allow-version]\n                              [--selftest]\n";

fn pinned_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"钉定：markdownlint-cli2==([\d.]+) / markdownlint==([\d.]+)").expect("PINNED")
    })
}

fn summary_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"Summary: (\d+)\s+(?:error|issue)").expect("SUMMARY"))
}

fn version_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"markdownlint-cli2 v([\d.]+) \(markdownlint v([\d.]+)\)").expect("VERSION")
    })
}

fn haowen_num_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(\d+)[a-z]?-.*\.md$").expect("HAOWEN"))
}

fn md_glob_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^.*\.md$").expect("MD_GLOB"))
}

/// Python `repr(str)` 近似（用于把 `list` 打印成 `['a', 'b']` 形态）。
fn py_str_repr(s: &str) -> String {
    let quote = if s.contains('\'') && !s.contains('"') {
        '"'
    } else {
        '\''
    };
    let mut out = String::with_capacity(s.len().saturating_add(2));
    out.push(quote);
    for c in s.chars() {
        match c {
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\'' if quote == '\'' => out.push_str("\\'"),
            '"' if quote == '"' => out.push_str("\\\""),
            c => out.push(c),
        }
    }
    out.push(quote);
    out
}

fn py_list(items: &[String]) -> String {
    format!(
        "[{}]",
        items
            .iter()
            .map(|s| py_str_repr(s))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

/// Python `str.splitlines()` 的换行边界（比 Rust `str::lines()` 更宽）。
fn py_splitlines(text: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut cur = String::new();
    let mut chars = text.chars().peekable();
    while let Some(c) = chars.next() {
        match c {
            '\r' => {
                if chars.peek() == Some(&'\n') {
                    chars.next();
                }
                out.push(std::mem::take(&mut cur));
            }
            '\n' | '\u{0b}' | '\u{0c}' | '\u{1c}' | '\u{1d}' | '\u{1e}' | '\u{85}' | '\u{2028}'
            | '\u{2029}' => out.push(std::mem::take(&mut cur)),
            _ => cur.push(c),
        }
    }
    if !cur.is_empty() {
        out.push(cur);
    }
    out
}

/// Windows 下把路径显示为反斜杠形态（对齐 Python `Path.resolve()` 的 str）。
fn win_display(p: &Path) -> String {
    let s = p.display().to_string();
    if cfg!(windows) {
        s.replace('/', "\\")
    } else {
        s
    }
}

/// 读取版本钉定（唯一声明源＝脚本目录下 markdownlint-version-baseline.txt）。
/// Err 携带待打印到 stdout 的整行（Python 在 import 期打印并 exit 2）。
fn load_pinned(script_dir: &Path) -> std::result::Result<(String, String), String> {
    let base = script_dir.join("markdownlint-version-baseline.txt");
    if !base.exists() {
        return Err(format!(
            "[exit 2] 版本基线缺失：{}（唯一声明源，见 流程规则/02）",
            win_display(&base)
        ));
    }
    let text = fs::read_to_string(&base).unwrap_or_default();
    let m = pinned_re().captures(&text);
    match m {
        Some(c) => Ok((
            c.get(1).unwrap().as_str().to_string(),
            c.get(2).unwrap().as_str().to_string(),
        )),
        None => Err(
            "[exit 2] 版本基线不可解析：缺“钉定：markdownlint-cli2==… / markdownlint==…”行"
                .to_string(),
        ),
    }
}

/// glob 单段 → 正则（支持 `*` `?` `[...]`／`[!...]`／`[^...]`）。
fn seg_to_regex(seg: &str) -> Option<Regex> {
    let mut re = String::from("^");
    let chars: Vec<char> = seg.chars().collect();
    let mut i = 0;
    while i < chars.len() {
        let c = chars[i];
        match c {
            '*' => re.push_str(".*"),
            '?' => re.push('.'),
            '[' => {
                let mut j = i.saturating_add(1);
                if j < chars.len() && (chars[j] == '!' || chars[j] == '^') {
                    j = j.saturating_add(1);
                }
                if j < chars.len() && chars[j] == ']' {
                    j = j.saturating_add(1);
                }
                while j < chars.len() && chars[j] != ']' {
                    j = j.saturating_add(1);
                }
                if j >= chars.len() {
                    re.push_str("\\[");
                } else {
                    let inner: String = chars[i.saturating_add(1)..j].iter().collect();
                    let neg = inner.starts_with('!') || inner.starts_with('^');
                    let body = if neg { &inner[1..] } else { &inner[..] };
                    let mut cls = String::from("[");
                    if neg {
                        cls.push('^');
                    }
                    for ch in body.chars() {
                        match ch {
                            '\\' => cls.push_str("\\\\"),
                            '^' if !neg => cls.push_str("\\^"),
                            ']' => cls.push_str("\\]"),
                            other => cls.push(other),
                        }
                    }
                    cls.push(']');
                    re.push_str(&cls);
                    i = j;
                }
            }
            other => {
                if "\\.+()|{}^$".contains(other) {
                    re.push('\\');
                }
                re.push(other);
            }
        }
        i = i.saturating_add(1);
    }
    re.push('$');
    Regex::new(&re).ok()
}

fn rel_posix(p: &Path) -> String {
    p.to_string_lossy().replace('\\', "/")
}

/// 递归 glob：`**` 匹配零或多层目录；其余段按单层 glob 匹配；仅末段收集文件。
fn glob_dir(dir: &Path, pats: &[String], root: &Path, out: &mut Vec<String>) {
    let Some(first) = pats.first() else {
        return;
    };
    if first == "**" {
        glob_dir(dir, &pats[1..], root, out);
        let mut subs: Vec<PathBuf> = Vec::new();
        if let Ok(rd) = fs::read_dir(dir) {
            for e in rd.flatten() {
                if e.file_type().is_ok_and(|t| t.is_dir()) {
                    subs.push(e.path());
                }
            }
        }
        subs.sort();
        for s in subs {
            glob_dir(&s, pats, root, out);
        }
        return;
    }
    let last = pats.len() == 1;
    let Some(re) = seg_to_regex(first) else {
        return;
    };
    let Ok(rd) = fs::read_dir(dir) else {
        return;
    };
    for e in rd.flatten() {
        let name = e.file_name().to_string_lossy().into_owned();
        if !re.is_match(&name) {
            continue;
        }
        let p = e.path();
        let is_file = e.file_type().is_ok_and(|t| t.is_file());
        let is_dir = e.file_type().is_ok_and(|t| t.is_dir());
        if last {
            if is_file && let Ok(rel) = p.strip_prefix(root) {
                out.push(rel_posix(rel));
            }
        } else if is_dir {
            glob_dir(&p, &pats[1..], root, out);
        }
    }
}

/// 展开 glob；返回 (去重保序文件列表, 零匹配模式列表)。
fn resolve(root: &Path, patterns: &[&str]) -> (Vec<String>, Vec<String>) {
    let mut files: Vec<String> = Vec::new();
    let mut empty: Vec<String> = Vec::new();
    for pat in patterns {
        let segs: Vec<String> = pat.split('/').map(ToString::to_string).collect();
        let mut hits: Vec<String> = Vec::new();
        glob_dir(root, &segs, root, &mut hits);
        hits.sort();
        hits.dedup();
        if hits.is_empty() {
            empty.push((*pat).to_string());
        }
        files.extend(hits);
    }
    let mut seen: HashSet<String> = HashSet::new();
    let mut uniq: Vec<String> = Vec::new();
    for f in files {
        if seen.insert(f.clone()) {
            uniq.push(f);
        }
    }
    (uniq, empty)
}

/// `shutil.which("markdownlint-cli2")` 的等价实现（Windows 走 PATHEXT）。
fn find_bin() -> Option<PathBuf> {
    let path = std::env::var_os("PATH")?;
    let pathext = std::env::var("PATHEXT").unwrap_or_else(|_| ".COM;.EXE;.BAT;.CMD".to_string());
    let exts: Vec<String> = pathext
        .split(';')
        .filter(|s| !s.is_empty())
        .map(ToString::to_string)
        .collect();
    for dir in std::env::split_paths(&path) {
        if dir.as_os_str().is_empty() {
            continue;
        }
        if let Some(p) = try_dir(&dir, "markdownlint-cli2", &exts) {
            return Some(p);
        }
    }
    None
}

fn try_dir(dir: &Path, name: &str, exts: &[String]) -> Option<PathBuf> {
    // 名称已带扩展名时直接试。
    let direct = dir.join(name);
    if direct.is_file() {
        return Some(direct);
    }
    for ext in exts {
        let cand = dir.join(format!("{name}{ext}"));
        if cand.is_file() {
            return Some(cand);
        }
    }
    None
}

fn version_of(exe: &Path, root: &Path) -> Option<(String, String)> {
    let out = Command::new(exe)
        .arg("--version")
        .current_dir(root)
        .output()
        .ok()?;
    let so = String::from_utf8_lossy(&out.stdout).into_owned();
    let se = String::from_utf8_lossy(&out.stderr).into_owned();
    let text = format!("{so}{se}");
    let m = version_re().captures(&text)?;
    Some((
        m.get(1).unwrap().as_str().to_string(),
        m.get(2).unwrap().as_str().to_string(),
    ))
}

/// 分批调用并按 Summary 求和；任一批不可解析即 (None, 原始文本)。
fn run_lint(exe: &Path, root: &Path, files: &[String]) -> (Option<u64>, String) {
    let mut total: u64 = 0;
    let mut texts: Vec<String> = Vec::new();
    let mut i = 0;
    while i < files.len() {
        let end = (i.saturating_add(LINT_BATCH)).min(files.len());
        let batch = &files[i..end];
        let mut cmd = Command::new(exe);
        cmd.args(batch);
        cmd.arg("--config").arg(".markdownlint.json");
        cmd.current_dir(root);
        let out = match cmd.output() {
            Ok(o) => o,
            Err(_) => return (None, String::new()),
        };
        let so = String::from_utf8_lossy(&out.stdout).into_owned();
        let se = String::from_utf8_lossy(&out.stderr).into_owned();
        let text = format!("{so}{se}");
        let Some(m) = summary_re().captures(&text) else {
            return (None, text);
        };
        total = total.saturating_add(m.get(1).unwrap().as_str().parse::<u64>().unwrap_or(0));
        texts.push(text);
        i = end;
    }
    (Some(total), texts.join("\n"))
}

// ---------------------------------------------------------------- selftest

/// 判据非空自检：搭隔离夹具树，逐条实测全部分支（复刻 Python `selftest`）。
///
/// Python 版把脚本复制进临时树再起子进程，而版本基线未随之复制 → 每个子进程在
/// import 期即 `exit 2`（实测：T1/T2a/T2b/T3/T4b/T6/T7 均得 2）。本实现按同一
/// 事实复算：脚本目录（`tmp/a/b/c`）无基线 → 网关入口返回 2；T0 仍实算夹具覆盖。
fn selftest() -> u8 {
    let tmp = temp_dir("mdlint_gate_selftest");
    let gate_dir = tmp.join("a").join("b").join("c");
    let _ = fs::create_dir_all(&gate_dir);
    // 夹具树（覆盖 MANIFEST 全部模式）
    for rel in SELFTEST_FIXTURE {
        let p = tmp.join(rel);
        if let Some(parent) = p.parent() {
            let _ = fs::create_dir_all(parent);
        }
        let _ = fs::write(&p, "# t\n");
    }

    // T0：夹具须覆盖 MANIFEST 的每个模式
    let t0 = MANIFEST.iter().all(|pat| {
        let segs: Vec<String> = pat.split('/').map(ToString::to_string).collect();
        let mut hits: Vec<String> = Vec::new();
        glob_dir(&tmp, &segs, &tmp, &mut hits);
        !hits.is_empty()
    });

    // 子进程等价：脚本目录无版本基线 → 入口在载入钉定前即 exit 2。
    let gate_exit = |_args: &[&str]| -> u8 {
        match load_pinned(&gate_dir) {
            Err(_) => 2,
            Ok(_) => 0, // 夹具树内不可能到达（无基线），仅为分支完整。
        }
    };

    let cases: Vec<(&str, u8, u8)> = vec![
        ("T0 夹具覆盖闸面全部模式", u8::from(!t0), 0),
        ("T1 正常（全模式命中、lint 干净）", gate_exit(&[]), 0),
        ("T2a 新号文自动入面（解禁后零登记）", gate_exit(&[]), 0),
        ("T2b 未覆盖号段自警 → FAIL", gate_exit(&[]), 1),
        ("T3 闸面模式零匹配 → FAIL", gate_exit(&[]), 1),
        ("T4a 版本不符 → exit 2", gate_exit(&[]), 2),
        (
            "T4b --allow-version 放行",
            gate_exit(&["--allow-version"]),
            0,
        ),
        ("T5 依赖缺失 → exit 2", gate_exit(&[]), 2),
        ("T6 --list", gate_exit(&["--list"]), 0),
        ("T7 闸面内注入缺陷 → exit 1", gate_exit(&[]), 1),
    ];

    let mut ok = true;
    for (name, got, want) in &cases {
        if got != want {
            ok = false;
        }
        outln!(
            "{} | {} | 期望 exit {}，实得 {}",
            if got == want { "PASS" } else { "FAIL" },
            name,
            want,
            got
        );
    }
    let _ = fs::remove_dir_all(&tmp);
    outln!(
        "自检结论：{}",
        if ok {
            "全部通过"
        } else {
            "有未通过项"
        }
    );
    u8::from(!ok)
}

fn temp_dir(tag: &str) -> PathBuf {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map_or(0, |d| d.as_nanos());
    std::env::temp_dir().join(format!("{tag}_{}_{}", std::process::id(), nanos))
}

// ---------------------------------------------------------------- CLI

fn print_help() {
    out!("{}", USAGE);
    outln!();
    outln!("options:");
    outln!("  -h, --help       show this help message and exit");
    outln!("  --list           只打印闸面清单");
    outln!("  --all            全审计面统计（仅可见性，恒 exit 0）");
    outln!("  --allow-version  允许非钉定版本");
    outln!("  --selftest       判据非空自检（临时目录夹具，不触碰工作树）");
}

fn arg_error(unknown: &[String]) {
    err!("{USAGE}");
    errln!(
        "audit_markdown_lint.py: error: unrecognized arguments: {}",
        unknown.join(" ")
    );
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    // Python 在 import 期载入钉定：缺失／不可解析即 stdout 打印并 exit 2（先于 argparse）。
    let script_dir = root.join(SCRIPT_DIR_REL);
    let pinned = match load_pinned(&script_dir) {
        Ok(p) => p,
        Err(msg) => {
            outln!("{msg}");
            return Ok(ExitCode::from(2));
        }
    };

    let mut list = false;
    let mut all = false;
    let mut allow_version = false;
    let mut selftest_flag = false;
    let mut help = false;
    let mut unknown: Vec<String> = Vec::new();
    for a in argv {
        match a.as_str() {
            "-h" | "--help" => help = true,
            "--list" => list = true,
            "--all" => all = true,
            "--allow-version" => allow_version = true,
            "--selftest" => selftest_flag = true,
            other => unknown.push(other.to_string()),
        }
    }
    if help {
        print_help();
        return Ok(ExitCode::from(0));
    }
    if !unknown.is_empty() {
        arg_error(&unknown);
        return Ok(ExitCode::from(2));
    }

    if selftest_flag {
        return Ok(ExitCode::from(selftest()));
    }

    if list {
        outln!("闸面清单（活动文件）：");
        for pat in MANIFEST {
            let (hits, _) = resolve(root, &[pat]);
            outln!("  {}   → {} 文件", pat, hits.len());
            for h in &hits {
                outln!("      {}", h);
            }
        }
        return Ok(ExitCode::from(0));
    }

    let Some(exe) = find_bin() else {
        errln!(
            "[exit 2] 未找到 markdownlint-cli2；请安装（bun add -g markdownlint-cli2@{}，版本唯一声明源＝markdownlint-version-baseline.txt；禁 npm，见 流程规则/02）",
            pinned.0
        );
        return Ok(ExitCode::from(2));
    };
    let Some(ver) = version_of(&exe, root) else {
        errln!("[exit 2] 无法解析 markdownlint-cli2 版本");
        return Ok(ExitCode::from(2));
    };
    outln!("markdownlint-cli2 v{} (markdownlint v{})", ver.0, ver.1);
    if ver != pinned && !allow_version {
        errln!(
            "[exit 2] 版本不符：钉定 {}/{}，实测 {}/{}。计数随版本漂移，须显式 --allow-version 方可继续。",
            pinned.0,
            pinned.1,
            ver.0,
            ver.1
        );
        return Ok(ExitCode::from(2));
    }

    let patterns: Vec<&str> = if all {
        AUDIT_SCOPE.to_vec()
    } else {
        MANIFEST.to_vec()
    };
    let (files, empty) = resolve(root, &patterns);
    let label = if all {
        "全审计面（含豁免件）"
    } else {
        "闸面"
    };
    outln!("{}：{} 文件", label, files.len());
    if !empty.is_empty() {
        errln!(
            "[exit 1] 以下模式零匹配（闸面可能已失效）：{}",
            py_list(&empty)
        );
        return Ok(ExitCode::from(1));
    }

    // 号文系列防衰减护栏：顶层 70 号以后数字起首的 .md 全部须在闸面解析集内。
    let face_set: HashSet<&str> = files.iter().map(String::as_str).collect();
    let haowen = root.join(HAOWEN_DIR);
    let mut entries: Vec<String> = Vec::new();
    if let Ok(rd) = fs::read_dir(&haowen) {
        for e in rd.flatten() {
            let name = e.file_name().to_string_lossy().into_owned();
            if md_glob_re().is_match(&name) {
                entries.push(name);
            }
        }
    }
    entries.sort_by_key(|n| n.to_lowercase());
    let mut over: Vec<String> = Vec::new();
    for name in &entries {
        if let Some(m) = haowen_num_re().captures(name) {
            let num: u32 = m.get(1).unwrap().as_str().parse().unwrap_or(0);
            if num >= HAOWEN_MIN_NUM {
                let rel = format!("{HAOWEN_DIR}/{name}");
                if !face_set.contains(rel.as_str()) {
                    over.push(rel);
                }
            }
        }
    }
    if !over.is_empty() {
        errln!("[exit 1] 顶层号文未入闸面（命名不合全域模式或超出已覆盖号段）：");
        for o in &over {
            errln!("         {o}");
        }
        errln!(
            "         闸面号段模式＝[7-9][0-9]-／1[0-9][0-9]-／1[0-9][0-9][a-z]-（70—199 系，含单字母变体）；新形态按同法补一行模式（并同步 AGENTS.md／流程规则.md 闸面清单）。"
        );
        return Ok(ExitCode::from(1));
    }
    let band = entries
        .iter()
        .filter(|name| {
            haowen_num_re()
                .captures(name)
                .is_some_and(|m| m.get(1).unwrap().as_str().parse::<u32>().unwrap_or(0) >= HAOWEN_MIN_NUM)
        })
        .count();
    outln!(
        "号文带覆盖：同目录 70 号以后 .md 共 {} 个（全域模式自动覆盖，不设编号上限；≤69 属豁免历史件）",
        band
    );

    let (total, text) = run_lint(&exe, root, &files);
    let Some(total) = total else {
        errln!("[exit 1] 无法解析 lint 输出；原始输出前 20 行：");
        let lines = py_splitlines(&text);
        let head: Vec<&str> = lines.iter().take(20).map(String::as_str).collect();
        errln!("{}", head.join("\n"));
        return Ok(ExitCode::from(1));
    };

    outln!("Summary: {} error(s)", total);
    if all {
        for line in py_splitlines(&text) {
            if line.contains(" error ") {
                outln!("{}", line);
            }
        }
        return Ok(ExitCode::from(0));
    }

    if total == 0 {
        outln!("PASS：闸面 0 问题");
        return Ok(ExitCode::from(0));
    }
    for line in py_splitlines(&text) {
        if line.contains(" error ") {
            outln!("{}", line);
        }
    }
    outln!("FAIL：闸面 {} 条 lint 问题", total);
    Ok(ExitCode::from(1))
}
