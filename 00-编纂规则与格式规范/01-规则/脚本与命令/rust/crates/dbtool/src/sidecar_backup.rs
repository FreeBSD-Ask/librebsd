//! `dbtool audit-sidecar-backup` —— 第三十六件门禁：旁路备份副本残留扫描
//! （替代 `audit_sidecar_backup.py`；只读，`--dump` 落逐件台账除外）。
//!
//! 判据与 Python 版逐项一致：
//!   * 命中族（文件名大小写不敏感）：`.prebak*`／`.preback*`／`.pre`／`.pre-*`／
//!     `.pre_*`／`-bak`／`-bak-*`／`_bak`／`_bak_*`／`.bak*`／`.orig*`／`.rej`／结尾 `~`；
//!     中缀 pre 仅认后接数字的日期形（`-pre-20261023` 一类）；数据文件复合后缀
//!     `.<duckdb|db|parquet|tar.gz>.<词尾>bak`；备份目录名 `prebak-*`／`_bak*`／`*_备份*`
//!     之下的一切内容。
//!   * 豁免：`script/_bak/20261017/`（全史备份镜像，随附祖先目录同豁免）；
//!     `12-数据库备份/` 内的正式归档体（`.tar.gz`／`.tgz`／`.parquet`／`.sql`／
//!     `.jsonl`／`.gz`／`schema.sql`／`load.sql`），非正式命名的旁路件不豁免。
//!   * 跳过目录：`.git`／`node_modules`／`.venv`／`__pycache__`／`$RECYCLE.BIN`／
//!     `System Volume Information`；嵌套 Git 仓库（子目录内含 `.git`）整体不扫。
//!   * 根守卫：既无 `.git` 也无 `AGENTS.md` 的目录拒绝扫描（exit 2）。
//!
//! 输出与退出码对齐 Python：0＝零残留（豁免外）；1＝存在违规件（列清单）；
//! 2＝脚本自身异常。`--json` 机器可读；`--quiet` 只打印计数；`--dump <tsv>`
//! 落逐件台账（路径／目录标志／字节／sha256／命中族）。
//!
//! 已知差异（展示层）：①JSON 的 `families` 键序为字典序（Python 为插入序）；
//! ②文件枚举在目录内按 readdir 序（与 Python `os.listdir` 同，未排序），
//! `--dump` 与 JSON 的 `list` 均按此序生成后按需排序（`--dump` 已按路径排序）。

use anyhow::{Context, Result, bail};
use regex::Regex;
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::fs;
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;
use std::time::{SystemTime, UNIX_EPOCH};

/// 与 Python `SKIP_DIR_NAMES` 同集。
const SKIP_DIR_NAMES: [&str; 6] = [
    ".git",
    "node_modules",
    ".venv",
    "__pycache__",
    "$RECYCLE.BIN",
    "System Volume Information",
];

/// 与 Python `EXEMPT_PREFIXES` 同集。
const EXEMPT_PREFIXES: [&str; 1] = ["script/_bak/20261017/"];

struct Fam {
    tag: &'static str,
    re: Regex,
}

fn name_res() -> &'static Vec<Fam> {
    static RES: OnceLock<Vec<Fam>> = OnceLock::new();
    RES.get_or_init(|| {
        let mk = |tag: &'static str, pat: &str| Fam {
            tag,
            re: Regex::new(pat).expect("sidecar name regex"),
        };
        vec![
            mk("prebak", r"(?i)\.prebak"),
            mk("preback", r"(?i)\.preback"),
            mk("pre-suffix", r"(?i)\.pre($|[-_])"),
            // Python 用 `(?=\d)` 前瞻；regex crate 不支持环视，改为消费该数字。
            // 本处只判“是否命中”，消费与否不改变布尔结果。
            mk("pre-mid", r"(?i)[._-]pre[-_][0-9]"),
            mk("bak-suffix", r"(?i)\.bak($|[-_.0-9])"),
            mk("bak-mid", r"(?i)[._-]bak($|[-_.0-9])"),
            mk(
                "bak-data-compound",
                r"(?i)\.(duckdb|db|parquet|tar\.gz)\.[a-z0-9_-]*bak$",
            ),
            mk("orig", r"(?i)\.orig"),
            mk("rej", r"(?i)\.rej$"),
            mk("tilde", r"~$"),
        ]
    })
}

