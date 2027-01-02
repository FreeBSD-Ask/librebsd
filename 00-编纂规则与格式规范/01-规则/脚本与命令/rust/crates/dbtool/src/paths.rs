use anyhow::{Result, bail};
use std::env;
use std::path::{Path, PathBuf};

pub fn find_root(explicit: Option<PathBuf>) -> Result<PathBuf> {
    if let Some(p) = explicit {
        if p.join("00-编纂规则与格式规范").is_dir() {
            return Ok(p);
        }
        bail!("--root 不指向仓库根：{}", p.display());
    }
    if let Ok(p) = env::var("LIBREBSD_ROOT") {
        let p = PathBuf::from(p);
        if p.join("00-编纂规则与格式规范").is_dir() {
            return Ok(p);
        }
    }
    let mut cur = env::current_dir()?;
    loop {
        if cur.join("AGENTS.md").is_file() && cur.join("00-编纂规则与格式规范").is_dir() {
            return Ok(cur);
        }
        if !cur.pop() {
            break;
        }
    }
    bail!("找不到仓库根；请用 --root 或 LIBREBSD_ROOT 指定")
}

#[must_use]
pub fn baseline_path(root: &Path) -> PathBuf {
    root.join("00-编纂规则与格式规范/01-规则/脚本与命令/duckdb-version-baseline.txt")
}

#[must_use]
pub fn registry_path(root: &Path) -> PathBuf {
    root.join("00-编纂规则与格式规范/01-规则/脚本与命令/db_registry.tsv")
}

#[must_use]
pub fn contracts_dir(root: &Path) -> PathBuf {
    root.join("00-编纂规则与格式规范/01-规则/脚本与命令/contracts")
}
