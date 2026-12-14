//! `dbtool ingest-all` —— 全量入库（替代 _full_ingest_all.py）。
//!
//! 扫描下载根（缺省 `04-现代研究文献/03-文献下载`）下未入库文件，按格式提取正文后写入
//! `references_fulltext` 库的 `references`／`fulltext`／`fulltext_blocks`，并对已存在
//! 的 `sha256` 记 `reference_duplicates`：
//!   - html/htm：去 script/style/nav 等块标签与其余标签后压平空白（native_text）；
//!   - md/txt/srt/vtt：原文（native_text）；
//!   - pdf：PyMuPDF 文本层，经 `PYTHON_EXE`（缺省 `python`）子进程（pymupdf_textlayer）；
//!   - epub：ebooklib，经 `PYTHON_EXE` 子进程（native_text）。
//!
//! 幂等：filename／file_path／sha256 三重去重，同键二跑不重复插入。`--dry-run` 只判重不写库。
//!
//! DB 写入走 DuckDB CLI；PDF／EPUB 文本层经 `PYTHON_EXE` 子进程，不 import duckdb。
//! 缺 PDF／EPUB 依赖时对应格式计为「无文本/待OCR」（no_text），不中断整批，与 Python 一致。

use anyhow::{Context, Result, bail};
use regex::Regex;
use sha2::{Digest, Sha256};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode, Stdio};
use std::time::Duration;
use walkdir::WalkDir;

use crate::duck::{query_rows, quote_literal, run_sql_db};

const DB_REL: &str = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb";
const BASE_DIR_REL: &str = "04-现代研究文献/03-文献下载";
const MERGED_BY: &str = "full_ingest_duckdb_20261017";
const MIN_TEXT: usize = 50;
const NUM_ID_RE: &str = "^[0-9]+$";

const PDF_WORKER: &str = r##"import pymupdf as fitz, sys
fitz.TOOLS.mupdf_display_errors(False)
p = sys.argv[1]
try:
    doc = fitz.open(p)
except Exception:
    sys.stderr.write("OPENFAIL")
    sys.exit(3)
t = ""
for i in range(len(doc)):
    try: t += doc[i].get_text()
    except Exception: pass
doc.close()
sys.stdout.buffer.write(b"TEXT_START")
sys.stdout.buffer.write(t.encode("utf-8"))
sys.stdout.buffer.write(b"TEXT_END")
"##;

const EPUB_WORKER: &str = r##"import re, sys, ebooklib
from ebooklib import epub
def ex(h):
    h = re.sub(r"<(script|style|nav|header|footer|iframe|form|aside|noscript)[^>]*>.*?</\1>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->", " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", h).strip()
b = epub.read_epub(sys.argv[1])
parts = []
for it in b.get_items_of_type(ebooklib.ITEM_DOCUMENT):
    parts.append(ex(it.get_content().decode("utf-8", errors="ignore")))
body = "\n\n".join(p for p in parts if p)
sys.stdout.buffer.write(b"TEXT_START")
sys.stdout.buffer.write(body.encode("utf-8", "replace"))
sys.stdout.buffer.write(b"TEXT_END")
"##;

const SKIP_DIRS: &[&str] = &["ocr", "00-临时放置", "10-无关文件"];
const ACCEPT_EXT: &[&str] = &[
    ".pdf", ".html", ".htm", ".md", ".txt", ".srt", ".vtt", ".epub",
];

struct Args {
    db: PathBuf,
    base_dir: PathBuf,
    dry_run: bool,
    limit: usize,
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let args = parse(root, argv)?;
    if !args.db.exists() {
        println!("数据库不存在: {}", args.db.display());
        return Ok(ExitCode::from(2));
    }
    if !args.base_dir.is_dir() {
        println!("下载目录不存在: {}", args.base_dir.display());
        return Ok(ExitCode::from(2));
    }
    dep_report();

    let base_norm = normalize(&args.base_dir);
    // rel 一律相对仓库根计算（与既有行同形）；沙箱目录不在仓库内时回退 CWD。
    let base_ref = if base_norm.starts_with(normalize(root)) {
        root.to_path_buf()
    } else {
        std::env::current_dir().unwrap_or_else(|_| root.to_path_buf())
    };

