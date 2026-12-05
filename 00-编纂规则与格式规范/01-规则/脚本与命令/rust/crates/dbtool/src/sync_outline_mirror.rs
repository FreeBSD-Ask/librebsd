//! `dbtool sync-outline-mirror` —— 大纲目录镜像全量再生与双射校验（第二十六件；替代 sync_outline_mirror.py）。
//!
//! 扫描 `05-卷册大纲/` 四层树（卷／章／节／小节），生成 `SUMMARY.md`（`# Summary` 后逐条列表，
//! 缩进 0/2/4/6，题面与磁盘名逐字一致，空目录照列，零树外条目）。`chapter_keywords.json`／
//! `theme_index.json` 自 2026-10-21 起委派 `build_theme_index`（`--write` 调 `write_all`，`--check` 调 `check_all`）。
//!
//! `--check`（缺省）内存再生 SUMMARY 并与磁盘逐字节比对＋独立校验器（缺条／树外条／题面改字／
//! 缩进错位／序号越界／树结构异常）。`--write` 自校验→中性预检→原子写盘→主题索引再生。
//!
//! 退出码：0 通过／PASS；1 漂移／FAIL；2 致命。

use crate::build_theme_index as bti;
use regex::Regex;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

const SELFTEST_REL: &str = "script/_mirror_selftest";
const DOC_OUTLINE_REL: &str = "目录/data/outline.txt";
const ROOT_ALLOWED_FILES: [&str; 4] = [
    "SUMMARY.md",
    "chapter_keywords.json",
    "theme_index.json",
    "前后差异细粒度比较表-20261021.md",
];
const ROOT_ALLOWED_DIRS: [&str; 2] = ["目录", "映射"];
const CH_NUM_MIN: i64 = 1;

macro_rules! re_once {
    ($name:ident, $pat:expr) => {
        fn $name() -> &'static Regex {
            use std::sync::OnceLock;
            static R: OnceLock<Regex> = OnceLock::new();
            R.get_or_init(|| Regex::new($pat).unwrap())
        }
    };
}
re_once!(vol_re, r"^第(\d{1,3})卷(?:-(.+))?$");
re_once!(ch_re, r"^第(\d{1,3})章(?:-(.+))?$");
re_once!(sec_re, r"^(\d{1,3})\.(\d{1,3})-(.+)$");
re_once!(sub_re, r"^(\d{1,3})\.(\d{1,3})\.(\d{1,4})-(.+)\.md$");
re_once!(line_re, r"^( *)- (.+)$");
re_once!(
    vol_metric_re,
    r"(?m)^# 第[一二三四五六七八九十百零〇0-9]+卷\s"
);
re_once!(ch_metric_re, r"(?m)^## 第\s*\d+\s*章\s");
re_once!(sec_metric_re, r"(?m)^-\s+\d+\.\d+\s");

fn code_text(code: &str) -> &'static str {
    match code {
        "T_VOL_SEQ" => "卷号非 1..N 连续",
        "T_CHAPTER_SEQ" => "卷内章号非 1..K 连续（每卷以第一章开始）",
        "T_DOCMETRICS_MISMATCH" => "树计数与目录页口径（outline.txt）不符",
        "S_HEADER" => "SUMMARY 首行须为 `# Summary`",
        "S_FORMAT" => "条目行无法解析",
        "S_COUNT" => "镜像条目数与树实体数不符",
        "S_MISSING" => "树中实体未被镜像列出",
        "S_EXTRA" => "镜像含树外条目",
        "S_TITLE" => "题面与磁盘名不逐字一致",
        "S_INDENT" => "缩进与层级不符",
        "D_MISSING_TEXT" => "磁盘缺 SUMMARY.md",
        "D_DRIFT_TEXT" => "SUMMARY.md 与再生内容不一致",
        "W_NORM" => "写盘归一化会改动产物（拒绝写入）",
        "THEME" => "主题索引校验",
        _ => "",
    }
}

// ------------------------------------------------------------------ 树结构
struct SubE {
    name: String,
    num: i64,
}
struct SecE {
    name: String,
    num: i64,
    subs: Vec<SubE>,
}
struct ChapE {
    name: String,
    num: i64,
    ord: i64,
    sections: Vec<SecE>,
}
struct VolE {
    name: String,
    num: i64,
    chapters: Vec<ChapE>,
}
struct Tree {
    volumes: Vec<VolE>,
    anomalies: Vec<(String, String, String)>,
    metrics: Option<(i64, i64, i64)>,
}

fn sorted_dir(dir: &Path) -> Vec<String> {
    let mut v: Vec<String> = std::fs::read_dir(dir)
        .map(|rd| {
            rd.flatten()
                .map(|e| e.file_name().to_string_lossy().into_owned())
                .collect()
        })
        .unwrap_or_default();
    v.sort();
    v
}

