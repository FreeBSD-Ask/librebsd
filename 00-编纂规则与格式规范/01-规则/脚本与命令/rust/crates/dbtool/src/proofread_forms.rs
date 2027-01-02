//! `dbtool audit-proofread-forms` —— 第四十四件：文档校对形式门禁
//! （替代 `audit_proofread_forms.py`；只读）。
//!
//! 依据 GB/T 15834-2011、GB/T 15835-2011、GB 3100-1993 §6.2.4、GB/T 3101-1993 §3.3.1
//! 与《图书校对工作基本规程》§6。判据：
//!   * P1 数值与单位符号之间缺一个半角空格（°／′／″ 例外）；
//!   * P2 多位数使用千分撇（应为千分空）；
//!   * P3 年份／数值区间使用 U+2013（应为一字线 U+2014）；
//!   * P4 “、以及”（“以及”前应为逗号）；
//!   * P5 省略号与“等／等等”并用；
//!   * P6 同形括号套用（只报告，不计 FAIL）。
//!
//! 默认只扫规则／治理文档（AGENTS.md＋规则＋操作手册＋工程决策与技术债）；
//! `--root` 可另指根，`--all` 附 P6 明细，`--json` 机器可读，`--selftest` 判据非空。
//! 退出码：0 通过；1 有 FAIL；2 无待审文件／路径错误。

use anyhow::{Context, Result, bail};
use regex::Regex;
use serde::Serialize;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

const UNITS: &str = "PB/s|TB/s|GB/s|MB/s|KB/s|PB|TB|GB|MB|KB|kW|MW|GW|W|mA|kV|mV|kJ|MJ|ms|µs|us|ns|kg|mg|MHz|GHz|kHz|Hz|mm|cm|km|mL";

const EXCLUDE_PARTS: [&str; 7] = [
    "旧大纲-20261023",
    "12-重构大纲书目述评",
    "03-文献下载",
    ".trae",
    "script",
    "node_modules",
    ".git",
];

fn p1_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(&format!(r"(\d+(?:\.\d+)?)({UNITS})")).expect("P1 regex"))
}

fn p2_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"\d{1,3}(?:,\d{3})+").expect("P2 regex"))
}

fn p3_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(
            r"[0-9A-Za-z\x{4e00}-\x{9fff}\x{00a7}]\x{2013}[0-9A-Za-z\x{4e00}-\x{9fff}\x{00a7}]",
        )
        .expect("P3 regex")
    })
}

fn p4_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"、以及").expect("P4 regex"))
}

fn p5_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"……等").expect("P5 regex"))
}

fn p6_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"（[^（）\n]*（[^（）\n]*）[^（）\n]*）").expect("P6 regex"))
}

fn fence_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^\s*(```+|~~~+)").expect("fence regex"))
}

fn mask_res() -> &'static Vec<Regex> {
    static RES: OnceLock<Vec<Regex>> = OnceLock::new();
    RES.get_or_init(|| {
        vec![
            Regex::new(r"`[^`]*`").expect("inline code"),
            Regex::new(r"“[^”]*”").expect("curly quotes"),
            Regex::new(r"《[^》]*》").expect("book title"),
            Regex::new(r"\x{300C}[^\x{300D}]*\x{300D}").expect("corner quote"),
            Regex::new(r"\x{300E}[^\x{300F}]*\x{300F}").expect("corner double quote"),
        ]
    })
}

fn url_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"https?://\S+").expect("url regex"))
}

fn is_word_char(c: char) -> bool {
    c.is_alphanumeric() || c == '_'
}

