use anyhow::{Context, Result, bail};
use serde_json::Value;
use std::env;
use std::io::Write;
use std::path::Path;
use std::process::{Command, Stdio};

/// `DuckDB` 可执行文件：`DUCKDB_BIN` 仅在为绝对路径时采用；否则先经 `exe_resolve`
/// 在 PATH 的绝对目录中解析（绝不返回裸名，避免 Windows 当前目录优先搜索，CWE-426），
/// 解析不到时回落常见安装位置。
///
/// 回落是为 S4U 计划任务：S4U 不加载用户环境，winget 安装的 `duckdb.exe` 只在用户 PATH
/// 里（`%LOCALAPPDATA%\Microsoft\WinGet\Links`），系统 PATH 没有（2026-12-15 实测）。
#[must_use]
pub fn cli_exe() -> String {
    if let Ok(v) = env::var("DUCKDB_BIN")
        && Path::new(&v).is_absolute()
    {
        return v;
    }
    let resolved = exe_resolve::resolve("duckdb");
    if resolved.is_file() {
        return resolved.to_string_lossy().into_owned();
    }
    if let Some(found) = fallback_candidates().into_iter().find(|p| p.is_file()) {
        return found.to_string_lossy().into_owned();
    }
    resolved.to_string_lossy().into_owned()
}

fn fallback_candidates() -> Vec<std::path::PathBuf> {
    let mut out = Vec::new();
    if let Ok(v) = env::var("LOCALAPPDATA") {
        out.push(Path::new(&v).join("Microsoft/WinGet/Links/duckdb.exe"));
    }
    if let Ok(v) = env::var("USERPROFILE") {
        out.push(Path::new(&v).join("AppData/Local/Microsoft/WinGet/Links/duckdb.exe"));
    }
    out.push(std::path::PathBuf::from(
        r"C:\Program Files\DuckDB\duckdb.exe",
    ));
    out
}

/// 固定参数、SQL 走 stdin：不把动态路径拼进命令行参数。
pub fn run_sql_stdin(sql: &str, json: bool) -> Result<String> {
    let mut cmd = Command::new(cli_exe());
    if json {
        cmd.arg("-json");
    }
    let mut child = cmd
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .context("无法执行 duckdb")?;
    if let Some(mut stdin) = child.stdin.take() {
        stdin.write_all(sql.as_bytes())?;
    }
    let out = child.wait_with_output()?;
    if !out.status.success() {
        bail!(
            "duckdb 执行失败：{}",
            String::from_utf8_lossy(&out.stderr).trim()
        );
    }
    Ok(String::from_utf8_lossy(&out.stdout).to_string())
}

/// 以指定库为当前库执行 SQL（stdin 传 SQL，不拼命令行参数）。
pub fn run_sql_db(db: &Path, sql: &str) -> Result<()> {
    let mut child = Command::new(cli_exe())
        .arg(db)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .with_context(|| format!("无法执行 {} {}", cli_exe(), db.display()))?;
    if let Some(mut stdin) = child.stdin.take() {
        stdin.write_all(sql.as_bytes())?;
    }
    let out = child.wait_with_output()?;
    if !out.status.success() {
        bail!(
            "duckdb 执行失败（{}）：{}",
            db.display(),
            String::from_utf8_lossy(&out.stderr).trim()
        );
    }
    Ok(())
}

pub fn cli_version() -> Result<String> {
    let out = Command::new(cli_exe())
        .arg("--version")
        .output()
        .with_context(|| format!("无法执行 {}", cli_exe()))?;
    if !out.status.success() {
        bail!(
            "duckdb --version 失败：{}",
            String::from_utf8_lossy(&out.stderr)
        );
    }
    let text = String::from_utf8_lossy(&out.stdout);
    Ok(text
        .split_whitespace()
        .next()
        .unwrap_or("")
        .trim_start_matches('v')
        .to_string())
}

