//! `dbtool gc` —— 可再生垃圾分类扫描与清理（默认 dry-run）。
//!
//! 清理范围（正向白名单，2026-12-03 决策，见《007-E 任务书》§6.6.6；
//! 2026-12-30 012 批次修订）：
//!   - `rust/target/debug`（开发构建产物）
//!   - `rust/target/llvm-cov-target`（覆盖率插桩产物）
//!   - `rust/target/release` 默认**不清理**：三个计划任务直接调用
//!     `rust/target/release/dbtool.exe`，删除会让定时备份静默失效；
//!     需要重建时用 `dbtool cache clean --profile release --apply` 显式执行。
//!   - `script/**/target`（临时演练构建目录）
//!   - `rust/**/*.dSYM`（macOS 调试符号包）
//!   - `*.pdb`（Windows 调试符号）
//!   - `__pycache__/`（Python 字节码缓存）
//!   - `rust/target/**/*.tmp`（构建临时文件）
//!
//! 旁路副本与临时残留不归本器（第三十六／四十件门禁负责）。默认只列计划；
//! `--apply` 才删除。删前逐项校验路径位于仓库根内且不命中禁删前缀，遇占用
//! （os error 5／32）逐项 SKIP 并继续；全程不跟随符号链接。

use anyhow::Result;
use std::fs;
use std::path::{Component, Path, PathBuf};
use walkdir::WalkDir;

const LABEL_TARGET_DEBUG: &str = "rust/target/debug";
const LABEL_TARGET_COVERAGE: &str = "rust/target/llvm-cov-target";
const LABEL_SCRIPT_TARGET: &str = "script/**/target";
const LABEL_DSYM: &str = "rust/**/*.dSYM";
const LABEL_PDB: &str = "*.pdb";
const LABEL_PYCACHE: &str = "__pycache__";
const LABEL_TMP: &str = "rust/target/**/*.tmp";

/// 输出顺序（同时是扫描顺序的约束：先目录后其内文件，避免重复计数）。
const LABEL_ORDER: &[&str] = &[
    LABEL_TARGET_DEBUG,
    LABEL_TARGET_COVERAGE,
    LABEL_SCRIPT_TARGET,
    LABEL_DSYM,
    LABEL_PDB,
    LABEL_PYCACHE,
    LABEL_TMP,
];

/// 禁删前缀（相对仓库根）。命中者一律不扫描、不删除。
const FORBIDDEN_PREFIXES: &[&str] = &["12-数据库备份", "03-原始史料库", "04-现代研究文献", ".git"];

/// 扫描时剪枝的重量级目录（不属清理范围；临时残留归其他门禁）。
const PRUNE_DIRS: &[&str] = &[
    "12-数据库备份",
    "03-原始史料库",
    "04-现代研究文献",
    ".git",
    "node_modules",
    ".trae",
    ".zcode",
    "_tmp",
    "dvd6",
    "login-db",
    "旧大纲-20261023",
];

struct Finding {
    label: &'static str,
    path: PathBuf,
    bytes: u64,
}

enum Outcome {
    Deleted,
    Skipped(String),
}

pub fn run(root: &Path, apply: bool) -> Result<i32> {
    let findings = scan(root);
    print_plan(root, &findings, apply);
    if findings.is_empty() {
        println!("  无可清理项");
        return Ok(0);
    }
    if !apply {
        println!("  dry-run：未删除任何文件；加 --apply 执行");
        return Ok(0);
    }
    let before: u64 = findings.iter().map(|f| f.bytes).sum();
    let mut deleted = 0usize;
    let mut skipped = 0usize;
    for f in &findings {
        if !allowed_target(root, &f.path) {
            println!("  SKIP（越界拒绝）：{}", rel(root, &f.path));
            skipped += 1;
            continue;
        }
        match remove_one(&f.path) {
            Outcome::Deleted => {
                deleted += 1;
                println!("  删除：{}", rel(root, &f.path));
            }
            Outcome::Skipped(why) => {
                skipped += 1;
                println!("  SKIP（{why}）：{}", rel(root, &f.path));
            }
        }
    }
    let after: u64 = scan(root).iter().map(|f| f.bytes).sum();
    println!(
        "  完成：删除 {deleted} 项，SKIP {skipped} 项；计划释放 {:.1} MB，实测释放 {:.1} MB（复扫剩余 {:.1} MB）",
        mb(before),
        mb(before.saturating_sub(after)),
        mb(after)
    );
    Ok(0)
}