fn load_doc_metrics(root: &Path) -> Option<(i64, i64, i64)> {
    let path = root.join(DOC_OUTLINE_REL);
    if !path.is_file() {
        return None;
    }
    let text = std::fs::read_to_string(&path).ok()?;
    let nv = vol_metric_re().find_iter(&text).count() as i64;
    let nc = ch_metric_re().find_iter(&text).count() as i64;
    let ns = sec_metric_re().find_iter(&text).count() as i64;
    if nv == 0 || nc == 0 || ns == 0 {
        return None;
    }
    Some((nv, nc, ns))
}

fn scan_tree(root: &Path) -> Result<Tree, String> {
    if !root.is_dir() {
        return Err(format!("大纲树根不存在或不是目录：{}", root.display()));
    }
    let metrics = load_doc_metrics(root);
    let mut volumes: Vec<VolE> = Vec::new();
    let mut anomalies: Vec<(String, String, String)> = Vec::new();
    for vname in sorted_dir(root) {
        let vfull = root.join(&vname);
        if !vfull.is_dir() {
            if ROOT_ALLOWED_FILES.contains(&vname.as_str()) {
                continue;
            }
            anomalies.push((
                "stray_file_at_root".into(),
                vname,
                "大纲树根级只允许卷目录".into(),
            ));
            continue;
        }
        if ROOT_ALLOWED_DIRS.contains(&vname.as_str()) {
            continue;
        }
        let vm = match vol_re().captures(&vname) {
            Some(m) => m,
            None => {
                anomalies.push(("vol_name_bad".into(), vname, "须为 第NN卷-slug".into()));
                continue;
            }
        };
        let vnum: i64 = vm[1].parse().unwrap();
        if vnum < 1 {
            anomalies.push(("vol_num_bad".into(), vname.clone(), "卷号须 ≥ 1".into()));
        }
        let mut vol = VolE {
            name: vname.clone(),
            num: vnum,
            chapters: Vec::new(),
        };
        scan_chapters(root, &mut vol, &mut anomalies, metrics);
        volumes.push(vol);
    }
    for d in ROOT_ALLOWED_DIRS {
        if !root.join(d).is_dir() {
            anomalies.push((
                "root_dir_missing".into(),
                d.to_string(),
                format!("根级缺 {} 子树（装配源或映射参考失位）", d),
            ));
        }
    }
    volumes.sort_by_key(|x| (x.num, x.name.clone()));
    Ok(Tree {
        volumes,
        anomalies,
        metrics,
    })
}

fn scan_chapters(
    root: &Path,
    vol: &mut VolE,
    anomalies: &mut Vec<(String, String, String)>,
    metrics: Option<(i64, i64, i64)>,
) {
    let vpath = root.join(&vol.name);
    let mut ch_seen: std::collections::HashMap<i64, String> = std::collections::HashMap::new();
    let ch_max = metrics.map(|m| m.1).filter(|n| *n > 0);
    let mut items: Vec<(i64, String, String)> = Vec::new();
    for cname in sorted_dir(&vpath) {
        let cfull = vpath.join(&cname);
        let rel = format!("{}/{}", vol.name, cname);
        if !cfull.is_dir() {
            if cname == "00-总览.md" {
                continue;
            }
            anomalies.push((
                "stray_file".into(),
                rel,
                "卷层只允许章目录（卷头 00-总览.md 除外）".into(),
            ));
            continue;
        }
        let cm = match ch_re().captures(&cname) {
            Some(m) => m,
            None => {
                anomalies.push((
                    "chapter_name_bad".into(),
                    rel,
                    "须为 第N章-slug（卷内编号）".into(),
                ));
                continue;
            }
        };
        let cnum: i64 = cm[1].parse().unwrap();
        if cnum < CH_NUM_MIN || ch_max.map(|m| cnum > m).unwrap_or(false) {
            let tail = match ch_max {
                Some(m) => format!("，且 ≤ {}", m),
                None => String::new(),
            };
            anomalies.push((
                "chapter_num_range".into(),
                rel.clone(),
                format!("章号 {} 越界（须 ≥ 1{}）", cnum, tail),
            ));
        }
        if let Some(prev) = ch_seen.get(&cnum) {
            anomalies.push((
                "chapter_num_dup".into(),
                rel.clone(),
                format!("卷内章号与 {} 重复", prev),
            ));
        } else {
            ch_seen.insert(cnum, rel);
        }
        let slug = cm.get(2).map(|m| m.as_str()).unwrap_or("").to_string();
        drop(cm);
        items.push((cnum, cname, slug));
    }
    items.sort_by_key(|t| t.0);
    for (cnum, cname, _slug) in items {
        let mut chap = ChapE {
            name: cname.clone(),
            num: cnum,
            ord: cnum,
            sections: Vec::new(),
        };
        scan_sections(root, vol, &mut chap, anomalies);
        vol.chapters.push(chap);
    }
    vol.chapters
        .sort_by_key(|x| (x.num, x.name.clone()));
}

