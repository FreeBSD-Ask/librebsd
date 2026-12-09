//! `dbtool audit-data-integrity` —— 05-卷册大纲/目录 DATA 数据完整性审计（DATA 门禁；替代 audit_data_integrity.py）。
//!
//! 读取 `index.html` 内嵌压缩数据块 `opt-data-blob`（gzip+base64；回退历史 `var DATA = {...}`），
//! 审计 persons 段的 n 数组污染：①JSON 残片 ②邮箱形态（仅提示）③内部标识串 ④无人类可读姓名；
//! 并核对 persons／refs 段与真值库派生一致（委派 `dbtool export-catalog --check`，库不可达时降级跳过）。
//!
//! 用法：`dbtool audit-data-integrity [index.html 路径]`。0 问题 exit 0。

use crate::build_theme_index::{arr_strings, as_arr, as_obj, as_str, obj_get};
use crate::embed::{JVal, base64_decode, blob_re, gunzip, parse_json};
use regex::Regex;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

fn ident_re() -> &'static Regex {
    use std::sync::OnceLock;
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| {
        Regex::new(r"^(person_id_(legacy|new):|freebsd_account|openbsd_account|netbsd_account|dragonflybsd_account|name_variant|nickname|other)\b").unwrap()
    })
}
fn data_re() -> &'static Regex {
    use std::sync::OnceLock;
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| {
        Regex::new(r"(?s)var\s+DATA\s*=\s*(\{.*?\});\s*(?:\n\s*var\s+\w+\s*=\s*|$)").unwrap()
    })
}

fn is_cjk(c: char) -> bool {
    let u = c as u32;
    (0x4e00..=0x9fff).contains(&u)
}
fn truncate(s: &str, n: usize) -> String {
    s.chars().take(n).collect()
}

fn extract_data(html: &str, issues: &mut Vec<String>) -> Option<JVal> {
    if let Some(caps) = blob_re().captures(html) {
        let content = caps.get(2).map(|m| m.as_str()).unwrap_or("");
        let stripped: String = content.chars().filter(|c| !c.is_whitespace()).collect();
        let decoded = base64_decode(&stripped)
            .and_then(|b| gunzip(&b))
            .and_then(|bytes| parse_json(&String::from_utf8_lossy(&bytes)));
        match decoded {
            Ok(v) => Some(v),
            Err(e) => {
                issues.push(format!("压缩数据块解码失败：{}", e));
                None
            }
        }
    } else if let Some(caps) = data_re().captures(html) {
        let raw = caps.get(1).map(|m| m.as_str()).unwrap_or("");
        match parse_json(raw) {
            Ok(v) => Some(v),
            Err(e) => {
                issues.push(format!("DATA 段不是合法 JSON：{}", e));
                None
            }
        }
    } else {
        issues.push(
            "未找到数据载荷（压缩数据块 opt-data-blob 与历史 var DATA 载体均未命中）".to_string(),
        );
        None
    }
}

struct PersonsAudit {
    issues: Vec<String>,
    persons_n: usize,
    total_names: usize,
    enum_mode: bool,
    email_hint: usize,
}

