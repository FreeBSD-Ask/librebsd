//! `dbtool audit-anchor-pair-order` —— 第三十四件：BEGIN/END 成对锚章内配对
//! （替代 `audit_anchor_pair_order.py`；只读，`--csv` 除外）。
//!
//! 作用域＝章；排序＝节号数值序（禁相对路径字典序）。形态覆盖 `FAM:BEGIN`／`FAM:END`
//! 与 `FAM:开始`／`FAM:结束`；`ROW_MINE`／`DEEP_ANALYSIS` 不参与；含 `close` 的 block
//! 家族由 `dbtool audit-anchor-pairs` 判平，本件跳过。
//!
//! 判据：P1 章内孤儿 END；P2 章内未配 BEGIN；P3 跨章表现为 P1＋P2；P4 未闭合注释。
//! 退出码：0／1（`--check` 命中）／2（根目录缺失）。
#![expect(
    clippy::print_stdout,
    clippy::print_stderr,
    reason = "CLI 工具正常输出"
)]

use anyhow::Result;
use regex::Regex;
use std::collections::{BTreeMap, HashMap, HashSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

const SINGLE_ANCHOR: [&str; 3] = ["ROW_MINE", "DEEP_ANALYSIS", "COMMIT_MINE"];

type Markers = HashMap<(String, String, usize), &'static str>;
type Kinds = BTreeMap<String, HashSet<&'static str>>;
type Anomaly = (String, String, String, usize);
type Totals = BTreeMap<String, (usize, usize)>;

fn comment_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?s)<!--(.*?)-->").expect("COMMENT"))
}

fn fam_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^[A-Za-z0-9_\-]+$").expect("FAM"))
}

fn num_tuple_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(\d+(?:\.\d+)*)").expect("NUM_TUPLE"))
}

fn head_num_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(\d+)").expect("HEAD_NUM"))
}

fn family_of(body: &str) -> Option<(String, &'static str)> {
    let b = body.trim();
    if b.is_empty() {
        return None;
    }
    let first = b.split_whitespace().next().unwrap_or("");
    if let Some(rest) = first.strip_prefix('/') {
        let fam = rest.split(':').next().unwrap_or("");
        if !fam.is_empty() && !SINGLE_ANCHOR.contains(&fam) && fam_re().is_match(fam) {
            return Some((fam.to_string(), "close"));
        }
        return None;
    }
    if let Some((fam, tok)) = first.split_once(':') {
        let fam = fam.trim();
        let tok = tok.trim();
        if fam.is_empty() || SINGLE_ANCHOR.contains(&fam) || !fam_re().is_match(fam) {
            return None;
        }
        if tok.eq_ignore_ascii_case("BEGIN") || tok == "开始" {
            return Some((fam.to_string(), "begin"));
        }
        if tok.eq_ignore_ascii_case("END") || tok == "结束" {
            return Some((fam.to_string(), "end"));
        }
        return Some((fam.to_string(), "open"));
    }
    if SINGLE_ANCHOR.contains(&first) || !fam_re().is_match(first) {
        return None;
    }
    Some((first.to_string(), "open"))
}

fn num_tuple(name: &str) -> Vec<i64> {
    match num_tuple_re().captures(name) {
        Some(c) => c.get(1).map_or_else(
            || vec![1_000_000_000],
            |m| {
                m.as_str()
                    .split('.')
                    .filter_map(|x| x.parse().ok())
                    .collect()
            },
        ),
        None => vec![1_000_000_000],
    }
}

fn head_num(name: &str) -> i64 {
    head_num_re()
        .captures(name)
        .and_then(|c| c.get(1))
        .and_then(|m| m.as_str().parse().ok())
        .unwrap_or(1_000_000_000)
}

fn chapter_key(rel: &str) -> (i64, i64) {
    let parts: Vec<&str> = rel.split('/').collect();
    let a = head_num(parts[0]);
    let b = parts.get(1).map_or(0, |x| head_num(x));
    (a, b)
}

struct Item {
    rel: String,
    line: usize,
    kind: &'static str,
    dsec: Vec<i64>,
    fsec: Vec<i64>,
    name: String,
}

fn has_unclosed(text: &str) -> bool {
    comment_re().replace_all(text, "").contains("<!--")
}

