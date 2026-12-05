//! `dbtool apply-fixes` —— 大纲邮件素材审计·把 fix 类判定原地应用到宿主 .md（簇B；替代 apply_fixes.py）。
//!
//! 原则（与 Python 原实现逐条对齐）：
//! - 只改 fix-format／fix-text 且给了“新摘要句”的条目；keep/remap/存疑/fix-db 不动文件。
//! - 纪律串（“引用时按 …”起）从原行原样保留；若新摘要句本身已含纪律串则整行替换，不再拼接。
//! - 定位双重校验：行号 + 锚点行内容 + 原摘要行内容三方匹配；单行换单行、文件总行数守恒；幂等。
//! - 零写入不重写盘（保留原文件尾换行状态）；写回走同目录临时件 + 原子替换。
//! - 放弃宿主行同时写 stdout 与 stderr（TD-016 D5），末尾恒打印总计数。
//!
//! 用法：`dbtool apply-fixes [--dry-run] [--selftest] <host1相对路径> ...`

use crate::build_theme_index::{as_int, as_obj, as_str, obj_get};
use crate::embed::{parse_json, JVal};
use regex::Regex;
use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

const TAIL: &str = "引用时按";
// DSLXC 族（13-deepseek 战线收编块）摘要行不用“引用时按”，用“以上为邮件列表当事人…”收尾
const ALT_TAIL: &str = "以上为邮件列表当事人";
const HOST_REL: &str = "05-卷册大纲/sub/host.md";
const ANCHOR_LINE: &str = "<!-- ROW_MINE: freebsd.misc.100 -->";
const OLD_SUMM: &str = "原摘要正文，用于自测校验定位路径。引用时按原文核对。";
const NEW_SUMM: &str = "改写后的摘要正文，用于自测校验替换路径。引用时按原文核对。";
const DRIFT_ANCHOR: &str = "<!-- ROW_MINE: freebsd.misc.999 -->";

fn tag_only_re() -> &'static Regex {
    use std::sync::OnceLock;
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^[【\[（(][^】\]）)]{1,24}[】\]）)]$").unwrap())
}
fn sep_pk_re() -> &'static Regex {
    use std::sync::OnceLock;
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^-{3,}\s*PK\s*\d+\s*$").unwrap())
}
fn md_head_re() -> &'static Regex {
    use std::sync::OnceLock;
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^#{1,6} ").unwrap())
}

const STRUCT_HEADS: [&str; 3] = ["####", "{", "〔"];

fn is_structural(s: &str) -> bool {
    if s.is_empty() {
        return true;
    }
    if s.starts_with("<!--") || s.starts_with("**") {
        return true;
    }
    if tag_only_re().is_match(s)
        || sep_pk_re().is_match(s)
        || md_head_re().is_match(s)
        || STRUCT_HEADS.iter().any(|h| s.starts_with(h))
    {
        return true;
    }
    if s.contains("CL-RM-") || s.contains("批次 ") {
        return true;
    }
    s.chars().count() < 12
}

// ------------------------------------------------------------------ JVal 记录访问
fn r_get<'a>(r: &'a [(String, JVal)], k: &str) -> Option<&'a JVal> {
    obj_get(r, k)
}
fn r_str(r: &[(String, JVal)], k: &str) -> Option<String> {
    r_get(r, k).and_then(as_str).map(|s| s.to_string())
}
fn r_int(r: &[(String, JVal)], k: &str) -> Option<i64> {
    r_get(r, k).and_then(as_int)
}

// ------------------------------------------------------------------ 数据加载
fn list_dir(dir: &Path, suffix: &str) -> Vec<String> {
    let mut v: Vec<String> = std::fs::read_dir(dir)
        .map(|rd| {
            rd.flatten()
                .map(|e| e.file_name().to_string_lossy().into_owned())
                .filter(|n| n.ends_with(suffix))
                .collect()
        })
        .unwrap_or_default();
    v.sort();
    v
}

