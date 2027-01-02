#![expect(missing_docs, clippy::unwrap_used, clippy::manual_let_else, clippy::unwrap_in_result, clippy::too_many_lines, clippy::items_after_statements, clippy::match_same_arms, clippy::missing_errors_doc, clippy::struct_field_names, clippy::get_first, clippy::map_unwrap_or, clippy::used_underscore_binding, clippy::unnecessary_wraps, reason = "CLI/移植模块剩余风格 lint 不影响正确性，后续逐步收敛")]
//! `dbtool audit-supplement-chain` —— `第四十三件门禁：DOC_MINE` 补证链（替代 `audit_supplement_chain.py`）。
//!
//! `判据正文见《DOC_MINE` 补证块格式规则》§八 D1—D6：
//!   D1  例外台账 status 合法性；supplemented 行按 `resolution_kind` 分轨；
//!   D2  `DOC_MINE` `块形、抬头↔source_type、等级↔纪律串、CID` 在库且 supported、等级一致；
//!   D3  `raw_source.banned_source=0、provenance_url/file_path` `非空、source_id/namespace/local_pk` 对齐；
//!   D4  补证新增 ref `四键（sha256/isbn_doi/source_url/标题+第一作者+年份）唯一或已登记`；
//!   D5  含 `DOC_MINE` 的小节 ≤12 块且 ≤16,797 B；
//!   D6  树内状态与例外台账双向一致。
//!
//! DB 访问走 `DuckDB` CLI（read-only），不 import duckdb。退出码：0 全绿；1 有 FAIL；2 依赖缺失/路径不可解析。
#![expect(clippy::print_stdout, reason = "CLI 工具正常输出")]

use anyhow::{Context, Result, bail};
use regex::Regex;
use serde_json::Value;
use std::collections::{HashMap, HashSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

use crate::duck::{query_rows, quote_literal, run_sql_db};

const OUTLINE_REL: &str = "05-卷册大纲";
const CLAIM_DB_REL: &str = "04-现代研究文献/historical_claims.duckdb";
const REF_DB_REL: &str = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb";

const MAX_BLOCKS: usize = 12;
const MAX_BYTES: usize = 16797;

fn head_map(s: &str) -> Option<&'static str> {
    Some(match s {
        "official_doc" => "官方文档",
        "academic_work" => "学术记载",
        "magazine-article" => "同时代报道",
        "news" => "新闻报道",
        "web_archive" => "网页存档",
        "reference_book" => "工具书记载",
        "talk_interview" => "事后追述",
        // 公开邮件列表／新闻组帖的网页存档件，归入“网页存档”抬头（2026-12-15 ykla 扩充）。
        "newsgroup-post" | "mail_usenet" | "mailing_list" => "网页存档",
        // 代码评审页（Phabricator 等）的网页存档件，归入“网页存档”抬头（2026-12-29 ykla 批准）。
        "code_review" => "网页存档",
        _ => return None,
    })
}

const MAIL_HEADS: &[&str] = &["当事人自述", "二手转述", "背景性材料", "存疑材料"];
const STATUS_OK: &[&str] = &["open", "supplemented", "unresolvable", "claimed"];
const RESOLUTION_KIND_OK: &[&str] = &[
    "none",
    "doc_mine",
    "row_mine",
    "commit_mine",
    "exhausted",
    "structure",
];
const TREE_STATUS_OK: &[&str] = &["skeleton", "filled", "closed"];
const CLOSED_REASON_OK: &[&str] = &["unresolvable", "merged", "retired"];

struct Args {
    check: bool,
    selftest: bool,
    vol: Option<String>,
    json: bool,
    outline_root: PathBuf,
    claim_db: PathBuf,
    ref_db: PathBuf,
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let opts = parse(root, argv)?;
    if opts.selftest {
        return selftest();
    }
    if !opts.check {
        println!("用法：dbtool audit-supplement-chain --check [--vol V37] [--json]");
        return Ok(ExitCode::from(2));
    }
    for p in [&opts.outline_root, &opts.claim_db, &opts.ref_db] {
        if !p.exists() {
            println!("[abort] 路径不存在：{}", p.display());
            return Ok(ExitCode::from(2));
        }
    }
    // DuckDB CLI 可用性（与 Python 版 import duckdb 探测同义）。
    let probe = query_rows(&opts.claim_db, "SELECT 1 AS n");
    if probe.is_err() {
        println!("[abort] 依赖缺失 duckdb（CLI 不可用或库不可读）");
        return Ok(ExitCode::from(2));
    }
    let findings = check(
        &opts.outline_root,
        &opts.claim_db,
        &opts.ref_db,
        opts.vol.as_deref(),
    );
    let fails: Vec<&Finding> = findings.iter().filter(|f| f.level == "FAIL").collect();
    let warns: Vec<&Finding> = findings.iter().filter(|f| f.level == "WARN").collect();
    if opts.json {
        let obj = serde_json::json!({
            "fails": fails.iter().map(|f| serde_json::json!({"code": f.code, "level": f.level, "msg": f.msg})).collect::<Vec<_>>(),
            "warns": warns.iter().map(|f| serde_json::json!({"code": f.code, "level": f.level, "msg": f.msg})).collect::<Vec<_>>(),
            "info": findings.iter().filter(|f| f.level == "INFO").map(|f| serde_json::json!({"code": f.code, "level": f.level, "msg": f.msg})).collect::<Vec<_>>(),
        });
        println!("{}", serde_json::to_string_pretty(&obj).unwrap_or_default());
    } else {
        for f in &findings {
            println!("[{}] {} {}", f.level, f.code, f.msg);
        }
        println!("Summary: {} FAIL, {} WARN", fails.len(), warns.len());
    }
    Ok(ExitCode::from(u8::from(!fails.is_empty())))
}

fn parse(root: &Path, argv: &[String]) -> Result<Args> {
    let mut a = Args {
        check: false,
        selftest: false,
        vol: None,
        json: false,
        outline_root: root.join(OUTLINE_REL),
        claim_db: root.join(CLAIM_DB_REL),
        ref_db: root.join(REF_DB_REL),
    };
    let mut i = 0;
    while i < argv.len() {
        match argv.get(i).cloned().unwrap_or_default().as_str() {
            "--check" => a.check = true,
            "--selftest" => a.selftest = true,
            "--json" => a.json = true,
            "--vol" => {
                i = (i).saturating_add(1);
                a.vol = Some(
                    argv.get(i)
                        .ok_or_else(|| anyhow::anyhow!("--vol 缺参数"))?
                        .clone(),
                );
            }
            "--outline-root" => {
                i = (i).saturating_add(1);
                a.outline_root = PathBuf::from(
                    argv.get(i)
                        .ok_or_else(|| anyhow::anyhow!("--outline-root 缺参数"))?,
                );
            }
            "--claim-db" => {
                i = (i).saturating_add(1);
                a.claim_db = PathBuf::from(
                    argv.get(i)
                        .ok_or_else(|| anyhow::anyhow!("--claim-db 缺参数"))?,
                );
            }
            "--ref-db" => {
                i = (i).saturating_add(1);
                a.ref_db = PathBuf::from(
                    argv.get(i)
                        .ok_or_else(|| anyhow::anyhow!("--ref-db 缺参数"))?,
                );
            }
            other => bail!("未知参数：{other}"),
        }
        i = (i).saturating_add(1);
    }
    Ok(a)
}

struct Finding {
    code: String,
    level: String,
    msg: String,
}

// ── 杂项 ──────────────────────────────────────────────────────────────────────

fn rel(root: &Path, p: &Path) -> String {
    p.strip_prefix(root).map_or_else(|_| p.to_string_lossy().to_string(), |x| x.to_string_lossy().replace('\\', "/"))
}

/// 读 TSV（utf-8-sig，tab 分隔）为行字典；缺文件返回空。
fn read_tsv(path: &Path) -> Vec<HashMap<String, String>> {
    let text = match fs::read_to_string(path) {
        Ok(t) => t,
        Err(_) => return Vec::new(),
    };
    let mut lines = text.lines();
    let header: Vec<String> = lines
        .next()
        .unwrap_or("")
        .split('\t')
        .map(|s| s.trim_start_matches('\u{feff}').to_string())
        .collect();
    let mut out = Vec::new();
    for line in lines {
        if line.is_empty() {
            continue;
        }
        let cells: Vec<&str> = line.split('\t').collect();
        let mut row = HashMap::new();
        for (i, h) in header.iter().enumerate() {
            row.insert(h.clone(), cells.get(i).copied().unwrap_or("").to_string());
        }
        out.push(row);
    }
    out
}