    let (existing_fns, existing_paths, existing_shas) = load_existing(&args.db)?;
    let mut files = collect_files(&args.base_dir, &base_ref, &existing_fns, &existing_paths);
    println!("未入库文件: {}", files.len());
    if args.limit > 0 {
        files.truncate(args.limit);
    }

    let now = now_str();
    let mut next_ref = next_id(&args.db, "references")?;
    let mut next_dup = next_id(&args.db, "reference_duplicates")?;
    let mut next_ft = next_id(&args.db, "fulltext")?;
    let mut next_blk = next_id(&args.db, "fulltext_blocks")?;

    let mut done = 0usize;
    let mut no_text = 0usize;
    let mut dup = 0usize;
    let mut fail = 0usize;
    for (i, (fp, fn_, rel)) in files.iter().enumerate() {
        let low = fn_.to_lowercase();
        let head: Vec<u8> = fs::read(fp)
            .map(|b| {
                let mut h = vec![0u8; 4];
                let n = b.len().min(4);
                h[..n].copy_from_slice(&b[..n]);
                h
            })
            .unwrap_or_default();
        if low.ends_with(".pdf") && head != b"%PDF" {
            fail += 1;
            continue;
        }
        let sha = match sha256_file(fp) {
            Ok(s) => s,
            Err(_) => {
                fail += 1;
                continue;
            }
        };
        if existing_shas.contains(&sha) {
            let row = query_rows(
                &args.db,
                &format!(
                    "SELECT id FROM \"references\" WHERE sha256 = {} LIMIT 1",
                    quote_literal(&sha)
                ),
            )?;
            if !args.dry_run {
                let primary = row
                    .first()
                    .and_then(|r| r.get("id"))
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .to_string();
                let note = format!("sha256 dup for {fn_}");
                let sql = format!(
                    "MERGE INTO \"reference_duplicates\" AS t USING (SELECT {} AS id, {} AS primary_id, {} AS dup_id, {} AS dup_type, {} AS match_score, {} AS match_fields, {} AS merged_at, {} AS merged_by, {} AS note) AS s ON t.primary_reference_id = s.primary_id AND t.duplicate_reference_id = s.dup_id AND t.duplicate_type = s.dup_type WHEN NOT MATCHED THEN INSERT (id, primary_reference_id, duplicate_reference_id, duplicate_type, match_score, match_fields, merged_at, merged_by, merge_notes) VALUES (s.id, s.primary_id, s.dup_id, s.dup_type, s.match_score, s.match_fields, s.merged_at, s.merged_by, s.note)",
                    quote_literal(&next_dup.to_string()),
                    quote_literal(&primary),
                    quote_literal("0"),
                    quote_literal("sha256"),
                    quote_literal("1.0"),
                    quote_literal("sha256"),
                    quote_literal(&now),
                    quote_literal(MERGED_BY),
                    quote_literal(&note),
                );
                run_sql_db(&args.db, &sql)?;
                next_dup += 1;
            }
            dup += 1;
            continue;
        }
        let outcome = match extract_text(fp, &low) {
            Ok(o) => o,
            Err(_) => {
                fail += 1;
                continue;
            }
        };
        let (text, method) = match outcome {
            None => {
                no_text += 1;
                continue;
            }
            Some(tm) => tm,
        };
        if args.dry_run {
            println!(
                "  [dry-run] 会入库 {} method={} 字数={}",
                rel,
                method,
                text.chars().count()
            );
            done += 1;
            continue;
        }
        let rid = next_ref.to_string();
        let title = title_of(fn_);
        let ext = low.rsplit('.').next().unwrap_or("");
        let fmt = match ext {
            "html" | "htm" => "html",
            "md" => "md",
            "epub" => "epub",
            _ => "txt",
        };
        let size = fs::metadata(fp).map(|m| m.len()).unwrap_or(0);
        let refs_sql = format!(
            // `references` 是 `reference` 的只读视图，DuckDB 拒绝对视图 INSERT；登记须写基表。
            "INSERT INTO reference (id, title, author, year, format, file_path, filename, sha256, file_size, source_tier, created_at, updated_at, ocr_status) VALUES ({}, {}, {}, NULL, {}, {}, {}, {}, {}, {}, {}, {}, {});",
            quote_literal(&rid),
            quote_literal(&title),
            quote_literal("unknown"),
            quote_literal(fmt),
            quote_literal(rel),
            quote_literal(fn_),
            quote_literal(&sha),
            quote_literal(&size.to_string()),
            quote_literal("primary"),
            quote_literal(&now),
            quote_literal(&now),
            quote_literal("verified"),
        );
        run_sql_db(&args.db, &refs_sql)?;
        next_ref += 1;

        let ft_sql = format!(
            "INSERT INTO fulltext (id, reference_id, content, char_count, extraction_method, extracted_at, encoding, line_ending) VALUES ({}, {}, {}, {}, {}, {}, {}, {});",
            quote_literal(&next_ft.to_string()),
            quote_literal(&rid),
            quote_literal(&text),
            quote_literal(&text.chars().count().to_string()),
            quote_literal(method),
            quote_literal(&now),
            quote_literal("utf-8"),
            quote_literal("LF"),
        );
        run_sql_db(&args.db, &ft_sql)?;
        next_ft += 1;
        for (k, blk) in para_split(&text).iter().enumerate() {
            let sql = format!(
                "INSERT INTO fulltext_blocks (id, reference_id, block_index, block_type, block_level, block_content) VALUES ({}, {}, {}, {}, {}, {});",
                quote_literal(&next_blk.to_string()),
                quote_literal(&rid),
                quote_literal(&k.to_string()),
                quote_literal("paragraph"),
                quote_literal("1"),
                quote_literal(blk),
            );
            run_sql_db(&args.db, &sql)?;
            next_blk += 1;
        }
        done += 1;
        if done % 100 == 0 {
            println!("  进度 {}/{}", done, i + 1);
        }
    }
    println!(
        "完成: 入库 {}, 无文本/待OCR {}, sha256重复 {}, 失败 {}{}",
        done,
        no_text,
        dup,
        fail,
        if args.dry_run { "  [dry-run]" } else { "" },
    );
    Ok(ExitCode::SUCCESS)
}