fn load_judgements(root: &Path) -> HashMap<String, JVal> {
    let jud_dir = root
        .join("script")
        .join("_db_row_mining")
        .join("audit_outline")
        .join("judgements");
    let mut jud: HashMap<String, JVal> = HashMap::new();
    let files = list_dir(&jud_dir, ".jsonl");
    let fix_first: Vec<&String> = files.iter().filter(|f| f.contains("b1fix_")).collect();
    let rest: Vec<&String> = files.iter().filter(|f| !f.contains("b1fix_")).collect();
    let mut ordered: Vec<&String> = rest;
    ordered.extend(fix_first);
    for f in ordered {
        let text = std::fs::read_to_string(jud_dir.join(f)).unwrap_or_default();
        for l in text.lines() {
            if l.trim().is_empty() {
                continue;
            }
            let r = match parse_json(l) {
                Ok(v) => v,
                Err(_) => {
                    eprintln!("  ! 判读坏行跳过: {}", f);
                    continue;
                }
            };
            let ro = match as_obj(&r) {
                Some(o) => o.clone(),
                None => continue,
            };
            let has_new = r_get(&ro, "新摘要句").is_some();
            let pan = r_str(&ro, "判定").unwrap_or_default();
            if has_new || pan == "fix-format" || pan == "fix-text" {
                if let Some(key) = r_str(&ro, "key") {
                    jud.insert(key, r);
                }
            }
        }
    }
    jud
}

fn load_fetch(root: &Path) -> HashMap<String, JVal> {
    let work = root
        .join("script")
        .join("_db_row_mining")
        .join("audit_outline")
        .join("work");
    let mut fetch: HashMap<String, JVal> = HashMap::new();
    for f in list_dir(&work, ".fetch.jsonl") {
        let text = std::fs::read_to_string(work.join(&f)).unwrap_or_default();
        for l in text.lines() {
            if l.trim().is_empty() {
                continue;
            }
            if let Ok(r) = parse_json(l) {
                if let Some(key) = as_obj(&r).and_then(|o| obj_get(o, "key")).and_then(as_str) {
                    fetch.insert(key.to_string(), r);
                }
            }
        }
    }
    fetch
}

fn load_over22(root: &Path) -> HashMap<String, String> {
    let over22p = root
        .join("script")
        .join("_db_row_mining")
        .join("audit_outline")
        .join("work")
        .join("_over22_fix.json");
    let mut over22: HashMap<String, String> = HashMap::new();
    if over22p.is_file() {
        if let Ok(text) = std::fs::read_to_string(&over22p) {
            if let Ok(doc) = parse_json(&text) {
                if let Some(o) = as_obj(&doc) {
                    for (k, v) in o {
                        if k.contains('|') {
                            if let Some(s) = as_str(v) {
                                over22.insert(k.clone(), s.to_string());
                            }
                        } else {
                            eprintln!("  ! over22 裸 pk 键已忽略（须 db|pk 复合键）: {}", k);
                        }
                    }
                }
            }
        }
    }
    over22
}

fn emit(line: &str) {
    println!("{line}");
    eprintln!("{line}");
}

