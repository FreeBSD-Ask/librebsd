//! `dbtool export-catalog` —— 目录页数据层派生器（替代 export_catalog_data.py）。
//!
//! `05-卷册大纲/目录/data/catalog.json` 两段为派生投影，本器为唯一写者：
//!   - persons：真值＝`10-交叉索引/cross_indexes.duckdb.person_bio_research` 全表；
//!   - refs：键集＝`outline.txt` 注文 `ref N` 显式引用集，著录残缺者查
//!     `references_fulltext.bibliography_entry` 修复；
//!   - revs／$schema：透传。
//!
//! 输出与 Python 版逐字节同构：顶层键序 $schema／version／persons／refs／revs，
//! 1 空格缩进，非 ASCII 原样（ensure_ascii=False）。`--check` 只比对 persons／refs
//! 两段（语义相等，0 差异 exit 0）。

use anyhow::Result;
use regex::Regex;
use serde::Serialize;
use serde_json::{Map, Value};
use std::fs;
use std::path::Path;
use std::process::ExitCode;

use crate::duck::{query_rows, quote_literal};

const CATALOG_REL: &str = "05-卷册大纲/目录/data/catalog.json";
const OUTLINE_REL: &str = "05-卷册大纲/目录/data/outline.txt";
const CROSS_REL: &str = "10-交叉索引/cross_indexes.duckdb";
const REF_FT_REL: &str = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb";

#[derive(Clone)]
struct Person {
    id: String,
    zh: Vec<String>,
    en: Vec<String>,
    role: String,
    priority: String,
    volume: String,
    alive: Option<bool>,
    birth: Option<String>,
    death: Option<String>,
    note: Option<String>,
    affiliations: Vec<String>,
}

pub fn run(root: &Path, check: bool) -> Result<ExitCode> {
    let catalog_path = root.join(CATALOG_REL);
    let old_text = fs::read_to_string(&catalog_path)?;
    let old: Value = serde_json::from_str(&old_text)?;

    let persons = derive_persons(root)?;
    let refs = derive_refs(root, &old)?;

    let new_persons_json = Value::Array(persons.iter().map(person_value).collect());
    let mut refs_map = Map::new();
    for (k, v) in &refs {
        refs_map.insert(k.clone(), Value::String(v.clone()));
    }
    let new_refs_json = Value::Object(refs_map);

    if check {
        let ok_p = old.get("persons") == Some(&new_persons_json);
        let ok_r = old.get("refs") == Some(&new_refs_json);
        if ok_p && ok_r {
            println!("catalog.json persons／refs 段与库派生一致（逐字节 JSON 相等）");
            return Ok(ExitCode::SUCCESS);
        }
        if !ok_p {
            println!(
                "persons 段漂移：盘上 {} vs 派生 {}",
                old.get("persons")
                    .and_then(|v| v.as_array())
                    .map(|a| a.len())
                    .unwrap_or(0),
                persons.len()
            );
        }
        if !ok_r {
            println!(
                "refs 段漂移：盘上 {} vs 派生 {}（跑 dbtool export-catalog 重派生）",
                old.get("refs")
                    .and_then(|v| v.as_object())
                    .map(|m| m.len())
                    .unwrap_or(0),
                refs.len()
            );
        }
        return Ok(ExitCode::from(1));
    }

    let version = chrono::Local::now()
        .date_naive()
        .format("%Y-%m-%d")
        .to_string();
    let schema = old
        .get("$schema")
        .and_then(|v| v.as_str())
        .unwrap_or("catalog.schema.json")
        .to_string();
    let revs = old.get("revs").cloned().unwrap_or(Value::Array(vec![]));

    let mut out = String::new();
    out.push_str("{\n");
    out.push_str(&format!(" \"$schema\": {},\n", json_str(&schema)));
    out.push_str(&format!(" \"version\": {},\n", json_str(&version)));
    out.push_str(" \"persons\": ");
    write_persons(&mut out, &persons);
    out.push_str(",\n \"refs\": ");
    write_refs(&mut out, &refs);
    out.push_str(",\n \"revs\": ");
    write_revs(&mut out, &revs);
    out.push_str("\n}\n");

    fs::write(&catalog_path, out)?;
    println!(
        "catalog.json 已派生：persons {} 行（真值=person_bio_research）；refs {} 行（引用集投影，真值全集=raw_source SRC-ref）",
        persons.len(),
        refs.len()
    );
    Ok(ExitCode::SUCCESS)
}