fn collect_md(root: &Path) -> Vec<(String, PathBuf)> {
    let mut out = Vec::new();
    fn walk(dir: &Path, base: &str, out: &mut Vec<(String, PathBuf)>) {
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
            walk(&dir.join(&d), &rel, out);
        }
    }
    walk(root, "", &mut out);
    out.sort_by_key(|(rel, _)| rel.to_lowercase());
    out
}

fn collect(root: &Path) -> (Markers, Kinds) {
    let mut markers: Markers = HashMap::new();
    let mut kinds: Kinds = BTreeMap::new();
    for (rel, path) in collect_md(root) {
        let first = rel.split('/').next().unwrap_or("");
        if matches!(first, "目录" | "映射") {
            continue;
        }
        if !rel.contains('/') {
            continue;
        }
        let text = fs::read_to_string(&path).unwrap_or_default();
        for m in comment_re().captures_iter(&text) {
            if let Some((fam, kind)) = family_of(m.get(1).map_or("", |x| x.as_str())) {
                kinds.entry(fam.clone()).or_default().insert(kind);
                if kind == "begin" || kind == "end" {
                    let start = m.get(0).map_or(0, |x| x.start());
                    let line = text[..start].matches('\n').count() + 1;
                    markers.insert((fam, rel.clone(), line), kind);
                }
            }
        }
    }
    (markers, kinds)
}

fn judge(markers: &Markers, kinds: &Kinds, lexicographic: bool) -> (Vec<Anomaly>, Totals) {
    let families: Vec<&String> = kinds
        .iter()
        .filter(|(_, ks)| !ks.contains("close") && (ks.contains("begin") || ks.contains("end")))
        .map(|(f, _)| f)
        .collect();
    let mut anomalies = Vec::new();
    let mut totals: BTreeMap<String, (usize, usize)> = BTreeMap::new();
    for fam in families {
        let mut by_chap: BTreeMap<(i64, i64), Vec<Item>> = BTreeMap::new();
        for ((f, rel, line), kind) in markers {
            if f != fam {
                continue;
            }
            let parts: Vec<&str> = rel.split('/').collect();
            let dsec = if parts.len() > 2 {
                num_tuple(parts[parts.len() - 2])
            } else {
                vec![0]
            };
            let fsec = num_tuple(parts[parts.len() - 1]);
            let name = parts.last().copied().unwrap_or("").to_string();
            by_chap.entry(chapter_key(rel)).or_default().push(Item {
                rel: rel.clone(),
                line: *line,
                kind,
                dsec,
                fsec,
                name,
            });
        }
        for (_chap, mut items) in by_chap {
            if lexicographic {
                items.sort_by(|a, b| (&a.rel, a.line).cmp(&(&b.rel, b.line)));
            } else {
                items.sort_by(|a, b| {
                    (&a.dsec, &a.fsec, &a.name, a.line).cmp(&(&b.dsec, &b.fsec, &b.name, b.line))
                });
            }
            let mut stack: Vec<(String, usize)> = Vec::new();
            let mut orphan: Vec<(String, usize)> = Vec::new();
            for it in items {
                if it.kind == "begin" {
                    stack.push((it.rel, it.line));
                } else if stack.pop().is_none() {
                    orphan.push((it.rel, it.line));
                }
            }
            for (rel, line) in orphan {
                anomalies.push((fam.clone(), "P1-孤儿END".to_string(), rel, line));
            }
            for (rel, line) in stack {
                anomalies.push((fam.clone(), "P2-未配BEGIN".to_string(), rel, line));
            }
        }
        let b = markers
            .iter()
            .filter(|((f, _, _), k)| f == fam && **k == "begin")
            .count();
        let e = markers
            .iter()
            .filter(|((f, _, _), k)| f == fam && **k == "end")
            .count();
        totals.insert(fam.clone(), (b, e));
    }
    (anomalies, totals)
}

fn unclosed_rows(root: &Path) -> Vec<Anomaly> {
    let mut rows = Vec::new();
    for (rel, path) in collect_md(root) {
        let text = fs::read_to_string(&path).unwrap_or_default();
        if has_unclosed(&text) {
            rows.push(("—".to_string(), "P4-未闭合注释".to_string(), rel, 0));
        }
    }
    rows
}

fn display_root(root: &Path) -> String {
    root.to_string_lossy()
        .replace('/', std::path::MAIN_SEPARATOR_STR)
}