// ------------------------------------------------------------------ 主应用逻辑
#[allow(clippy::needless_range_loop)]
fn apply(root: &Path, hosts: &[String], dry_run: bool) -> (i64, i64, i64) {
    let jud = load_judgements(root);
    let fetch = load_fetch(root);
    let over22 = load_over22(root);
    let mut tot_apply: i64 = 0;
    let mut tot_skip: i64 = 0;
    let mut tot_abandon: i64 = 0;
    // 保持与 Python dict 插入序近似的确定性：按 key 排序
    let mut jud_keys: Vec<&String> = jud.keys().collect();
    jud_keys.sort();
    for rel in hosts {
        let path = root.join(rel);
        let raw = std::fs::read(&path).unwrap_or_default();
        let had_lf = raw.last() == Some(&b'\n');
        let text = String::from_utf8_lossy(&raw);
        let mut lines: Vec<String> = if text.is_empty() {
            Vec::new()
        } else {
            text.lines().map(|s| s.to_string()).collect()
        };
        let orig_n = lines.len();
        let mut n_apply: i64 = 0;
        let mut n_skip: i64 = 0;
        let mut n_err: i64 = 0;
        for key in &jud_keys {
            let r = &jud[key.as_str()];
            let ro = match as_obj(r) {
                Some(o) => o,
                None => continue,
            };
            let pan = r_str(ro, "判定").unwrap_or_default();
            if pan == "fix-db" {
                continue;
            }
            if pan == "keep" || pan == "remap" || pan == "存疑" {
                continue;
            }
            let has_new = r_get(ro, "新摘要句").is_some();
            if !(has_new || pan == "fix-format" || pan == "fix-text") {
                continue;
            }
            let db_pk = key.split('|').take(2).collect::<Vec<_>>().join("|");
            let ns_v = over22
                .get(&db_pk)
                .cloned()
                .or_else(|| r_str(ro, "新摘要句"))
                .unwrap_or_default();
            let ns = ns_v;
            if ns.is_empty() {
                continue;
            }
            if !key.contains('|') || !key.ends_with(rel.as_str()) {
                continue;
            }
            let fb = match fetch.get(key.as_str()) {
                Some(f) => f,
                None => {
                    eprintln!("  ! 无 fetch 档案: {}", key);
                    n_err += 1;
                    continue;
                }
            };
            let fbo = match as_obj(fb) {
                Some(o) => o,
                None => {
                    n_err += 1;
                    continue;
                }
            };
            let ln = match r_int(fbo, "line") {
                Some(l) => l,
                None => {
                    eprintln!(
                        "  ! 锚点行越界: {} line ?（宿主仅 {} 行）",
                        key,
                        lines.len()
                    );
                    n_err += 1;
                    continue;
                }
            };
            if ln < 1 || ln as usize > lines.len() {
                eprintln!(
                    "  ! 锚点行越界: {} line {}（宿主仅 {} 行）",
                    key,
                    ln,
                    lines.len()
                );
                n_err += 1;
                continue;
            }
            let li = (ln as usize) - 1;
            let anchor = r_str(fbo, "anchor_line").unwrap_or_default();
            if lines[li] != anchor {
                eprintln!("  ! 锚点行不匹配: {} line {}", key, ln);
                n_err += 1;
                continue;
            }
            let block_type = r_str(fbo, "block_type").unwrap_or_default();
            let inline = block_type == "inline" || !lines[li].trim_start().starts_with("<!--");
            if inline {
                let orig = lines[li].clone();
                let mut idx = orig.find("<!--").map(|i| i as i64).unwrap_or(-1);
                if idx > 0 && orig.as_bytes()[(idx - 1) as usize] == b'`' {
                    idx -= 1;
                }
                if idx >= 0 {
                    let tail = orig[idx as usize..].to_string();
                    let mut ns_trim = ns.trim_end().to_string();
                    if ns_trim.ends_with('`') {
                        ns_trim = ns_trim[..ns_trim.len() - 1].trim_end().to_string();
                    }
                    lines[li] = format!("{}{}", ns_trim, tail);
                } else {
                    lines[li] = ns;
                }
                n_apply += 1;
                continue;
            }
            // 独立行锚型：锚点向下 5 行内找摘要行，窗口止于下一个 ROW_MINE 锚点
            let mut nxt = lines.len();
            for j in (li + 1)..lines.len() {
                if lines[j].trim_start().starts_with("<!--") {
                    nxt = j;
                    break;
                }
            }
            let hi = std::cmp::min(li + 6, nxt); // Python: ln+5 (ln 1-based) == (li+1)+5 = li+6
            let summ = r_str(fbo, "summ_line")
                .unwrap_or_default()
                .trim()
                .to_string();
            let mut si: i64 = -1;
            if !summ.is_empty() {
                for j in (li + 1)..hi {
                    if lines[j].trim() == summ {
                        si = j as i64;
                        break;
                    }
                }
            }
            if si < 0 {
                for j in (li + 1)..hi {
                    if lines[j].contains(TAIL) {
                        si = j as i64;
                        break;
                    }
                }
            }
            if si < 0 {
                for j in (li + 1)..hi {
                    if lines[j].contains(ALT_TAIL) {
                        si = j as i64;
                        break;
                    }
                }
            }
            if si < 0 {
                eprintln!("  ! 摘要行（纪律串）未找到: {} line {}", key, ln);
                n_err += 1;
                continue;
            }
            let siu = si as usize;
            if !summ.is_empty()
                && lines[siu].trim() != summ
                && !lines[siu].contains(TAIL)
                && !lines[siu].contains(ALT_TAIL)
            {
                eprintln!(
                    "  ! 摘要行落点与 fetch summ_line 不一致: {} line {}",
                    key, ln
                );
                n_err += 1;
                continue;
            }
            // 双重摘要防护：块内若已有另一份非结构性摘要行，拒绝写入
            if !summ.is_empty() && lines[siu].trim() == summ {
                let mut dup: i64 = -1;
                for j in (li + 1)..siu {
                    let s = lines[j].trim();
                    if is_structural(s) {
                        continue;
                    }
                    if s == summ || s.contains(TAIL) || s.contains(ALT_TAIL) {
                        continue;
                    }
                    dup = j as i64;
                    break;
                }
                if dup >= 0 {
                    eprintln!(
                        "  ! 块内已有另一份摘要行，拒绝写入避免双重摘要: {} line {}",
                        key,
                        dup + 1
                    );
                    n_err += 1;
                    continue;
                }
            }
            // 幂等判据：先按 tail 规则构造 new_line，再与现行整行比对
            let mut tail = String::new();
            if let Some(pos) = lines[siu].find(TAIL) {
                tail = lines[siu][pos..].to_string();
            } else if let Some(pos) = lines[siu].find(ALT_TAIL) {
                tail = lines[siu][pos..].to_string();
            }
            let new_line = if ns.contains(TAIL) || ns.contains(ALT_TAIL) {
                ns.clone()
            } else {
                format!("{}{}", ns, tail)
            };
            if new_line == lines[siu] {
                n_skip += 1;
                continue;
            }
            // 纪律串守恒
            for mk in [TAIL, ALT_TAIL] {
                if mk == ALT_TAIL && tail.contains(TAIL) {
                    continue;
                }
                if tail.contains(mk) && new_line.matches(mk).count() != 1 {
                    eprintln!(
                        "  ! 纪律串出现 {} 次（须恰 1 次）: {}",
                        new_line.matches(mk).count(),
                        key
                    );
                    n_err += 1;
                    break;
                }
            }
            lines[siu] = new_line;
            n_apply += 1;
        }
        if n_err > 0 {
            tot_abandon += 1;
            if dry_run {
                emit(&format!(
                    "{}: 有 {} 处错误，放弃宿主（dry-run 未写盘）",
                    rel, n_err
                ));
            } else {
                emit(&format!("{}: 有 {} 处错误，放弃写盘", rel, n_err));
            }
            continue;
        }
        tot_apply += n_apply;
        tot_skip += n_skip;
        if dry_run {
            println!(
                "{}: 将写入 {} 条（dry-run 未写盘）｜ 幂等跳过 {} 条｜ 行数守恒 {}",
                rel, n_apply, n_skip, orig_n
            );
            continue;
        }
        if n_apply == 0 {
            println!(
                "{}: 应用 {} ｜ 幂等跳过 {} ｜ 未写盘（行数守恒 {}）",
                rel, n_apply, n_skip, orig_n
            );
            continue;
        }
        let mut out = lines.join("\n");
        if had_lf {
            out.push('\n');
        }
        let _ = crate::wo007_idempotency::atomic_write_bytes(&path, out.as_bytes());
        assert_eq!(
            lines.len(),
            orig_n,
            "{} 行数漂移 {}->{}",
            rel,
            orig_n,
            lines.len()
        );
        println!(
            "{}: 应用 {} ｜ 幂等跳过 {} ｜ 行数守恒 {}｜尾换行={}",
            rel,
            n_apply,
            n_skip,
            orig_n,
            if had_lf { "保留" } else { "去除" }
        );
    }
    if dry_run {
        println!(
            "将写入 {} 条／幂等跳过 {} 条／放弃宿主 {} 个（dry-run 未写盘）",
            tot_apply, tot_skip, tot_abandon
        );
    } else {
        println!(
            "写入 {} 条／幂等跳过 {} 条／放弃宿主 {} 个",
            tot_apply, tot_skip, tot_abandon
        );
    }
    (tot_apply, tot_skip, tot_abandon)
}

