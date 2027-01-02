//! 第三十件：OAA 批次收口对账门禁（替代 `audit_oaa_batch.py`）。
//!
//! 对象＝OAA F1–F4 任一批收口前的三面对账（分片目录、判读目录、可选台账）。
//! 判据 S1–S7：目录存在且批次内非空／同名判读件／行数相等／key 集合相等（显式字段严格，
//! 否则逐候选字段试算）／判读 JSON 合法且无重复 key／台账 key 总量与重复／拒绝合成件。
//! `--reconcile-ledger` 对「台账合并集」与「四组浮标已审合计」逐条对账并落 CSV；
//! `--selftest` 为判据非空自检（临时夹具树，子进程调本子命令）。

use anyhow::Result;
use regex::Regex;
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};

const EXTS: [&str; 3] = ["jsonl", "json", "tsv"];
const KEY_PRIORITY: [&str; 3] = ["pk", "id", "key"];
const SYNTH_MARK: &str = "pilot-synthetic";
const LEDGER_FILES: [&str; 5] = [
    "processed.jsonl",
    "processed_f1.jsonl",
    "processed_f2.jsonl",
    "processed_f3.jsonl",
    "processed_f4.jsonl",
];
const CLAIM_GROUPS: [&str; 4] = ["F1", "F2", "F3", "F4"];
const CAT_ORDER: [&str; 4] = [
    "mail-insight-invisible",
    "baseline-unassigned",
    "orphan-key",
    "other",
];
const CSV_HEADER: [&str; 7] = [
    "key",
    "category",
    "group",
    "ledger_files",
    "verdict",
    "batch",
    "evidence",
];

fn rx(pat: &str) -> Regex {
    Regex::new(pat).expect("内置正则应可编译")
}

// ── Python dict 保序的 JSON 记录 ─────────────────────────────────────────

#[derive(Clone)]
struct Rec {
    vals: Vec<(String, Value)>,
    raw: String,
}

impl Rec {
    fn get(&self, k: &str) -> Option<&Value> {
        self.vals.iter().find(|(n, _)| n == k).map(|(_, v)| v)
    }
    fn contains(&self, k: &str) -> bool {
        self.get(k).is_some()
    }
    fn keys(&self) -> impl Iterator<Item = &String> {
        self.vals.iter().map(|(k, _)| k)
    }
    fn first_value(&self) -> Option<&Value> {
        self.vals.first().map(|(_, v)| v)
    }
}

fn val_canon(v: &Value) -> String {
    match v {
        Value::Null => "null".into(),
        Value::Bool(b) => format!("bool:{b}"),
        Value::Number(n) => format!("num:{n}"),
        Value::String(s) => format!("str:{s}"),
        other => format!("json:{other}"),
    }
}

fn val_disp(v: &Value) -> String {
    match v {
        Value::Null => "None".into(),
        Value::Bool(b) => (if *b { "True" } else { "False" }).into(),
        Value::Number(n) => n.to_string(),
        Value::String(s) => s.clone(),
        other => other.to_string(),
    }
}

fn json_unescape(s: &str) -> String {
    let mut out = String::new();
    let mut it = s.chars();
    while let Some(c) = it.next() {
        if c != '\\' {
            out.push(c);
            continue;
        }
        match it.next() {
            Some('n') => out.push('\n'),
            Some('t') => out.push('\t'),
            Some('r') => out.push('\r'),
            Some('b') => out.push('\u{8}'),
            Some('f') => out.push('\u{c}'),
            Some('u') => {
                let hexs: String = (0..4).filter_map(|_| it.next()).collect();
                if let Ok(n) = u32::from_str_radix(&hexs, 16) {
                    out.push(char::from_u32(n).unwrap_or('\u{fffd}'));
                }
            }
            Some(other) => out.push(other),
            None => {}
        }
    }
    out
}

/// 顶层对象键的出现顺序（Python dict 保序语义）。
fn json_key_order(line: &str) -> Vec<String> {
    let b: Vec<char> = line.chars().collect();
    let mut depth = 0i32;
    let mut i = 0usize;
    let mut out: Vec<String> = Vec::new();
    let mut expect_key = false;
    while i < b.len() {
        match b[i] {
            '{' => {
                depth = depth.saturating_add(1);
                if depth == 1 {
                    expect_key = true;
                }
                i = i.saturating_add(1);
            }
            '[' => {
                depth = depth.saturating_add(1);
                i = i.saturating_add(1);
            }
            '}' | ']' => {
                depth = depth.saturating_sub(1);
                i = i.saturating_add(1);
            }
            '"' => {
                let mut j = i.saturating_add(1);
                let mut esc = false;
                while j < b.len() {
                    if esc {
                        esc = false;
                    } else if b[j] == '\\' {
                        esc = true;
                    } else if b[j] == '"' {
                        break;
                    }
                    j = j.saturating_add(1);
                }
                if depth == 1 && expect_key {
                    let raw: String = b[i.saturating_add(1)..j].iter().collect();
                    out.push(json_unescape(&raw));
                    expect_key = false;
                }
                i = j.saturating_add(1);
            }
            ',' => {
                if depth == 1 {
                    expect_key = true;
                }
                i = i.saturating_add(1);
            }
            _ => i = i.saturating_add(1),
        }
    }
    out
}

fn rec_from_line(line: &str) -> Rec {
    let v: Value = serde_json::from_str(line).unwrap_or(Value::Null);
    let order = json_key_order(line);
    let mut vals: Vec<(String, Value)> = Vec::new();
    if let Value::Object(m) = &v {
        for k in &order {
            if let Some(x) = m.get(k) {
                vals.push((k.clone(), x.clone()));
            }
        }
        for (k, x) in m {
            if !order.iter().any(|o| o == k) {
                vals.push((k.clone(), x.clone()));
            }
        }
    }
    Rec {
        vals,
        raw: line.to_string(),
    }
}

fn json_type_name(v: &Value) -> &'static str {
    match v {
        Value::Null => "NoneType",
        Value::Bool(_) => "bool",
        Value::Number(n) => {
            if n.is_f64() {
                "float"
            } else {
                "int"
            }
        }
        Value::String(_) => "str",
        Value::Array(_) => "list",
        Value::Object(_) => "dict",
    }
}

// ── 读入 ─────────────────────���──────────────────────────────────────────

fn read_jsonl(path: &Path) -> (Vec<Rec>, usize, Vec<(usize, String)>) {
    let raw = match fs::read(path) {
        Ok(b) => match String::from_utf8(b) {
            Ok(s) => s,
            Err(_) => return (Vec::new(), 0, vec![(0, "读取失败：非 UTF-8".into())]),
        },
        Err(e) => return (Vec::new(), 0, vec![(0, format!("读取失败：{e}"))]),
    };
    let lines: Vec<&str> = raw
        .split('\n')
        .map(|l| l.strip_suffix('\r').unwrap_or(l))
        .filter(|l| !l.trim().is_empty())
        .collect();
    let mut recs: Vec<Rec> = Vec::new();
    let mut errors: Vec<(usize, String)> = Vec::new();
    for (i, line) in lines.iter().enumerate() {
        match serde_json::from_str::<Value>(line) {
            Ok(Value::Object(_)) => recs.push(rec_from_line(line)),
            Ok(other) => errors.push((
                i.saturating_add(1),
                format!("非 JSON 对象：{}", json_type_name(&other)),
            )),
            Err(e) => errors.push((i.saturating_add(1), format!("JSON 非法：{e}"))),
        }
    }
    (recs, lines.len(), errors)
}

fn ext_lower(p: &Path) -> String {
    p.extension()
        .and_then(|s| s.to_str())
        .unwrap_or("")
        .to_lowercase()
}

fn read_shard(path: &Path) -> (Vec<Rec>, usize, Option<String>) {
    if ext_lower(path) == "tsv" {
        let raw = match fs::read(path) {
            Ok(b) => match String::from_utf8(b) {
                Ok(s) => s,
                Err(_) => return (Vec::new(), 0, Some("读取失败：非 UTF-8".into())),
            },
            Err(e) => return (Vec::new(), 0, Some(format!("读取失败：{e}"))),
        };
        let lines: Vec<&str> = raw
            .split('\n')
            .map(|l| l.strip_suffix('\r').unwrap_or(l))
            .filter(|l| !l.trim().is_empty())
            .collect();
        if lines.is_empty() {
            return (Vec::new(), 0, None);
        }
        let header: Vec<String> = lines[0].split('\t').map(|c| c.trim().to_string()).collect();
        let recs: Vec<Rec> = lines[1..]
            .iter()
            .map(|ln| {
                let cells: Vec<&str> = ln.split('\t').collect();
                let vals: Vec<(String, Value)> = header
                    .iter()
                    .enumerate()
                    .filter_map(|(i, h)| {
                        cells
                            .get(i)
                            .map(|c| (h.clone(), Value::String(c.to_string())))
                    })
                    .collect();
                Rec {
                    vals,
                    raw: ln.to_string(),
                }
            })
            .collect();
        (recs, lines.len().saturating_sub(1), None)
    } else {
        let (recs, n, errors) = read_jsonl(path);
        (recs, n, errors.first().map(|(_, m)| m.clone()))
    }
}

// ── 审计判据 S1–S7 ──────────────────────────────────────────────────────

fn data_files(dir: &Path) -> Vec<PathBuf> {
    let mut v: Vec<PathBuf> = fs::read_dir(dir).map_or_default(|rd| {
        rd.filter_map(std::result::Result::ok)
            .map(|e| e.path())
            .filter(|p| {
                p.is_file()
                    && EXTS.contains(&ext_lower(p).as_str())
                    && !p
                        .file_name()
                        .and_then(|n| n.to_str())
                        .is_some_and(|n| n.starts_with('.'))
            })
            .collect()
    });
    v.sort();
    v
}

fn match_tag(path: &Path, tag: Option<&str>) -> bool {
    match tag {
        None => true,
        Some(t) => path
            .file_name()
            .and_then(|n| n.to_str())
            .unwrap_or("")
            .contains(t),
    }
}

fn committed_fields(recs: &[Rec]) -> Vec<String> {
    let Some(first) = recs.first() else {
        return Vec::new();
    };
    first
        .keys()
        .filter(|k| recs.iter().all(|r| r.contains(k)))
        .cloned()
        .collect()
}

fn first_field(recs: &[Rec]) -> Option<String> {
    recs.first().and_then(|r| r.keys().next().cloned())
}

