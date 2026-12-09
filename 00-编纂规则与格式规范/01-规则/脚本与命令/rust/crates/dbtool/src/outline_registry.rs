//! 目标注册表与漂移机制（替代 outline_registry.py，Task 3 生产版）。
//!
//! 解析 `05-卷册大纲/目录/data/outline.txt`，为卷／章／节／小节四级节点分配稳定 ID，
//! 生成 `05-卷册大纲/映射/targets.tsv`；`--check` 漂移检测、`--sync` 漂移同步（默认 dry-run）、
//! `--selftest` 合成夹具六类场景。ID：V-001／C-0001（全书连续）／S-000001／SS-0000001；
//! 漂移按「同父同题 → 同层同题 → 模糊改题（difflib 比值 ≥ 0.86）→ 新增」复用旧 ID，
//! 退役节点保留原 ID 并置 status=retired。模糊比值以纯 Rust 精确复刻 Python
//! `difflib.SequenceMatcher(None,a,b).ratio()`（R/O 最长匹配递归，无 autojunk 影响面）。

use anyhow::Result;
use regex::Regex;
use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

const COLS: [&str; 12] = [
    "node_id",
    "level",
    "parent_id",
    "vol_no",
    "ch_no",
    "sec_no",
    "title",
    "path_title",
    "status",
    "first_seen",
    "last_seen",
    "renamed_from",
];
const FUZZY: f64 = 0.86;

fn rx(pat: &str) -> Regex {
    Regex::new(pat).expect("内置正则应可编译")
}

/// Python `str(Path)` 口径：Windows 下统一反斜杠。
fn py_path(p: &Path) -> String {
    if cfg!(windows) {
        p.display().to_string().replace('/', "\\")
    } else {
        p.display().to_string()
    }
}

fn today() -> String {
    chrono::Local::now().date_naive().to_string()
}

fn path_title(title: &str) -> String {
    rx(r"⟦[a-zA-Z-]+:([^⟧]*)⟧")
        .replace_all(title, "$1")
        .trim()
        .to_string()
}

fn norm(s: &str) -> String {
    rx(r"\s+").replace_all(s, "").to_lowercase()
}

// ── difflib.SequenceMatcher 复用 ─────────────────────────────────────────

/// find_longest_match(alo,ahi,blo,bhi)（无 junk 版本）。
fn find_longest_match(
    a: &[char],
    b: &[char],
    alo: usize,
    ahi: usize,
    blo: usize,
    bhi: usize,
    b2j: &HashMap<char, Vec<usize>>,
) -> (usize, usize, usize) {
    let (mut besti, mut bestj, mut bestsize) = (alo, blo, 0usize);
    let mut j2len: HashMap<usize, usize> = HashMap::new();
    for (i, ac) in a.iter().enumerate().take(ahi).skip(alo) {
        let mut newj2len: HashMap<usize, usize> = HashMap::new();
        if let Some(js) = b2j.get(ac) {
            for &j in js {
                if j < blo {
                    continue;
                }
                if j >= bhi {
                    break;
                }
                let k = j2len.get(&j.wrapping_sub(1)).copied().unwrap_or(0) + 1;
                newj2len.insert(j, k);
                if k > bestsize {
                    besti = i + 1 - k;
                    bestj = j + 1 - k;
                    bestsize = k;
                }
            }
        }
        j2len = newj2len;
    }
    while besti > alo && bestj > blo && a[besti - 1] == b[bestj - 1] {
        besti -= 1;
        bestj -= 1;
        bestsize += 1;
    }
    while besti + bestsize < ahi
        && bestj + bestsize < bhi
        && a[besti + bestsize] == b[bestj + bestsize]
    {
        bestsize += 1;
    }
    (besti, bestj, bestsize)
}

fn char_positions(b: &[char]) -> HashMap<char, Vec<usize>> {
    let mut m: HashMap<char, Vec<usize>> = HashMap::new();
    for (i, c) in b.iter().enumerate() {
        m.entry(*c).or_default().push(i);
    }
    m
}

fn char_counts(b: &[char]) -> HashMap<char, usize> {
    let mut m: HashMap<char, usize> = HashMap::new();
    for c in b {
        *m.entry(*c).or_insert(0) += 1;
    }
    m
}

