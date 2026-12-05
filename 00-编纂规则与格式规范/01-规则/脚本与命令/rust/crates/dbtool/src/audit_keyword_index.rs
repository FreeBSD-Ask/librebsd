//! `dbtool audit-keyword-index` —— 主题词索引门禁（第二十七件；替代 audit_keyword_index.py）。
//!
//! 判据七组：A schema／计数；B 覆盖与题面双射（委派 build_theme_index::check_all）；C 词质；
//! D 侧面；E 对齐码；F 反查一致；G 尺寸。`--list` 委派 list_stats；`--selftest` 七类负向夹具。
//!
//! 退出码：0 PASS；1 FAIL；2 致命。

use crate::build_theme_index as bti;
use crate::embed::{parse_json, JVal};
use regex::Regex;
use std::collections::{HashMap, HashSet};
use std::path::{Path, PathBuf};
use std::process::ExitCode;

const TREE: &str = "05-卷册大纲";
const SELFTEST_REL: &str = "script/_keyword_index_selftest";
const MAX_KW_MB: f64 = 5.0;
const MAX_REV_MB: f64 = 2.0;
const MAX_SHARE: f64 = 0.30;

fn is_cjk(c: char) -> bool {
    let u = c as u32;
    (0x3400..=0x4dbf).contains(&u) || (0x4e00..=0x9fff).contains(&u)
}
fn ccs_re() -> &'static Regex {
    use std::sync::OnceLock;
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^[A-Za-z][A-Za-z0-9 ,&/.\-]*(~[A-Za-z0-9 ,&/.\-~]+)?$").unwrap())
}
fn clc_re() -> &'static Regex {
    use std::sync::OnceLock;
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^[A-Z]{1,3}[0-9][0-9.\-]*$").unwrap())
}

fn load_docs(out_dir: &Path) -> Option<(JVal, JVal)> {
    let kw = bti::load_disk(out_dir, bti::KW).ok()??;
    let rev = bti::load_disk(out_dir, bti::REV).ok()??;
    Some((kw, rev))
}

/// 判据项：(code, detail)。
type Diag = (String, String);