fn candidate_key_fields(
    a: &[Rec],
    b: &[Rec],
    explicit: Option<&str>,
) -> (Vec<String>, String, Vec<String>, Vec<String>) {
    let a_fields = committed_fields(a);
    let b_fields = committed_fields(b);
    if let Some(ex) = explicit {
        let mut lack: Vec<&str> = Vec::new();
        if !a_fields.iter().any(|f| f == ex) {
            lack.push("分片");
        }
        if !b_fields.iter().any(|f| f == ex) {
            lack.push("判读");
        }
        if !lack.is_empty() {
            return (
                Vec::new(),
                format!(
                    "显式 key 字段“{ex}”在{}侧非全体共有（分片候选 {}；判读候选 {}）",
                    lack.join("、"),
                    if a_fields.is_empty() {
                        "无".into()
                    } else {
                        a_fields.join("、")
                    },
                    if b_fields.is_empty() {
                        "无".into()
                    } else {
                        b_fields.join("、")
                    }
                ),
                a_fields,
                b_fields,
            );
        }
        return (
            vec![ex.to_string()],
            format!("显式指定“{ex}”"),
            a_fields,
            b_fields,
        );
    }
    let common: Vec<String> = KEY_PRIORITY
        .iter()
        .filter(|c| a_fields.iter().any(|f| f == *c) && b_fields.iter().any(|f| f == *c))
        .map(ToString::to_string)
        .collect();
    if common.len() == 1 {
        let note = format!("唯一共同候选“{}”", common[0]);
        return (common, note, a_fields, b_fields);
    }
    if !common.is_empty() {
        return (common, String::new(), a_fields, b_fields);
    }
    let a_first = first_field(a);
    let b_first = first_field(b);
    if let (Some(af), Some(bf)) = (&a_first, &b_first)
        && af == bf
    {
        return (
            vec![af.clone()],
            format!("共同首列“{af}”"),
            a_fields,
            b_fields,
        );
    }
    (
        Vec::new(),
        format!(
            "探测不到双方共有的 key 字段（分片候选 {}；判读候选 {}）",
            if a_fields.is_empty() {
                "无".into()
            } else {
                a_fields.join("、")
            },
            if b_fields.is_empty() {
                "无".into()
            } else {
                b_fields.join("、")
            }
        ),
        a_fields,
        b_fields,
    )
}

type FileData = HashMap<PathBuf, (Vec<Rec>, usize, Option<String>)>;

fn key_set_diff(
    shard_data: &FileData,
    judg_data: &FileData,
    pairs: &[(PathBuf, PathBuf)],
    field: &str,
) -> (bool, Vec<String>, Vec<String>, usize, usize) {
    let mut lack: Vec<String> = Vec::new();
    let mut extra: Vec<String> = Vec::new();
    let (mut null_s, mut null_j) = (0usize, 0usize);
    let mut equal = true;
    for (shard, mate) in pairs {
        let srecs = &shard_data[shard].0;
        let jrecs = &judg_data[mate].0;
        let mut s_keys: Vec<(String, String)> = Vec::new();
        let mut j_keys: Vec<(String, String)> = Vec::new();
        for r in srecs {
            match r.get(field) {
                None => null_s = null_s.saturating_add(1),
                Some(v) => s_keys.push((val_canon(v), val_disp(v))),
            }
        }
        for r in jrecs {
            match r.get(field) {
                None => null_j = null_j.saturating_add(1),
                Some(v) => j_keys.push((val_canon(v), val_disp(v))),
            }
        }
        let sc: BTreeSet<String> = s_keys.iter().map(|x| x.0.clone()).collect();
        let jc: BTreeSet<String> = j_keys.iter().map(|x| x.0.clone()).collect();
        if sc != jc {
            equal = false;
        }
        let mut l: Vec<String> = s_keys
            .iter()
            .filter(|(c, _)| !jc.contains(c))
            .map(|(_, d)| d.clone())
            .collect();
        l.sort();
        lack.extend(l);
        let mut e: Vec<String> = j_keys
            .iter()
            .filter(|(c, _)| !sc.contains(c))
            .map(|(_, d)| d.clone())
            .collect();
        e.sort();
        extra.extend(e);
    }
    (
        equal && null_s == 0 && null_j == 0,
        lack,
        extra,
        null_s,
        null_j,
    )
}

fn ledger_key(rec: &Rec, key_field: Option<&str>) -> Value {
    if let Some(kf) = key_field
        && let Some(v) = rec.get(kf)
    {
        return v.clone();
    }
    for cand in KEY_PRIORITY {
        if let Some(v) = rec.get(cand) {
            return v.clone();
        }
    }
    rec.first_value().cloned().unwrap_or(Value::Null)
}

struct AuditStats {
    shards: usize,
    judgements: usize,
    pairs: usize,
    shard_rows: usize,
    judg_rows: usize,
    ledger_keys: usize,
    dep_missing: bool,
}

struct Row {
    code: &'static str,
    name: &'static str,
    ok: bool,
    detail: String,
}

