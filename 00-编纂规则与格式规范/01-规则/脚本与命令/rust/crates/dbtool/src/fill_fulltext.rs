//! `dbtool fill-fulltext` —— 补齐 references_fulltext 的 fulltext（替代 _fill_fulltext_final.py）。
//!
//! 判定「references 中尚无 fulltext」的记录，解析 `file_path` 后提取正文：
//!   - html/htm：去 script/style/等块标签与其余标签后压平空白（native_text）；
//!   - txt：原文（native_text）；
//!   - pdf：PyMuPDF 子进程提取文本层（pymupdf_textlayer，30s 超时）。
//!
//! 写入 fulltext ＋ fulltext_blocks（block_index 真实序号，char_offset 刻意留空）。
//!
//! DB 写入全走 DuckDB CLI；PDF 文本层经 `PYTHON_EXE`（缺省 `python`）子进程，
//! 不 import duckdb。`--dry-run` 只判定不写库。

use anyhow::{Result, bail};
use regex::Regex;
use serde_json::Value;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode, Stdio};
use std::time::{Duration, Instant};

use crate::duck::{query_rows, quote_literal, run_sql_db};

const DB_REL: &str = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb";
const BASE_REL: &str = "04-现代研究文献/03-文献下载";
const MIN_TEXT: usize = 50;

const PDF_WORKER: &str = r#"import pymupdf as fitz, sys
fitz.TOOLS.mupdf_display_errors(False)
p = sys.argv[1]
doc = fitz.open(p)
t = ""
for i in range(len(doc)):
    try: t += doc[i].get_text()
    except Exception: pass
doc.close()
sys.stdout.write("TEXT_START")
sys.stdout.write(t)
sys.stdout.write("TEXT_END")
"#;