/// Python `quick_ratio()` 上界：2·多重集交集/(la+lb)。
fn quick_upper(a: &[char], bcounts: &HashMap<char, usize>) -> f64 {
    // 无分配多重集交集：局部小表线性查找（题名短）。
    let mut local: Vec<(char, usize)> = Vec::new();
    let mut matches = 0usize;
    for c in a {
        if let Some(e) = local.iter_mut().find(|(x, _)| x == c) {
            if e.1 < bcounts.get(c).copied().unwrap_or(0) {
                e.1 += 1;
                matches += 1;
            }
        } else if bcounts.get(c).copied().unwrap_or(0) > 0 {
            local.push((*c, 1));
            matches += 1;
        }
    }
    2.0 * matches as f64 / (a.len() + bcounts.values().sum::<usize>()) as f64
}

/// 已给定 b 侧 b2j 的 ratio（a=旧、b=新，与 Python 参数序一致）。
fn ratio_with(a: &[char], b: &[char], bmap: &HashMap<char, Vec<usize>>) -> f64 {
    let total = a.len() + b.len();
    if total == 0 {
        return 1.0;
    }
    let m = matching_chars_with(a, b, bmap);
    2.0 * m as f64 / total as f64
}

fn matching_chars_with(a: &[char], b: &[char], bmap: &HashMap<char, Vec<usize>>) -> usize {
    let mut queue: Vec<(usize, usize, usize, usize)> = vec![(0, a.len(), 0, b.len())];
    let mut total = 0usize;
    while let Some((alo, ahi, blo, bhi)) = queue.pop() {
        let (i, j, k) = find_longest_match(a, b, alo, ahi, blo, bhi, bmap);
        if k > 0 {
            total += k;
            if alo < i && blo < j {
                queue.push((alo, i, blo, j));
            }
            if i + k < ahi && j + k < bhi {
                queue.push((i + k, ahi, j + k, bhi));
            }
        }
    }
    total
}

// ── 节点模型 ─────────────────────────────────────────────────────────────

#[derive(Clone, Default)]
struct Node {
    node_id: String,
    level: String,
    parent_id: String,
    vol_no: String,
    ch_no: String,
    sec_no: String,
    title: String,
    status: String,
    first_seen: String,
    last_seen: String,
    renamed_from: String,
    parent: Option<usize>,
    match_kind: String,
}

fn parse(text: &str) -> Vec<Node> {
    let mut nodes: Vec<Node> = Vec::new();
    let mut vol: Option<usize> = None;
    let mut ch: Option<usize> = None;
    let mut sec: Option<usize> = None;
    let mut vol_no = 0i32;
    let mut vch = 0i32;
    for line in text.split('\n') {
        if line.starts_with("# ") {
            vol_no += 1;
            vch = 0;
            let title = match rx(r"^# 第[一二三四五六七八九十百零〇0-9]+卷\s+(.*)$").captures(line)
            {
                Some(m) => m[1].trim().to_string(),
                None => line.chars().skip(2).collect::<String>().trim().to_string(),
            };
            nodes.push(Node {
                level: "vol".into(),
                vol_no: vol_no.to_string(),
                title,
                ..Default::default()
            });
            vol = Some(nodes.len() - 1);
            ch = None;
        } else if line.starts_with("## ") {
            vch += 1;
            let title = match rx(r"^## 第\s*\d+\s*章\s+(.*)$").captures(line) {
                Some(m) => m[1].trim().to_string(),
                None => line.chars().skip(3).collect::<String>().trim().to_string(),
            };
            nodes.push(Node {
                level: "ch".into(),
                vol_no: vol_no.to_string(),
                ch_no: vch.to_string(),
                title,
                parent: vol,
                ..Default::default()
            });
            ch = Some(nodes.len() - 1);
        } else if line.starts_with("- ") {
            let m = match rx(r"^-(\s+)(\d+(?:\.\d+)+)\s+(.*)$").captures(line) {
                Some(m) => m,
                None => continue,
            };
            let title = m[3].split("@@").next().unwrap_or("").trim_end().to_string();
            nodes.push(Node {
                level: "sec".into(),
                vol_no: vol_no.to_string(),
                ch_no: vch.to_string(),
                sec_no: m[2].to_string(),
                title,
                parent: ch,
                ..Default::default()
            });
            sec = Some(nodes.len() - 1);
        } else if line.starts_with("  - ") {
            let m = match rx(r"^  -\s+(\d{1,3})\.(\d{1,3})\.(\d{1,4})\s+(.*)$").captures(line) {
                Some(m) => m,
                None => continue,
            };
            let title = m[4].split("@@").next().unwrap_or("").trim_end().to_string();
            nodes.push(Node {
                level: "subsec".into(),
                vol_no: vol_no.to_string(),
                ch_no: vch.to_string(),
                sec_no: format!("{}.{}.{}", &m[1], &m[2], &m[3]),
                title,
                parent: sec,
                ..Default::default()
            });
        }
    }
    nodes
}