fn parse(root: &Path, argv: &[String]) -> Result<Args> {
    let mut db = root.join(DB_REL);
    let mut base_dir = root.join(BASE_DIR_REL);
    let mut resolve_root = None;
    let mut dry_run = false;
    let mut limit = 0usize;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--dry-run" => dry_run = true,
            "--db" => {
                i += 1;
                db = PathBuf::from(argv.get(i).ok_or_else(|| anyhow::anyhow!("--db 缺参数"))?);
            }
            "--base-dir" => {
                i += 1;
                base_dir = PathBuf::from(
                    argv.get(i)
                        .ok_or_else(|| anyhow::anyhow!("--base-dir 缺参数"))?,
                );
            }
            "--resolve-root" => {
                i += 1;
                resolve_root = Some(PathBuf::from(
                    argv.get(i)
                        .ok_or_else(|| anyhow::anyhow!("--resolve-root 缺参数"))?,
                ));
            }
            "--limit" => {
                i += 1;
                limit = argv
                    .get(i)
                    .ok_or_else(|| anyhow::anyhow!("--limit 缺参数"))?
                    .parse()?;
            }
            other => bail!("未知参数：{other}"),
        }
        i += 1;
    }
    // --resolve-root 覆盖 root（沙箱场景：db/base-dir 相对沙箱根解析）。
    if let Some(rr) = resolve_root {
        if !db.is_absolute() {
            db = rr.join(DB_REL);
        }
        if !base_dir.is_absolute() {
            // 显式给出的相对 --base-dir 应相对沙箱根解析；只有缺省值才回落到下载根。
            base_dir = rr.join(&base_dir);
        }
    }
    Ok(Args {
        db,
        base_dir,
        dry_run,
        limit,
    })
}

// ── 依赖探测 ──────────────────────────────────────────────────────────────────

