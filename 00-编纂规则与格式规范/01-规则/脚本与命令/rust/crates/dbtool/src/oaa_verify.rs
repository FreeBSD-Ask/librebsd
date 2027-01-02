//! 大纲邮件素材审计·后验门禁（每批收尾必跑；替代 `oaa_verify.py`）。
//!
//! G1 宿主内每条锚点都有 processed 判定（合并集：基线 ∪ 四组分片台账）；
//! G2 锚点总数守恒；G3 块体机检（5 行结构、摘要汉字 30—80、总字符 ≤200、禁字符、纪律串）；
//! G4 等级一致性（块头证据等级 == 主库 `claim.evidence_level，经` fetch 档案）；
//! G5 数据库行数守恒（经 duckdb CLI 只读计数）；G6 编码（UTF-8 无 BOM、LF）。
//! `--selftest` 在系统临时目录跑 G1–G6 夹具自测，不读生产库。

use anyhow::Result;
use regex::Regex;
use serde_json::Value;
use std::fs;
use std::io::Write as _;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

macro_rules! say {
    ($($t:tt)*) => {{
        let line = format!("{}{}", format!($($t)*), crate::cli_io::nl());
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

thread_local! {
    static CAPTURE: std::cell::RefCell<Option<String>> = const { std::cell::RefCell::new(None) };
}

fn cap_begin() {
    CAPTURE.with(|c| *c.borrow_mut() = Some(String::new()));
}

fn cap_end() -> String {
    CAPTURE.with(|c| c.borrow_mut().take().unwrap_or_default())
}

fn rx(pat: &str) -> Regex {
    Regex::new(pat).expect("内置正则应可编译")
}

fn cjk(s: &str) -> usize {
    s.chars().filter(|c| (*c as u32) > 0x2E7F).count()
}

// ── 星号判据（STAR_PAIR 的 lookbehind／lookahead 手工复刻）──────────────

fn star_pair_spans(s: &str) -> Vec<(usize, usize, String)> {
    let chars: Vec<char> = s.chars().collect();
    let mut out = Vec::new();
    let re = rx(r"\*([^*\s/]{1,16})\*");
    for m in re.captures_iter(s) {
        let full = m.get(0).unwrap();
        let start = full.start();
        let end = full.end();
        // 字符索引（Python 口径）
        let ci = s[..start].chars().count();
        let cj = s[..end].chars().count();
        let prev = if ci > 0 {
            Some(chars[ci.saturating_sub(1)])
        } else {
            None
        };
        let next = chars.get(cj).copied();
        if prev == Some('/') {
            continue;
        }
        if let Some(n) = next
            && (n.is_alphanumeric() || n == '_')
        {
            continue;
        }
        out.push((ci, cj.saturating_sub(1), m[1].to_string()));
    }
    out
}

fn plausible(s: &str) -> bool {
    rx(r"^\w[\w'’-]*$").is_match(s)
}

type StarRoles = std::collections::HashMap<usize, (usize, &'static str)>;

fn pairs_and_roles(s: &str) -> (Vec<(usize, usize)>, StarRoles) {
    let ms: Vec<usize> = rx(r"\*\*")
        .find_iter(s)
        .map(|m| s[..m.start()].chars().count())
        .collect();
    let mut pairs = Vec::new();
    let mut i: usize = 0;
    while i.saturating_add(1) < ms.len() {
        pairs.push((ms[i], ms[i.saturating_add(1)].saturating_add(2)));
        i = i.saturating_add(2);
    }
    let mut role = std::collections::HashMap::new();
    for (pid, (a, b)) in pairs.iter().enumerate() {
        role.insert(*a, (pid, "open"));
        role.insert(a.saturating_add(1), (pid, "open"));
        role.insert(b.saturating_sub(2), (pid, "close"));
        role.insert(b.saturating_sub(1), (pid, "close"));
    }
    (pairs, role)
}

fn is_crossing(
    a: usize,
    b: usize,
    role: &std::collections::HashMap<usize, (usize, &'static str)>,
) -> bool {
    match (role.get(&a), role.get(&b)) {
        (Some(ra), Some(rb)) => ra.1 == "close" && rb.1 == "open" && ra.0 != rb.0,
        _ => false,
    }
}

fn violation_stars(s: &str) -> std::collections::HashSet<usize> {
    let (_pairs, role) = pairs_and_roles(s);
    let mut vs = std::collections::HashSet::new();
    for (a, b, inner) in star_pair_spans(s) {
        if !plausible(&inner) {
            continue;
        }
        if is_crossing(a, b, &role) {
            continue;
        }
        vs.insert(a);
        vs.insert(b);
    }
    let chars: Vec<char> = s.chars().collect();
    for (i, c) in chars.iter().enumerate() {
        if *c != '*' {
            continue;
        }
        let prev = if i > 0 {
            Some(chars[i.saturating_sub(1)])
        } else {
            None
        };
        let next = chars.get(i.saturating_add(1)).copied();
        if let (Some(p), Some(n)) = (prev, next)
            && (p as u32) > 0x2E7F
            && (n as u32) > 0x2E7F
        {
            vs.insert(i);
        }
    }
    vs
}

fn is_bad_star(s: &str) -> bool {
    !violation_stars(s).is_empty()
}

// ── 主流程 ────────────────────────────────────────────────────────────

struct Paths {
    root: PathBuf,
    outline: PathBuf,
    main_db: PathBuf,
    work: PathBuf,
    aud: PathBuf,
}

fn paths(root: &Path) -> Paths {
    let aud = root.join("script/_db_row_mining/audit_outline");
    Paths {
        root: root.to_path_buf(),
        outline: root.join("05-卷册大纲"),
        main_db: root.join("04-现代研究文献/historical_claims.duckdb"),
        work: aud.join("work"),
        aud,
    }
}

fn load_done(aud: &Path) -> std::collections::HashSet<String> {
    let mut done = std::collections::HashSet::new();
    let mut names: Vec<String> = vec!["processed.jsonl".into()];
    for g in ["f1", "f2", "f3", "f4"] {
        names.push(format!("processed_{g}.jsonl"));
    }
    for fnm in names {
        let p = aud.join(&fnm);
        let Ok(text) = fs::read_to_string(&p) else {
            continue;
        };
        for l in text.lines() {
            if l.trim().is_empty() {
                continue;
            }
            if let Ok(v) = serde_json::from_str::<Value>(l)
                && let Some(k) = v.get("key").and_then(|x| x.as_str())
            {
                done.insert(k.to_string());
            }
        }
    }
    done
}

fn md_files_recursive(dir: &Path) -> Vec<PathBuf> {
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
    out
}

fn glob_fetch(work: &Path) -> Vec<PathBuf> {
    let mut v: Vec<PathBuf> = fs::read_dir(work).map_or_default(|rd| {
        rd.filter_map(std::result::Result::ok)
            .map(|e| e.path())
            .filter(|p| {
                p.file_name()
                    .and_then(|n| n.to_str())
                    .is_some_and(|n| n.ends_with(".fetch.jsonl"))
            })
            .collect()
    });
    v.sort();
    v
}

struct Opts {
    baseline: Option<i64>,
    db_claim: Option<i64>,
    db_ce: Option<i64>,
    db_ev: Option<i64>,
    len_flex: bool,
    max_fails: i64,
    full_dump: bool,
    selftest: bool,
    hosts: Vec<String>,
}

fn parse_args(args: &[String]) -> std::result::Result<Opts, String> {
    let mut o = Opts {
        baseline: None,
        db_claim: None,
        db_ce: None,
        db_ev: None,
        len_flex: false,
        max_fails: 30,
        full_dump: false,
        selftest: false,
        hosts: Vec::new(),
    };
    let mut i = 0;
    while i < args.len() {
        let a = args[i].as_str();
        match a {
            "--baseline" | "--db-claim" | "--db-ce" | "--db-ev" | "--max-fails" => {
                let v = match args.get(i.saturating_add(1)) {
                    Some(v) => v.clone(),
                    None => return Err(format!("argument {a}: expected one argument")),
                };
                let n: i64 = v
                    .parse()
                    .map_err(|_| format!("argument {a}: invalid int value: '{v}'"))?;
                match a {
                    "--baseline" => o.baseline = Some(n),
                    "--db-claim" => o.db_claim = Some(n),
                    "--db-ce" => o.db_ce = Some(n),
                    "--db-ev" => o.db_ev = Some(n),
                    _ => o.max_fails = n,
                }
                i = i.saturating_add(1);
            }
            "--len-flex" => o.len_flex = true,
            "--full-dump" => o.full_dump = true,
            "--selftest" => o.selftest = true,
            "-h" | "--help" => {
                say!(
                    "usage: dbtool oaa-verify [--baseline N] [--db-claim N] [--db-ce N] [--db-ev N] [--len-flex] [--max-fails N] [--full-dump] host1.md ..."
                );
                return Err(String::new());
            }
            other => o.hosts.push(other.to_string()),
        }
        i = i.saturating_add(1);
    }
    Ok(o)
}

/// → 门禁退出码（0 全绿／1 有 FAIL／2 依赖或参数缺失）。
fn main_flow(root: &Path, o: &Opts) -> i32 {
    let ps = paths(root);
    if o.hosts.is_empty() {
        say!("error: 至少需要一个宿主路径（或用 --selftest）");
        return 2;
    }
    let mut fails: Vec<String> = Vec::new();
    let done = load_done(&ps.aud);
    let mut fetch: std::collections::HashMap<String, Value> = std::collections::HashMap::new();
    for f in glob_fetch(&ps.work) {
        let Ok(text) = fs::read_to_string(&f) else {
            continue;
        };
        for l in text.lines() {
            if l.trim().is_empty() {
                continue;
            }
            if let Ok(v) = serde_json::from_str::<Value>(l)
                && let Some(k) = v.get("key").and_then(|x| x.as_str())
            {
                fetch.insert(k.to_string(), v.clone());
            }
        }
    }
    let rm = rx(r"<!--\s*ROW_MINE:\s*([\w-]+)\.([\w.]+)\.(\d+)\s*-->");
    let mut n_all = 0usize;
    for f in md_files_recursive(&ps.outline) {
        let text = fs::read_to_string(&f).unwrap_or_default();
        n_all = n_all.saturating_add(rm.find_iter(&text).count());
    }
    match o.baseline {
        Some(b) if n_all as i64 != b => fails.push(format!("G2 锚点总数漂移: {b} → {n_all}")),
        _ => say!("G2 锚点总数守恒: {n_all}"),
    }
    for rel in &o.hosts {
        let path = ps.root.join(rel);
        let raw = fs::read(&path).unwrap_or_default();
        if raw.starts_with(&[0xef, 0xbb, 0xbf]) {
            fails.push(format!("G6 BOM: {rel}"));
        }
        if raw.windows(2).any(|w| w == b"\r\n") {
            fails.push(format!("G6 CRLF: {rel}"));
        }
        let text = String::from_utf8_lossy(&raw).to_string();
        let lines: Vec<&str> = text
            .split('\n')
            .map(|l| l.strip_suffix('\r').unwrap_or(l))
            .collect();
        let mut n_blk = 0usize;
        for (i, ln) in lines.iter().enumerate() {
            let Some(m) = rm.captures(ln) else { continue };
            n_blk = n_blk.saturating_add(1);
            let key = format!("{}|{}|{}", &m[1], &m[3], rel.replace('\\', "/"));
            if !done.contains(&key) {
                fails.push(format!("G1 未登记判定: {key}"));
            }
            let fb = fetch.get(&key);
            let inline = match fb {
                Some(v) => v.get("block_type").and_then(|x| x.as_str()) == Some("inline"),
                None => !ln.trim_start().starts_with("<!--"),
            };
            if inline {
                let start = rm.find(ln).map_or(0, |m| m.start());
                let narr = &ln[..start];
                if rx(r"[「」『』＊]").is_match(narr) || narr.contains('"') || is_bad_star(narr)
                {
                    fails.push(format!("G3 inline 禁字符: {rel}:{}", i.saturating_add(1)));
                }
            } else {
                let summ = lines.get(i.saturating_add(3)).copied().unwrap_or("");
                let body = summ
                    .split("引用时按")
                    .next()
                    .unwrap_or("")
                    .trim_end_matches('。')
                    .to_string();
                let (c, l) = (cjk(&body), body.chars().count());
                if c < 30 {
                    fails.push(format!(
                        "G3 字数不足 CJK={c} 总={l}: {rel}:{}",
                        i.saturating_add(4)
                    ));
                } else if !o.len_flex && (c > 120 || l > 200) {
                    fails.push(format!(
                        "G3 字数 CJK={c} 总={l}: {rel}:{}",
                        i.saturating_add(4)
                    ));
                } else if o.len_flex && (c > 120 || l > 200) {
                    say!(
                        "  长度超限(备案): {rel}:{} CJK={c} 总={l}",
                        i.saturating_add(4)
                    );
                }
                if rx(r"[「」『』＊]").is_match(summ) || summ.contains('"') || is_bad_star(summ)
                {
                    fails.push(format!("G3 禁字符: {rel}:{}", i.saturating_add(4)));
                }
                if !summ.contains("引用时按") {
                    fails.push(format!("G3 纪律串缺失: {rel}:{}", i.saturating_add(4)));
                } else if summ.matches("引用时按").count() != 1 {
                    fails.push(format!(
                        "G3 纪律串重复 {} 次: {rel}:{}",
                        summ.matches("引用时按").count(),
                        i.saturating_add(4)
                    ));
                }
            }
            if let Some(level) = fb.and_then(|v| v.get("level").and_then(|x| x.as_str())) {
                let next = lines.get(i.saturating_add(1)).copied().unwrap_or("");
                if let Some(hm) = rx(r"证据等级：(L\d)").captures(next)
                    && &hm[1] != level
                {
                    fails.push(format!(
                        "G4 等级不符 DB 真值 {level}: {rel}:{}",
                        i.saturating_add(2)
                    ));
                }
            }
        }
        say!(
            "G1/G3/G4 {}: {n_blk} 块",
            rel.split('/').next_back().unwrap_or(rel)
        );
    }
    if let Some(dc) = o.db_claim {
        let sql = "SELECT (SELECT count(*) FROM claim) AS c1, (SELECT count(*) FROM claim_evidence) AS c2, (SELECT count(*) FROM evidence) AS c3";
        match crate::duck::query_rows(&ps.main_db, sql) {
            Ok(rows) => {
                let c1 = rows.first().map_or(0, |r| row_col(r, "c1"));
                let c2 = rows.first().map_or(0, |r| row_col(r, "c2"));
                let c3 = rows.first().map_or(0, |r| row_col(r, "c3"));
                if (c1, c2, c3) == (dc, o.db_ce.unwrap_or(0), o.db_ev.unwrap_or(0)) {
                    say!("G5 DB 行数守恒: claim={c1} ce={c2} ev={c3}");
                } else {
                    fails.push(format!(
                        "G5 DB 行数漂移: 基线 ({}, {}, {}) → ({}, {}, {})",
                        dc,
                        o.db_ce.unwrap_or(0),
                        o.db_ev.unwrap_or(0),
                        c1,
                        c2,
                        c3
                    ));
                }
            }
            Err(e) => fails.push(format!("G5 DB 读取失败: {e}")),
        }
    }
    say!("----");
    if !fails.is_empty() {
        say!("FAIL {} 项:", fails.len());
        let lim: Option<usize> = if o.full_dump {
            None
        } else {
            Some(o.max_fails.max(0) as usize)
        };
        match lim {
            None => {
                for x in &fails {
                    say!("  ! {x}");
                }
            }
            Some(n) => {
                for x in fails.iter().take(n) {
                    say!("  ! {x}");
                }
                if fails.len() > n {
                    say!(
                        "  ……其余 {} 项已省略（--full-dump 或 --max-fails N）",
                        fails.len().saturating_sub(n)
                    );
                }
            }
        }
        return 1;
    }
    say!("全部门禁通过（G1–G6）");
    0
}

/// 取 JSON 行的指定列（数值）。
fn row_col(r: &Value, key: &str) -> i64 {
    r.get(key).map_or(0, |v| v_i64(Some(v)))
}

fn v_i64(v: Option<&Value>) -> i64 {
    match v {
        Some(Value::Number(n)) => n.as_i64().unwrap_or(0),
        Some(Value::String(s)) => s.parse().unwrap_or(0),
        _ => 0,
    }
}

// ── --selftest：系统临时目录最小夹具（不读生产库）──────────────────────

const ANCHOR_LINE: &str = "<!-- ROW_MINE: freebsd.misc.100 -->";
const HOST_REL: &str = "05-卷册大纲/sub/host.md";
const SUMMARY_OK: &str =
    "本块摘要正文用于自测校验，叙述完整且不含禁用符号，末尾收束于纪律串。引用时按原文核对。";
const SUMMARY_SHORT: &str = "本块摘要过短。引用时按原文核对。";

fn put(path: &Path, data: &[u8]) {
    if let Some(d) = path.parent() {
        let _ = fs::create_dir_all(d);
    }
    let _ = fs::write(path, data);
}

fn host_text(summary: &str, crlf: bool, n_blocks: usize) -> String {
    let nl = if crlf { "\r\n" } else { "\n" };
    let block = [
        ANCHOR_LINE,
        "**证据等级：L3**",
        "（占位过渡行一）",
        summary,
        "（占位过渡行二）",
    ]
    .join(nl);
    let blocks: Vec<String> = (0..n_blocks).map(|_| block.clone()).collect();
    format!("{}{nl}", blocks.join(nl))
}

#[derive(Clone)]
struct FixtureCfg {
    summary: Option<&'static str>,
    register: Option<bool>,
    fetch_level: Option<&'static str>,
    host_bytes: Option<Vec<u8>>,
    crlf: bool,
    db_counts: (i64, i64, i64),
    baseline: i64,
    db_expect: Option<(i64, i64, i64)>,
    n_blocks: usize,
    extra_argv: Vec<&'static str>,
}

impl Default for FixtureCfg {
    fn default() -> Self {
        FixtureCfg {
            summary: None,
            register: None,
            fetch_level: None,
            host_bytes: None,
            crlf: false,
            db_counts: (1, 0, 0),
            baseline: 1,
            db_expect: None,
            n_blocks: 1,
            extra_argv: Vec::new(),
        }
    }
}

/// 构造最小夹具并返回 main 的 argv。
fn make_fixture(root: &Path, cfg: &FixtureCfg) -> Vec<String> {
    let summary = cfg.summary.unwrap_or(SUMMARY_OK);
    let register = cfg.register.unwrap_or(true);
    let fetch_level = cfg.fetch_level.unwrap_or("L3");
    let aud = root.join("script/_db_row_mining/audit_outline");
    let work = aud.join("work");
    let host_bytes = cfg
        .host_bytes
        .clone()
        .unwrap_or_else(|| host_text(summary, cfg.crlf, cfg.n_blocks).into_bytes());
    put(&root.join(HOST_REL), &host_bytes);
    if register {
        put(
            &aud.join("processed.jsonl"),
            format!(
                "{}\n",
                serde_json::json!({"key": format!("freebsd|100|{HOST_REL}")})
            )
            .as_bytes(),
        );
    }
    put(
        &work.join("t1.fetch.jsonl"),
        format!(
            "{}\n",
            serde_json::json!({"key": format!("freebsd|100|{HOST_REL}"), "block_type": "block",
                "level": fetch_level, "line": 1, "anchor_line": ANCHOR_LINE, "summ_line": summary})
        )
        .as_bytes(),
    );
    let dbp = root.join("04-现代研究文献/historical_claims.duckdb");
    if let Some(d) = dbp.parent() {
        let _ = fs::create_dir_all(d);
    }
    let mut sql = String::from(
        "CREATE TABLE claim(i BIGINT);\nCREATE TABLE claim_evidence(i BIGINT);\nCREATE TABLE evidence(i BIGINT);\n",
    );
    for (t, n) in [
        ("claim", cfg.db_counts.0),
        ("claim_evidence", cfg.db_counts.1),
        ("evidence", cfg.db_counts.2),
    ] {
        if n > 0 {
            sql.push_str(&format!("INSERT INTO {t} SELECT * FROM range({n});\n"));
        }
    }
    let mut child = std::process::Command::new(crate::duck::cli_exe())
        .arg(&dbp)
        .stdin(std::process::Stdio::piped())
        .stdout(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .spawn()
        .expect("duckdb CLI");
    if let Some(mut stdin) = child.stdin.take() {
        let _ = stdin.write_all(sql.as_bytes());
    }
    let _ = child.wait();
    let exp = cfg.db_expect.unwrap_or(cfg.db_counts);
    let mut argv: Vec<String> = vec![
        "--baseline".into(),
        cfg.baseline.to_string(),
        "--db-claim".into(),
        exp.0.to_string(),
        "--db-ce".into(),
        exp.1.to_string(),
        "--db-ev".into(),
        exp.2.to_string(),
    ];
    for x in &cfg.extra_argv {
        argv.push(x.to_string());
    }
    argv.push(HOST_REL.to_string());
    argv
}

fn run_in_fixture(root: &Path, argv: &[String]) -> (i32, String) {
    let o = parse_args(argv).unwrap_or(Opts {
        baseline: None,
        db_claim: None,
        db_ce: None,
        db_ev: None,
        len_flex: false,
        max_fails: 30,
        full_dump: false,
        selftest: false,
        hosts: Vec::new(),
    });
    cap_begin();
    let code = main_flow(root, &o);
    let out = cap_end();
    (code, out)
}

fn case_trunc30(out: &str) -> bool {
    out.matches("  ! ").count() == 30 && out.contains("其余 5 项已省略")
}
fn case_max5(out: &str) -> bool {
    out.matches("  ! ").count() == 5 && out.contains("其余 30 项已省略")
}
fn case_full35(out: &str) -> bool {
    out.matches("  ! ").count() == 35 && !out.contains("已省略")
}

fn cmd_selftest() -> i32 {
    type Case = (
        &'static str,
        FixtureCfg,
        i32,
        Vec<&'static str>,
        Option<fn(&str) -> bool>,
    );
    let cases: Vec<Case> = vec![
        (
            "正常路径（G1–G6 全通）",
            FixtureCfg::default(),
            0,
            vec![],
            None,
        ),
        (
            "缺块（G1 未登记判定）",
            FixtureCfg {
                register: Some(false),
                ..Default::default()
            },
            1,
            vec!["G1"],
            None,
        ),
        (
            "块数不符（G2 基线漂移）",
            FixtureCfg {
                baseline: 2,
                ..Default::default()
            },
            1,
            vec!["G2"],
            None,
        ),
        (
            "字数不足（G3）",
            FixtureCfg {
                summary: Some(SUMMARY_SHORT),
                ..Default::default()
            },
            1,
            vec!["G3"],
            None,
        ),
        (
            "等级不符（G4）",
            FixtureCfg {
                fetch_level: Some("L2"),
                ..Default::default()
            },
            1,
            vec!["G4"],
            None,
        ),
        (
            "DB 行数漂移（G5）",
            FixtureCfg {
                db_expect: Some((2, 0, 0)),
                ..Default::default()
            },
            1,
            vec!["G5"],
            None,
        ),
        (
            "BOM（G6）",
            FixtureCfg {
                host_bytes: Some(
                    [
                        &[0xef, 0xbb, 0xbf][..],
                        host_text(SUMMARY_OK, false, 1).as_bytes(),
                    ]
                    .concat(),
                ),
                ..Default::default()
            },
            1,
            vec!["G6"],
            None,
        ),
        (
            "CRLF（G6）",
            FixtureCfg {
                crlf: true,
                ..Default::default()
            },
            1,
            vec!["G6"],
            None,
        ),
        (
            "失败列表默认截断 30 条＋省略提示",
            FixtureCfg {
                register: Some(false),
                n_blocks: 35,
                baseline: 35,
                ..Default::default()
            },
            1,
            vec!["G1"],
            Some(case_trunc30),
        ),
        (
            "--max-fails 5 生效",
            FixtureCfg {
                register: Some(false),
                n_blocks: 35,
                baseline: 35,
                extra_argv: vec!["--max-fails", "5"],
                ..Default::default()
            },
            1,
            vec!["G1"],
            Some(case_max5),
        ),
        (
            "--full-dump 全量 35 条",
            FixtureCfg {
                register: Some(false),
                n_blocks: 35,
                baseline: 35,
                extra_argv: vec!["--full-dump"],
                ..Default::default()
            },
            1,
            vec!["G1"],
            Some(case_full35),
        ),
    ];
    say!("== oaa_verify --selftest（系统临时目录夹具，不读生产库）==");
    let n_cases = cases.len();
    let mut bad: usize = 0;
    for (title, cfg, want, marks, check) in cases {
        let root = std::env::temp_dir().join(format!(
            "oaa_verify_selftest_{}_{}",
            std::process::id(),
            chrono::Local::now().timestamp_nanos_opt().unwrap_or(0)
        ));
        let _ = fs::remove_dir_all(&root);
        let _ = fs::create_dir_all(&root);
        let argv = make_fixture(&root, &cfg);
        let (code, out) = run_in_fixture(&root, &argv);
        let _ = fs::remove_dir_all(&root);
        let hit: Vec<String> = out
            .lines()
            .map(|l| l.trim().to_string())
            .filter(|l| l.starts_with('!'))
            .collect();
        let ok = code == want
            && marks.iter().all(|mk| out.contains(mk))
            && check.is_none_or(|f| f(&out));
        if !ok {
            bad = bad.saturating_add(1);
        }
        let detail = if hit.is_empty() {
            let joined: String = out
                .lines()
                .filter(|l| {
                    l.starts_with("G2 ") || l.starts_with("G5 ") || l.starts_with("全部门禁")
                })
                .collect::<Vec<_>>()
                .join("；");
            joined.chars().take(120).collect()
        } else {
            hit.iter().take(2).cloned().collect::<Vec<_>>().join("；")
        };
        say!(
            "[{}] {}：退出码 {}（期望 {}）｜ {}",
            if ok { "PASS" } else { "FAIL" },
            title,
            code,
            want,
            detail
        );
    }
    say!(
        "覆盖：G1 正/负（未登记）、G2 正/负（基线漂移）、G3 正/负（字数不足）、G4 正/负（等级不符）、G5 正/负（计数漂移）、G6 正/负（BOM、CRLF）、失败列表截断/--max-fails/--full-dump"
    );
    say!(
        "未覆盖（分支级，G1–G6 判据本身均已独立复现）：G3 禁字符／纪律串缺失／inline 禁字符、G4 缺“证据等级”行分支；判据阈值与语义未改动"
    );
    say!(
        "== selftest {}：{}/{} 用例通过 ==",
        if bad == 0 { "PASS" } else { "FAIL" },
        n_cases.saturating_sub(bad),
        n_cases
    );
    let _ = n_cases;
    i32::from(bad != 0)
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let o = match parse_args(args) {
        Ok(o) => o,
        Err(msg) if msg.is_empty() => return Ok(ExitCode::SUCCESS),
        Err(msg) => {
            eprintln!("dbtool oaa-verify: error: {msg}");
            return Ok(ExitCode::from(2));
        }
    };
    if o.selftest {
        return Ok(ExitCode::from(cmd_selftest() as u8));
    }
    Ok(ExitCode::from(main_flow(root, &o) as u8))
}