#[expect(clippy::too_many_arguments)]
fn audit(
    shards_dir: &Path,
    judgements_dir: &Path,
    ledger: Option<&Path>,
    tag: Option<&str>,
    key_field: Option<&str>,
    reject_synthetic: bool,
) -> (Vec<Row>, AuditStats) {
    let mut rows: Vec<Row> = Vec::new();
    let mut stats = AuditStats {
        shards: 0,
        judgements: 0,
        pairs: 0,
        shard_rows: 0,
        judg_rows: 0,
        ledger_keys: 0,
        dep_missing: false,
    };
    let missing_dirs: Vec<String> = [shards_dir, judgements_dir]
        .iter()
        .filter(|d| !d.is_dir())
        .map(|d| d.display().to_string())
        .collect();
    let shards_all = data_files(shards_dir);
    let judg_all = data_files(judgements_dir);
    let shard_files: Vec<PathBuf> = shards_all
        .iter()
        .filter(|p| match_tag(p, tag))
        .cloned()
        .collect();
    let judg_files: Vec<PathBuf> = judg_all
        .iter()
        .filter(|p| match_tag(p, tag))
        .cloned()
        .collect();
    stats.shards = shard_files.len();
    stats.judgements = judg_files.len();
    let scope = match tag {
        Some(t) => format!(
            "批次 {}：分片 {}／{} 件、判读 {}／{} 件",
            t,
            shard_files.len(),
            shards_all.len(),
            judg_files.len(),
            judg_all.len()
        ),
        None => format!(
            "分片 {} 件、判读 {} 件",
            shard_files.len(),
            judg_files.len()
        ),
    };
    if !missing_dirs.is_empty() {
        stats.dep_missing = true;
        rows.push(Row {
            code: "S1",
            name: "分片目录与判读目录存在且批次内非空",
            ok: false,
            detail: format!("目录不存在：{}", missing_dirs.join("、")),
        });
    } else if shard_files.is_empty() || judg_files.is_empty() {
        rows.push(Row {
            code: "S1",
            name: "分片目录与判读目录存在且批次内非空",
            ok: false,
            detail: format!("{scope}（批次内为空，不得空转）"),
        });
    } else {
        rows.push(Row {
            code: "S1",
            name: "分片目录与判读目录存在且批次内非空",
            ok: true,
            detail: scope,
        });
    }
    if stats.dep_missing {
        for (code, name) in [
            ("S2", "每个分片有同名判读件"),
            ("S3", "判读件行数＝分片行数"),
            ("S4", "判读件 key 集合＝分片 key 集合"),
            ("S5", "判读 JSON 全合法且无重复 key"),
            ("S6", "台账 key 总量与重复"),
            ("S7", "拒绝合成件（pilot-synthetic／pilot 文件名）"),
        ] {
            rows.push(Row {
                code,
                name,
                ok: false,
                detail: "依赖缺失，跳过".into(),
            });
        }
        return (rows, stats);
    }

    let mut judgments_by_stem: HashMap<String, PathBuf> = HashMap::new();
    for p in &judg_files {
        if let Some(st) = p.file_stem().and_then(|n| n.to_str()) {
            judgments_by_stem.insert(st.to_string(), p.clone());
        }
    }
    let mut pairs: Vec<(PathBuf, PathBuf)> = Vec::new();
    let mut no_judg: Vec<String> = Vec::new();
    for shard in &shard_files {
        let stem = shard.file_stem().and_then(|n| n.to_str()).unwrap_or("");
        match judgments_by_stem.get(stem) {
            Some(m) => pairs.push((shard.clone(), m.clone())),
            None => no_judg.push(
                shard
                    .file_name()
                    .and_then(|n| n.to_str())
                    .unwrap_or("")
                    .to_string(),
            ),
        }
    }
    stats.pairs = pairs.len();
    if shard_files.is_empty() {
        rows.push(Row {
            code: "S2",
            name: "每个分片有同名判读件",
            ok: false,
            detail: format!("批次前缀 {} 下无分片，判据为空转", tag.unwrap_or("—")),
        });
    } else {
        rows.push(Row {
            code: "S2",
            name: "每个分片有同名判读件",
            ok: no_judg.is_empty(),
            detail: format!(
                "配对 {}/{}；缺判读件 {}",
                pairs.len(),
                shard_files.len(),
                if no_judg.is_empty() {
                    "无".into()
                } else {
                    no_judg.join("、")
                }
            ),
        });
    }

    let mut shard_data: FileData = HashMap::new();
    let mut judg_data: FileData = HashMap::new();
    for (shard, mate) in &pairs {
        let (recs, n_lines, err) = read_shard(shard);
        shard_data.insert(shard.clone(), (recs, n_lines, err));
        stats.shard_rows = stats.shard_rows.saturating_add(n_lines);
        let (jrecs, jn, jerrs) = read_jsonl(mate);
        judg_data.insert(mate.clone(), (jrecs, jn, Some(format!("{jerrs:?}"))));
        stats.judg_rows = stats.judg_rows.saturating_add(jn);
    }

    // S3
    let mut s3_bad: Vec<String> = Vec::new();
    if shard_files.is_empty() {
        s3_bad.push("批次内无分片，判据无法执行（不得空转）".into());
    }
    for name in &no_judg {
        s3_bad.push(format!("{name} 缺同名判读件，行数无从核对"));
    }
    for (shard, mate) in &pairs {
        let (_sr, n_s, shard_err) = &shard_data[shard];
        let (_jr, n_j, _je) = &judg_data[mate];
        if let Some(e) = shard_err {
            s3_bad.push(format!(
                "{} 分片读取异常（{}）",
                shard.file_name().and_then(|n| n.to_str()).unwrap_or(""),
                e
            ));
        }
        if n_s != n_j {
            s3_bad.push(format!(
                "{} 分片 {} 行 vs {} 判读 {} 行",
                shard.file_name().and_then(|n| n.to_str()).unwrap_or(""),
                n_s,
                mate.file_name().and_then(|n| n.to_str()).unwrap_or(""),
                n_j
            ));
        }
    }
    rows.push(Row {
        code: "S3",
        name: "判读件行数＝分片行数",
        ok: s3_bad.is_empty(),
        detail: if s3_bad.is_empty() {
            format!(
                "配对 {} 组，分片 {} 行＝判读 {} 行",
                pairs.len(),
                stats.shard_rows,
                stats.judg_rows
            )
        } else {
            s3_bad.join("；")
        },
    });

    // S4
    let mut all_srecs: Vec<Rec> = Vec::new();
    let mut all_jrecs: Vec<Rec> = Vec::new();
    for (s, m) in &pairs {
        all_srecs.extend(shard_data[s].0.iter().cloned());
        all_jrecs.extend(judg_data[m].0.iter().cloned());
    }
    let (cands, cand_note, _af, _bf) = candidate_key_fields(&all_srecs, &all_jrecs, key_field);
    let mut key_used: Option<String> = None;
    let mut key_note = cand_note.clone();
    let mut s4_bad: Vec<String> = Vec::new();
    if shard_files.is_empty() {
        s4_bad.push("批次内无分片，判据无法执行（不得空转）".into());
    }
    if cands.is_empty() {
        s4_bad.push(cand_note);
    } else if let Some(kf) = key_field {
        key_used = Some(cands[0].clone());
        let (ok, lack, extra, null_s, null_j) = key_set_diff(&shard_data, &judg_data, &pairs, kf);
        if !ok {
            if null_s > 0 || null_j > 0 {
                s4_bad.push(format!("缺“{kf}”字段 {null_s}／{null_j} 行"));
            }
            if !lack.is_empty() {
                s4_bad.push(format!("判读缺 key {} 条：{}", lack.len(), lack.join("、")));
            }
            if !extra.is_empty() {
                s4_bad.push(format!(
                    "判读多 key {} 条：{}",
                    extra.len(),
                    extra.join("、")
                ));
            }
        }
    } else {
        let mut chosen: Option<String> = None;
        let mut diffs: Vec<(String, bool, usize, usize, usize, usize)> = Vec::new();
        for f in &cands {
            let (ok, lack, extra, null_s, null_j) =
                key_set_diff(&shard_data, &judg_data, &pairs, f);
            diffs.push((f.clone(), ok, lack.len(), extra.len(), null_s, null_j));
            if ok && chosen.is_none() {
                chosen = Some(f.clone());
            }
        }
        if let Some(ch) = chosen {
            key_used = Some(ch.clone());
            key_note = if cands.len() > 1 {
                format!("多候选 {} 中“{ch}”两侧集合相等，自动采用", cands.join("、"))
            } else {
                cand_note
            };
        } else {
            key_used = Some(cands[0].clone());
            s4_bad.push(format!(
                "候选字段无一使两侧集合相等：{}",
                diffs
                    .iter()
                    .map(|(f, _ok, lk, ex, ns, nj)| format!(
                        "{f} 缺 {lk}／多 {ex}（空值 {ns}／{nj}）"
                    ))
                    .collect::<Vec<_>>()
                    .join("；")
            ));
        }
    }
    rows.push(Row {
        code: "S4",
        name: "判读件 key 集合＝分片 key 集合",
        ok: s4_bad.is_empty(),
        detail: if s4_bad.is_empty() {
            format!(
                "key 字段＝{}（{}）；配对 {} 组集合相等",
                key_used.clone().unwrap_or_default(),
                key_note,
                pairs.len()
            )
        } else {
            s4_bad.join("；")
        },
    });

    // S5
    let mut s5_bad: Vec<String> = Vec::new();
    if shard_files.is_empty() {
        s5_bad.push("批次内无分片，判据无法执行（不得空转）".into());
    }
    for name in &no_judg {
        s5_bad.push(format!("{name} 缺同名判读件，JSON 无从核对（空转即假绿）"));
    }
    for (_s, mate) in &pairs {
        let (jrecs, _n, _jerr) = &judg_data[mate];
        // 重新逐行解析以取错误明细（与 Python 的 jerrors 同源）
        let (_, _, jerrors) = read_jsonl(mate);
        for (lineno, msg) in jerrors {
            s5_bad.push(format!(
                "{}:{} {}",
                mate.file_name().and_then(|n| n.to_str()).unwrap_or(""),
                lineno,
                msg
            ));
        }
        if let Some(ku) = &key_used {
            let mut seen: HashSet<String> = HashSet::new();
            let mut dup: Vec<String> = Vec::new();
            for r in jrecs {
                let (c, disp) = match r.get(ku) {
                    Some(v) => (val_canon(v), val_disp(v)),
                    None => ("null".to_string(), "None".to_string()),
                };
                if seen.contains(&c) && !dup.contains(&disp) {
                    dup.push(disp);
                }
                seen.insert(c);
            }
            if !dup.is_empty() {
                s5_bad.push(format!(
                    "{} 重复 key {} 条：{}",
                    mate.file_name().and_then(|n| n.to_str()).unwrap_or(""),
                    dup.len(),
                    dup.join("、")
                ));
            }
        }
    }
    rows.push(Row {
        code: "S5",
        name: "判读 JSON 全合法且无重复 key",
        ok: s5_bad.is_empty(),
        detail: if s5_bad.is_empty() {
            format!("配对 {} 件，JSON 全合法、无重复 key", pairs.len())
        } else {
            s5_bad.join("；")
        },
    });

    // S6
    match (ledger, &key_used) {
        (None, _) => rows.push(Row {
            code: "S6",
            name: "台账 key 总量与重复",
            ok: true,
            detail: "未给 --ledger，跳过（不计 FAIL）".into(),
        }),
        (Some(_), None) => rows.push(Row {
            code: "S6",
            name: "台账 key 总量与重复",
            ok: false,
            detail: format!("key 字段未定（{key_note}），台账比对无法执行（不得空转）"),
        }),
        (Some(lp), Some(ku)) if !lp.is_file() => rows.push(Row {
            code: "S6",
            name: "台账 key 总量与重复",
            ok: false,
            detail: format!("台账不存在：{}", lp.display()),
        }),
        (Some(lp), Some(ku)) => {
            let (lrecs, lerr) = ledger_records(lp);
            let l_keys: Vec<Value> = lrecs.iter().map(|r| ledger_key(r, Some(ku))).collect();
            let mut seen: HashSet<String> = HashSet::new();
            let mut dup: Vec<String> = Vec::new();
            for k in &l_keys {
                let c = val_canon(k);
                let disp = val_disp(k);
                if seen.contains(&c) && !dup.contains(&disp) {
                    dup.push(disp);
                }
                seen.insert(c);
            }
            stats.ledger_keys = l_keys.len();
            let j_key_total = all_jrecs
                .iter()
                .map(|r| match r.get(ku) {
                    Some(v) => val_canon(v),
                    None => "null".into(),
                })
                .collect::<HashSet<_>>()
                .len();
            let mut s6_bad: Vec<String> = Vec::new();
            if let Some(e) = lerr {
                s6_bad.push(format!("台账读取异常：{e}"));
            }
            if !dup.is_empty() {
                s6_bad.push(format!("台账重复 key {} 条：{}", dup.len(), dup.join("、")));
            }
            if l_keys.len() < j_key_total {
                s6_bad.push(format!(
                    "台账 {} key < 判读 {} key",
                    l_keys.len(),
                    j_key_total
                ));
            }
            rows.push(Row {
                code: "S6",
                name: "台账 key 总量与重复",
                ok: s6_bad.is_empty(),
                detail: if s6_bad.is_empty() {
                    format!(
                        "台账 {} key ≥ 判读 {} key，无重复",
                        l_keys.len(),
                        j_key_total
                    )
                } else {
                    s6_bad.join("；")
                },
            });
        }
    }

    // S7
    if reject_synthetic {
        let mut s7_bad: Vec<String> = Vec::new();
        for p in shard_files.iter().chain(judg_files.iter()) {
            let name = p.file_name().and_then(|n| n.to_str()).unwrap_or("");
            if name.to_lowercase().contains("pilot") {
                s7_bad.push(format!("文件名含 pilot：{name}"));
            }
        }
        for (_s, mate) in &pairs {
            for rec in &judg_data[mate].0 {
                if rec.raw.contains(SYNTH_MARK) {
                    s7_bad.push(format!(
                        "{} 判读行含 {}",
                        mate.file_name().and_then(|n| n.to_str()).unwrap_or(""),
                        SYNTH_MARK
                    ));
                    break;
                }
            }
        }
        rows.push(Row {
            code: "S7",
            name: "拒绝合成件（pilot-synthetic／pilot 文件名）",
            ok: s7_bad.is_empty(),
            detail: if s7_bad.is_empty() {
                format!(
                    "批次内分片 {} 件、判读 {} 件，无合成标记",
                    shard_files.len(),
                    judg_files.len()
                )
            } else {
                s7_bad.join("；")
            },
        });
    } else {
        rows.push(Row {
            code: "S7",
            name: "拒绝合成件（pilot-synthetic／pilot 文件名）",
            ok: true,
            detail: "未启用 --reject-synthetic，跳过（生产收口建议开启）".into(),
        });
    }
    (rows, stats)
}

fn ledger_records(path: &Path) -> (Vec<Rec>, Option<String>) {
    if ext_lower(path) == "tsv" {
        let (recs, _n, err) = read_shard(path);
        (recs, err)
    } else {
        let (recs, _n, errors) = read_jsonl(path);
        (recs, errors.first().map(|(_, m)| m.clone()))
    }
}

fn report(rows: &[Row], title: &str) -> usize {
    println!("{}", "=".repeat(72));
    println!("{title}");
    println!("{}", "=".repeat(72));
    let mut fails = 0usize;
    for r in rows {
        println!(
            "  [{}] {:<4} {}",
            if r.ok { "PASS" } else { "FAIL" },
            r.code,
            r.name
        );
        println!("           {}", r.detail);
        if !r.ok {
            fails = fails.saturating_add(1);
        }
    }
    println!("{}", "-".repeat(72));
    println!("  合计 {} 项，FAIL {} 项", rows.len(), fails);
    fails
}

// ── 台账对账（--reconcile-ledger）───────────────────────────────────────

#[derive(Clone)]
struct LedgerEntry {
    name: String,
    verdict: String,
    batch: String,
}

/// 合并台账索引：key → 条目；各台账件非空行数；异常。
type LedgerIndex = (
    BTreeMap<String, Vec<LedgerEntry>>,
    BTreeMap<String, usize>,
    Vec<String>,
);

fn ledger_index(dir: &Path) -> LedgerIndex {
    let mut index: BTreeMap<String, Vec<LedgerEntry>> = BTreeMap::new();
    let mut rows: BTreeMap<String, usize> = BTreeMap::new();
    let mut errors: Vec<String> = Vec::new();
    for name in LEDGER_FILES {
        let path = dir.join(name);
        if !path.is_file() {
            errors.push(format!("{name} 不存在"));
            continue;
        }
        let (records, n_lines, bad) = read_jsonl(&path);
        rows.insert(name.to_string(), n_lines);
        for (lineno, msg) in bad {
            errors.push(format!("{name}:{lineno} {msg}"));
        }
        for rec in records {
            let key = if let Some(Value::String(s)) = rec.get("key") {
                s.clone()
            } else {
                errors.push(format!("{name} 有记录缺 key 字段"));
                continue;
            };
            index.entry(key).or_default().push(LedgerEntry {
                name: name.to_string(),
                verdict: rec.get("判定").map_or_default(val_disp),
                batch: rec.get("批次").map_or_default(val_disp),
            });
        }
    }
    (index, rows, errors)
}

fn host_list(path: &Path) -> Vec<String> {
    if !path.is_file() {
        return Vec::new();
    }
    fs::read_to_string(path)
        .unwrap_or_default()
        .lines()
        .map(|l| l.trim().to_string())
        .filter(|l| !l.is_empty())
        .collect()
}

fn anchor_key(db: &str, pk: &str, rel: &str) -> String {
    format!("{db}|{pk}|{rel}")
}

struct AnchorSet {
    occ: Vec<(String, usize)>,
    per_host: BTreeMap<String, usize>,
    mi_keys: HashSet<String>,
}

fn outline_md_files(dir: &Path) -> Vec<PathBuf> {
    let mut out = Vec::new();
    let mut stack = vec![dir.to_path_buf()];
    while let Some(d) = stack.pop() {
        if let Ok(rd) = fs::read_dir(&d) {
            for e in rd.filter_map(std::result::Result::ok) {
                let p = e.path();
                if p.is_dir() {
                    stack.push(p);
                } else if p.extension().and_then(|s| s.to_str()) == Some("md") {
                    out.push(p);
                }
            }
        }
    }
    out.sort();
    out
}