fn assign_ids(nodes: &mut [Node]) {
    let (mut v, mut c, mut s, mut ss) = (0i32, 0i32, 0i32, 0i32);
    for i in 0..nodes.len() {
        match nodes[i].level.as_str() {
            "vol" => {
                v += 1;
                nodes[i].node_id = format!("V-{v:03}");
                nodes[i].parent_id.clear();
            }
            "ch" => {
                c += 1;
                nodes[i].node_id = format!("C-{c:04}");
                nodes[i].parent_id = nodes[i]
                    .parent
                    .map(|p| nodes[p].node_id.clone())
                    .unwrap_or_default();
            }
            "subsec" => {
                ss += 1;
                nodes[i].node_id = format!("SS-{ss:07}");
                nodes[i].parent_id = nodes[i]
                    .parent
                    .map(|p| nodes[p].node_id.clone())
                    .unwrap_or_default();
            }
            _ => {
                s += 1;
                nodes[i].node_id = format!("S-{s:06}");
                nodes[i].parent_id = nodes[i]
                    .parent
                    .map(|p| nodes[p].node_id.clone())
                    .unwrap_or_default();
            }
        }
    }
}

fn build_registry(text: &str) -> Vec<Node> {
    let mut nodes = parse(text);
    assign_ids(&mut nodes);
    let t = today();
    for n in &mut nodes {
        n.status = "active".into();
        n.first_seen = t.clone();
        n.last_seen = t.clone();
    }
    nodes
}

fn load_registry(path: &Path) -> Vec<Node> {
    let text = fs::read_to_string(path).unwrap_or_default();
    let mut rows: Vec<Node> = Vec::new();
    let mut header: Vec<String> = Vec::new();
    for (i, line) in text.lines().enumerate() {
        let fields = split_tsv(line);
        if i == 0 {
            header = fields;
            continue;
        }
        let mut n = Node::default();
        for (k, f) in header.iter().zip(fields.iter()) {
            match k.as_str() {
                "node_id" => n.node_id = f.clone(),
                "level" => n.level = f.clone(),
                "parent_id" => n.parent_id = f.clone(),
                "vol_no" => n.vol_no = f.clone(),
                "ch_no" => n.ch_no = f.clone(),
                "sec_no" => n.sec_no = f.clone(),
                "title" => n.title = f.clone(),
                "status" => n.status = f.clone(),
                "first_seen" => n.first_seen = f.clone(),
                "last_seen" => n.last_seen = f.clone(),
                "renamed_from" => n.renamed_from = f.clone(),
                _ => {}
            }
        }
        rows.push(n);
    }
    rows
}

/// 最小 CSV（tab 分隔、双引号转义）解析一行。
fn split_tsv(line: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut cur = String::new();
    let mut inq = false;
    let mut it = line.chars().peekable();
    while let Some(c) = it.next() {
        if inq {
            if c == '"' {
                if it.peek() == Some(&'"') {
                    cur.push('"');
                    it.next();
                } else {
                    inq = false;
                }
            } else {
                cur.push(c);
            }
        } else if c == '"' && cur.is_empty() {
            inq = true;
        } else if c == '\t' {
            out.push(std::mem::take(&mut cur));
        } else {
            cur.push(c);
        }
    }
    out.push(cur);
    out
}

fn tsv_field(s: &str) -> String {
    if s.contains('\t') || s.contains('"') || s.contains('\n') || s.contains('\r') {
        format!("\"{}\"", s.replace('"', "\"\""))
    } else {
        s.to_string()
    }
}