/// persons 段四类污染检测（从 `run` 抽出以便 `--selftest` 机验）。
fn audit_persons(data: &JVal) -> PersonsAudit {
    let dobj = as_obj(data).cloned().unwrap_or_default();
    let persons: Vec<JVal> = obj_get(&dobj, "persons")
        .and_then(as_arr)
        .cloned()
        .unwrap_or_default();
    let mut issues: Vec<String> = Vec::new();
    if persons.is_empty() {
        issues.push("persons 数组为空".to_string());
    }
    // 形态检测：枚举化（前 5 人含 names）／扁平同构（n）
    let enum_mode = persons
        .iter()
        .take(5)
        .any(|p| as_obj(p).and_then(|o| obj_get(o, "names")).is_some());
    let mut candidates: Vec<(String, Vec<String>)> = Vec::new();
    if enum_mode {
        for p in &persons {
            let po = as_obj(p).cloned().unwrap_or_default();
            let names = obj_get(&po, "names")
                .and_then(as_obj)
                .cloned()
                .unwrap_or_default();
            let mut c = arr_strings(&names, "zh");
            c.extend(arr_strings(&names, "en"));
            let id = obj_get(&po, "id")
                .and_then(as_str)
                .unwrap_or("?")
                .to_string();
            candidates.push((id, c));
        }
    } else {
        for p in &persons {
            let po = as_obj(p).cloned().unwrap_or_default();
            let c = arr_strings(&po, "n");
            let r = obj_get(&po, "r")
                .and_then(as_str)
                .unwrap_or("?")
                .to_string();
            candidates.push((r, c));
        }
    }
    // 1) JSON 残片
    for (pid, items) in &candidates {
        for s0 in items {
            let s = s0.trim();
            if (s.starts_with('{') && s.contains("\"value\""))
                || (s.ends_with('}') && s.contains("\"value\""))
            {
                issues.push(format!("n 数组 JSON 残片：{}（{}）", truncate(s, 60), pid));
            }
        }
    }
    // 2) 邮箱提示（不判错）
    let email_hint = candidates
        .iter()
        .flat_map(|(_, items)| items)
        .filter(|x| x.contains('@'))
        .count();
    // 3) 内部标识串
    for (pid, items) in &candidates {
        for s0 in items {
            if ident_re().is_match(s0.trim()) {
                issues.push(format!(
                    "n 数组内部标识串：{}（{}）",
                    truncate(s0.trim(), 60),
                    pid
                ));
            }
        }
    }
    // 4) 无人名
    for (pid, items) in &candidates {
        let has_human = items
            .iter()
            .filter(|x| {
                !x.contains('@') && !ident_re().is_match(x.trim()) && !x.contains("\"value\"")
            })
            .any(|x| x.chars().any(|c| c.is_ascii_alphabetic() || is_cjk(c)));
        if !has_human {
            issues.push(format!("此人 n 数组全部污染无法识别：{}", pid));
        }
    }
    let total_names: usize = candidates.iter().map(|(_, items)| items.len()).sum();
    PersonsAudit {
        issues,
        persons_n: persons.len(),
        total_names,
        enum_mode,
        email_hint,
    }
}