fn scan(root: &Path) -> Vec<Finding> {
    let rust = crate::cache::rust_dir(root);
    let mut out: Vec<Finding> = Vec::new();
    let mut claimed: Vec<PathBuf> = Vec::new();

    for (label, sub) in [
        (LABEL_TARGET_DEBUG, "debug"),
        (LABEL_TARGET_COVERAGE, "llvm-cov-target"),
    ] {
        let p = rust.join("target").join(sub);
        if !is_dir_no_follow(&p) {
            continue;
        }
        claimed.push(p.clone());
        out.push(Finding {
            label,
            bytes: dir_size(&p),
            path: p,
        });
    }

    // 先收目录类，后续文件类扫描按 claimed 剪枝，避免同一字节重复计数。
    collect(
        &root.join("script"),
        &mut claimed,
        &mut out,
        LABEL_SCRIPT_TARGET,
        &mut |p, is_dir| is_dir && name_is(p, "target"),
    );
    collect(
        &rust,
        &mut claimed,
        &mut out,
        LABEL_DSYM,
        &mut |p, is_dir| is_dir && name_ends_with(p, ".dSYM"),
    );
    collect(root, &mut claimed, &mut out, LABEL_PDB, &mut |p, is_dir| {
        !is_dir && p.extension().is_some_and(|e| e.eq_ignore_ascii_case("pdb"))
    });
    collect(
        root,
        &mut claimed,
        &mut out,
        LABEL_PYCACHE,
        &mut |p, is_dir| is_dir && name_is(p, "__pycache__"),
    );
    collect(
        &rust.join("target"),
        &mut claimed,
        &mut out,
        LABEL_TMP,
        &mut |p, is_dir| !is_dir && p.extension().is_some_and(|e| e.eq_ignore_ascii_case("tmp")),
    );

    out
}

fn collect<F>(
    start: &Path,
    claimed: &mut Vec<PathBuf>,
    out: &mut Vec<Finding>,
    label: &'static str,
    pick: &mut F,
) where
    F: FnMut(&Path, bool) -> bool,
{
    let mut found: Vec<(PathBuf, u64)> = Vec::new();
    {
        let claimed_ref: &[PathBuf] = claimed;
        let stop = |p: &Path| is_claimed(p, claimed_ref) || is_pruned(p);
        let mut visit = |p: &Path, is_dir: bool| {
            if pick(p, is_dir) {
                found.push((p.to_path_buf(), size_of(p, is_dir)));
            }
        };
        walk(start, stop, &mut visit);
    }
    found.sort_by(|a, b| a.0.cmp(&b.0));
    for (path, bytes) in found {
        claimed.push(path.clone());
        out.push(Finding { label, path, bytes });
    }
}

/// 遍历目录树：不跟随符号链接；`stop` 为真时剪枝（目录连同子树）。
fn walk<S, V>(start: &Path, stop: S, visit: &mut V)
where
    S: Fn(&Path) -> bool,
    V: FnMut(&Path, bool),
{
    let iter = WalkDir::new(start)
        .follow_links(false)
        .into_iter()
        .filter_entry(|e| !stop(e.path()));
    for e in iter.filter_map(|e| e.ok()) {
        if e.path() == start {
            continue;
        }
        let ft = e.file_type();
        if ft.is_symlink() {
            continue;
        }
        visit(e.path(), ft.is_dir());
    }
}

/// 删除前复核：路径位于仓库根内、无越级组件、不命中禁删前缀。
fn allowed_target(root: &Path, p: &Path) -> bool {
    let Ok(rel) = p.strip_prefix(root) else {
        return false;
    };
    if rel.as_os_str().is_empty()
        || rel.components().any(|c| {
            matches!(
                c,
                Component::ParentDir | Component::RootDir | Component::Prefix(_)
            )
        })
    {
        return false;
    }
    match rel.components().next() {
        Some(Component::Normal(s)) => !FORBIDDEN_PREFIXES
            .iter()
            .any(|f| s == std::ffi::OsStr::new(*f)),
        _ => false,
    }
}

fn remove_one(path: &Path) -> Outcome {
    let meta = match fs::symlink_metadata(path) {
        Ok(m) => m,
        Err(e) => return Outcome::Skipped(describe_error(&e)),
    };
    if meta.file_type().is_symlink() {
        return Outcome::Skipped("符号链接".to_string());
    }
    let res = if meta.is_dir() {
        fs::remove_dir_all(path)
    } else {
        fs::remove_file(path)
    };
    match res {
        Ok(()) => Outcome::Deleted,
        Err(e) => Outcome::Skipped(describe_error(&e)),
    }
}

fn is_busy(e: &std::io::Error) -> bool {
    matches!(e.kind(), std::io::ErrorKind::PermissionDenied)
        || matches!(e.raw_os_error(), Some(5) | Some(32))
}