fn norm_url(u: &str) -> String {
    let mut u = u.trim().to_lowercase();
    // 去协议前缀 ^[a-z]+://
    if let Some(pos) = u.find("://") {
        u = u.get(pos.saturating_add(3)..).unwrap_or("").to_string();
    }
    if let Some(pos) = u.find('#') {
        u.truncate(pos);
    }
    if let Some(pos) = u.find('?') {
        let base = u.get(..pos).unwrap_or("");
        let qs = u.get(pos.saturating_add(1)..).unwrap_or("");
        let keep: Vec<&str> = qs
            .split('&')
            .filter(|x| !x.is_empty() && !x.starts_with("utm_"))
            .collect();
        u = if keep.is_empty() {
            base.to_string()
        } else {
            format!("{}?{}", base, keep.join("&"))
        };
    }
    u.trim_end_matches('/').to_string()
}

fn norm_title(t: &str) -> String {
    // 小写后去所有非单词字符（\W）与空白；等价 Python re.sub(r"[\s\W_]+", "", t, UNICODE)
    let t = t.to_lowercase();
    let mut out = String::new();
    for ch in t.chars() {
        if ch.is_alphanumeric() {
            out.push(ch);
        }
    }
    out
}

fn surname(a: &str) -> String {
    let a = a.trim().to_lowercase();
    if a.is_empty() {
        return String::new();
    }
    if let Some(pos) = a.find(',') {
        return a.get(..pos).unwrap_or("").trim().to_string();
    }
    // 机构名不是人名：末词为机构后缀时整体保留，避免「The FreeBSD Project」与
    // 「The OpenBSD Project」都归一成 project 而误判三元组重合（2026-12-14）。
    const ORG_SUFFIX: &[&str] = &[
        "project",
        "foundation",
        "team",
        "group",
        "labs",
        "lab",
        "inc",
        "corp",
        "corporation",
        "company",
        "institute",
        "university",
        "committee",
        "consortium",
        "association",
        "society",
        "office",
        "ltd",
        "llc",
        "gmbh",
    ];
    let words: Vec<&str> = a.split_whitespace().collect();
    if let Some(last) = words.last()
        && ORG_SUFFIX.contains(&last.trim_end_matches('.'))
    {
        return a;
    }
    words.last().copied().unwrap_or("").to_string()
}

// Python repr() 近似：字符串以单引号包裹（用于与 Python 消息逐字对齐）。
fn rq(s: &str) -> String {
    format!("'{s}'")
}

// Python f-string 的默认呈现：None→"None"，Some(s)→s。
fn plain(o: Option<&String>) -> String {
    match o {
        None => "None".to_string(),
        Some(s) => s.clone(),
    }
}

// Python {x!r} 呈现：None→"None"，Some(s)→'s'。
fn repr_opt(o: Option<&String>) -> String {
    match o {
        None => "None".to_string(),
        Some(s) => rq(s),
    }
}

// 取字符串值（近似 Python str()）：varchar 直取；bool 按 Python 大写 True/False；
// 整数／小数转字符串（year 列为 SMALLINT，兼容 Python 崩前的语义）。
fn vstr(v: &Value) -> String {
    if let Some(s) = v.as_str() {
        return s.to_string();
    }
    if let Some(b) = v.as_bool() {
        return if b {
            "True".to_string()
        } else {
            "False".to_string()
        };
    }
    if let Some(i) = v.as_i64() {
        return i.to_string();
    }
    if let Some(f) = v.as_f64() {
        return f.to_string();
    }
    String::new()
}

// Python `x not in (0, None)` 的真值判据：仅布尔真与数值非零计入。
fn nonzero(v: &Value) -> bool {
    if let Some(b) = v.as_bool() {
        return b;
    }
    if let Some(i) = v.as_i64() {
        return i != 0;
    }
    if let Some(f) = v.as_f64() {
        return f != 0.0;
    }
    false
}

// ── 块扫描 ────────────────────────────────────────────────────────────────────

struct Block {
    file: String,
    line: usize,
    ref_id: String,
    #[expect(dead_code)]
    block: String,
    head: Option<String>,
    lv: Option<String>,
    cid: Option<String>,
    batch: Option<String>,
    line4: Option<String>,
    shape_ok: bool,
}

fn scan_blocks(root: &Path, outline: &Path) -> (Vec<Block>, Vec<String>) {
    let mut blocks = Vec::new();
    let mut bad = Vec::new();
    let anchor_re = Regex::new(r"^<!-- DOC_MINE: ref(\d+)#(\d+|url) -->$").unwrap();
    let head_re = Regex::new(
        r"^\*\*(?P<head>[^*]+)\*\*（证据等级：(?P<lv>L[1-5])，来源：`historical_claims\.duckdb\.claim\.(?P<cid>CL-RM-\d{6}|CL-\d{1,2}-\d{3,5})`；(?P<batch>[^）]+)）$",
    ).unwrap();
    let entries = match walk_md(outline) {
        Ok(e) => e,
        Err(e) => {
            bad.push(format!("{}: 读取失败 {}", outline.display(), e));
            return (blocks, bad);
        }
    };
    for p in entries {
        let text = match fs::read(&p) {
            Ok(t) => String::from_utf8_lossy(&t).to_string(),
            Err(e) => {
                bad.push(format!("{}: 读取失败 {}", rel(root, &p), e));
                continue;
            }
        };
        if !text.contains("DOC_MINE") {
            continue;
        }
        let lines: Vec<&str> = text.lines().collect();
        for (i, line) in lines.iter().enumerate() {
            let trimmed = line.trim();
            if let Some(caps) = anchor_re.captures(trimmed) {
                let mut row = Block {
                    file: rel(root, &p),
                    line: (i).saturating_add(1),
                    ref_id: caps[1].to_string(),
                    block: caps[2].to_string(),
                    head: None,
                    lv: None,
                    cid: None,
                    batch: None,
                    line4: None,
                    shape_ok: false,
                };
                let seg: Vec<&str> = lines.iter().skip((i).saturating_add(1)).take(4).copied().collect();
                if seg.len() >= 4
                    && seg.get(1).copied().unwrap_or_default().trim().is_empty()
                    && seg.get(3).copied().unwrap_or_default().trim().is_empty()
                    && let Some(hm) = head_re.captures(seg.get(0).copied().unwrap_or_default().trim())
                {
                    row.head = Some(hm["head"].trim().to_string());
                    row.lv = Some(hm["lv"].to_string());
                    row.cid = Some(hm["cid"].to_string());
                    row.batch = Some(hm["batch"].trim().to_string());
                    row.line4 = Some(seg.get(2).copied().unwrap_or_default().to_string());
                    row.shape_ok = true;
                }
                blocks.push(row);
            } else if trimmed.starts_with("<!--") && trimmed.contains("DOC_MINE") {
                // 只把「看起来是锚点」的行（以 <!-- 开头）判为锚形不合规；
                // 正文里讲解格式的提及（如 README 的行内代码）不算，避免误报。
                bad.push(format!(
                    "{}:{}: 锚形不合规 {}",
                    rel(root, &p),
                    (i).saturating_add(1),
                    truncate(trimmed, 80)
                ));
            }
        }
    }
    (blocks, bad)
}

fn truncate(s: &str, n: usize) -> String {
    if s.chars().count() <= n {
        s.to_string()
    } else {
        s.chars().take(n).collect()
    }
}

/// 递归收集 .md 文件（排序），对齐 Python rglob("*.md")。
fn walk_md(dir: &Path) -> Result<Vec<PathBuf>> {
    let mut out = Vec::new();
    walk_md_inner(dir, &mut out)?;
    out.sort();
    Ok(out)
}

fn walk_md_inner(dir: &Path, out: &mut Vec<PathBuf>) -> Result<()> {
    for entry in fs::read_dir(dir).with_context(|| format!("读目录失败 {}", dir.display()))? {
        let entry = entry?;
        let p = entry.path();
        if p.is_dir() {
            walk_md_inner(&p, out)?;
        } else if p.extension().and_then(|s| s.to_str()) == Some("md") {
            out.push(p);
        }
    }
    Ok(())
}

// ── DB 查询（DuckDB CLI，read-only） ──────────────────────────────────────────

