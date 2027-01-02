//! `dbtool guard-source-chars` —— 装配源字符守卫（批 45；替代 `guard_source_chars.py`）。
//!
//! 判据：装配源件（内容源、`assets/*`、`index.html`、`src/js/manifest.txt` 清单项）
//! 不得含直角引号 U+300C／U+300D、全角空格 U+3000、制表符 TAB、替换字符 U+FFFD，
//! 不得带 UTF-8 BOM；CRLF 仅提示不判失败（`core.autocrlf` 所致）。`--fix` 只把直角引号
//! 归一为中文弯引号，其余项只报不改。
//!
//! 用法：`[--fix] [--selftest]`。退出码 0 全部合规／1 存在问题。

use anyhow::Result;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

const FILES: [&str; 7] = [
    "data/outline.txt",
    "assets/doc.js",
    "assets/theme-preset.js",
    "assets/doc.css",
    "assets/modern.css",
    "assets/page.template.html",
    "index.html",
];

const BAD: [(&str, &str); 5] = [
    ("\u{300c}", "直角引号左 U+300C"),
    ("\u{300d}", "直角引号右 U+300D"),
    ("\u{3000}", "全角空格 U+3000"),
    ("\t", "制表符 TAB"),
    ("\u{fffd}", "替换字符 U+FFFD"),
];

/// 复刻 Python `str.splitlines()` 的行边界。
fn split_lines(s: &str) -> Vec<&str> {
    let mut out = Vec::new();
    let mut start = 0usize;
    let bytes = s.as_bytes();
    let mut i = 0usize;
    while i < bytes.len() {
        let b = bytes[i];
        let mut width = 0usize;
        if b == b'\r' {
            width = if i.saturating_add(1) < bytes.len() && bytes[i.saturating_add(1)] == b'\n' {
                2
            } else {
                1
            };
        } else if b == b'\n' || b == 0x0b || b == 0x0c || (0x1c..=0x1e).contains(&b) {
            width = 1;
        } else if b == 0xc2
            && i.saturating_add(1) < bytes.len()
            && bytes[i.saturating_add(1)] == 0x85
        {
            // U+0085 NEL
            width = 2;
        } else if b == 0xe2
            && i.saturating_add(2) < bytes.len()
            && bytes[i.saturating_add(1)] == 0x80
            && (bytes[i.saturating_add(2)] == 0xa8 || bytes[i.saturating_add(2)] == 0xa9)
        {
            // U+2028 LINE SEPARATOR / U+2029 PARAGRAPH SEPARATOR
            width = 3;
        }
        if width > 0 {
            out.push(&s[start..i]);
            i = i.saturating_add(width);
            start = i;
        } else {
            i = i.saturating_add(1);
        }
    }
    if start < bytes.len() {
        out.push(&s[start..]);
    }
    out
}

/// 单件判据（从 `run` 抽出以便 `--selftest` 机验）：返回（问题，提示）。
fn scan_bytes(raw: &[u8]) -> (Vec<String>, Vec<String>) {
    let s = String::from_utf8_lossy(raw);
    let mut issues: Vec<String> = Vec::new();
    let mut notes: Vec<String> = Vec::new();
    if raw.len() >= 3 && &raw[..3] == b"\xef\xbb\xbf" {
        issues.push("UTF-8 BOM".to_string());
    }
    let crlf = raw.windows(2).filter(|w| *w == b"\r\n").count();
    if crlf > 0 {
        notes.push(format!(
            "CRLF 换行 ×{crlf}（本地 autocrlf 所致，装配产物为 LF，无功能影响）"
        ));
    }
    for (ch, name) in BAD {
        let n = s.matches(ch).count();
        if n > 0 {
            issues.push(format!("{name} ×{n}"));
        }
    }
    (issues, notes)
}

fn selftest() -> Result<ExitCode> {
    let mut fails = 0usize;
    let mut check = |name: &str, cond: bool| {
        if cond {
            println!("  [PASS] {name}");
        } else {
            fails = fails.saturating_add(1);
            println!("  [FAIL] {name}");
        }
    };
    let (i, n) = scan_bytes("合规文本\n".as_bytes());
    check("正例无问题", i.is_empty() && n.is_empty());
    for (ch, name) in BAD {
        let text = format!("a{ch}b");
        let (i, _) = scan_bytes(text.as_bytes());
        check(&format!("检出 {name}"), !i.is_empty());
    }
    let (i, _) = scan_bytes(b"\xef\xbb\xbfok");
    check("检出 UTF-8 BOM", !i.is_empty());
    let (i, n) = scan_bytes(b"a\r\nb");
    check("CRLF 仅提示不判失败", i.is_empty() && !n.is_empty());
    if fails == 0 {
        println!("[PASS] guard-source-chars selftest 全过");
        Ok(ExitCode::from(0))
    } else {
        println!("[FAIL] guard-source-chars selftest 失败 {fails} 项");
        Ok(ExitCode::from(1))
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    if args.iter().any(|a| a == "--selftest") {
        return selftest();
    }
    let fix = args.iter().any(|a| a == "--fix");
    let base: PathBuf = root.join("05-卷册大纲").join("目录");

    let mut files: Vec<String> = FILES.iter().map(ToString::to_string).collect();

    // 143 批 wave5：行为层源件清单化——src/js 清单项入守卫面。
    let mf = base.join("src").join("js").join("manifest.txt");
    if mf.exists()
        && let Ok(content) = fs::read_to_string(&mf)
    {
        for ln in split_lines(&content) {
            let ln = ln.trim();
            if !ln.is_empty() && !ln.starts_with('#') {
                files.push(format!("src/js/{ln}"));
            }
        }
    }

    let mut bad_total = 0usize;
    for rel in &files {
        let p = base.join(rel);
        if !p.exists() {
            println!("  {rel:<28} 缺失");
            continue;
        }
        let raw = if let Ok(b) = fs::read(&p) {
            b
        } else {
            println!("  {rel:<28} 缺失");
            continue;
        };
        let s = String::from_utf8_lossy(&raw).into_owned();
        let (issues, notes) = scan_bytes(&raw);
        if issues.is_empty() {
            let suffix = if notes.is_empty() {
                String::new()
            } else {
                format!("  ｜ 提示：{}", notes.join(" ｜ "))
            };
            println!("  ✅ {rel:<26} 通过{suffix}");
        } else {
            bad_total = bad_total.saturating_add(1);
            println!("  🔴 {:<26} {}", rel, issues.join(" ｜ "));
            if fix && (s.contains('\u{300c}') || s.contains('\u{300d}')) {
                let s2 = s
                    .replace('\u{300c}', "\u{201c}")
                    .replace('\u{300d}', "\u{201d}");
                let _ = fs::write(&p, s2.as_bytes());
                println!("       → 已归一：直角引号 -> 中文弯引号");
            }
        }
    }
    println!();
    if bad_total == 0 {
        println!("守卫结论：全部源件字符合规（PASS）");
        Ok(ExitCode::from(0))
    } else {
        let state = if fix {
            "已按 --fix 归一引号"
        } else {
            "未修复"
        };
        println!("守卫结论：{bad_total} 个文件存在问题（{state}）");
        Ok(ExitCode::from(1))
    }
}