/// 返回 (problems, warns)，各为 (code, detail) 列表。
fn check_dir(out_dir: &Path, structure: bool) -> (Vec<Diag>, Vec<Diag>) {
    let mut problems: Vec<(String, String)> = Vec::new();
    let mut warns: Vec<(String, String)> = Vec::new();
    let (kw, rev) = match load_docs(out_dir) {
        Some(x) => x,
        None => {
            return (
                vec![("A0".to_string(), "派生件无法解析".to_string())],
                warns,
            );
        }
    };
    let vocab = match bti::load_vocab(Path::new(bti::VOCAB)) {
        Ok((v, _)) => v,
        Err(e) => return (vec![("A0".to_string(), format!("词表：{}", e.0))], warns),
    };
    let vocab_obj = bti::as_obj(&vocab).cloned().unwrap_or_default();
    let concepts: Vec<JVal> = bti::obj_get(&vocab_obj, "concepts")
        .and_then(bti::as_arr)
        .cloned()
        .unwrap_or_default();
    let mut by_id: HashMap<String, JVal> = HashMap::new();
    for c in &concepts {
        if let Some(id) = bti::as_obj(c)
            .and_then(|o| bti::obj_get(o, "id"))
            .and_then(bti::as_str)
        {
            by_id.insert(id.to_string(), c.clone());
        }
    }
    let banned: HashSet<String> = bti::obj_get(&vocab_obj, "banned")
        .and_then(bti::as_arr)
        .map(|a| {
            a.iter()
                .filter_map(bti::as_str)
                .map(|s| s.to_string())
                .collect()
        })
        .unwrap_or_default();
    let projects: HashSet<String> = bti::obj_get(&vocab_obj, "projects")
        .and_then(bti::as_obj)
        .map(|o| o.iter().map(|(k, _)| k.clone()).collect())
        .unwrap_or_default();
    let mut tech_all: HashSet<String> = HashSet::new();
    for c in &concepts {
        if let Some(ts) = bti::as_obj(c)
            .and_then(|o| bti::obj_get(o, "techTerms"))
            .and_then(bti::as_arr)
        {
            for t in ts {
                if let Some(s) = bti::as_str(t) {
                    tech_all.insert(s.to_lowercase());
                }
            }
        }
    }

    let kw_obj = bti::as_obj(&kw).cloned().unwrap_or_default();
    let rev_obj = bti::as_obj(&rev).cloned().unwrap_or_default();
    let kw_meta = bti::obj_get(&kw_obj, "meta")
        .and_then(bti::as_obj)
        .cloned()
        .unwrap_or_default();
    let rev_meta = bti::obj_get(&rev_obj, "meta")
        .and_then(bti::as_obj)
        .cloned()
        .unwrap_or_default();

    // A
    if bti::obj_get(&kw_meta, "schema").and_then(bti::as_str) != Some(bti::SCHEMA_KW) {
        problems.push(("A1".into(), "keywords schema 不符".into()));
    }
    if bti::obj_get(&rev_meta, "schema").and_then(bti::as_str) != Some(bti::SCHEMA_REV) {
        problems.push(("A1".into(), "theme_index schema 不符".into()));
    }
    if structure {
        if let Ok(probs) = bti::check_all(out_dir, false) {
            for p in probs {
                problems.push(("B1".into(), p));
            }
        }
    }
    let secs = bti::obj_get(&kw_obj, "sections")
        .and_then(bti::as_obj)
        .cloned()
        .unwrap_or_default();
    let def_int = |k: &str| {
        bti::obj_get(&kw_meta, k)
            .and_then(bti::as_int)
            .unwrap_or(-999)
    };
    let n_secs = secs.len() as i64;
    if def_int("sections") != n_secs {
        problems.push((
            "A2".into(),
            format!("meta.sections={}，实有 {}", def_int("sections"), n_secs),
        ));
    }
    let n_ch = bti::obj_get(&kw_obj, "chapters")
        .and_then(bti::as_obj)
        .map(|o| o.len())
        .unwrap_or(0) as i64;
    if def_int("chapters") != n_ch {
        problems.push(("A2".into(), "meta.chapters 与章键数不符".into()));
    }
    let subs_sum: i64 = secs
        .iter()
        .map(|(_, r)| {
            bti::as_obj(r)
                .and_then(|o| bti::obj_get(o, "subs"))
                .and_then(bti::as_int)
                .unwrap_or(0)
        })
        .sum();
    if def_int("subsections") != subs_sum {
        problems.push(("A2".into(), "meta.subsections 与节 subs 合计不符".into()));
    }

    // C
    let mut share: HashMap<String, i64> = HashMap::new();
    let mut share_norm: HashMap<String, i64> = HashMap::new();
    let kw_themes = bti::obj_get(&kw_obj, "themes")
        .and_then(bti::as_obj)
        .cloned()
        .unwrap_or_default();
    for (sid, row) in &secs {
        let ro = bti::as_obj(row).cloned().unwrap_or_default();
        let themes = bti::arr_strings(&ro, "themes");
        let auto = bti::arr_strings(&ro, "auto");
        let n = (themes.len() + auto.len()) as i64;
        let is_meta = bti::obj_get(&ro, "meta")
            .and_then(bti::as_bool)
            .unwrap_or(false);
        let title = bti::obj_get(&ro, "title")
            .and_then(bti::as_str)
            .unwrap_or("")
            .to_string();
        if is_meta {
            if !(bti::META_MIN..=bti::META_MAX).contains(&n) {
                problems.push(("C1".into(), format!("元节 {} 词数 {} 越界", sid, n)));
            }
            for cid in &themes {
                let broader = by_id
                    .get(cid)
                    .and_then(bti::as_obj)
                    .and_then(|o| bti::obj_get(o, "broader"))
                    .and_then(bti::as_str)
                    .unwrap_or("");
                if broader != bti::META_DOMAIN {
                    problems.push(("C1".into(), format!("元节 {} 主题 {} 非史学域", sid, cid)));
                }
            }
            if !auto.is_empty() {
                problems.push(("C1".into(), format!("元节 {} 不得有补位词", sid)));
            }
        } else if !(bti::MIN_T..=bti::MAX_T).contains(&n) {
            problems.push(("C1".into(), format!("节 {} 词数 {} 越界", sid, n)));
        }
        if auto.len() > 2 {
            problems.push(("C4".into(), format!("节 {} 补位词 >2", sid)));
        }
        for a in &auto {
            if !title.contains(a.as_str()) || banned.contains(a) || !a.chars().any(is_cjk) {
                problems.push(("C4".into(), format!("节 {} 补位词非法：{}", sid, a)));
            }
        }
        for cid in &themes {
            *share.entry(cid.clone()).or_insert(0) += 1;
            if !is_meta {
                *share_norm.entry(cid.clone()).or_insert(0) += 1;
            }
            let c = match by_id.get(cid) {
                Some(c) => c,
                None => {
                    problems.push(("C0".into(), format!("节 {} 引用词表外主题 {}", sid, cid)));
                    continue;
                }
            };
            let pref = bti::as_obj(c)
                .and_then(|o| bti::obj_get(o, "prefLabel"))
                .and_then(bti::as_str)
                .unwrap_or("")
                .to_string();
            let idx_label = bti::obj_get(&kw_themes, cid)
                .and_then(bti::as_obj)
                .and_then(|o| bti::obj_get(o, "label"))
                .and_then(bti::as_str)
                .map(|s| s.to_string());
            let lab = match idx_label {
                Some(l) if !l.is_empty() => l,
                _ => pref.clone(),
            };
            if lab != pref {
                problems.push((
                    "C7".into(),
                    format!("索引标签与词表不符：{} ≠ {}", lab, pref),
                ));
            }
            if banned.contains(&lab) {
                problems.push(("C2".into(), format!("节 {} 主题为禁用泛词：{}", sid, lab)));
            }
            let cjk = lab.chars().filter(|c| is_cjk(*c)).count();
            let other = lab
                .chars()
                .filter(|c| c.is_alphanumeric() && !is_cjk(*c))
                .count();
            if cjk < 1 || cjk < other {
                problems.push(("C3".into(), format!("主题正名中文占比不足：{}", lab)));
            }
        }
    }

    // used 集
    let mut used: HashSet<String> = share.keys().cloned().collect();
    for (_, row) in &secs {
        for d in bti::arr_strings(
            bti::as_obj(row).map(|x| x.as_slice()).unwrap_or(&[]),
            "domains",
        ) {
            used.insert(d);
        }
    }
    let delta = bti::obj_get(&kw_obj, "subsection_delta")
        .and_then(bti::as_obj)
        .cloned()
        .unwrap_or_default();
    for (_, row) in &delta {
        for cid in bti::arr_strings(bti::as_obj(row).map(|x| x.as_slice()).unwrap_or(&[]), "add") {
            used.insert(cid);
        }
    }
    if def_int("subsections") == 0 {
        println!("SKIP C5／C6（骨架树：0 小节正文，主题分布与词表覆盖率无可判内容）");
    } else {
        let n_norm = secs
            .iter()
            .filter(|(_, r)| {
                !bti::as_obj(r)
                    .and_then(|o| bti::obj_get(o, "meta"))
                    .and_then(bti::as_bool)
                    .unwrap_or(false)
            })
            .count() as i64;
        let denom = n_norm.max(1) as f64;
        for (cid, n) in &share_norm {
            if (*n as f64) / denom > MAX_SHARE {
                let lab = by_id
                    .get(cid)
                    .and_then(bti::as_obj)
                    .and_then(|o| bti::obj_get(o, "prefLabel"))
                    .and_then(bti::as_str)
                    .unwrap_or(cid);
                problems.push((
                    "C5".into(),
                    format!(
                        "主题 {} 占普通节 {:.1}% > 30%（{}／{}）",
                        lab,
                        100.0 * *n as f64 / denom,
                        n,
                        n_norm
                    ),
                ));
            }
        }
        let mut unused: Vec<String> = by_id
            .keys()
            .filter(|k| !used.contains(*k))
            .cloned()
            .collect();
        unused.sort();
        if !unused.is_empty() {
            let head: Vec<&str> = unused.iter().take(5).map(|s| s.as_str()).collect();
            warns.push((
                "C6".into(),
                format!("词表概念零使用 {} 个（如 {:?}）", unused.len(), head),
            ));
        }
    }

    // D
    for (sid, row) in &secs {
        let ro = bti::as_obj(row).cloned().unwrap_or_default();
        let tech = bti::arr_strings(&ro, "technical_terms");
        if tech.len() > 8 {
            problems.push(("D2".into(), format!("节 {} technical_terms >8", sid)));
        }
        for t in &tech {
            if !tech_all.contains(&t.to_lowercase()) {
                problems.push(("D2".into(), format!("节 {} 技术词不在词表：{}", sid, t)));
            }
        }
        for p in bti::arr_strings(&ro, "projects") {
            if !projects.contains(&p) {
                problems.push(("D1".into(), format!("节 {} 未知项目侧面：{}", sid, p)));
            }
        }
    }

    // E
    for c in &concepts {
        let o = bti::as_obj(c).cloned().unwrap_or_default();
        let ccs = bti::obj_get(&o, "ccs").and_then(bti::as_str).unwrap_or("");
        let clc = bti::obj_get(&o, "clc").and_then(bti::as_str).unwrap_or("");
        let id = bti::obj_get(&o, "id").and_then(bti::as_str).unwrap_or("");
        if !ccs.is_empty() && !ccs_re().is_match(ccs) {
            problems.push(("E1".into(), format!("ccs 格式非法：{}（{}）", id, ccs)));
        }
        if !clc.is_empty() && !clc_re().is_match(clc) {
            problems.push(("E2".into(), format!("clc 格式非法：{}（{}）", id, clc)));
        }
    }

    // F
    let kw_sha = bti::sha256_hex(bti::dumps(&kw).as_bytes());
    if bti::obj_get(&rev_meta, "source_sha256").and_then(bti::as_str) != Some(kw_sha.as_str()) {
        problems.push(("F1".into(), "theme_index source_sha256 不符".into()));
    }
    let rev_keys: HashSet<String> = bti::obj_get(&rev_obj, "themes")
        .and_then(bti::as_obj)
        .map(|o| o.iter().map(|(k, _)| k.clone()).collect())
        .unwrap_or_default();
    if rev_keys != used {
        problems.push((
            "F2".into(),
            "theme_index 主题集与 keywords 使用集不符".into(),
        ));
    }

    // G
    let kw_mb = std::fs::metadata(out_dir.join(bti::KW))
        .map(|m| m.len() as f64 / 1048576.0)
        .unwrap_or(0.0);
    let rev_mb = std::fs::metadata(out_dir.join(bti::REV))
        .map(|m| m.len() as f64 / 1048576.0)
        .unwrap_or(0.0);
    if kw_mb > MAX_KW_MB {
        problems.push((
            "G1".into(),
            format!("chapter_keywords.json {:.2} MB > 5 MB", kw_mb),
        ));
    }
    if rev_mb > MAX_REV_MB {
        problems.push((
            "G1".into(),
            format!("theme_index.json {:.2} MB > 2 MB", rev_mb),
        ));
    }
    (problems, warns)
}

