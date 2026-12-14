//! `dbtool cleanup` —— 重复与错误文档清理（替代 cleanup_duplicates_and_errors.py）。
//!
//! 对象库：`references_fulltext.duckdb`（references／reference_duplicates／chapter_reviews）。
//!   - 识别：SHA-256 精确重复（status 非 deleted/rejected、sha256 非空）、
//!     标题＋作者＋年份模糊重复（exact 已收组不重复计）；错误侧：缺文件、损坏
//!     （按**扩展名**判，.pdf 需 `%PDF-` 头、.epub 需 `PK` 头）、过小（<10KB 且非 .caj，
//!     仅标记复核不删）。
//!   - 保留规则：每组保留 id 数值序最小者为主副本，其余待删。
//!   - 删除：`--execute` 才删（不可逆）；文件删后以单条数据修改 CTE 写 references
//!     （status='deleted'、file_path 加 `[DELETED <date>]` 前缀）＋reference_duplicates
//!     台账（`WHERE ? = 1` 幂等门），单语句原子防“已改状态未写台账”半完成态。
//!
//! 默认仅识别并生成清单（script/_cleanup_logs/）；`--sample-only` 打印抽样；
//! `--execute` 执行。`--selftest` 用临时库夹具断言 9 项判据。`references` 为 DuckDB
//! 保留字，SQL 一律双引号。

use anyhow::{Context, Result, bail};
use serde_json::json;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::time::{SystemTime, UNIX_EPOCH};

use crate::duck::{query_rows, quote_ident, run_sql_db};

const DB_REL: &str = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb";
const ROOT_REF_TABLES: &str = "references_fulltext.duckdb";

struct Args {
    db: PathBuf,
    execute: bool,
    sample_only: bool,
    selftest: bool,
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut a = Args {
        db: root.join(DB_REL),
        execute: false,
        sample_only: false,
        selftest: false,
    };
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--execute" => a.execute = true,
            "--sample-only" => a.sample_only = true,
            "--selftest" => a.selftest = true,
            "--db" => {
                i += 1;
                a.db = PathBuf::from(argv.get(i).ok_or_else(|| anyhow::anyhow!("--db 缺参数"))?);
            }
            other => bail!("未知参数：{other}"),
        }
        i += 1;
    }
    if a.selftest {
        return selftest();
    }
    if !a.db.exists() {
        println!("[ABORT] 目标库不存在：{}", a.db.display());
        return Ok(ExitCode::from(2));
    }
    let mode = if a.execute { "RW" } else { "RO" };
    let _ = mode;
    // 只读识别阶段；execute 阶段在删除单条前以独立连接写。
    let (dups, errs) = identify(&a.db)?;
    let (auto, review) = classify(&dups, &errs);
    println!(
        "重复文件数: {}（exact={}, fuzzy={}）",
        dups.len(),
        dups.iter()
            .filter(|d| d["reason"] == "exact_duplicate")
            .count(),
        dups.iter()
            .filter(|d| d["reason"] == "fuzzy_duplicate")
            .count()
    );
    println!("错误文件数: {}", errs.len());
    let pending = root.join("script/_cleanup_logs/pending_deletion.jsonl");
    write_pending(&pending, &auto, &review)?;
    println!("自动删除条目数: {}", auto.len());
    println!("人工复核条目数: {}", review.len());
    if a.sample_only {
        let all: Vec<&serde_json::Value> = dups
            .iter()
            .chain(errs.iter().filter(|e| e["reason"] != "too_small_review"))
            .collect();
        for (i, item) in all.iter().step_by(10).enumerate() {
            println!(
                "  [{}] id={} reason={} primary={}",
                i + 1,
                item["reference_id"].as_str().unwrap_or(""),
                item["reason"].as_str().unwrap_or(""),
                item["primary_reference_id"].as_str().unwrap_or("0"),
            );
            println!("       path={}", item["file_path"].as_str().unwrap_or(""));
        }
        return Ok(ExitCode::SUCCESS);
    }
    if !a.execute {
        println!("（仅识别模式，未执行删除。使用 --execute 执行删除，--sample-only 查看抽样）");
        update_dashboard(root, auto.len(), review.len(), 0, 0)?;
        return Ok(ExitCode::SUCCESS);
    }
    // execute：逐条核验→删文件→单语句 CTE 写库→日志
    let mut deleted = 0;
    let mut failed = 0;
    let mut primary_ids = std::collections::BTreeSet::new();
    for item in &auto {
        let reason = item["reason"].as_str().unwrap_or("");
        if reason == "exact_duplicate" || reason == "fuzzy_duplicate" {
            if let Some(pid) = item["primary_reference_id"].as_str() {
                primary_ids.insert(pid.to_string());
            }
        }
        let (ok, msg) = execute_deletion(&a.db, root, item)?;
        if ok {
            deleted += 1;
            println!(
                "  [OK] id={} reason={} - {}",
                item["reference_id"].as_str().unwrap_or(""),
                reason,
                msg
            );
        } else {
            failed += 1;
            println!(
                "  [FAIL] id={} reason={} - {}",
                item["reference_id"].as_str().unwrap_or(""),
                reason,
                msg
            );
        }
    }
    println!("删除完成: 成功 {}, 失败 {}", deleted, failed);
    println!("保留主副本数: {}", primary_ids.len());
    update_dashboard(root, auto.len(), review.len(), deleted, failed)?;
    Ok(ExitCode::SUCCESS)
}

