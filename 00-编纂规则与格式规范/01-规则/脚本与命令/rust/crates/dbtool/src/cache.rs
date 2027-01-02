use anyhow::{Context, Result, bail};
use serde_json::json;
use std::env;
use std::fs;
use std::path::{Path, PathBuf};
use walkdir::WalkDir;

#[derive(clap::Subcommand)]
pub enum Cmd {
    /// 自检 target 与 release 二进制是否在预算内（FAIL 退出码 1）
    Check {
        /// JSON 输出
        #[arg(long)]
        json: bool,
    },
    /// 清理可再生构建产物（缺省 dry-run；profile 取 dev／coverage／release／all）
    Clean {
        #[arg(long, default_value = "dev")]
        profile: String,
        /// 执行删除；缺省只列清单
        #[arg(long)]
        apply: bool,
    },
}

pub fn run(root: &Path, cmd: Cmd) -> Result<i32> {
    match cmd {
        Cmd::Check { json } => run_check(root, json),
        Cmd::Clean { profile, apply } => {
            run_clean(root, &profile, apply)?;
            Ok(0)
        }
    }
}

/// 预算唯一机读源（rust/cache-budget.txt）。键值行，`#` 开头为注释。
#[derive(Clone, Copy, Debug)]
pub struct Budget {
    pub total_mb: u64,
    pub debug_mb: u64,
    pub release_bin_mb: u64,
}

#[must_use]
pub fn rust_dir(root: &Path) -> PathBuf {
    root.join("00-编纂规则与格式规范/01-规则/脚本与命令/rust")
}

fn budget_path(root: &Path) -> PathBuf {
    rust_dir(root).join("cache-budget.txt")
}

pub fn load_budget(root: &Path) -> Result<Budget> {
    let p = budget_path(root);
    let text =
        fs::read_to_string(&p).with_context(|| format!("读不到预算文件：{}", p.display()))?;
    let mut total_mb = None;
    let mut debug_mb = None;
    let mut release_bin_mb = None;
    for line in text.lines() {
        let line = line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let Some((k, v)) = line.split_once('=') else {
            continue;
        };
        let v: u64 = v
            .trim()
            .parse()
            .with_context(|| format!("预算项 {k} 不是整数：{}", v.trim()))?;
        match k.trim() {
            "total_mb" => total_mb = Some(v),
            "debug_mb" => debug_mb = Some(v),
            "release_bin_mb" => release_bin_mb = Some(v),
            _ => {}
        }
    }
    Ok(Budget {
        total_mb: total_mb.context("预算文件缺 total_mb")?,
        debug_mb: debug_mb.context("预算文件缺 debug_mb")?,
        release_bin_mb: release_bin_mb.context("预算文件缺 release_bin_mb")?,
    })
}

fn dir_size(p: &Path) -> u64 {
    if !p.exists() {
        return 0;
    }
    WalkDir::new(p)
        .into_iter()
        .filter_map(std::result::Result::ok)
        .filter(|e| e.file_type().is_file())
        .filter_map(|e| e.metadata().ok())
        .map(|m| m.len())
        .sum()
}

fn mb(bytes: u64) -> f64 {
    bytes as f64 / (1024.0 * 1024.0)
}

/// target 顶层条目（debug／release／其他）体积，按名称排序。
#[must_use]
pub fn target_entries(target: &Path) -> Vec<(String, u64)> {
    let mut out = Vec::new();
    let Ok(rd) = fs::read_dir(target) else {
        return out;
    };
    for e in rd.filter_map(std::result::Result::ok) {
        let name = e.file_name().to_string_lossy().to_string();
        let p = e.path();
        let size = if p.is_dir() {
            dir_size(&p)
        } else {
            e.metadata().map_or(0, |m| m.len())
        };
        out.push((name, size));
    }
    out.sort();
    out
}

fn exe_sizes(release: &Path) -> Vec<(String, u64)> {
    let mut out = Vec::new();
    let Ok(rd) = fs::read_dir(release) else {
        return out;
    };
    for e in rd.filter_map(std::result::Result::ok) {
        let p = e.path();
        let name = e.file_name().to_string_lossy().to_string();
        // Windows 二进制带 .exe 后缀；Unix 下 release 二进制无扩展名。
        let is_exe = if cfg!(windows) {
            p.extension().and_then(|s| s.to_str()) == Some("exe")
        } else {
            p.extension().is_none() && !name.starts_with('.')
        };
        if !is_exe {
            continue;
        }
        let size = e.metadata().map_or(0, |m| m.len());
        out.push((name, size));
    }
    out.sort();
    out
}

fn cargo_registry_sizes() -> Vec<(String, u64)> {
    let home = env::var("USERPROFILE")
        .or_else(|_| env::var("HOME"))
        .unwrap_or_default();
    if home.is_empty() {
        return Vec::new();
    }
    let reg = Path::new(&home).join(".cargo").join("registry");
    let Ok(rd) = fs::read_dir(&reg) else {
        return Vec::new();
    };
    let mut out: Vec<(String, u64)> = rd
        .filter_map(std::result::Result::ok)
        .filter(|e| e.path().is_dir())
        .map(|e| {
            let p = e.path();
            (e.file_name().to_string_lossy().to_string(), dir_size(&p))
        })
        .collect();
    out.sort();
    out
}