/// 探测 PDF（PyMuPDF）／EPUB（ebooklib）依赖；缺失者对应格式计为无文本，不中断整批。
fn dep_report() {
    let mut miss: Vec<&str> = Vec::new();
    if !python_import_ok("fitz") {
        miss.push("fitz");
    }
    if !python_import_ok("ebooklib") {
        miss.push("ebooklib");
    }
    if !miss.is_empty() {
        let why = |m: &str| match m {
            "fitz" => "PDF 文本层",
            _ => "EPUB",
        };
        let parts: Vec<String> = miss.iter().map(|m| format!("{m}（{}）", why(m))).collect();
        println!(
            "[依赖缺失] {} — 对应格式计为「无文本/待OCR」，其余格式正常入库",
            parts.join("；")
        );
    }
}

fn python_import_ok(mod_: &str) -> bool {
    let python = match std::env::var("PYTHON_EXE") {
        Ok(v) if std::path::Path::new(&v).is_absolute() => v,
        _ => exe_resolve::resolve("python")
            .to_string_lossy()
            .into_owned(),
    };
    Command::new(python)
        .arg("-c")
        .arg(format!("import {mod_}"))
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .status()
        .map(|s| s.success())
        .unwrap_or(false)
}

// ── 既有键加载 ────────────────────────────────────────────────────────────────

fn load_existing(
    db: &Path,
) -> Result<(
    std::collections::HashSet<String>,
    std::collections::HashSet<String>,
    std::collections::HashSet<String>,
)> {
    let fns = single_col(
        db,
        "SELECT filename FROM \"references\" WHERE filename IS NOT NULL AND filename <> ''",
    )?;
    let paths = single_col(
        db,
        "SELECT file_path FROM \"references\" WHERE file_path IS NOT NULL AND file_path <> ''",
    )?
    .into_iter()
    .map(|p| p.replace('\\', "/"))
    .collect();
    let shas = single_col(
        db,
        "SELECT sha256 FROM \"references\" WHERE sha256 IS NOT NULL AND sha256 <> ''",
    )?;
    Ok((fns, paths, shas))
}

fn single_col(db: &Path, sql: &str) -> Result<std::collections::HashSet<String>> {
    let rows = query_rows(db, sql)?;
    let mut set = std::collections::HashSet::new();
    for r in rows {
        if let Some(s) = r
            .get("filename")
            .or_else(|| r.get("file_path"))
            .or_else(|| r.get("sha256"))
            .and_then(|v| v.as_str())
        {
            if !s.is_empty() {
                set.insert(s.to_string());
            }
        }
    }
    Ok(set)
}

// ── 文件收集 ──────────────────────────────────────────────────────────────────

fn collect_files(
    base_dir: &Path,
    base_ref: &Path,
    existing_fns: &std::collections::HashSet<String>,
    existing_paths: &std::collections::HashSet<String>,
) -> Vec<(PathBuf, String, String)> {
    let mut files: Vec<(PathBuf, String, String)> = Vec::new();
    for entry in WalkDir::new(base_dir)
        .into_iter()
        .filter_entry(|e| !is_skipped_dir(e))
    {
        let entry = match entry {
            Ok(e) => e,
            Err(_) => continue,
        };
        if !entry.file_type().is_file() {
            continue;
        }
        let p = entry.path();
        let name = match p.file_name().and_then(|s| s.to_str()) {
            Some(n) => n.to_string(),
            None => continue,
        };
        if name.starts_with("._") {
            continue;
        }
        let low = name.to_lowercase();
        if !ACCEPT_EXT.iter().any(|ext| low.ends_with(ext)) {
            continue;
        }
        let rel = rel_to(p, base_ref);
        // 与 Python 一致：文件名或相对路径已在库则跳过（收集阶段三重去重之二者）。
        if existing_fns.contains(&name) || existing_paths.contains(&rel) {
            continue;
        }
        files.push((p.to_path_buf(), name, rel));
    }
    files
}

fn is_skipped_dir(entry: &walkdir::DirEntry) -> bool {
    entry.file_type().is_dir()
        && entry
            .file_name()
            .to_str()
            .map(|n| SKIP_DIRS.contains(&n))
            .unwrap_or(false)
}

fn rel_to(p: &Path, base_ref: &Path) -> String {
    let rel = p.strip_prefix(base_ref).unwrap_or(p);
    rel.to_string_lossy().replace('\\', "/")
}

// ── 文本提取 ──────────────────────────────────────────────────────────────────