fn anchors_from_outline(directory: &Path) -> (AnchorSet, Vec<String>) {
    let mut occ: BTreeMap<String, usize> = BTreeMap::new();
    let mut per_host: BTreeMap<String, usize> = BTreeMap::new();
    let mut mi_keys: HashSet<String> = HashSet::new();
    if !directory.is_dir() {
        return (
            AnchorSet {
                occ: Vec::new(),
                per_host,
                mi_keys,
            },
            vec![format!("大纲目录不存在：{}", directory.display())],
        );
    }
    let rm_pat = rx(r"ROW_MINE:\s*([\w-]+)\.([\w.]+)\.(\d+)");
    let mi_pat = rx(r"<!--\s*MAIL_INSIGHT:\s*([^>]+?)\s*-->");
    let parent = directory.parent().unwrap_or(directory);
    for path in outline_md_files(directory) {
        let txt = fs::read_to_string(&path).unwrap_or_default();
        let rel = path
            .strip_prefix(parent)
            .map_or_default(|r| r.to_string_lossy().replace('\\', "/"));
        for m in rm_pat.captures_iter(&txt) {
            let k = anchor_key(&m[1], &m[3], &rel);
            let e = occ.entry(k).or_insert(0);
            *e = e.saturating_add(1);
            *per_host.entry(rel.clone()).or_insert(0) =
                (*per_host.entry(rel.clone()).or_insert(0)).saturating_add(1);
        }
        for m in mi_pat.captures_iter(&txt) {
            let k = anchor_key("MAIL_INSIGHT", m[1].trim(), &rel);
            *occ.entry(k.clone()).or_insert(0) =
                (*occ.entry(k.clone()).or_insert(0)).saturating_add(1);
            mi_keys.insert(k);
        }
    }
    (
        AnchorSet {
            occ: occ.into_iter().collect(),
            per_host,
            mi_keys,
        },
        Vec::new(),
    )
}

fn anchors_from_file(path: &Path) -> (AnchorSet, Vec<String>) {
    let mut occ: BTreeMap<String, usize> = BTreeMap::new();
    let mut per_host: BTreeMap<String, usize> = BTreeMap::new();
    let mut mi_keys: HashSet<String> = HashSet::new();
    let text = match fs::read_to_string(path) {
        Ok(t) => t,
        Err(e) => {
            return (
                AnchorSet {
                    occ: Vec::new(),
                    per_host,
                    mi_keys,
                },
                vec![format!("锚点清单读取失败：{e}")],
            );
        }
    };
    let data: Value = match serde_json::from_str(&text) {
        Ok(v) => v,
        Err(e) => {
            return (
                AnchorSet {
                    occ: Vec::new(),
                    per_host,
                    mi_keys,
                },
                vec![format!("锚点清单读取失败：{e}")],
            );
        }
    };
    let arr = match data {
        Value::Array(a) => a,
        _ => {
            return (
                AnchorSet {
                    occ: Vec::new(),
                    per_host,
                    mi_keys,
                },
                vec!["锚点清单须为 JSON 数组".into()],
            );
        }
    };
    for key in arr {
        let k = match key {
            Value::String(s) if s.matches('|').count() >= 2 => s,
            other => {
                return (
                    AnchorSet {
                        occ: Vec::new(),
                        per_host,
                        mi_keys,
                    },
                    vec![format!("锚点清单有非“库|pk|宿主”元素：{other:?}")],
                );
            }
        };
        *occ.entry(k.clone()).or_insert(0) = (*occ.entry(k.clone()).or_insert(0)).saturating_add(1);
        if k.starts_with("MAIL_INSIGHT|") {
            mi_keys.insert(k);
        } else {
            let host = k.splitn(3, '|').nth(2).unwrap_or("").to_string();
            let e = per_host.entry(host).or_insert(0);
            *e = e.saturating_add(1);
        }
    }
    (
        AnchorSet {
            occ: occ.into_iter().collect(),
            per_host,
            mi_keys,
        },
        Vec::new(),
    )
}

fn anchors_from_git(rev: &str, repo_root: &Path) -> (AnchorSet, Vec<String>) {
    let mut occ: BTreeMap<String, usize> = BTreeMap::new();
    let mut per_host: BTreeMap<String, usize> = BTreeMap::new();
    let mut mi_keys: HashSet<String> = HashSet::new();
    let rm_pat = rx(r"ROW_MINE:\s*([\w-]+)\.([\w.]+)\.(\d+)");
    for (pat, kind) in [("ROW_MINE:[^>]*", "rm"), ("MAIL_INSIGHT:[^>]*", "mi")] {
        let out = Command::new(exe_resolve::resolve("git"))
            .arg("grep")
            .arg("-o")
            .arg("-E")
            .arg(pat)
            .arg(rev)
            .arg("--")
            .arg("05-卷册大纲")
            .current_dir(repo_root)
            .output();
        let out = match out {
            Ok(o) => o,
            Err(e) => {
                return (
                    AnchorSet {
                        occ: Vec::new(),
                        per_host,
                        mi_keys,
                    },
                    vec![format!("git grep 失败（rev={rev}）：{e}")],
                );
            }
        };
        let code = out.status.code().unwrap_or(-1);
        if code != 0 && code != 1 {
            return (
                AnchorSet {
                    occ: Vec::new(),
                    per_host,
                    mi_keys,
                },
                vec![format!(
                    "git grep 失败（rev={rev}）：{}",
                    String::from_utf8_lossy(&out.stderr).trim()
                )],
            );
        }
        for line in String::from_utf8_lossy(&out.stdout).lines() {
            let Some((_r, rest)) = line.split_once(':') else {
                continue;
            };
            if rest.is_empty() {
                continue;
            }
            let marker = if kind == "rm" {
                "ROW_MINE:"
            } else {
                "MAIL_INSIGHT:"
            };
            let idx = match rest.find(marker) {
                Some(i) if i > 0 => i,
                _ => continue,
            };
            let rel = rest[..idx].trim_end_matches(':').to_string();
            let mtch = &rest[idx..];
            if kind == "rm" {
                let Some(m) = rm_pat.captures(mtch) else {
                    continue;
                };
                let key = anchor_key(&m[1], &m[3], &rel);
                let e = per_host.entry(rel).or_insert(0);
                *e = e.saturating_add(1);
                let e = occ.entry(key).or_insert(0);
                *e = e.saturating_add(1);
            } else {
                let mid = mtch
                    .split_once("MAIL_INSIGHT:")
                    .map_or("", |x| x.1.trim().trim_end_matches('-').trim());
                if mid.is_empty() {
                    continue;
                }
                let key = anchor_key("MAIL_INSIGHT", mid, &rel);
                mi_keys.insert(key.clone());
                let e = occ.entry(key).or_insert(0);
                *e = e.saturating_add(1);
            }
        }
    }
    (
        AnchorSet {
            occ: occ.into_iter().collect(),
            per_host,
            mi_keys,
        },
        Vec::new(),
    )
}

fn tree_prev_check(beacon_dir: &Path) -> Option<BTreeMap<String, Value>> {
    let path = beacon_dir.join("tree_prev.json");
    if !path.is_file() {
        return None;
    }
    let text = fs::read_to_string(&path).ok()?;
    let v: Value = serde_json::from_str(&text).ok()?;
    match v {
        Value::Object(m) if !m.is_empty() => Some(m.into_iter().collect()),
        _ => None,
    }
}

fn anchor_hashes(as_: &AnchorSet) -> BTreeMap<String, (usize, String)> {
    let mut per: BTreeMap<String, Vec<String>> = BTreeMap::new();
    for (key, n) in &as_.occ {
        if as_.mi_keys.contains(key) {
            continue;
        }
        let Some((db_pk, rel)) = key.rsplit_once('|') else {
            continue;
        };
        let e = per.entry(rel.to_string()).or_default();
        for _ in 0..*n {
            e.push(db_pk.to_string());
        }
    }
    let mut out = BTreeMap::new();
    for (rel, mut anchors) in per {
        anchors.sort();
        let h = crate::build_theme_index::sha1_hex(anchors.join(",").as_bytes());
        out.insert(rel, (anchors.len(), h[..12.min(h.len())].to_string()));
    }
    out
}

fn classify_key(
    key: &str,
    claims: &BTreeMap<String, HashSet<String>>,
    _unclaimed: &HashSet<String>,
    occ: &BTreeMap<String, usize>,
    per_host: &BTreeMap<String, usize>,
    host_keys: &BTreeMap<String, usize>,
) -> (&'static str, String, String) {
    let parts: Vec<&str> = key.splitn(3, '|').collect();
    let shape_ok = parts.len() == 3
        && parts.iter().all(|p| !p.is_empty())
        && rx(r"^[A-Za-z0-9_-]+\|").is_match(key)
        && parts[2].starts_with("05-卷册大纲/");
    if !shape_ok {
        return (
            "other",
            String::new(),
            "key 形制异常（无“库|pk|05-卷册大纲/路径”三段形制，须人工裁）".into(),
        );
    }
    let (db, _pk, rel) = (parts[0], parts[1], parts[2]);
    let mut group = String::new();
    for g in CLAIM_GROUPS {
        if claims.get(g).is_some_and(|s| s.contains(rel)) {
            group = g.to_string();
            break;
        }
    }
    if db == "MAIL_INSIGHT" {
        let tail = if occ.get(key).copied().unwrap_or(0) > 0 {
            format!("宿主组={group}；块仍在快照宿主内")
        } else if !group.is_empty() {
            format!("宿主组={group}；块已不在快照宿主内")
        } else {
            "宿主亦未归组".to_string()
        };
        return (
            "mail-insight-invisible",
            group,
            format!("MAIL_INSIGHT 块：浮标扫描器只认 ROW_MINE，块永不计入已审；{tail}"),
        );
    }
    if group.is_empty() {
        let tail = if per_host.contains_key(rel) {
            "该路径在快照树内但未被认领"
        } else {
            "该路径不在快照大纲树内"
        };
        return (
            "baseline-unassigned",
            String::new(),
            format!("宿主不在任何认领清单（claims_F1..F4 与 UNCLAIMED 均无）；{tail}"),
        );
    }
    if occ.get(key).copied().unwrap_or(0) == 0 {
        let n = per_host.get(rel).copied().unwrap_or(0);
        let m = host_keys.get(rel).copied().unwrap_or(0);
        let evidence = format!(
            "宿主组={group}；快照宿主锚点 n={n}；台账该宿主 key M={m}；M−n={:+}",
            (m as i64).saturating_sub((n as i64))
        );
        return ("orphan-key", group, evidence);
    }
    (
        "other",
        group,
        "锚点在快照宿主内却未计入（计数逻辑不一致，须人工核）".into(),
    )
}