fn selftest() -> anyhow::Result<ExitCode> {
    let parse = |s: &str| parse_json(s).expect("夹具 JSON 应合法");
    let mut fails = 0usize;
    let mut check = |name: &str, cond: bool| {
        if cond {
            println!("  [PASS] {name}");
        } else {
            fails += 1;
            println!("  [FAIL] {name}");
        }
    };
    let clean = parse(r#"{"persons":[{"n":["Ada Lovelace"]}],"refs":{},"revs":[]}"#);
    check("正例无问题", audit_persons(&clean).issues.is_empty());
    let frag = parse(r#"{"persons":[{"n":["{\"value\": 1}"]}]}"#);
    check(
        "检出 JSON 残片",
        audit_persons(&frag)
            .issues
            .iter()
            .any(|x| x.contains("JSON 残片")),
    );
    let ident = parse(r#"{"persons":[{"n":["person_id_legacy:42"]}]}"#);
    let ia = audit_persons(&ident);
    check(
        "检出内部标识串",
        ia.issues.iter().any(|x| x.contains("内部标识串")),
    );
    check(
        "全污染判无人名",
        ia.issues.iter().any(|x| x.contains("全部污染")),
    );
    let empty = parse(r#"{"persons":[]}"#);
    check(
        "空 persons 报错",
        audit_persons(&empty)
            .issues
            .iter()
            .any(|x| x.contains("为空")),
    );
    let em = parse(r#"{"persons":[{"id":"p1","names":{"zh":["张三"],"en":["Zhang San"]}}]}"#);
    check("枚举形态正例", audit_persons(&em).issues.is_empty());
    let mail = parse(r#"{"persons":[{"n":["a@b.c","Ada"]}]}"#);
    check("邮箱只提示不判错", audit_persons(&mail).email_hint == 1);
    if fails == 0 {
        println!("[PASS] audit-data-integrity selftest 全过");
        Ok(ExitCode::from(0))
    } else {
        println!("[FAIL] audit-data-integrity selftest 失败 {fails} 项");
        Ok(ExitCode::from(1))
    }
}

pub fn run(root: &Path, args: &[String]) -> anyhow::Result<ExitCode> {
    if args.iter().any(|a| a == "--selftest") {
        return selftest();
    }
    let path: PathBuf = if !args.is_empty() && !args[0].starts_with('-') {
        PathBuf::from(&args[0])
    } else {
        root.join("05-卷册大纲").join("目录").join("index.html")
    };
    let html = match std::fs::read_to_string(&path) {
        Ok(h) => h,
        Err(e) => {
            eprintln!("无法读取 {}：{}", path.display(), e);
            return Ok(ExitCode::from(2));
        }
    };
    let mut issues: Vec<String> = Vec::new();
    let data = extract_data(&html, &mut issues);
    if let Some(data) = data {
        let pa = audit_persons(&data);
        issues.extend(pa.issues);
        if pa.email_hint > 0 {
            println!(
                "提示：n 数组含邮箱/账户形态条目 {} 个（committer 邮箱属有效身份史料，不判错、不删除）",
                pa.email_hint
            );
        }
        let dobj = as_obj(&data).cloned().unwrap_or_default();
        let refs_n = obj_get(&dobj, "refs")
            .and_then(as_obj)
            .map(|o| o.len())
            .unwrap_or(0);
        let revs_n = obj_get(&dobj, "revs")
            .and_then(as_arr)
            .map(|a| a.len())
            .unwrap_or(0);
        println!(
            "DATA 摘要：persons={}，n 数组总元素={}，形态={}，refs={}，revisions={}",
            pa.persons_n,
            pa.total_names,
            if pa.enum_mode {
                "枚举化"
            } else {
                "扁平同构"
            },
            refs_n,
            revs_n
        );
        // 5) persons／refs 段派生一致性（库可达时委派 dbtool export-catalog --check）
        let db = root.join("10-交叉索引").join("cross_indexes.duckdb");
        if db.is_file() {
            match std::env::current_exe() {
                Ok(exe) => match std::process::Command::new(exe)
                    .arg("export-catalog")
                    .arg("--check")
                    .current_dir(root)
                    .output()
                {
                    Ok(out) => {
                        let so = String::from_utf8_lossy(&out.stdout).trim().to_string();
                        if out.status.success() {
                            println!(
                                "{}",
                                if so.is_empty() {
                                    "派生一致性：persons／refs 段与库派生一致".to_string()
                                } else {
                                    so
                                }
                            );
                        } else {
                            let se = String::from_utf8_lossy(&out.stderr).trim().to_string();
                            let detail = if !so.is_empty() { so } else { se };
                            issues.push(format!("persons／refs 段与真值库派生不一致（跑 dbtool export-catalog 重派生后重装）：{}", detail));
                        }
                    }
                    Err(e) => println!(
                        "派生一致性：dbtool export-catalog 调起失败，降级跳过（{}）",
                        e
                    ),
                },
                Err(_) => println!("派生一致性：无法定位当前可执行文件，降级跳过"),
            }
        } else {
            println!("派生一致性：真值库不存在（CI 检出），降级跳过（本地强制）");
        }
    }
    println!("审计文件：{}", path.display());
    println!("DATA 数据完整性审计问题：{} 处", issues.len());
    for x in &issues {
        println!(" - {}", x);
    }
    Ok(ExitCode::from(if issues.is_empty() { 0 } else { 1 }))
}