fn dir_res() -> &'static Vec<Fam> {
    static RES: OnceLock<Vec<Fam>> = OnceLock::new();
    RES.get_or_init(|| {
        let mk = |tag: &'static str, pat: &str| Fam {
            tag,
            re: Regex::new(pat).expect("sidecar dir regex"),
        };
        vec![
            mk("prebak-dir", r"(?i)prebak"),
            mk("bak-dir", r"(?i)^_?bak($|[-_.0-9])"),
        ]
    })
}

fn formal_db_archive() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"(?i)\.(tar\.gz|tgz|parquet|sql|jsonl|gz)$|^schema\.sql$|^load\.sql$")
            .expect("formal archive regex")
    })
}

#[derive(Clone, Serialize)]
struct Rec {
    path: String,
    #[serde(rename = "dir")]
    is_dir: bool,
    bytes: i64,
    families: Vec<String>,
}

/// Python `classify`：文件名（目录含目录族）。
fn classify(name: &str, is_dir: bool) -> Vec<String> {
    let mut hits: Vec<String> = name_res()
        .iter()
        .filter(|f| f.re.is_match(name))
        .map(|f| f.tag.to_string())
        .collect();
    if is_dir {
        hits.extend(
            dir_res()
                .iter()
                .filter(|f| f.re.is_match(name))
                .map(|f| f.tag.to_string()),
        );
    }
    hits
}

/// Python `is_exempt`：豁免前缀本身及其祖先目录均豁免。
fn is_exempt(rel: &str, is_dir: bool) -> bool {
    for p in EXEMPT_PREFIXES {
        let bare = p.trim_end_matches('/');
        if rel == bare || rel.starts_with(p) {
            return true;
        }
        if is_dir && p.starts_with(&format!("{rel}/")) {
            return true;
        }
    }
    false
}

fn in_db_backup_dir(rel: &str) -> bool {
    rel.starts_with("12-数据库备份/")
}

/// Python `ancestor_backup_dir`：返回命中的祖先备份目录名（否则空串）。
fn ancestor_backup_dir(rel: &str, is_dir: bool) -> String {
    let parts: Vec<&str> = rel.split('/').collect();
    let upto = if is_dir {
        parts.len()
    } else {
        parts.len().saturating_sub(1)
    };
    for name in parts.iter().take(upto) {
        if dir_res().iter().any(|f| f.re.is_match(name))
            || name_res().iter().any(|f| f.re.is_match(name))
        {
            return (*name).to_string();
        }
    }
    String::new()
}

fn join_rel(base: &str, name: &str) -> String {
    if base.is_empty() {
        name.to_string()
    } else {
        format!("{base}/{name}")
    }
}

fn handle_entry(
    rel: &str,
    is_dir: bool,
    full: &Path,
    hits: &mut Vec<Rec>,
    exempted: &mut Vec<Rec>,
    formal: &mut Vec<Rec>,
) {
    let name = rel.rsplit('/').next().unwrap_or(rel);
    if !is_dir && in_db_backup_dir(rel) && formal_db_archive().is_match(name) {
        formal.push(Rec {
            path: rel.to_string(),
            is_dir: false,
            bytes: -1,
            families: vec!["formal-archive".to_string()],
        });
        return;
    }
    let mut fams = classify(name, is_dir);
    let anc = ancestor_backup_dir(rel, is_dir);
    if fams.is_empty() && anc.is_empty() {
        return;
    }
    if !anc.is_empty() && fams.is_empty() {
        fams = vec![format!("in-backup-dir:{anc}")];
    }
    let bytes = if is_dir {
        -1
    } else {
        fs::metadata(full).map_or(-1, |m| m.len() as i64)
    };
    let rec = Rec {
        path: rel.to_string(),
        is_dir,
        bytes,
        families: fams,
    };
    if is_exempt(rel, is_dir) {
        exempted.push(rec);
    } else {
        hits.push(rec);
    }
}