#[expect(clippy::too_many_arguments)]
fn cmd_reconcile(
    ledger_dir: &Path,
    beacon_dir: &Path,
    anchors: Option<&Path>,
    snapshot_rev: Option<&str>,
    outline: Option<&Path>,
    csv_path: Option<&Path>,
    fail_on_other: bool,
    repo_root: &Path,
) -> i32 {
    let mut fails: Vec<String> = Vec::new();
    println!("{}", "=".repeat(72));
    println!("OAA 台账对账（--reconcile-ledger，TD-012／FR-11）");
    println!("{}", "=".repeat(72));
    if !ledger_dir.is_dir() {
        println!("  依赖缺失：台账目录不存在 {}", ledger_dir.display());
        return 2;
    }
    let (index, row_counts, ledger_errors) = ledger_index(ledger_dir);
    let merged: BTreeSet<String> = index.keys().cloned().collect();
    println!(
        "  台账件行数：{}",
        LEDGER_FILES
            .iter()
            .filter(|n| row_counts.contains_key(**n))
            .map(|n| format!("{} {}", n, row_counts[*n]))
            .collect::<Vec<_>>()
            .join("｜")
    );
    println!("  台账合并集（去重 key）：{}", merged.len());
    for msg in ledger_errors {
        fails.push(format!("台账读取异常：{msg}"));
    }
    let beacon_json = beacon_dir.join("beacon.json");
    if !beacon_json.is_file() {
        println!("  依赖缺失：浮标不存在 {}", beacon_json.display());
        return 2;
    }
    let beacon: Value = if let Some(v) = fs::read_to_string(&beacon_json)
        .ok()
        .and_then(|t| serde_json::from_str(&t).ok())
    {
        v
    } else {
        println!("  依赖缺失：浮标读取失败");
        return 2;
    };
    let progress = beacon
        .get("progress")
        .cloned()
        .unwrap_or(Value::Object(Default::default()));
    let mut report_by_group: BTreeMap<&str, i64> = BTreeMap::new();
    for g in CLAIM_GROUPS {
        let n = progress
            .get(g)
            .and_then(|v| v.get("done"))
            .and_then(Value::as_i64)
            .unwrap_or(0);
        report_by_group.insert(g, n);
    }
    let report_total: i64 = report_by_group.values().sum();
    let totals_done = beacon
        .get("totals")
        .and_then(|t| t.get("done"))
        .cloned()
        .unwrap_or(Value::Null);
    println!(
        "  浮标已审合计（四组）：{}（{}）｜beacon.totals.done {}",
        report_total,
        CLAIM_GROUPS
            .iter()
            .map(|g| format!("{g} {}", report_by_group[g]))
            .collect::<Vec<_>>()
            .join("｜"),
        val_disp(&totals_done)
    );

    let mut claims: BTreeMap<String, HashSet<String>> = BTreeMap::new();
    for g in CLAIM_GROUPS {
        claims.insert(
            g.to_string(),
            host_list(&beacon_dir.join(format!("claims_{g}.txt")))
                .into_iter()
                .collect(),
        );
    }
    let unclaimed: HashSet<String> = host_list(&beacon_dir.join("claims_UNCLAIMED.txt"))
        .into_iter()
        .collect();
    println!(
        "  认领清单宿主：{}｜未归组 {}",
        CLAIM_GROUPS
            .iter()
            .map(|g| format!("{g} {}", claims.get(*g).map_or(0, HashSet::len)))
            .collect::<Vec<_>>()
            .join("｜"),
        unclaimed.len()
    );

    if anchors.is_none() && snapshot_rev.is_none() && outline.is_none() {
        println!("  依赖缺失：须给 --anchors／--snapshot-rev／--outline 之一（三选一）");
        return 2;
    }
    let (as_, err, src) = if let Some(a) = anchors {
        let (s, e) = anchors_from_file(a);
        (s, e, format!("锚点清单 {}", a.display()))
    } else if let Some(rev) = snapshot_rev {
        let (s, e) = anchors_from_git(rev, repo_root);
        (
            s,
            e,
            format!("git {} @ 05-卷册大纲", &rev[..rev.len().min(9)]),
        )
    } else {
        let o = outline.unwrap();
        let (s, e) = anchors_from_outline(o);
        (
            s,
            e,
            format!("现行大纲树 {}（路径漂移时仅供诊断）", o.display()),
        )
    };
    if !err.is_empty() {
        fails.extend(err.clone());
        println!("  锚点清单不可用：{}", err.join("；"));
        return 2;
    }
    println!(
        "  锚点清单：{}｜宿主 {}｜ROW_MINE {} ｜MAIL_INSIGHT {}",
        src,
        as_.per_host.len(),
        as_.per_host.values().sum::<usize>(),
        as_.mi_keys.len()
    );

    let prev = tree_prev_check(beacon_dir);
    if snapshot_rev.is_some()
        && let Some(prev) = &prev
    {
        let mine = anchor_hashes(&as_);
        let n_ok = prev
            .iter()
            .filter(|(r, v)| {
                mine.get(*r).map_or(-1, |x| x.0 as i64)
                    == v.get("n").and_then(Value::as_i64).unwrap_or(-2)
            })
            .count();
        let h_ok = prev
            .iter()
            .filter(|(r, v)| {
                mine.get(*r).map(|x| x.1.as_str()) == v.get("h").and_then(|x| x.as_str())
            })
            .count();
        println!(
            "  tree_prev 校验：n 一致 {}／{}，h 一致 {}／{}",
            n_ok,
            prev.len(),
            h_ok,
            prev.len()
        );
        if n_ok != prev.len() || h_ok != prev.len() {
            fails.push(format!(
                "tree_prev 校验不一致：锚点清单与浮标刷新当刻不同源（n {}/{}，h {}/{}）",
                n_ok,
                prev.len(),
                h_ok,
                prev.len()
            ));
        }
    }

    let occ: BTreeMap<String, usize> = as_.occ.iter().cloned().collect();
    let mut occ_done: BTreeMap<&str, i64> = CLAIM_GROUPS.iter().map(|g| (*g, 0)).collect();
    let mut counted: HashSet<String> = HashSet::new();
    let mut dup_keys: Vec<(String, usize)> = Vec::new();
    for (key, n) in &occ {
        if as_.mi_keys.contains(key) || !merged.contains(key) {
            continue;
        }
        counted.insert(key.clone());
        let rel = key.splitn(3, '|').nth(2).unwrap_or("");
        for g in CLAIM_GROUPS {
            if claims.get(g).is_some_and(|s| s.contains(rel)) {
                *occ_done.get_mut(g).unwrap() =
                    (*occ_done.get_mut(g).unwrap()).saturating_add(*n as i64);
                break;
            }
        }
        if *n > 1 {
            dup_keys.push((key.clone(), *n));
        }
    }
    println!(
        "  重建已审合计（出现次）：{}（{}）",
        occ_done.values().sum::<i64>(),
        CLAIM_GROUPS
            .iter()
            .map(|g| format!("{g} {}", occ_done[g]))
            .collect::<Vec<_>>()
            .join("｜")
    );
    println!(
        "  重建已审（去重 key）：{}｜浮标重复计：{}",
        counted.len(),
        (occ_done.values().sum::<i64>()).saturating_sub(counted.len() as i64)
    );
    if occ_done.values().sum::<i64>() != report_total {
        fails.push(format!(
            "重建已审 {} ≠ 浮标 {}（锚点清单非同刻或浮标已陈旧）",
            occ_done.values().sum::<i64>(),
            report_total
        ));
    }

    let counted_set: BTreeSet<String> = counted.iter().cloned().collect();
    let uncounted: BTreeSet<String> = merged.difference(&counted_set).cloned().collect();
    let mut host_keys: BTreeMap<String, usize> = BTreeMap::new();
    for k in &merged {
        if k.matches('|').count() >= 2
            && let Some(host) = k.splitn(3, '|').nth(2)
        {
            *host_keys.entry(host.to_string()).or_insert(0) =
                (*host_keys.entry(host.to_string()).or_insert(0)).saturating_add(1);
        }
    }
    let per_host_map: BTreeMap<String, usize> = as_.per_host.clone();
    struct DiffRow {
        key: String,
        category: &'static str,
        group: String,
        ledger_files: String,
        verdict: String,
        batch: String,
        evidence: String,
    }
    let mut rows: Vec<DiffRow> = Vec::new();
    let mut cat: BTreeMap<&str, usize> = CAT_ORDER.iter().map(|c| (*c, 0)).collect();
    for key in &uncounted {
        let (category, group, evidence) =
            classify_key(key, &claims, &unclaimed, &occ, &per_host_map, &host_keys);
        let rec = index.get(key).cloned().unwrap_or_else(|| {
            vec![LedgerEntry {
                name: String::new(),
                verdict: String::new(),
                batch: String::new(),
            }]
        });
        *cat.get_mut(category).unwrap() = (*cat.get_mut(category).unwrap()).saturating_add(1);
        let mut names: Vec<String> = rec
            .iter()
            .map(|r| r.name.clone())
            .filter(|n| !n.is_empty())
            .collect();
        names.sort();
        names.dedup();
        rows.push(DiffRow {
            key: key.clone(),
            category,
            group,
            ledger_files: names.join(";"),
            verdict: rec[0].verdict.clone(),
            batch: rec[0].batch.clone(),
            evidence,
        });
    }

    if let Some(cp) = csv_path {
        if let Some(d) = cp.parent() {
            let _ = fs::create_dir_all(d);
        }
        let mut out = String::new();
        out.push_str(
            &CSV_HEADER
                .iter()
                .map(|f| csv_field(f))
                .collect::<Vec<_>>()
                .join(","),
        );
        out.push('\n');
        for r in &rows {
            let fields = [
                r.key.clone(),
                r.category.to_string(),
                r.group.clone(),
                r.ledger_files.clone(),
                r.verdict.clone(),
                r.batch.clone(),
                r.evidence.clone(),
            ];
            out.push_str(
                &fields
                    .iter()
                    .map(|f| csv_field(f))
                    .collect::<Vec<_>>()
                    .join(","),
            );
            out.push('\n');
        }
        let _ = fs::write(cp, out);
        println!(
            "  逐条差异已落：{}（{} 行＋表头）",
            cp.display(),
            rows.len()
        );
    }

    println!("{}", "-".repeat(72));
    for category in CAT_ORDER {
        println!("  [{:<23}] {:6} 条", category, cat[category]);
    }
    let net = (merged.len() as i64).saturating_sub(report_total);
    let dup = (occ_done.values().sum::<i64>()).saturating_sub(counted.len() as i64);
    println!(
        "  未计入 key 合计 {} ＝ {}",
        rows.len(),
        CAT_ORDER
            .iter()
            .map(|c| cat[c].to_string())
            .collect::<Vec<_>>()
            .join("＋")
    );
    println!(
        "  净差（合并集 − 浮标已审）{} ＝ 未计入 {} − 浮标重复计 {}",
        net,
        rows.len(),
        dup
    );
    for (key, n) in &dup_keys {
        println!("  重复计明细：{key} 在宿主内出现 {n} 次");
    }

    if (rows.len() as i64).saturating_sub(dup) == net {
        println!(
            "  结算闭合：未计入 {} − 重复计 {} ＝ 净差 {} ✅",
            rows.len(),
            dup,
            net
        );
    } else {
        fails.push(format!(
            "结算不闭合：未计入 {} − 重复计 {} ≠ 净差 {}",
            rows.len(),
            dup,
            net
        ));
    }
    if !fails.is_empty() {
        println!("{}", "-".repeat(72));
        for msg in &fails {
            println!("  [FAIL] {msg}");
        }
    }
    let other = cat["other"];
    if other > 0 {
        println!(
            "  ⚠ other {} 条须人工裁（逐条见 {}）",
            other,
            csv_path.map_or_else(
                || "未给 --csv，故未落盘".to_string(),
                |p| p.display().to_string()
            )
        );
        if fail_on_other {
            fails.push(format!("other {other} 条（--fail-on-other）"));
        }
    }
    println!("{}", "=".repeat(72));
    i32::from(!fails.is_empty())
}