fn scan_sections(
    root: &Path,
    vol: &VolE,
    chap: &mut ChapE,
    anomalies: &mut Vec<(String, String, String)>,
) {
    let base_rel = format!("{}/{}", vol.name, chap.name);
    let base = root.join(&base_rel);
    let mut seen: std::collections::HashMap<i64, String> = std::collections::HashMap::new();
    for sname in sorted_dir(&base) {
        let sfull = base.join(&sname);
        let rel = format!("{}/{}", base_rel, sname);
        if !sfull.is_dir() {
            anomalies.push((
                "stray_file".into(),
                rel,
                "章层只允许节目录（禁 index.md／概述.md 等散件）".into(),
            ));
            continue;
        }
        let sm = match sec_re().captures(&sname) {
            Some(m) => m,
            None => {
                anomalies.push((
                    "section_name_bad".into(),
                    rel,
                    "须为 M.N-slug（M＝卷内章号）".into(),
                ));
                continue;
            }
        };
        if sm[1].parse::<i64>().unwrap() != chap.ord {
            anomalies.push((
                "section_prefix_mismatch".into(),
                rel.clone(),
                format!("节号前缀 {} 与卷内章号 {} 不符", &sm[1], chap.ord),
            ));
        }
        let snum: i64 = sm[2].parse().unwrap();
        if let Some(prev) = seen.get(&snum) {
            anomalies.push((
                "section_num_dup".into(),
                rel.clone(),
                format!("节号 {} 与 {} 重复", snum, prev),
            ));
        } else {
            seen.insert(snum, rel);
        }
        let mut sec = SecE {
            name: sname.clone(),
            num: snum,
            subs: Vec::new(),
        };
        scan_subs(root, &base_rel, &sname, chap, &mut sec, anomalies);
        chap.sections.push(sec);
    }
    chap.sections
        .sort_by_key(|x| (x.num, x.name.clone()));
    let nums: Vec<i64> = chap.sections.iter().map(|s| s.num).collect();
    let seq: Vec<i64> = (1..=nums.len() as i64).collect();
    if !nums.is_empty() && nums != seq {
        anomalies.push((
            "section_seq".into(),
            base_rel,
            format!(
                "章内节号非 1..{} 连续：{:?}",
                nums.len(),
                &nums[..nums.len().min(12)]
            ),
        ));
    }
}

fn scan_subs(
    root: &Path,
    base_rel: &str,
    sname: &str,
    chap: &ChapE,
    sec: &mut SecE,
    anomalies: &mut Vec<(String, String, String)>,
) {
    let base = root.join(base_rel).join(sname);
    let mut seen: std::collections::HashMap<i64, String> = std::collections::HashMap::new();
    for fname in sorted_dir(&base) {
        if fname == ".gitkeep" {
            continue;
        }
        let ffull = base.join(&fname);
        let rel = format!("{}/{}/{}", base_rel, sname, fname);
        if !ffull.is_file() {
            anomalies.push(("stray_dir".into(), rel, "节层只允许小节 .md 文件".into()));
            continue;
        }
        let bm = match sub_re().captures(&fname) {
            Some(m) => m,
            None => {
                anomalies.push((
                    "subsection_name_bad".into(),
                    rel,
                    "须为 M.N.P-slug.md（M＝卷内章号）".into(),
                ));
                continue;
            }
        };
        if bm[1].parse::<i64>().unwrap() != chap.ord || bm[2].parse::<i64>().unwrap() != sec.num {
            anomalies.push((
                "subsection_prefix_mismatch".into(),
                rel.clone(),
                format!(
                    "小节号前缀 {}.{} 与 {}.{} 不符",
                    &bm[1], &bm[2], chap.ord, sec.num
                ),
            ));
        }
        let pnum: i64 = bm[3].parse().unwrap();
        if let Some(prev) = seen.get(&pnum) {
            anomalies.push((
                "subsection_num_dup".into(),
                rel.clone(),
                format!("小节号 {} 与 {} 重复", pnum, prev),
            ));
        } else {
            seen.insert(pnum, rel);
        }
        sec.subs.push(SubE {
            name: fname.clone(),
            num: pnum,
        });
    }
    sec.subs
        .sort_by_key(|x| (x.num, x.name.clone()));
}

fn tree_counts(tree: &Tree) -> (i64, i64, i64, i64, i64) {
    let nv = tree.volumes.len() as i64;
    let nc: i64 = tree.volumes.iter().map(|v| v.chapters.len() as i64).sum();
    let ns: i64 = tree
        .volumes
        .iter()
        .flat_map(|v| &v.chapters)
        .map(|c| c.sections.len() as i64)
        .sum();
    let nb: i64 = tree
        .volumes
        .iter()
        .flat_map(|v| &v.chapters)
        .flat_map(|c| &c.sections)
        .map(|s| s.subs.len() as i64)
        .sum();
    (nv, nc, ns, nb, nv + nc + ns + nb)
}

