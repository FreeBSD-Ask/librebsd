use anyhow::{Context, Result, bail};
use serde_json::Value;
use std::env;
use std::io::Write;
use std::path::Path;
use std::process::{Command, Stdio};

pub fn cli_exe() -> String {
    env::var("DUCKDB_BIN").unwrap_or_else(|_| "duckdb".to_string())
}

/// 固定参数、SQL 走 stdin：不把动态路径拼进命令行参数。
pub fn run_sql_stdin(sql: &str, json: bool) -> Result<String> {
    let mut cmd = Command::new("duckdb");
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
    serde_json::from_str(trimmed).with_context(|| format!("JSON 解析失败：{}", trimmed))
}

pub fn query_rows(db: &Path, sql: &str) -> Result<Vec<Value>> {
    let v = query_json(db, sql)?;
    match v {
        Value::Array(rows) => Ok(rows),
        Value::Null => Ok(Vec::new()),
        other => bail!("期望 JSON 数组，实得：{}", other),
    }
}

pub fn quote_ident(name: &str) -> String {
    format!("\"{}\"", name.replace('"', "\"\""))
}

pub fn quote_literal(text: &str) -> String {
    format!("'{}'", text.replace('\'', "''"))
}