/// 把围栏代码、行内代码、URL 与 frontmatter 行替换为空行，保持行号。
fn mask(text: &str) -> Vec<String> {
    let lines: Vec<&str> = text.split('\n').collect();
    let mut out: Vec<String> = Vec::new();
    let mut in_fence = false;
    let mut in_front = false;
    for (i, line) in lines.iter().enumerate() {
        if i == 0 && line.trim() == "---" {
            in_front = true;
            out.push(String::new());
            continue;
        }
        if in_front {
            out.push(String::new());
            if line.trim() == "---" {
                in_front = false;
            }
            continue;
        }
        if fence_re().is_match(line) {
            in_fence = !in_fence;
            out.push(String::new());
            continue;
        }
        if in_fence {
            out.push(String::new());
            continue;
        }
        let mut s = line.to_string();
        for rx in mask_res() {
            s = rx.replace_all(&s, "").to_string();
        }
        s = url_re().replace_all(&s, "").to_string();
        out.push(s);
    }
    out
}

#[derive(Serialize, Clone, Debug)]
struct Finding {
    file: String,
    line: usize,
    col: usize,
    rule: String,
    message: String,
    text: String,
}

#[expect(clippy::too_many_arguments)]
fn push_finding(
    out: &mut Vec<Finding>,
    path_disp: &str,
    no: usize,
    line: &str,
    start: usize,
    end: usize,
    rule: &str,
    message: &str,
) {
    let col = line[..start].chars().count().saturating_add(1);
    let text: String = line[start..end].chars().take(60).collect();
    out.push(Finding {
        file: path_disp.to_string(),
        line: no,
        col,
        rule: rule.to_string(),
        message: message.to_string(),
        text,
    });
}

fn scan_file(path: &Path) -> Vec<Finding> {
    let Ok(text) = fs::read_to_string(path) else {
        return Vec::new();
    };
    let disp = path
        .to_string_lossy()
        .replace('/', std::path::MAIN_SEPARATOR_STR);
    let mut findings: Vec<Finding> = Vec::new();
    for (idx, line) in mask(&text).iter().enumerate() {
        let no = idx.saturating_add(1);
        // P1：数值＋单位（手工复刻 Python 前后环视）。
        for m in p1_re().captures_iter(line) {
            let whole = m.get(0).expect("whole match");
            let start = whole.start();
            let end = whole.end();
            let before_char = line[..start].chars().last();
            let two_before: Vec<char> = line[..start].chars().rev().take(2).collect();
            let next_char = line[end..].chars().next();
            let prev_ok = before_char.is_none_or(|c| !is_word_char(c) && !"/#._-".contains(c));
            let uplus_ok = !(two_before.len() == 2 && two_before[0] == '+' && two_before[1] == 'U');
            let next_ok = next_char.is_none_or(|c| !is_word_char(c) && !"./-".contains(c));
            if prev_ok && uplus_ok && next_ok {
                push_finding(
                    &mut findings,
                    &disp,
                    no,
                    line,
                    start,
                    end,
                    "P1",
                    "数值与单位符号之间应留一个半角空格",
                );
            }
        }
        // P2：千分撇（前后非词、非点）。
        for m in p2_re().find_iter(line) {
            let start = m.start();
            let end = m.end();
            let before = line[..start].chars().last();
            let next = line[end..].chars().next();
            let prev_ok = before.is_none_or(|c| !is_word_char(c) && c != '.');
            let next_ok = next.is_none_or(|c| !is_word_char(c));
            if prev_ok && next_ok {
                push_finding(
                    &mut findings,
                    &disp,
                    no,
                    line,
                    start,
                    end,
                    "P2",
                    "多位数应使用千分空，不用千分撇",
                );
            }
        }
        for m in p3_re().find_iter(line) {
            push_finding(
                &mut findings,
                &disp,
                no,
                line,
                m.start(),
                m.end(),
                "P3",
                "连接号（区间／起止／并列）应使用一字线 U+2014，不用 U+2013；引文保真除外",
            );
        }
        for m in p4_re().find_iter(line) {
            push_finding(
                &mut findings,
                &disp,
                no,
                line,
                m.start(),
                m.end(),
                "P4",
                "“以及”前应使用逗号，不用顿号",
            );
        }
        for m in p5_re().find_iter(line) {
            push_finding(
                &mut findings,
                &disp,
                no,
                line,
                m.start(),
                m.end(),
                "P5",
                "省略号不应与“等／等等”并用",
            );
        }
        for m in p6_re().find_iter(line) {
            push_finding(
                &mut findings,
                &disp,
                no,
                line,
                m.start(),
                m.end(),
                "P6",
                "同形括号套用（宜改用不同形式）",
            );
        }
    }
    findings
}