fn derive_persons(root: &Path) -> Result<Vec<Person>> {
    let db = root.join(CROSS_REL);
    let sql = "select person_id as pid, person_name as pname, coalesce(name_en,'') as en, \
        coalesce(name_zh,'') as zh, coalesce(aliases,'') as al, coalesce(role,'') as role, \
        coalesce(priority,'P2') as prio, vol_ch, alive_status as alive_st, \
        coalesce(affiliations,'') as affil from person_bio_research \
        order by lower(person_name), person_id";
    let rows = query_rows(&db, sql)?;
    let semicolon = Regex::new(r"[;；]")?;
    let ascii_head = Regex::new(r"^[\x00-\x7F]")?;
    let mut out = Vec::with_capacity(rows.len());
    for (i, row) in rows.iter().enumerate() {
        let en = row_str(row, "en");
        let zh = row_str(row, "zh");
        let al = row_str(row, "al");
        let role = row_str(row, "role");
        let prio = row_str(row, "prio");
        let vol = row.get("vol_ch").cloned().unwrap_or(Value::Null);
        let volume = match vol {
            Value::Null => String::new(),
            Value::String(s) => s,
            other => other.to_string(),
        };
        let alive_st = row_str(row, "alive_st");
        let affil = row_str(row, "affil");

        let mut zh_list: Vec<String> = semicolon
            .split(&zh)
            .map(|s| s.trim().to_string())
            .filter(|s| !s.is_empty())
            .collect();
        let mut en_list: Vec<String> = if en.trim().is_empty() {
            Vec::new()
        } else {
            vec![en.trim().to_string()]
        };
        if !al.trim().is_empty() {
            if let Ok(Value::Array(arr)) = serde_json::from_str::<Value>(&al) {
                for a in arr {
                    let raw = a.get("value").and_then(|v| v.as_str()).unwrap_or("");
                    if let Some(v) = clean_name(raw) {
                        if ascii_head.is_match(&v) {
                            en_list.push(v);
                        } else {
                            zh_list.push(v);
                        }
                    }
                }
            }
        }
        dedup(&mut zh_list);
        dedup(&mut en_list);
        let (alive, birth, death, note) = parse_alive(&alive_st);
        out.push(Person {
            id: format!("p-{:04}", i + 1),
            zh: zh_list,
            en: en_list,
            role,
            priority: prio,
            volume,
            alive,
            birth,
            death,
            note,
            affiliations: split_affil(&affil),
        });
    }
    Ok(out)
}

fn derive_refs(root: &Path, old: &Value) -> Result<Vec<(String, String)>> {
    let outline = fs::read_to_string(root.join(OUTLINE_REL))?;
    let re = Regex::new(r"\bref\s?(\d{1,5})")?;
    let mut ids: Vec<u32> = re
        .captures_iter(&outline)
        .filter_map(|c| c.get(1))
        .filter_map(|m| m.as_str().parse::<u32>().ok())
        .collect();
    ids.sort_unstable();
    ids.dedup();

    let old_refs = old
        .get("refs")
        .and_then(|v| v.as_object())
        .cloned()
        .unwrap_or_default();
    let ft_db = root.join(REF_FT_REL);
    let mut unfixed: Vec<String> = Vec::new();
    let mut out: Vec<(String, String)> = Vec::new();
    for i in ids {
        let s = i.to_string();
        let mut cur = old_refs
            .get(&s)
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        if broken_bib(&cur) {
            let sql = format!(
                "select bibliography_entry from \"references\" where id = {}",
                quote_literal(&s)
            );
            if let Ok(rows) = query_rows(&ft_db, &sql) {
                if let Some(row) = rows.first() {
                    let cand = row
                        .get("bibliography_entry")
                        .and_then(|v| v.as_str())
                        .unwrap_or("")
                        .trim()
                        .to_string();
                    if cand.chars().count() >= 25 {
                        cur = cand;
                    }
                }
            }
            if broken_bib(&cur) && !unfixed.contains(&s) {
                unfixed.push(s.clone());
            }
        }
        out.push((s, cur));
    }
    if !unfixed.is_empty() {
        println!(
            "refs 修复披露：{} 条仍残缺待核（ft 无完整著录）：{:?}",
            unfixed.len(),
            unfixed
        );
    }
    Ok(out)
}

