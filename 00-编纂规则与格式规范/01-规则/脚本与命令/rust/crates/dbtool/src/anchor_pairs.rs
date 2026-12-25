//! `dbtool audit-anchor-pairs` —— 第三十三件：成对锚配平审计
//! （替代 `audit_anchor_pairs.py`；只读，`--json`／`--csv` 落明细除外）。
//!
//! 对象：`05-卷册大纲/` 树内 `.md` 的 HTML 注释锚（多行感知）。家族模式：
//!   * block     open/close 成对（可跨文件），全树 open==close；
//!   * begin_end BEGIN/END，全树 begin==end；单标记豁免；
//!   * single    仅 open，不判平。
//!
//! T4 未闭合注释全局 FAIL；文件级一律 INFO。
//!
//! 退出码：`--check` 仅在 T4／G1／G2 命中时 1；否则 0；根缺失 2。
//! `--selftest` 16 例（family_of 七形态、T4 三态、global_verdicts 六判据）。

use anyhow::Result;
use regex::Regex;
use serde_json::json;
use std::collections::{BTreeMap, HashMap, HashSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

const SINGLE_ANCHOR: [&str; 3] = ["ROW_MINE", "DEEP_ANALYSIS", "COMMIT_MINE"];

fn comment_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?s)<!--(.*?)-->").expect("COMMENT"))
}

fn fam_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^[A-Za-z0-9_\-]+$").expect("FAM"))
}

fn family_of(body: &str) -> Option<(String, &'static str)> {
    let b = body.trim();
    if b.is_empty() {
        return None;
    }
    let first = b.split_whitespace().next().unwrap_or("");
    if let Some(rest) = first.strip_prefix('/') {
        let fam = rest.split(':').next().unwrap_or("");
        if SINGLE_ANCHOR.contains(&fam) || fam.is_empty() {
            return None;
        }
        return Some((fam.to_string(), "close"));
    }
    if first.ends_with("BEGIN") || first.contains(":BEGIN") {
        let fam = first.split(':').next().unwrap_or("");
        if SINGLE_ANCHOR.contains(&fam) || fam.is_empty() {
            return None;
        }
        return Some((fam.to_string(), "begin"));
    }
    if first.ends_with("END") || first.contains(":END") {
        let fam = first.split(':').next().unwrap_or("");
        if SINGLE_ANCHOR.contains(&fam) || fam.is_empty() {
            return None;
        }
        return Some((fam.to_string(), "end"));
    }
    let fam = first.split(':').next().unwrap_or("");
    if SINGLE_ANCHOR.contains(&fam) || fam.is_empty() || !fam_re().is_match(fam) {
        return None;
    }
    Some((fam.to_string(), "open"))
}

fn has_unclosed(text: &str) -> bool {
    comment_re().replace_all(text, "").contains("<!--")
}

fn read_text(p: &Path) -> String {
    fs::read_to_string(p).unwrap_or_else(|_| {
        let bytes = fs::read(p).unwrap_or_default();
        String::from_utf8_lossy(&bytes).into_owned()
    })
}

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
    out.sort_by_key(|(rel, _)| rel.to_lowercase());
    out
}