fn write_targets(path: &Path, nodes: &[Node]) {
    if let Some(d) = path.parent() {
        let _ = fs::create_dir_all(d);
    }
    let t = today();
    let mut out = String::new();
    out.push_str(&COLS.join("\t"));
    out.push('\n');
    for n in nodes {
        let fields = [
            n.node_id.clone(),
            n.level.clone(),
            n.parent_id.clone(),
            n.vol_no.clone(),
            n.ch_no.clone(),
            n.sec_no.clone(),
            n.title.clone(),
            path_title(&n.title),
            if n.status.is_empty() {
                "active".into()
            } else {
                n.status.clone()
            },
            if n.first_seen.is_empty() {
                t.clone()
            } else {
                n.first_seen.clone()
            },
            if n.last_seen.is_empty() {
                t.clone()
            } else {
                n.last_seen.clone()
            },
            n.renamed_from.clone(),
        ];
        out.push_str(
            &fields
                .iter()
                .map(|f| tsv_field(f))
                .collect::<Vec<_>>()
                .join("\t"),
        );
        out.push('\n');
    }
    fs::write(path, out).expect("写 targets.tsv 失败");
}

struct DriftRow {
    node_id: String,
    level: String,
    change: &'static str,
    old_title: String,
    new_title: String,
    old_no: String,
    new_no: String,
    similarity: String,
}

fn no_str(n: &Node) -> String {
    match n.level.as_str() {
        "sec" | "subsec" => n.sec_no.clone(),
        "ch" => n.ch_no.clone(),
        _ => n.vol_no.clone(),
    }
}

fn drift_row(new: Option<&Node>, old: Option<&Node>, change: &'static str, sim: f64) -> DriftRow {
    let r = new.or(old).expect("drift ref");
    DriftRow {
        node_id: r.node_id.clone(),
        level: r.level.clone(),
        change,
        old_title: old.map(|o| o.title.clone()).unwrap_or_default(),
        new_title: new.map(|n| n.title.clone()).unwrap_or_default(),
        old_no: old.map(no_str).unwrap_or_default(),
        new_no: new.map(no_str).unwrap_or_default(),
        similarity: format!("{sim:.4}"),
    }
}

struct Stats {
    exact_parent: usize,
    exact_level: usize,
    renumber: usize,
    rename_suspect: usize,
    new: usize,
    retired: usize,
}

impl Stats {
    fn get(&self, k: &str) -> usize {
        match k {
            "exact-parent" => self.exact_parent,
            "exact-level" => self.exact_level,
            "renumber" => self.renumber,
            "RENAME_SUSPECT" => self.rename_suspect,
            "new" => self.new,
            _ => self.retired,
        }
    }
}