/// 递归扫描（与 `os.walk` 同序：目录先、且目录名排序；文件保持 readdir 序）。
fn walk(
    abs: &Path,
    base: &str,
    hits: &mut Vec<Rec>,
    exempted: &mut Vec<Rec>,
    formal: &mut Vec<Rec>,
) -> Result<()> {
    let mut dirs: Vec<String> = Vec::new();
    let mut files: Vec<String> = Vec::new();
    for entry in fs::read_dir(abs).with_context(|| format!("读取目录失败：{}", abs.display()))?
    {
        let entry = entry?;
        let name = entry.file_name().to_string_lossy().into_owned();
        if entry.file_type()?.is_dir() {
            if !SKIP_DIR_NAMES.contains(&name.as_str()) {
                dirs.push(name);
            }
        } else {
            files.push(name);
        }
    }
    dirs.sort();
    for name in &dirs {
        let rel = join_rel(base, name);
        let full = abs.join(name);
        handle_entry(&rel, true, &full, hits, exempted, formal);
        // 嵌套 Git 仓库（代码克隆）整体不扫：其内文件属上游产物。
        if !full.join(".git").exists() {
            walk(&full, &rel, hits, exempted, formal)?;
        }
    }
    for name in &files {
        let rel = join_rel(base, name);
        handle_entry(&rel, false, &abs.join(name), hits, exempted, formal);
    }
    Ok(())
}

fn scan(root: &Path) -> Result<(Vec<Rec>, Vec<Rec>, Vec<Rec>)> {
    let mut hits = Vec::new();
    let mut exempted = Vec::new();
    let mut formal = Vec::new();
    walk(root, "", &mut hits, &mut exempted, &mut formal)?;
    Ok((hits, exempted, formal))
}

fn byte_total(records: &[Rec]) -> i64 {
    records
        .iter()
        .filter(|r| r.bytes > 0)
        .map(|r| r.bytes)
        .sum()
}

fn sha256_of(path: &Path) -> String {
    let mut h = Sha256::new();
    let mut f = match fs::File::open(path) {
        Ok(f) => f,
        Err(_) => return String::new(),
    };
    let mut buf = vec![0u8; 1 << 20];
    loop {
        match f.read(&mut buf) {
            Ok(0) => break,
            Ok(n) => h.update(&buf[..n]),
            Err(_) => return String::new(),
        }
    }
    crate::hashhex::hex(h.finalize().as_ref())
}

/// Python `dump_tsv`：逐件台账（路径／目录标志／字节／sha256／族）。
fn dump_tsv(root: &Path, hits: &[Rec], dest: &Path) -> Result<usize> {
    if let Some(parent) = dest.parent() {
        fs::create_dir_all(parent)
            .with_context(|| format!("创建台账目录失败：{}", parent.display()))?;
    }
    let mut rows: Vec<&Rec> = hits.iter().collect();
    rows.sort_by(|a, b| a.path.cmp(&b.path));
    let mut f =
        fs::File::create(dest).with_context(|| format!("写入台账失败：{}", dest.display()))?;
    f.write_all("rel_path\tis_dir\tbytes\tsha256\tfamilies\n".as_bytes())?;
    for r in &rows {
        let digest = if r.is_dir {
            String::new()
        } else {
            sha256_of(&root.join(r.path.replace('/', std::path::MAIN_SEPARATOR_STR)))
        };
        let line = format!(
            "{}\t{}\t{}\t{}\t{}\n",
            r.path,
            i32::from(r.is_dir),
            r.bytes,
            digest,
            r.families.join(",")
        );
        f.write_all(line.as_bytes())?;
    }
    Ok(rows.len())
}

fn temp_dir(tag: &str) -> PathBuf {
    let nanos = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_nanos());
    std::env::temp_dir().join(format!("{tag}_{}_{}", std::process::id(), nanos))
}

fn touch(path: &Path) -> Result<()> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent)?;
    }
    fs::write(path, b"x\n")?;
    Ok(())
}