struct ScanOut {
    n_files: usize,
    kinds: BTreeMap<String, HashSet<&'static str>>,
    totals: HashMap<(String, &'static str), i64>,
    files_bad: usize,
    rows: Vec<Row>,
    type_totals: HashMap<&'static str, i64>,
    gfails: Vec<(&'static str, String, String)>,
    t4: i64,
}

#[derive(Clone)]
struct Row {
    code: &'static str,
    family: String,
    file: String,
    detail: String,
}

fn mode_of(fam: &str, kinds: &BTreeMap<String, HashSet<&'static str>>) -> &'static str {
    let ks = kinds.get(fam);
    if ks.map(|s| s.contains("close")).unwrap_or(false) {
        return "block";
    }
    if ks
        .map(|s| s.contains("begin") || s.contains("end"))
        .unwrap_or(false)
    {
        return "begin_end";
    }
    "single"
}

fn global_verdicts(
    kinds: &BTreeMap<String, HashSet<&'static str>>,
    totals: &HashMap<(String, &'static str), i64>,
) -> Vec<(&'static str, String, String)> {
    let mut fails = Vec::new();
    for fam in kinds.keys() {
        let mode = mode_of(fam, kinds);
        let get = |k: &'static str| *totals.get(&(fam.clone(), k)).unwrap_or(&0);
        let (o, c, b, e) = (get("open"), get("close"), get("begin"), get("end"));
        if mode == "block" && o != c {
            fails.push(("G1", fam.clone(), format!("open={o} != close={c}")));
        }
        if mode == "begin_end" && b != e {
            fails.push(("G2", fam.clone(), format!("BEGIN={b} != END={e}")));
        }
    }
    fails
}

fn scan(root: &Path) -> ScanOut {
    let entries = collect_md(root);
    let mut kinds: BTreeMap<String, HashSet<&'static str>> = BTreeMap::new();
    let mut totals: HashMap<(String, &'static str), i64> = HashMap::new();
    let mut n_files = 0usize;
    for (rel, path) in &entries {
        let first = rel.split('/').next().unwrap_or("");
        if matches!(first, "目录" | "映射") {
            continue;
        }
        n_files += 1;
        let text = read_text(path);
        for m in comment_re().captures_iter(&text) {
            if let Some((fam, kind)) = family_of(m.get(1).map(|x| x.as_str()).unwrap_or("")) {
                kinds.entry(fam.clone()).or_default().insert(kind);
                *totals.entry((fam, kind)).or_insert(0) += 1;
            }
        }
    }

    let mut files_bad = 0usize;
    let mut rows: Vec<Row> = Vec::new();
    let mut type_totals: HashMap<&'static str, i64> = HashMap::new();
    for (rel, path) in &entries {
        let text = read_text(path);
        let mut anomalies: Vec<Row> = Vec::new();
        if has_unclosed(&text) {
            anomalies.push(Row {
                code: "T4",
                family: String::new(),
                file: rel.clone(),
                detail: "存在未闭合的 <!-- 注释".to_string(),
            });
        }
        for a in &anomalies {
            *type_totals.entry(a.code).or_insert(0) += 1;
        }
        if !anomalies.is_empty() {
            files_bad += 1;
            rows.extend(anomalies);
        }
    }
    let gfails = global_verdicts(&kinds, &totals);
    let t4 = *type_totals.get("T4").unwrap_or(&0);
    ScanOut {
        n_files,
        kinds,
        totals,
        files_bad,
        rows,
        type_totals,
        gfails,
        t4,
    }
}

fn csv_field(s: &str) -> String {
    if s.contains(',') || s.contains('"') || s.contains('\n') || s.contains('\r') {
        format!("\"{}\"", s.replace('"', "\"\""))
    } else {
        s.to_string()
    }
}

fn display_root(root: &Path) -> String {
    root.to_string_lossy()
        .replace('/', std::path::MAIN_SEPARATOR_STR)
}

fn run_gate(root: &Path, check: bool, json_path: Option<&str>, csv_path: Option<&str>) -> u8 {
    if !root.exists() {
        eprintln!("根目录不存在：{}", root.display());
        return 2;
    }
    let out = scan(root);
    println!("{}", "=".repeat(72));
    println!("成对锚配平审计（根：{}）", display_root(root));
    println!("{}", "=".repeat(72));
    println!(
        "  扫描 .md：{}；T4 文件：{}；文件级 INFO 明细 {} 行",
        out.n_files,
        out.files_bad,
        out.rows.len()
    );
    let mut tt: Vec<(&'static str, i64)> = out.type_totals.iter().map(|(k, v)| (*k, *v)).collect();
    tt.sort();
    let tt_s = if tt.is_empty() {
        "无".to_string()
    } else {
        tt.iter()
            .map(|(k, v)| format!("{k}={v}"))
            .collect::<Vec<_>>()
            .join("；")
    };
    println!("  文件级类型（INFO）：{tt_s}");
    println!();
    println!("  家族模式与全树配平（模式｜open/close｜begin/end｜判定）：");
    for fam in out.kinds.keys() {
        let mode = mode_of(fam, &out.kinds);
        let get = |k: &'static str| *out.totals.get(&(fam.clone(), k)).unwrap_or(&0);
        let (o, c, b, e) = (get("open"), get("close"), get("begin"), get("end"));
        let ok = match mode {
            "block" => o == c,
            "begin_end" => b == e,
            _ => true,
        };
        println!(
            "    {:<22} {:<9} {:>5}/{:<5} {:>5}/{:<5} {}",
            fam,
            mode,
            o,
            c,
            b,
            e,
            if ok { "PASS" } else { "FAIL" }
        );
    }
    println!();
    let g_s = if out.gfails.is_empty() {
        String::new()
    } else {
        format!(
            "：{}",
            out.gfails
                .iter()
                .map(|(c, f, d)| format!("{c} {f} {d}"))
                .collect::<Vec<_>>()
                .join("；")
        )
    };
    println!(
        "  全局判据：T4={}；G1/G2 失败 {} 项{}",
        out.t4,
        out.gfails.len(),
        g_s
    );

    if let Some(csv) = csv_path {
        if !out.rows.is_empty() {
            let mut buf = String::from("code,family,file,detail\n");
            for r in &out.rows {
                buf.push_str(&format!(
                    "{},{},{},{}\n",
                    csv_field(r.code),
                    csv_field(&r.family),
                    csv_field(&r.file),
                    csv_field(&r.detail)
                ));
            }
            if fs::write(csv, buf).is_ok() {
                println!("  文件级清单：{}（{} 行）", csv, out.rows.len());
            }
        }
    }
    if let Some(jp) = json_path {
        let family_mode: BTreeMap<&String, &str> = out
            .kinds
            .keys()
            .map(|f| (f, mode_of(f, &out.kinds)))
            .collect();
        let mut fam_totals: BTreeMap<String, i64> = BTreeMap::new();
        for ((f, k), v) in &out.totals {
            fam_totals.insert(format!("{f}|{k}"), *v);
        }
        let gfails_json: Vec<_> = out
            .gfails
            .iter()
            .map(|(c, f, d)| json!([c, f, d]))
            .collect();
        let rows_json: Vec<_> = out
            .rows
            .iter()
            .map(|r| {
                json!({
                    "code": r.code,
                    "family": r.family,
                    "file": r.file,
                    "detail": r.detail,
                })
            })
            .collect();
        let val = json!({
            "root": display_root(root),
            "files": out.n_files,
            "family_mode": family_mode,
            "fam_totals": fam_totals,
            "type_totals": out.type_totals,
            "global_fail": gfails_json,
            "file_level_anomalies": rows_json,
        });
        if let Ok(text) = serde_json::to_string_pretty(&val) {
            let _ = fs::write(jp, text + "\n");
            println!("  明细 JSON：{}", jp);
        }
    }
    let fails = out.gfails.len() + usize::from(out.t4 > 0);
    println!("{}", "-".repeat(72));
    if fails == 0 {
        println!("  结论：PASS（全树差值归零）");
    } else {
        println!("  结论：FAIL（{} 项全局判据）", fails);
    }
    if check && fails > 0 { 1 } else { 0 }
}

pub(crate) fn selftest() -> u8 {
    let mut bad: Vec<String> = Vec::new();
    let fam_case = |name: &str, body: &str, want_fam: Option<&str>, want_kind: &str| {
        let got = family_of(body);
        let ok = match (want_fam, got.as_ref()) {
            (None, None) => true,
            (Some(f), Some((gf, gk))) => gf == f && *gk == want_kind,
            _ => false,
        };
        if !ok {
            format!("{name}: family_of 期望 {want_fam:?}/{want_kind} 实得 {got:?}")
        } else {
            String::new()
        }
    };
    let mut push = |s: String| {
        if !s.is_empty() {
            bad.push(s);
        }
    };
    push(fam_case("close", "/FAM", Some("FAM"), "close"));
    push(fam_case("close-arg", "/DB_REF:x", Some("DB_REF"), "close"));
    push(fam_case(
        "begin",
        "REVIEW-ANNOT:BEGIN 2026-10-14 x",
        Some("REVIEW-ANNOT"),
        "begin",
    ));
    push(fam_case(
        "end",
        "W172-YT-ROUTE:END",
        Some("W172-YT-ROUTE"),
        "end",
    ));
    push(fam_case(
        "open",
        "COL_SCAN v20260914-lit",
        Some("COL_SCAN"),
        "open",
    ));
    push(fam_case(
        "open-arg",
        "MAIL_INSIGHT: marc:123",
        Some("MAIL_INSIGHT"),
        "open",
    ));
    push(fam_case("single-anchor", "ROW_MINE: a.b.1", None, "other"));
    push(fam_case("empty", "", None, "other"));

    let t4_case = |name: &str, text: &str, want: bool| {
        if has_unclosed(text) != want {
            format!(
                "{name}: has_unclosed 期望 {want} 实得 {}",
                has_unclosed(text)
            )
        } else {
            String::new()
        }
    };
    push(t4_case("closed-only", "<!-- A -->\n正文\n", false));
    push(t4_case("unclosed", "<!-- A\n正文", true));
    push(t4_case(
        "closed-then-unclosed",
        "<!-- A -->\n<!-- B\n",
        true,
    ));

    let g_case = |name: &str,
                  kinds: &[(&str, &[&'static str])],
                  totals: &[(&str, &'static str, i64)],
                  want: &[&str]| {
        let mut km: BTreeMap<String, HashSet<&'static str>> = BTreeMap::new();
        for (f, ks) in kinds {
            km.insert(f.to_string(), ks.iter().copied().collect());
        }
        let mut tm: HashMap<(String, &'static str), i64> = HashMap::new();
        for (f, k, v) in totals {
            tm.insert((f.to_string(), *k), *v);
        }
        let got = global_verdicts(&km, &tm);
        let mut codes: Vec<&str> = got.iter().map(|x| x.0).collect();
        codes.sort();
        let mut w: Vec<&str> = want.to_vec();
        w.sort();
        if codes != w {
            format!("{name}: global_verdicts 期望 {w:?} 实得 {got:?}")
        } else {
            String::new()
        }
    };
    push(g_case(
        "block-ok",
        &[("F", &["open", "close"])],
        &[("F", "open", 2), ("F", "close", 2)],
        &[],
    ));
    push(g_case(
        "block-fail",
        &[("F", &["open", "close"])],
        &[("F", "open", 2), ("F", "close", 1)],
        &["G1"],
    ));
    push(g_case(
        "be-ok",
        &[("F", &["begin", "end"])],
        &[("F", "begin", 3), ("F", "end", 3)],
        &[],
    ));
    push(g_case(
        "be-fail",
        &[("F", &["begin", "end"])],
        &[("F", "begin", 3), ("F", "end", 2)],
        &["G2"],
    ));
    push(g_case(
        "mixed-opens-exempt",
        &[("F", &["open", "begin", "end"])],
        &[("F", "open", 702), ("F", "begin", 1), ("F", "end", 1)],
        &[],
    ));
    push(g_case(
        "single-exempt",
        &[("F", &["open"])],
        &[("F", "open", 99)],
        &[],
    ));

    if bad.is_empty() {
        println!(
            "判据非空自检 PASS：16 例（family_of 七形态、T4 三态、global_verdicts 六判据含混合家族豁免）"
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
    let mut json_path: Option<String> = None;
    let mut csv_path: Option<String> = None;
    let mut selftest_flag = false;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--root" => {
                i += 1;
                scan_root = Some(argv.get(i).cloned().unwrap_or_default());
            }
            "--check" => check = true,
            "--json" => {
                i += 1;
                json_path = Some(argv.get(i).cloned().unwrap_or_default());
            }
            "--csv" => {
                i += 1;
                csv_path = Some(argv.get(i).cloned().unwrap_or_default());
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
    Ok(ExitCode::from(run_gate(
        &target,
        check,
        json_path.as_deref(),
        csv_path.as_deref(),
    )))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn family_modes() {
        assert_eq!(family_of("/FAM"), Some(("FAM".to_string(), "close")));
        assert_eq!(
            family_of("REVIEW-ANNOT:BEGIN x"),
            Some(("REVIEW-ANNOT".to_string(), "begin"))
        );
        assert_eq!(family_of("ROW_MINE: a.b.1"), None);
        assert_eq!(family_of(""), None);
    }
}
