//! 判定 JSONL 批量登记进 processed.jsonl（幂等，同 key 覆盖；替代 `oaa_register.py`）。
//!
//! 每行判读格式：`{"key":..., "判定": keep|fix-format|fix-text|remap|fix-db|存疑, ...}`。
//! `--ledger` 只接受 `audit_outline`/ 内的相对文件名；绝对路径、带盘符、含 `..` 或解析后
//! 越界者一律拒绝（打印原因并 exit 2，零写入）。内容未变（除“时间”外逐字段相同）时
//! 沿用旧行原文，不刷新时间；写盘为同目录临时件→原子替换（UTF-8 无 BOM、LF）。

use anyhow::Result;
use serde_json::Value;
use std::collections::BTreeMap;
use std::fs;
use std::io::Write;
use std::path::{Component, Path, PathBuf};
use std::process::ExitCode;

use crate::cli_io::nl;

thread_local! {
    static CAPTURE: std::cell::RefCell<Option<String>> = const { std::cell::RefCell::new(None) };
}

macro_rules! say {
    ($($t:tt)*) => {{
        let line = format!("{}{}", format!($($t)*), nl());
        CAPTURE.with(|c| {
            let mut c = c.borrow_mut();
            match &mut *c {
                Some(buf) => buf.push_str(&line),
                None => {
                    print!("{line}");
                    use std::io::Write as _;
                    let _ = std::io::stdout().flush();
                }
            }
        });
    }};
}

fn cap_begin() {
    CAPTURE.with(|c| *c.borrow_mut() = Some(String::new()));
}

fn cap_end() -> String {
    CAPTURE.with(|c| c.borrow_mut().take().unwrap_or_default())
}

macro_rules! esay {
    ($($t:tt)*) => {{
        eprint!("{}{}", format!($($t)*), nl());
        use std::io::Write as _;
        let _ = std::io::stderr().flush();
    }};
}

// ── 保序 JSON 行 ───────────────────────────────────────────────────────

#[derive(Clone)]
struct JLine {
    vals: Vec<(String, Value)>,
}

impl JLine {
    fn get(&self, k: &str) -> Option<&Value> {
        self.vals.iter().find(|(n, _)| n == k).map(|(_, v)| v)
    }
    fn set(&mut self, k: &str, v: Value) {
        if let Some(e) = self.vals.iter_mut().find(|(n, _)| n == k) {
            e.1 = v;
        } else {
            self.vals.push((k.to_string(), v));
        }
    }
    fn setdefault(&mut self, k: &str, v: Value) {
        if self.get(k).is_none() {
            self.vals.push((k.to_string(), v));
        }
    }
    fn as_map_except(&self, skip: &str) -> BTreeMap<String, Value> {
        self.vals
            .iter()
            .filter(|(k, _)| k != skip)
            .map(|(k, v)| (k.clone(), v.clone()))
            .collect()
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
                let h: String = (0..4).filter_map(|_| it.next()).collect();
                if let Ok(n) = u32::from_str_radix(&h, 16) {
                    out.push(char::from_u32(n).unwrap_or('\u{fffd}'));
                }
            }
            Some(o) => out.push(o),
            None => {}
        }
    }
    out
}

