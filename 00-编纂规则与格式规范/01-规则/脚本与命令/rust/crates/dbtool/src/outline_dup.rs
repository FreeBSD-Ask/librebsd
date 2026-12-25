//! `dbtool audit-outline-dup` —— 第三十五件：大纲重复锚与重复块门禁
//! （替代 `audit_outline_dup.py`；只读，`--csv` 落明细）。
//!
//! 对象：`05-卷册大纲/` 树内 `.md`（首层 `目录`／`映射` 与根级件不计）。判据：
//!   * A 同文件同 `ROW_MINE` 锚 ≥2 → FAIL；
//!   * B 同文件同小节同锚且整块逐字相同 → FAIL；
//!   * B2 同小节同锚但块内容不同 → INFO；
//!   * C 跨文件同名锚 → INFO 计数。
//!
//! 退出码：0＝A/B 零命中；1＝任一 A 或 B 命中；2＝扫描根缺失。
//! `--csv` 落明细；`--selftest` 七例逐例校验退出码与计数。

use anyhow::{Context, Result, bail};
use regex::Regex;
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, HashMap};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

const ROOT_REL: &str = "05-卷册大纲";

fn row_mine_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"^<!--\s*(?:ROW_MINE|COMMIT_MINE):\s*([^\s>]+)\s*-->\s*$").expect("row mine")
    })
}

fn deep_anchor_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^<!--\s*DEEP_ANALYSIS\s*(.*?)\s*-->$").expect("deep anchor"))
}

fn head_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^#{1,6}\s").expect("head"))
}

/// 返回 `Some(id)`＝开锚（id 可为 None）；`None`＝非开锚（含关闭标记）。
fn deep_open_id(s: &str) -> Option<Option<String>> {
    let c = deep_anchor_re().captures(s)?;
    let rest = c.get(1).map(|m| m.as_str()).unwrap_or("").trim();
    if rest.starts_with('/') {
        return None;
    }
    if rest.is_empty() {
        return Some(None);
    }
    if let Some(idpart) = rest.strip_prefix(':') {
        let id = idpart.trim();
        if !id.is_empty() && !id.chars().any(|ch| ch.is_whitespace() || ch == '>') {
            return Some(Some(id.to_string()));
        }
    }
    None
}

#[derive(Clone, Default)]
struct Group {
    path: String,
    anchor: String,
    section: String,
    copies: usize,
    lines: Vec<usize>,
    block_len: usize,
    variants: usize,
}

struct ScanOut {
    a_bad: Vec<Group>,
    b_bad: Vec<Group>,
    b2_info: Vec<Group>,
    c_info: Vec<(String, usize)>,
    files: usize,
    anchors: usize,
}

/// 按完整相对路径字典序收集 `.md`（与 Python `sorted(rglob("*.md"))` 同序）。
fn collect_md(root: &Path) -> Vec<(String, PathBuf)> {
    let mut out = Vec::new();
    fn walk(dir: &Path, base: &str, out: &mut Vec<(String, PathBuf)>) {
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
            walk(&dir.join(&d), &rel, out);
        }
    }
    walk(root, "", &mut out);
    out.sort_by(|a, b| a.0.cmp(&b.0));
    out
}