fn cmd_check(out_dir: &Path) -> i32 {
    println!("{}", "=".repeat(72));
    println!("主题词索引门禁（schema theme-index/4／theme-reverse/2）");
    println!("{}", "=".repeat(72));
    let (problems, warns) = check_dir(out_dir, true);
    for (code, detail) in &warns {
        println!("  WARN [{}] {}", code, detail);
    }
    if !problems.is_empty() {
        println!("  校验：FAIL（{} 项）", problems.len());
        for (code, detail) in problems.iter().take(60) {
            println!("    · [{}] {}", code, detail);
        }
        return 1;
    }
    println!("  校验：PASS（A–G 七组判据零命中）");
    0
}

// ------------------------------------------------------------------ selftest（七类负向夹具）
#[allow(clippy::ptr_arg)]
fn set_obj(o: &mut Vec<(String, JVal)>, k: &str, v: JVal) {
    for (kk, vv) in o.iter_mut() {
        if kk == k {
            *vv = v;
            return;
        }
    }
    o.push((k.to_string(), v));
}
fn get_obj_mut<'a>(o: &'a mut Vec<(String, JVal)>, k: &str) -> Option<&'a mut JVal> {
    o.iter_mut().find(|(kk, _)| kk == k).map(|(_, v)| v)
}

