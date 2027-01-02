//! `dbtool audit-rule-modality` —— 第四十五件：条文用语（能愿动词）门禁
//! （替代 `audit_rule_modality.py`；只读）。
//!
//! 依据 GB/T 1.1-2020 附录 C 能愿动词四档与《流程规则/11-治理与体例裁定》§二：
//! 规则语料的要求型正文不应使用停用词 必须／不得／严禁／务必／禁止（应改 应／不应）。
//!
//! 适用面：`AGENTS.md`、`01-规则/**/*.md`、`02-操作手册/**/*.md`。
//! 豁免：标题行、引用行、表格行、裸列表项、追溯性叙述（历史／现行／既成／已废止）、
//! 行内代码与引号／书名号／直角引号／加粗标签内字面。
//!
//! `--diff [rev]` 只判相对 rev（默认 HEAD）的新增行；`--all` 全量只报不判。
//! 退出码：0 通过；1 有 FAIL；2 依赖或环境错误。
#![expect(
    clippy::print_stdout,
    clippy::print_stderr,
    reason = "CLI 工具正常输出"
)]

use anyhow::{Context, Result};
use regex::Regex;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};
use std::sync::OnceLock;

const STOP: [&str; 5] = ["必须", "不得", "严禁", "务必", "禁止"];
const SCOPE: [&str; 3] = [
    "AGENTS.md",
    "00-编纂规则与格式规范/01-规则",
    "00-编纂规则与格式规范/02-操作手册",
];

fn mask_res() -> &'static Vec<Regex> {
    static RES: OnceLock<Vec<Regex>> = OnceLock::new();
    RES.get_or_init(|| {
        vec![
            Regex::new(r"`[^`]*`").expect("inline code"),
            Regex::new(r"“[^”]*”").expect("curly quotes"),
            Regex::new(r"《[^》]*》").expect("book title"),
            // 直角引号 U+300C/D 与 U+300E/F 以转义书写，避免源内落禁符号。
            Regex::new(r"\x{300C}[^\x{300D}]*\x{300D}").expect("corner quote"),
            Regex::new(r"\x{300E}[^\x{300F}]*\x{300F}").expect("corner double quote"),
            Regex::new(r"\*\*[^*]*\*\*").expect("bold label"),
        ]
    })
}

fn bare_item_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"^\s*[-*+]\s+[^，。；：、！？（）()“”]{2,30}$").expect("bare item")
    })
}

fn mask(line: &str) -> String {
    let mut s = line.to_string();
    for rx in mask_res() {
        s = rx.replace_all(&s, "").to_string();
    }
    s
}

const DISPOSAL: [&str; 4] = ["历史", "现行", "既成", "已废止"];

fn violation(line: &str) -> Option<&'static str> {
    let s = line.trim_start();
    if s.starts_with('#') || s.starts_with('>') {
        return None;
    }
    if DISPOSAL.iter().any(|k| line.contains(k)) {
        return None;
    }
    if bare_item_re().is_match(line) {
        return None;
    }
    if s.starts_with('|') {
        return None;
    }
    let masked = mask(line);
    STOP.iter().find(|w| masked.contains(**w)).copied()
}

fn scan_text(text: &str) -> Vec<(usize, &'static str, String)> {
    let mut out = Vec::new();
    for (i, line) in text.split('\n').enumerate() {
        if let Some(w) = violation(line) {
            out.push((i + 1, w, line.trim().chars().take(100).collect()));
        }
    }
    out
}

fn collect_md(dir: &Path, base: &str, out: &mut Vec<(String, PathBuf)>) {
    let Ok(rd) = fs::read_dir(dir) else { return };
    let mut dirs = Vec::new();
    let mut files = Vec::new();
    for e in rd.flatten() {
        let name = e.file_name().to_string_lossy().into_owned();
        if e.file_type().is_ok_and(|t| t.is_dir()) {
            dirs.push(name);
        } else {
            files.push(name);
        }
    }
    dirs.sort();
    files.sort();
    for f in files {
        if f.ends_with(".md") {
            let rel = if base.is_empty() {
                f.clone()
            } else {
                format!("{base}/{f}")
            };
            out.push((rel, dir.join(&f)));
        }
    }
    for d in dirs {
        let rel = if base.is_empty() {
            d.clone()
        } else {
            format!("{base}/{d}")
        };
        collect_md(&dir.join(&d), &rel, out);
    }
}

fn scope_files(root: &Path) -> Vec<(String, PathBuf)> {
    let mut files: Vec<(String, PathBuf)> = Vec::new();
    for t in SCOPE {
        let p = root.join(t);
        if p.is_file() {
            let rel = t.to_string();
            files.push((rel, p));
        } else if p.exists() {
            let mut sub = Vec::new();
            collect_md(&p, "", &mut sub);
            sub.sort_by(|a, b| a.0.cmp(&b.0));
            // Python `sorted(p.rglob("*.md"))` 按绝对路径排序；补上相对前缀后按相对路径排序同序。
            for (name, path) in sub {
                files.push((format!("{t}/{name}"), path));
            }
        }
    }
    files
}

