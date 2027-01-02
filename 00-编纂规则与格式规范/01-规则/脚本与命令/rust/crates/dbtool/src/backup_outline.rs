#![expect(clippy::print_stdout, reason = "CLI 工具正常输出")]
use anyhow::{Result, bail};
use chrono::{Local, NaiveDateTime};
use serde_json::{Value, json};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use walkdir::WalkDir;

use crate::backup::record_run_log;

const DENSE_MINUTES: i64 = 30;
const DENSE_WINDOW_HOURS: i64 = 24;
const DAILY_SLOTS: &[i64] = &[1, 2, 3, 4, 7, 15];

pub struct OutlineArgs {
    pub backup: bool,
    pub prune_only: bool,
    pub list: bool,
}

fn dest_dir(root: &Path) -> PathBuf {
    root.join("12-数据库备份/05-卷册大纲")
}

fn log_path(root: &Path) -> PathBuf {
    root.join("12-数据库备份/backup_log.jsonl")
}

fn scan_stats(src: &Path) -> (u64, u64) {
    let mut n = 0;
    let mut total = 0;
    for e in WalkDir::new(src)
        .into_iter()
        .filter_map(std::result::Result::ok)
    {
        if e.file_type().is_file() {
            n += 1;
            total += fs::metadata(e.path()).map_or(0, |m| m.len());
        }
    }
    (n, total)
}

fn parse_stamp(fname: &str) -> Option<NaiveDateTime> {
    let base = fname.strip_suffix(".tar.gz")?;
    NaiveDateTime::parse_from_str(base, "%Y%m%d_%H%M%S").ok()
}

fn stamps(root: &Path) -> Vec<(NaiveDateTime, String)> {
    let dir = dest_dir(root);
    let mut out = Vec::new();
    if let Ok(rd) = fs::read_dir(dir) {
        for e in rd.flatten() {
            let Some(f) = e.file_name().to_str().map(str::to_string) else {
                continue;
            };
            if let Some(ts) = parse_stamp(&f) {
                out.push((ts, f));
            }
        }
    }
    out.sort_by_key(|(ts, _)| std::cmp::Reverse(*ts));
    out
}

fn backup_one(root: &Path) -> Result<Value> {
    let src = root.join("05-卷册大纲");
    if !src.is_dir() {
        bail!("源目录不存在：{}", src.display());
    }
    let dir = dest_dir(root);
    fs::create_dir_all(&dir)?;
    let stamp = Local::now().format("%Y%m%d_%H%M%S").to_string();
    let gz = dir.join(format!("{stamp}.tar.gz"));
    let (n_files, total_bytes) = scan_stats(&src);
    let gz_name = gz
        .file_name()
        .ok_or_else(|| anyhow::anyhow!("归档路径无文件名：{}", gz.display()))?;
    // `-f` 只收文件名并在归档目录内执行：Git Bash 的 GNU tar 会把盘符冒号当远程主机（TD-034）。
    let status = Command::new(exe_resolve::resolve("tar"))
        .current_dir(&dir)
        .arg("-czf")
        .arg(gz_name)
        .arg("-C")
        .arg(root)
        .arg("05-卷册大纲")
        .output()?;
    let integrity = if status.status.success() {
        "ok".to_string()
    } else {
        format!(
            "failed: {}",
            String::from_utf8_lossy(&status.stderr)
                .trim()
                .chars()
                .take(120)
                .collect::<String>()
        )
    };
    let manifest = json!({
        "op": "backup_outline",
        "target": "05-卷册大纲",
        "backup_file": if integrity == "ok" { Value::String(format!("{stamp}.tar.gz")) } else { Value::Null },
        "timestamp": stamp,
        "file_count": n_files,
        "size_bytes": total_bytes,
        "compressed_size_bytes": fs::metadata(&gz).map_or(0, |m| m.len()),
        "integrity": integrity,
    });
    fs::write(
        dir.join(format!("{stamp}.json")),
        serde_json::to_string_pretty(&manifest)? + "\n",
    )?;
    let mut f = fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open(log_path(root))?;
    use std::io::Write;
    f.write_all((serde_json::to_string(&manifest)? + "\n").as_bytes())?;
    println!(
        "[备份] 05-卷册大纲 -> {}.tar.gz ({} 文件 {:.1}MB -> gz {:.1}MB, integrity={})",
        stamp,
        n_files,
        total_bytes as f64 / 1048576.0,
        fs::metadata(&gz).map_or(0, |m| m.len()) as f64 / 1048576.0,
        manifest
            .get("integrity")
            .and_then(Value::as_str)
            .unwrap_or("")
    );
    Ok(manifest)
}

fn prune_one(root: &Path, now: NaiveDateTime) -> (Vec<String>, Vec<String>) {
    let stamped = stamps(root);
    let mut keep: Vec<String> = Vec::new();
    if let Some((_, latest)) = stamped.first() {
        let window_start = now - chrono::Duration::hours(DENSE_WINDOW_HOURS);
        let mut buckets: std::collections::HashMap<i64, &String> = std::collections::HashMap::new();
        for (ts, f) in &stamped {
            if *ts >= window_start {
                let age = (now - *ts).num_seconds();
                buckets.entry(age / (DENSE_MINUTES * 60)).or_insert(f);
            }
        }
        keep.extend(buckets.values().map(|s| (*s).clone()));
        for days in DAILY_SLOTS {
            for (ts, f) in &stamped {
                if keep.contains(f) {
                    continue;
                }
                if (now - *ts).num_seconds() >= days * 86400 {
                    keep.push(f.clone());
                    break;
                }
            }
        }
        if !keep.contains(latest) {
            keep.push(latest.clone());
        }
    }
    let removed = stamped
        .iter()
        .map(|(_, f)| f.clone())
        .filter(|f| !keep.contains(f))
        .collect();
    (keep, removed)
}

fn prune_execute(root: &Path, removed: &[String]) {
    let dir = dest_dir(root);
    for f in removed {
        let base = f.strip_suffix(".tar.gz").unwrap_or(f);
        for target in [f.clone(), format!("{base}.json")] {
            let _ = fs::remove_file(dir.join(target));
        }
    }
    if !removed.is_empty() {
        println!("[轮换] 05-卷册大纲 清理 {} 份", removed.len());
    }
}

fn cmd_list(root: &Path) {
    let now = Local::now().naive_local();
    let files = stamps(root);
    let size: u64 = files
        .iter()
        .filter_map(|(_, f)| fs::metadata(dest_dir(root).join(f)).ok())
        .map(|m| m.len())
        .sum();
    let (keep, _) = prune_one(root, now);
    println!(
        "05-卷册大纲 备份 {} 份 | {:.1} MB（压缩态） | 轮换后保留 {} 份",
        files.len(),
        size as f64 / 1048576.0,
        keep.len()
    );
}

pub fn run(root: &Path, args: OutlineArgs) -> Result<()> {
    let now = Local::now().naive_local();
    if args.list {
        cmd_list(root);
        return Ok(());
    }
    if args.prune_only {
        let (_, removed) = prune_one(root, now);
        prune_execute(root, &removed);
        return Ok(());
    }
    if args.backup {
        let m = backup_one(root)?;
        let (_, removed) = prune_one(root, now);
        prune_execute(root, &removed);
        let good = m.get("integrity").and_then(Value::as_str) == Some("ok");
        record_run_log(good, "dbtool backup-outline");
        if !good {
            bail!("大纲备份失败");
        }
        return Ok(());
    }
    bail!("请指定 --backup、--prune-only 或 --list")
}