fn reconcile(new_nodes: &mut [Node], old_nodes: &mut [Node]) -> (Vec<DriftRow>, Stats) {
    let mut used: std::collections::HashSet<String> = std::collections::HashSet::new();
    let mut by_parent: HashMap<(String, String, String), Vec<usize>> = HashMap::new();
    let mut by_level: HashMap<(String, String), Vec<usize>> = HashMap::new();
    for (oi, o) in old_nodes.iter().enumerate() {
        by_parent
            .entry((o.level.clone(), o.parent_id.clone(), norm(&o.title)))
            .or_default()
            .push(oi);
        by_level
            .entry((o.level.clone(), norm(&o.title)))
            .or_default()
            .push(oi);
    }
    // 预计算旧节点归一化字符与按层索引（模糊匹配热路径，避免逐对分配）。
    let old_norm: Vec<Vec<char>> = old_nodes
        .iter()
        .map(|o| norm(&o.title).chars().collect())
        .collect();
    let mut level_idx: HashMap<String, Vec<usize>> = HashMap::new();
    for (oi, o) in old_nodes.iter().enumerate() {
        level_idx.entry(o.level.clone()).or_default().push(oi);
    }
    let mut counters: HashMap<char, i64> = [('V', 0), ('C', 0), ('S', 0)].into_iter().collect();
    counters.insert('S', 0);
    for o in old_nodes.iter() {
        if let Some((pfx, num)) = o.node_id.split_once('-') {
            if let Some(c) = pfx.chars().next() {
                let v: i64 = num.parse().unwrap_or(0);
                let e = counters.entry(c).or_insert(0);
                if v > *e {
                    *e = v;
                }
            }
        }
    }
    let mut ss_counter: i64 = 0;
    for o in old_nodes.iter() {
        if o.node_id.starts_with("SS-") {
            if let Some(num) = o.node_id.strip_prefix("SS-") {
                ss_counter = ss_counter.max(num.parse().unwrap_or(0));
            }
        }
    }
    counters.insert('S', counters.get(&'S').copied().unwrap_or(0));
    let next_id = |level: &str, counters: &mut HashMap<char, i64>, ss: &mut i64| -> String {
        match level {
            "vol" => {
                let c = counters.entry('V').or_insert(0);
                *c += 1;
                format!("V-{:03}", *c)
            }
            "ch" => {
                let c = counters.entry('C').or_insert(0);
                *c += 1;
                format!("C-{:04}", *c)
            }
            "sec" => {
                let c = counters.entry('S').or_insert(0);
                *c += 1;
                format!("S-{:06}", *c)
            }
            _ => {
                *ss += 1;
                format!("SS-{:07}", *ss)
            }
        }
    };

    let mut drift: Vec<DriftRow> = Vec::new();
    let mut stats = Stats {
        exact_parent: 0,
        exact_level: 0,
        renumber: 0,
        rename_suspect: 0,
        new: 0,
        retired: 0,
    };
    for level in ["vol", "ch", "sec", "subsec"] {
        let idxs: Vec<usize> = (0..new_nodes.len())
            .filter(|i| new_nodes[*i].level == level)
            .collect();
        for ni in idxs {
            new_nodes[ni].parent_id = if level == "vol" {
                String::new()
            } else {
                new_nodes[ni]
                    .parent
                    .map(|p| new_nodes[p].node_id.clone())
                    .unwrap_or_default()
            };
            let mut hit: Option<usize> = None;
            let mut match_kind = "";
            if let Some(cands) = by_parent.get(&(
                level.to_string(),
                new_nodes[ni].parent_id.clone(),
                norm(&new_nodes[ni].title),
            )) {
                for &c in cands {
                    if !used.contains(&old_nodes[c].node_id) {
                        hit = Some(c);
                        match_kind = "exact-parent";
                        break;
                    }
                }
            }
            if hit.is_none() {
                if let Some(cands) = by_level.get(&(level.to_string(), norm(&new_nodes[ni].title)))
                {
                    for &c in cands {
                        if !used.contains(&old_nodes[c].node_id) {
                            hit = Some(c);
                            match_kind = "exact-level";
                            break;
                        }
                    }
                }
            }
            let mut best_r = 0.0f64;
            if hit.is_none() {
                let nt = norm(&new_nodes[ni].title);
                let nchars: Vec<char> = nt.chars().collect();
                let bmap = char_positions(&nchars);
                let bcounts = char_counts(&nchars);
                // 长度窗口：ratio ≤ real_quick_ratio = 2·min(la,lb)/(la+lb)，
                // 故只有长度相近者才可能达到 FUZZY；窗口外候选必 < FUZZY，不影响择优。
                let l = nchars.len() as f64;
                let win_lo = (l * 0.75).floor() as usize;
                let win_hi = (l * 1.34).ceil() as usize;
                let mut best: Option<usize> = None;
                if let Some(idxs) = level_idx.get(level) {
                    for &oi in idxs {
                        let o = &old_nodes[oi];
                        if used.contains(&o.node_id) {
                            continue;
                        }
                        let onorm = &old_norm[oi];
                        let oc = onorm.len();
                        if oc < win_lo || oc > win_hi {
                            continue;
                        }
                        // quick_ratio 上界（多重集交集），不超过 best_r 即跳过精确计算。
                        let q = quick_upper(onorm, &bcounts);
                        if q < FUZZY || q <= best_r {
                            continue;
                        }
                        let r = ratio_with(onorm, &nchars, &bmap);
                        if r > best_r {
                            best = Some(oi);
                            best_r = r;
                        }
                    }
                }
                if let Some(b) = best {
                    if best_r >= FUZZY {
                        hit = Some(b);
                        match_kind = "rename";
                    }
                }
            }
            match hit {
                Some(hi) => {
                    new_nodes[ni].node_id = old_nodes[hi].node_id.clone();
                    new_nodes[ni].match_kind = match_kind.to_string();
                    new_nodes[ni].status = "active".into();
                    new_nodes[ni].first_seen = old_nodes[hi].first_seen.clone();
                    new_nodes[ni].last_seen = today();
                    new_nodes[ni].renamed_from = if match_kind == "rename" {
                        old_nodes[hi].title.clone()
                    } else {
                        String::new()
                    };
                    used.insert(old_nodes[hi].node_id.clone());
                    if match_kind == "rename" {
                        stats.rename_suspect += 1;
                        drift.push(drift_row(
                            Some(&new_nodes[ni]),
                            Some(&old_nodes[hi]),
                            "RENAME_SUSPECT",
                            best_r,
                        ));
                    } else if old_nodes[hi].vol_no != new_nodes[ni].vol_no
                        || old_nodes[hi].ch_no != new_nodes[ni].ch_no
                        || old_nodes[hi].sec_no != new_nodes[ni].sec_no
                    {
                        stats.renumber += 1;
                        drift.push(drift_row(
                            Some(&new_nodes[ni]),
                            Some(&old_nodes[hi]),
                            "renumber",
                            1.0,
                        ));
                    } else {
                        match match_kind {
                            "exact-parent" => stats.exact_parent += 1,
                            _ => stats.exact_level += 1,
                        }
                    }
                }
                None => {
                    new_nodes[ni].node_id = next_id(level, &mut counters, &mut ss_counter);
                    new_nodes[ni].match_kind = "new".into();
                    new_nodes[ni].status = "active".into();
                    new_nodes[ni].first_seen = today();
                    new_nodes[ni].last_seen = today();
                    new_nodes[ni].renamed_from = String::new();
                    stats.new += 1;
                    drift.push(drift_row(Some(&new_nodes[ni]), None, "new", 0.0));
                }
            }
        }
    }
    for o in old_nodes.iter_mut() {
        if !used.contains(&o.node_id) {
            o.status = "retired".into();
            stats.retired += 1;
            drift.push(drift_row(None, Some(o), "retired", 0.0));
        } else {
            o.status = "active".into();
        }
    }
    (drift, stats)
}