fn run_all(root: &Path) -> Result<u8> {
    let files = scope_files(root);
    let mut bad: Vec<(String, usize, &'static str, String)> = Vec::new();
    for (rel, path) in &files {
        let Ok(text) = fs::read_to_string(path) else {
            continue;
        };
        for (line, w, ctx) in scan_text(&text) {
            bad.push((rel.clone(), line, w, ctx));
        }
    }
    println!("条文用语门禁（第四十五件，全量巡检；只报不判）");
    println!("{}", "=".repeat(60));
    println!(
        "扫描 {} 件；提示 {} 条（--all 不作 FAIL，判据以 --diff 新增行为准）",
        files.len(),
        bad.len()
    );
    for (p, line, w, ctx) in bad.iter().take(80) {
        println!("  [{w}] {p}:{line} → {ctx}");
    }
    Ok(0)
}

fn run_diff(root: &Path, rev: &str) -> Result<u8> {
    let mut args: Vec<String> = vec![
        "diff".to_string(),
        "-U0".to_string(),
        rev.to_string(),
        "--".to_string(),
    ];
    args.extend(SCOPE.iter().map(|s| (*s).to_string()));
    let out = Command::new(exe_resolve::resolve("git"))
        .args(&args)
        .current_dir(root)
        .output()
        .context("git diff 启动失败")?;
    if !out.status.success() {
        eprintln!("{}", String::from_utf8_lossy(&out.stderr).trim());
        return Ok(2);
    }
    let text = String::from_utf8_lossy(&out.stdout);
    let mut cur: Option<String> = None;
    let mut bad: Vec<(String, &'static str, String)> = Vec::new();
    for line in text.split('\n') {
        if let Some(rest) = line.strip_prefix("+++ b/") {
            cur = Some(rest.to_string());
            continue;
        }
        let Some(c) = cur.as_deref() else { continue };
        if (!c.ends_with(".md")) || c.starts_with("00-编纂规则与格式规范/01-规则/脚本与命令/")
        {
            continue;
        }
        if line.starts_with('+') && !line.starts_with("+++") {
            let body = &line[1..];
            if let Some(w) = violation(body) {
                bad.push((c.to_string(), w, body.trim().chars().take(100).collect()));
            }
        }
    }
    println!("条文用语门禁（第四十五件，diff 模式）");
    println!("{}", "=".repeat(60));
    println!("相对 {rev} 的新增行：FAIL {} 条", bad.len());
    for (p, w, ctx) in bad.iter().take(80) {
        println!("  [{w}] {p} → {ctx}");
    }
    Ok(u8::from(!bad.is_empty()))
}

fn selftest() -> u8 {
    let cases: [(&str, Option<&str>, bool); 8] = [
        ("复核时应同时参照两份大纲，不得跳过。", Some("不得"), true),
        ("### 何时必须写 ADR", None, false),
        (
            "| 必须 | 应 | 引文、标准原文、书名与法规名称 |",
            None,
            false,
        ),
        ("改用 `必须` 以外的写法。", None, false),
        ("“必须”二字按引文原样保留。", None, false),
        ("- 根目录禁止生成新路径规则", None, false),
        ("- **禁止事项**：不应手改装配产物。", None, false),
        ("本节要求：每一批必须留痕。", Some("必须"), true),
    ];
    let mut ok = true;
    for (text, expect, should) in cases {
        let got = violation(text);
        let good = if should { got == expect } else { got.is_none() };
        if !good {
            println!("[selftest] FAIL：{text:?} 期望 {expect:?}，实得 {got:?}");
            ok = false;
        }
    }
    let td = std::env::temp_dir().join(format!(
        "rule_modality_selftest_{}_{}",
        std::process::id(),
        std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map_or(0, |d| d.as_nanos())
    ));
    let _ = fs::remove_dir_all(&td);
    let dir = td.join("00-编纂规则与格式规范/01-规则");
    if fs::create_dir_all(&dir).is_ok() {
        let f = dir.join("x.md");
        let body = "# 标题必须\n\n正文：不得跳过。\n";
        let _ = fs::write(&f, body);
        let hits = scan_text(body);
        if hits.iter().map(|h| h.1).collect::<Vec<_>>() != vec!["不得"] {
            println!("[selftest] FAIL：文件级扫描结果 {hits:?}");
            ok = false;
        }
    } else {
        ok = false;
    }
    let _ = fs::remove_dir_all(&td);
    println!("[selftest] {}", if ok { "PASS" } else { "FAIL" });
    u8::from(!ok)
}

pub fn run(root: &Path, all: bool, diff: Option<&str>, selftest_flag: bool) -> Result<ExitCode> {
    if selftest_flag {
        return Ok(ExitCode::from(selftest()));
    }
    let code = if let Some(rev) = diff {
        run_diff(root, rev)?
    } else {
        let _ = all;
        run_all(root)?
    };
    Ok(ExitCode::from(code))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn violations_and_exemptions() {
        assert_eq!(violation("本节要求：每一批必须留痕。"), Some("必须"));
        assert_eq!(violation("正文：不得跳过。"), Some("不得"));
        assert_eq!(violation("### 何时必须写 ADR"), None);
        assert_eq!(violation("| 必须 | 应 | 引文 |"), None);
        assert_eq!(violation("改用 `必须` 以外的写法。"), None);
        assert_eq!(violation("- 根目录禁止生成新路径规则"), None);
    }
}