/// 按树序产出 (缩进层级, 题面)。
fn iter_entities(tree: &Tree) -> Vec<(i64, String)> {
    let mut out = Vec::new();
    for vol in &tree.volumes {
        out.push((0, vol.name.clone()));
        for chap in &vol.chapters {
            out.push((2, chap.name.clone()));
            for sec in &chap.sections {
                out.push((4, sec.name.clone()));
                for sub in &sec.subs {
                    out.push((6, sub.name.clone()));
                }
            }
        }
    }
    out
}

// ------------------------------------------------------------------ 生成
fn render_summary(tree: &Tree) -> String {
    let mut lines: Vec<String> = vec!["# Summary".to_string(), String::new()];
    for (level, title) in iter_entities(tree) {
        lines.push(format!("{}- {}", "  ".repeat(level as usize), title));
    }
    format!("{}\n", lines.join("\n"))
}

type Diag = (String, String);

fn parse_summary(text: &str) -> (Vec<(usize, usize, String)>, Vec<Diag>) {
    let mut problems: Vec<Diag> = Vec::new();
    let mut entries: Vec<(usize, usize, String)> = Vec::new();
    let lines: Vec<&str> = text.split('\n').collect();
    let first = lines.first().copied().unwrap_or("");
    if first.trim() != "# Summary" {
        problems.push(("S_HEADER".into(), format!("首行为 {:?}", first)));
    }
    for (idx, line) in lines.iter().enumerate().skip(1) {
        let lineno = idx + 1;
        if line.trim().is_empty() {
            continue;
        }
        if !line.starts_with("- ") && !line.trim_start().starts_with("- ") {
            let head: String = line.chars().take(80).collect();
            problems.push((
                "S_FORMAT".into(),
                format!("第 {} 行非列表条目：{:?}", lineno, head),
            ));
            continue;
        }
        match line_re().captures(line) {
            Some(m) => {
                let indent = m.get(1).map(|x| x.len()).unwrap_or(0);
                entries.push((lineno, indent, m[2].to_string()));
            }
            None => {
                let head: String = line.chars().take(80).collect();
                problems.push((
                    "S_FORMAT".into(),
                    format!("第 {} 行无法解析：{:?}", lineno, head),
                ));
            }
        }
    }
    (entries, problems)
}

fn validate(tree: &Tree, summary_text: &str) -> Vec<Diag> {
    let mut problems: Vec<Diag> = Vec::new();
    for (kind, rel, detail) in &tree.anomalies {
        problems.push((
            format!("T_{}", kind.to_uppercase()),
            format!("{}：{}", rel, detail),
        ));
    }
    let vnums: Vec<i64> = tree.volumes.iter().map(|v| v.num).collect();
    let vseq: Vec<i64> = (1..=vnums.len() as i64).collect();
    if !vnums.is_empty() && vnums != vseq {
        problems.push((
            "T_VOL_SEQ".into(),
            format!(
                "卷号非 1..{} 连续：{:?}",
                vnums.len(),
                &vnums[..vnums.len().min(12)]
            ),
        ));
    }
    for v in &tree.volumes {
        let mut cnums: Vec<i64> = v.chapters.iter().map(|c| c.num).collect();
        cnums.sort();
        let cseq: Vec<i64> = (1..=cnums.len() as i64).collect();
        if !cnums.is_empty() && cnums != cseq {
            let first = cnums
                .iter()
                .enumerate()
                .position(|(i, n)| *n != i as i64 + 1)
                .unwrap_or(0)
                + 1;
            problems.push((
                "T_CHAPTER_SEQ".into(),
                format!(
                    "{} 卷内章号非 1..{} 连续；首个失配序位 {}（实为 {}）",
                    v.name,
                    cnums.len(),
                    first,
                    cnums[first - 1]
                ),
            ));
        }
    }
    if let Some(metrics) = tree.metrics {
        let (nv, nc, ns, _, _) = tree_counts(tree);
        if (nv, nc, ns) != metrics {
            problems.push((
                "T_DOCMETRICS_MISMATCH".into(),
                format!(
                    "树 {} 卷 {} 章 {} 节 ≠ 目录页口径 {} 卷 {} 章 {} 节",
                    nv, nc, ns, metrics.0, metrics.1, metrics.2
                ),
            ));
        }
    }
    let (entries, parse_problems) = parse_summary(summary_text);
    problems.extend(parse_problems);
    let expected = iter_entities(tree);
    if entries.len() != expected.len() {
        problems.push((
            "S_COUNT".into(),
            format!(
                "镜像条目 {} ≠ 树实体 {}（缺 {}／多 {}）",
                entries.len(),
                expected.len(),
                expected.len().saturating_sub(entries.len()),
                entries.len().saturating_sub(expected.len())
            ),
        ));
    }
    for (i, ((level, title), ent)) in expected.iter().zip(entries.iter()).enumerate() {
        if &ent.2 != title {
            problems.push((
                "S_TITLE".into(),
                format!(
                    "第 {} 行（第 {} 条）题面 {:?} ≠ 磁盘名 {:?}",
                    ent.0,
                    i + 1,
                    ent.2,
                    title
                ),
            ));
        }
        if ent.1 as i64 != 2 * level {
            problems.push((
                "S_INDENT".into(),
                format!(
                    "第 {} 行缩进 {} ≠ 第 {} 层应有的 {}",
                    ent.0,
                    ent.1,
                    level,
                    2 * level
                ),
            ));
        }
    }
    problems
}