/// 每个 claim 的全部 joined `raw_source` 行（按 `source_id` 排序）。
///
/// 2026-12-14 修正：原实现 `or_insert` 只保留首行，导致多源 claim（一个 claim 连多条
/// evidence／多个 `raw_source）恒被判「source_id` 应为首行」「抬头 ≠ 表定」。现保留全部行，
/// 由调用方按「任一行匹配即通过」判定。首行仍用于 claim 级字段（status／level）。
fn query_claims(
    db: &Path,
    cids: &[String],
) -> HashMap<String, Vec<HashMap<String, Option<String>>>> {
    let mut out: HashMap<String, Vec<HashMap<String, Option<String>>>> = HashMap::new();
    if cids.is_empty() {
        return out;
    }
    for chunk in cids.chunks(8192) {
        let sql = "SELECT c.claim_id, c.evidence_level, c.status, rs.source_type, rs.provenance_url, \
             rs.banned_source, rs.namespace, rs.source_id, rs.local_pk \
             FROM claim c \
             LEFT JOIN claim_evidence ce ON ce.claim_id = c.claim_id \
             LEFT JOIN evidence e ON e.evidence_id = ce.evidence_id \
             LEFT JOIN raw_source rs ON rs.source_id = e.source_id \
             WHERE c.claim_id IN (%IN%) \
             ORDER BY c.claim_id, rs.source_id";
        let rows = match query_rows_in(db, sql, chunk) {
            Ok(r) => r,
            Err(_) => continue,
        };
        for r in rows {
            let gid = r
                .get("claim_id")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string();
            let mut m: HashMap<String, Option<String>> = HashMap::new();
            // 保留 None（DuckDB NULL）以对齐 Python `c.get(...)` 的 None 语义。
            let opt = |key: &str| {
                r.get(key)
                    .filter(|v| !v.is_null())
                    .map(|v| v.as_str().unwrap_or("").to_string())
            };
            m.insert("level".to_string(), opt("evidence_level"));
            m.insert("status".to_string(), opt("status"));
            m.insert("source_type".to_string(), opt("source_type"));
            m.insert("url".to_string(), opt("provenance_url"));
            m.insert("namespace".to_string(), opt("namespace"));
            m.insert("source_id".to_string(), opt("source_id"));
            m.insert("local_pk".to_string(), opt("local_pk"));
            // banned_source：保留 Python str() 显示（None／True／False／数字）与真值判据。
            m.insert(
                "banned".to_string(),
                r.get("banned_source").filter(|v| !v.is_null()).map(vstr),
            );
            m.insert(
                "banned_nz".to_string(),
                Some(
                    if r.get("banned_source").is_some_and(nonzero) {
                        "1"
                    } else {
                        "0"
                    }
                    .to_string(),
                ),
            );
            out.entry(gid).or_default().push(m);
        }
    }
    out
}

fn query_rows_in(db: &Path, sql: &str, params: &[String]) -> Result<Vec<Value>> {
    // IN 列表直接内联（参数来自可信扫描且已校验）；用单一哨兵 %IN%，避免逐 ? 替换造成的列表爆炸。
    // 经 stdin 投喂 SQL，避开 Windows 命令行长度上限；一批全量 id 一次查询。
    let in_list = params
        .iter()
        .map(|p| quote_literal(p))
        .collect::<Vec<_>>()
        .join(",");
    let sql_in = sql.replace("%IN%", &in_list);
    query_rows_stdin(db, &sql_in)
}

fn query_rows_stdin(db: &Path, sql: &str) -> Result<Vec<Value>> {
    use std::io::Write;
    use std::process::{Command, Stdio};
    let mut child = Command::new(crate::duck::cli_exe())
        .arg("-json")
        .arg(db)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .with_context(|| "无法启动 duckdb CLI")?;
    if let Some(mut si) = child.stdin.take() {
        si.write_all(sql.as_bytes())?;
    }
    let out = child.wait_with_output()?;
    if !out.status.success() {
        bail!(
            "duckdb 查询失败（{}）：{}",
            db.display(),
            String::from_utf8_lossy(&out.stderr).trim()
        );
    }
    let text = String::from_utf8_lossy(&out.stdout);
    let t = text.trim();
    if t.is_empty() {
        return Ok(Vec::new());
    }
    let v: Value = serde_json::from_str(t).with_context(|| "JSON 解析失败")?;
    match v {
        Value::Array(a) => Ok(a),
        Value::Null => Ok(Vec::new()),
        _ => bail!("期望 JSON 数组"),
    }
}

fn ref_rows(db: &Path, ids: &[String]) -> HashMap<String, HashMap<String, String>> {
    let mut out = HashMap::new();
    if ids.is_empty() {
        return out;
    }
    for chunk in ids.chunks(8192) {
        let sql = "SELECT id, sha256, isbn_doi, source_url, title, author, year, file_path \
             FROM \"references\" WHERE id IN (%IN%)";
        let rows = match query_rows_in(db, sql, chunk) {
            Ok(r) => r,
            Err(_) => continue,
        };
        for r in rows {
            let rid = r
                .get("id")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string();
            let mut m = HashMap::new();
            m.insert(
                "sha256".to_string(),
                r.get("sha256")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .to_string(),
            );
            m.insert(
                "doi".to_string(),
                r.get("isbn_doi")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .to_string(),
            );
            m.insert(
                "url".to_string(),
                r.get("source_url")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .to_string(),
            );
            m.insert(
                "title".to_string(),
                r.get("title")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .to_string(),
            );
            m.insert(
                "author".to_string(),
                r.get("author")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .to_string(),
            );
            m.insert(
                "year".to_string(),
                r.get("year").map_or_default(vstr),
            );
            m.insert(
                "file_path".to_string(),
                r.get("file_path")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .to_string(),
            );
            out.insert(rid, m);
        }
    }
    out
}

fn dup_pairs(db: &Path) -> HashSet<(String, String)> {
    let mut s = HashSet::new();
    if let Ok(rows) = query_rows(
        db,
        "SELECT primary_reference_id, duplicate_reference_id FROM reference_duplicates",
    ) {
        for r in rows {
            let a = r
                .get("primary_reference_id")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string();
            let b = r
                .get("duplicate_reference_id")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string();
            s.insert((a.clone(), b.clone()));
            s.insert((b, a));
        }
    }
    s
}

// ── 树内状态扫描 ──────────────────────────────────────────────────────────────

struct TreeState {
    status: String,
    reason: String,
    closed_at: String,
    closed_ref: String,
    anchors: HashSet<String>,
    path: String,
}

fn scan_tree_state(root: &Path, outline: &Path, vol: Option<&str>) -> HashMap<String, TreeState> {
    let mut out = HashMap::new();
    let vol_re = Regex::new(r"^第(\d+)卷").unwrap();
    let anchor_re =
        Regex::new(r"<!--\s*(ROW_MINE|MAIL_INSIGHT|DOC_MINE|COMMIT_MINE):\s*([^>]+?)\s*-->")
            .unwrap();
    let fm_re = Regex::new(r"^(\w+):\s*(.*?)\s*$").unwrap();
    let mut dirs: Vec<PathBuf> = match fs::read_dir(outline) {
        Ok(rd) => rd
            .flatten()
            .map(|e| e.path())
            .filter(|p| p.is_dir())
            .collect(),
        Err(_) => return out,
    };
    dirs.sort();
    for d in dirs {
        let name = d.file_name().and_then(|s| s.to_str()).unwrap_or("");
        let caps = match vol_re.captures(name) {
            Some(c) => c,
            None => continue,
        };
        let vnum: u32 = caps[1].parse().unwrap_or(0);
        let v = format!("V{vnum:02}");
        if let Some(want) = vol
            && v != want
        {
            continue;
        }
        for p in walk_md(&d).unwrap_or_default() {
            let text = match fs::read(&p) {
                Ok(t) => String::from_utf8_lossy(&t).to_string(),
                Err(_) => continue,
            };
            if !text.starts_with("---") {
                continue;
            }
            let end = match text.get(3..).unwrap_or("").find("\n---") {
                Some(e) => (e).saturating_add(3),
                None => continue,
            };
            let mut fm: HashMap<String, String> = HashMap::new();
            for line in text.get(3..end).unwrap_or("").lines() {
                if let Some(mm) = fm_re.captures(line) {
                    fm.insert(mm[1].to_string(), mm[2].to_string());
                }
            }
            let chapter = fm.get("chapter").cloned().unwrap_or_default();
            let section = fm.get("section").cloned().unwrap_or_default();
            let subsection = fm.get("subsection").cloned().unwrap_or_default();
            if section.is_empty() || subsection.is_empty() {
                continue;
            }
            let sid = match format_sid(&v, &chapter, &section, &subsection) {
                Some(s) => s,
                None => continue,
            };
            let anchors: HashSet<String> = anchor_re
                .captures_iter(&text)
                .map(|c| format!("{}:{}", &c[1], c[2].trim()))
                .collect();
            out.insert(
                sid,
                TreeState {
                    status: fm.get("status").cloned().unwrap_or_default(),
                    reason: fm.get("resolution_reason").cloned().unwrap_or_default(),
                    closed_at: fm.get("closed_at").cloned().unwrap_or_default(),
                    closed_ref: fm.get("closed_ref").cloned().unwrap_or_default(),
                    anchors,
                    path: rel(root, &p),
                },
            );
        }
    }
    out
}

/// 构造小节 ID：Vxx.<chapter>.<section 末段>.<subsection 末段>。
fn format_sid(v: &str, chapter: &str, section: &str, subsection: &str) -> Option<String> {
    let ch: u32 = chapter.parse().ok()?;
    let sec_last = section.rsplit('.').next().unwrap_or("");
    let sub_last = subsection.rsplit('.').next().unwrap_or("");
    Some(format!("{v}.{ch}.{sec_last}.{sub_last}"))
}