fn write_doc(path: &Path, doc: &JVal) {
    let text = format!("{}\n", bti::py_dumps_indent(doc, 1));
    let _ = std::fs::write(path, text);
}

#[allow(clippy::collapsible_if)]
fn apply_case(doc: &mut JVal, idx: usize, sid: &str, tid: &str) {
    match idx {
        0 => {
            // 缺节：删 sections[sid]
            if let Some(o) = bti::as_obj_mut(doc) {
                if let Some(s) = get_obj_mut(o, "sections") {
                    if let Some(so) = bti::as_obj_mut(s) {
                        so.retain(|(k, _)| k != sid);
                    }
                }
            }
        }
        1 => {
            // 多节：sections["999.9"] = clone(sections[sid])
            let row = bti::as_obj(doc)
                .and_then(|o| bti::obj_get(o, "sections"))
                .and_then(bti::as_obj)
                .and_then(|so| so.iter().find(|(k, _)| k == sid))
                .map(|(_, v)| v.clone());
            if let (Some(row), Some(o)) = (row, bti::as_obj_mut(doc)) {
                if let Some(s) = get_obj_mut(o, "sections").and_then(bti::as_obj_mut) {
                    set_obj(s, "999.9", row);
                }
            }
        }
        2 | 3 => {
            // 泛词／英文正名：themes[tid].label = 值
            let lab = if idx == 2 { "freebsd" } else { "Foo" };
            if let Some(o) = bti::as_obj_mut(doc) {
                if let Some(t) = get_obj_mut(o, "themes").and_then(bti::as_obj_mut) {
                    if let Some(c) = get_obj_mut(t, tid).and_then(bti::as_obj_mut) {
                        set_obj(c, "label", JVal::Str(lab.into()));
                    }
                }
            }
        }
        4 => {
            // 词数越界：themes 截 1，删 auto
            if let Some(o) = bti::as_obj_mut(doc) {
                if let Some(s) = get_obj_mut(o, "sections").and_then(bti::as_obj_mut) {
                    if let Some(r) = get_obj_mut(s, sid).and_then(bti::as_obj_mut) {
                        if let Some(t) = get_obj_mut(r, "themes") {
                            if let JVal::Arr(a) = t {
                                a.truncate(1);
                            }
                        }
                        r.retain(|(k, _)| k != "auto");
                    }
                }
            }
        }
        5 => {
            // 悬空主题：themes.push(TH-XX-999)
            if let Some(o) = bti::as_obj_mut(doc) {
                if let Some(s) = get_obj_mut(o, "sections").and_then(bti::as_obj_mut) {
                    if let Some(r) = get_obj_mut(s, sid).and_then(bti::as_obj_mut) {
                        if let Some(t) = get_obj_mut(r, "themes") {
                            if let JVal::Arr(a) = t {
                                a.push(JVal::Str("TH-XX-999".into()));
                            }
                        }
                    }
                }
            }
        }
        6 => {
            // 反查缺项：rev.themes 删首个键
            if let Some(o) = bti::as_obj_mut(doc) {
                if let Some(t) = get_obj_mut(o, "themes").and_then(bti::as_obj_mut) {
                    if let Some(first) = t.first().map(|(k, _)| k.clone()) {
                        t.retain(|(k, _)| k != &first);
                    }
                }
            }
        }
        _ => {}
    }
}