/// 返回 Ok(Some((text, method)))／Ok(None)（无文本或该格式依赖缺失）／Err（IO 等异常）。
fn extract_text(fp: &Path, low: &str) -> Result<Option<(String, &'static str)>> {
    if low.ends_with(".html") || low.ends_with(".htm") {
        let raw = read_text_ignore(fp)?;
        let text = extract_html_text(&raw);
        return Ok(if text.chars().count() > MIN_TEXT {
            Some((text, "native_text"))
        } else {
            None
        });
    }
    if low.ends_with(".md")
        || low.ends_with(".txt")
        || low.ends_with(".srt")
        || low.ends_with(".vtt")
    {
        // 与 Python 一致：入库存**未 trim** 的原文，仅用 trim 后的长度过阈值。
        let text = read_text_ignore(fp)?;
        return Ok(if text.trim().chars().count() > MIN_TEXT {
            Some((text, "native_text"))
        } else {
            None
        });
    }
    if low.ends_with(".pdf") {
        // 对齐 Python：fitz.open() 失败会冒泡到外层 except → 计为 fail（Err），
        // 而非 no_text。文本过短才计为 no_text（Ok(None)）。
        return match pdf_extract(fp, 30) {
            WorkerOut::OpenFail => Err(anyhow::anyhow!("pdf open failed")),
            WorkerOut::Text(t) if t.trim().chars().count() > MIN_TEXT => {
                Ok(Some((t, "pymupdf_textlayer")))
            }
            WorkerOut::Text(_) => Ok(None),
            WorkerOut::NoText => Ok(None),
        };
    }
    if low.ends_with(".epub") {
        return match epub_extract(fp, 30) {
            WorkerOut::OpenFail => Err(anyhow::anyhow!("epub open failed")),
            WorkerOut::Text(t) if t.chars().count() > MIN_TEXT => Ok(Some((t, "native_text"))),
            WorkerOut::Text(_) => Ok(None),
            WorkerOut::NoText => Ok(None),
        };
    }
    Ok(None)
}

/// 以 UTF-8 读取并**丢弃**非法字节序列（等价 Python `errors="ignore"`）：
/// 与 `from_utf8_lossy`（替换为 U+FFFD）不同，后者会使 char_count 虚高。
fn read_text_ignore(p: &Path) -> Result<String> {
    let bytes = fs::read(p).with_context(|| format!("读取失败 {}", p.display()))?;
    let mut out = String::with_capacity(bytes.len());
    let mut i = 0;
    while i < bytes.len() {
        match std::str::from_utf8(&bytes[i..]) {
            Ok(s) => {
                out.push_str(s);
                break;
            }
            Err(e) => {
                let valid = e.valid_up_to();
                out.push_str(std::str::from_utf8(&bytes[i..i + valid]).unwrap_or(""));
                i += valid + e.error_len().unwrap_or(1);
            }
        }
    }
    // 对齐 Python 文本模式 open() 的通用换行：\r\n → \n，孤立 \r → \n。
    // 否则 CRLF 文件字数会多算（每个 \r 多 1）。
    if out.contains('\r') {
        out = out.replace("\r\n", "\n").replace('\r', "\n");
    }
    Ok(out)
}

fn extract_html_text(html: &str) -> String {
    // 逐块标签独立去除（不用反向引用，Rust regex 不支持；与既有 strip_html 同构，
    // 对不嵌套不同块标签的网页等价于 Python 的反向引用单正则）。
    let mut text = html.to_string();
    for tag in [
        "script", "style", "nav", "header", "footer", "iframe", "form", "aside", "noscript",
    ] {
        let re = Regex::new(&format!(r"(?is)<{tag}[^>]*>.*?</{tag}>")).expect("block re");
        text = re.replace_all(&text, " ").to_string();
    }
    let comment = Regex::new(r"(?s)<!--.*?-->").expect("comment re");
    text = comment.replace_all(&text, " ").to_string();
    let tags = Regex::new(r"<[^>]+>").expect("tag re");
    text = tags.replace_all(&text, " ").to_string();
    // 对齐 Python re 的 \s 语义：Rust \s（Unicode）缺 U+001C—U+001F，需并补，
    // 否则误带控制符的二进制噪声文件字数会与 Python 不一致。
    let ws = Regex::new(r"[\s\x1c-\x1f]+").expect("ws re");
    ws.replace_all(&text, " ").trim().to_string()
}