fn top_level_keys(line: &str) -> Vec<String> {
    let b: Vec<char> = line.chars().collect();
    let mut depth = 0i32;
    let mut i = 0usize;
    let mut out = Vec::new();
    let mut expect = false;
    while i < b.len() {
        match b[i] {
            '{' => {
                depth = depth.saturating_add(1);
                if depth == 1 {
                    expect = true;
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
                if depth == 1 && expect {
                    let raw: String = b[i.saturating_add(1)..j].iter().collect();
                    out.push(json_unescape(&raw));
                    expect = false;
                }
                i = j.saturating_add(1);
            }
            ',' => {
                if depth == 1 {
                    expect = true;
                }
                i = i.saturating_add(1);
            }
            _ => i = i.saturating_add(1),
        }
    }
    out
}

fn parse_line(line: &str) -> Option<JLine> {
    let v: Value = serde_json::from_str(line).ok()?;
    let obj = v.as_object()?;
    let order = top_level_keys(line);
    let mut vals: Vec<(String, Value)> = Vec::new();
    for k in &order {
        if let Some(x) = obj.get(k) {
            vals.push((k.clone(), x.clone()));
        }
    }
    for (k, x) in obj {
        if !order.iter().any(|o| o == k) {
            vals.push((k.clone(), x.clone()));
        }
    }
    Some(JLine { vals })
}

/// Python `json.dumps(..., ensure_ascii=False)` 默认分隔符口径。
fn dump_line(l: &JLine) -> String {
    let body: Vec<String> = l
        .vals
        .iter()
        .map(|(k, v)| {
            format!(
                "{}: {}",
                serde_json::to_string(k).unwrap_or_default(),
                serde_json::to_string(v).unwrap_or_default()
            )
        })
        .collect();
    format!("{{{}}}", body.join(", "))
}

fn val_str(v: &Value) -> String {
    match v {
        Value::String(s) => s.clone(),
        Value::Null => String::new(),
        other => other.to_string(),
    }
}

// ── 原子写 ────────────────────────────────────────────────────────────

fn atomic_write(proc_path: &Path, by_key: &BTreeMap<String, String>) -> std::io::Result<()> {
    let d = proc_path.parent().unwrap_or(Path::new("."));
    fs::create_dir_all(d)?;
    let stamp = format!(
        "{}_{}",
        std::process::id(),
        chrono::Local::now().timestamp_nanos_opt().unwrap_or(0)
    );
    let tmp = d.join(format!(".processed.{stamp}.tmp"));
    let body = by_key.values().cloned().collect::<Vec<_>>().join("\n") + "\n";
    let res = (|| -> std::io::Result<()> {
        let mut f = fs::File::create(&tmp)?;
        f.write_all(body.as_bytes())?;
        f.flush()?;
        f.sync_all()?;
        drop(f);
        fs::rename(&tmp, proc_path)
    })();
    if res.is_err() {
        let _ = fs::remove_file(&tmp);
    }
    res
}

// ── 台账路径解析 ──────────────────────────────────────────────────────

fn realpath(p: &Path) -> PathBuf {
    if let Ok(c) = fs::canonicalize(p) {
        let t = c.to_string_lossy().to_string();
        let stripped = t.strip_prefix(r"\\?\").unwrap_or(&t).to_string();
        return PathBuf::from(stripped);
    }
    {
        {
            let mut out = PathBuf::new();
            for c in p.components() {
                match c {
                    Component::CurDir => {}
                    Component::ParentDir => {
                        out.pop();
                    }
                    other => out.push(other.as_os_str()),
                }
            }
            out
        }
    }
}

fn normcase(p: &Path) -> String {
    let s = p.to_string_lossy().to_string();
    if cfg!(windows) { s.to_lowercase() } else { s }
}

fn resolve_ledger(repo: &Path, ledger: Option<&str>) -> std::result::Result<PathBuf, String> {
    let aud = realpath(&repo.join("script/_db_row_mining/audit_outline"));
    let name = ledger.unwrap_or("processed.jsonl");
    if name.trim().is_empty() {
        return Err("--ledger 为空，拒绝登记".into());
    }
    let np = Path::new(name);
    let has_drive = name.len() >= 2 && name.as_bytes()[1] == b':';
    if np.is_absolute() || has_drive {
        return Err(format!("--ledger 拒绝绝对路径／带盘符路径：{name}"));
    }
    if name.replace('\\', "/").split('/').any(|x| x == "..") {
        return Err(format!("--ledger 拒绝含 .. 的路径：{name}"));
    }
    let target = realpath(&aud.join(name));
    let na = normcase(&aud);
    let nt = normcase(&target);
    let inside = nt == na || nt.starts_with(&(na.clone() + std::path::MAIN_SEPARATOR_STR));
    if !inside || nt == na {
        return Err(format!("--ledger 解析后不在 audit_outline/ 内：{name}"));
    }
    Ok(target)
}

// ── 主流程 ────────────────────────────────────────────────────────────

thread_local! {
    static FAKE_CLOCK: std::cell::RefCell<Option<u32>> = const { std::cell::RefCell::new(None) };
}

fn now_iso() -> String {
    let fake = FAKE_CLOCK.with(|c| {
        let mut b = c.borrow_mut();
        match b.as_mut() {
            Some(n) => {
                *n = (*n).saturating_add(1);
                Some(*n)
            }
            None => None,
        }
    });
    if let Some(n) = fake {
        return format!("2026-10-22T00:00:{n:02}");
    }
    chrono::Local::now()
        .naive_local()
        .format("%Y-%m-%dT%H:%M:%S")
        .to_string()
}

fn same_except_time(old_line: &str, new: &JLine) -> bool {
    let Some(old) = parse_line(old_line) else {
        return false;
    };
    old.as_map_except("时间") == new.as_map_except("时间")
}

const JUDGEMENTS: [&str; 6] = ["keep", "fix-format", "fix-text", "remap", "fix-db", "存疑"];

/// → (`n_in`, `n_new`, `n_upd)；Err` 为可见错误（调用方 exit 2 或 1）。
fn register(
    repo: &Path,
    paths: &[String],
    ledger: Option<&str>,
    dry_run: bool,
) -> std::result::Result<(usize, usize, usize), (String, i32)> {
    let proc_path = resolve_ledger(repo, ledger).map_err(|m| (m, 2))?;
    if !dry_run && let Some(d) = proc_path.parent() {
        let _ = fs::create_dir_all(d);
    }
    let mut lines: Vec<String> = Vec::new();
    if proc_path.exists() {
        lines = fs::read_to_string(&proc_path)
            .unwrap_or_default()
            .lines()
            .filter(|l| !l.trim().is_empty())
            .map(ToString::to_string)
            .collect();
    }
    let mut by_key: BTreeMap<String, String> = BTreeMap::new();
    for l in &lines {
        if let Some(r) = parse_line(l)
            && let Some(k) = r.get("key").and_then(|v| v.as_str())
        {
            by_key.insert(k.to_string(), l.clone());
        }
    }
    let orig_keys: std::collections::HashSet<String> = by_key.keys().cloned().collect();
    let mut touched: std::collections::HashSet<String> = std::collections::HashSet::new();
    let mut n_in = 0usize;
    for p in paths {
        let text = fs::read_to_string(p).map_err(|e| (format!("读文件失败 {p}：{e}"), 2))?;
        for raw in text.split('\n') {
            let l = raw.trim();
            if l.is_empty() {
                continue;
            }
            let mut r = match parse_line(l) {
                Some(x) => x,
                None => {
                    return Err((format!("非法 JSON 行：{l}"), 1));
                }
            };
            let key = r
                .get("key")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string();
            let jd = match r.get("判定").map(val_str) {
                Some(x) if !x.is_empty() => x,
                _ => {
                    if r.get("新摘要句").is_some() {
                        "fix-text".to_string()
                    } else {
                        String::new()
                    }
                }
            };
            if !JUDGEMENTS.contains(&jd.as_str()) {
                return Err((format!("非法判定 {key}"), 1));
            }
            r.set("判定", Value::from(jd));
            let batch = Path::new(p)
                .file_name()
                .and_then(|n| n.to_str())
                .map_or_default(|n| n.rsplit_once('.').map_or(n, |x| x.0).to_string());
            r.setdefault("批次", Value::from(batch));
            match by_key.get(&key) {
                Some(old) if same_except_time(old, &r) => {
                    by_key.insert(key.clone(), old.clone());
                }
                _ => {
                    r.setdefault("时间", Value::from(now_iso()));
                    by_key.insert(key.clone(), dump_line(&r));
                }
            }
            touched.insert(key);
            n_in = n_in.saturating_add(1);
        }
    }
    let n_new = touched.difference(&orig_keys).count();
    let n_upd = touched.intersection(&orig_keys).count();
    if dry_run {
        say!(
            "dry-run ｜ 将新增 {n_new} ｜ 将覆盖 {n_upd} ｜ processed 总量 {}（未写盘）",
            by_key.len()
        );
        return Ok((n_in, n_new, n_upd));
    }
    atomic_write(&proc_path, &by_key).map_err(|e| (format!("写盘失败：{e}"), 2))?;
    say!(
        "登记 {n_in} 条 ｜ processed 总量 {} ｜ → {}",
        by_key.len(),
        proc_path.strip_prefix(repo).map_or_else(
            |_| proc_path.to_string_lossy().to_string(),
            |r| r.to_string_lossy().to_string()
        )
    );
    Ok((n_in, n_new, n_upd))
}

// ── 自检（临时目录夹具）────────────────────────────────────────────────

fn put(path: &Path, data: &str) {
    if let Some(d) = path.parent() {
        let _ = fs::create_dir_all(d);
    }
    let _ = fs::write(path, data.as_bytes());
}

fn mkroot() -> (PathBuf, PathBuf) {
    let root = std::env::temp_dir().join(format!(
        "oaa_register_selftest_{}_{}",
        std::process::id(),
        chrono::Local::now().timestamp_nanos_opt().unwrap_or(0)
    ));
    let aud = root.join("script/_db_row_mining/audit_outline");
    let _ = fs::create_dir_all(&aud);
    put(
        &aud.join("processed.jsonl"),
        &(serde_json::json!({"key":"a|1|h.md","判定":"keep"}).to_string() + "\n"),
    );
    (root, aud)
}

fn ledger_bytes(aud: &Path) -> Vec<u8> {
    fs::read(aud.join("processed.jsonl")).unwrap_or_default()
}

fn batch(root: &Path, name: &str, rows: &str) -> PathBuf {
    let p = root.join(name);
    put(&p, rows);
    p
}

fn batch_json(root: &Path, name: &str, rows: &[Value]) -> PathBuf {
    let body: String = rows
        .iter()
        .map(|r| serde_json::to_string(r).unwrap_or_default() + "\n")
        .collect();
    batch(root, name, &body)
}

fn cmd_selftest() -> i32 {
    say!("== oaa_register --selftest（系统临时目录夹具）==");
    let mut cases: Vec<(String, bool, String)> = Vec::new();
    let (root, aud) = mkroot();
    let b1 = batch_json(
        &root,
        "in1.jsonl",
        &[
            serde_json::json!({"key":"a|1|h.md","判定":"fix-text","新摘要句":"改写稿"}),
            serde_json::json!({"key":"a|1|h.md","判定":"keep"}),
            serde_json::json!({"key":"b|2|h.md","判定":"keep"}),
        ],
    );
    cap_begin();
    let _s1 = register(&root, &[b1.to_string_lossy().to_string()], None, false);
    let out1 = cap_end();
    let raw1 = ledger_bytes(&aud);
    let mut keys1: Vec<String> = String::from_utf8_lossy(&raw1)
        .lines()
        .filter_map(|x| serde_json::from_str::<Value>(x).ok())
        .filter_map(|v| {
            v.get("key")
                .and_then(|k| k.as_str())
                .map(ToString::to_string)
        })
        .collect();
    keys1.sort();
    let leftovers: Vec<String> = fs::read_dir(&aud).map_or_default(|rd| {
        rd.filter_map(std::result::Result::ok)
            .map(|e| e.file_name().to_string_lossy().to_string())
            .filter(|n| n.ends_with(".tmp"))
            .collect()
    });
    let ok1 = keys1 == vec!["a|1|h.md".to_string(), "b|2|h.md".to_string()]
        && leftovers.is_empty()
        && !raw1.starts_with(&[0xef, 0xbb, 0xbf])
        && !raw1.windows(2).any(|w| w == b"\r\n")
        && out1.contains("登记 3 条")
        && out1.contains("processed 总量 2");
    cases.push((
        "key 去重＋行数守恒＋原子写无残留".into(),
        ok1,
        out1.lines().last().unwrap_or("").to_string(),
    ));

    cap_begin();
    let _s2 = register(&root, &[b1.to_string_lossy().to_string()], None, false);
    let out2 = cap_end();
    let ok2 = ledger_bytes(&aud) == raw1 && out2.contains("processed 总量 2");
    cases.push((
        "重跑幂等（台账不增长）".into(),
        ok2,
        out2.lines().last().unwrap_or("").to_string(),
    ));

    let b2 = batch_json(
        &root,
        "in2.jsonl",
        &[
            serde_json::json!({"key":"c|3|h.md","判定":"keep"}),
            serde_json::json!({"key":"a|1|h.md","判定":"keep"}),
        ],
    );
    let before = ledger_bytes(&aud);
    cap_begin();
    let stat3 =
        register(&root, &[b2.to_string_lossy().to_string()], None, true).unwrap_or((0, 0, 0));
    let out3 = cap_end();
    let ok3 = (stat3.1, stat3.2) == (1, 1)
        && ledger_bytes(&aud) == before
        && out3.contains("将新增 1")
        && out3.contains("将覆盖 1");
    cases.push((
        "--dry-run（只统计不写 ledger）".into(),
        ok3,
        out3.lines().last().unwrap_or("").to_string(),
    ));

    let bbad = batch(&root, "bad.jsonl", "{坏行非 JSON\n");
    let before = ledger_bytes(&aud);
    let raised = register(&root, &[bbad.to_string_lossy().to_string()], None, false).is_err();
    let ok4 = raised && ledger_bytes(&aud) == before;
    cases.push((
        "坏行拒绝（非法 JSON，台账字节不变）".into(),
        ok4,
        "抛出 JSONDecodeError，台账未改动".into(),
    ));

    let bjudge = batch_json(
        &root,
        "badjudge.jsonl",
        &[serde_json::json!({"key":"d|3|h.md","判定":"bogus"})],
    );
    let raised2 = register(&root, &[bjudge.to_string_lossy().to_string()], None, false).is_err();
    let ok5 = raised2 && ledger_bytes(&aud) == before;
    cases.push((
        "坏行拒绝（非法判定，台账字节不变）".into(),
        ok5,
        "抛出 AssertionError，台账未改动".into(),
    ));

    // 用例 6：绝对路径 --ledger 必须被拒
    let (root_e, aud_e) = mkroot();
    let esc = std::env::temp_dir().join(format!("oaa_escape_{}.jsonl", std::process::id()));
    let be = batch_json(
        &root_e,
        "in_e.jsonl",
        &[serde_json::json!({"key":"e|1|h.md","判定":"keep"})],
    );
    let before_e = ledger_bytes(&aud_e);
    let esc_s = esc.to_string_lossy().to_string();
    let res = register(
        &root_e,
        &[be.to_string_lossy().to_string()],
        Some(&esc_s),
        false,
    );
    let msg = match &res {
        Err((m, _)) => m.clone(),
        _ => String::new(),
    };
    let ok6 = res.is_err()
        && !esc.exists()
        && ledger_bytes(&aud_e) == before_e
        && msg.contains("拒绝绝对路径");
    cases.push((
        "绝对路径 --ledger 拒绝（exit 2，台账与越界文件零改动）".into(),
        ok6,
        format!("exit=2｜stdout={msg}"),
    ));
    let _ = fs::remove_dir_all(&root_e);

    // 用例 7：同一输入二跑台账 SHA-256 逐字节一致（时间不得刷新）
    let (root_t, aud_t) = mkroot();
    FAKE_CLOCK.with(|c| *c.borrow_mut() = Some(0));
    let bt = batch_json(
        &root_t,
        "same.jsonl",
        &[serde_json::json!({"key":"t|9|h.md","判定":"keep"})],
    );
    cap_begin();
    let _ = register(&root_t, &[bt.to_string_lossy().to_string()], None, false);
    let _ = cap_end();
    let raw_a = ledger_bytes(&aud_t);
    cap_begin();
    let _ = register(&root_t, &[bt.to_string_lossy().to_string()], None, false);
    let _ = cap_end();
    let raw_b = ledger_bytes(&aud_t);
    let bt2 = batch_json(
        &root_t,
        "changed.jsonl",
        &[serde_json::json!({"key":"t|9|h.md","判定":"fix-text","新摘要句":"改后"})],
    );
    cap_begin();
    let _ = register(&root_t, &[bt2.to_string_lossy().to_string()], None, false);
    let _ = cap_end();
    let raw_c = ledger_bytes(&aud_t);
    let row_time = |raw: &[u8]| -> Option<String> {
        String::from_utf8_lossy(raw)
            .lines()
            .filter_map(|l| serde_json::from_str::<Value>(l).ok())
            .find(|v| v.get("key").and_then(|k| k.as_str()) == Some("t|9|h.md"))
            .and_then(|v| {
                v.get("时间")
                    .and_then(|t| t.as_str())
                    .map(ToString::to_string)
            })
    };
    let (t_a, t_b, t_c) = (row_time(&raw_a), row_time(&raw_b), row_time(&raw_c));
    let sha = |b: &[u8]| {
        use sha2::Digest;
        let mut h = sha2::Sha256::new();
        h.update(b);
        h.finalize()
            .iter()
            .map(|x| format!("{x:02x}"))
            .collect::<String>()
    };
    FAKE_CLOCK.with(|c| *c.borrow_mut() = None);
    let ok7 = sha(&raw_a) == sha(&raw_b) && t_a == t_b && t_c != t_b;
    cases.push((
        "同输入二跑字节幂等（时间不刷新；内容变更才刷新）".into(),
        ok7,
        format!(
            "SHA-256 {} = {}｜时间 {}→{}｜改后 {}",
            &sha(&raw_a)[..16],
            &sha(&raw_b)[..16],
            t_a.clone().unwrap_or_else(|| "None".into()),
            t_b.clone().unwrap_or_else(|| "None".into()),
            t_c.clone().unwrap_or_else(|| "None".into())
        ),
    ));
    let _ = fs::remove_dir_all(&root_t);
    let _ = fs::remove_dir_all(&root);

    let mut bad_n: usize = 0;
    for (title, ok, detail) in &cases {
        if !ok {
            bad_n = bad_n.saturating_add(1);
        }
        say!(
            "[{}] {}｜ {}",
            if *ok { "PASS" } else { "FAIL" },
            title,
            detail
        );
    }
    say!("覆盖：key 去重、坏行拒绝（非法 JSON／非法判定）、写入后行数守恒、原子写、--dry-run、");
    say!("      --ledger 越界拒绝（绝对路径）、同输入二跑字节幂等（SHA-256 一致）");
    say!("未覆盖：--ledger 含 .. 与子目录名（与绝对路径共用同一 commonpath 落点校验）");
    say!(
        "== selftest {}：{}/{} 用例通过 ==",
        if bad_n == 0 { "PASS" } else { "FAIL" },
        cases.len().saturating_sub(bad_n),
        cases.len()
    );
    i32::from(bad_n != 0)
}

// ── CLI ──────────────────────────────────────────────────────────────

struct Opts {
    paths: Vec<String>,
    ledger: Option<String>,
    dry_run: bool,
    selftest: bool,
    help: bool,
}

fn parse_args(args: &[String]) -> Opts {
    let mut o = Opts {
        paths: Vec::new(),
        ledger: None,
        dry_run: false,
        selftest: false,
        help: false,
    };
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--dry-run" => o.dry_run = true,
            "--selftest" => o.selftest = true,
            "-h" | "--help" => o.help = true,
            "--ledger" => {
                if i.saturating_add(1) < args.len() {
                    o.ledger = Some(args[i.saturating_add(1)].clone());
                    i = i.saturating_add(1);
                } else {
                    o.ledger = Some("\u{0}missing".into());
                }
            }
            other => o.paths.push(other.to_string()),
        }
        i = i.saturating_add(1);
    }
    o
}

const HELP: &str = "oaa_register.py — 把判定 JSONL 批量登记进 processed.jsonl（幂等，同 key 覆盖）\n\n用法：dbtool oaa-register <judgement.jsonl> [more.jsonl ...] [--ledger 台账名] [--dry-run] [--selftest]";

fn main_flow(repo: &Path, o: &Opts) -> i32 {
    if o.help {
        say!("{HELP}");
        return 0;
    }
    if o.selftest {
        return cmd_selftest();
    }
    if let Some(l) = &o.ledger
        && l == "\u{0}missing"
    {
        say!("--ledger 缺少参数值");
        return 2;
    }
    if o.paths.is_empty() {
        say!("{HELP}");
        return 2;
    }
    match register(repo, &o.paths, o.ledger.as_deref(), o.dry_run) {
        Ok(_) => 0,
        Err((msg, code)) => {
            if code == 2 {
                esay!("{msg}");
            } else {
                say!("{msg}");
            }
            code
        }
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let o = parse_args(args);
    Ok(ExitCode::from(main_flow(root, &o) as u8))
}