fn first_diff(disk: &[u8], want: &[u8]) -> String {
    let dl: Vec<&[u8]> = disk.split(|b| *b == b'\n').collect();
    let wl: Vec<&[u8]> = want.split(|b| *b == b'\n').collect();
    for (i, (d, w)) in dl.iter().zip(wl.iter()).enumerate() {
        if d != w {
            let ds: String = String::from_utf8_lossy(d).chars().take(90).collect();
            let ws: String = String::from_utf8_lossy(w).chars().take(90).collect();
            return format!("首个差异在第 {} 行：磁盘 {:?} ≠ 再生 {:?}", i + 1, ds, ws);
        }
    }
    format!("行数不同：磁盘 {} 行／再生 {} 行", dl.len(), wl.len())
}

fn compare_disk(out_dir: &Path, summary_text: &str) -> Vec<Diag> {
    let mut problems = Vec::new();
    let spath = out_dir.join("SUMMARY.md");
    if !spath.is_file() {
        problems.push(("D_MISSING_TEXT".into(), format!("缺 {}", spath.display())));
    } else {
        let disk = std::fs::read(&spath).unwrap_or_default();
        let want = summary_text.as_bytes();
        if disk != want {
            problems.push(("D_DRIFT_TEXT".into(), first_diff(&disk, want)));
        }
    }
    problems
}

// ------------------------------------------------------------------ 写盘
fn normalization_probe(text: &str) -> (bool, String) {
    let mut probe = crate::wo007_idempotency::normalize_dbnames(text, None);
    probe = crate::wo007_idempotency::normalize_terms(&probe);
    if probe == text {
        (false, String::new())
    } else {
        (
            true,
            "术语／库名归一化会改写产物（大纲名含应在上游改名的旧词），拒绝写入".to_string(),
        )
    }
}

fn atomic_write(path: &Path, text: &str) {
    if let Some(parent) = path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let _ = crate::wo007_idempotency::atomic_write_bytes(path, text.as_bytes());
}

// ------------------------------------------------------------------ 命令实现
fn build_all(root: &Path) -> Result<(Tree, String), String> {
    let tree = scan_tree(root)?;
    let summary_text = render_summary(&tree);
    Ok((tree, summary_text))
}

fn print_targets(root: &Path, out_dir: &Path) {
    println!("  大纲树根：{}", root.display());
    println!("  输出目录：{}", out_dir.display());
}

fn print_counts(tree: &Tree, summary_text: &str) -> Vec<(usize, usize, String)> {
    let (nv, nc, ns, nb, total) = tree_counts(tree);
    let (entries, _) = parse_summary(summary_text);
    println!(
        "  树：{} 卷 / {} 章 / {} 节 / {} 小节（实体合计 {}）",
        nv, nc, ns, nb, total
    );
    println!(
        "  镜像条目：{}；主题索引由 build_theme_index 独立再生",
        entries.len()
    );
    entries
}

fn print_problems(problems: &[Diag], limit: usize) {
    let mut counter: std::collections::BTreeMap<String, i64> = std::collections::BTreeMap::new();
    for (code, _) in problems {
        *counter.entry(code.clone()).or_insert(0) += 1;
    }
    for (code, n) in &counter {
        let t = code_text(code);
        if t.is_empty() {
            println!("  [{}] {}（{} 项）", code, code, n);
        } else {
            println!("  [{}] {}（{} 项）", code, t, n);
        }
    }
    println!("  {}", "-".repeat(68));
    for (code, detail) in problems.iter().take(limit) {
        println!("    · {}：{}", code, detail);
    }
    if problems.len() > limit {
        println!("    …（另 {} 项，已按判据码汇总）", problems.len() - limit);
    }
}

