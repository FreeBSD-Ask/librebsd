//! 文件夹级数据库完整性复核（替代 SQLite 时代的 `audit_folder_db_integrity.py`）。
//!
//! 对七个功能库的 `files` 表与磁盘做三维度审计：
//! ① `dangling_db_records` 数据库登记但磁盘不存在；② `unindexed_disk_files` 磁盘存在但未登记；
//! ③ `sha256_mismatch` 重新计算磁盘 SHA-256 与 `files.sha256` 比对。
//! 2026-12-08 起以 `DuckDB` 工作副本（`*.duckdb`）为对象，经 `duckdb` CLI 只读查询
//! （原脚本连 SQLite `.db`，七库迁移后对象已不存在且判据恒空转）。
//! 报告写 `script/_folder_db_logs/integrity_audit_report.md`（UTF-8 无 BOM、LF）。

use anyhow::Result;
use chrono::{FixedOffset, NaiveDateTime, TimeZone};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode, Stdio};

struct DbCfg {
    name: &'static str,
    folder: &'static str,
    db_filename: &'static str,
    skip_subfolders: &'static [&'static str],
}

const FOLDER_DB_MAP: [DbCfg; 7] = [
    DbCfg {
        name: "sacred_sources",
        folder: "02-sacred源材料",
        db_filename: "sacred_sources.duckdb",
        skip_subfolders: &[],
    },
    DbCfg {
        name: "original_sources",
        folder: "03-原始史料库",
        db_filename: "original_sources.duckdb",
        skip_subfolders: &["01-代码仓库史料", "02-man源与posix仓库"],
    },
    DbCfg {
        name: "research_notes",
        folder: "04-现代研究文献",
        db_filename: "research_notes.duckdb",
        skip_subfolders: &[
            "03-文献下载/01-pdf",
            "03-文献下载/02-epub",
            "03-文献下载/04-caj",
            "03-文献下载/05-书籍/01-pdf",
            "03-文献下载/05-书籍/02-epub",
            "05-参考文献全文数据库",
        ],
    },
    DbCfg {
        name: "fact_checks",
        folder: "07-事实核查记录",
        db_filename: "fact_checks.duckdb",
        skip_subfolders: &[],
    },
    DbCfg {
        name: "review_reports",
        folder: "08-核查报告与多轮复核",
        db_filename: "review_reports.duckdb",
        skip_subfolders: &[],
    },
    DbCfg {
        name: "cross_indexes",
        folder: "10-交叉索引",
        db_filename: "cross_indexes.duckdb",
        skip_subfolders: &[],
    },
    DbCfg {
        name: "metadata_interfaces",
        folder: "11-元数据接口",
        db_filename: "metadata_interfaces.duckdb",
        skip_subfolders: &["09-文件夹数据库索引"],
    },
];

const DB_BUILD_ORDER: [&str; 7] = [
    "sacred_sources",
    "original_sources",
    "research_notes",
    "fact_checks",
    "review_reports",
    "cross_indexes",
    "metadata_interfaces",
];

const SUPPORTED_EXTENSIONS: [&str; 4] = ["md", "txt", "csv", "json"];

const BINARY_EXTENSIONS: [&str; 24] = [
    "pdf", "epub", "caj", "png", "jpg", "jpeg", "gif", "bmp", "zip", "tar", "gz", "7z", "rar",
    "doc", "docx", "xls", "xlsx", "ppt", "pptx", "woff2", "woff", "ttf", "ico", "otf",
];

const GIT_REPO_DIRS: [&str; 2] = ["01-代码仓库史料", "02-man源与posix仓库"];

fn bjt() -> FixedOffset {
    FixedOffset::east_opt(8 * 3600).expect("BJT")
}

/// `SystemTime` → 北京时间。
fn sys_to_bjt(t: std::time::SystemTime) -> chrono::DateTime<FixedOffset> {
    chrono::DateTime::<chrono::Utc>::from(t).with_timezone(&bjt())
}

fn compute_sha256(p: &Path) -> std::io::Result<String> {
    let bytes = fs::read(p)?;
    let mut h = Sha256::new();
    h.update(&bytes);
    Ok(h.finalize().iter().map(|x| format!("{x:02x}")).collect())
}

