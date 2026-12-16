//! `dbtool audit-rule-dup` —— 第四十二件：规则语料单一落点与去重
//! （替代 `audit_rule_dup.py`；只读）。
//!
//! 对象：`01-规则/**/*.md`、`AGENTS.md`、`13-软件工程/*.md`（顶层）。判据：
//!   * R1 幻影相对 `.md` 链接（剥围栏与行内代码后目标须存在）；
//!   * R2 跨文件长行复制（规范化 ≥60 字符非表格行；白名单＝分册体例页眉）；
//!   * R3 同文件同表重复数据行（表头与分隔行豁免）；
//!   * R4 同文件同父节重复标题（跨文件／不同父节不判）。
//!
//! 退出码：0＝无 FAIL；1＝有 FAIL；2＝范围目录缺失。
//! `--selftest` 正样本＋四类负向夹具＋白名单正例；`--list` 打印检查对象。

use anyhow::{Context, Result, bail};
use regex::Regex;
use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

const WL_PREFIXES: [&str; 1] = ["> 本件为《流程规则》分册"];
const R2_MIN: usize = 60;

type HeadingSeen = Vec<((Option<String>, String), Vec<usize>)>;

fn inline_code_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"`[^`]*`").expect("inline code"))
}

fn link_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"\[[^\]]*\]\(([^)#?]+?)\)").expect("link regex"))
}

fn scheme_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^[a-zA-Z][a-zA-Z0-9+.-]*://").expect("scheme regex"))
}

fn ws_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"\s+").expect("whitespace"))
}

fn sep_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^\s*\|[\s:|-]+\|\s*$").expect("separator row"))
}

fn heading_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(#{1,6})\s+(.+?)\s*#*\s*$").expect("heading"))
}