// ── 判据核心 ──────────────────────────────────────────────────────────────────

fn check(outline: &Path, claim_db: &Path, ref_db: &Path, vol: Option<&str>) -> Vec<Finding> {
    let mut f: Vec<Finding> = Vec::new();
    let mut add = |code: &str, level: &str, msg: String, f: &mut Vec<Finding>| {
        f.push(Finding {
            code: code.to_string(),
            level: level.to_string(),
            msg,
        });
    };

    // D1：例外台账 + 补证台账
    let exc_dir = outline.join("映射").join("design").join("exceptions");
    let sup_dir = outline.join("映射").join("design").join("supplement");
    let mut exc_files = sorted_tsv(&exc_dir);
    let mut sup_files = sorted_tsv(&sup_dir);
    if let Some(w) = vol {
        exc_files.retain(|p| p.file_stem().and_then(|s| s.to_str()) == Some(w));
        sup_files.retain(|p| p.file_stem().and_then(|s| s.to_str()) == Some(w));
    }
    let mut sup_index: HashMap<String, HashMap<String, String>> = HashMap::new();
    for p in &sup_files {
        for row in read_tsv(p) {
            let sid = row
                .get("subsection_id")
                .cloned()
                .unwrap_or_default()
                .trim()
                .to_string();
            if !sid.is_empty() {
                sup_index.insert(sid, row);
            }
        }
    }
    let mut total_exc = 0usize;
    let mut exc_index: HashMap<String, HashMap<String, String>> = HashMap::new();
    for p in &exc_files {
        let pname = p
            .file_name()
            .and_then(|s| s.to_str())
            .unwrap_or("")
            .to_string();
        for row in read_tsv(p) {
            total_exc = (total_exc).saturating_add(1);
            let sid = row
                .get("subsection_id")
                .cloned()
                .unwrap_or_default()
                .trim()
                .to_string();
            let st = row
                .get("status")
                .cloned()
                .unwrap_or_default()
                .trim()
                .to_string();
            let rk = row
                .get("resolution_kind")
                .cloned()
                .unwrap_or_default()
                .trim()
                .to_string();
            let rr = row
                .get("resolution_ref")
                .cloned()
                .unwrap_or_default()
                .trim()
                .to_string();
            if !sid.is_empty() {
                exc_index.insert(sid.clone(), row);
            }
            if !STATUS_OK.contains(&st.as_str()) {
                add(
                    "D1",
                    "FAIL",
                    format!("{}:{} status 非法 {}", pname, sid, rq(&st)),
                    &mut f,
                );
                continue;
            }
            let mut rk = rk;
            if !rk.is_empty() && !RESOLUTION_KIND_OK.contains(&rk.as_str()) {
                add(
                    "D1",
                    "FAIL",
                    format!("{}:{} resolution_kind 非法 {}", pname, sid, rq(&rk)),
                    &mut f,
                );
                continue;
            }
            if st == "supplemented" {
                if rk.is_empty() {
                    rk = if sup_index.contains_key(&sid) {
                        "doc_mine"
                    } else {
                        "row_mine"
                    }
                    .to_string();
                }
                if rk == "doc_mine" {
                    match sup_index.get(&sid) {
                        None => add(
                            "D1",
                            "FAIL",
                            format!("{pname}:{sid} doc_mine 但补证台账无记录"),
                            &mut f,
                        ),
                        Some(s) => {
                            if s.get("ref_id").is_none_or(|x| x.trim().is_empty()) {
                                add(
                                    "D1",
                                    "FAIL",
                                    format!("{pname}:{sid} 补证台账 ref_id 为空"),
                                    &mut f,
                                );
                            }
                            if s.get("claim_id")
                                .is_none_or(|x| x.trim().is_empty())
                            {
                                add(
                                    "D1",
                                    "FAIL",
                                    format!("{pname}:{sid} 补证台账 claim_id 为空"),
                                    &mut f,
                                );
                            }
                        }
                    }
                } else if (rk == "row_mine" || rk == "commit_mine" || rk == "structure")
                    && rr.is_empty()
                {
                    add(
                        "D1",
                        "FAIL",
                        format!("{pname}:{sid} {rk} 但 resolution_ref 为空"),
                        &mut f,
                    );
                }
            } else if st == "unresolvable" {
                if rk.is_empty() {
                    rk = "exhausted".to_string();
                }
                if rk != "exhausted" {
                    add(
                        "D1",
                        "FAIL",
                        format!(
                            "{}:{} unresolvable 但 resolution_kind={}",
                            pname,
                            sid,
                            rq(&rk)
                        ),
                        &mut f,
                    );
                }
            } else if (st == "open" || st == "claimed") && !rk.is_empty() && rk != "none" {
                add(
                    "D1",
                    "FAIL",
                    format!("{}:{} {} 但 resolution_kind={}", pname, sid, st, rq(&rk)),
                    &mut f,
                );
            }
        }
    }

    // D2：块形 + CID 库内校验
    let (blocks, bad) = scan_blocks(outline, outline);
    for b in bad {
        add("D2", "FAIL", b, &mut f);
    }
    for b in blocks.iter().filter(|b| !b.shape_ok) {
        add(
            "D2",
            "FAIL",
            format!(
                "{}:{} 块形不合规（须恰好 5 行且抬头行匹配）",
                b.file, b.line
            ),
            &mut f,
        );
    }
    let live: Vec<&Block> = blocks.iter().filter(|b| b.shape_ok).collect();
    let mut cids: Vec<String> = live.iter().filter_map(|b| b.cid.clone()).collect();
    cids.sort();
    cids.dedup();
    let claims = query_claims(claim_db, &cids);

    let mut ref_ids_early: Vec<String> = live.iter().map(|b| b.ref_id.clone()).collect();
    ref_ids_early.sort();
    ref_ids_early.dedup();
    let refs = ref_rows(ref_db, &ref_ids_early);

    let disc_re = Regex::new(r"引文按 (L[1-5]) 纪律：").unwrap();
    // 新口径（2026-12-14）：第 4 行只标「等级：Lx」。
    let lv_re = Regex::new(r"等级：(L[1-5])").unwrap();
    for b in &live {
        let where_ = format!("{}:{}", b.file, b.line);
        let head = b.head.clone().unwrap_or_default();
        if MAIL_HEADS.contains(&head.as_str()) {
            add(
                "D2",
                "FAIL",
                format!("{where_} 补证块套用邮件抬头 {head}"),
                &mut f,
            );
            continue;
        }
        let rows_opt = claims.get(&b.cid.clone().unwrap_or_default());
        match rows_opt.and_then(|v| v.first()) {
            None => add(
                "D2",
                "FAIL",
                format!(
                    "{} CID {} 在 claim 库不存在",
                    where_,
                    b.cid.clone().unwrap_or_default()
                ),
                &mut f,
            ),
            Some(c) => {
                let rows: &[HashMap<String, Option<String>>] =
                    rows_opt.map(Vec::as_slice).unwrap_or(&[]);
                let status_opt = c.get("status").cloned().flatten();
                if status_opt.is_none() {
                    add(
                        "D2",
                        "FAIL",
                        format!(
                            "{} CID {} 在 claim 库不存在",
                            where_,
                            b.cid.clone().unwrap_or_default()
                        ),
                        &mut f,
                    );
                    continue;
                }
                let status_s = status_opt.as_deref().unwrap_or("");
                if status_s != "supported" {
                    add(
                        "D2",
                        "FAIL",
                        format!(
                            "{} CID {} status={}（须 supported）",
                            where_,
                            b.cid.clone().unwrap_or_default(),
                            status_s
                        ),
                        &mut f,
                    );
                }
                let lv = b.lv.clone().unwrap_or_default();
                let level_val = c.get("level").cloned().flatten();
                if level_val.as_deref().unwrap_or("") != lv {
                    add(
                        "D2",
                        "FAIL",
                        format!(
                            "{} 块头等级 {} ≠ 库内 {}",
                            where_,
                            lv,
                            plain(level_val.as_ref())
                        ),
                        &mut f,
                    );
                }
                // source_type → 抬头：多源 claim 下任一行映射到块头抬头即通过。
                let stypes: Vec<Option<String>> = rows
                    .iter()
                    .map(|r| r.get("source_type").cloned().flatten())
                    .collect();
                let mapped: Vec<&str> = stypes
                    .iter()
                    .filter_map(|s| head_map(s.as_deref().unwrap_or("")))
                    .collect();
                if mapped.contains(&head.as_str()) {
                    // 通过
                } else if let Some(want) = mapped.first() {
                    add(
                        "D2",
                        "FAIL",
                        format!("{where_} 抬头 {head} ≠ 表定 {want}"),
                        &mut f,
                    );
                } else {
                    add(
                        "D2",
                        "FAIL",
                        format!(
                            "{} source_type={} 不在抬头表内",
                            where_,
                            repr_opt(stypes.first().and_then(|s| s.as_ref()))
                        ),
                        &mut f,
                    );
                }
                let line4 = b.line4.clone().unwrap_or_default();
                // 2026-12-14 ykla 令：第 4 行只标「等级：Lx」两字，原「引文按 LV 纪律：<中段>，
                // 具体结论仍须回核…」整段废止。判据改为：必含「等级：Lx」且与块头等级一致；
                // 另反向禁止旧纪律串残留（存量改造期防回潮）。
                match lv_re.captures(&line4) {
                    None => add(
                        "D2",
                        "FAIL",
                        format!("{where_} 第 4 行缺「等级：Lx」标注"),
                        &mut f,
                    ),
                    Some(dm) => {
                        if dm[1] != lv {
                            add(
                                "D2",
                                "FAIL",
                                format!("{} 第 4 行等级 {} ≠ 块头 {}", where_, &dm[1], lv),
                                &mut f,
                            );
                        }
                    }
                }
                if let Some(old) = disc_re.captures(&line4) {
                    add(
                        "D2",
                        "FAIL",
                        format!(
                            "{} 第 4 行残留旧纪律串（{}），应改为「等级：{}」",
                            where_, &old[1], &old[1]
                        ),
                        &mut f,
                    );
                }
                let banned_nz = c
                    .get("banned_nz")
                    .and_then(|v| v.as_deref())
                    .is_some_and(|s| s == "1");
                if banned_nz {
                    add(
                        "D3",
                        "FAIL",
                        format!(
                            "{} CID {} 来源 banned_source={}",
                            where_,
                            b.cid.clone().unwrap_or_default(),
                            plain(c.get("banned").and_then(|v| v.as_ref()))
                        ),
                        &mut f,
                    );
                }
                let fp = refs
                    .get(&b.ref_id)
                    .and_then(|r| r.get("file_path"))
                    .cloned()
                    .unwrap_or_default();
                let url = c.get("url").cloned().flatten().unwrap_or_default();
                if url.trim().is_empty() && fp.trim().is_empty() {
                    add(
                        "D3",
                        "FAIL",
                        format!(
                            "{} CID {} provenance_url 与 references.file_path 均为空",
                            where_,
                            b.cid.clone().unwrap_or_default()
                        ),
                        &mut f,
                    );
                }
                // D3 三判据：任一行同时满足 source_id／namespace／local_pk 即通过。
                let want_sid = format!("SRC-ref:{}", b.ref_id);
                let row_ok = rows.iter().any(|r| {
                    r.get("source_id").cloned().flatten().as_deref() == Some(want_sid.as_str())
                        && r.get("namespace").cloned().flatten().as_deref() == Some("ref")
                        && r.get("local_pk").cloned().flatten().as_deref()
                            == Some(b.ref_id.as_str())
                });
                if !row_ok {
                    let sid_v = c.get("source_id").cloned().flatten();
                    add(
                        "D3",
                        "FAIL",
                        format!(
                            "{} raw_source.source_id={} 应为 SRC-ref:{}",
                            where_,
                            repr_opt(sid_v.as_ref()),
                            b.ref_id
                        ),
                        &mut f,
                    );
                    let ns_v = c.get("namespace").cloned().flatten();
                    if ns_v.as_deref().unwrap_or("") != "ref" {
                        add(
                            "D3",
                            "FAIL",
                            format!(
                                "{} raw_source.namespace={} 应为 ref",
                                where_,
                                repr_opt(ns_v.as_ref())
                            ),
                            &mut f,
                        );
                    }
                    let pk_v = c.get("local_pk").cloned().flatten();
                    add(
                        "D3",
                        "FAIL",
                        format!(
                            "{} raw_source.local_pk={} 应为 {}",
                            where_,
                            repr_opt(pk_v.as_ref()),
                            b.ref_id
                        ),
                        &mut f,
                    );
                }
            }
        }
    }

    for rid in &ref_ids_early {
        if !refs.contains_key(rid) {
            add(
                "D3",
                "FAIL",
                format!("ref{rid} 不在 references 表"),
                &mut f,
            );
        }
    }

    check_d4(&mut f, &refs, ref_db, &ref_ids_early, &mut add);
    check_d5(outline, &mut f);
    check_d6(
        &mut f, &exc_index, &sup_index, outline, vol, total_exc, &mut add,
    );

    f.push(Finding {
        code: "INFO".to_string(),
        level: "INFO".to_string(),
        msg: format!(
            "扫描：例外 {} 行／补证台账 {} 行／DOC_MINE 块 {} 个（合规 {}）／含块小节 {} 个",
            total_exc,
            sup_index.len(),
            blocks.len(),
            live.len(),
            blocks
                .iter()
                .map(|b| b.file.clone())
                .collect::<HashSet<_>>()
                .len()
        ),
    });
    f
}