/// 判据非空自检：夹具须同时命中“违规／豁免／正式归档体／根守卫”四类。
fn selftest() -> Result<ExitCode> {
    let tmp = temp_dir("sidecar_selftest");
    let _ = fs::remove_dir_all(&tmp);
    let result = (|| -> Result<usize> {
        touch(&tmp.join("AGENTS.md"))?;
        let viol = [
            "docs/a.md.prebak-20261023",
            "docs/b.html.bak_20261020",
            "docs/c.md.pre_b004_20261005",
            "docs/d.txt.preback-t1",
            "docs/e.md.orig",
            "docs/f.patch.rej",
            "docs/g.htm~",
            "docs/h.duckdb.pre_fixdb",
            "docs/i-bak-20261001.md",
            "docs/j.md.pre",
            // 复合后缀（2026-10-24 补）：实测曾长期漏检的两件形态
            "docs/k.duckdb.closurebak",
            "docs/l.duckdb.driftbak",
            // 中缀 pre 日期形（2026-10-29 收窄后仍须命中）
            "docs/m-foo-pre-20261023.md",
        ];
        for rel in viol {
            touch(&tmp.join(rel.replace('/', std::path::MAIN_SEPARATOR_STR)))?;
        }
        // 备份目录名之下全部内容计入
        touch(&tmp.join("docs/_bak20261023/plain.md"))?;
        // 豁免：全史备份镜像目录内的旁路件
        touch(&tmp.join("script/_bak/20261017/outline.txt.prebak-20261017"))?;
        // 正式归档体：12-数据库备份 内 .tar.gz 不判违规，同目录 .pre_*.duckdb 仍判
        touch(&tmp.join("12-数据库备份/historical_claims/historical_claims-20261023.tar.gz"))?;
        touch(
            &tmp.join("12-数据库备份/historical_claims/historical_claims.pre_f4_20261016.duckdb"),
        )?;
        // 正常件不得误报
        touch(&tmp.join("docs/normal.md"))?;
        touch(&tmp.join("docs/pre-existing-note.md"))?;
        // 题名内含合法版本号（2026-10-29 收窄）：`1.1.3-pre-v1` 不是备份后缀
        touch(&tmp.join("docs/o-1.1.3-pre-v1-note.md"))?;

        let (hits, exempted, formal) = scan(&tmp)?;
        let paths: Vec<&str> = hits.iter().map(|r| r.path.as_str()).collect();
        let ex_paths: Vec<&str> = exempted.iter().map(|r| r.path.as_str()).collect();
        let has = |v: &[&str], p: &str| v.contains(&p);
        let checks: Vec<(&str, bool, bool)> = vec![
            ("T1 违规族全命中", viol.iter().all(|v| has(&paths, v)), true),
            (
                "T2 备份目录内容计入",
                has(&paths, "docs/_bak20261023/plain.md"),
                true,
            ),
            (
                "T3 数据库目录内旁路件不豁免",
                has(
                    &paths,
                    "12-数据库备份/historical_claims/historical_claims.pre_f4_20261016.duckdb",
                ),
                true,
            ),
            (
                "T4 全史镜像文件不入违规集",
                !has(&paths, "script/_bak/20261017/outline.txt.prebak-20261017"),
                true,
            ),
            (
                "T5 全史镜像记入豁免集",
                has(
                    &ex_paths,
                    "script/_bak/20261017/outline.txt.prebak-20261017",
                ),
                true,
            ),
            ("T6 容器目录不误报", !has(&paths, "script/_bak"), true),
            ("T7 正式归档体豁免", formal.len() == 1, true),
            (
                "T8 正常件零误报",
                has(&paths, "docs/normal.md") || has(&paths, "docs/pre-existing-note.md"),
                false,
            ),
            (
                "T9 违规文件计数",
                (hits.iter().filter(|r| !r.is_dir).count() == viol.len().saturating_add(2)),
                true,
            ),
            (
                "T9b 版本号题名不误报",
                !has(&paths, "docs/o-1.1.3-pre-v1-note.md"),
                true,
            ),
        ];
        let mut bad = 0usize;
        for (name, got, want) in &checks {
            let ok = got == want;
            println!(
                "  [{}] {}（got={} want={}）",
                if ok { "PASS" } else { "FAIL" },
                name,
                got,
                want
            );
            if !ok {
                bad = bad.saturating_add(1);
            }
        }
        // 根守卫：无 .git 也无 AGENTS.md 的目录必须被拒绝（首版曾误扫整盘）。
        let bare = temp_dir("sidecar_bare");
        let _ = fs::remove_dir_all(&bare);
        touch(&bare.join("x.md.prebak-1"))?;
        let rc = run_scan(&bare, false, false, 30, None)?;
        let ok = rc == 2;
        println!(
            "  [{}] T10 根守卫拒扫非项目根（rc={} want=2）",
            if ok { "PASS" } else { "FAIL" },
            rc
        );
        let _ = fs::remove_dir_all(&bare);
        if !ok {
            bad = bad.saturating_add(1);
        }
        Ok(bad)
    })();
    let _ = fs::remove_dir_all(&tmp);
    let bad = result?;
    println!(
        "dbtool audit-sidecar-backup --selftest：{}",
        if bad == 0 {
            "全部 PASS".to_string()
        } else {
            format!("FAIL {bad} 项")
        }
    );
    Ok(ExitCode::from(u8::from(bad != 0)))
}

