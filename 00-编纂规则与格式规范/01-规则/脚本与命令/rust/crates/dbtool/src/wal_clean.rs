//! `dbtool wal-clean` —— 清理孤立的 WAL/SHM 残留文件（替代 `clean_wal.py`）。
//!
//! 背景：DuckDB／SQLite 在异常退出后会残留 `*.wal`／`*.shm` 文件，导致再次打开时
//! 报错或写入能力受损。本器扫描仓库内两类残留并删除（库文件须处于关闭状态）：
//!   - SQLite：`*.db-wal`、`*.db-shm`
//!   - `DuckDB`：`*.duckdb.wal`、`*.duckdb.wal.tmp`
//!
//! 只读扫描＋删除，不打开数据库；默认 dry-run（只报告），`--apply` 才落盘。
//! 零 unsafe、零第三方依赖。

use anyhow::Result;
use std::path::Path;
use std::process::ExitCode;

/// 需要清扫的残留后缀（按最长匹配排序，避免 `*.wal` 误吞 `*.db-wal`）。
const RESIDUAL_SUFFIXES: &[&str] = &[".duckdb.wal.tmp", ".duckdb.wal", ".db-wal", ".db-shm"];

struct Args {
    apply: bool,
    root: std::path::PathBuf,
}

pub fn run(args: &[String]) -> Result<ExitCode> {
    let parsed = parse(args)?;
    let mut cleaned = 0usize;
    let mut skipped = 0usize;
    walk(&parsed.root, &mut cleaned, &mut skipped, parsed.apply)?;
    if parsed.apply {
        println!("WAL 清理完成：删除 {cleaned} 个残留文件");
    } else {
        println!("[dry-run] 将删除 {cleaned} 个残留文件（加 --apply 落盘）");
    }
    let _ = skipped;
    Ok(ExitCode::SUCCESS)
}

fn parse(args: &[String]) -> Result<Args> {
    let mut apply = false;
    let mut root = std::env::current_dir()?;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--apply" => apply = true,
            "--root" => {
                i = i.saturating_add(1);
                root = std::path::PathBuf::from(
                    args.get(i)
                        .ok_or_else(|| anyhow::anyhow!("--root 缺参数"))?,
                );
            }
            other => anyhow::bail!("未知参数：{other}"),
        }
        i = i.saturating_add(1);
    }
    Ok(Args { apply, root })
}

fn walk(dir: &Path, cleaned: &mut usize, skipped: &mut usize, apply: bool) -> Result<()> {
    let entries = match std::fs::read_dir(dir) {
        Ok(e) => e,
        Err(_) => return Ok(()),
    };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            let name = path.file_name().and_then(|n| n.to_str()).unwrap_or("");
            if name == ".git" || name == "node_modules" || name == "target" {
                continue;
            }
            walk(&path, cleaned, skipped, apply)?;
        } else if let Some(name) = path.file_name().and_then(|n| n.to_str())
            && RESIDUAL_SUFFIXES.iter().any(|s| name.ends_with(s))
        {
            if apply {
                match std::fs::remove_file(&path) {
                    Ok(()) => {
                        println!("  删除：{}", path.display());
                        *cleaned = (*cleaned).saturating_add(1);
                    }
                    Err(e) => {
                        println!("  跳过：{}：{e}", path.display());
                        *skipped = (*skipped).saturating_add(1);
                    }
                }
            } else {
                println!("  将删除：{}", path.display());
                *cleaned = (*cleaned).saturating_add(1);
            }
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn residual_suffixes_match_longest_first() {
        assert!(RESIDUAL_SUFFIXES.contains(&".db-wal"));
        assert!(RESIDUAL_SUFFIXES.contains(&".duckdb.wal.tmp"));
        // `.duckdb.wal.tmp` 必须在 `.duckdb.wal` 之前，否则 ends_with 会误吞
        let tmp = RESIDUAL_SUFFIXES
            .iter()
            .position(|s| *s == ".duckdb.wal.tmp")
            .unwrap();
        let wal = RESIDUAL_SUFFIXES
            .iter()
            .position(|s| *s == ".duckdb.wal")
            .unwrap();
        assert!(tmp < wal);
    }
}
