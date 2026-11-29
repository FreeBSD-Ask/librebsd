use anyhow::{Result, bail};
use clap::{Parser, Subcommand};
use std::fs;
use std::path::PathBuf;
use std::process::ExitCode;

mod audit;
mod catalog;
mod contract;
mod duck;
mod paths;
mod registry;

use audit::What;

#[derive(Parser)]
#[command(
    name = "dbtool",
    version,
    about = "数据库登记、契约、审计、备份与迁移的唯一入口（Rust/CLI）"
)]
struct Cli {
    /// 仓库根；默认向上查找 AGENTS.md
    #[arg(long, global = true)]
    root: Option<PathBuf>,
    #[command(subcommand)]
    cmd: Cmd,
}

#[derive(Subcommand)]
enum Cmd {
    /// 打印 DuckDB CLI 版本并与基线比对
    Version {
        /// 版本不一致时退出码 2（CI 用）
        #[arg(long)]
        strict: bool,
    },
    /// 扫描全库生成 db_registry.tsv
    Registry {
        /// 写盘；缺省 dry-run
        #[arg(long)]
        write: bool,
    },
    /// 运行门禁
    Audit {
        #[arg(value_enum)]
        what: What,
        /// 只查一个库
        #[arg(long)]
        db: Option<String>,
        /// JSON 输出
        #[arg(long)]
        json: bool,
    },
    /// 生成逐库 schema 契约
    Contract {
        #[arg(long)]
        db: Option<String>,
        #[arg(long)]
        all: bool,
        #[arg(long)]
        write: bool,
    },
    /// 备份（T14 后续实现）
    Backup {
        #[arg(long)]
        db: String,
    },
    /// 迁移（T14 后续实现）
    Migrate {
        #[arg(long)]
        db: String,
        #[arg(long)]
        direction: String,
    },
}

fn baseline_version(root: &std::path::Path) -> Result<String> {
    let text = fs::read_to_string(paths::baseline_path(root))?;
    text.lines()
        .find_map(|l| l.trim().strip_prefix("版本锁定：duckdb=="))
        .map(|s| s.trim().to_string())
        .ok_or_else(|| anyhow::anyhow!("基线文件缺“版本锁定：duckdb==<版本>”行"))
}

fn run(cli: Cli) -> Result<ExitCode> {
    let root = paths::find_root(cli.root)?;
    match cli.cmd {
        Cmd::Version { strict } => {
            let expected = baseline_version(&root)?;
            let actual = duck::cli_version()?;
            if actual == expected {
                println!("duckdb CLI {}（基线 {}）", actual, expected);
                Ok(ExitCode::SUCCESS)
            } else if strict {
                eprintln!("[FAIL] DuckDB CLI {} ≠ 基线 {}", actual, expected);
                Ok(ExitCode::from(2))
            } else {
                println!(
                    "[WARN] DuckDB CLI {} ≠ 基线 {}（--strict 时退出码 2）",
                    actual, expected
                );
                Ok(ExitCode::SUCCESS)
            }
        }
        Cmd::Registry { write } => {
            registry::run(&root, write)?;
            Ok(ExitCode::SUCCESS)
        }
        Cmd::Audit { what, db, json } => {
            let code = audit::run(&root, what, db.as_deref(), json)?;
            Ok(ExitCode::from(code as u8))
        }
        Cmd::Contract { db, all, write } => {
            contract::run(&root, db.as_deref(), all, write)?;
            Ok(ExitCode::SUCCESS)
        }
        Cmd::Backup { db } => {
            bail!("backup 尚未在 T14 骨架实现：{}", db)
        }
        Cmd::Migrate { db, direction } => {
            bail!("migrate 尚未在 T14 骨架实现：{} {}", db, direction)
        }
    }
}

fn main() -> ExitCode {
    let cli = Cli::parse();
    match run(cli) {
        Ok(code) => code,
        Err(e) => {
            eprintln!("[FAIL] {e}");
            ExitCode::from(2)
        }
    }
}