fn scan(root: &Path) -> ScanOut {
    let mut a_bad: Vec<Group> = Vec::new();
    let mut b_bad: Vec<Group> = Vec::new();
    let mut b2_info: Vec<Group> = Vec::new();
    let mut anchor_files: HashMap<String, Vec<String>> = HashMap::new();
    let mut anchor_order: Vec<String> = Vec::new();
    let mut files = 0usize;
    let mut anchors = 0usize;

    for (rel, path) in collect_md(root) {
        let first = rel.split('/').next().unwrap_or("");
        if matches!(first, "目录" | "映射") {
            continue;
        }
        if !rel.contains('/') {
            continue;
        }
        files += 1;
        let bytes = fs::read(&path).unwrap_or_default();
        let text = String::from_utf8_lossy(&bytes);
        let lines: Vec<&str> = text.split('\n').collect();

        // spans: (line_index, anchor_id, section)
        let mut spans: Vec<(usize, String, String)> = Vec::new();
        let mut row_spans: Vec<(usize, String, String)> = Vec::new();
        let mut section = "(文件首)".to_string();
        for (i, ln) in lines.iter().enumerate() {
            let s = ln.trim();
            if head_re().is_match(s) {
                section = s.to_string();
                continue;
            }
            if let Some(c) = row_mine_re().captures(s) {
                let aid = c.get(1).map(|m| m.as_str()).unwrap_or("").to_string();
                anchors += 1;
                spans.push((i, aid.clone(), section.clone()));
                row_spans.push((i, aid.clone(), section.clone()));
                let slot = anchor_files.entry(aid.clone()).or_default();
                if !slot.contains(&rel) {
                    slot.push(rel.clone());
                }
                if !anchor_order.contains(&aid) {
                    anchor_order.push(aid);
                }
                continue;
            }
            if let Some(id) = deep_open_id(s) {
                anchors += 1;
                spans.push((
                    i,
                    id.unwrap_or_else(|| "(无名)".to_string()),
                    section.clone(),
                ));
            }
        }

        // A：同文件同 ROW_MINE 锚 ≥2（DEEP_ANALYSIS 单标记不计）。
        let mut by_anchor: Vec<(String, Vec<(usize, String)>)> = Vec::new();
        for (i, aid, sec) in &row_spans {
            if let Some(slot) = by_anchor
                .iter_mut()
                .find(|(k, _)| k.as_str() == aid.as_str())
            {
                slot.1.push((*i, sec.clone()));
            } else {
                by_anchor.push((aid.clone(), vec![(*i, sec.clone())]));
            }
        }
        for (aid, hits) in by_anchor {
            if hits.len() >= 2 {
                a_bad.push(Group {
                    path: rel.clone(),
                    anchor: aid,
                    copies: hits.len(),
                    lines: hits.iter().map(|(i, _)| i + 1).collect(),
                    ..Group::default()
                });
            }
        }

        // B：同文件、同小节、同锚且整块逐字相同；同锚不同正文记 B2。
        let starts: Vec<usize> = spans.iter().map(|(i, _, _)| *i).collect();
        let mut hashed: Vec<(usize, String, String, String, usize)> = Vec::new();
        for (i, aid, sec) in &spans {
            let i = *i;
            let mut end = lines.len();
            for j in &starts {
                if *j > i {
                    end = *j;
                    break;
                }
            }
            for (j, line) in lines.iter().enumerate().take(end).skip(i + 1) {
                if head_re().is_match(line.trim()) {
                    end = j;
                    break;
                }
            }
            let mut seg: Vec<&str> = lines[i..end].to_vec();
            while seg.last().map(|x| x.trim().is_empty()).unwrap_or(false) {
                seg.pop();
            }
            let joined = seg.join("\n");
            let mut h = Sha256::new();
            h.update(joined.as_bytes());
            let hex = crate::hashhex::hex(h.finalize().as_ref());
            hashed.push((i, aid.clone(), sec.clone(), hex, seg.len()));
        }
        type KeyVersions = Vec<((String, String), Vec<(usize, String, usize)>)>;
        let mut by_key: KeyVersions = Vec::new();
        for (i, aid, sec, hash, n) in hashed {
            let key = (aid, sec);
            if let Some(slot) = by_key.iter_mut().find(|(k, _)| k == &key) {
                slot.1.push((i, hash, n));
            } else {
                by_key.push((key, vec![(i, hash, n)]));
            }
        }
        for ((aid, sec), versions) in by_key {
            if versions.len() < 2 {
                continue;
            }
            let uniq: BTreeMap<&str, ()> = versions.iter().map(|v| (v.1.as_str(), ())).collect();
            if uniq.len() == 1 {
                b_bad.push(Group {
                    path: rel.clone(),
                    anchor: aid,
                    section: sec,
                    copies: versions.len(),
                    lines: versions.iter().map(|v| v.0 + 1).collect(),
                    block_len: versions[0].2,
                    variants: 0,
                });
            } else {
                b2_info.push(Group {
                    path: rel.clone(),
                    anchor: aid,
                    section: sec,
                    copies: versions.len(),
                    variants: uniq.len(),
                    ..Group::default()
                });
            }
        }
    }

    let mut c_info: Vec<(String, usize)> = Vec::new();
    for aid in &anchor_order {
        if let Some(fs_) = anchor_files.get(aid) {
            if fs_.len() >= 2 {
                c_info.push((aid.clone(), fs_.len()));
            }
        }
    }

    ScanOut {
        a_bad,
        b_bad,
        b2_info,
        c_info,
        files,
        anchors,
    }
}

fn py_slice(s: &str, n: usize) -> String {
    s.chars().take(n).collect()
}