/// 只读查询 `DuckDB` 工作副本（JSON 行）。
fn query_rows(db: &Path, sql: &str) -> Result<Vec<Value>> {
    let out = Command::new(crate::duck::cli_exe())
        .arg("-readonly")
        .arg("-json")
        .arg("-c")
        .arg(sql)
        .arg(db)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .output()?;
    if !out.status.success() {
        anyhow::bail!(
            "duckdb 查询失败（{}）：{}",
            db.display(),
            String::from_utf8_lossy(&out.stderr).trim()
        );
    }
    let text = String::from_utf8_lossy(&out.stdout);
    let trimmed = text.trim();
    if trimmed.is_empty() {
        return Ok(Vec::new());
    }
    match serde_json::from_str::<Value>(trimmed)? {
        Value::Array(rows) => Ok(rows),
        other => anyhow::bail!("期望 JSON 数组，实得：{other}"),
    }
}

fn to_rel_posix(root: &Path, p: &Path) -> Option<String> {
    let rel = p.strip_prefix(root).ok()?;
    Some(rel.to_string_lossy().replace('\\', "/"))
}

fn get_db_built_at(root: &Path, db_name: &str) -> Option<String> {
    let log = root
        .join("script")
        .join("_folder_db_logs")
        .join(format!("build_log_{db_name}.jsonl"));
    let text = fs::read_to_string(log).ok()?;
    for line in text.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let entry: Value = match serde_json::from_str(line) {
            Ok(v) => v,
            Err(_) => continue,
        };
        if entry.get("action").and_then(|v| v.as_str()) == Some("start") {
            return entry
                .get("timestamp")
                .and_then(|v| v.as_str())
                .map(ToString::to_string);
        }
    }
    None
}

fn parse_iso(ts: &str) -> Option<NaiveDateTime> {
    NaiveDateTime::parse_from_str(ts, "%Y-%m-%dT%H:%M:%S").ok()
}

fn is_in_skip_subfolder(folder_rel: &str, skip: &[&str]) -> bool {
    skip.iter().any(|s| {
        let prefix = format!("{}/", s.trim_end_matches('/'));
        folder_rel.starts_with(&prefix) || folder_rel == *s
    })
}

fn infer_unindexed_reason(
    folder_rel: &str,
    skip: &[&str],
    mtime: Option<NaiveDateTime>,
    built_at: Option<NaiveDateTime>,
) -> &'static str {
    if is_in_skip_subfolder(folder_rel, skip) {
        return "skipped_by_rules";
    }
    if let (Some(m), Some(b)) = (mtime, built_at)
        && m > b
    {
        return "newly_added";
    }
    "others"
}

fn infer_mismatch_reason(abs: &Path, db_mtime: &str) -> &'static str {
    let disk_mtime = match fs::metadata(abs).and_then(|m| m.modified()) {
        Ok(t) => sys_to_bjt(t),
        Err(_) => return "others",
    };
    if let Some(db_naive) = parse_iso(db_mtime) {
        let db_mtime_local = bjt()
            .from_local_datetime(&db_naive)
            .single()
            .unwrap_or_else(|| bjt().from_utc_datetime(&db_naive));
        if disk_mtime > db_mtime_local {
            return "modified_after_ingest";
        }
    }
    "encoding_change"
}

struct Results {
    dangling: Vec<String>,
    unindexed: Vec<String>,
    mismatch: Vec<String>,
    empty_path: usize,
}