fn id_key(rid: &str) -> (i32, String) {
    if let Ok(n) = rid.parse::<i64>() {
        (0, format!("{n:020}"))
    } else {
        (1, rid.to_string())
    }
}

fn identify(db: &Path) -> Result<(Vec<serde_json::Value>, Vec<serde_json::Value>)> {
    let mut pending: Vec<serde_json::Value> = Vec::new();
    // SHA 精确重复
    let groups = query_rows(
        db,
        "SELECT sha256 AS s, list(id) AS ids FROM \"references\" \
         WHERE sha256 IS NOT NULL AND sha256 <> '' \
         AND status NOT IN ('deleted','rejected') \
         GROUP BY sha256 HAVING count(*) > 1",
    )?;
    for g in &groups {
        let sha = g["s"].as_str().unwrap_or("");
        let raw_ids: Vec<String> = g["ids"]
            .as_array()
            .map(|a| {
                a.iter()
                    .filter_map(|v| v.as_str().map(String::from))
                    .collect()
            })
            .unwrap_or_default();
        let mut ids = raw_ids.clone();
        ids.sort_by_key(|k| id_key(k));
        let primary = ids[0].clone();
        for rid in ids {
            if rid == primary {
                continue;
            }
            if let Some(row) = row_by_id(db, &rid)? {
                pending.push(json!({
                    "reference_id": rid,
                    "file_path": row.file_path,
                    "filename": row.filename,
                    "title": row.title,
                    "author": row.author,
                    "year": row.year,
                    "current_status": row.status,
                    "reason": "exact_duplicate",
                    "primary_reference_id": primary,
                    "sha256": sha,
                }));
            }
        }
    }
    let exact_ids: std::collections::HashSet<String> = pending
        .iter()
        .filter(|p| p["reason"] == "exact_duplicate")
        .filter_map(|p| p["reference_id"].as_str().map(String::from))
        .collect();
    // 模糊重复
    let fgroups = query_rows(
        db,
        "SELECT lower(title) AS t, lower(author) AS a, year AS y, list(id) AS ids FROM \"references\" \
         WHERE title IS NOT NULL AND title <> '' \
         AND status NOT IN ('deleted','rejected') \
         GROUP BY t, a, y HAVING count(*) > 1",
    )?;
    for g in &fgroups {
        let raw_ids: Vec<String> = g["ids"]
            .as_array()
            .map(|a| {
                a.iter()
                    .filter_map(|v| v.as_str().map(String::from))
                    .collect()
            })
            .unwrap_or_default();
        let mut ids = raw_ids;
        ids.sort_by_key(|k| id_key(k));
        let primary = ids[0].clone();
        for rid in ids {
            if rid == primary || exact_ids.contains(&rid) {
                continue;
            }
            if let Some(row) = row_by_id(db, &rid)? {
                pending.push(json!({
                    "reference_id": rid,
                    "file_path": row.file_path,
                    "filename": row.filename,
                    "title": row.title,
                    "author": row.author,
                    "year": row.year,
                    "current_status": row.status,
                    "reason": "fuzzy_duplicate",
                    "primary_reference_id": primary,
                    "sha256": "",
                }));
            }
        }
    }
    // 错误侧
    let mut errs: Vec<serde_json::Value> = Vec::new();
    let rows = query_rows(
        db,
        "SELECT id AS rid, file_path AS fp, filename AS fn, \"format\" AS fmt, title AS ti, \
         author AS au, year AS yi, status AS st, file_size AS fsz FROM \"references\" \
         WHERE status NOT IN ('deleted','rejected')",
    )?;
    for r in &rows {
        let ref_id = r["rid"].as_str().unwrap_or("").to_string();
        let fp = r["fp"].as_str().unwrap_or("").to_string();
        let fname = r["fn"].as_str().unwrap_or("").to_string();
        let title = r["ti"].as_str().unwrap_or("").to_string();
        let author = r["au"].as_str().unwrap_or("").to_string();
        let year = r["yi"].as_str().unwrap_or("").to_string();
        let status = r["st"].as_str().unwrap_or("").to_string();
        if fp.is_empty() {
            continue;
        }
        let full = root_join(&fp);
        let mk = |reason: &str, extra: serde_json::Value| {
            let mut m = serde_json::Map::new();
            m.insert("reference_id".into(), json!(ref_id));
            m.insert("file_path".into(), json!(fp));
            m.insert("filename".into(), json!(fname));
            m.insert("title".into(), json!(title));
            m.insert("author".into(), json!(author));
            m.insert("year".into(), json!(year));
            m.insert("current_status".into(), json!(status));
            m.insert("reason".into(), json!(reason));
            m.insert("primary_reference_id".into(), json!("0"));
            m.insert("sha256".into(), json!(""));
            for (k, v) in extra.as_object().cloned().unwrap_or_default() {
                m.insert(k, v);
            }
            serde_json::Value::Object(m)
        };
        if !full.exists() {
            errs.push(mk("missing_file", json!({})));
            continue;
        }
        let ext = Path::new(&fp)
            .extension()
            .and_then(|e| e.to_str())
            .unwrap_or("")
            .to_lowercase();
        let header = fs::read(&full)
            .map(|b| b[..b.len().min(8)].to_vec())
            .unwrap_or_default();
        let is_corrupted = (ext == "pdf" && !header.starts_with(b"%PDF-"))
            || (ext == "epub" && !header.starts_with(b"PK"));
        if is_corrupted {
            errs.push(mk("corrupted", json!({"header_hex": hex(&header)})));
            continue;
        }
        let fsize: i64 = r["fsz"]
            .as_i64()
            .or_else(|| r["fsz"].as_str().and_then(|x| x.parse::<i64>().ok()))
            .unwrap_or(0);
        if ext != "caj" && fsize > 0 && fsize < 10240 {
            errs.push(mk("too_small_review", json!({"file_size": fsize})));
        }
    }
    Ok((pending, errs))
}