fn run_check(root: &Path, csv: Option<&str>) -> Result<u8> {
    if !root.is_dir() {
        println!("FAIL：扫描根不存在 {}", root.display());
        return Ok(2);
    }
    let out = scan(root);
    println!("扫描 .md {} 个｜锚行 {}", out.files, out.anchors);
    println!(
        "A 同文件同锚重复：{} 组 -> {}",
        out.a_bad.len(),
        if out.a_bad.is_empty() { "PASS" } else { "FAIL" }
    );
    for g in out.a_bad.iter().take(20) {
        println!(
            "   {}｜{}｜{} 副本｜L{}",
            g.path,
            g.anchor,
            g.copies,
            g.lines
                .iter()
                .map(|x| x.to_string())
                .collect::<Vec<_>>()
                .join(",")
        );
    }
    println!(
        "B 同小节整块逐字重复：{} 组 -> {}",
        out.b_bad.len(),
        if out.b_bad.is_empty() { "PASS" } else { "FAIL" }
    );
    for g in out.b_bad.iter().take(20) {
        println!(
            "   {}｜{}｜{}｜{} 份｜{} 行｜L{}",
            g.path,
            py_slice(&g.section, 40),
            g.anchor,
            g.copies,
            g.block_len,
            g.lines
                .iter()
                .map(|x| x.to_string())
                .collect::<Vec<_>>()
                .join(",")
        );
    }
    println!(
        "B2 同小节同锚但块内容不同（INFO，交人工）：{} 组",
        out.b2_info.len()
    );
    for g in out.b2_info.iter().take(10) {
        println!(
            "   {}｜{}｜{} 副本｜{} 种内容",
            g.path, g.anchor, g.copies, g.variants
        );
    }
    println!(
        "C 跨文件同名锚（INFO）：{} 型｜超出首份 {}",
        out.c_info.len(),
        out.c_info.iter().map(|(_, n)| n - 1).sum::<usize>()
    );
    if let Some(csv_path) = csv {
        write_csv(csv_path, &out)?;
        println!("明细已写 {csv_path}");
    }
    Ok(if !(out.a_bad.is_empty() && out.b_bad.is_empty()) {
        1
    } else {
        0
    })
}

fn csv_field(s: &str) -> String {
    if s.contains(',') || s.contains('"') || s.contains('\n') || s.contains('\r') {
        format!("\"{}\"", s.replace('"', "\"\""))
    } else {
        s.to_string()
    }
}

fn write_csv(path: &str, out: &ScanOut) -> Result<()> {
    let mut buf = String::from("kind,path,key,copies,detail\n");
    for g in &out.a_bad {
        buf.push_str(&format!(
            "A,{},{},{},L{}\n",
            csv_field(&g.path),
            csv_field(&g.anchor),
            g.copies,
            g.lines
                .iter()
                .map(|x| x.to_string())
                .collect::<Vec<_>>()
                .join(",")
        ));
    }
    for g in &out.b_bad {
        let detail = format!(
            "L{} block={} sec={}",
            g.lines
                .iter()
                .map(|x| x.to_string())
                .collect::<Vec<_>>()
                .join(","),
            g.block_len,
            g.section
        );
        buf.push_str(&format!(
            "B,{},{},{},{}\n",
            csv_field(&g.path),
            csv_field(&g.anchor),
            g.copies,
            csv_field(&detail)
        ));
    }
    for g in &out.b2_info {
        buf.push_str(&format!(
            "B2-INFO,{},{},{},variants={}\n",
            csv_field(&g.path),
            csv_field(&g.anchor),
            g.copies,
            g.variants
        ));
    }
    let mut cs = out.c_info.clone();
    cs.sort_by_key(|x| std::cmp::Reverse(x.1));
    for (aid, n) in cs {
        buf.push_str(&format!("C-INFO,—,{},{},跨文件复用\n", csv_field(&aid), n));
    }
    fs::write(path, buf).with_context(|| format!("写入 CSV 失败：{path}"))?;
    Ok(())
}

fn temp_dir(tag: &str) -> PathBuf {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    std::env::temp_dir().join(format!("{tag}_{}_{}", std::process::id(), nanos))
}

fn make_case(base: &Path, name: &str, files: &[(&str, &str)]) -> Result<()> {
    let d = base
        .join(name)
        .join("第01卷-test")
        .join("第001章-test")
        .join("001.0-章级综合");
    fs::create_dir_all(&d)?;
    for (fn_, body) in files {
        fs::write(d.join(fn_), body)?;
    }
    Ok(())
}