fn audit_one_db(root: &Path, cfg: &DbCfg) -> Results {
    let mut res = Results {
        dangling: Vec::new(),
        unindexed: Vec::new(),
        mismatch: Vec::new(),
        empty_path: 0,
    };
    let folder_path = root.join(cfg.folder);
    let db_path = folder_path.join(cfg.db_filename);
    if !db_path.exists() {
        eprintln!("  [警告] 数据库文件不存在：{}", db_path.display());
        return res;
    }
    let rows = match query_rows(
        &db_path,
        "SELECT id, file_path, sha256, status, duplicate_of_id, mtime FROM files",
    ) {
        Ok(r) => r,
        Err(e) => {
            eprintln!("  [错误] 读取 {} files 表失败：{e}", cfg.name);
            return res;
        }
    };
    let mut db_paths: std::collections::HashSet<String> = std::collections::HashSet::new();
    for r in &rows {
        let file_id = r.get("id").map_or_default(ToString::to_string);
        let file_path = r
            .get("file_path")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        let sha = r
            .get("sha256")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        let status = r.get("status").map_or_default(ToString::to_string);
        let dup = r.get("duplicate_of_id").cloned().unwrap_or(Value::Null);
        let mtime = r
            .get("mtime")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        if file_path.is_empty() {
            // DuckDB 迁移后遗留的 orphaned 空路径行：不属「登记但磁盘不存在」，
            // 单列跳过（孤儿处置归 audit guard／db-report 一线）。
            res.empty_path = res.empty_path.saturating_add(1);
            continue;
        }
        let abs = if Path::new(&file_path).is_absolute() {
            PathBuf::from(&file_path)
        } else {
            root.join(&file_path)
        };
        if let Some(rel) = to_rel_posix(root, &abs) {
            db_paths.insert(rel);
        } else {
            db_paths.insert(file_path.clone());
        }
        if !abs.exists() {
            let dup_s = if dup.is_null() {
                "NULL".to_string()
            } else {
                dup.to_string()
            };
            res.dangling.push(format!(
                "- file_id: {file_id}, file_path: `{file_path}`, sha256: `{sha}`, status: {status}, duplicate_of_id: {dup_s}"
            ));
            continue;
        }
        if sha.is_empty() {
            continue;
        }
        let disk_sha = match compute_sha256(&abs) {
            Ok(s) => s,
            Err(e) => {
                eprintln!("  [警告] 无法读取文件 {}: {e}", abs.display());
                continue;
            }
        };
        if disk_sha != sha {
            let mtime_iso = fs::metadata(&abs).and_then(|m| m.modified()).map_or_else(
                |_| "unknown".to_string(),
                |t| sys_to_bjt(t).format("%Y-%m-%dT%H:%M:%S").to_string(),
            );
            let reason = infer_mismatch_reason(&abs, &mtime);
            res.mismatch.push(format!(
                "- file_id: {file_id}, file_path: `{file_path}`, db_sha256: `{sha}`, disk_sha256: `{disk_sha}`, mtime: {mtime_iso}, 推断原因: {reason}"
            ));
        }
    }

    let built_at = get_db_built_at(root, cfg.name).and_then(|s| parse_iso(&s));
    let mut stack: Vec<PathBuf> = vec![folder_path.clone()];
    while let Some(dir) = stack.pop() {
        let rd = match fs::read_dir(&dir) {
            Ok(rd) => rd,
            Err(_) => continue,
        };
        let mut entries: Vec<PathBuf> = rd
            .filter_map(std::result::Result::ok)
            .map(|e| e.path())
            .collect();
        entries.sort();
        for p in entries {
            let ft = match fs::symlink_metadata(&p) {
                Ok(m) => m.file_type(),
                Err(_) => continue,
            };
            if ft.is_dir() {
                let name = p.file_name().and_then(|n| n.to_str()).unwrap_or("");
                if GIT_REPO_DIRS.contains(&name) || name == ".git" {
                    continue;
                }
                stack.push(p);
                continue;
            }
            if !ft.is_file() {
                continue;
            }
            let ext = p
                .extension()
                .and_then(|s| s.to_str())
                .unwrap_or("")
                .to_lowercase();
            if ext == "db" || BINARY_EXTENSIONS.contains(&ext.as_str()) {
                continue;
            }
            if !SUPPORTED_EXTENSIONS.contains(&ext.as_str()) {
                continue;
            }
            let rel_posix = match to_rel_posix(root, &p) {
                Some(r) => r,
                None => continue,
            };
            if db_paths.contains(&rel_posix) {
                continue;
            }
            let folder_rel = p.strip_prefix(&folder_path).ok().map_or_else(
                || rel_posix.clone(),
                |x| x.to_string_lossy().replace('\\', "/"),
            );
            let (size, mtime_iso, mtime_dt) = match fs::metadata(&p) {
                Ok(md) => {
                    let mt = md.modified().ok().map(|t| sys_to_bjt(t).naive_local());
                    (
                        md.len() as i64,
                        mt.map_or_else(
                            || "unknown".to_string(),
                            |x| x.format("%Y-%m-%dT%H:%M:%S").to_string(),
                        ),
                        mt,
                    )
                }
                Err(_) => (-1, "unknown".to_string(), None),
            };
            let reason =
                infer_unindexed_reason(&folder_rel, cfg.skip_subfolders, mtime_dt, built_at);
            res.unindexed.push(format!(
                "- file_path: `{rel_posix}`, size: {size} bytes, mtime: {mtime_iso}, 推断原因: {reason}"
            ));
        }
    }
    res
}