fn para_split(text: &str) -> Vec<String> {
    // 对齐 Python str.split() 的空白定义（含 U+001C—U+001F），故用显式类而非
    // split_whitespace（其 Unicode White_Space 不含这些 C0 控制符）。
    let ws = Regex::new(r"[\s\x1c-\x1f]+").expect("ws re");
    let raw: Vec<String> = text
        .split("\n\n")
        .map(|s| {
            ws.split(s)
                .filter(|p| !p.is_empty())
                .collect::<Vec<_>>()
                .join(" ")
        })
        .filter(|s| !s.is_empty())
        .collect();
    let mut paras = Vec::new();
    let mut buf = String::new();
    for p in raw {
        if p.chars().count() < 40 && !buf.is_empty() {
            buf.push(' ');
            buf.push_str(&p);
            if buf.chars().count() >= 40 {
                paras.push(buf.clone());
                buf.clear();
            }
        } else {
            if !buf.is_empty() {
                paras.push(buf.clone());
                buf.clear();
            }
            paras.push(p);
        }
    }
    if !buf.is_empty() {
        paras.push(buf);
    }
    paras
}

fn title_of(fn_: &str) -> String {
    let stem = match fn_.rfind('.') {
        Some(idx) => &fn_[..idx],
        None => fn_,
    };
    stem.replace(['_', '-'], " ")
}

// ── PDF／EPUB 文本层（PYTHON_EXE 子进程） ──────────────────────────────────────

fn pdf_extract(fp: &Path, timeout_secs: u64) -> WorkerOut {
    run_worker(fp, PDF_WORKER, timeout_secs)
}

fn epub_extract(fp: &Path, timeout_secs: u64) -> WorkerOut {
    run_worker(fp, EPUB_WORKER, timeout_secs)
}

enum WorkerOut {
    Text(String),
    /// fitz.open() 等打开失败（Python 外层的 fail 计数，与 no_text 区分）。
    OpenFail,
    /// 依赖缺失／超时／其他非成功退出（计为无文本）。
    NoText,
}

fn run_worker(fp: &Path, worker: &str, timeout_secs: u64) -> WorkerOut {
    let python = match std::env::var("PYTHON_EXE") {
        Ok(v) if std::path::Path::new(&v).is_absolute() => v,
        _ => exe_resolve::resolve("python")
            .to_string_lossy()
            .into_owned(),
    };
    let mut child = match Command::new(python)
        .arg("-c")
        .arg(worker)
        .arg(fp)
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
    {
        Ok(c) => c,
        Err(_) => return WorkerOut::NoText,
    };
    // 关键：必须边等边抽干 stdout，否则 worker 输出量大时管道缓冲填满会互锁
    // （父进程空等子进程退出、子进程阻塞在写管道）。故用线程读 stdout，主线程带超时 wait。
    let mut stdout = match child.stdout.take() {
        Some(s) => s,
        None => return WorkerOut::NoText,
    };
    let reader = std::thread::spawn(move || {
        let mut buf = Vec::new();
        let _ = std::io::Read::read_to_end(&mut stdout, &mut buf);
        buf
    });
    let deadline = std::time::Instant::now() + Duration::from_secs(timeout_secs);
    let status = loop {
        match child.try_wait() {
            Ok(Some(s)) => break s,
            Ok(None) => {
                if std::time::Instant::now() >= deadline {
                    let _ = child.kill();
                    let _ = child.wait();
                    return WorkerOut::NoText;
                }
                std::thread::sleep(Duration::from_millis(50));
            }
            Err(_) => return WorkerOut::NoText,
        }
    };
    let out = match reader.join() {
        Ok(o) => o,
        Err(_) => return WorkerOut::NoText,
    };
    // worker 打开失败（exit 3，stderr 标 OPENFAIL）→ 计为 fail，与 Python 外层 except 对齐。
    if !status.success() {
        if status.code() == Some(3) {
            return WorkerOut::OpenFail;
        }
        return WorkerOut::NoText;
    }
    let text = String::from_utf8_lossy(&out).to_string();
    let start = match text.find("TEXT_START") {
        Some(s) => s,
        None => return WorkerOut::NoText,
    };
    let rest = &text[start + "TEXT_START".len()..];
    let end = match rest.find("TEXT_END") {
        Some(e) => e,
        None => return WorkerOut::NoText,
    };
    WorkerOut::Text(rest[..end].to_string())
}