fn write_drift_report(drift_dir: &Path, drift: &[DriftRow]) -> PathBuf {
    let _ = fs::create_dir_all(drift_dir);
    let path = drift_dir.join("drift-report.tsv");
    let mut out =
        String::from("node_id\tlevel\tchange\told_title\tnew_title\told_no\tnew_no\tsimilarity\n");
    for d in drift {
        let fields = [
            d.node_id.clone(),
            d.level.clone(),
            d.change.to_string(),
            d.old_title.clone(),
            d.new_title.clone(),
            d.old_no.clone(),
            d.new_no.clone(),
            d.similarity.clone(),
        ];
        out.push_str(
            &fields
                .iter()
                .map(|f| tsv_field(f))
                .collect::<Vec<_>>()
                .join("\t"),
        );
        out.push('\n');
    }
    fs::write(&path, out).expect("写漂移报告失败");
    path
}

fn print_stats(st: &Stats) {
    println!(
        "  匹配：exact-parent={}  exact-level={}  renumber={}  RENAME_SUSPECT={}",
        st.exact_parent, st.exact_level, st.renumber, st.rename_suspect
    );
    println!("  漂移：new={}  retired={}", st.new, st.retired);
}

fn cmd_write(outline: &Path, targets: &Path) -> i32 {
    let text = fs::read_to_string(outline).unwrap_or_default();
    let nodes = build_registry(&text);
    write_targets(targets, &nodes);
    let nv = nodes.iter().filter(|n| n.level == "vol").count();
    let nc = nodes.iter().filter(|n| n.level == "ch").count();
    let ns = nodes.iter().filter(|n| n.level == "sec").count();
    let nss = nodes.iter().filter(|n| n.level == "subsec").count();
    println!(
        "已写 {}：{} 卷 / {} 章 / {} 节 / {} 小节（共 {} 行）",
        py_path(targets),
        nv,
        nc,
        ns,
        nss,
        nodes.len()
    );
    0
}