fn selftest() -> Result<u8> {
    let t = temp_dir("outline_dup_selftest");
    let _ = fs::remove_dir_all(&t);
    let a1 = "<!-- ROW_MINE: lib.messages.1 -->\n**一手刊文**（证据等级：L4，来源：x）\n\n正文甲\n";
    let a1b =
        "<!-- ROW_MINE: lib.messages.1 -->\n**一手刊文**（证据等级：L4，来源：x）\n\n正文丙\n";
    let a2 = "<!-- ROW_MINE: lib.messages.9 -->\n**一手刊文**（证据等级：L4，来源：y）\n\n正文乙\n";
    make_case(&t, "clean", &[("001.0.1-a.md", &format!("# 标题\n\n{a1}"))])?;
    make_case(
        &t,
        "dup_anchor",
        &[("001.0.1-a.md", &format!("# 标题\n\n{a1}\n{a1}"))],
    )?;
    make_case(
        &t,
        "same_anchor_diff_body",
        &[("001.0.1-a.md", &format!("# 标题\n\n{a1}\n{a1b}"))],
    )?;
    make_case(
        &t,
        "cross",
        &[
            ("001.0.1-a.md", &format!("# 标题\n\n{a1}")),
            ("001.0.2-b.md", &format!("# 标题\n\n{a1}")),
        ],
    )?;
    make_case(
        &t,
        "two_sections",
        &[(
            "001.0.1-a.md",
            &format!("# 标题\n\n### 甲\n\n{a1}\n### 乙\n\n{a1}"),
        )],
    )?;
    make_case(
        &t,
        "tail_blank",
        &[("001.0.1-a.md", &format!("# 标题\n\n{a1}\n\n{a1}"))],
    )?;
    make_case(
        &t,
        "diff_anchor_same_body",
        &[("001.0.1-a.md", &format!("# 标题\n\n{a1}\n{a2}"))],
    )?;

    let expect = [
        ("clean", 0usize, 0usize, 0usize, 0usize, 0usize),
        ("dup_anchor", 1, 1, 1, 0, 0),
        ("same_anchor_diff_body", 1, 1, 0, 1, 0),
        ("cross", 0, 0, 0, 0, 1),
        ("two_sections", 1, 1, 0, 0, 0),
        ("tail_blank", 1, 1, 1, 0, 0),
        ("diff_anchor_same_body", 0, 0, 0, 0, 0),
    ];
    let mut all_ok = true;
    for (name, exp_code, exp_a, exp_b, exp_b2, exp_c) in expect {
        let out = scan(&t.join(name));
        let got = usize::from(!(out.a_bad.is_empty() && out.b_bad.is_empty()));
        let ok = got == exp_code
            && out.a_bad.len() == exp_a
            && out.b_bad.len() == exp_b
            && out.b2_info.len() == exp_b2
            && out.c_info.len() == exp_c;
        all_ok = all_ok && ok;
        println!(
            "  {} {}：exit 期望 {}／实得 {}；A={} B={} B2={} C={}",
            if ok { "PASS" } else { "FAIL" },
            name,
            exp_code,
            got,
            out.a_bad.len(),
            out.b_bad.len(),
            out.b2_info.len(),
            out.c_info.len()
        );
    }
    let _ = fs::remove_dir_all(&t);
    println!(
        "-- selftest：{} --",
        if all_ok { "7/7 PASS" } else { "FAIL" }
    );
    Ok(if all_ok { 0 } else { 1 })
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut scan_root: Option<String> = None;
    let mut csv: Option<String> = None;
    let mut selftest_flag = false;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--root" => {
                i += 1;
                scan_root = Some(argv.get(i).context("--root 缺参数值")?.clone());
            }
            "--csv" => {
                i += 1;
                csv = Some(argv.get(i).context("--csv 缺参数值")?.clone());
            }
            "--selftest" => selftest_flag = true,
            "--check" => {}
            other => bail!("未知参数：{other}"),
        }
        i += 1;
    }
    if selftest_flag {
        return Ok(ExitCode::from(selftest()?));
    }
    let target: PathBuf = match scan_root {
        Some(r) => {
            let pb = PathBuf::from(r);
            if pb.is_absolute() { pb } else { root.join(pb) }
        }
        None => root.join(ROOT_REL),
    }
    .components()
    .collect();
    Ok(ExitCode::from(run_check(&target, csv.as_deref())?))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn deep_anchor_open_close() {
        assert_eq!(deep_open_id("<!-- DEEP_ANALYSIS -->"), Some(None));
        assert_eq!(
            deep_open_id("<!-- DEEP_ANALYSIS: abc -->"),
            Some(Some("abc".to_string()))
        );
        assert_eq!(deep_open_id("<!-- DEEP_ANALYSIS / -->"), None);
    }

    #[test]
    fn row_mine_regex() {
        assert!(row_mine_re().is_match("<!-- ROW_MINE: lib.messages.1 -->"));
        assert!(!row_mine_re().is_match("<!-- ROW_MINE: lib.messages.1 extra -->"));
    }
}