fn describe_error(e: &std::io::Error) -> String {
    if is_busy(e) {
        format!("占用／拒绝访问：{e}")
    } else {
        e.to_string()
    }
}

fn print_plan(root: &Path, findings: &[Finding], apply: bool) {
    println!(
        "== dbtool gc · 可再生垃圾分类扫描 · {} ==",
        if apply { "执行" } else { "dry-run" }
    );
    println!(
        "  {:<22} {:>6}  {:>14}  {:>10}",
        "类别", "目标数", "预计释放(字节)", "约(MB)"
    );
    for label in LABEL_ORDER {
        let items: Vec<&Finding> = findings.iter().filter(|f| f.label == *label).collect();
        let bytes: u64 = items.iter().map(|f| f.bytes).sum();
        println!(
            "  {:<22} {:>6}  {:>14}  {:>10.1}",
            label,
            items.len(),
            bytes,
            mb(bytes)
        );
        if !apply {
            for f in items.iter().take(10) {
                println!("    - {}", rel(root, &f.path));
            }
            if items.len() > 10 {
                println!("    … 另 {} 项", items.len() - 10);
            }
        }
    }
    let total: u64 = findings.iter().map(|f| f.bytes).sum();
    println!(
        "  {:<22} {:>6}  {:>14}  {:>10.1}",
        "合计",
        findings.len(),
        total,
        mb(total)
    );
}

fn rel(root: &Path, p: &Path) -> String {
    p.strip_prefix(root).unwrap_or(p).display().to_string()
}

fn name_is(p: &Path, name: &str) -> bool {
    p.file_name().is_some_and(|n| n == name)
}

fn name_ends_with(p: &Path, suffix: &str) -> bool {
    p.file_name()
        .and_then(|n| n.to_str())
        .is_some_and(|n| n.ends_with(suffix))
}

fn is_claimed(p: &Path, claimed: &[PathBuf]) -> bool {
    claimed.iter().any(|c| p == c || p.starts_with(c))
}

fn is_pruned(p: &Path) -> bool {
    p.file_name()
        .and_then(|n| n.to_str())
        .is_some_and(|n| PRUNE_DIRS.contains(&n))
}

fn is_dir_no_follow(p: &Path) -> bool {
    fs::symlink_metadata(p)
        .map(|m| m.file_type().is_dir())
        .unwrap_or(false)
}

fn size_of(p: &Path, is_dir: bool) -> u64 {
    if is_dir {
        dir_size(p)
    } else {
        fs::symlink_metadata(p).map(|m| m.len()).unwrap_or(0)
    }
}

fn dir_size(p: &Path) -> u64 {
    WalkDir::new(p)
        .follow_links(false)
        .into_iter()
        .filter_map(|e| e.ok())
        .filter(|e| e.file_type().is_file())
        .filter_map(|e| e.metadata().ok())
        .map(|m| m.len())
        .sum()
}