// ── 杂项 ──────────────────────────────────────────────────────────────────────

fn sha256_file(p: &Path) -> Result<String> {
    let mut h = Sha256::new();
    let mut f = fs::File::open(p).with_context(|| format!("打开失败 {}", p.display()))?;
    // 栈缓冲不宜过大：Windows 主线程栈仅 1 MB，1 MiB 缓冲会溢出栈。
    let mut buf = [0u8; 64 * 1024];
    loop {
        let n = std::io::Read::read(&mut f, &mut buf)?;
        if n == 0 {
            break;
        }
        h.update(&buf[..n]);
    }
    Ok(crate::hashhex::hex(h.finalize().as_ref()))
}

fn next_id(db: &Path, table: &str) -> Result<i64> {
    let sql = format!(
        "SELECT MAX(TRY_CAST(id AS BIGINT)) AS m FROM \"{}\" WHERE id IS NOT NULL AND id <> '' AND regexp_matches(id, '{}')",
        table, NUM_ID_RE
    );
    let rows = query_rows(db, &sql)?;
    let m = rows
        .first()
        .and_then(|r| r.get("m"))
        .and_then(|v| v.as_i64())
        .unwrap_or(0);
    Ok(m + 1)
}

fn now_str() -> String {
    chrono::Local::now()
        .with_timezone(&chrono::FixedOffset::east_opt(8 * 3600).unwrap())
        .format("%Y-%m-%dT%H:%M:%S+08:00")
        .to_string()
}

fn normalize(p: &Path) -> PathBuf {
    fs::canonicalize(p).unwrap_or_else(|_| p.to_path_buf())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn para_split_matches_python_behavior() {
        let p =
            para_split("a\n\nb\n\nthis is a long paragraph that exceeds forty characters in total");
        assert_eq!(p[0], "a");
        assert_eq!(p[1], "b");
        assert_eq!(p.len(), 3);
    }

    #[test]
    fn extract_html_text_strips_blocks_and_tags() {
        let t = extract_html_text(
            "<html><script>var x=1;</script><style>a{}</style><p>hello  world</p></html>",
        );
        assert_eq!(t, "hello world");
    }

    #[test]
    fn title_of_replaces_separators() {
        assert_eq!(title_of("Some_Paper-2020.pdf"), "Some Paper 2020");
        assert_eq!(title_of("noext"), "noext");
    }

    #[test]
    fn ws_class_matches_python_s() {
        // Python re 的 \s 含 U+001C—U+001F（FS/GS/RS/US），Rust \s（Unicode）不含，
        // 故显式并入。验证这些控制符被折叠为单个空格。
        let re = Regex::new(r"[\s\x1c-\x1f]+").unwrap();
        assert_eq!(re.replace_all("a\u{1e}\u{1e}b", " "), "a b");
        assert_eq!(re.replace_all("a\u{1c}b", " "), "a b");
        // 普通空格与换行同样折叠。
        assert_eq!(re.replace_all("a   \n  b", " "), "a b");
    }

    #[test]
    fn read_text_ignore_drops_invalid_utf8() {
        // 等价 Python errors="ignore"：非法字节被丢弃，而非替换为 U+FFFD。
        let dir = std::env::temp_dir().join(format!("ingest_ignore_{}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        let p = dir.join("f.txt");
        // "ab" + 0xFF(非法) + "cd"
        fs::write(&p, b"ab\xffcd").unwrap();
        let s = read_text_ignore(&p).unwrap();
        assert_eq!(s, "abcd");
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn read_text_ignore_universal_newlines() {
        // 对齐 Python 文本模式 open() 默认通用换行：\r\n → \n、孤立 \r → \n。
        let dir = std::env::temp_dir().join(format!("ingest_nl_{}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        let p = dir.join("f.txt");
        fs::write(&p, b"a\r\nb\rc\n").unwrap();
        let s = read_text_ignore(&p).unwrap();
        assert_eq!(s, "a\nb\nc\n");
        let _ = fs::remove_dir_all(&dir);
    }
}