fn sorted_tsv(dir: &Path) -> Vec<PathBuf> {
    let mut out: Vec<PathBuf> = match fs::read_dir(dir) {
        Ok(rd) => rd
            .flatten()
            .map(|e| e.path())
            .filter(|p| {
                p.extension().and_then(|s| s.to_str()) == Some("tsv")
                    && p.file_name()
                        .and_then(|s| s.to_str())
                        .is_some_and(|n| n.starts_with('V'))
            })
            .collect(),
        Err(_) => return Vec::new(),
    };
    out.sort();
    out
}

fn doi_norm(d: &str) -> String {
    let d = d.trim().to_lowercase();
    let re = Regex::new(r"^(https?://(dx\.)?doi\.org/|doi:)").unwrap();
    re.replace_all(&d, "").to_string()
}

#[expect(
    clippy::many_single_char_names,
    reason = "局部变量对应算法步骤，重命名反而降低可读性"
)]
fn check_d4(
    f: &mut Vec<Finding>,
    refs: &HashMap<String, HashMap<String, String>>,
    ref_db: &Path,
    all_ids: &[String],
    add: &mut impl FnMut(&str, &str, String, &mut Vec<Finding>),
) {
    if refs.is_empty() {
        return;
    }
    let pairs = dup_pairs(ref_db);
    // 分组表由“references 全表”构建（与 Python 一致），仅对被引用的 all_ids 报告。
    let full = query_rows(
        ref_db,
        "select id, sha256, isbn_doi, source_url, title, author, year from \"references\"",
    )
    .unwrap_or_default();
    let mut by_hash: HashMap<String, Vec<String>> = HashMap::new();
    let mut by_doi: HashMap<String, Vec<String>> = HashMap::new();
    let mut by_url: HashMap<String, Vec<String>> = HashMap::new();
    let mut by_tri: HashMap<String, Vec<String>> = HashMap::new();
    for r in &full {
        let rid = r
            .get("id")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        let h = r
            .get("sha256")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .trim()
            .to_lowercase();
        let d = doi_norm(r.get("isbn_doi").and_then(|v| v.as_str()).unwrap_or(""));
        let u = norm_url(r.get("source_url").and_then(|v| v.as_str()).unwrap_or(""));
        let t = format!(
            "{}|{}|{}",
            norm_title(r.get("title").and_then(|v| v.as_str()).unwrap_or("")),
            surname(r.get("author").and_then(|v| v.as_str()).unwrap_or("")),
            r.get("year").map_or_default(vstr).trim()
        );
        if !h.is_empty() {
            by_hash.entry(h).or_default().push(rid.clone());
        }
        if !d.is_empty() {
            by_doi.entry(d).or_default().push(rid.clone());
        }
        if !u.is_empty() {
            by_url.entry(u).or_default().push(rid.clone());
        }
        if !t.trim_matches('|').trim().is_empty() {
            by_tri.entry(t).or_default().push(rid.clone());
        }
    }
    for rid in all_ids {
        let r = match refs.get(rid) {
            Some(r) => r,
            None => continue,
        };
        let sha = r
            .get("sha256")
            .cloned()
            .unwrap_or_default()
            .trim()
            .to_lowercase();
        let tri_key = format!(
            "{}|{}|{}",
            norm_title(r.get("title").map_or("", String::as_str)),
            surname(r.get("author").map_or("", String::as_str)),
            r.get("year").map_or("", String::as_str).trim()
        );
        let doi = doi_norm(r.get("doi").map_or("", String::as_str));
        let url = norm_url(r.get("url").map_or("", String::as_str));
        let checks: Vec<(&str, Vec<String>, bool)> = vec![
            (
                "sha256",
                by_hash.get(&sha).cloned().unwrap_or_default(),
                true,
            ),
            (
                "isbn_doi",
                by_doi.get(&doi).cloned().unwrap_or_default(),
                true,
            ),
            (
                "source_url",
                by_url.get(&url).cloned().unwrap_or_default(),
                false,
            ),
            (
                "三元组",
                by_tri.get(&tri_key).cloned().unwrap_or_default(),
                true,
            ),
        ];
        for (key, ids, is_strong) in checks {
            if ids.len() <= 1 {
                continue;
            }
            let others: Vec<String> = ids.iter().filter(|x| *x != rid).cloned().collect();
            if others.is_empty() {
                continue;
            }
            if others
                .iter()
                .all(|o| pairs.contains(&(rid.clone(), o.clone())))
            {
                continue;
            }
            if key == "source_url" {
                // source_url 是弱键：同一集合页／发行页下常有多篇不同文献。
                // 仅当与共享 URL 的对方也共享 sha256 或三元组（即确属同一作品）才判 FAIL，
                // 否则只 WARN 待人工判读。避免「已登记的强重复对」连坐无关的 URL 共享。
                // 只看**未登记**的对方：已登记的强重复对不应连坐无关的 URL 共享。
                let any_strong = others
                    .iter()
                    .filter(|o| !pairs.contains(&(rid.clone(), (*o).clone())))
                    .any(|o| {
                        by_hash.get(&sha).is_some_and(|v| v.contains(o))
                            || by_tri.get(&tri_key).is_some_and(|v| v.contains(o))
                    });
                if !any_strong {
                    add(
                        "D4",
                        "WARN",
                        format!(
                            "ref{} source_url 与 {} 重合但同一对不共享 sha256／三元组（集合页 URL？须人工判读）",
                            rid,
                            others.iter().take(5).cloned().collect::<Vec<_>>().join(",")
                        ),
                        f,
                    );
                    continue;
                }
            }
            add(
                "D4",
                "FAIL",
                format!(
                    "ref{} 四键 {} 与 {} 重合且未在 reference_duplicates 登记",
                    rid,
                    key,
                    others.iter().take(5).cloned().collect::<Vec<_>>().join(",")
                ),
                f,
            );
            let _ = is_strong;
        }
    }
}