fn run_gate(root: &Path, check: bool, csv: Option<&str>) -> u8 {
    if !root.exists() {
        eprintln!("根目录不存在：{}", root.display());
        return 2;
    }
    let (markers, kinds) = collect(root);
    let (mut anomalies, totals) = judge(&markers, &kinds, false);
    anomalies.extend(unclosed_rows(root));

    println!("{}", "=".repeat(72));
    println!("BEGIN/END 章内配对审计（根：{}）", display_root(root));
    println!("{}", "=".repeat(72));
    for (fam, (b, e)) in &totals {
        println!("  {fam:<22} BEGIN {b:>4} / END {e:>4}");
    }
    println!("  异常 {} 条", anomalies.len());
    for (fam, code, rel, line) in &anomalies {
        println!("    {code:<10} {fam:<14} {rel}:{line}");
    }
    if let Some(path) = csv {
        let mut buf = String::from("family,code,file,line\n");
        for (fam, code, rel, line) in &anomalies {
            buf.push_str(&format!(
                "{},{},{},{}\n",
                csv_field(fam),
                csv_field(code),
                csv_field(rel),
                line
            ));
        }
        if fs::write(path, buf).is_ok() {
            println!("  明细：{path}");
        }
    }
    println!("{}", "-".repeat(72));
    if anomalies.is_empty() {
        println!("  结论：PASS（章内配对零残余）");
    } else {
        println!("  结论：FAIL");
    }
    u8::from(check && !anomalies.is_empty())
}

fn csv_field(s: &str) -> String {
    if s.contains(',') || s.contains('"') || s.contains('\n') || s.contains('\r') {
        format!("\"{}\"", s.replace('"', "\"\""))
    } else {
        s.to_string()
    }
}

fn temp_dir(tag: &str) -> PathBuf {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map_or(0, |d| d.as_nanos());
    std::env::temp_dir().join(format!("{tag}_{}_{}", std::process::id(), nanos))
}

fn write_file(path: &Path, text: &str) {
    if let Some(parent) = path.parent() {
        let _ = fs::create_dir_all(parent);
    }
    let _ = fs::write(path, text);
}

