//! `dbtool audit-sequence-continuity` —— 第三件：目录页节号／章号连续性＋述评恒末
//! （替代 `audit_sequence_continuity.py`；只读）。
//!
//! 按 h3 章锚点切章（至下一章锚点／文末），四维审计：
//!   1. 章内节号须为 N.1…N.k 且按文档序严格递增；
//!   2. 节号前段须与所在章章号一致（无他章节混入）；
//!   3. 每卷章号须为 1…k 连续；
//!   4. 「本章书目述评」恒居章末（ykla 规则 2026-09-10）。
//!
//! 退出码：0＝0 问题；1＝有问题（列清单）。默认对象
//! `05-卷册大纲/目录/index.html`；`--file` 可指定；`--selftest` 跑内置正负例夹具。

use anyhow::{Context, Result, bail};
use regex::Regex;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

fn anchor_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r#"<h3 class="chapter"[^>]*>第 (\d+) 章[^<]*"#).expect("anchor regex")
    })
}

fn sec_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"sec-num[^>]*>(\d+)\.(\d+)</span>([^<]*)").expect("sec regex"))
}

fn vol_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r#"<h2[^>]*>第[一二三四五六七八九十]+卷|<h3 class="chapter"[^>]*>第 (\d+) 章"#)
            .expect("volume regex")
    })
}

fn audit(html: &str) -> Vec<String> {
    let mut issues: Vec<String> = Vec::new();

    // 维度 1／2／4：h3 锚点切章。
    let anchors: Vec<(usize, usize)> = anchor_re()
        .captures_iter(html)
        .map(|c| {
            let m = c.get(0).expect("whole match");
            let ch: usize = c
                .get(1)
                .map(|x| x.as_str())
                .unwrap_or("0")
                .parse()
                .unwrap_or(0);
            (m.start(), ch)
        })
        .collect();
    for (idx, (pos, ch)) in anchors.iter().enumerate() {
        let end = anchors.get(idx + 1).map(|(p, _)| *p).unwrap_or(html.len());
        let seg = &html[*pos..end];
        let secs: Vec<(usize, usize, String)> = sec_re()
            .captures_iter(seg)
            .map(|c| {
                let ci: usize = c
                    .get(1)
                    .map(|x| x.as_str())
                    .unwrap_or("0")
                    .parse()
                    .unwrap_or(0);
                let mi: usize = c
                    .get(2)
                    .map(|x| x.as_str())
                    .unwrap_or("0")
                    .parse()
                    .unwrap_or(0);
                let t = c.get(3).map(|x| x.as_str()).unwrap_or("").to_string();
                (ci, mi, t)
            })
            .collect();
        if secs.is_empty() {
            continue;
        }
        for (i, (ci, mi, _t)) in secs.iter().enumerate() {
            let i = i + 1;
            if *ci != *ch {
                issues.push(format!("章{ch}：第 {i} 节 {ci}.{mi} 章号错位"));
            }
            if *mi != i {
                issues.push(format!(
                    "章{ch}：文档序第 {i} 节应为 {ch}.{i}，实际 {ci}.{mi}"
                ));
            }
        }
        let bib: Vec<usize> = secs
            .iter()
            .enumerate()
            .filter(|(_, (_ci, _mi, t))| t.contains("本章书目述评"))
            .map(|(i, _)| i)
            .collect();
        for i in bib {
            if i != secs.len() - 1 {
                issues.push(format!(
                    "章{ch}：本章书目述评 {}.{} 非章末",
                    secs[i].0, secs[i].1
                ));
            }
        }
    }

    // 维度 3：卷内章号连续。
    let mut vol = 0usize;
    let mut chs: Vec<usize> = Vec::new();
    for c in vol_re().captures_iter(html) {
        let m = c.get(0).expect("whole match");
        if m.as_str().starts_with("<h2") {
            if !chs.is_empty() && chs != (1..=chs.len()).collect::<Vec<_>>() {
                issues.push(format!("卷{vol} 章号序列 {chs:?} 非连续"));
            }
            vol += 1;
            chs.clear();
        } else if let Some(x) = c.get(1) {
            if let Ok(n) = x.as_str().parse::<usize>() {
                chs.push(n);
            }
        }
    }
    if !chs.is_empty() && chs != (1..=chs.len()).collect::<Vec<_>>() {
        issues.push(format!("卷{vol} 章号序列 {chs:?} 非连续"));
    }

    issues
}