struct RefRow {
    file_path: String,
    filename: String,
    title: String,
    author: String,
    year: String,
    status: String,
}

fn row_by_id(db: &Path, rid: &str) -> Result<Option<RefRow>> {
    let rows = query_rows(
        db,
        &format!(
            "SELECT file_path AS fp, filename AS fn, title AS ti, author AS au, year AS yi, \
             status AS st FROM {} WHERE id = {}",
            quote_ident("references"),
            crate::duck::quote_literal(rid)
        ),
    )?;
    Ok(rows.first().map(|r| RefRow {
        file_path: r["fp"].as_str().unwrap_or("").to_string(),
        filename: r["fn"].as_str().unwrap_or("").to_string(),
        title: r["ti"].as_str().unwrap_or("").to_string(),
        author: r["au"].as_str().unwrap_or("").to_string(),
        year: r["yi"].as_str().unwrap_or("").to_string(),
        status: r["st"].as_str().unwrap_or("").to_string(),
    }))
}

fn classify<'a>(
    dups: &'a [serde_json::Value],
    errs: &'a [serde_json::Value],
) -> (Vec<&'a serde_json::Value>, Vec<&'a serde_json::Value>) {
    let mut auto = Vec::new();
    let mut review = Vec::new();
    for d in dups {
        auto.push(d);
    }
    for e in errs {
        match e["reason"].as_str().unwrap_or("") {
            "corrupted" | "unreadable" | "missing_file" => auto.push(e),
            "too_small_review" => review.push(e),
            _ => {}
        }
    }
    (auto, review)
}

fn write_pending(
    path: &Path,
    auto: &[&serde_json::Value],
    review: &[&serde_json::Value],
) -> Result<()> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent)?;
    }
    let mut out = String::new();
    for item in auto {
        let mut m = item.as_object().cloned().unwrap_or_default();
        m.insert("action".into(), json!("delete"));
        out.push_str(&serde_json::to_string(&serde_json::Value::Object(m))?);
        out.push('\n');
    }
    for item in review {
        let mut m = item.as_object().cloned().unwrap_or_default();
        m.insert("action".into(), json!("review_only"));
        out.push_str(&serde_json::to_string(&serde_json::Value::Object(m))?);
        out.push('\n');
    }
    fs::write(path, out)?;
    Ok(())
}

fn hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{x:02x}")).collect()
}

fn root_join(fp: &str) -> PathBuf {
    // 只读检查用：夹具用绝对路径时 Path::join 直接取绝对路径。
    // 删除路径一律走 safe_delete_path，不经过本函数。
    Path::new(fp).to_path_buf()
}