fn format_report(results: &std::collections::BTreeMap<&str, Results>, mode_label: &str) -> String {
    let now = chrono::Local::now()
        .with_timezone(&bjt())
        .format("%Y-%m-%d %H:%M:%S")
        .to_string();
    let mut lines: Vec<String> = Vec::new();
    lines.push("# 文件夹级数据库完整性复核报告".into());
    lines.push(String::new());
    lines.push(format!("> 生成时间：{now} BJT"));
    lines.push(format!("> 模式：{mode_label}"));
    lines.push(String::new());
    lines.push("## 汇总表".into());
    lines.push(String::new());
    lines.push("| db_name | dangling_db_records | unindexed_disk_files | sha256_mismatch |".into());
    lines.push("|---|---|---|---|".into());
    let (mut td, mut tu, mut tm) = (0usize, 0usize, 0usize);
    for name in DB_BUILD_ORDER {
        let Some(r) = results.get(name) else { continue };
        td = td.saturating_add(r.dangling.len());
        tu = tu.saturating_add(r.unindexed.len());
        tm = tm.saturating_add(r.mismatch.len());
        lines.push(format!(
            "| {name} | {} | {} | {} |",
            r.dangling.len(),
            r.unindexed.len(),
            r.mismatch.len()
        ));
    }
    lines.push(format!("| **合计** | **{td}** | **{tu}** | **{tm}** |"));
    lines.push(String::new());

    for (title, get, total) in [
        ("## 详情：dangling_db_records", 0usize, td),
        ("## 详情：unindexed_disk_files", 1, tu),
        ("## 详情：sha256_mismatch", 2, tm),
    ] {
        lines.push(title.into());
        lines.push(String::new());
        let mut any = false;
        for name in DB_BUILD_ORDER {
            let Some(r) = results.get(name) else { continue };
            let recs = match get {
                0 => &r.dangling,
                1 => &r.unindexed,
                _ => &r.mismatch,
            };
            if recs.is_empty() {
                continue;
            }
            any = true;
            lines.push(format!("### {name}"));
            lines.push(String::new());
            lines.extend(recs.iter().cloned());
            lines.push(String::new());
        }
        if !any {
            lines.push("无".into());
            lines.push(String::new());
        }
        let _ = total;
    }

    lines.push("## 建议动作".into());
    lines.push(String::new());
    for (sec, advice, n) in [
        (
            "dangling_db_records",
            "从数据库删除记录（`dbtool register` 维护或手动 DELETE）",
            td,
        ),
        (
            "unindexed_disk_files",
            "使用 `dbtool register` 入库（或按 skip 规则登记豁免）",
            tu,
        ),
        ("sha256_mismatch", "刷新 files 表登记（重算 sha256）", tm),
    ] {
        lines.push(format!("### {sec}"));
        lines.push(String::new());
        lines.push(format!("- 建议：{advice}"));
        lines.push(format!("- 影响数量：{n}"));
        lines.push(String::new());
    }
    lines.join("\n")
}

struct Opts {
    db: String,
    all: bool,
    dry_run: bool,
}

fn parse(args: &[String]) -> std::result::Result<Opts, String> {
    let mut o = Opts {
        db: String::new(),
        all: false,
        dry_run: false,
    };
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--db" => match args.get(i.saturating_add(1)) {
                Some(v) => {
                    o.db = v.clone();
                    i = i.saturating_add(1);
                }
                None => return Err("argument --db: expected one argument".into()),
            },
            "--all" => o.all = true,
            "--dry-run" => o.dry_run = true,
            "-h" | "--help" => {
                print_help();
                return Err(String::new());
            }
            other => return Err(format!("unrecognized arguments: {other}")),
        }
        i = i.saturating_add(1);
    }
    if !o.all && o.db.is_empty() {
        return Err("请指定 --all 或 --db <db_name>".into());
    }
    if o.all && !o.db.is_empty() {
        return Err("--all 与 --db 不可同时使用".into());
    }
    if !o.db.is_empty() && !FOLDER_DB_MAP.iter().any(|c| c.name == o.db) {
        return Err(format!(
            "未知数据库名：{}，可选：{}",
            o.db,
            DB_BUILD_ORDER.join(", ")
        ));
    }
    Ok(o)
}