pub fn run_check(root: &Path, as_json: bool) -> Result<i32> {
    let budget = load_budget(root)?;
    let rust = rust_dir(root);
    let target = rust.join("target");
    let entries = target_entries(&target);
    let total: u64 = entries
        .iter()
        .filter(|(n, _)| n != "CACHEDIR.TAG")
        .map(|(_, s)| *s)
        .sum();
    let debug = entries
        .iter()
        .find(|(n, _)| n == "debug")
        .map_or(0, |(_, s)| *s);
    let release = entries
        .iter()
        .find(|(n, _)| n == "release")
        .map_or(0, |(_, s)| *s);
    let exes = exe_sizes(&target.join("release"));
    let max_exe = exes.iter().map(|(_, s)| *s).max().unwrap_or(0);
    let registry = cargo_registry_sizes();

    let total_fail = mb(total) > budget.total_mb as f64;
    let debug_fail = mb(debug) > budget.debug_mb as f64;
    let exe_fail = mb(max_exe) > budget.release_bin_mb as f64;
    let verdict = if total_fail || debug_fail || exe_fail {
        "FAIL"
    } else {
        "PASS"
    };

    if as_json {
        println!(
            "{}",
            serde_json::to_string_pretty(&json!({
                "verdict": verdict,
                "target_total_mb": (mb(total) * 10.0).round() / 10.0,
                "target_release_mb": (mb(release) * 10.0).round() / 10.0,
                "target_debug_mb": (mb(debug) * 10.0).round() / 10.0,
                "entries": entries.iter().map(|(n, s)| json!({"name": n, "mb": (mb(*s) * 10.0).round() / 10.0})).collect::<Vec<_>>(),
                "release_exes": exes.iter().map(|(n, s)| json!({"name": n, "mb": (mb(*s) * 100.0).round() / 100.0})).collect::<Vec<_>>(),
                "budget": {"total_mb": budget.total_mb, "debug_mb": budget.debug_mb, "release_bin_mb": budget.release_bin_mb},
                "cargo_registry": registry.iter().map(|(n, s)| json!({"name": n, "mb": (mb(*s) * 10.0).round() / 10.0})).collect::<Vec<_>>(),
            }))?
        );
    } else {
        println!("== dbtool cache · 构建缓存自检 ==");
        println!(
            "  target 总 {:.1} MB（预算 ≤{} MB）｜release {:.1} MB｜debug {:.1} MB（预算 {} MB）",
            mb(total),
            budget.total_mb,
            mb(release),
            mb(debug),
            budget.debug_mb
        );
        if entries.is_empty() {
            println!("  - target/ 不存在或为空");
        } else {
            for (n, s) in &entries {
                println!("  - {:<16} {:.1} MB", n, mb(*s));
            }
        }
        println!(
            "  release 最大二进制 {:.2} MB（预算 ≤{} MB）",
            mb(max_exe),
            budget.release_bin_mb
        );
        for (n, s) in &exes {
            println!("    - {:<24} {:.2} MB", n, mb(*s));
        }
        if !registry.is_empty() {
            println!("  Cargo 全局 registry（只报告，不自动清理）：");
            for (n, s) in &registry {
                println!("    - {:<10} {:.1} MB", n, mb(*s));
            }
        }
        if verdict == "PASS" {
            println!("  裁决: PASS");
        } else {
            let mut why = Vec::new();
            if total_fail {
                why.push(format!(
                    "target 超预算 {:.1} > {} MB",
                    mb(total),
                    budget.total_mb
                ));
            }
            if debug_fail {
                why.push(format!(
                    "debug 超预算 {:.1} > {} MB",
                    mb(debug),
                    budget.debug_mb
                ));
            }
            if exe_fail {
                why.push(format!(
                    "release 二进制超预算 {:.2} > {} MB",
                    mb(max_exe),
                    budget.release_bin_mb
                ));
            }
            println!("  裁决: FAIL——{}", why.join("；"));
            println!("  处置: dbtool cache clean --profile dev --apply");
        }
    }
    Ok(i32::from(verdict != "PASS"))
}

pub fn run_clean(root: &Path, profile: &str, apply: bool) -> Result<()> {
    let rust = rust_dir(root);
    let target = rust.join("target");
    if !target.is_dir() {
        println!("[缓存] target/ 不存在，无需清理：{}", target.display());
        return Ok(());
    }
    let before: u64 = target_entries(&target).iter().map(|(_, s)| *s).sum();
    let profiles: Vec<&str> = match profile {
        "dev" => vec!["debug"],
        "coverage" => vec!["llvm-cov-target"],
        "release" => vec!["release"],
        "all" => vec!["debug", "llvm-cov-target", "release"],
        other => bail!("--profile 只接受 dev／coverage／release／all，收到：{other}"),
    };
    let mut targets = Vec::new();
    for name in profiles {
        let p = target.join(name);
        if p.is_dir() {
            targets.push(p);
        }
    }
    if targets.is_empty() {
        println!("[缓存] 指定 profile 不存在，无需清理");
        return Ok(());
    }
    println!(
        "== dbtool cache clean · profile={profile} · {} ==",
        if apply { "执行" } else { "dry-run" }
    );
    for p in &targets {
        println!(
            "  - 将删除 {}（{:.1} MB）",
            p.strip_prefix(&rust).unwrap_or(p).display(),
            mb(dir_size(p))
        );
    }
    if !apply {
        println!("  dry-run：未删除任何文件；加 --apply 执行");
        return Ok(());
    }
    for p in &targets {
        fs::remove_dir_all(p).with_context(|| format!("删除失败：{}", p.display()))?;
    }
    let after: u64 = target_entries(&target).iter().map(|(_, s)| *s).sum();
    println!(
        "  完成：target 总 {:.1} MB → {:.1} MB（释放 {:.1} MB）",
        mb(before),
        mb(after),
        mb(before.saturating_sub(after))
    );
    Ok(())
}