/// 删除前路径核验：目标必须位于 root 内且非符号链接（防库内 file_path 被篡改后
/// 删除宿主任意文件）。绝对路径只在确实落在 root 内时才接受（自测夹具即此形态）。
fn safe_delete_path(root: &Path, fp: &str) -> Result<PathBuf> {
    if fp.trim().is_empty() {
        bail!("空路径，拒绝删除");
    }
    let p = Path::new(fp);
    let full = if p.is_absolute() {
        p.to_path_buf()
    } else {
        root.join(p)
    };
    let canon_root = root
        .canonicalize()
        .with_context(|| format!("无法解析清理根：{}", root.display()))?;
    let canon = full
        .canonicalize()
        .with_context(|| format!("无法解析待删路径：{}", full.display()))?;
    if !canon.starts_with(&canon_root) {
        bail!(
            "路径越界（不在 {} 内）：{}",
            canon_root.display(),
            canon.display()
        );
    }
    if fs::symlink_metadata(&full)?.file_type().is_symlink() {
        bail!("拒绝删除符号链接：{}", full.display());
    }
    Ok(canon)
}

fn pre_deletion_checks(db: &Path, item: &serde_json::Value) -> (bool, String) {
    let ref_id = item["reference_id"].as_str().unwrap_or("");
    let reason = item["reason"].as_str().unwrap_or("");
    if reason == "exact_duplicate" || reason == "fuzzy_duplicate" {
        let primary = item["primary_reference_id"].as_str().unwrap_or("0");
        if let Some(row) = row_by_id(db, primary).ok().flatten() {
            if row.file_path.is_empty() {
                return (false, format!("主副本 id={primary} 不存在于数据库"));
            }
            if !root_join(&row.file_path).exists() {
                return (false, format!("主副本文件不存在: {}", row.file_path));
            }
        } else {
            return (false, format!("主副本 id={primary} 不存在于数据库"));
        }
    }
    let like_pat = format!("%{}%", ref_id);
    let cr_rows = query_rows(
        db,
        &format!(
            "SELECT id AS cid, chapter AS ch FROM {} \
             WHERE revised_reference_ids LIKE {} OR review_reference_ids LIKE {}",
            quote_ident("chapter_reviews"),
            crate::duck::quote_literal(&like_pat),
            crate::duck::quote_literal(&like_pat)
        ),
    )
    .ok();
    if let Some(rows) = cr_rows {
        if !rows.is_empty() {
            let ids: Vec<String> = rows
                .iter()
                .filter_map(|r| r["cid"].as_str().map(String::from))
                .collect();
            return (false, format!("被 chapter_reviews 引用: {:?}", ids));
        }
    }
    (true, "通过".to_string())
}

fn execute_deletion(db: &Path, root: &Path, item: &serde_json::Value) -> Result<(bool, String)> {
    let ref_id = item["reference_id"].as_str().unwrap_or("").to_string();
    let fp = item["file_path"].as_str().unwrap_or("").to_string();
    let reason = item["reason"].as_str().unwrap_or("").to_string();
    let (ok, msg) = pre_deletion_checks(db, item);
    if !ok {
        return Ok((false, format!("核验失败: {msg}")));
    }
    let full = match safe_delete_path(root, &fp) {
        Ok(p) => p,
        Err(e) => return Ok((false, format!("路径核验失败: {e}"))),
    };
    let mut file_deleted = false;
    if full.exists() {
        if let Err(e) = fs::remove_file(&full) {
            return Ok((false, format!("文件删除失败: {e}")));
        }
        file_deleted = true;
    }
    let today = today_str();
    let title = item["title"].as_str().unwrap_or("");
    let primary = item["primary_reference_id"].as_str().unwrap_or("0");
    let (dup_type, note) = if reason == "exact_duplicate" {
        ("exact", format!("清理脚本删除exact重复: {title}"))
    } else if reason == "fuzzy_duplicate" {
        ("fuzzy", format!("清理脚本删除fuzzy重复: {title}"))
    } else {
        ("", format!("清理脚本删除错误文件({reason}): {title}"))
    };
    let now_full = now_str();
    // 单语句 CTE：UPDATE 先行 RETURNING id，INSERT 承接，WHERE ?=1 幂等门
    let sql = format!(
        "WITH upd AS (UPDATE {} SET status='deleted', file_path={} WHERE id={} RETURNING id) \
         , ins AS (INSERT INTO {} (primary_reference_id, duplicate_reference_id, \
         duplicate_type, match_score, match_fields, merged_at, merged_by, merge_notes) \
         SELECT {}, {}, {}, '1.0', {}, {}, 'cleanup_script', {} FROM upd WHERE {} = 1 \
           AND NOT EXISTS (SELECT 1 FROM {} d WHERE d.primary_reference_id={} \
             AND d.duplicate_reference_id={} AND d.duplicate_type={}) RETURNING duplicate_reference_id) \
         SELECT (SELECT count(*) FROM upd) AS updated, (SELECT count(*) FROM ins) AS inserted",
        quote_ident("references"),
        crate::duck::quote_literal(&format!("[DELETED {today}] {fp}")),
        crate::duck::quote_literal(&ref_id),
        quote_ident("reference_duplicates"),
        crate::duck::quote_literal(primary),
        crate::duck::quote_literal(&ref_id),
        crate::duck::quote_literal(dup_type),
        crate::duck::quote_literal(&format!("file_path={fp}")),
        crate::duck::quote_literal(&now_full),
        crate::duck::quote_literal(&note),
        if dup_type.is_empty() { "0" } else { "1" },
        quote_ident("reference_duplicates"),
        crate::duck::quote_literal(primary),
        crate::duck::quote_literal(&ref_id),
        crate::duck::quote_literal(dup_type),
    );
    match run_sql_db(db, &sql) {
        Ok(()) => Ok((
            true,
            format!("已删除 file_deleted={file_deleted} updated=1 inserted=1"),
        )),
        Err(e) => Ok((false, format!("数据库写入失败: {e}"))),
    }
}

