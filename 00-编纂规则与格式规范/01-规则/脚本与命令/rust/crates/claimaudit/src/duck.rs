//! `DuckDB` CLI 子进程访问辅助（沿用 dbtool 模式：不嵌入 duckdb crate）。
//!
//! 执行面：DuckDB CLI 2.0.1（与项目运行面钉定一致）。查询以 `-json` 输出，
//! 大表读取走 CSV/流式由调用方决定，避免整表载入内存。
//! 所有字面量经 `quote_literal` 转义，禁止拼接未转义值（NFR-005）。

#![allow(dead_code)] // 骨架期预留的数据访问辅助，T102 起使用
use anyhow::{Context, Result, bail};
use serde_json::Value;
use std::io::Write;
use std::path::Path;
use std::process::{Command, Stdio};

/// `DuckDB` 可执行文件；可用环境变量 `DUCKDB_BIN` 覆盖（仅接受绝对路径）。
/// 否则经 `exe_resolve` 在 PATH 绝对目录中解析，绝不返回裸名（CWE-426）。
pub(crate) fn cli_exe() -> String {
    if let Ok(v) = std::env::var("DUCKDB_BIN")
        && Path::new(&v).is_absolute()
    {
        return v;
    }
    exe_resolve::resolve("duckdb")
        .to_string_lossy()
        .into_owned()
}

/// 构造只读数据库命令行参数：既有库加 `-readonly`（允许多进程并发读，避免读批互斥锁）；
/// 尚不存在的库不加该旗标，保持调用方既有行为（空库可被创建）。
fn readonly_args(cmd: &mut Command, db: &Path) {
    if db.exists() {
        cmd.arg("-readonly");
    }
    cmd.arg(db);
}

/// 在指定库执行 SQL（不返回值），stdin 传入。
pub(crate) fn run_sql_db(db: &Path, sql: &str) -> Result<()> {
    let mut child = Command::new(cli_exe())
        .arg(db)
        .stdin(Stdio::piped())
        .stdout(Stdio::null())
        .stderr(Stdio::piped())
        .spawn()
        .with_context(|| format!("无法执行 {}", cli_exe()))?;
    child
        .stdin
        .as_mut()
        .context("stdin 不可用")?
        .write_all(sql.as_bytes())
        .context("写入 SQL 失败")?;
    let out = child.wait_with_output().context("等待 duckdb 失败")?;
    if !out.status.success() {
        bail!(
            "duckdb 执行失败（{}）：{}",
            out.status,
            String::from_utf8_lossy(&out.stderr)
        );
    }
    Ok(())
}

/// 在内存库执行多语句脚本（stdin），不落盘（用于 ATTACH 只读源库的候选查询／快照构建）。
pub(crate) fn run_sql_memory(sql: &str) -> Result<()> {
    let mut child = Command::new(cli_exe())
        .stdin(Stdio::piped())
        .stdout(Stdio::null())
        .stderr(Stdio::piped())
        .spawn()
        .with_context(|| format!("无法执行 {}", cli_exe()))?;
    child
        .stdin
        .as_mut()
        .context("stdin 不可用")?
        .write_all(sql.as_bytes())
        .context("写入 SQL 失败")?;
    let out = child.wait_with_output().context("等待 duckdb 失败")?;
    if !out.status.success() {
        bail!(
            "duckdb 内存脚本执行失败（{}）：{}",
            out.status,
            String::from_utf8_lossy(&out.stderr)
        );
    }
    Ok(())
}

/// 查询并把结果按 JSON 行返回（每行一个对象）。调用方负责控制结果规模。
pub(crate) fn query_rows(db: &Path, sql: &str) -> Result<Vec<Value>> {
    let mut cmd = Command::new(cli_exe());
    readonly_args(&mut cmd, db);
    let child = cmd
        .args(["-json", "-c", sql])
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .with_context(|| format!("无法执行 {}", cli_exe()))?;
    let out = child.wait_with_output().context("等待 duckdb 失败")?;
    if !out.status.success() {
        bail!(
            "duckdb 查询失败（{}）：{}",
            out.status,
            String::from_utf8_lossy(&out.stderr)
        );
    }
    parse_json_rows(&out.stdout)
}

/// 执行多语句脚本（stdin），返回最后一条 SELECT 的 JSON 行。
/// 用于需要 ATTACH／TEMP TABLE 的复杂查询；非 SELECT 语句不产生结果集。
/// 既有库以 `-readonly` 打开，允许多进程并发读；临时表仍可创建。
pub(crate) fn query_rows_script(db: &Path, sql: &str) -> Result<Vec<Value>> {
    let mut cmd = Command::new(cli_exe());
    readonly_args(&mut cmd, db);
    let mut child = cmd
        .arg("-json")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .with_context(|| format!("无法执行 {}", cli_exe()))?;
    child
        .stdin
        .as_mut()
        .context("stdin 不可用")?
        .write_all(sql.as_bytes())
        .context("写入 SQL 失败")?;
    let out = child.wait_with_output().context("等待 duckdb 失败")?;
    if !out.status.success() {
        bail!(
            "duckdb 脚本执行失败（{}）：{}",
            out.status,
            String::from_utf8_lossy(&out.stderr)
        );
    }
    parse_json_rows(&out.stdout)
}

/// 在内存库执行多语句脚本，返回 JSON 行（不落盘、不取得任何库文件锁）。
pub(crate) fn query_rows_memory_script(sql: &str) -> Result<Vec<Value>> {
    let mut child = Command::new(cli_exe())
        .arg("-json")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .with_context(|| format!("无法执行 {}", cli_exe()))?;
    child
        .stdin
        .as_mut()
        .context("stdin 不可用")?
        .write_all(sql.as_bytes())
        .context("写入 SQL 失败")?;
    let out = child.wait_with_output().context("等待 duckdb 失败")?;
    if !out.status.success() {
        bail!(
            "duckdb 内存查询失败（{}）：{}",
            out.status,
            String::from_utf8_lossy(&out.stderr)
        );
    }
    parse_json_rows(&out.stdout)
}

fn parse_json_rows(stdout: &[u8]) -> Result<Vec<Value>> {
    let text = String::from_utf8_lossy(stdout);
    let trimmed = text.trim();
    if trimmed.is_empty() {
        return Ok(Vec::new());
    }
    let parsed: Value = serde_json::from_str(trimmed).context("解析 duckdb JSON 输出失败")?;
    Ok(parsed.as_array().cloned().unwrap_or_default())
}

/// SQL 字符串字面量转义（单引号加倍），供拼接参数值使用。
pub(crate) fn quote_literal(text: &str) -> String {
    format!("'{}'", text.replace('\'', "''"))
}

/// SQL 标识符引用（双引号加倍）。
pub(crate) fn quote_ident(name: &str) -> String {
    format!("\"{}\"", name.replace('"', "\"\""))
}