fn print_help() {
    println!("usage: dbtool audit-folder-db-integrity [--db <db_name> | --all] [--dry-run]");
}

fn main_flow(root: &Path, o: &Opts) -> i32 {
    let targets: Vec<&DbCfg> = if o.all {
        FOLDER_DB_MAP.iter().collect()
    } else {
        FOLDER_DB_MAP.iter().filter(|c| c.name == o.db).collect()
    };
    let mode_label = if o.dry_run {
        "dry-run 预览".to_string()
    } else if o.all {
        "全量复核".to_string()
    } else {
        format!("单库复核（{}）", o.db)
    };
    let mut results: std::collections::BTreeMap<&str, Results> = std::collections::BTreeMap::new();
    for cfg in targets {
        println!("[开始] 复核 {} ...", cfg.name);
        let r = audit_one_db(root, cfg);
        println!(
            "[完成] {}：dangling={}, unindexed={}, mismatch={}（空路径跳过 {}）",
            cfg.name,
            r.dangling.len(),
            r.unindexed.len(),
            r.mismatch.len(),
            r.empty_path
        );
        results.insert(cfg.name, r);
    }
    let report = format_report(&results, &mode_label);
    let log_dir = root.join("script").join("_folder_db_logs");
    let _ = fs::create_dir_all(&log_dir);
    let report_file = log_dir.join("integrity_audit_report.md");
    if let Err(e) = fs::write(&report_file, &report) {
        eprintln!("[错误] 报告写入失败：{e}");
        return 1;
    }
    println!("\n报告已生成：{}", report_file.display());
    0
}

fn selftest() -> Result<ExitCode> {
    let mut fails = 0usize;
    let mut check = |name: &str, cond: bool| {
        if cond {
            println!("  [PASS] {name}");
        } else {
            fails = fails.saturating_add(1);
            println!("  [FAIL] {name}");
        }
    };
    check("skip 前缀命中", is_in_skip_subfolder("a/b/c", &["a"]));
    check("skip 尾斜杠归一", is_in_skip_subfolder("a/b", &["a/"]));
    check("skip 非前缀不误判", !is_in_skip_subfolder("ab/c", &["a"]));
    let t0 = parse_iso("2026-12-09T10:00:00");
    check("ISO 解析合法", t0.is_some());
    check("ISO 解析非法", parse_iso("2026/12/09").is_none());
    let t1 = parse_iso("2026-12-09T11:00:00");
    check(
        "skip 规则优先",
        infer_unindexed_reason("a/x", &["a"], t1, t0) == "skipped_by_rules",
    );
    check(
        "新文件判定",
        infer_unindexed_reason("b/x", &[], t1, t0) == "newly_added",
    );
    check(
        "其余归 others",
        infer_unindexed_reason("b/x", &[], t0, t1) == "others",
    );
    let root = Path::new("D:\\root");
    check(
        "相对路径转 POSIX",
        to_rel_posix(root, &root.join("a").join("b")).as_deref() == Some("a/b"),
    );
    check(
        "非根下返回 None",
        to_rel_posix(root, Path::new("D:\\other\\x")).is_none(),
    );
    if fails == 0 {
        println!("[PASS] audit-folder-db-integrity selftest 全过");
        Ok(ExitCode::from(0))
    } else {
        println!("[FAIL] audit-folder-db-integrity selftest 失败 {fails} 项");
        Ok(ExitCode::from(1))
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    if args.iter().any(|a| a == "--selftest") {
        return selftest();
    }
    match parse(args) {
        Ok(o) => Ok(ExitCode::from(main_flow(root, &o) as u8)),
        Err(msg) if msg.is_empty() => Ok(ExitCode::SUCCESS),
        Err(msg) => {
            eprintln!("dbtool audit-folder-db-integrity: error: {msg}");
            Ok(ExitCode::from(2))
        }
    }
}