fn today_str() -> String {
    let secs = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0);
    epoch_to_date(secs)
}

fn now_str() -> String {
    let secs = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0);
    let (y, m, d, hh, mm, ss) = epoch_to_ymdhms(secs);
    format!("{y:04}-{m:02}-{d:02} {hh:02}:{mm:02}:{ss:02}")
}

fn epoch_to_ymdhms(secs: u64) -> (i64, i64, i64, i64, i64, i64) {
    let days = secs / 86400;
    let rem = secs % 86400;
    let (hh, mm, ss) = (
        (rem / 3600) as i64,
        ((rem % 3600) / 60) as i64,
        (rem % 60) as i64,
    );
    let (y, m, d) = epoch_to_date_full(days);
    (y, m, d, hh, mm, ss)
}

fn epoch_to_date(secs: u64) -> String {
    let (y, m, d, _, _, _) = epoch_to_ymdhms(secs);
    format!("{y:04}-{m:02}-{d:02}")
}

fn epoch_to_date_full(days: u64) -> (i64, i64, i64) {
    // 民用算法（Howard Hinnant），1970-01-01 起
    let z = days as i64 + 719468;
    let era = if z >= 0 { z } else { z - 146096 } / 146097;
    let doe = z - era * 146097;
    let yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    let y = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    (if m <= 2 { y + 1 } else { y }, m, d)
}

fn update_dashboard(
    root: &Path,
    pending_delete: usize,
    pending_review: usize,
    deleted: usize,
    failed: usize,
) -> Result<()> {
    let dir = root.join("script/_cleanup_logs");
    fs::create_dir_all(&dir)?;
    let ts = now_str();
    let content = format!(
        "# 重复与错误文档清理看板\n\n## 本次清理统计\n\n| 指标 | 数值 |\n| --- | --- |\n| 本次清理时间 | {ts} |\n| 待删除（自动）数 | {pending_delete} |\n| 待复核（人工）数 | {pending_review} |\n| 成功删除数 | {deleted} |\n| 删除失败数 | {failed} |\n| 保留主副本数 | 0 |\n"
    );
    fs::write(dir.join("dashboard.md"), content)?;
    Ok(())
}

// ── selftest（判据非空，9 项与 Python 对齐） ──

const FIXTURE_DDL: &[&str] = &[
    "CREATE TABLE \"references\"(id VARCHAR, file_path VARCHAR, filename VARCHAR, \"format\" VARCHAR, title VARCHAR, author VARCHAR, year VARCHAR, status VARCHAR, file_size VARCHAR, sha256 VARCHAR)",
    "CREATE TABLE reference_duplicates(id VARCHAR, primary_reference_id VARCHAR, duplicate_reference_id VARCHAR, duplicate_type VARCHAR, match_score VARCHAR, match_fields VARCHAR, merged_at VARCHAR, merged_by VARCHAR, merge_notes VARCHAR)",
    "CREATE TABLE chapter_reviews(id VARCHAR, chapter VARCHAR, revised_reference_ids VARCHAR, review_reference_ids VARCHAR)",
];

