use anyhow::{Context, Result, bail};
use std::process::Command;

/// `dbtool lock ...` 转发到同目录的 `dbtool-lock` 二进制。
/// 两者均为 Rust；此层只做单入口编排，不引入 Python。
pub fn run(args: &[String]) -> Result<i32> {
    let exe = std::env::current_exe().context("无法解析当前 dbtool 路径")?;
    let name = if cfg!(windows) {
        "dbtool-lock.exe"
    } else {
        "dbtool-lock"
    };
    let bin = exe.with_file_name(name);
    if !bin.is_file() {
        bail!(
            "未找到 {}；请先 `cargo build --release -p dbtool-lock`",
            bin.display()
        );
    }
    let status = Command::new(&bin)
        .args(args)
        .status()
        .with_context(|| format!("无法执行 {}", bin.display()))?;
    Ok(status.code().unwrap_or(2))
}