fn csv_field(s: &str) -> String {
    if s.contains(',') || s.contains('"') || s.contains('\n') || s.contains('\r') {
        format!("\"{}\"", s.replace('"', "\"\""))
    } else {
        s.to_string()
    }
}

// ── 自检 ────────────────────────────────────────────────────────────────

const SHARD_NAME: &str = "f1_b12_s001.jsonl";
const SHARD_NAME2: &str = "f1_b12_s002.jsonl";
const OUT_SHARD: &str = "f4_b99_s001.jsonl";
const OUT_JUDG: &str = "pilot_f4_b99_notes.jsonl";

fn jstr(s: &str) -> String {
    serde_json::to_string(s).unwrap_or_default()
}

fn row_json(pk: i64) -> String {
    format!(
        "{{\"key\": {}, \"line\": {}, \"db\": \"host-a\", \"pk\": {}, \"anchor_line\": {}, \"summ_line\": {}}}",
        jstr(&format!("host-a|{pk}|05-卷册大纲/x.md")),
        pk.saturating_mul(5),
        pk,
        jstr(&format!("<!-- ROW_MINE: host-a.messages.{pk} -->")),
        jstr(&format!("样例行 {pk}。"))
    )
}

fn judg_json(pk: i64) -> String {
    format!(
        "{{\"key\": {}, \"line\": {}, \"判定\": \"keep\", \"理由\": \"样例\", \"问题\": []}}",
        jstr(&format!("host-a|{pk}|05-卷册大纲/x.md")),
        pk.saturating_mul(5)
    )
}

fn write_fixture(root: &Path) -> (PathBuf, PathBuf) {
    let shards = root.join("shards");
    let judg = root.join("judgements");
    let _ = fs::create_dir_all(&shards);
    let _ = fs::create_dir_all(&judg);
    for (name, pks) in [(SHARD_NAME, [1i64, 2]), (SHARD_NAME2, [3, 4])] {
        let sl: Vec<String> = pks.iter().map(|p| row_json(*p)).collect();
        let jl: Vec<String> = pks.iter().map(|p| judg_json(*p)).collect();
        let _ = fs::write(shards.join(name), sl.join("\n") + "\n");
        let _ = fs::write(judg.join(name), jl.join("\n") + "\n");
    }
    let out_s: Vec<String> = [91i64, 92, 93].iter().map(|p| row_json(*p)).collect();
    let _ = fs::write(shards.join(OUT_SHARD), out_s.join("\n") + "\n");
    let _ = fs::write(
        judg.join(OUT_JUDG),
        format!(
            "{{\"key\": \"host-a|91|05-卷册大纲/x.md\", \"判定\": \"keep\", \"理由\": {} }}\n",
            jstr(&format!("{SYNTH_MARK} 样例"))
        ),
    );
    let pl: Vec<String> = (1..=4)
        .map(|pk| {
            format!(
                "{{\"key\": {}, \"判定\": \"keep\"}}",
                jstr(&format!("host-a|{pk}|05-卷册大纲/x.md"))
            )
        })
        .collect();
    let _ = fs::write(root.join("processed_f1.jsonl"), pl.join("\n") + "\n");
    (shards, judg)
}

fn mutate_missing_judgement(_shards: &Path, judg: &Path) {
    let _ = fs::remove_file(judg.join(SHARD_NAME2));
    assert!(!judg.join(SHARD_NAME2).exists(), "回读：缺判读件夹具未落盘");
}

fn mutate_row_shift(_shards: &Path, judg: &Path) {
    let p = judg.join(SHARD_NAME);
    let text = fs::read_to_string(&p).unwrap_or_default();
    let first = text.lines().next().unwrap_or("");
    let _ = fs::write(&p, format!("{first}\n"));
    let (recs, n, _e) = read_jsonl(&p);
    assert!(
        recs.len() == 1 && n == 1,
        "回读：行数不符夹具未落盘（{n} 行）"
    );
}

fn mutate_bad_json(_shards: &Path, judg: &Path) {
    let p = judg.join(SHARD_NAME);
    let mut text = fs::read_to_string(&p).unwrap_or_default();
    text.push_str("{\"key\": \"host-a|9|05-卷册大纲/x.md\", \"判定\": \n");
    let _ = fs::write(&p, text);
    let (recs, n, errors) = read_jsonl(&p);
    assert!(
        n == 3 && !errors.is_empty(),
        "回读：坏 JSON 夹具未落盘（{n} 行、错 {} 条）",
        errors.len()
    );
    let _ = recs;
}

fn mutate_dup_key(_shards: &Path, judg: &Path) {
    let p = judg.join(SHARD_NAME);
    let dup = judg_json(1);
    let _ = fs::write(&p, format!("{dup}\n{dup}\n"));
    let (recs, n, _e) = read_jsonl(&p);
    let keys: HashSet<String> = recs
        .iter()
        .map(|r| r.get("key").map_or_default(val_disp))
        .collect();
    assert!(
        n == 2 && keys.len() == 1,
        "回读：重复 key 夹具未落盘（{n} 行、{} key）",
        keys.len()
    );
}

fn rewrite_recs(path: &Path, f: impl Fn(&Rec) -> Vec<(String, Value)>) {
    let (recs, _n, _e) = read_jsonl(path);
    let lines: Vec<String> = recs
        .iter()
        .map(|r| {
            let vals = f(r);
            let body: Vec<String> = vals
                .iter()
                .map(|(k, v)| {
                    format!(
                        "{}: {}",
                        jstr(k),
                        serde_json::to_string(v).unwrap_or_default()
                    )
                })
                .collect();
            format!("{{{}}}", body.join(", "))
        })
        .collect();
    let _ = fs::write(path, lines.join("\n") + "\n");
}

fn mutate_key_ambiguous(shards: &Path, judg: &Path) {
    for name in [SHARD_NAME, SHARD_NAME2] {
        let sp = shards.join(name);
        rewrite_recs(&sp, |r| {
            let mut v = r.vals.clone();
            let pk = r.get("pk").and_then(Value::as_i64).unwrap_or(0);
            v.push(("id".into(), Value::from(1000_i64.saturating_add(pk))));
            v
        });
        let jp = judg.join(name);
        rewrite_recs(&jp, |r| {
            let mut v = r.vals.clone();
            let pk: i64 = r
                .get("key")
                .and_then(|k| k.as_str())
                .and_then(|k| k.split('|').nth(1))
                .and_then(|x| x.parse().ok())
                .unwrap_or(0);
            v.push(("pk".into(), Value::from(pk)));
            v.push(("id".into(), Value::from(1000_i64.saturating_add(pk))));
            v
        });
    }
    for p in [shards.join(SHARD_NAME), judg.join(SHARD_NAME)] {
        let (recs, _n, _e) = read_jsonl(&p);
        for rec in recs {
            assert!(
                rec.contains("pk") && rec.contains("id") && rec.contains("key"),
                "回读：key 歧义夹具未落盘"
            );
        }
    }
}

fn mutate_key_all_mismatch(shards: &Path, judg: &Path) {
    for name in [SHARD_NAME, SHARD_NAME2] {
        let sp = shards.join(name);
        rewrite_recs(&sp, |r| {
            let mut v = r.vals.clone();
            let pk = r.get("pk").and_then(Value::as_i64).unwrap_or(0);
            v.push(("id".into(), Value::from(1000_i64.saturating_add(pk))));
            v
        });
        let jp = judg.join(name);
        rewrite_recs(&jp, |r| {
            let pk: i64 = r
                .get("key")
                .and_then(|k| k.as_str())
                .and_then(|k| k.split('|').nth(1))
                .and_then(|x| x.parse().ok())
                .unwrap_or(0);
            let mut vals: Vec<(String, Value)> = Vec::new();
            for (k, val) in &r.vals {
                if k == "key" {
                    vals.push((
                        k.clone(),
                        Value::from(format!(
                            "host-a|{}|05-卷册大纲/x.md",
                            pk.saturating_add(500)
                        )),
                    ));
                } else {
                    vals.push((k.clone(), val.clone()));
                }
            }
            vals.push(("pk".into(), Value::from(pk.saturating_add(100))));
            vals.push(("id".into(), Value::from(2000_i64.saturating_add(pk))));
            vals
        });
    }
    for p in [shards.join(SHARD_NAME), judg.join(SHARD_NAME)] {
        let (recs, _n, _e) = read_jsonl(&p);
        for rec in &recs {
            assert!(
                rec.contains("pk") && rec.contains("id") && rec.contains("key"),
                "回读：全不等夹具未落盘"
            );
        }
    }
    let (a, _n, _e) = read_jsonl(&shards.join(SHARD_NAME));
    let (b, _n, _e) = read_jsonl(&judg.join(SHARD_NAME));
    for f in KEY_PRIORITY {
        let sa: BTreeSet<String> = a.iter().filter_map(|r| r.get(f)).map(val_canon).collect();
        let sb: BTreeSet<String> = b.iter().filter_map(|r| r.get(f)).map(val_canon).collect();
        assert!(sa != sb, "回读：全不等夹具字段“{f}”竟两侧相等");
    }
}

fn mutate_synthetic(_shards: &Path, judg: &Path) {
    let p = judg.join(SHARD_NAME);
    let (mut recs, _n, _e) = read_jsonl(&p);
    if let Some(first) = recs.first_mut()
        && let Some(pos) = first.vals.iter().position(|(k, _)| k == "理由")
    {
        first.vals[pos].1 = Value::from(format!("{SYNTH_MARK} 合成样例"));
    }
    let lines: Vec<String> = recs
        .iter()
        .map(|r| {
            let body: Vec<String> = r
                .vals
                .iter()
                .map(|(k, v)| {
                    format!(
                        "{}: {}",
                        jstr(k),
                        serde_json::to_string(v).unwrap_or_default()
                    )
                })
                .collect();
            format!("{{{}}}", body.join(", "))
        })
        .collect();
    let _ = fs::write(&p, lines.join("\n") + "\n");
    let _ = fs::write(
        judg.join("pilot_f1_b12_notes.jsonl"),
        "{\"key\": \"host-a|1|05-卷册大纲/x.md\", \"判定\": \"keep\"}\n",
    );
    let back = fs::read_to_string(&p).unwrap_or_default();
    assert!(back.contains(SYNTH_MARK), "回读：合成标记夹具未落盘");
    assert!(
        judg.join("pilot_f1_b12_notes.jsonl").exists(),
        "回读：pilot 文件名夹具未落盘"
    );
}