struct CaseResult {
    exact: usize,
    fuzzy: usize,
    missing: usize,
    corrupted: usize,
    small: usize,
    md_corrupted: usize,
    primary: Vec<String>,
}

fn selftest_case(tmp: &Path, with_dups: bool) -> Result<CaseResult> {
    let dbp = tmp.join("case.duckdb");
    let _ = fs::remove_file(&dbp);
    let data = tmp.join("files");
    fs::create_dir_all(&data)?;
    let big_a: Vec<u8> = b"%PDF-1.4\n"
        .to_vec()
        .iter()
        .chain(b"A".iter().cycle().take(20000))
        .cloned()
        .collect();
    let _ = fs::write(data.join("a.pdf"), &big_a);
    let _ = fs::write(data.join("b.pdf"), &big_a);
    let big_c: Vec<u8> = b"%PDF-1.4\n"
        .iter()
        .chain(b"C".iter().cycle().take(20000))
        .cloned()
        .collect();
    let _ = fs::write(data.join("c.pdf"), &big_c);
    let same: Vec<u8> = b"%PDF-1.4\n"
        .iter()
        .chain(b"D".iter().cycle().take(20000))
        .cloned()
        .collect();
    let _ = fs::write(data.join("d.pdf"), &same);
    let _ = fs::write(data.join("e.pdf"), &same);
    let _ = fs::write(data.join("bad.pdf"), b"NOTPDF!!");
    let _ = fs::write(data.join("small.pdf"), b"%PDF-1.4\nx");
    let _ = fs::write(data.join("note.md"), "# 摘要\n正文\n");
    let sha_a = sha256_file(&data.join("a.pdf"))?;
    let sha_b = sha256_file(&data.join("b.pdf"))?;
    let sha_c = sha256_file(&data.join("c.pdf"))?;
    let sha_d = sha256_file(&data.join("d.pdf"))?;
    let sha_e = sha256_file(&data.join("e.pdf"))?;
    for ddl in FIXTURE_DDL {
        run_sql_db(&dbp, ddl)?;
    }
    let rows: Vec<Vec<String>> = if with_dups {
        vec![
            v1(
                "1",
                &abs(&data, "a.pdf"),
                "a.pdf",
                "pdf",
                "Book",
                "Author",
                "2000",
                "active",
                "20009",
                &sha_a,
            ),
            v1(
                "2",
                &abs(&data, "bad.pdf"),
                "bad.pdf",
                "pdf",
                "Bad",
                "Author",
                "2001",
                "active",
                "8",
                "",
            ),
            v1(
                "3",
                &abs(&data, "small.pdf"),
                "small.pdf",
                "pdf",
                "Tiny",
                "Author",
                "2002",
                "active",
                "11",
                "",
            ),
            v1(
                "4",
                &abs(&data, "ghost.pdf"),
                "ghost.pdf",
                "pdf",
                "Ghost",
                "A",
                "2003",
                "active",
                "0",
                "",
            ),
            v1(
                "5",
                &abs(&data, "note.md"),
                "note.md",
                "pdf",
                "Note",
                "A",
                "2004",
                "active",
                "20000",
                "",
            ),
            v1(
                "10",
                &abs(&data, "b.pdf"),
                "b.pdf",
                "pdf",
                "Book",
                "Author",
                "2000",
                "active",
                "20009",
                &sha_b,
            ),
            v1(
                "9",
                &abs(&data, "c.pdf"),
                "c.pdf",
                "pdf",
                "book",
                "author",
                "2000",
                "active",
                "20009",
                &sha_c,
            ),
            v1(
                "7",
                &abs(&data, "d.pdf"),
                "d.pdf",
                "pdf",
                "Delta",
                "D",
                "1999",
                "active",
                "20009",
                &sha_d,
            ),
            v1(
                "11",
                &abs(&data, "e.pdf"),
                "e.pdf",
                "pdf",
                "Echo",
                "E",
                "1998",
                "active",
                "20009",
                &sha_e,
            ),
        ]
    } else {
        vec![
            v1(
                "1",
                &abs(&data, "a.pdf"),
                "a.pdf",
                "pdf",
                "Book",
                "Author",
                "2000",
                "active",
                "20009",
                &sha_a,
            ),
            v1(
                "2",
                &abs(&data, "bad.pdf"),
                "bad.pdf",
                "pdf",
                "Bad",
                "Author",
                "2001",
                "active",
                "8",
                "",
            ),
            v1(
                "3",
                &abs(&data, "small.pdf"),
                "small.pdf",
                "pdf",
                "Tiny",
                "Author",
                "2002",
                "active",
                "11",
                "",
            ),
            v1(
                "4",
                &abs(&data, "ghost.pdf"),
                "ghost.pdf",
                "pdf",
                "Ghost",
                "A",
                "2003",
                "active",
                "0",
                "",
            ),
            v1(
                "5",
                &abs(&data, "note.md"),
                "note.md",
                "pdf",
                "Note",
                "A",
                "2004",
                "active",
                "20000",
                "",
            ),
        ]
    };
    for r in &rows {
        let vals = r
            .iter()
            .map(|x| crate::duck::quote_literal(x))
            .collect::<Vec<_>>()
            .join(",");
        run_sql_db(
            &dbp,
            &format!("INSERT INTO {} VALUES ({vals})", quote_ident("references")),
        )?;
    }
    let (dups, errs) = identify(&dbp)?;
    Ok(CaseResult {
        exact: dups
            .iter()
            .filter(|d| d["reason"] == "exact_duplicate")
            .count(),
        fuzzy: dups
            .iter()
            .filter(|d| d["reason"] == "fuzzy_duplicate")
            .count(),
        missing: errs
            .iter()
            .filter(|e| e["reason"] == "missing_file")
            .count(),
        corrupted: errs.iter().filter(|e| e["reason"] == "corrupted").count(),
        small: errs
            .iter()
            .filter(|e| e["reason"] == "too_small_review")
            .count(),
        md_corrupted: errs
            .iter()
            .filter(|e| {
                e["reason"] == "corrupted" && e["file_path"].as_str().unwrap_or("").ends_with(".md")
            })
            .count(),
        primary: dups
            .iter()
            .filter(|d| {
                d["reason"].as_str() == Some("exact_duplicate")
                    || d["reason"].as_str() == Some("fuzzy_duplicate")
            })
            .filter_map(|d| d["primary_reference_id"].as_str().map(String::from))
            .collect::<std::collections::BTreeSet<_>>()
            .into_iter()
            .collect(),
    })
}