fn run_selftest(root: &Path) -> i32 {
    let rood: PathBuf = root.join(TREE);
    let fix = root.join(SELFTEST_REL);
    let _ = std::fs::remove_dir_all(&fix);
    let _ = std::fs::create_dir_all(&fix);
    let kw_src = rood.join(bti::KW);
    let rev_src = rood.join(bti::REV);
    let _ = std::fs::copy(&kw_src, fix.join(bti::KW));
    let _ = std::fs::copy(&rev_src, fix.join(bti::REV));

    let (base, _) = check_dir(&fix, false);
    let mut ok = base.is_empty();
    println!("{}", "=".repeat(72));
    println!("判据非空自检（基线须 PASS；七类夹具须命中）");
    println!("{}", "=".repeat(72));
    println!("  [{}] 基线 PASS", if ok { "PASS" } else { "FAIL" });
    if !base.is_empty() {
        for (c, d) in base.iter().take(10) {
            println!("    · [{}] {}", c, d);
        }
    }

    // 选一个非元节、themes≥3 的 sid
    let kw_doc =
        parse_json(&std::fs::read_to_string(fix.join(bti::KW)).unwrap_or_default()).unwrap();
    let kw_o = bti::as_obj(&kw_doc).cloned().unwrap_or_default();
    let secs = bti::obj_get(&kw_o, "sections")
        .and_then(bti::as_obj)
        .cloned()
        .unwrap_or_default();
    let mut sorted_keys: Vec<String> = secs.iter().map(|(k, _)| k.clone()).collect();
    sorted_keys.sort();
    let mut target_sid: Option<String> = None;
    for k in &sorted_keys {
        let r = bti::obj_get(&secs, k)
            .and_then(bti::as_obj)
            .cloned()
            .unwrap_or_default();
        let is_meta = bti::obj_get(&r, "meta")
            .and_then(bti::as_bool)
            .unwrap_or(false);
        if !is_meta && bti::arr_strings(&r, "themes").len() >= 3 {
            target_sid = Some(k.clone());
            break;
        }
    }
    let sid = match target_sid {
        Some(s) => s,
        None => {
            println!("  ❌ 无合适夹具节");
            let _ = std::fs::remove_dir_all(&fix);
            return 1;
        }
    };
    let themes_of = |d: &JVal| -> Vec<String> {
        let o = bti::as_obj(d)
            .and_then(|o| bti::obj_get(o, "sections"))
            .and_then(bti::as_obj)
            .cloned()
            .unwrap_or_default();
        let r = bti::obj_get(&o, &sid)
            .and_then(bti::as_obj)
            .cloned()
            .unwrap_or_default();
        bti::arr_strings(&r, "themes")
    };
    let tid = themes_of(&kw_doc).first().cloned().unwrap_or_default();

    // 七类夹具：(title, file, mutate-fn, expect-code)
    let kw_path = fix.join(bti::KW);
    let rev_path = fix.join(bti::REV);
    let cases: [(&str, bool, &str); 7] = [
        ("缺节", true, "A2"),
        ("多节", true, "A2"),
        ("泛词", true, "C2"),
        ("英文正名", true, "C3"),
        ("词数越界", true, "C1"),
        ("悬空主题", true, "C0"),
        ("反查缺项", false, "F2"),
    ];
    for (idx, (title, is_kw, expect)) in cases.iter().enumerate() {
        let path: &std::path::Path = if *is_kw { &kw_path } else { &rev_path };
        let mut doc = parse_json(&std::fs::read_to_string(path).unwrap_or_default()).unwrap();
        apply_case(&mut doc, idx, &sid, &tid);
        write_doc(path, &doc);
        let (probs, _) = check_dir(&fix, false);
        let codes: HashSet<String> = probs.iter().map(|(c, _)| c.clone()).collect();
        let hit = codes.contains(*expect);
        ok = ok && hit;
        let mut cs: Vec<String> = codes.into_iter().collect();
        cs.sort();
        let shown = if cs.is_empty() {
            "空".to_string()
        } else {
            format!("{:?}", &cs[..cs.len().min(8)])
        };
        println!(
            "  [{}] {}：期望 {}；实得 {}",
            if hit { "PASS" } else { "FAIL" },
            title,
            expect,
            shown
        );
        let _ = std::fs::copy(&kw_src, fix.join(bti::KW));
        let _ = std::fs::copy(&rev_src, fix.join(bti::REV));
    }
    println!("{}", "-".repeat(72));
    let _ = std::fs::remove_dir_all(&fix);
    if ok {
        println!("  ✅ 判据非空：基线 PASS，七类夹具全部命中");
        0
    } else {
        println!("  ❌ 判据可能为空");
        1
    }
}

const HELP: &str = "usage: audit-keyword-index [--check] [--list] [--selftest] [--help]\n\n主题词索引门禁（A–G 七组判据）\n";

pub fn run(root: &Path, args: &[String]) -> anyhow::Result<ExitCode> {
    let rood = root.join(TREE);
    let mut list = false;
    let mut selftest = false;
    for a in args {
        match a.as_str() {
            "--check" => {}
            "--list" => list = true,
            "--selftest" => selftest = true,
            "-h" | "--help" => {
                print!("{HELP}");
                return Ok(ExitCode::SUCCESS);
            }
            other => {
                eprintln!("audit_keyword_index.py: error: 无法识别的参数：{other}");
                return Ok(ExitCode::from(2));
            }
        }
    }
    if selftest {
        return Ok(ExitCode::from(run_selftest(root) as u8));
    }
    if list {
        return match bti::list_stats(&rood) {
            Ok(c) => Ok(ExitCode::from(c as u8)),
            Err(e) => {
                eprintln!("FATAL {}", e.0);
                Ok(ExitCode::from(2))
            }
        };
    }
    Ok(ExitCode::from(cmd_check(&rood) as u8))
}