fn check_d5(outline: &Path, f: &mut Vec<Finding>) {
    let row_re = Regex::new(r"<!-- ROW_MINE: [A-Za-z0-9_.\-]+\.messages\.\d+ -->").unwrap();
    let doc_re = Regex::new(r"<!-- DOC_MINE:").unwrap();
    for p in walk_md(outline).unwrap_or_default() {
        let text = match fs::read(&p) {
            Ok(t) => String::from_utf8_lossy(&t).to_string(),
            Err(_) => continue,
        };
        let nd = doc_re.find_iter(&text).count();
        if nd == 0 {
            continue;
        }
        let nr = row_re.find_iter(&text).count();
        let size = fs::metadata(&p).map_or(0, |m| usize::try_from(m.len()).unwrap_or_default());
        let path = rel(outline, &p);
        if (nd).saturating_add(nr) > MAX_BLOCKS {
            f.push(Finding {
                code: "D5".into(),
                level: "FAIL".into(),
                msg: format!("{} 块数 {} > {}", path, (nd).saturating_add(nr), MAX_BLOCKS),
            });
        }
        if size > MAX_BYTES {
            f.push(Finding {
                code: "D5".into(),
                level: "FAIL".into(),
                msg: format!("{path} 字节 {size} > {MAX_BYTES}"),
            });
        }
    }
}

fn check_d6(
    f: &mut Vec<Finding>,
    exc_index: &HashMap<String, HashMap<String, String>>,
    sup_index: &HashMap<String, HashMap<String, String>>,
    outline: &Path,
    _vol: Option<&str>,
    _total_exc: usize,
    add: &mut impl FnMut(&str, &str, String, &mut Vec<Finding>),
) {
    let states = scan_tree_state(outline, outline, _vol);
    for (sid, st) in &states {
        let state_status = st.status.clone();
        if !TREE_STATUS_OK.contains(&state_status.as_str()) {
            add(
                "D6",
                "FAIL",
                format!("{} status 非法 {}", st.path, rq(&state_status)),
                f,
            );
            continue;
        }
        let row = exc_index.get(sid);
        if state_status == "skeleton" {
            match row {
                None => add(
                    "D6",
                    "FAIL",
                    format!("{sid} skeleton 但缺证台账无对应行"),
                    f,
                ),
                Some(r) => {
                    let st_val = r.get("status").cloned().unwrap_or_default();
                    if st_val != "open" && st_val != "claimed" {
                        add(
                            "D6",
                            "FAIL",
                            format!("{} skeleton 但台账 status={}", sid, rq(&st_val)),
                            f,
                        );
                    }
                }
            }
        } else if state_status == "closed" {
            if !CLOSED_REASON_OK.contains(&st.reason.as_str()) {
                add(
                    "D6",
                    "FAIL",
                    format!("{} closed 但 resolution_reason={}", sid, rq(&st.reason)),
                    f,
                );
            }
            if st.closed_at.is_empty() || st.closed_ref.is_empty() {
                add(
                    "D6",
                    "FAIL",
                    format!("{sid} closed 缺 closed_at／closed_ref"),
                    f,
                );
            }
            if st.reason == "unresolvable" {
                match row {
                    None => add(
                        "D6",
                        "FAIL",
                        format!("{sid} closed/unresolvable 但台账未记 unresolvable"),
                        f,
                    ),
                    Some(r) => {
                        if r.get("status").map_or("", String::as_str) != "unresolvable" {
                            add(
                                "D6",
                                "FAIL",
                                format!("{sid} closed/unresolvable 但台账未记 unresolvable"),
                                f,
                            );
                        }
                    }
                }
            }
        } else if state_status == "filled"
            && let Some(r) = row
            && r.get("status").map_or("", String::as_str) != "supplemented"
        {
            add(
                "D6",
                "FAIL",
                format!(
                    "{} filled 但台账 status={}",
                    sid,
                    rq(r.get("status").map_or("", String::as_str))
                ),
                f,
            );
        }
    }
    for (sid, row) in exc_index {
        let state_status = row
            .get("status")
            .cloned()
            .unwrap_or_default()
            .trim()
            .to_string();
        let kind_raw = row
            .get("resolution_kind")
            .cloned()
            .unwrap_or_default()
            .trim()
            .to_string();
        let rref = row
            .get("resolution_ref")
            .cloned()
            .unwrap_or_default()
            .trim()
            .to_string();
        let st = states.get(sid);
        if state_status == "open" || state_status == "claimed" {
            if let Some(st) = st
                && st.status != "skeleton"
            {
                add(
                    "D6",
                    "FAIL",
                    format!("{} 台账 {} 但树 status={}", sid, state_status, rq(&st.status)),
                    f,
                );
            }
        } else if state_status == "supplemented" {
            let mut kind = kind_raw;
            if kind.is_empty() {
                kind = if sup_index.contains_key(sid) {
                    "doc_mine"
                } else {
                    "row_mine"
                }
                .to_string();
            }
            if kind == "structure" {
                if rref.is_empty() {
                    add(
                        "D6",
                        "FAIL",
                        format!("{sid} structure 缺 resolution_ref"),
                        f,
                    );
                }
                if let Some(st) = st
                    && st.status != "closed"
                {
                    add(
                        "D6",
                        "FAIL",
                        format!("{} structure 但树 status={}", sid, rq(&st.status)),
                        f,
                    );
                }
                continue;
            }
            match st {
                None => add(
                    "D6",
                    "FAIL",
                    format!("{sid} 台账 supplemented 但树内无该小节"),
                    f,
                ),
                Some(st) => {
                    if st.status != "filled" {
                        add(
                            "D6",
                            "FAIL",
                            format!("{} 台账 supplemented 但树 status={}", sid, rq(&st.status)),
                            f,
                        );
                    }
                    if kind == "row_mine" || kind == "commit_mine" {
                        if rref.is_empty() {
                            add(
                                "D6",
                                "FAIL",
                                format!("{sid} {kind} 缺 resolution_ref"),
                                f,
                            );
                        } else if !st.anchors.contains(&rref) {
                            add(
                                "D6",
                                "FAIL",
                                format!("{} resolution_ref={} 树内无对应块锚", sid, rq(&rref)),
                                f,
                            );
                        }
                    } else if kind != "doc_mine" {
                        add(
                            "D6",
                            "FAIL",
                            format!("{} resolution_kind 非法 {}", sid, rq(&kind)),
                            f,
                        );
                    }
                }
            }
        } else if state_status == "unresolvable" {
            match st {
                None => add(
                    "D6",
                    "FAIL",
                    format!("{sid} 台账 unresolvable 但树未 closed/unresolvable"),
                    f,
                ),
                Some(st) => {
                    if st.status != "closed" || st.reason != "unresolvable" {
                        add(
                            "D6",
                            "FAIL",
                            format!("{sid} 台账 unresolvable 但树未 closed/unresolvable"),
                            f,
                        );
                    }
                }
            }
        }
    }
}