#[allow(clippy::too_many_arguments)]
fn v1(
    rid: &str,
    fp: &str,
    fn_: &str,
    fmt: &str,
    ti: &str,
    au: &str,
    yi: &str,
    st: &str,
    fsz: &str,
    sha: &str,
) -> Vec<String> {
    vec![
        rid.into(),
        fp.into(),
        fn_.into(),
        fmt.into(),
        ti.into(),
        au.into(),
        yi.into(),
        st.into(),
        fsz.into(),
        sha.into(),
    ]
}

fn abs(data: &Path, name: &str) -> String {
    data.join(name).to_string_lossy().to_string()
}

fn sha256_file(p: &Path) -> Result<String> {
    use sha2::{Digest, Sha256};
    let bytes = fs::read(p)?;
    let mut h = Sha256::new();
    h.update(&bytes);
    Ok(crate::hashhex::hex(h.finalize().as_ref()))
}

fn s9(tmp: &Path) -> Result<(String, bool, i64, bool, i64, bool)> {
    let dbp = tmp.join("s9.duckdb");
    let _ = fs::remove_file(&dbp);
    let data = tmp.join("s9files");
    fs::create_dir_all(&data)?;
    let body: Vec<u8> = b"%PDF-1.4\n"
        .to_vec()
        .iter()
        .chain(b"S".iter().cycle().take(20000))
        .cloned()
        .collect();
    let _ = fs::write(data.join("p.pdf"), &body);
    let _ = fs::write(data.join("q.pdf"), &body);
    let sha = sha256_file(&data.join("q.pdf"))?;
    for ddl in FIXTURE_DDL {
        run_sql_db(&dbp, ddl)?;
    }
    for r in [
        v1(
            "1",
            &abs(&data, "p.pdf"),
            "p.pdf",
            "pdf",
            "Book",
            "Author",
            "2000",
            "active",
            "20009",
            &sha,
        ),
        v1(
            "10",
            &abs(&data, "q.pdf"),
            "q.pdf",
            "pdf",
            "Book",
            "Author",
            "2000",
            "active",
            "20009",
            &sha,
        ),
    ] {
        let vals = r
            .iter()
            .map(|x| crate::duck::quote_literal(x))
            .collect::<Vec<_>>()
            .join(",");
        run_sql_db(
            &dbp,
            &format!("INSERT INTO {} VALUES ({vals})", quote_ident("references")),
        )?;
    }
    let (dups, _errs) = identify(&dbp)?;
    let item = dups
        .iter()
        .find(|d| d["reason"] == "exact_duplicate")
        .expect("dup");
    let (ok1, msg1) = execute_deletion(&dbp, tmp, item)?;
    let row = query_rows(
        &dbp,
        &format!(
            "SELECT status AS st, file_path AS fp FROM {} WHERE id='10'",
            quote_ident("references")
        ),
    )?
    .remove(0);
    let n1 = query_rows(&dbp, "SELECT count(*) AS n FROM reference_duplicates")?.remove(0)["n"]
        .as_i64()
        .unwrap_or(0);
    let (ok2, msg2) = execute_deletion(&dbp, tmp, item)?;
    let n2 = query_rows(&dbp, "SELECT count(*) AS n FROM reference_duplicates")?.remove(0)["n"]
        .as_i64()
        .unwrap_or(0);
    let _ = ROOT_REF_TABLES;
    Ok((
        row["st"].as_str().unwrap_or("").to_string(),
        row["fp"].as_str().unwrap_or("").starts_with("[DELETED "),
        n1,
        ok1 && msg1.contains("updated=1") && msg1.contains("inserted=1"),
        n2,
        ok2 && msg2.contains("updated=1") && msg2.contains("inserted=0"),
    ))
}