fn readback_positive(shards: &Path, judg: &Path) {
    let s_all = data_files(shards);
    let j_all = data_files(judg);
    let sfiles: Vec<&PathBuf> = s_all
        .iter()
        .filter(|p| p.to_string_lossy().contains("f1_b12"))
        .collect();
    let jfiles: Vec<&PathBuf> = j_all
        .iter()
        .filter(|p| p.to_string_lossy().contains("f1_b12"))
        .collect();
    assert!(
        s_all.len() == 3,
        "回读：分片目录应为 3 件（含 1 件批外），实为 {}",
        s_all.len()
    );
    assert!(
        j_all.len() == 3,
        "回读：判读目录应为 3 件（含 1 件批外），实为 {}",
        j_all.len()
    );
    assert!(
        sfiles.len() == 2,
        "回读：批次内分片应为 2 件，实为 {}",
        sfiles.len()
    );
    assert!(
        jfiles.len() == 2,
        "回读：批次内判读应为 2 件，实为 {}",
        jfiles.len()
    );
    let n_s: usize = sfiles.iter().map(|p| read_shard(p).0.len()).sum();
    let n_j: usize = jfiles.iter().map(|p| read_jsonl(p).0.len()).sum();
    assert!(n_s == 4, "回读：分片应为 2×2＝4 行，实为 {n_s}");
    assert!(n_j == 4, "回读：判读应为 2×2＝4 行，实为 {n_j}");
    for p in &sfiles {
        assert!(
            judg.join(p.file_name().unwrap()).exists(),
            "回读：{} 无同名判读件",
            p.display()
        );
    }
    let s_keys: BTreeSet<String> = sfiles
        .iter()
        .flat_map(|p| read_shard(p).0)
        .map(|r| r.get("pk").map_or_default(val_disp))
        .collect();
    let j_keys: BTreeSet<String> = jfiles
        .iter()
        .flat_map(|p| read_jsonl(p).0)
        .map(|r| {
            r.get("key")
                .and_then(|k| k.as_str())
                .and_then(|k| k.split('|').nth(1))
                .unwrap_or("")
                .to_string()
        })
        .collect();
    assert!(s_keys == j_keys, "回读：正样本 key 集合不等");
    let out_s = shards.join(OUT_SHARD);
    let out_j = judg.join(OUT_JUDG);
    assert!(read_jsonl(&out_s).0.len() == 3, "回读：批外分片应为 3 行");
    assert!(
        fs::read_to_string(&out_j)
            .unwrap_or_default()
            .contains(SYNTH_MARK),
        "回读：批外判读应含合成标记"
    );
    assert!(
        !judg.join(OUT_SHARD).exists(),
        "回读：批外分片不应有同名判读"
    );
}

struct CliRun {
    code: i32,
    marks: BTreeMap<String, String>,
    out: String,
}

fn run_cli(
    shards: &Path,
    judg: &Path,
    ledger: Option<&Path>,
    batch: Option<&str>,
    key_field: Option<&str>,
    reject_synthetic: bool,
) -> CliRun {
    let exe = std::env::current_exe().expect("current_exe");
    let mut cmd = Command::new(exe);
    cmd.arg("audit-oaa-batch")
        .arg("--shards")
        .arg(shards)
        .arg("--judgements")
        .arg(judg);
    if let Some(l) = ledger {
        cmd.arg("--ledger").arg(l);
    }
    if let Some(b) = batch {
        cmd.arg("--batch").arg(b);
    }
    if let Some(k) = key_field {
        cmd.arg("--key-field").arg(k);
    }
    if reject_synthetic {
        cmd.arg("--reject-synthetic");
    }
    let outp = cmd.output().expect("子进程");
    let out = format!(
        "{}{}",
        String::from_utf8_lossy(&outp.stdout),
        String::from_utf8_lossy(&outp.stderr)
    );
    let mut marks: BTreeMap<String, String> = BTreeMap::new();
    for c in rx(r"(?m)^\s*\[(PASS|FAIL)\]\s+(S\d)\b").captures_iter(&out) {
        marks.insert(c[2].to_string(), c[1].to_string());
    }
    CliRun {
        code: outp.status.code().unwrap_or(-1),
        marks,
        out,
    }
}