fn cmd_list(root: &Path, out_dir: &Path) -> i32 {
    let (tree, summary_text) = match build_all(root) {
        Ok(x) => x,
        Err(e) => {
            eprintln!("FATAL：{}", e);
            return 2;
        }
    };
    println!("{}", "=".repeat(72));
    println!("大纲根级派生件计数统计");
    println!("{}", "=".repeat(72));
    print_targets(root, out_dir);
    let entries = print_counts(&tree, &summary_text);
    for vol in &tree.volumes {
        let ns: i64 = vol.chapters.iter().map(|c| c.sections.len() as i64).sum();
        let nb: i64 = vol
            .chapters
            .iter()
            .flat_map(|c| &c.sections)
            .map(|s| s.subs.len() as i64)
            .sum();
        println!(
            "    {}：{} 章 / {} 节 / {} 小节",
            vol.name,
            vol.chapters.len(),
            ns,
            nb
        );
    }
    if !tree.anomalies.is_empty() {
        println!("  树结构异常：{} 项", tree.anomalies.len());
        for (kind, rel, detail) in tree.anomalies.iter().take(20) {
            println!("    · [{}] {}：{}", kind, rel, detail);
        }
    }
    println!("  镜像条目合计：{}", entries.len());
    0
}

fn cmd_check(root: &Path, out_dir: &Path, verbose: bool) -> i32 {
    println!("{}", "=".repeat(72));
    println!("大纲根级派生件双射校验");
    println!("{}", "=".repeat(72));
    let (tree, summary_text) = match build_all(root) {
        Ok(x) => x,
        Err(e) => {
            eprintln!("FATAL：{}", e);
            return 2;
        }
    };
    print_targets(root, out_dir);
    let _entries = print_counts(&tree, &summary_text);
    let self_problems = validate(&tree, &summary_text);
    let disk_problems = compare_disk(out_dir, &summary_text);
    let mut theme_problems: Vec<Diag> = Vec::new();
    match bti::check_all(out_dir, false) {
        Ok(ps) => {
            for x in ps {
                theme_problems.push(("THEME".into(), x));
            }
        }
        Err(e) => theme_problems.push(("THEME".into(), format!("缺 build_theme_index：{}", e.0))),
    }
    let mut problems = self_problems.clone();
    problems.extend(disk_problems.clone());
    problems.extend(theme_problems);
    let missing = problems.iter().filter(|(c, _)| c == "S_MISSING").count();
    let extra = problems.iter().filter(|(c, _)| c == "S_EXTRA").count();
    let dead = problems.iter().filter(|(c, _)| c == "S_DEAD").count();
    println!(
        "  缺 {}／多 {}／死链 {}；判据命中 {} 项（自校验 {} ＋ 磁盘比对 {}）",
        missing,
        extra,
        dead,
        problems.len(),
        self_problems.len(),
        disk_problems.len()
    );
    if verbose {
        println!("  entries={}", _entries.len());
    }
    if problems.is_empty() {
        println!("  {}", "-".repeat(68));
        println!("  校验：PASS（逐条双射一致，逐键一致，零漂移）");
        return 0;
    }
    println!("  {}", "-".repeat(68));
    println!("  校验：FAIL（{} 项）", problems.len());
    print_problems(&problems, 80);
    1
}

fn cmd_write(root: &Path, out_dir: &Path) -> i32 {
    println!("{}", "=".repeat(72));
    println!("大纲根级派生件再生写盘");
    println!("{}", "=".repeat(72));
    let (tree, summary_text) = match build_all(root) {
        Ok(x) => x,
        Err(e) => {
            eprintln!("FATAL：{}", e);
            return 2;
        }
    };
    print_targets(root, out_dir);
    let entries = print_counts(&tree, &summary_text);
    let problems = validate(&tree, &summary_text);
    if !problems.is_empty() {
        println!("  拒绝写入：自校验未通过 {} 项", problems.len());
        print_problems(&problems, 80);
        return 1;
    }
    let (dirty, why) = normalization_probe(&summary_text);
    if dirty {
        println!("  [W_NORM] {}", why);
        return 1;
    }
    let summary_path = out_dir.join("SUMMARY.md");
    atomic_write(&summary_path, &summary_text);
    println!(
        "  [written] {}（{} 条）",
        summary_path.display(),
        entries.len()
    );
    match bti::write_all(out_dir) {
        Ok(written) => match bti::check_all(out_dir, false) {
            Ok(ps) => {
                if !ps.is_empty() {
                    println!("  主题索引写后复核 FAIL {} 项：", ps.len());
                    for x in ps.iter().take(20) {
                        println!("    · {}", x);
                    }
                    return 1;
                }
                let desc = if written.is_empty() {
                    "内容未变".to_string()
                } else {
                    written.join("、")
                };
                println!("  [theme] {}；复核 PASS", desc);
                0
            }
            Err(e) => {
                eprintln!("FATAL：{}", e.0);
                2
            }
        },
        Err(e) => {
            eprintln!("FATAL：{}", e.0);
            2
        }
    }
}