#[derive(Serialize)]
struct ExemptOut {
    count: usize,
    bytes: i64,
    prefixes: Vec<&'static str>,
}

#[derive(Serialize)]
struct CountOut {
    count: usize,
    bytes: i64,
}

#[derive(Serialize)]
struct JsonOut {
    root: String,
    violations: usize,
    violation_bytes: i64,
    families: BTreeMap<String, u64>,
    exempt: ExemptOut,
    formal_db_archives: CountOut,
    list: Vec<Rec>,
}

/// 扫描主流程；`selftest` 的 T10 直接复用本函数取退出码。
fn run_scan(
    root: &Path,
    as_json: bool,
    quiet: bool,
    limit: usize,
    dump: Option<&Path>,
) -> Result<u8> {
    if !root.is_dir() {
        eprintln!("根目录不存在：{}", root.display());
        return Ok(2);
    }
    if !(root.join(".git").is_dir() || root.join("AGENTS.md").is_file()) {
        eprintln!(
            "拒绝扫描：{} 不像项目根（无 .git 目录也无 AGENTS.md）",
            root.display()
        );
        return Ok(2);
    }
    let (hits, exempted, formal) = scan(root)?;
    if let Some(dest) = dump {
        let n = dump_tsv(root, &hits, dest)?;
        println!("逐件台账已写入 {}（{} 件）", dest.display(), n);
    }
    // 族计数保持命中顺序（Python dict 插入序），输出时按计数降序稳定排序。
    let mut fam_count: Vec<(String, u64)> = Vec::new();
    for r in &hits {
        for f in &r.families {
            if let Some(slot) = fam_count.iter_mut().find(|(k, _)| k == f) {
                slot.1 = slot.1.saturating_add(1);
            } else {
                fam_count.push((f.clone(), 1));
            }
        }
    }

    if as_json {
        let families: BTreeMap<String, u64> = fam_count.iter().cloned().collect();
        let out = JsonOut {
            root: root.display().to_string(),
            violations: hits.len(),
            violation_bytes: byte_total(&hits),
            families,
            exempt: ExemptOut {
                count: exempted.len(),
                bytes: byte_total(&exempted),
                prefixes: EXEMPT_PREFIXES.to_vec(),
            },
            formal_db_archives: CountOut {
                count: formal.len(),
                bytes: byte_total(&formal),
            },
            list: hits.iter().take(200).cloned().collect(),
        };
        println!("{}", serde_json::to_string_pretty(&out)?);
    } else if quiet {
        println!(
            "违规 {} 件／{:.2} MB；豁免 {} 件；正式归档体 {} 件",
            hits.len(),
            byte_total(&hits) as f64 / 1048576.0,
            exempted.len(),
            formal.len()
        );
    } else {
        println!("旁路备份残留扫描（第三十六件）");
        println!("根目录：{}", root.display());
        fam_count.sort_by_key(|a| std::cmp::Reverse(a.1));
        for (f, n) in &fam_count {
            println!("  族 {f:<12} {n:5} 件");
        }
        println!(
            "违规：{} 件／{:.2} MB｜豁免（{}）：{} 件／{:.2} MB｜12-数据库备份 正式归档体：{} 件",
            hits.len(),
            byte_total(&hits) as f64 / 1048576.0,
            EXEMPT_PREFIXES.join("、"),
            exempted.len(),
            byte_total(&exempted) as f64 / 1048576.0,
            formal.len()
        );
        for r in hits.iter().take(limit) {
            println!(
                "  - {}{} [{}] {}",
                r.path,
                if r.is_dir { "/" } else { "" },
                r.families.join(","),
                if r.bytes < 0 {
                    "-".to_string()
                } else {
                    format!("{:.2} MB", r.bytes as f64 / 1048576.0)
                }
            );
        }
        if hits.len() > limit {
            println!(
                "  …另有 {} 件未列出（--json 取全量）",
                hits.len().saturating_sub(limit)
            );
        }
    }

    if !hits.is_empty() {
        println!("❌ FAIL｜存在旁路备份副本残留（判据见 流程规则.md“旁路备份全面禁止”）");
        return Ok(1);
    }
    println!("✅ PASS｜零残留（豁免与正式归档体除外）");
    Ok(0)
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut scan_root: Option<PathBuf> = None;
    let mut selftest_flag = false;
    let mut as_json = false;
    let mut quiet = false;
    let mut limit = 30usize;
    let mut dump: Option<PathBuf> = None;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--root" => {
                i = i.saturating_add(1);
                let v = argv.get(i).context("--root 缺参数值")?;
                scan_root = Some(PathBuf::from(v));
            }
            "--selftest" => selftest_flag = true,
            "--json" => as_json = true,
            "--quiet" => quiet = true,
            "--limit" => {
                i = i.saturating_add(1);
                let v = argv.get(i).context("--limit 缺参数值")?;
                limit = v.parse().with_context(|| format!("--limit 非法：{v}"))?;
            }
            "--dump" => {
                i = i.saturating_add(1);
                let v = argv.get(i).context("--dump 缺参数值")?;
                dump = Some(PathBuf::from(v));
            }
            other => bail!("未知参数：{other}"),
        }
        i = i.saturating_add(1);
    }
    if selftest_flag {
        return selftest();
    }
    let target: PathBuf = match scan_root {
        Some(p) => {
            if p.is_absolute() {
                p
            } else {
                root.join(p)
            }
        }
        None => root.to_path_buf(),
    }
    .components()
    .collect();
    Ok(ExitCode::from(run_scan(
        &target,
        as_json,
        quiet,
        limit,
        dump.as_deref(),
    )?))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn classify_matches_python_families() {
        assert_eq!(
            classify("a.md.prebak-20261023", false),
            vec!["prebak".to_string()]
        );
        assert_eq!(
            classify("k.duckdb.closurebak", false),
            vec!["bak-data-compound".to_string()]
        );
        assert_eq!(
            classify("m-foo-pre-20261023.md", false),
            vec!["pre-mid".to_string()]
        );
        assert!(classify("o-1.1.3-pre-v1-note.md", false).is_empty());
        assert!(classify("pre-existing-note.md", false).is_empty());
        assert_eq!(
            classify("_bak20261023", true),
            vec!["bak-mid".to_string(), "bak-dir".to_string()]
        );
        assert_eq!(classify("x_bak", true), vec!["bak-mid".to_string()]);
        assert_eq!(classify("x_bak", false), vec!["bak-mid".to_string()]);
    }

    #[test]
    fn exempt_prefix_covers_ancestors() {
        assert!(is_exempt("script/_bak/20261017/x.prebak", false));
        assert!(is_exempt("script/_bak/20261017", true));
        assert!(is_exempt("script/_bak", true));
        assert!(!is_exempt("script/_bak/20261018", true));
        assert!(!is_exempt("script/_bak2", true));
    }

    #[test]
    fn formal_archive_only_in_db_backup_dir() {
        assert!(in_db_backup_dir("12-数据库备份/x/y.tar.gz"));
        assert!(!in_db_backup_dir("script/x.tar.gz"));
        assert!(formal_db_archive().is_match("x.tar.gz"));
        assert!(formal_db_archive().is_match("schema.sql"));
        assert!(!formal_db_archive().is_match("x.md"));
    }
}