fn py_list(items: &[String]) -> String {
    format!(
        "[{}]",
        items
            .iter()
            .map(|s| format!("'{s}'"))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

#[expect(clippy::too_many_arguments)]
fn expect(
    title: &str,
    case_dir: &Path,
    failures: &mut Vec<String>,
    mutate: Option<fn(&Path, &Path)>,
    ledger: bool,
    batch: Option<&str>,
    key_field: Option<&str>,
    reject_synthetic: bool,
    want_exit: i32,
    want_fail: &[&str],
) -> (PathBuf, PathBuf) {
    let (shards, judg) = write_fixture(case_dir);
    readback_positive(&shards, &judg);
    if let Some(m) = mutate {
        m(&shards, &judg);
    }
    let ld = if ledger {
        Some(case_dir.join("processed_f1.jsonl"))
    } else {
        None
    };
    let r = run_cli(
        &shards,
        &judg,
        ld.as_deref(),
        batch,
        key_field,
        reject_synthetic,
    );
    let mut fails: Vec<String> = r
        .marks
        .iter()
        .filter(|(_, m)| *m == "FAIL")
        .map(|(c, _)| c.clone())
        .collect();
    fails.sort();
    println!(
        "· {:<22} 退出码 {}，FAIL {}",
        title,
        r.code,
        if fails.is_empty() {
            "无".to_string()
        } else {
            py_list(&fails)
        }
    );
    if r.code != want_exit {
        failures.push(format!("{title} 退出码 {}≠{}", r.code, want_exit));
    }
    if r.marks.len() != 7 {
        failures.push(format!(
            "{title} 未打印 S1–S7 七条判据（实 {} 条）",
            r.marks.len()
        ));
    }
    if want_exit == 0 {
        if !fails.is_empty() {
            failures.push(format!("{title} 应全 PASS，实际 FAIL {}", py_list(&fails)));
        }
    } else {
        let want: BTreeSet<String> = want_fail.iter().map(ToString::to_string).collect();
        let have: BTreeSet<String> = fails.iter().cloned().collect();
        let missing: Vec<String> = want.difference(&have).cloned().collect();
        if !missing.is_empty() {
            failures.push(format!(
                "{title} 未命中 {}（实际 FAIL {}）",
                py_list(&missing),
                py_list(&fails)
            ));
        }
    }
    if r.out.trim().is_empty() {
        failures.push(format!("{title} 输出为空，自检空转"));
    }
    (shards, judg)
}

fn write_reconcile_fixture(root: &Path) -> (PathBuf, PathBuf, PathBuf) {
    let ledger = root.join("ledger");
    let beacon = root.join("beacon");
    let _ = fs::create_dir_all(&ledger);
    let _ = fs::create_dir_all(&beacon);
    let host = "05-卷册大纲/f1_host.md";
    let other = "05-卷册大纲/unclaimed_host.md";
    let base = [
        format!("{{\"key\": \"db1|1|{host}\", \"判定\": \"keep\", \"批次\": \"b01\"}}"),
        format!("{{\"key\": \"db1|9|{host}\", \"判定\": \"remap-removed\", \"批次\": \"b02\"}}"),
        "{\"key\": \"NOTAKEY\", \"判定\": \"存疑\", \"批次\": \"b03\"}".to_string(),
    ];
    let f1 = [
        format!("{{\"key\": \"db1|2|{host}\", \"判定\": \"fix-text\", \"批次\": \"f1b01\"}}"),
        format!("{{\"key\": \"dbX|7|{other}\", \"判定\": \"keep\", \"批次\": \"f1b01\"}}"),
        format!("{{\"key\": \"MAIL_INSIGHT|m1|{host}\", \"判定\": \"keep\", \"批次\": \"f1b01\"}}"),
    ];
    let sets: [(&str, &[String]); 5] = [
        ("processed.jsonl", &base),
        ("processed_f1.jsonl", &f1),
        ("processed_f2.jsonl", &[]),
        ("processed_f3.jsonl", &[]),
        ("processed_f4.jsonl", &[]),
    ];
    for (name, recs) in sets {
        let body: String = recs.iter().map(|r| format!("{r}\n")).collect();
        let _ = fs::write(ledger.join(name), body);
    }
    let _ = fs::write(beacon.join("claims_F1.txt"), format!("{host}\n"));
    for g in ["F2", "F3", "F4"] {
        let _ = fs::write(beacon.join(format!("claims_{g}.txt")), "");
    }
    let _ = fs::write(beacon.join("claims_UNCLAIMED.txt"), "");
    let _ = fs::write(
        beacon.join("beacon.json"),
        "{\"progress\": {\"F1\": {\"done\": 3}, \"F2\": {\"done\": 0}, \"F3\": {\"done\": 0}, \"F4\": {\"done\": 0}}, \"totals\": {\"done\": 6, \"pending\": 0, \"anchors_total\": 3}}",
    );
    let anchors = vec![
        format!("db1|1|{host}"),
        format!("db1|2|{host}"),
        format!("db1|2|{host}"),
    ];
    let ap = root.join("anchors.json");
    let _ = fs::write(&ap, serde_json::to_string(&anchors).unwrap_or_default());
    (ledger, beacon, ap)
}

fn run_reconcile(
    ledger: &Path,
    beacon: &Path,
    anchors: &Path,
    csv: &Path,
    extra: &[&str],
) -> (i32, String) {
    let exe = std::env::current_exe().expect("current_exe");
    let mut cmd = Command::new(exe);
    cmd.arg("audit-oaa-batch")
        .arg("--reconcile-ledger")
        .arg("--ledger-dir")
        .arg(ledger)
        .arg("--beacon-dir")
        .arg(beacon)
        .arg("--anchors")
        .arg(anchors)
        .arg("--csv")
        .arg(csv);
    for x in extra {
        cmd.arg(x);
    }
    let outp = cmd.output().expect("子进程");
    (
        outp.status.code().unwrap_or(-1),
        format!(
            "{}{}",
            String::from_utf8_lossy(&outp.stdout),
            String::from_utf8_lossy(&outp.stderr)
        ),
    )
}

fn expect_reconcile(title: &str, case_dir: &Path, failures: &mut Vec<String>) {
    let (ledger, beacon, anchors) = write_reconcile_fixture(case_dir);
    let csv_path = case_dir.join("diff.csv");
    let (code, out) = run_reconcile(&ledger, &beacon, &anchors, &csv_path, &[]);
    println!("· {title:<22} 退出码 {code}");
    if code != 0 {
        let tail: String = out
            .trim()
            .chars()
            .rev()
            .take(200)
            .collect::<Vec<_>>()
            .into_iter()
            .rev()
            .collect();
        failures.push(format!("{title} 退出码 {code}≠0（{tail}）"));
    }
    let want = [
        ("mail-insight-invisible", 1),
        ("baseline-unassigned", 1),
        ("orphan-key", 1),
        ("other", 1),
    ];
    for (category, n) in want {
        let pat = format!(r"\[\s*{}\s*\]\s+{} 条", regex::escape(category), n);
        if !rx(&pat).is_match(&out) {
            failures.push(format!(
                "{title} 未命中类别 {category}（判据失效或计数≠{n}）"
            ));
        }
    }
    if !out.contains("结算闭合") {
        failures.push(format!("{title} 结算未闭合（未计入 − 重复计 ≠ 净差）"));
    }
    if !csv_path.is_file() {
        failures.push(format!("{title} 未落 CSV"));
        return;
    }
    let rows: Vec<Vec<String>> = fs::read_to_string(&csv_path)
        .unwrap_or_default()
        .lines()
        .map(|l| l.split(',').map(ToString::to_string).collect())
        .collect();
    let hdr: Vec<String> = CSV_HEADER.iter().map(ToString::to_string).collect();
    if rows.first() != Some(&hdr) {
        failures.push(format!("{title} CSV 表头不符"));
    }
    let body = &rows[1.min(rows.len())..];
    if body.len() != 4 {
        failures.push(format!("{title} CSV 应为 4 行，实为 {}", body.len()));
    }
    let mut cats: BTreeMap<String, usize> = BTreeMap::new();
    for r in body {
        if r.len() > 1 {
            *cats.entry(r[1].clone()).or_insert(0) =
                (*cats.entry(r[1].clone()).or_insert(0)).saturating_add(1);
        }
    }
    for (category, n) in want {
        if cats.get(category).copied().unwrap_or(0) != n {
            failures.push(format!(
                "{title} CSV 类别 {category} 计数 {}≠{n}",
                cats.get(category).copied().unwrap_or(0)
            ));
        }
    }
    if body.iter().any(|r| r.len() > 6 && r[6].is_empty()) {
        failures.push(format!("{title} CSV 有证据列为空的行"));
    }
}

fn cmd_selftest() -> i32 {
    let mut failures: Vec<String> = Vec::new();
    let tmp = std::env::temp_dir().join(format!("oaabatch_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    expect(
        "正样本 2 片×2 行",
        &tmp.join("case_01"),
        &mut failures,
        None,
        true,
        Some("f1_b12"),
        None,
        false,
        0,
        &[],
    );
    expect(
        "缺判读件不得空转",
        &tmp.join("case_02"),
        &mut failures,
        Some(mutate_missing_judgement),
        true,
        Some("f1_b12"),
        None,
        false,
        1,
        &["S2", "S3", "S5"],
    );
    expect(
        "行数不符",
        &tmp.join("case_03"),
        &mut failures,
        Some(mutate_row_shift),
        true,
        Some("f1_b12"),
        None,
        false,
        1,
        &["S3"],
    );
    expect(
        "坏 JSON",
        &tmp.join("case_04"),
        &mut failures,
        Some(mutate_bad_json),
        true,
        Some("f1_b12"),
        None,
        false,
        1,
        &["S5"],
    );
    expect(
        "重复 key",
        &tmp.join("case_05"),
        &mut failures,
        Some(mutate_dup_key),
        true,
        Some("f1_b12"),
        None,
        false,
        1,
        &["S4", "S5"],
    );
    let (sh6, j6) = expect(
        "批外件（--batch 过滤）",
        &tmp.join("case_06a"),
        &mut failures,
        None,
        true,
        Some("f1_b12"),
        None,
        false,
        0,
        &[],
    );
    let r6 = run_cli(
        &sh6,
        &j6,
        Some(&tmp.join("case_06a").join("processed_f1.jsonl")),
        Some("f1_b12"),
        None,
        false,
    );
    if !r6.out.contains("判读 2／3") {
        failures.push("批外判读件未被过滤：S1 未显示判读 2／3".into());
    }
    expect(
        "批外件（不过滤即 FAIL）",
        &tmp.join("case_06b"),
        &mut failures,
        None,
        true,
        None,
        None,
        false,
        1,
        &["S2", "S3", "S5"],
    );
    let (sh7, j7) = expect(
        "pk/key 同存自动采用",
        &tmp.join("case_07"),
        &mut failures,
        Some(mutate_key_ambiguous),
        false,
        Some("f1_b12"),
        None,
        false,
        0,
        &[],
    );
    let r7 = run_cli(&sh7, &j7, None, Some("f1_b12"), None, false);
    if !r7.out.contains("key 字段＝pk") {
        failures.push("pk/key 同存未注明采用字段 pk（自动采用失效）".into());
    }
    expect(
        "key 字段显式 pk",
        &tmp.join("case_07b"),
        &mut failures,
        Some(mutate_key_ambiguous),
        true,
        Some("f1_b12"),
        Some("pk"),
        false,
        0,
        &[],
    );
    let (shc, jc) = expect(
        "候选字段皆不等",
        &tmp.join("case_07c"),
        &mut failures,
        Some(mutate_key_all_mismatch),
        false,
        Some("f1_b12"),
        None,
        false,
        1,
        &["S4"],
    );
    let rc = run_cli(&shc, &jc, None, Some("f1_b12"), None, false);
    if !rc.out.contains("无一使两侧集合相等") {
        failures.push("候选字段皆不等未列出各字段差异计数".into());
    }
    expect(
        "synthetic 默认放行",
        &tmp.join("case_08"),
        &mut failures,
        Some(mutate_synthetic),
        true,
        Some("f1_b12"),
        None,
        false,
        0,
        &[],
    );
    expect(
        "synthetic 拒绝",
        &tmp.join("case_08b"),
        &mut failures,
        Some(mutate_synthetic),
        true,
        Some("f1_b12"),
        None,
        true,
        1,
        &["S7"],
    );
    expect_reconcile("台账对账四类命中", &tmp.join("rec_01"), &mut failures);
    let (l, b, a) = write_reconcile_fixture(&tmp.join("rec_02"));
    let mut bj: Value = fs::read_to_string(b.join("beacon.json"))
        .ok()
        .and_then(|t| serde_json::from_str(&t).ok())
        .unwrap_or(Value::Null);
    if let Some(v) = bj
        .get_mut("progress")
        .and_then(|p| p.get_mut("F1"))
        .and_then(|x| x.get_mut("done"))
    {
        *v = Value::from(99);
    }
    let _ = fs::write(
        b.join("beacon.json"),
        serde_json::to_string(&bj).unwrap_or_default(),
    );
    let (code, out) = run_reconcile(&l, &b, &a, &tmp.join("rec_02").join("d.csv"), &[]);
    println!("· {:<22} 退出码 {}", "台账对账浮标不符", code);
    if code != 1 || !out.contains("重建已审") {
        failures.push(format!("台账对账浮标不符未判 FAIL（退出码 {code}）"));
    }
    let (l2, b2, a2) = write_reconcile_fixture(&tmp.join("rec_03"));
    let (code, out) = run_reconcile(
        &l2,
        &b2,
        &a2,
        &tmp.join("rec_03").join("d.csv"),
        &["--fail-on-other"],
    );
    println!("· {:<22} 退出码 {}", "台账对账 other 即 FAIL", code);
    if code != 1 || !out.contains("other") {
        failures.push(format!("--fail-on-other 未判 FAIL（退出码 {code}）"));
    }
    let _ = fs::remove_dir_all(&tmp);
    if !failures.is_empty() {
        println!("  ❌ 判据非空自检失败：");
        for f in &failures {
            println!("     - {f}");
        }
        return 1;
    }
    println!(
        "  ✅ 判据非空自检通过：正样本 0 FAIL；缺判读件不得空转／批外件过滤／pk/key 同存自动采用／候选字段皆不等／synthetic 拒绝五类新夹具与行数不符／坏 JSON／重复 key 既有夹具均命中；台账对账四类差异＋重复计结算闭合、浮标不符与 --fail-on-other 双双判红，退出码 0／1 正确"
    );
    0
}

// ── CLI ────────────────────────────────────────────────────────────────

struct Opts {
    shards: Option<PathBuf>,
    judgements: Option<PathBuf>,
    ledger: Option<PathBuf>,
    batch: Option<String>,
    key_field: Option<String>,
    reject_synthetic: bool,
    selftest: bool,
    reconcile: bool,
    ledger_dir: Option<PathBuf>,
    beacon_dir: Option<PathBuf>,
    anchors: Option<PathBuf>,
    snapshot_rev: Option<String>,
    outline: Option<PathBuf>,
    csv: Option<PathBuf>,
    fail_on_other: bool,
}

fn parse(args: &[String]) -> std::result::Result<Opts, String> {
    let mut o = Opts {
        shards: None,
        judgements: None,
        ledger: None,
        batch: None,
        key_field: None,
        reject_synthetic: false,
        selftest: false,
        reconcile: false,
        ledger_dir: None,
        beacon_dir: None,
        anchors: None,
        snapshot_rev: None,
        outline: None,
        csv: None,
        fail_on_other: false,
    };
    let mut i = 0;
    while i < args.len() {
        let a = args[i].as_str();
        match a {
            "--shards" | "--judgements" | "--ledger" | "--batch" | "--key-field"
            | "--ledger-dir" | "--beacon-dir" | "--anchors" | "--snapshot-rev" | "--outline"
            | "--csv" => {
                let v = match args.get(i.saturating_add(1)) {
                    Some(v) => v.clone(),
                    None => {
                        return Err(format!("argument {a}: expected one argument"));
                    }
                };
                match a {
                    "--shards" => o.shards = Some(PathBuf::from(v)),
                    "--judgements" => o.judgements = Some(PathBuf::from(v)),
                    "--ledger" => o.ledger = Some(PathBuf::from(v)),
                    "--batch" => o.batch = Some(v),
                    "--key-field" => o.key_field = Some(v),
                    "--ledger-dir" => o.ledger_dir = Some(PathBuf::from(v)),
                    "--beacon-dir" => o.beacon_dir = Some(PathBuf::from(v)),
                    "--anchors" => o.anchors = Some(PathBuf::from(v)),
                    "--snapshot-rev" => o.snapshot_rev = Some(v),
                    "--outline" => o.outline = Some(PathBuf::from(v)),
                    _ => o.csv = Some(PathBuf::from(v)),
                }
                i = i.saturating_add(1);
            }
            "--reject-synthetic" => o.reject_synthetic = true,
            "--selftest" => o.selftest = true,
            "--reconcile-ledger" => o.reconcile = true,
            "--fail-on-other" => o.fail_on_other = true,
            "-h" | "--help" => {
                print_help();
                return Err(String::new());
            }
            other => return Err(format!("unrecognized arguments: {other}")),
        }
        i = i.saturating_add(1);
    }
    Ok(o)
}

fn print_help() {
    println!(
        "usage: dbtool audit-oaa-batch --shards DIR --judgements DIR [--ledger FILE] [--batch TAG] [--key-field pk|id|key] [--reject-synthetic]｜--selftest｜--reconcile-ledger [--snapshot-rev REV] [--csv PATH]"
    );
}

fn main_flow(root: &Path, o: &Opts) -> i32 {
    if o.selftest {
        return cmd_selftest();
    }
    if o.reconcile {
        let ledger_dir = o
            .ledger_dir
            .clone()
            .unwrap_or_else(|| root.join("script/_db_row_mining/audit_outline"));
        let beacon_dir = o
            .beacon_dir
            .clone()
            .unwrap_or_else(|| ledger_dir.join("beacon"));
        return cmd_reconcile(
            &ledger_dir,
            &beacon_dir,
            o.anchors.as_deref(),
            o.snapshot_rev.as_deref(),
            o.outline.as_deref(),
            o.csv.as_deref(),
            o.fail_on_other,
            root,
        );
    }
    let (Some(shards), Some(judg)) = (&o.shards, &o.judgements) else {
        eprintln!(
            "用法：audit_oaa_batch.py --shards DIR --judgements DIR [--ledger FILE] [--batch TAG] [--key-field pk|id|key] [--reject-synthetic]｜--selftest｜--reconcile-ledger [--snapshot-rev REV] [--csv PATH]"
        );
        return 2;
    };
    let (rows, stats) = audit(
        shards,
        judg,
        o.ledger.as_deref(),
        o.batch.as_deref(),
        o.key_field.as_deref(),
        o.reject_synthetic,
    );
    let fails = report(&rows, "OAA 批次收口对账门禁（第三十件）");
    if stats.dep_missing {
        eprintln!("  依赖缺失：目录不存在（退出码 2）");
        return 2;
    }
    i32::from(fails > 0)
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    match parse(args) {
        Ok(o) => Ok(ExitCode::from(main_flow(root, &o) as u8)),
        Err(msg) if msg.is_empty() => Ok(ExitCode::SUCCESS),
        Err(msg) => {
            eprintln!("dbtool audit-oaa-batch: error: {msg}");
            Ok(ExitCode::from(2))
        }
    }
}