fn parse_alive(val: &str) -> (Option<bool>, Option<String>, Option<String>, Option<String>) {
    let s = val.trim();
    if s.is_empty() {
        return (None, None, None, None);
    }
    if s.starts_with('{') {
        if let Ok(v) = serde_json::from_str::<Value>(s) {
            let st = v.get("status").and_then(|x| x.as_str()).unwrap_or("");
            let alive = if st.starts_with("在世") {
                Some(true)
            } else if st == "已故" {
                Some(false)
            } else {
                None
            };
            return (
                alive,
                non_empty(v.get("birth")),
                non_empty(v.get("death")),
                non_empty(v.get("note")),
            );
        }
    }
    let re = Regex::new(r"(?i)^(deceased|died)\((.+?)\)$").expect("alive regex");
    if let Some(c) = re.captures(s) {
        return (
            Some(false),
            None,
            c.get(2).map(|m| m.as_str().to_string()),
            None,
        );
    }
    (None, None, None, None)
}

fn non_empty(v: Option<&Value>) -> Option<String> {
    match v {
        Some(Value::String(s)) => {
            if s.is_empty() {
                None
            } else {
                Some(s.clone())
            }
        }
        Some(Value::Null) | None => None,
        Some(other) => {
            let s = other.to_string();
            if s.is_empty() { None } else { Some(s) }
        }
    }
}

fn split_affil(val: &str) -> Vec<String> {
    let s = val.trim();
    if s.is_empty() || s == "None" {
        return Vec::new();
    }
    if s.starts_with('[') {
        if let Ok(Value::Array(arr)) = serde_json::from_str::<Value>(s) {
            return arr
                .iter()
                .filter_map(|x| x.as_str().map(|t| t.trim().to_string()))
                .filter(|t| !t.is_empty() && t != "None")
                .collect();
        }
    }
    let re = Regex::new(r"[;；]").expect("affil regex");
    re.split(s)
        .map(|t| t.trim().to_string())
        .filter(|t| !t.is_empty() && t != "None")
        .collect()
}

fn clean_name(v: &str) -> Option<String> {
    let v = v.trim();
    if v.is_empty() || v.contains('@') || v.chars().count() <= 1 {
        return None;
    }
    let re = Regex::new(
        r"^(person_id_(legacy|new):|freebsd_account|openbsd_account|netbsd_account|dragonflybsd_account:)",
    )
    .expect("clean regex");
    if re.is_match(v) {
        return None;
    }
    Some(v.to_string())
}

fn broken_bib(s: &str) -> bool {
    let n = s.chars().count();
    if n < 25 {
        return true;
    }
    let re = Regex::new(r"\[[A-Z]{1,2}(/OL)?\]").expect("bib regex");
    !re.is_match(s) && n < 40
}

fn dedup(v: &mut Vec<String>) {
    let mut seen = std::collections::HashSet::new();
    v.retain(|x| seen.insert(x.clone()));
}

fn row_str(row: &Value, key: &str) -> String {
    row.get(key)
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string()
}

fn person_value(p: &Person) -> Value {
    let mut names = Map::new();
    names.insert(
        "zh".to_string(),
        Value::Array(p.zh.iter().map(|s| Value::String(s.clone())).collect()),
    );
    names.insert(
        "en".to_string(),
        Value::Array(p.en.iter().map(|s| Value::String(s.clone())).collect()),
    );
    let mut status = Map::new();
    status.insert("alive".to_string(), opt_bool(p.alive));
    status.insert("birth".to_string(), opt_str(&p.birth));
    status.insert("death".to_string(), opt_str(&p.death));
    status.insert("note".to_string(), opt_str(&p.note));
    let mut m = Map::new();
    m.insert("id".to_string(), Value::String(p.id.clone()));
    m.insert("names".to_string(), Value::Object(names));
    m.insert("role".to_string(), Value::String(p.role.clone()));
    m.insert("priority".to_string(), Value::String(p.priority.clone()));
    m.insert("volume".to_string(), Value::String(p.volume.clone()));
    m.insert("status".to_string(), Value::Object(status));
    m.insert(
        "affiliations".to_string(),
        Value::Array(
            p.affiliations
                .iter()
                .map(|s| Value::String(s.clone()))
                .collect(),
        ),
    );
    Value::Object(m)
}