fn collect_md(dir: &Path, out: &mut Vec<PathBuf>) {
    let Ok(rd) = fs::read_dir(dir) else { return };
    let mut dirs = Vec::new();
    let mut files = Vec::new();
    for e in rd.flatten() {
        let name = e.file_name().to_string_lossy().into_owned();
        if e.file_type().map(|t| t.is_dir()).unwrap_or(false) {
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

fn path_key(p: &Path) -> Vec<String> {
    // Python pathlib 在 Windows 下按“组件元组”大小写不敏感排序（_cparts）。
    p.components()
        .map(|c| c.as_os_str().to_string_lossy().to_lowercase())
        .collect()
}

fn scope_files(root: &Path) -> Vec<PathBuf> {
    let rule_dir = root.join("00-编纂规则与格式规范").join("01-规则");
    let doctrine_dir = root.join("13-软件工程");
    let mut files: Vec<PathBuf> = Vec::new();
    let mut rule = Vec::new();
    collect_md(&rule_dir, &mut rule);
    rule.sort_by_key(|p| path_key(p));
    files.extend(rule);
    // Python `doctrine_dir.glob("*.md")` 仅顶层，不下钻。
    let mut doctrine = Vec::new();
    if let Ok(rd) = fs::read_dir(&doctrine_dir) {
        for e in rd.flatten() {
            let name = e.file_name().to_string_lossy().into_owned();
            if name.ends_with(".md") && e.file_type().map(|t| t.is_file()).unwrap_or(false) {
                doctrine.push(doctrine_dir.join(name));
            }
        }
    }
    doctrine.sort_by_key(|p| path_key(p));
    files.extend(doctrine);
    files.push(root.join("AGENTS.md"));
    files.into_iter().filter(|p| p.is_file()).collect()
}

fn read_text(path: &Path) -> String {
    fs::read_to_string(path)
        .map(|s| s.replace('\u{feff}', ""))
        .unwrap_or_default()
}

/// 剥围栏代码块，返回 (行号, 行文本)。
fn strip_fences(text: &str) -> Vec<(usize, String)> {
    let mut out = Vec::new();
    let mut fence = false;
    for (i, line) in text.lines().enumerate() {
        if line.trim_start().starts_with("```") {
            fence = !fence;
            continue;
        }
        if !fence {
            out.push((i + 1, line.to_string()));
        }
    }
    out
}

fn norm(s: &str) -> String {
    ws_re().replace_all(s, " ").trim().to_string()
}

fn rel_disp(root: &Path, p: &Path) -> String {
    let rel = p.strip_prefix(root).unwrap_or(p);
    rel.components()
        .map(|c| c.as_os_str().to_string_lossy().into_owned())
        .collect::<Vec<_>>()
        .join(std::path::MAIN_SEPARATOR_STR)
}

fn check_r1(files: &[PathBuf], root: &Path) -> Vec<String> {
    let mut bad = Vec::new();
    for p in files {
        let text = read_text(p);
        for (i, line) in strip_fences(&text) {
            let masked = inline_code_re().replace_all(&line, "").to_string();
            for m in link_re().captures_iter(&masked) {
                let t = m.get(1).map(|x| x.as_str()).unwrap_or("").trim();
                if scheme_re().is_match(t) || !t.to_lowercase().ends_with(".md") {
                    continue;
                }
                if !p
                    .parent()
                    .map(|d| d.join(t))
                    .map(|x| x.exists())
                    .unwrap_or(false)
                {
                    bad.push(format!("{} L{} → {}", rel_disp(root, p), i, t));
                }
            }
        }
    }
    bad
}

fn check_r2(files: &[PathBuf], root: &Path) -> Vec<String> {
    let mut occ: Vec<(String, Vec<(PathBuf, usize)>)> = Vec::new();
    for p in files {
        let text = read_text(p);
        for (i, line) in strip_fences(&text) {
            let n = norm(&line);
            if n.chars().count() < R2_MIN || n.starts_with('|') {
                continue;
            }
            if WL_PREFIXES.iter().any(|w| n.starts_with(w)) {
                continue;
            }
            if let Some(slot) = occ.iter_mut().find(|(k, _)| *k == n) {
                slot.1.push((p.clone(), i));
            } else {
                occ.push((n, vec![(p.clone(), i)]));
            }
        }
    }
    occ.sort_by_key(|(_, v)| std::cmp::Reverse(v.len()));
    let mut bad = Vec::new();
    for (n, locs) in occ {
        let mut uniq: Vec<&PathBuf> = Vec::new();
        for (p, _) in &locs {
            if !uniq.iter().any(|q| q == &p) {
                uniq.push(p);
            }
        }
        if uniq.len() > 1 {
            let listed: Vec<String> = locs
                .iter()
                .take(4)
                .map(|(p, i)| format!("{} L{}", rel_disp(root, p), i))
                .collect();
            bad.push(format!(
                "×{}（{}）：{}",
                locs.len(),
                listed.join("、"),
                n.chars().take(60).collect::<String>()
            ));
        }
    }
    bad
}

fn check_r3(files: &[PathBuf], root: &Path) -> Vec<String> {
    let mut bad = Vec::new();
    for p in files {
        let text = read_text(p);
        let lines: Vec<String> = strip_fences(&text).into_iter().map(|(_, l)| l).collect();
        let mut tables: Vec<(usize, Vec<String>)> = Vec::new();
        let mut table: Vec<String> = Vec::new();
        let mut start: Option<usize> = None;
        for (idx, line) in lines.iter().enumerate() {
            if line.trim_start().starts_with('|') {
                if start.is_none() {
                    start = Some(idx + 1);
                }
                table.push(line.clone());
            } else {
                if table.len() >= 2 {
                    tables.push((start.unwrap_or(1), std::mem::take(&mut table)));
                }
                table.clear();
                start = None;
            }
        }
        if table.len() >= 2 {
            tables.push((start.unwrap_or(1), table));
        }
        for (s, tb) in tables {
            let mut seen: Vec<(String, Vec<usize>)> = Vec::new();
            for (j, row) in tb.iter().enumerate() {
                if j == 0 || sep_re().is_match(row) {
                    continue;
                }
                let n = norm(row);
                if let Some(slot) = seen.iter_mut().find(|(k, _)| *k == n) {
                    slot.1.push(s + j);
                } else {
                    seen.push((n, vec![s + j]));
                }
            }
            for (n, lns) in seen {
                if lns.len() > 1 {
                    bad.push(format!(
                        "{} L{:?} 同表数据行 ×{}：{}",
                        rel_disp(root, p),
                        lns,
                        lns.len(),
                        n.chars().take(50).collect::<String>()
                    ));
                }
            }
        }
    }
    bad
}

fn check_r4(files: &[PathBuf], root: &Path) -> Vec<String> {
    let mut bad = Vec::new();
    for p in files {
        let text = read_text(p);
        let mut stack: HashMap<usize, String> = HashMap::new();
        let mut seen: HeadingSeen = Vec::new();
        for (i, line) in strip_fences(&text) {
            let Some(c) = heading_re().captures(&line) else {
                continue;
            };
            let lvl = c.get(1).map(|x| x.as_str().len()).unwrap_or(0);
            let title = norm(c.get(2).map(|x| x.as_str()).unwrap_or(""));
            let parent = if lvl > 1 {
                stack.get(&(lvl - 1)).cloned()
            } else {
                None
            };
            let keys: Vec<usize> = stack.keys().copied().filter(|k| *k >= lvl).collect();
            for k in keys {
                stack.remove(&k);
            }
            stack.insert(lvl, title.clone());
            let key = (parent, title);
            if let Some(slot) = seen.iter_mut().find(|(k, _)| *k == key) {
                slot.1.push(i);
            } else {
                seen.push((key, vec![i]));
            }
        }
        for ((parent, title), lns) in seen {
            if lns.len() > 1 {
                bad.push(format!(
                    "{} L{:?} 同父节（{}）重复标题“{}”",
                    rel_disp(root, p),
                    lns,
                    parent.as_deref().unwrap_or("顶层"),
                    title.chars().take(40).collect::<String>()
                ));
            }
        }
    }
    bad
}

struct Row {
    code: &'static str,
    name: String,
    ok: bool,
    detail: String,
}

fn run_checks(root: &Path) -> Vec<Row> {
    let files = scope_files(root);
    let checks: [(&str, String); 4] = [
        ("R1", "幻影相对 .md 链接".to_string()),
        ("R2", format!("跨文件长行复制（≥{R2_MIN} 字符，非表格行）")),
        ("R3", "同文件同表重复数据行".to_string()),
        ("R4", "同文件同父节重复标题".to_string()),
    ];
    let mut rows = Vec::new();
    for (code, name) in checks {
        let bad = match code {
            "R1" => check_r1(&files, root),
            "R2" => check_r2(&files, root),
            "R3" => check_r3(&files, root),
            _ => check_r4(&files, root),
        };
        let detail = if bad.is_empty() {
            "0 处".to_string()
        } else {
            format!(
                "{} 处：{}",
                bad.len(),
                bad.iter()
                    .take(5)
                    .map(|s| s.as_str())
                    .collect::<Vec<_>>()
                    .join("；")
            )
        };
        rows.push(Row {
            code,
            name,
            ok: bad.is_empty(),
            detail,
        });
    }
    rows
}

fn report(rows: &[Row]) -> usize {
    println!("{}", "=".repeat(72));
    println!("规则语料单一落点与去重门禁（第四十二件）");
    println!("{}", "=".repeat(72));
    let mut fails = 0;
    for r in rows {
        println!(
            "  [{}] {:<4} {}",
            if r.ok { "PASS" } else { "FAIL" },
            r.code,
            r.name
        );
        println!("           {}", r.detail);
        if !r.ok {
            fails += 1;
        }
    }
    println!("{}", "-".repeat(72));
    println!("  合计 {} 项，FAIL {} 项", rows.len(), fails);
    fails
}

fn failed_codes(root: &Path) -> Vec<&'static str> {
    run_checks(root)
        .into_iter()
        .filter(|r| !r.ok)
        .map(|r| r.code)
        .collect()
}

fn write_fixture(tmp: &Path) -> Result<()> {
    let rule = tmp.join("00-编纂规则与格式规范").join("01-规则");
    fs::create_dir_all(rule.join("子"))?;
    fs::create_dir_all(tmp.join("13-软件工程"))?;
    fs::write(tmp.join("AGENTS.md"), "# AGENTS\n\n根指南。\n")?;
    fs::write(rule.join("子/规则B.md"), "# 规则B\n\n## 小节一\n\n正文。\n")?;
    fs::write(
        tmp.join("13-软件工程/01-理论.md"),
        "# 理论\n\n## 1. 命题\n\n正文。\n",
    )?;
    fs::write(
        rule.join("规则A.md"),
        "# 规则A\n\n## 域一\n\n### 用法\n\n这是一条足够长的独有正文行，用于占住正样本基线，确保跨文件复制判据在正样本上保持沉默，字数务必超过六十字符阈值才行。\n\n| 项 | 值 |\n| ---- | ---- |\n| 甲 | 1 |\n| 乙 | 2 |\n\n参见 [规则B](子/规则B.md)。\n\n## 域二\n\n### 用法\n\n域二的用法小节与域一同名但父节不同，属合法体例。\n",
    )?;
    Ok(())
}

pub(crate) fn selftest() -> u8 {
    let tmp = std::env::temp_dir().join(format!(
        "ruledup_{}_{}",
        std::process::id(),
        std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0)
    ));
    let _ = fs::remove_dir_all(&tmp);
    let mut failures: Vec<String> = Vec::new();
    let rewrite = |name: &str, body: &str| -> Result<()> {
        fs::write(
            tmp.join("00-编纂规则与格式规范").join("01-规则").join(name),
            body,
        )?;
        Ok(())
    };
    let reset = |tmp: &Path| -> Result<()> {
        let _ = fs::remove_dir_all(tmp.join("00-编纂规则与格式规范"));
        write_fixture(tmp)
    };
    let result = (|| -> Result<()> {
        write_fixture(&tmp)?;
        let got = failed_codes(&tmp);
        if !got.is_empty() {
            failures.push(format!("正样本应 0 FAIL，实际 {got:?}"));
        }

        reset(&tmp)?;
        rewrite(
            "规则A.md",
            "# 规则A\n\n参见 [不存在](不存在.md) 与 [规则B](子/规则B.md)。\n",
        )?;
        if !failed_codes(&tmp).contains(&"R1") {
            failures.push("R1 负向夹具未被命中".to_string());
        }

        reset(&tmp)?;
        let long = "这是一条被蓄意复制到两个文件的超长正文行，用来触发跨文件长行复制判据，复制即负债而引用即保全，它的长度必须稳超六十个字符的阈值才能被稳定命中。\n";
        rewrite("规则A.md", &format!("# 规则A\n\n{long}"))?;
        fs::write(
            tmp.join("13-软件工程/01-理论.md"),
            format!("# 理论\n\n{long}"),
        )?;
        if !failed_codes(&tmp).contains(&"R2") {
            failures.push("R2 负向夹具未被命中".to_string());
        }

        reset(&tmp)?;
        rewrite(
            "规则A.md",
            "# 规则A\n\n| 项 | 值 |\n| ---- | ---- |\n| 甲 | 1 |\n| 甲 | 1 |\n",
        )?;
        if !failed_codes(&tmp).contains(&"R3") {
            failures.push("R3 负向夹具未被命中".to_string());
        }

        reset(&tmp)?;
        rewrite(
            "规则A.md",
            "# 规则A\n\n## 域一\n\n### 用法\n\n甲。\n\n### 用法\n\n乙。\n",
        )?;
        if !failed_codes(&tmp).contains(&"R4") {
            failures.push("R4 负向夹具未被命中".to_string());
        }

        reset(&tmp)?;
        let header = "> 本件为《流程规则》分册（2026-10-27 ykla 令按主题拆分；原文 2,574 行 62 节）。判据正文以下列各节为准；总索引见同目录 `00-索引.md`。\n";
        rewrite("规则A.md", &format!("# 规则A\n\n{header}"))?;
        fs::write(
            tmp.join("13-软件工程/01-理论.md"),
            format!("# 理论\n\n{header}"),
        )?;
        let got = failed_codes(&tmp);
        if !got.is_empty() {
            failures.push(format!("白名单正例误杀（实际 {got:?}）"));
        }
        Ok(())
    })();
    let _ = fs::remove_dir_all(&tmp);
    if let Err(e) = result {
        println!("  ❌ 判据非空自检失败：");
        println!("     - {e}");
        return 1;
    }
    if !failures.is_empty() {
        println!("  ❌ 判据非空自检失败：");
        for f in failures {
            println!("     - {f}");
        }
        return 1;
    }
    println!("  ✅ 判据非空自检通过：正样本 0 FAIL；R1–R4 四类负向夹具均命中，白名单正例不误杀");
    0
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut selftest_flag = false;
    let mut list = false;
    let mut scan_root: Option<String> = None;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--selftest" => selftest_flag = true,
            "--list" => list = true,
            "--root" => {
                i += 1;
                scan_root = Some(argv.get(i).context("--root 缺参数值")?.clone());
            }
            other => bail!("未知参数：{other}"),
        }
        i += 1;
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
    if list {
        println!("对象：");
        for p in scope_files(&base) {
            println!("  {}", rel_disp(&base, &p));
        }
        return Ok(ExitCode::from(0));
    }
    if !base.join("00-编纂规则与格式规范/01-规则").is_dir() {
        println!("  [FATAL] 范围目录缺失：{}", base.display());
        return Ok(ExitCode::from(2));
    }
    let rows = run_checks(&base);
    let fails = report(&rows);
    Ok(ExitCode::from(if fails > 0 { 1 } else { 0 }))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn norm_and_fences() {
        assert_eq!(norm("  a \t b  "), "a b");
        let lines = strip_fences("a\n```\nb\n```\nc");
        assert_eq!(lines.len(), 2);
        assert_eq!(lines[0].1, "a");
        assert_eq!(lines[1].1, "c");
    }

    #[test]
    fn heading_parent_stack() {
        let re = heading_re();
        let c = re.captures("## 域一").unwrap();
        assert_eq!(c.get(1).unwrap().as_str(), "##");
        assert_eq!(c.get(2).unwrap().as_str(), "域一");
    }
}