fn cmd_check(outline: &Path, targets: &Path, drift_dir: &Path) -> i32 {
    let text = fs::read_to_string(outline).unwrap_or_default();
    let mut new_nodes = parse(&text);
    if !targets.exists() {
        println!("targets.tsv 不存在：{}（视为全量新增）", py_path(targets));
        return 1;
    }
    let old_all = load_registry(targets);
    let mut old_nodes: Vec<Node> = old_all
        .into_iter()
        .filter(|o| o.status.to_lowercase() != "retired")
        .collect();
    let (drift, stats) = reconcile(&mut new_nodes, &mut old_nodes);
    let path = write_drift_report(drift_dir, &drift);
    println!("漂移检测：{}", py_path(targets));
    print_stats(&stats);
    println!("  报告：{}（{} 行）", py_path(&path), drift.len());
    let drift_n = stats.renumber + stats.rename_suspect + stats.new + stats.retired;
    if drift_n == 0 {
        println!("结果：零漂移");
        0
    } else {
        println!("结果：存在漂移 {drift_n} 项");
        1
    }
}

fn cmd_sync(outline: &Path, targets: &Path, drift_dir: &Path, do_write: bool) -> i32 {
    let text = fs::read_to_string(outline).unwrap_or_default();
    let mut new_nodes = parse(&text);
    let old_all = if targets.exists() {
        load_registry(targets)
    } else {
        Vec::new()
    };
    let mut old_nodes: Vec<Node> = old_all
        .iter()
        .filter(|o| o.status.to_lowercase() != "retired")
        .cloned()
        .collect();
    let retired_kept: Vec<Node> = old_all
        .into_iter()
        .filter(|o| o.status.to_lowercase() == "retired")
        .collect();
    let (drift, stats) = reconcile(&mut new_nodes, &mut old_nodes);
    let path = write_drift_report(drift_dir, &drift);
    println!(
        "漂移同步（{}）：{}",
        if do_write { "写盘" } else { "dry-run" },
        py_path(targets)
    );
    print_stats(&stats);
    println!("  报告：{}（{} 行）", py_path(&path), drift.len());
    if do_write {
        let mut out: Vec<Node> = new_nodes;
        out.extend(old_nodes.into_iter().filter(|o| o.status == "retired"));
        out.extend(retired_kept);
        write_targets(targets, &out);
        println!("已写 {}（{} 行）", py_path(targets), out.len());
    } else {
        println!("dry-run：未写盘（加 --write 落盘）");
    }
    0
}

const FIXTURE: &str = "# 第一卷  测试卷
## 第 1 章 测试章一
- 1.1 机械计算与自动计算思想
  - 1.1.1 巴贝奇的差分机方案
  - 1.1.2 分析机与通用计算构想
- 1.2 差分机与分析机
- 1.3 可计算性与机电计算机
## 第 2 章 测试章二
- 2.1 存储程序概念
- 2.2 分时计算
";