fn opt_bool(v: Option<bool>) -> Value {
    match v {
        Some(b) => Value::Bool(b),
        None => Value::Null,
    }
}

fn opt_str(v: &Option<String>) -> Value {
    match v {
        Some(s) => Value::String(s.clone()),
        None => Value::Null,
    }
}

fn json_str(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

fn write_str_array(out: &mut String, arr: &[String], indent: &str) {
    if arr.is_empty() {
        out.push_str("[]");
        return;
    }
    out.push_str("[\n");
    for (i, s) in arr.iter().enumerate() {
        out.push_str(indent);
        out.push_str(" ");
        out.push_str(&json_str(s));
        if i + 1 < arr.len() {
            out.push(',');
        }
        out.push('\n');
    }
    out.push_str(indent);
    out.push(']');
}

fn write_persons(out: &mut String, persons: &[Person]) {
    if persons.is_empty() {
        out.push_str("[]");
        return;
    }
    out.push_str("[\n");
    for (i, p) in persons.iter().enumerate() {
        out.push_str("  {\n");
        out.push_str(&format!("   \"id\": {},\n", json_str(&p.id)));
        out.push_str("   \"names\": {\n");
        out.push_str("    \"zh\": ");
        write_str_array(out, &p.zh, "    ");
        out.push_str(",\n    \"en\": ");
        write_str_array(out, &p.en, "    ");
        out.push_str("\n   },\n");
        out.push_str(&format!("   \"role\": {},\n", json_str(&p.role)));
        out.push_str(&format!("   \"priority\": {},\n", json_str(&p.priority)));
        out.push_str(&format!("   \"volume\": {},\n", json_str(&p.volume)));
        out.push_str("   \"status\": {\n");
        out.push_str(&format!("    \"alive\": {},\n", json_bool(p.alive)));
        out.push_str(&format!("    \"birth\": {},\n", json_opt_str(&p.birth)));
        out.push_str(&format!("    \"death\": {},\n", json_opt_str(&p.death)));
        out.push_str(&format!("    \"note\": {}\n", json_opt_str(&p.note)));
        out.push_str("   },\n");
        out.push_str("   \"affiliations\": ");
        write_str_array(out, &p.affiliations, "   ");
        out.push_str("\n  }");
        if i + 1 < persons.len() {
            out.push(',');
        }
        out.push('\n');
    }
    out.push_str(" ]");
}

fn json_bool(v: Option<bool>) -> &'static str {
    match v {
        Some(true) => "true",
        Some(false) => "false",
        None => "null",
    }
}

fn json_opt_str(v: &Option<String>) -> String {
    match v {
        Some(s) => json_str(s),
        None => "null".to_string(),
    }
}

fn write_refs(out: &mut String, refs: &[(String, String)]) {
    if refs.is_empty() {
        out.push_str("{}");
        return;
    }
    out.push_str("{\n");
    for (i, (k, v)) in refs.iter().enumerate() {
        out.push_str(&format!("  {}: {}", json_str(k), json_str(v)));
        if i + 1 < refs.len() {
            out.push(',');
        }
        out.push('\n');
    }
    out.push_str(" }");
}

fn write_revs(out: &mut String, revs: &Value) {
    let mut buf = Vec::new();
    let fmt = serde_json::ser::PrettyFormatter::with_indent(b" ");
    let mut ser = serde_json::Serializer::with_formatter(&mut buf, fmt);
    if revs.serialize(&mut ser).is_err() {
        out.push_str("[]");
        return;
    }
    let text = String::from_utf8_lossy(&buf);
    let lines: Vec<&str> = text.lines().collect();
    if let Some(first) = lines.first() {
        out.push_str(first);
    }
    for line in &lines[1..] {
        out.push('\n');
        out.push(' ');
        out.push_str(line);
    }
}