fn run_gate(root: &Path, file: Option<&str>) -> Result<ExitCode> {
    let path: PathBuf = match file {
        Some(f) => {
            let pb = PathBuf::from(f);
            if pb.is_absolute() { pb } else { root.join(pb) }
        }
        None => root.join("05-卷册大纲/目录/index.html"),
    };
    let html =
        fs::read_to_string(&path).with_context(|| format!("读取失败：{}", path.display()))?;
    let issues = audit(&html);
    let shown = path
        .to_string_lossy()
        .replace('/', std::path::MAIN_SEPARATOR_STR);
    println!("审计文件：{shown}");
    println!("节号/章号连续性＋述评恒末审计问题：{} 处", issues.len());
    for x in &issues {
        println!(" - {x}");
    }
    Ok(ExitCode::from(if issues.is_empty() { 0 } else { 1 }))
}

fn selftest() -> Result<ExitCode> {
    let ok = r#"<h2>第一卷</h2>
<h3 class="chapter">第 1 章 甲</h3>
<span class="sec-num">1.1</span>概述
<span class="sec-num">1.2</span>本章书目述评
<h3 class="chapter">第 2 章 乙</h3>
<span class="sec-num">2.1</span>本章书目述评"#;
    let bad = r#"<h2>第一卷</h2>
<h3 class="chapter">第 1 章 甲</h3>
<span class="sec-num">2.1</span>本章书目述评
<span class="sec-num">1.3</span>正文"#;
    let gap = r#"<h2>第一卷</h2>
<h3 class="chapter">第 1 章 甲</h3>
<span class="sec-num">1.1</span>x
<h3 class="chapter">第 3 章 丙</h3>
<span class="sec-num">3.1</span>x"#;
    let mut fails = 0usize;
    let mut check = |name: &str, cond: bool| {
        if cond {
            println!("  [PASS] {name}");
        } else {
            fails += 1;
            println!("  [FAIL] {name}");
        }
    };
    check("正例无问题", audit(ok).is_empty());
    let issues = audit(bad);
    check(
        "检出章号错位",
        issues.iter().any(|x| x.contains("章号错位")),
    );
    check(
        "检出述评非章末",
        issues.iter().any(|x| x.contains("非章末")),
    );
    check(
        "检出章号不连续",
        audit(gap).iter().any(|x| x.contains("非连续")),
    );
    if fails == 0 {
        println!("[PASS] sequence-continuity selftest 全过");
        Ok(ExitCode::from(0))
    } else {
        println!("[FAIL] sequence-continuity selftest 失败 {fails} 项");
        Ok(ExitCode::from(1))
    }
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut file: Option<String> = None;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--selftest" => return selftest(),
            "--file" => {
                i += 1;
                file = Some(argv.get(i).context("--file 缺参数值")?.clone());
            }
            other if other.starts_with('-') => bail!("未知参数：{other}"),
            other => file = Some(other.to_string()),
        }
        i += 1;
    }
    run_gate(root, file.as_deref())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn ok_page() -> &'static str {
        r#"<h2>第一卷</h2>
<h3 class="chapter">第 1 章 甲</h3>
<span class="sec-num">1.1</span>概述
<span class="sec-num">1.2</span>本章书目述评
<h3 class="chapter">第 2 章 乙</h3>
<span class="sec-num">2.1</span>本章书目述评"#
    }

    #[test]
    fn clean_page_passes() {
        assert!(audit(ok_page()).is_empty());
    }

    #[test]
    fn detects_sequence_and_bib_issues() {
        let bad = r#"<h2>第一卷</h2>
<h3 class="chapter">第 1 章 甲</h3>
<span class="sec-num">2.1</span>本章书目述评
<span class="sec-num">1.3</span>正文"#;
        let issues = audit(bad);
        assert!(issues.iter().any(|x| x.contains("章号错位")));
        assert!(issues.iter().any(|x| x.contains("非章末")));
    }
}