fn mb(bytes: u64) -> f64 {
    bytes as f64 / (1024.0 * 1024.0)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::atomic::{AtomicUsize, Ordering};

    static SEQ: AtomicUsize = AtomicUsize::new(0);

    struct TempRoot(PathBuf);

    impl TempRoot {
        fn new(tag: &str) -> Self {
            let n = SEQ.fetch_add(1, Ordering::Relaxed);
            let p = std::env::temp_dir()
                .join(format!("dbtool-gc-test-{}-{tag}-{n}", std::process::id()));
            fs::create_dir_all(&p).unwrap();
            TempRoot(p)
        }

        fn root(&self) -> &Path {
            &self.0
        }

        fn touch(&self, rel: &str) -> PathBuf {
            let p = self.0.join(rel);
            fs::create_dir_all(p.parent().unwrap()).unwrap();
            fs::write(&p, b"x").unwrap();
            p
        }

        fn touch_rust(&self, rel: &str) -> PathBuf {
            let p = crate::cache::rust_dir(&self.0).join(rel);
            fs::create_dir_all(p.parent().unwrap()).unwrap();
            fs::write(&p, b"x").unwrap();
            p
        }
    }

    impl Drop for TempRoot {
        fn drop(&mut self) {
            let _ = fs::remove_dir_all(&self.0);
        }
    }

    #[test]
    fn scan_covers_all_categories_and_dry_run_keeps_files() {
        let t = TempRoot::new("dry");
        let release = t.touch_rust("target/release/dbtool.exe");
        let debug = t.touch_rust("target/debug/dbtool-debug.exe");
        let coverage = t.touch_rust("target/llvm-cov-target/instrumented.o");
        let pdb = t.touch("crash/dump.pdb");
        let pyc = t.touch("tools/__pycache__/mod.cpython-315.pyc");
        let script_target = t.touch("script/demo/target/obj.o");
        let dsym = t.touch_rust("crates/demo/lib.dSYM/Contents/Info.plist");
        let tmp = t.touch_rust("target/scratch.tmp");
        let budget = t.touch_rust("cache-budget.txt");
        let lock = t.touch_rust("Cargo.lock");

        let findings = scan(t.root());
        for label in LABEL_ORDER {
            assert!(findings.iter().any(|f| f.label == *label), "缺类别 {label}");
        }

        assert_eq!(run(t.root(), false).unwrap(), 0);
        for p in [
            &release,
            &debug,
            &coverage,
            &pdb,
            &pyc,
            &script_target,
            &dsym,
            &tmp,
            &budget,
            &lock,
        ] {
            assert!(p.exists(), "dry-run 不应删除 {}", p.display());
        }
    }

    #[test]
    fn apply_deletes_only_whitelist() {
        let t = TempRoot::new("apply");
        let release = t.touch_rust("target/release/dbtool.exe");
        let debug = t.touch_rust("target/debug/dbtool-debug.exe");
        let coverage = t.touch_rust("target/llvm-cov-target/instrumented.o");
        let pdb = t.touch("build/dump.pdb");
        let pyc = t.touch("tools/__pycache__/a.pyc");
        let script_target = t.touch("script/x/target/a.o");
        let dsym = t.touch_rust("crates/x/run.dSYM/Contents/Resources/rel.txt");
        let tmp = t.touch_rust("target/tmp/edge.tmp");

        let budget = t.touch_rust("cache-budget.txt");
        let lock = t.touch_rust("Cargo.lock");
        let src = t.touch_rust("crates/dbtool/src/main.rs");
        let forbidden_pdb = t.touch("04-现代研究文献/keep.pdb");
        let forbidden_pyc = t.touch("03-原始史料库/keep/__pycache__/x.pyc");
        let forbidden_backup = t.touch("12-数据库备份/keep.pdb");
        let git_pdb = t.touch(".git/objects/x.pdb");

        assert_eq!(run(t.root(), true).unwrap(), 0);
        for p in [&debug, &coverage, &pdb, &pyc, &script_target, &dsym, &tmp] {
            assert!(!p.exists(), "应删除 {}", p.display());
        }
        for p in [
            // release 受保护：三个计划任务直接调用 release/dbtool.exe，gc 不得删除。
            &release,
            &budget,
            &lock,
            &src,
            &forbidden_pdb,
            &forbidden_pyc,
            &forbidden_backup,
            &git_pdb,
        ] {
            assert!(p.exists(), "不应删除 {}", p.display());
        }
    }

    #[test]
    fn rejects_out_of_root_and_forbidden() {
        let t = TempRoot::new("guard");
        assert!(allowed_target(
            t.root(),
            &t.root().join("rust/target/debug/a.exe")
        ));
        assert!(!allowed_target(t.root(), Path::new("D:/elsewhere/a.pdb")));
        assert!(!allowed_target(t.root(), &t.root().join("../escape.pdb")));
        for f in FORBIDDEN_PREFIXES {
            assert!(
                !allowed_target(t.root(), &t.root().join(f).join("a.pdb")),
                "禁删前缀未拒绝：{f}"
            );
        }
    }

    #[test]
    fn busy_error_classification() {
        assert!(is_busy(&std::io::Error::from_raw_os_error(5)));
        assert!(is_busy(&std::io::Error::from_raw_os_error(32)));
        assert!(is_busy(&std::io::Error::new(
            std::io::ErrorKind::PermissionDenied,
            "denied"
        )));
        assert!(!is_busy(&std::io::Error::new(
            std::io::ErrorKind::NotFound,
            "missing"
        )));
    }

    #[cfg(windows)]
    #[test]
    fn busy_file_is_skipped_and_others_continue() {
        use std::os::windows::fs::OpenOptionsExt;

        const FILE_SHARE_READ: u32 = 0x1;
        const FILE_SHARE_WRITE: u32 = 0x2;

        let t = TempRoot::new("busy");
        let held = t.touch("build/held.pdb");
        let free = t.touch("build/free.pdb");
        // 不共享删除权；此后删除该文件应失败（os error 32），触发 SKIP 分支。
        let _guard = fs::OpenOptions::new()
            .read(true)
            .write(true)
            .share_mode(FILE_SHARE_READ | FILE_SHARE_WRITE)
            .open(&held)
            .unwrap();

        assert_eq!(run(t.root(), true).unwrap(), 0);
        assert!(held.exists(), "被占用文件应保留");
        assert!(!free.exists(), "其余白名单项应继续删除");
    }
}