pub(crate) fn selftest() -> u8 {
    let mut bad: Vec<String> = Vec::new();

    // 组 1：数值序配对 + 字典序负向对照 + P1/P2。
    let td = temp_dir("aporder1");
    let root = td.join("tree");
    let vol = root.join("第01卷-测试/第001章-测试");
    write_file(
        &vol.join("001.0-章级综合/001.0.9-批注.md"),
        "# t\n\n<!-- FAM:BEGIN x -->\n正文\n",
    );
    write_file(
        &vol.join("001.0-章级综合/001.0.10-增补.md"),
        "# t\n\n正文\n<!-- FAM:END -->\n",
    );
    let (m, k) = collect(&root);
    let (a1, _) = judge(&m, &k, false);
    if !a1.is_empty() {
        bad.push(format!("配对跨 .9/.10 应零异常，实得 {a1:?}"));
    }
    let (a2, _) = judge(&m, &k, true);
    if a2.len() != 2 {
        bad.push(format!("字典序负向对照应得 2 条伪报，实得 {}", a2.len()));
    }
    write_file(
        &vol.join("001.0-章级综合/001.0.11-孤儿.md"),
        "# t\n\n<!-- FAM:END -->\n",
    );
    let (m, k) = collect(&root);
    let (a3, _) = judge(&m, &k, false);
    if !a3
        .iter()
        .any(|x| x.1 == "P1-孤儿END" && x.2.ends_with("001.0.11-孤儿.md"))
    {
        bad.push(format!("未命中 P1 孤儿 END：{a3:?}"));
    }
    write_file(
        &vol.join("001.0-章级综合/001.0.12-未配.md"),
        "# t\n\n<!-- FAM:BEGIN y -->\n正文\n",
    );
    let (m, k) = collect(&root);
    let (a4, _) = judge(&m, &k, false);
    if !a4
        .iter()
        .any(|x| x.1 == "P2-未配BEGIN" && x.2.ends_with("001.0.12-未配.md"))
    {
        bad.push(format!("未命中 P2 未配 BEGIN：{a4:?}"));
    }
    let _ = fs::remove_dir_all(&td);

    // 组 2：中文形态、block 豁免、P4。
    let td = temp_dir("aporder2");
    let root = td.join("tree");
    let vol = root.join("第02卷-测试/第002章-测试/002.0-章级综合");
    write_file(
        &vol.join("002.0.1-开始.md"),
        "# t\n\n<!-- CN:开始 -->\n正文\n",
    );
    write_file(
        &vol.join("002.0.2-结束.md"),
        "# t\n\n正文\n<!-- CN:结束 -->\n",
    );
    let (m, k) = collect(&root);
    let (a5, _) = judge(&m, &k, false);
    if !a5.is_empty() {
        bad.push(format!("中文 开始／结束 同族应零异常，实得 {a5:?}"));
    }
    write_file(&vol.join("002.0.3-块开.md"), "# t\n\n<!-- BLK:x -->\n");
    write_file(&vol.join("002.0.4-块闭.md"), "# t\n\n<!-- /BLK -->\n");
    let (m, k) = collect(&root);
    let (a6, _) = judge(&m, &k, false);
    if a6.iter().any(|x| x.0 == "BLK") {
        bad.push(format!("block 家族不应由本脚本判：{a6:?}"));
    }
    write_file(&vol.join("002.0.5-未闭合.md"), "# t\n\n<!-- BROKEN\n");
    if unclosed_rows(&root).is_empty() {
        bad.push("未命中 P4 未闭合注释".to_string());
    }
    let _ = fs::remove_dir_all(&td);

    // 组 3：跨章一孤一未配。
    let td = temp_dir("aporder3");
    let root = td.join("tree");
    let d1 = root.join("第03卷-测试/第003章-测试/003.0-章级综合");
    let d2 = root.join("第03卷-测试/第004章-测试/004.0-章级综合");
    write_file(&d1.join("003.0.1-a.md"), "# t\n\n<!-- XC:BEGIN -->\n正文\n");
    write_file(&d2.join("004.0.1-b.md"), "# t\n\n正文\n<!-- XC:END -->\n");
    let (m, k) = collect(&root);
    let (a7, _) = judge(&m, &k, false);
    let mut codes: Vec<&str> = a7
        .iter()
        .filter(|x| x.0 == "XC")
        .map(|x| x.1.as_str())
        .collect();
    codes.sort_unstable();
    if codes != ["P1-孤儿END", "P2-未配BEGIN"] {
        bad.push(format!("跨章配对应拆成一孤一未配，实得 {a7:?}"));
    }
    if a7.len() != 2 {
        bad.push(format!("跨章异常总数应为 2，实得 {}", a7.len()));
    }
    let _ = fs::remove_dir_all(&td);

    if bad.is_empty() {
        println!(
            "判据非空自检 PASS：10 项（数值序配对 1／字典序负向对照 2／P1 3／P2 4／中文形态 5／block 豁免 6／P4 7／跨章拆解 8—10）"
        );
        0
    } else {
        eprintln!("判据非空自检 FAIL：");
        for b in &bad {
            eprintln!("  {b}");
        }
        1
    }
}

pub fn run(root: &Path, argv: &[String], default_root: &Path) -> Result<ExitCode> {
    let mut scan_root: Option<String> = None;
    let mut check = false;
    let mut csv: Option<String> = None;
    let mut selftest_flag = false;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--root" => {
                i += 1;
                scan_root = argv.get(i).cloned();
            }
            "--check" => check = true,
            "--csv" => {
                i += 1;
                csv = argv.get(i).cloned();
            }
            "--selftest" => selftest_flag = true,
            other => anyhow::bail!("未知参数：{other}"),
        }
        i += 1;
    }
    if selftest_flag {
        return Ok(ExitCode::from(selftest()));
    }
    let target: PathBuf = match scan_root {
        Some(r) => {
            let pb = PathBuf::from(r);
            if pb.is_absolute() { pb } else { root.join(pb) }
        }
        None => default_root.to_path_buf(),
    };
    Ok(ExitCode::from(run_gate(&target, check, csv.as_deref())))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn family_forms() {
        assert_eq!(family_of("FAM:BEGIN x"), Some(("FAM".to_string(), "begin")));
        assert_eq!(family_of("FAM:END"), Some(("FAM".to_string(), "end")));
        assert_eq!(family_of("CN:开始"), Some(("CN".to_string(), "begin")));
        assert_eq!(family_of("/BLK"), Some(("BLK".to_string(), "close")));
        assert_eq!(family_of("ROW_MINE: x"), None);
    }

    #[test]
    fn numeric_order() {
        assert_eq!(num_tuple("001.0.10-x"), vec![1, 0, 10]);
        assert_eq!(num_tuple("001.0.9-x"), vec![1, 0, 9]);
    }
}