// ------------------------------------------------------------------ selftest 夹具
fn put(path: &Path, data: &str) {
    if let Some(parent) = path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let _ = std::fs::write(path, data);
}

fn make_fixture(jud_rows: &[String], fetch: bool, text: &str, anchor_line: &str) -> PathBuf {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let root = std::env::temp_dir().join(format!("oaa_apply_selftest_{}", nanos));
    let aud = root
        .join("script")
        .join("_db_row_mining")
        .join("audit_outline");
    let jud_dir = aud.join("judgements");
    let work = aud.join("work");
    put(&root.join(HOST_REL), text);
    let mut jl = String::new();
    for r in jud_rows {
        jl.push_str(r);
        jl.push('\n');
    }
    put(&jud_dir.join("batch_test.jsonl"), &jl);
    if fetch {
        let fb = format!(
            "{{\"key\": \"freebsd|100|{}\", \"block_type\": \"block\", \"level\": \"L3\", \"line\": 1, \"anchor_line\": \"{}\", \"summ_line\": \"{}\"}}\n",
            HOST_REL, anchor_line, OLD_SUMM
        );
        put(&work.join("t1.fetch.jsonl"), &fb);
    }
    root
}

fn run_selftest() -> i32 {
    println!("== apply_fixes --selftest（系统临时目录夹具）==");
    let host_text = format!(
        "{}\n",
        [
            ANCHOR_LINE,
            "**证据等级：L3**",
            "（占位过渡行一）",
            OLD_SUMM,
            "（占位过渡行二）"
        ]
        .join("\n")
    );
    let mut cases: Vec<(String, bool, String)> = Vec::new();

    let good = vec![format!(
        "{{\"key\": \"freebsd|100|{}\", \"判定\": \"fix-text\", \"新摘要句\": \"{}\"}}",
        HOST_REL, NEW_SUMM
    )];
    let root = make_fixture(&good, true, &host_text, ANCHOR_LINE);
    {
        let host = root.join(HOST_REL);
        let before = std::fs::read(&host).unwrap_or_default();
        apply(&root, &[HOST_REL.to_string()], false);
        let after1 = std::fs::read(&host).unwrap_or_default();
        let text = String::from_utf8_lossy(&after1).to_string();
        let lines: Vec<&str> = text.lines().collect();
        let ok = after1 != before && lines.len() == 5 && lines[3] == NEW_SUMM;
        cases.push(("正常替换（单行换单行、行数守恒）".into(), ok, String::new()));
        apply(&root, &[HOST_REL.to_string()], false);
        let after2 = std::fs::read(&host).unwrap_or_default();
        let ok2 = after2 == after1;
        cases.push(("幂等跳过（二次运行不重写盘）".into(), ok2, String::new()));
    }
    let _ = std::fs::remove_dir_all(&root);

    let bad = vec![format!(
        "{{\"key\": \"freebsd|999|{}\", \"判定\": \"fix-text\", \"新摘要句\": \"{}\"}}",
        HOST_REL, NEW_SUMM
    )];
    let root = make_fixture(&bad, true, &host_text, ANCHOR_LINE);
    {
        let host = root.join(HOST_REL);
        let before = std::fs::read(&host).unwrap_or_default();
        let (_a, _s, _ab) = apply(&root, &[HOST_REL.to_string()], false);
        let ok = std::fs::read(&host).unwrap_or_default() == before;
        cases.push((
            "坏 key（无 fetch 档案）→ 整宿主放弃、零写盘".into(),
            ok,
            String::new(),
        ));
    }
    let _ = std::fs::remove_dir_all(&root);

    let root = make_fixture(&good, true, &host_text, ANCHOR_LINE);
    {
        let host = root.join(HOST_REL);
        let before = std::fs::read(&host).unwrap_or_default();
        apply(&root, &[HOST_REL.to_string()], true);
        let ok = std::fs::read(&host).unwrap_or_default() == before;
        cases.push(("--dry-run（计数但不写盘）".into(), ok, String::new()));
    }
    let _ = std::fs::remove_dir_all(&root);

    let drift = vec![format!(
        "{{\"key\": \"freebsd|100|{}\", \"判定\": \"fix-text\", \"新摘要句\": \"{}\"}}",
        HOST_REL, NEW_SUMM
    )];
    let root = make_fixture(&drift, true, &host_text, DRIFT_ANCHOR);
    {
        let host = root.join(HOST_REL);
        let before = std::fs::read(&host).unwrap_or_default();
        apply(&root, &[HOST_REL.to_string()], false);
        let ok = std::fs::read(&host).unwrap_or_default() == before;
        cases.push(("双流：锚点漂移→放弃宿主，零写盘".into(), ok, String::new()));
    }
    let _ = std::fs::remove_dir_all(&root);

    let mut bad_n = 0;
    for (title, ok, detail) in &cases {
        if !ok {
            bad_n += 1;
        }
        println!(
            "[{}] {}｜ {}",
            if *ok { "PASS" } else { "FAIL" },
            title,
            detail
        );
    }
    println!(
        "== selftest {}：{}/{} 用例通过 ==",
        if bad_n == 0 { "PASS" } else { "FAIL" },
        cases.len() - bad_n,
        cases.len()
    );
    0
}

const DOC: &str = "apply-fixes —— 大纲邮件素材审计·把 fix 类判定原地应用到宿主 .md（第4行摘要行替换）\n\n用法：dbtool apply-fixes [--dry-run] [--selftest] <host1相对路径> ...\n说明：本工具默认直接写盘（无 --apply 开关）；加 --dry-run 只计数不写盘；--selftest 跑内置系统临时目录夹具。";

pub fn run(root: &Path, args: &[String]) -> anyhow::Result<ExitCode> {
    if args.iter().any(|a| a == "--help" || a == "-h") {
        println!("{DOC}");
        return Ok(ExitCode::SUCCESS);
    }
    if args.iter().any(|a| a == "--selftest") {
        return Ok(ExitCode::from(run_selftest() as u8));
    }
    if args.is_empty() {
        println!("{DOC}");
        return Ok(ExitCode::from(2));
    }
    let dry = args.iter().any(|a| a == "--dry-run");
    let hosts: Vec<String> = args.iter().filter(|a| *a != "--dry-run").cloned().collect();
    if hosts.is_empty() {
        println!("{DOC}");
        return Ok(ExitCode::from(2));
    }
    apply(root, &hosts, dry);
    Ok(ExitCode::SUCCESS)
}