fn collect_md(dir: &Path, out: &mut Vec<PathBuf>) {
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
            out.push(dir.join(&f));
        }
    }
    for d in dirs {
        collect_md(&dir.join(&d), out);
    }
}

fn default_files(root: &Path) -> Vec<PathBuf> {
    let mut files = vec![root.join("AGENTS.md")];
    for sub in [
        "00-编纂规则与格式规范/01-规则",
        "00-编纂规则与格式规范/02-操作手册",
        "01-项目管理/02-工程决策与技术债",
    ] {
        let d = root.join(sub);
        if d.exists() {
            let mut sub_files = Vec::new();
            collect_md(&d, &mut sub_files);
            sub_files.sort();
            files.extend(sub_files);
        }
    }
    files
        .into_iter()
        .filter(|f| f.exists())
        .filter(|f| {
            let rel = f.to_string_lossy().replace('\\', "/");
            !EXCLUDE_PARTS.iter().any(|part| rel.contains(part))
        })
        .collect()
}

pub(crate) fn selftest() -> u8 {
    let td = std::env::temp_dir().join(format!(
        "proofread_{}_{}",
        std::process::id(),
        std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map_or(0, |d| d.as_nanos())
    ));
    let _ = fs::remove_dir_all(&td);
    let mut ok = true;
    let en = '\u{2013}';
    let bad = td.join("bad.md");
    let _ = fs::create_dir_all(&td);
    let bad_body = format!(
        "打开 5MB 文件，统计 19,468 条。\n`3,954` 与 `5MB` 与 `1993{en}2026` 与「19,468」。\n区间 1993{en}2026 年；卷段 V51{en}V56；条款 §四{en}§六。\n名单：甲、乙、以及丙。\n列表……等。\n嵌套（外层（内层）外层）。\n```\n5MB 19,468 1993{en}2026 、以及 ……等\n```\n"
    );
    let _ = fs::write(&bad, bad_body);
    let fsr = scan_file(&bad);
    let hits: Vec<&str> = fsr.iter().map(|f| f.rule.as_str()).collect();
    for code in ["P1", "P2", "P3", "P4", "P5", "P6"] {
        if !hits.contains(&code) {
            println!("[selftest] FAIL：{code} 未命中");
            ok = false;
        }
    }
    let in_code: Vec<&Finding> = fsr.iter().filter(|f| matches!(f.line, 2 | 7 | 8)).collect();
    if !in_code.is_empty() {
        println!("[selftest] FAIL：代码／行内代码未被豁免：{in_code:?}");
        ok = false;
    }
    let p3_count = fsr.iter().filter(|f| f.rule == "P3").count();
    if p3_count < 2 {
        println!("[selftest] FAIL：P3 未覆盖字母区间（命中 {p3_count} 处）");
        ok = false;
    }
    let good = td.join("good.md");
    let em = '\u{2014}';
    let good_body = format!(
        "打开 5 MB 文件，统计 19 468 条。\n区间 1993{em}2026 年；卷段 V51{em}V56；角度 30°；单位 20 ℃。\n名单：甲、乙，以及丙。\n列表等。\n文件名 5MB.txt 与版本 2.0.0、编号 1975-2026。\n书名 Hive {en} A 与“涉及 {en} 六”均属破折号，非区间。\n"
    );
    let _ = fs::write(&good, good_body);
    let gf = scan_file(&good);
    if !gf.is_empty() {
        println!("[selftest] FAIL：正样本误报：{gf:?}");
        ok = false;
    }
    let _ = fs::remove_dir_all(&td);
    println!("[selftest] {}", if ok { "PASS" } else { "FAIL" });
    u8::from(!ok)
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut scan_root: Option<String> = None;
    let mut all = false;
    let mut json = false;
    let mut selftest_flag = false;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--root" => {
                i = i.saturating_add(1);
                scan_root = Some(argv.get(i).context("--root 缺参数值")?.clone());
            }
            "--all" => all = true,
            "--json" => json = true,
            "--selftest" => selftest_flag = true,
            other => bail!("未知参数：{other}"),
        }
        i = i.saturating_add(1);
    }
    if selftest_flag {
        return Ok(ExitCode::from(selftest()));
    }
    let base: PathBuf = match scan_root {
        Some(r) => {
            let pb = PathBuf::from(r);
            if pb.is_absolute() { pb } else { root.join(pb) }
        }
        None => root.to_path_buf(),
    }
    .components()
    .collect();
    let files = default_files(&base);
    if files.is_empty() {
        eprintln!("未找到待审文件");
        return Ok(ExitCode::from(2));
    }
    let mut findings: Vec<Finding> = Vec::new();
    for f in &files {
        findings.extend(scan_file(f));
    }
    let fail: Vec<&Finding> = findings.iter().filter(|f| f.rule != "P6").collect();
    let info: Vec<&Finding> = findings.iter().filter(|f| f.rule == "P6").collect();
    if json {
        #[derive(Serialize)]
        struct Out<'a> {
            files: usize,
            fail: Vec<&'a Finding>,
            info: Vec<&'a Finding>,
        }
        let out = Out {
            files: files.len(),
            fail: fail.clone(),
            info,
        };
        println!("{}", serde_json::to_string_pretty(&out)?);
    } else {
        println!("文档校对形式门禁（第四十四件）");
        println!("{}", "=".repeat(60));
        println!(
            "扫描 {} 件；FAIL {} 条；P6 只报告 {} 条",
            files.len(),
            fail.len(),
            info.len()
        );
        for f in fail.iter().take(80) {
            println!(
                "  [{}] {}:{}:{} {} → {}",
                f.rule, f.file, f.line, f.col, f.message, f.text
            );
        }
        if all {
            for f in info.iter().take(80) {
                println!("  [P6] {}:{}:{} {}", f.file, f.line, f.col, f.message);
            }
        }
    }
    Ok(ExitCode::from(u8::from(!fail.is_empty())))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn p1_context_rules() {
        let re = |s: &str| {
            p1_re()
                .captures_iter(s)
                .filter(|m| {
                    let w = m.get(0).unwrap();
                    let before = s[..w.start()].chars().last();
                    let two: Vec<char> = s[..w.start()].chars().rev().take(2).collect();
                    let next = s[w.end()..].chars().next();
                    before.is_none_or(|c| !is_word_char(c) && !"/#._-".contains(c))
                        && !(two.len() == 2 && two[0] == '+' && two[1] == 'U')
                        && next.is_none_or(|c| !is_word_char(c) && !"./-".contains(c))
                })
                .count()
        };
        assert_eq!(re("打开 5MB 文件"), 1);
        assert_eq!(re("U+5MB"), 0);
        assert_eq!(re("文件名 5MB.txt"), 0);
        assert_eq!(re("统计 19,468 条"), 0);
    }

    #[test]
    fn mask_skips_fences_and_inline() {
        let t = "---\ntitle: x\n---\n5MB\n`5MB`\n```\n5MB\n```\n";
        let m = mask(t);
        assert!(m[3].contains("5MB"));
        assert!(!m[4].contains("5MB"));
        assert!(!m[6].contains("5MB"));
    }
}