// ── 自检 ──────────────────────────────────────────────────────────────────────

fn block(cid: &str, lv: &str, head: &str, ref_id: &str) -> String {
    format!(
        "<!-- DOC_MINE: ref{ref_id}#3 -->\n**{head}**（证据等级：{lv}，来源：`historical_claims.duckdb.claim.{cid}`；2026-11-12 V37 补证批 b003）\n\n1993 年该文档记载了接口的初始形态，可与同期提交记录对照。引文出处：Test Doc. 1993.；等级：{lv}。\n\n"
    )
}

fn selftest() -> Result<ExitCode> {
    let tmp = std::env::temp_dir().join(format!("supchain_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    let mut ok = 0usize;
    let total = 12usize;

    // 每个用例：建目录/台账/夹具库，跑 check，断言 FAIL 码。
    struct Case<'a> {
        name: &'a str,
        blocks: String,
        exc: Vec<&'a str>,
        sup: Vec<&'a str>,
        claims: Vec<(&'a str, &'a str, &'a str, &'a str, &'a str, i64, &'a str)>,
        refs: Vec<(
            &'a str,
            &'a str,
            &'a str,
            &'a str,
            &'a str,
            &'a str,
            &'a str,
        )>,
        want: Option<&'a str>,
        tree_status: &'a str,
    }

    let sha_a = "a".repeat(64);
    let sha_b = "b".repeat(64);
    let sha_c = "c".repeat(64);
    let cases = vec![
        Case {
            name: "pos_basic",
            blocks: block("CL-RM-000001", "L4", "官方文档", "2511"),
            exc: vec![
                "V37.1.1.1\tcorpus_gap\tr\tp\tsupplemented\tdoc_mine\tref:2511\tCL-RM-000001\t2026-11-09\tgit",
            ],
            sup: vec![
                "V37.1.1.1\tcorpus_gap\t2511\tCL-RM-000001\tofficial_doc\tprimary\tD1\tb001\tsupplemented\t",
            ],
            claims: vec![(
                "CL-RM-000001",
                "L4",
                "supported",
                "official_doc",
                "https://example.org/a",
                0,
                "2511",
            )],
            refs: vec![(
                "2511",
                &sha_a,
                "",
                "https://example.org/a",
                "Test Doc",
                "Doe",
                "1993",
            )],
            want: None,
            tree_status: "filled",
        },
        Case {
            name: "pos_legacy_cid",
            blocks: block("CL-3-061", "L3", "官方文档", "2511"),
            exc: vec![
                "V37.1.1.1\tcorpus_gap\tr\tp\tsupplemented\tdoc_mine\tref:2511\tCL-3-061\t2026-11-09\tgit",
            ],
            sup: vec![
                "V37.1.1.1\tcorpus_gap\t2511\tCL-3-061\tofficial_doc\tprimary\tD1\tb002\tsupplemented\t",
            ],
            claims: vec![(
                "CL-3-061",
                "L3",
                "supported",
                "official_doc",
                "https://example.org/a",
                0,
                "2511",
            )],
            refs: vec![(
                "2511",
                &sha_a,
                "",
                "https://example.org/a",
                "Test Doc",
                "Doe",
                "1993",
            )],
            want: None,
            tree_status: "filled",
        },
        Case {
            name: "neg_level",
            blocks: block("CL-RM-000001", "L3", "官方文档", "2511"),
            exc: vec![
                "V37.1.1.1\tcorpus_gap\tr\tp\tsupplemented\tdoc_mine\tref:2511\tCL-RM-000001\t2026-11-09\tgit",
            ],
            sup: vec![
                "V37.1.1.1\tcorpus_gap\t2511\tCL-RM-000001\tofficial_doc\tprimary\tD1\tb001\tsupplemented\t",
            ],
            claims: vec![(
                "CL-RM-000001",
                "L4",
                "supported",
                "official_doc",
                "https://example.org/a",
                0,
                "2511",
            )],
            refs: vec![(
                "2511",
                &sha_a,
                "",
                "https://example.org/a",
                "Test Doc",
                "Doe",
                "1993",
            )],
            want: Some("D2"),
            tree_status: "filled",
        },
        Case {
            name: "neg_cid",
            blocks: block("CL-RM-000999", "L4", "官方文档", "2511"),
            exc: vec![
                "V37.1.1.1\tcorpus_gap\tr\tp\tsupplemented\tdoc_mine\tref:2511\tCL-RM-000001\t2026-11-09\tgit",
            ],
            sup: vec![
                "V37.1.1.1\tcorpus_gap\t2511\tCL-RM-000001\tofficial_doc\tprimary\tD1\tb001\tsupplemented\t",
            ],
            claims: vec![(
                "CL-RM-000001",
                "L4",
                "supported",
                "official_doc",
                "https://example.org/a",
                0,
                "2511",
            )],
            refs: vec![(
                "2511",
                &sha_a,
                "",
                "https://example.org/a",
                "Test Doc",
                "Doe",
                "1993",
            )],
            want: Some("D2"),
            tree_status: "filled",
        },
        Case {
            name: "neg_mailhead",
            blocks: block("CL-RM-000001", "L4", "当事人自述", "2511"),
            exc: vec![
                "V37.1.1.1\tcorpus_gap\tr\tp\tsupplemented\tdoc_mine\tref:2511\tCL-RM-000001\t2026-11-09\tgit",
            ],
            sup: vec![
                "V37.1.1.1\tcorpus_gap\t2511\tCL-RM-000001\tofficial_doc\tprimary\tD1\tb001\tsupplemented\t",
            ],
            claims: vec![(
                "CL-RM-000001",
                "L4",
                "supported",
                "official_doc",
                "https://example.org/a",
                0,
                "2511",
            )],
            refs: vec![(
                "2511",
                &sha_a,
                "",
                "https://example.org/a",
                "Test Doc",
                "Doe",
                "1993",
            )],
            want: Some("D2"),
            tree_status: "filled",
        },
        Case {
            name: "neg_d1",
            blocks: block("CL-RM-000001", "L4", "官方文档", "2511"),
            exc: vec![
                "V37.1.1.1\tcorpus_gap\tr\tp\tsupplemented\tdoc_mine\tref:2511\tCL-RM-000001\t2026-11-09\tgit",
            ],
            sup: vec![],
            claims: vec![(
                "CL-RM-000001",
                "L4",
                "supported",
                "official_doc",
                "https://example.org/a",
                0,
                "2511",
            )],
            refs: vec![(
                "2511",
                &sha_a,
                "",
                "https://example.org/a",
                "Test Doc",
                "Doe",
                "1993",
            )],
            want: Some("D1"),
            tree_status: "filled",
        },
        Case {
            name: "neg_d4",
            blocks: block("CL-RM-000001", "L4", "官方文档", "2511"),
            exc: vec![
                "V37.1.1.1\tcorpus_gap\tr\tp\tsupplemented\tdoc_mine\tref:2511\tCL-RM-000001\t2026-11-09\tgit",
            ],
            sup: vec![
                "V37.1.1.1\tcorpus_gap\t2511\tCL-RM-000001\tofficial_doc\tprimary\tD1\tb001\tsupplemented\t",
            ],
            claims: vec![(
                "CL-RM-000001",
                "L4",
                "supported",
                "official_doc",
                "https://example.org/a",
                0,
                "2511",
            )],
            refs: vec![
                (
                    "2511",
                    &sha_a,
                    "",
                    "https://example.org/a",
                    "Test Doc",
                    "Doe",
                    "1993",
                ),
                (
                    "2512",
                    &sha_b,
                    "",
                    "https://example.org/a/",
                    "Test Doc",
                    "Doe",
                    "1993",
                ),
            ],
            want: Some("D4"),
            tree_status: "filled",
        },
        Case {
            name: "pos_series_url",
            blocks: block("CL-RM-000001", "L4", "官方文档", "2511"),
            exc: vec![
                "V37.1.1.1\tcorpus_gap\tr\tp\tsupplemented\tdoc_mine\tref:2511\tCL-RM-000001\t2026-11-09\tgit",
            ],
            sup: vec![
                "V37.1.1.1\tcorpus_gap\t2511\tCL-RM-000001\tofficial_doc\tprimary\tD1\tb001\tsupplemented\t",
            ],
            claims: vec![(
                "CL-RM-000001",
                "L4",
                "supported",
                "official_doc",
                "https://example.org/a",
                0,
                "2511",
            )],
            refs: vec![
                (
                    "2511",
                    &sha_a,
                    "",
                    "https://example.org/a",
                    "Test Doc",
                    "Doe",
                    "1993",
                ),
                (
                    "2513",
                    &sha_c,
                    "",
                    "https://example.org/a",
                    "Series Vol 2",
                    "Smith",
                    "1978",
                ),
            ],
            want: None,
            tree_status: "filled",
        },
        Case {
            name: "neg_d5",
            blocks: block("CL-RM-000001", "L4", "官方文档", "2511").repeat(13),
            exc: vec![
                "V37.1.1.1\tcorpus_gap\tr\tp\tsupplemented\tdoc_mine\tref:2511\tCL-RM-000001\t2026-11-09\tgit",
            ],
            sup: vec![
                "V37.1.1.1\tcorpus_gap\t2511\tCL-RM-000001\tofficial_doc\tprimary\tD1\tb001\tsupplemented\t",
            ],
            claims: vec![(
                "CL-RM-000001",
                "L4",
                "supported",
                "official_doc",
                "https://example.org/a",
                0,
                "2511",
            )],
            refs: vec![(
                "2511",
                &sha_a,
                "",
                "https://example.org/a",
                "Test Doc",
                "Doe",
                "1993",
            )],
            want: Some("D5"),
            tree_status: "filled",
        },
        Case {
            name: "neg_d3",
            blocks: block("CL-RM-000001", "L4", "官方文档", "2511"),
            exc: vec![
                "V37.1.1.1\tcorpus_gap\tr\tp\tsupplemented\tdoc_mine\tref:2511\tCL-RM-000001\t2026-11-09\tgit",
            ],
            sup: vec![
                "V37.1.1.1\tcorpus_gap\t2511\tCL-RM-000001\tofficial_doc\tprimary\tD1\tb001\tsupplemented\t",
            ],
            claims: vec![(
                "CL-RM-000001",
                "L4",
                "supported",
                "official_doc",
                "https://example.org/a",
                1,
                "2511",
            )],
            refs: vec![(
                "2511",
                &sha_a,
                "",
                "https://example.org/a",
                "Test Doc",
                "Doe",
                "1993",
            )],
            want: Some("D3"),
            tree_status: "filled",
        },
        Case {
            name: "neg_d6_skel",
            blocks: block("CL-RM-000001", "L4", "官方文档", "2511"),
            exc: vec![],
            sup: vec![],
            claims: vec![(
                "CL-RM-000001",
                "L4",
                "supported",
                "official_doc",
                "https://example.org/a",
                0,
                "2511",
            )],
            refs: vec![(
                "2511",
                &sha_a,
                "",
                "https://example.org/a",
                "Test Doc",
                "Doe",
                "1993",
            )],
            want: Some("D6"),
            tree_status: "skeleton",
        },
        Case {
            name: "neg_d6_closed",
            blocks: block("CL-RM-000001", "L4", "官方文档", "2511"),
            exc: vec![],
            sup: vec![],
            claims: vec![(
                "CL-RM-000001",
                "L4",
                "supported",
                "official_doc",
                "https://example.org/a",
                0,
                "2511",
            )],
            refs: vec![(
                "2511",
                &sha_a,
                "",
                "https://example.org/a",
                "Test Doc",
                "Doe",
                "1993",
            )],
            want: Some("D6"),
            tree_status: "closed",
        },
    ];

    for c in &cases {
        let base = tmp.join(c.name);
        fs::create_dir_all(base.join("映射/design/exceptions")).unwrap();
        fs::create_dir_all(base.join("映射/design/supplement")).unwrap();
        fs::create_dir_all(base.join("第37卷-T/sub")).unwrap();
        let exc_hdr = "subsection_id\tkind\treason\tproposal\tstatus\tresolution_kind\tresolution_ref\tresolution_claim_id\tregistered_date\tdate_src\n";
        let mut exc_body = String::new();
        for r in &c.exc {
            exc_body.push_str(r);
            exc_body.push('\n');
        }
        fs::write(
            base.join("映射/design/exceptions/V37.tsv"),
            format!("{exc_hdr}{exc_body}"),
        )
        .unwrap();
        let sup_hdr = "subsection_id\tkind\tref_id\tclaim_id\tsource_type\tterrier\tblock_type\tbatch\tstatus\tnote\n";
        let mut sup_body = String::new();
        for r in &c.sup {
            sup_body.push_str(r);
            sup_body.push('\n');
        }
        fs::write(
            base.join("映射/design/supplement/V37.tsv"),
            format!("{sup_hdr}{sup_body}"),
        )
        .unwrap();
        let mut fm = format!(
            "---\nstatus: {}\nvolume: 37\nchapter: 1\nsection: 1.1\nsubsection: 1.1.1\nthesis: 测试\n",
            c.tree_status
        );
        if c.tree_status == "closed" {
            fm.push_str("resolution_reason: unresolvable\nclosed_at: 2026-11-11\nclosed_ref: design/exceptions/V37.tsv#V37.1.1.1\n");
        }
        fm.push_str("---\n\n");
        fs::write(
            base.join("第37卷-T/sub/1.1.1-x.md"),
            format!("{}{}", fm, c.blocks),
        )
        .unwrap();
        let cdb = base.join("c.duckdb");
        let rdb = base.join("r.duckdb");
        mk_claim_db(&cdb, &c.claims);
        mk_ref_db(&rdb, &c.refs);
        let fs_ = check(&base, &cdb, &rdb, None);
        let fails: Vec<&Finding> = fs_.iter().filter(|x| x.level == "FAIL").collect();
        let hit = c.want.and_then(|w| fails.iter().find(|x| x.code == w));
        let passed = if c.want.is_none() {
            fails.is_empty()
        } else {
            hit.is_some()
        };
        println!(
            "[{}] {}: FAIL={}{}",
            if passed { "PASS" } else { "FAIL" },
            c.name,
            fails.len(),
            if fails.is_empty() {
                String::new()
            } else {
                format!(
                    " → {}",
                    fails
                        .iter()
                        .take(3)
                        .map(|x| format!("{} {}", x.code, x.msg))
                        .collect::<Vec<_>>()
                        .join("; ")
                )
            }
        );
        if passed {
            ok = (ok).saturating_add(1);
        }
    }
    println!("自检：{ok}/{total} 通过");
    let _ = fs::remove_dir_all(&tmp);
    Ok(ExitCode::from(u8::from(ok != total)))
}

fn mk_claim_db(path: &Path, rows: &[(&str, &str, &str, &str, &str, i64, &str)]) {
    let stmts = [
        "create table claim(claim_id varchar, evidence_level varchar, status varchar)",
        "create table evidence(evidence_id varchar, source_id varchar)",
        "create table claim_evidence(claim_id varchar, evidence_id varchar)",
        "create table raw_source(source_id varchar, namespace varchar, source_type varchar, provenance_url varchar, banned_source integer, local_pk varchar)",
    ];
    let mut sql = String::new();
    for s in stmts {
        sql.push_str(s);
        sql.push(';');
    }
    let _ = run_sql_db(path, &sql);
    for (cid, lv, st, stype, url, banned, rid) in rows {
        let ins = format!(
            "insert into claim values ({},{},{});",
            quote_literal(cid),
            quote_literal(lv),
            quote_literal(st)
        );
        let _ = run_sql_db(path, &ins);
        let ins = format!(
            "insert into evidence values ({},{})",
            quote_literal(&format!("E-{cid}")),
            quote_literal(&format!("SRC-ref:{rid}"))
        );
        let _ = run_sql_db(path, &ins);
        let ins = format!(
            "insert into claim_evidence values ({},{})",
            quote_literal(cid),
            quote_literal(&format!("E-{cid}"))
        );
        let _ = run_sql_db(path, &ins);
        let ins = format!(
            "insert into raw_source values ({},{},{},{},{},{});",
            quote_literal(&format!("SRC-ref:{rid}")),
            quote_literal("ref"),
            quote_literal(stype),
            quote_literal(url),
            banned,
            quote_literal(rid)
        );
        let _ = run_sql_db(path, &ins);
    }
}

fn mk_ref_db(path: &Path, rows: &[(&str, &str, &str, &str, &str, &str, &str)]) {
    let _ = run_sql_db(
        path,
        "create table \"references\"(id varchar, sha256 varchar, isbn_doi varchar, source_url varchar, title varchar, author varchar, year varchar, file_path varchar)",
    );
    let _ = run_sql_db(
        path,
        "create table reference_duplicates(primary_reference_id varchar, duplicate_reference_id varchar)",
    );
    for r in rows {
        let ins = format!(
            "insert into \"references\" values ({},{},{},{},{},{},{},{})",
            quote_literal(r.0),
            quote_literal(r.1),
            quote_literal(r.2),
            quote_literal(r.3),
            quote_literal(r.4),
            quote_literal(r.5),
            quote_literal(r.6),
            quote_literal(&format!("cards/{}.md", r.0))
        );
        let _ = run_sql_db(path, &ins);
    }
}