fn cmd_selftest() -> i32 {
    let base = build_registry(FIXTURE);
    type Case<'a> = (&'a str, String, Vec<(&'a str, usize)>);
    let mut cases: Vec<Case> = Vec::new();
    cases.push((
        "改号 renumber",
        FIXTURE.replace(
            "- 1.1 机械计算与自动计算思想",
            "- 1.9 机械计算与自动计算思想",
        ),
        vec![("renumber", 1), ("new", 0), ("retired", 0)],
    ));
    let mut lines: Vec<&str> = FIXTURE.split('\n').collect();
    let i1 = lines
        .iter()
        .position(|l| *l == "- 1.1 机械计算与自动计算思想")
        .unwrap();
    let i2 = lines
        .iter()
        .position(|l| *l == "- 1.2 差分机与分析机")
        .unwrap();
    lines.swap(i1, i2);
    cases.push((
        "重排 reorder",
        lines.join("\n"),
        vec![
            ("new", 0),
            ("retired", 0),
            ("renumber", 0),
            ("RENAME_SUSPECT", 0),
        ],
    ));
    cases.push((
        "改题 rename",
        FIXTURE.replace(
            "- 1.1 机械计算与自动计算思想",
            "- 1.1 机械计算与自动计算思想史",
        ),
        vec![("RENAME_SUSPECT", 1), ("new", 0), ("retired", 0)],
    ));
    cases.push((
        "删除 delete",
        FIXTURE.replace("- 1.3 可计算性与机电计算机\n", ""),
        vec![("new", 0), ("retired", 1)],
    ));
    cases.push((
        "拆分 split",
        FIXTURE.replace(
            "- 1.1 机械计算与自动计算思想",
            "- 1.1 机械计算与自动计算思想\n- 1.4 自动计算思想的分期与谱系",
        ),
        vec![("new", 1), ("retired", 0)],
    ));
    cases.push((
        "合并 merge",
        FIXTURE.replace(
            "- 1.1 机械计算与自动计算思想\n  - 1.1.1 巴贝奇的差分机方案\n  - 1.1.2 分析机与通用计算构想\n- 1.2 差分机与分析机",
            "- 1.1 机械计算与自动计算思想与差分机与分析机",
        ),
        vec![("new", 1), ("retired", 4)],
    ));
    cases.push((
        "小节新增 subsec-new",
        FIXTURE.replace(
            "  - 1.1.2 分析机与通用计算构想",
            "  - 1.1.2 分析机与通用计算构想\n  - 1.1.3 差分机的经济史",
        ),
        vec![("new", 1), ("retired", 0)],
    ));
    cases.push((
        "小节退役 subsec-retired",
        FIXTURE.replace("  - 1.1.2 分析机与通用计算构想\n", ""),
        vec![("new", 0), ("retired", 1)],
    ));
    let mut passed = 0usize;
    for (name, text, expect) in &cases {
        let mut old = base.clone();
        let (_, st) = reconcile(&mut parse(text), &mut old);
        let ok = expect.iter().all(|(k, v)| st.get(k) == *v);
        if ok {
            passed += 1;
        }
        let detail = expect
            .iter()
            .map(|(k, v)| format!("{k}={}(期望 {v})", st.get(k)))
            .collect::<Vec<_>>()
            .join("  ");
        println!(
            "[{}] {}  {}",
            if ok { "PASS" } else { "FAIL" },
            name,
            detail
        );
    }
    println!(
        "自检结果：{}（{}/{}）",
        if passed == cases.len() {
            "全 PASS"
        } else {
            "存在 FAIL"
        },
        passed,
        cases.len()
    );
    if passed == cases.len() { 0 } else { 1 }
}

struct Opts {
    write: bool,
    check: bool,
    sync: bool,
    selftest: bool,
    outline: Option<PathBuf>,
    targets: Option<PathBuf>,
    drift_dir: Option<PathBuf>,
}

fn parse_args(args: &[String]) -> Result<Opts, String> {
    let mut o = Opts {
        write: false,
        check: false,
        sync: false,
        selftest: false,
        outline: None,
        targets: None,
        drift_dir: None,
    };
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--write" => o.write = true,
            "--check" => o.check = true,
            "--sync" => o.sync = true,
            "--selftest" => o.selftest = true,
            "--outline" | "--targets" | "--drift-dir" => {
                let key = args[i].clone();
                let v = match args.get(i + 1) {
                    Some(v) => PathBuf::from(v),
                    None => return Err(format!("argument {key}: expected one argument")),
                };
                match key.as_str() {
                    "--outline" => o.outline = Some(v),
                    "--targets" => o.targets = Some(v),
                    _ => o.drift_dir = Some(v),
                }
                i += 1;
            }
            "-h" | "--help" => return Err(String::new()),
            other => return Err(format!("unrecognized arguments: {other}")),
        }
        i += 1;
    }
    Ok(o)
}

fn main_flow(root: &Path, o: &Opts) -> i32 {
    if o.selftest {
        return cmd_selftest();
    }
    let outline = o
        .outline
        .clone()
        .unwrap_or_else(|| root.join("05-卷册大纲/目录/data/outline.txt"));
    let targets = o
        .targets
        .clone()
        .unwrap_or_else(|| root.join("05-卷册大纲/映射/targets.tsv"));
    let drift_dir = o
        .drift_dir
        .clone()
        .unwrap_or_else(|| root.join("05-卷册大纲/映射/drift"));
    if o.sync {
        return cmd_sync(&outline, &targets, &drift_dir, o.write);
    }
    if o.check {
        return cmd_check(&outline, &targets, &drift_dir);
    }
    if o.write {
        return cmd_write(&outline, &targets);
    }
    println!("usage: dbtool outline-registry [--write | --check | --sync [--write] | --selftest]");
    0
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    match parse_args(args) {
        Ok(o) => Ok(ExitCode::from(main_flow(root, &o) as u8)),
        Err(msg) if msg.is_empty() => Ok(ExitCode::SUCCESS),
        Err(msg) => {
            eprintln!("dbtool outline-registry: error: {msg}");
            Ok(ExitCode::from(2))
        }
    }
}