pub fn query_json(db: &Path, sql: &str) -> Result<Value> {
    let out = Command::new(cli_exe())
        .arg("-json")
        .arg("-c")
        .arg(sql)
        .arg(db)
        .output()
        .with_context(|| format!("无法执行 {} 查询 {}", cli_exe(), db.display()))?;
    if !out.status.success() {
        bail!(
            "duckdb 查询失败（{}）：{}",
            db.display(),
            String::from_utf8_lossy(&out.stderr).trim()
        );
    }
    let text = String::from_utf8_lossy(&out.stdout);
    let trimmed = text.trim();
    if trimmed.is_empty() {
        return Ok(Value::Null);
    }
    serde_json::from_str(trimmed).with_context(|| format!("JSON 解析失败：{trimmed}"))
}

pub fn query_rows(db: &Path, sql: &str) -> Result<Vec<Value>> {
    let v = query_json(db, sql)?;
    match v {
        Value::Array(rows) => Ok(rows),
        Value::Null => Ok(Vec::new()),
        other => bail!("期望 JSON 数组，实得：{other}"),
    }
}

#[must_use]
pub fn quote_ident(name: &str) -> String {
    format!("\"{}\"", name.replace('"', "\"\""))
}

#[must_use]
pub fn quote_literal(text: &str) -> String {
    format!("'{}'", text.replace('\'', "''"))
}

/// 有界并行映射；保持输入顺序。零 unsafe、零第三方依赖。
pub fn parallel_map<T, R, F>(items: Vec<T>, workers: usize, f: F) -> Vec<R>
where
    T: Send,
    R: Send,
    F: Fn(T) -> R + Sync,
{
    if items.is_empty() {
        return Vec::new();
    }
    let workers = workers.max(1).min(items.len());
    if workers == 1 {
        return items.into_iter().map(f).collect();
    }
    let queue = std::sync::Arc::new(std::sync::Mutex::new(
        items
            .into_iter()
            .enumerate()
            .collect::<std::collections::VecDeque<_>>(),
    ));
    let (tx, rx) = std::sync::mpsc::channel();
    let f_ref = &f;
    std::thread::scope(|scope| {
        for _ in 0..workers {
            let queue = std::sync::Arc::clone(&queue);
            let tx = tx.clone();
            scope.spawn(move || {
                loop {
                    let item = {
                        let mut q = queue.lock().expect("parallel queue poisoned");
                        q.pop_front()
                    };
                    let Some((idx, item)) = item else {
                        break;
                    };
                    if tx.send((idx, f_ref(item))).is_err() {
                        break;
                    }
                }
            });
        }
        drop(tx);
    });
    let mut out: Vec<(usize, R)> = rx.into_iter().collect();
    out.sort_by_key(|(idx, _)| *idx);
    out.into_iter().map(|(_, item)| item).collect()
}

/// 数据库 I/O 并行度：可用核数，上限 8，至少 1。
#[must_use]
pub fn worker_count() -> usize {
    std::thread::available_parallelism()
        .map_or(4, std::num::NonZero::get)
        .clamp(1, 8)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::atomic::{AtomicUsize, Ordering};

    #[test]
    fn parallel_map_preserves_order() {
        let items: Vec<usize> = (0..100).collect();
        let out = parallel_map(items, 8, |x| x * 2);
        assert_eq!(out, (0..100).map(|x| x * 2).collect::<Vec<_>>());
    }

    #[test]
    fn parallel_map_actually_runs_concurrently() {
        let active = AtomicUsize::new(0);
        let peak = AtomicUsize::new(0);
        let out = parallel_map((0..64).collect(), 4, |x| {
            let now = active.fetch_add(1, Ordering::SeqCst) + 1;
            peak.fetch_max(now, Ordering::SeqCst);
            std::thread::sleep(std::time::Duration::from_millis(2));
            active.fetch_sub(1, Ordering::SeqCst);
            x + 1
        });
        assert_eq!(out.len(), 64);
        assert!(peak.load(Ordering::SeqCst) > 1, "未观察到并发");
    }
}