enum Outcome {
    Text(String, &'static str),
    NoText,
    Fail,
}

struct Args {
    db: PathBuf,
    root: PathBuf,
    dry_run: bool,
    limit: usize,
    timeout: u64,
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut a = Args {
        db: root.join(DB_REL),
        root: root.to_path_buf(),
        dry_run: false,
        limit: 0,
        timeout: 30,
    };
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--dry-run" => a.dry_run = true,
            "--db" => {
                i += 1;
                a.db = PathBuf::from(argv.get(i).ok_or_else(|| anyhow::anyhow!("--db 缺参数"))?);
            }
            "--limit" => {
                i += 1;
                a.limit = argv
                    .get(i)
                    .ok_or_else(|| anyhow::anyhow!("--limit 缺参数"))?
                    .parse()?;
            }
            "--timeout" => {
                i += 1;
                a.timeout = argv
                    .get(i)
                    .ok_or_else(|| anyhow::anyhow!("--timeout 缺参数"))?
                    .parse()?;
            }
            "--resolve-root" => {
                i += 1;
                a.root = PathBuf::from(
                    argv.get(i)
                        .ok_or_else(|| anyhow::anyhow!("--resolve-root 缺参数"))?,
                );
            }
            other => bail!("未知参数：{other}"),
        }
        i += 1;
    }
    if !a.db.exists() {
        println!("数据库不存在: {}", a.db.display());
        return Ok(ExitCode::from(2));
    }

    let rows = query_rows(
        &a.db,
        "SELECT r.id AS rid, r.filename AS fn, r.file_path AS fp FROM \"references\" r \
         WHERE NOT EXISTS (SELECT 1 FROM fulltext f WHERE f.reference_id = r.id) \
         AND r.filename NOT LIKE 'SFU_PUPS_%' AND r.filename NOT LIKE '%.caj' \
         ORDER BY TRY_CAST(r.id AS BIGINT)",
    )?;
    println!("待处理: {}", rows.len());
    let rows: Vec<&Value> = if a.limit > 0 {
        rows.iter().take(a.limit).collect()
    } else {
        rows.iter().collect()
    };

    let mut next_ft = next_id(&a.db, "fulltext")?;
    let mut next_blk = next_id(&a.db, "fulltext_blocks")?;
    let now = chrono::Local::now()
        .with_timezone(&chrono::FixedOffset::east_opt(8 * 3600).unwrap())
        .format("%Y-%m-%dT%H:%M:%S+08:00")
        .to_string();

    let (mut done, mut no_file, mut no_text, mut fail) = (0usize, 0usize, 0usize, 0usize);
    for (i, row) in rows.iter().enumerate() {
        let rid = row_str(row, "rid");
        let fn_ = row_str(row, "fn");
        let fp = row_str(row, "fp");
        let Some(real) = resolve(&fp, &a.root) else {
            no_file += 1;
            continue;
        };
        let low = fn_.to_lowercase();
        let outcome: Outcome =
            if low.ends_with(".html") || low.ends_with(".htm") || low.ends_with(".txt") {
                match fs::read(&real) {
                    Ok(bytes) => {
                        let raw = String::from_utf8_lossy(&bytes).to_string();
                        let text = if low.ends_with(".html") || low.ends_with(".htm") {
                            strip_html(&raw)
                        } else {
                            raw
                        };
                        if text.trim().chars().count() < MIN_TEXT {
                            Outcome::NoText
                        } else {
                            Outcome::Text(text, "native_text")
                        }
                    }
                    Err(_) => Outcome::Fail,
                }
            } else {
                match pdf_extract(&real, a.timeout) {
                    Some(t) if t.trim().chars().count() >= MIN_TEXT => {
                        Outcome::Text(t, "pymupdf_textlayer")
                    }
                    Some(_) => Outcome::NoText,
                    None => Outcome::Fail,
                }
            };
        let (text, method) = match outcome {
            Outcome::Text(t, m) => (t, m),
            Outcome::NoText => {
                no_text += 1;
                continue;
            }
            Outcome::Fail => {
                fail += 1;
                continue;
            }
        };
        if a.dry_run {
            println!(
                "  [dry-run] 会补 id={} {} method={} 字数={}",
                rid,
                fn_,
                method,
                text.chars().count()
            );
            done += 1;
            continue;
        }
        let sql = format!(
            "INSERT INTO fulltext (id, reference_id, content, char_count, extraction_method, \
             extracted_at, encoding, line_ending) VALUES ({},{},{},{},{},{},{},{});",
            quote_literal(&next_ft.to_string()),
            quote_literal(&rid),
            quote_literal(&text),
            quote_literal(&text.chars().count().to_string()),
            quote_literal(method),
            quote_literal(&now),
            quote_literal("utf-8"),
            quote_literal("LF"),
        );
        run_sql_db(&a.db, &sql)?;
        next_ft += 1;
        for (k, blk) in para_split(&text).iter().enumerate() {
            let sql = format!(
                "INSERT INTO fulltext_blocks (id, reference_id, block_index, block_type, \
                 block_level, block_content) VALUES ({},{},{},{},{},{});",
                quote_literal(&next_blk.to_string()),
                quote_literal(&rid),
                quote_literal(&k.to_string()),
                quote_literal("paragraph"),
                quote_literal("1"),
                quote_literal(blk),
            );
            run_sql_db(&a.db, &sql)?;
            next_blk += 1;
        }
        done += 1;
        if done % 50 == 0 {
            println!("  进度 {}/{}", done, i + 1);
        }
    }
    println!(
        "完成: 写入 {}, 无文件 {}, 无文本层 {}, 失败 {}{}",
        done,
        no_file,
        no_text,
        fail,
        if a.dry_run { "  [dry-run]" } else { "" }
    );
    Ok(ExitCode::SUCCESS)
}

fn row_str(row: &Value, key: &str) -> String {
    row.get(key)
        .map(|v| match v {
            Value::String(s) => s.clone(),
            Value::Null => String::new(),
            other => other.to_string(),
        })
        .unwrap_or_default()
}