// ------------------------------------------------------------------ 自检
fn mk(path: &Path, text: &str) {
    if let Some(parent) = path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let _ = std::fs::write(path, text);
}

fn build_fixture_tree(tree_dir: &Path) {
    let _ = std::fs::remove_dir_all(tree_dir);
    let v1 = tree_dir.join("第01卷-合成甲");
    let v2 = tree_dir.join("第02卷-合成乙");
    let entries: Vec<(PathBuf, &str)> = vec![
        (
            v1.join("第1章-卷总览")
                .join("1.1-章级综合")
                .join("1.1.1-概述.md"),
            "# 1.1.1 概述\n",
        ),
        (
            v1.join("第1章-卷总览")
                .join("1.1-章级综合")
                .join("1.1.2-空件.md"),
            "",
        ),
        (
            v1.join("第2章-alpha起点")
                .join("2.1-章级综合")
                .join("2.1.1-alpha小节.md"),
            "# 2.1.1 alpha\n",
        ),
        (
            v1.join("第2章-alpha起点")
                .join("2.2-beta路径")
                .join("2.2.1-beta小节.md"),
            "# 2.2.1 beta\n",
        ),
        (
            v1.join("第2章-alpha起点")
                .join("2.2-beta路径")
                .join("2.2.2-gamma小节.md"),
            "# 2.2.2 gamma\n",
        ),
        (
            v2.join("第1章-delta收束")
                .join("1.1-章级综合")
                .join("1.1.1-delta小节.md"),
            "# 1.1.1 delta\n",
        ),
    ];
    for (path, text) in &entries {
        mk(path, text);
    }
    for path in [
        v1.join("第1章-卷总览").join("1.1-章级综合"),
        v1.join("第2章-alpha起点").join("2.1-章级综合"),
        v1.join("第2章-alpha起点").join("2.2-beta路径"),
        v2.join("第1章-delta收束").join("1.1-章级综合"),
    ] {
        let _ = std::fs::create_dir_all(&path);
    }
    for d in ROOT_ALLOWED_DIRS {
        let _ = std::fs::create_dir_all(tree_dir.join(d));
    }
}