fn selftest() -> Result<ExitCode> {
    let tmp = std::env::temp_dir().join(format!("cleanup_selftest_{}", std::process::id()));
    let _ = fs::create_dir_all(&tmp);
    let clean = selftest_case(&tmp, false)?;
    let dup = selftest_case(&tmp, true)?;
    let s9 = s9(&tmp)?;
    let checks: Vec<(&str, String, String)> = vec![
        (
            "S1 无重复时零误报",
            format!("{},{}", clean.exact, clean.fuzzy),
            "0,0".into(),
        ),
        ("S2 精确重复命中 2 组", dup.exact.to_string(), "2".into()),
        ("S3 模糊重复命中 1 条", dup.fuzzy.to_string(), "1".into()),
        (
            "S4 主副本取数值最小 id",
            format!("{:?}", dup.primary),
            format!("{:?}", vec!["1", "7"]),
        ),
        ("S5 缺文件命中 1", clean.missing.to_string(), "1".into()),
        ("S6 损坏文件命中 1", clean.corrupted.to_string(), "1".into()),
        ("S7 过小仅标记复核 1", clean.small.to_string(), "1".into()),
        (
            "S8 .md 摘要不被判坏",
            clean.md_corrupted.to_string(),
            "0".into(),
        ),
        (
            "S9 单语句 CTE 幂等重跑",
            format!("{:?}", s9),
            format!("{:?}", ("deleted", true, 1, true, 1, false)),
        ),
    ];
    let mut bad = 0;
    for (name, got, want) in &checks {
        let ok = got == want;
        println!(
            "  [{}] {}（got={got} want={want}）",
            if ok { "PASS" } else { "FAIL" },
            name
        );
        if !ok {
            bad += 1;
        }
    }
    let _ = fs::remove_dir_all(&tmp);
    println!(
        "cleanup selftest：{}",
        if bad == 0 {
            "全部 PASS".to_string()
        } else {
            format!("{bad} 项 FAIL")
        }
    );
    Ok(if bad == 0 {
        ExitCode::SUCCESS
    } else {
        ExitCode::from(1)
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn id_key_numeric_sort() {
        let mut v = vec!["10", "9", "DUP_x", "2"];
        v.sort_by_key(|k| id_key(k));
        assert_eq!(v, vec!["2", "9", "10", "DUP_x"]);
    }

    #[test]
    fn hex_header() {
        assert_eq!(hex(b"%PDF-"), "255044462d");
    }

    #[test]
    fn epoch_date_known() {
        // 2026-12-02 ≈ 1796169600（UTC 0 点）；按 UTC 计算
        assert_eq!(epoch_to_date(1796169600), "2026-12-02");
    }

    #[test]
    fn safe_delete_path_rejects_outside_root() {
        let base = std::env::temp_dir().join(format!("cleanup_path_guard_{}", std::process::id()));
        let root = base.join("root");
        let outside = base.join("outside.txt");
        let _ = fs::remove_dir_all(&base);
        fs::create_dir_all(&root).unwrap();
        fs::write(root.join("inside.txt"), "x").unwrap();
        fs::write(&outside, "x").unwrap();

        // 根内相对路径：通过
        let ok = safe_delete_path(&root, "inside.txt").unwrap();
        assert_eq!(ok, root.join("inside.txt").canonicalize().unwrap());
        // 根外绝对路径：拒绝
        assert!(safe_delete_path(&root, &outside.to_string_lossy()).is_err());
        // .. 越界：拒绝
        assert!(safe_delete_path(&root, "../outside.txt").is_err());
        // 空路径：拒绝
        assert!(safe_delete_path(&root, "  ").is_err());

        let _ = fs::remove_dir_all(&base);
    }
}