fn next_id(db: &Path, table: &str) -> Result<i64> {
    let sql = format!(
        "SELECT MAX(TRY_CAST(id AS BIGINT)) AS m FROM \"{}\" WHERE id IS NOT NULL AND id <> '' \
         AND regexp_matches(id, '^[0-9]+$')",
        table
    );
    let rows = query_rows(db, &sql)?;
    let m = rows
        .first()
        .and_then(|r| r.get("m"))
        .and_then(|v| v.as_i64())
        .unwrap_or(0);
    Ok(m + 1)
}

fn resolve(fp: &str, root: &Path) -> Option<PathBuf> {
    if fp.is_empty() {
        return None;
    }
    let p = fp.replace('\\', "/");
    [root.join(&p), root.join(BASE_REL).join(&p)]
        .into_iter()
        .find(|cand| cand.exists())
}

fn strip_html(html: &str) -> String {
    let comment = Regex::new(r"(?s)<!--.*?-->").expect("comment re");
    let mut text = comment.replace_all(html, " ").to_string();
    for tag in [
        "script", "style", "nav", "header", "footer", "iframe", "form", "aside", "noscript",
    ] {
        let re = Regex::new(&format!(r"(?is)<{tag}[^>]*>.*?</{tag}>")).expect("block re");
        text = re.replace_all(&text, " ").to_string();
    }
    let tags = Regex::new(r"<[^>]+>").expect("tag re");
    text = tags.replace_all(&text, " ").to_string();
    let ws = Regex::new(r"\s+").expect("ws re");
    ws.replace_all(&text, " ").trim().to_string()
}

fn para_split(text: &str) -> Vec<String> {
    let raw: Vec<String> = text
        .split("\n\n")
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .collect();
    let mut paras = Vec::new();
    let mut buf = String::new();
    for p in raw {
        let p: String = p.split_whitespace().collect::<Vec<_>>().join(" ");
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

fn pdf_extract(real: &Path, timeout_secs: u64) -> Option<String> {
    let python = match std::env::var("PYTHON_EXE") {
        Ok(v) if Path::new(&v).is_absolute() => v,
        _ => exe_resolve::resolve("python")
            .to_string_lossy()
            .into_owned(),
    };
    let mut child = Command::new(python)
        .arg("-c")
        .arg(PDF_WORKER)
        .arg(real)
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .spawn()
        .ok()?;
    let deadline = Instant::now() + Duration::from_secs(timeout_secs);
    loop {
        match child.try_wait() {
            Ok(Some(_status)) => break,
            Ok(None) => {
                if Instant::now() >= deadline {
                    let _ = child.kill();
                    let _ = child.wait();
                    return None;
                }
                std::thread::sleep(Duration::from_millis(50));
            }
            Err(_) => {
                let _ = child.kill();
                return None;
            }
        }
    }
    let out = child.wait_with_output().ok()?;
    let text = String::from_utf8_lossy(&out.stdout);
    let start = text.find("TEXT_START")?;
    let rest = &text[start + "TEXT_START".len()..];
    let end = rest.find("TEXT_END")?;
    Some(rest[..end].to_string())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn para_split_matches_python_behavior() {
        // Python 版 buf 合并分支因初始 buf 为空而不可达；实际行为＝逐段追加＋空白归一。
        let p =
            para_split("a\n\nb\n\nthis is a long paragraph that exceeds forty characters in total");
        assert_eq!(p[0], "a");
        assert_eq!(p[1], "b");
        assert_eq!(p.len(), 3);
        let q = para_split("  hello   world  \n\n second   para ");
        assert_eq!(q[0], "hello world");
        assert_eq!(q[1], "second para");
    }

    #[test]
    fn strip_html_removes_script_and_tags() {
        let t = strip_html(
            "<html><script>var x=1;</script><style>a{}</style><p>hello  world</p></html>",
        );
        assert_eq!(t, "hello world");
    }

    #[test]
    fn resolve_rejects_empty() {
        assert!(resolve("", Path::new(".")).is_none());
    }
}