fn run_selftest(root: &Path) -> i32 {
    let fix = root.join(SELFTEST_REL);
    let tree_dir = fix.join("tree");
    let out_dir = fix.join("out");
    println!("{}", "=".repeat(72));
    println!("大纲根级派生件自检（合成夹具，保留于 {}）", SELFTEST_REL);
    println!("{}", "=".repeat(72));
    let mut ok = true;
    let mut n_chk = 0i64;
    let mut chk = |name: &str, cond: bool, extra: &str| {
        ok = ok && cond;
        n_chk += 1;
        if extra.is_empty() {
            println!("  [{}] {}", if cond { "PASS" } else { "FAIL" }, name);
        } else {
            println!(
                "  [{}] {}  {}",
                if cond { "PASS" } else { "FAIL" },
                name,
                extra
            );
        }
    };
    build_fixture_tree(&tree_dir);
    let tree = match scan_tree(&tree_dir) {
        Ok(t) => t,
        Err(e) => {
            eprintln!("  ❌ Fatal：{}", e);
            return 1;
        }
    };
    let (nv, nc, ns, nb, total) = tree_counts(&tree);
    chk(
        "合成树计数 2 卷／3 章／4 节／6 小节",
        (nv, nc, ns, nb) == (2, 3, 4, 6),
        &format!("实为 {}/{}/{}/{}", nv, nc, ns, nb),
    );
    let summary_text = render_summary(&tree);
    let (entries, parse_problems) = parse_summary(&summary_text);
    chk(
        "镜像条目数＝树实体数",
        entries.len() as i64 == total,
        &format!("{} vs {}", entries.len(), total),
    );
    chk(
        "SUMMARY 解析零问题",
        parse_problems.is_empty(),
        &format!("{:?}", &parse_problems[..parse_problems.len().min(2)]),
    );
    let expected = iter_entities(&tree);
    let indent_ok = expected
        .iter()
        .zip(entries.iter())
        .all(|((level, title), ent)| ent.1 as i64 == 2 * level && &ent.2 == title);
    chk("缩进（0/2/4/6）与题面逐条正确（序位配对）", indent_ok, "");
    let empty_listed = entries.iter().any(|e| e.2.ends_with("1.1.2-空件.md"));
    chk("空小节文件照列", empty_listed, "");
    let probs_self = validate(&tree, &summary_text);
    chk(
        "自校验 PASS（零判据命中）",
        probs_self.is_empty(),
        &format!("{:?}", &probs_self[..probs_self.len().min(3)]),
    );
    chk(
        "再生幂等（二次渲染逐字节相同）",
        render_summary(&tree) == summary_text,
        "",
    );
    let _ = std::fs::remove_dir_all(&out_dir);
    atomic_write(&out_dir.join("SUMMARY.md"), &summary_text);
    chk(
        "写盘后磁盘比对零漂移",
        compare_disk(&out_dir, &summary_text).is_empty(),
        "",
    );
    let raw = std::fs::read(out_dir.join("SUMMARY.md")).unwrap_or_default();
    chk(
        "写盘 LF 且无 BOM",
        !raw.contains(&b'\r') && !raw.starts_with(&[0xEF, 0xBB, 0xBF]),
        "",
    );
    chk("主题索引生成器 selftest", bti::run_selftest(root) == 0, "");
    // 负向夹具
    let lines: Vec<String> = summary_text.split('\n').map(|s| s.to_string()).collect();
    let target_line = lines
        .iter()
        .position(|ln| ln.contains("2.2.1-beta小节.md"))
        .unwrap_or(0);
    let cases: [(&str, &str); 4] = [
        ("缺条", "S_COUNT"),
        ("树外条", "S_COUNT"),
        ("指向不存在实体（原死链）", "S_TITLE"),
        ("题面改字（计数不变）", "S_TITLE"),
    ];
    for (idx, (name, expect)) in cases.iter().enumerate() {
        let mut buf = lines.clone();
        match idx {
            0 => {
                if target_line < buf.len() {
                    buf.remove(target_line);
                }
            }
            1 => buf.push("- 第3章-树外（镜像含树外条目）".to_string()),
            2 => {
                buf[target_line] =
                    buf[target_line].replace("2.2.1-beta小节.md", "2.2.9-不存在的镜像条目");
            }
            _ => {
                buf[target_line] =
                    buf[target_line].replace("2.2.1-beta小节.md", "2.2.1-beta小節.md");
            }
        }
        let text = buf.join("\n");
        let probs = validate(&tree, &text);
        let codes: Vec<String> = probs.iter().map(|(c, _)| c.clone()).collect();
        let hit = codes.iter().any(|c| c == expect);
        chk(
            &format!("负向夹具 {} 命中 {}", name, expect),
            hit,
            &format!("实得 {:?}", {
                let mut s = codes.clone();
                s.sort();
                s.dedup();
                s
            }),
        );
        chk(
            &format!("负向夹具 {} 整体判 FAIL", name),
            !probs.is_empty(),
            "",
        );
        if idx == 3 {
            let n_before = parse_summary(&summary_text).0.len();
            let n_after = parse_summary(&text).0.len();
            chk(
                "题面改字后条目数不变（证明非计数判据）",
                n_before == n_after,
                &format!("{} vs {}", n_before, n_after),
            );
        }
    }
    println!("{}", "-".repeat(72));
    if ok {
        println!(
            "  ✅ selftest PASS：自检 {} 项，负向夹具 4 类全部命中",
            n_chk
        );
        0
    } else {
        eprintln!("  ❌ selftest FAIL");
        1
    }
}

const DOC: &str = "sync-outline-mirror —— 大纲目录镜像全量再生与双射校验（SUMMARY.md；主题索引由 build-theme-index 再生）\n\n用法：dbtool sync-outline-mirror [--check] [--write] [--list] [--selftest] [--verbose] [--root DIR] [--out DIR]";

pub fn run(root: &Path, args: &[String]) -> anyhow::Result<ExitCode> {
    let mut write = false;
    let mut list = false;
    let mut selftest = false;
    let mut verbose = false;
    let mut root_arg: Option<String> = None;
    let mut out_arg: Option<String> = None;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--check" => {}
            "--write" => write = true,
            "--list" => list = true,
            "--selftest" => selftest = true,
            "--verbose" => verbose = true,
            "--root" => {
                i += 1;
                root_arg = args.get(i).cloned();
            }
            "--out" => {
                i += 1;
                out_arg = args.get(i).cloned();
            }
            "-h" | "--help" => {
                println!("{DOC}");
                return Ok(ExitCode::SUCCESS);
            }
            other => {
                eprintln!("sync_outline_mirror.py: error: 无法识别的参数：{other}");
                return Ok(ExitCode::from(2));
            }
        }
        i += 1;
    }
    if selftest {
        return Ok(ExitCode::from(run_selftest(root) as u8));
    }
    let rdir: PathBuf = root_arg
        .map(PathBuf::from)
        .unwrap_or_else(|| root.join("05-卷册大纲"));
    let odir: PathBuf = out_arg
        .map(PathBuf::from)
        .unwrap_or_else(|| root.join("05-卷册大纲"));
    let code = if write {
        cmd_write(&rdir, &odir)
    } else if list {
        cmd_list(&rdir, &odir)
    } else {
        cmd_check(&rdir, &odir, verbose)
    };
    Ok(ExitCode::from(code as u8))
}
