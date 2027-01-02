//! `dbtool audit-disk-terminology` —— 磁盘层门禁·术语件＋换行件
//! （替代 `audit_disk_terminology.py`；默认只读，`--fix` 为唯一写操作）。
//!
//! 对象：`05-卷册大纲/` 全树（减去首层 `目录`／`映射`）。判据：
//!   * T1 术语：在效面精确词「基础系统」命中 = 0；
//!   * T2 换行：在效面 `.md`（含快照改名形 `x.md.*`）含 CRLF 或孤立 CR 的文件 = 0，
//!     按字节判（不经文本模式）。
//!
//! 豁免（仅 INFO，不判 FAIL）：E1 备份件（文件名含 `.preback`／`.bak`／`.pre-`／
//! `.pre_b`）；E2 历史复核登记件（`目录审阅复核纠正对照表-*.md`）。
//!
//! 退出码：0＝两项均 PASS；1＝任一判据命中；2＝对象目录缺失。
//! `--list` 打印口径；`--selftest` 判据非空（在效面缺陷须 FAIL、仅豁免件须不计 FAIL）。
//! `--fix`（2026-12-15，ykla 批准）：把**在效面**的「基础系统」逐处替换为「基本系统」，
//! 写前打印逐件清单，写后回读断言无残留；非 UTF-8 件跳过并报错。豁免件不动。
#![expect(
    clippy::print_stdout,
    clippy::print_stderr,
    reason = "CLI 工具正常输出"
)]

use anyhow::{Context, Result, bail};
use regex::Regex;
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;
use walkdir::WalkDir;

const TARGET: &str = "基础系统";
/// `--fix` 的替换目标（规则既定正名）。
const REPLACEMENT: &str = "基本系统";

type ExemptAgg = BTreeMap<&'static str, (usize, usize)>;
type TermHits = Vec<(String, usize)>;
type EolHits = Vec<(String, usize, usize)>;

fn backup_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"\.(preback|bak|pre[-_])").expect("backup regex"))
}

fn exempt_name_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^目录审阅复核纠正对照表-.*\.md$").expect("exempt name regex"))
}

fn is_exempt(name: &str) -> Option<&'static str> {
    if backup_re().is_match(name) {
        return Some("E1-backup");
    }
    if exempt_name_re().is_match(name) {
        return Some("E2-review-record");
    }
    None
}

fn rel_of(root: &Path, path: &Path) -> Option<String> {
    let rel = path.strip_prefix(root).ok()?;
    let parts: Vec<String> = rel
        .components()
        .map(|c| c.as_os_str().to_string_lossy().into_owned())
        .collect();
    Some(parts.join("/"))
}

fn first_component(rel: &str) -> &str {
    rel.split('/').next().unwrap_or("")
}

/// T1：返回 (hits, exempt)。hits＝(relpath, count)；exempt＝类名→(文件数, 命中数)。
fn run(root: &Path) -> (TermHits, ExemptAgg) {
    let mut hits = Vec::new();
    let mut exempt: ExemptAgg = BTreeMap::new();
    for entry in WalkDir::new(root).follow_links(false).sort_by_file_name() {
        let entry = match entry {
            Ok(e) => e,
            Err(_) => continue,
        };
        if !entry.file_type().is_file() {
            continue;
        }
        let Some(rel) = rel_of(root, entry.path()) else {
            continue;
        };
        if matches!(first_component(&rel), "目录" | "映射") {
            continue;
        }
        let Ok(bytes) = fs::read(entry.path()) else {
            continue;
        };
        let text = String::from_utf8_lossy(&bytes);
        let n = text.matches(TARGET).count();
        if n == 0 {
            continue;
        }
        let name = entry.file_name().to_string_lossy();
        if let Some(ex) = is_exempt(&name) {
            let slot = exempt.entry(ex).or_insert((0, 0));
            slot.0 += 1;
            slot.1 += n;
        } else {
            hits.push((rel, n));
        }
    }
    (hits, exempt)
}

/// `--fix`：把在效面的 TARGET 替换为 REPLACEMENT。
/// 返回 (改件数, 改处数, 跳过件)。写后逐件回读断言无 TARGET；不建旁路副本（红线 12）。
fn apply_fix(root: &Path) -> Result<(usize, usize, Vec<String>)> {
    let mut files = 0usize;
    let mut total = 0usize;
    let mut skipped: Vec<String> = Vec::new();
    for entry in WalkDir::new(root).follow_links(false).sort_by_file_name() {
        let entry = entry.context("遍历失败")?;
        if !entry.file_type().is_file() {
            continue;
        }
        let Some(rel) = rel_of(root, entry.path()) else {
            continue;
        };
        if matches!(first_component(&rel), "目录" | "映射") {
            continue;
        }
        let path = entry.path();
        let name = entry.file_name().to_string_lossy();
        if is_exempt(&name).is_some() {
            continue;
        }
        let Ok(bytes) = fs::read(path) else {
            continue;
        };
        // 仅处理严格 UTF-8：替换不改变换行与编码形态。
        let Ok(text) = std::str::from_utf8(&bytes) else {
            if String::from_utf8_lossy(&bytes).contains(TARGET) {
                skipped.push(rel);
            }
            continue;
        };
        let n = text.matches(TARGET).count();
        if n == 0 {
            continue;
        }
        let fixed = text.replace(TARGET, REPLACEMENT);
        fs::write(path, fixed.as_bytes())
            .with_context(|| format!("写盘失败：{}", path.display()))?;
        let back =
            fs::read_to_string(path).with_context(|| format!("回读失败：{}", path.display()))?;
        if back.contains(TARGET) {
            bail!("回读仍有「{TARGET}」：{}", path.display());
        }
        println!("  FIX {n} 处  {rel}");
        files += 1;
        total += n;
    }
    Ok((files, total, skipped))
}

/// T2：返回 (hits, exempt)。hits＝(relpath, crlf, `lone_cr`)。
fn run_eol(root: &Path) -> (EolHits, ExemptAgg) {
    let mut hits = Vec::new();
    let mut exempt: ExemptAgg = BTreeMap::new();
    for entry in WalkDir::new(root).follow_links(false).sort_by_file_name() {
        let entry = match entry {
            Ok(e) => e,
            Err(_) => continue,
        };
        if !entry.file_type().is_file() {
            continue;
        }
        let Some(rel) = rel_of(root, entry.path()) else {
            continue;
        };
        if matches!(first_component(&rel), "目录" | "映射") {
            continue;
        }
        let name = entry.file_name().to_string_lossy().into_owned();
        let low = name.to_lowercase();
        if !(low.ends_with(".md") || low.contains(".md.")) {
            continue;
        }
        let Ok(bytes) = fs::read(entry.path()) else {
            continue;
        };
        let mut n_crlf = 0usize;
        for w in bytes.windows(2) {
            if w == b"\r\n" {
                n_crlf += 1;
            }
        }
        let n_cr = bytes.iter().filter(|b| **b == b'\r').count();
        let n_lone = n_cr.saturating_sub(n_crlf);
        if n_crlf == 0 && n_lone == 0 {
            continue;
        }
        if let Some(ex) = is_exempt(&name) {
            let slot = exempt.entry(ex).or_insert((0, 0));
            slot.0 += 1;
            slot.1 += n_crlf + n_lone;
        } else {
            hits.push((rel, n_crlf, n_lone));
        }
    }
    (hits, exempt)
}

fn py_list(xs: &[&str]) -> String {
    format!(
        "[{}]",
        xs.iter()
            .map(|x| format!("'{x}'"))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

fn report(
    root: &Path,
    hits: &[(String, usize)],
    exempt: &ExemptAgg,
    eol_hits: &[(String, usize, usize)],
    eol_exempt: &ExemptAgg,
) -> u8 {
    println!("{}", "=".repeat(72));
    println!("磁盘层门禁·术语件（{TARGET}）＋换行件（CRLF）");
    println!("{}", "=".repeat(72));
    println!("对象目录：{}", root.display());
    println!("判据：T1 在效面「{TARGET}」= 0；T2 在效面 CRLF/孤立 CR 文件 = 0");
    let tot: usize = hits.iter().map(|(_, n)| *n).sum();
    println!("{}", "-".repeat(72));
    println!("  【T1 术语】");
    if hits.is_empty() {
        println!("    [PASS] 在效面命中 = 0");
    } else {
        println!("    [FAIL] 在效面命中 {tot} 处 / {} 文件：", hits.len());
        let mut sorted: Vec<&(String, usize)> = hits.iter().collect();
        sorted.sort_by_key(|x| std::cmp::Reverse(x.1));
        for (rel, n) in sorted {
            println!("        {n:>3}  {rel}");
        }
    }
    println!("  【T2 换行】");
    if eol_hits.is_empty() {
        println!("    [PASS] 在效面 CRLF/孤立 CR = 0");
    } else {
        println!(
            "    [FAIL] 在效面 {} 文件含 CR：CRLF {} 行、孤立 CR {} 行：",
            eol_hits.len(),
            eol_hits.iter().map(|x| x.1).sum::<usize>(),
            eol_hits.iter().map(|x| x.2).sum::<usize>()
        );
        let mut sorted: Vec<&(String, usize, usize)> = eol_hits.iter().collect();
        sorted.sort_by_key(|x| std::cmp::Reverse(x.1 + x.2));
        for (rel, a, b) in sorted {
            println!("        CRLF {a:>5}  孤立CR {b:>3}  {rel}");
        }
    }
    println!("{}", "-".repeat(72));
    println!("  豁免（INFO，非在效）：");
    let mut merged: ExemptAgg = BTreeMap::new();
    for src in [exempt, eol_exempt] {
        for (ex, (nf, nh)) in src {
            let slot = merged.entry(ex).or_insert((0, 0));
            slot.0 += nf;
            slot.1 += nh;
        }
    }
    if merged.is_empty() {
        println!("      （无）");
    }
    for (ex, (nf, nh)) in &merged {
        println!("      {ex:<18} 文件 {nf:>3} ／ 命中 {nh:>4}");
    }
    println!("{}", "-".repeat(72));
    let fails = usize::from(!hits.is_empty()) + usize::from(!eol_hits.is_empty());
    println!("  合计 2 项，FAIL {fails} 项");
    u8::from(fails != 0)
}

fn temp_dir(tag: &str) -> PathBuf {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map_or(0, |d| d.as_nanos());
    std::env::temp_dir().join(format!("{tag}_{}_{}", std::process::id(), nanos))
}

pub(crate) fn cmd_selftest() -> Result<ExitCode> {
    let tmp = temp_dir("diskterm");
    let _ = fs::remove_dir_all(&tmp);
    let result = (|| -> Result<bool> {
        // 夹具A：在效面含旧词（须 FAIL）
        let a = tmp.join("A");
        fs::create_dir_all(&a)?;
        fs::write(a.join("第01章-概述.md"), "FreeBSD 基础系统 x\n")?;
        let (ha, _) = run(&a);
        // 夹具B：仅备份件／复核登记件含旧词（须 PASS，且豁免 2 类）
        let b = tmp.join("B");
        fs::create_dir_all(&b)?;
        fs::write(b.join("x.md.bak_t1"), "基础系统\n")?;
        fs::write(b.join("目录审阅复核纠正对照表-2026-09-23.md"), "基础系统\n")?;
        fs::write(b.join("clean.md"), "基本系统\n")?;
        let (hb, eb) = run(&b);
        // 夹具C：在效面 CRLF（须 FAIL）
        let c = tmp.join("C");
        fs::create_dir_all(&c)?;
        fs::write(c.join("第02章-概述.md"), "line1\r\nline2\r\n")?;
        fs::write(c.join("ok.md"), "line1\nline2\n")?;
        let (hc, _) = run_eol(&c);
        // 夹具D：仅豁免件含 CRLF（须 PASS，豁免 2 类）
        let d = tmp.join("D");
        fs::create_dir_all(&d)?;
        fs::write(d.join("x.md.pre-20261001"), "a\r\nb\r\n")?;
        fs::write(d.join("目录审阅复核纠正对照表-2026-09-23.md"), "a\r\nb\r\n")?;
        fs::write(d.join("doc.md"), "a\nb\n")?;
        let (hd, ed) = run_eol(&d);
        // 夹具E：--fix 只改在效面，不动豁免件；改后复判 T1 须归零
        let e = tmp.join("E");
        fs::create_dir_all(&e)?;
        fs::write(e.join("第03章-概述.md"), "FreeBSD 基础系统 x 基础系统\n")?;
        fs::write(e.join("y.md.bak"), "基础系统\n")?;
        let (ef_files, ef_total, ef_skipped) = apply_fix(&e)?;
        let fixed_text = fs::read_to_string(e.join("第03章-概述.md"))?;
        let bak_text = fs::read_to_string(e.join("y.md.bak"))?;
        let (he_after, _) = run(&e);

        let eb_keys: Vec<&str> = eb.keys().copied().collect();
        let ed_keys: Vec<&str> = ed.keys().copied().collect();
        let ok = !ha.is_empty()
            && hb.is_empty()
            && eb_keys == ["E1-backup", "E2-review-record"]
            && !hc.is_empty()
            && hd.is_empty()
            && ed_keys == ["E1-backup", "E2-review-record"]
            && ef_files == 1
            && ef_total == 2
            && ef_skipped.is_empty()
            && !fixed_text.contains(TARGET)
            && fixed_text.matches(REPLACEMENT).count() == 2
            && bak_text.contains(TARGET)
            && he_after.is_empty();
        println!(
            "T1 夹具A（在效面含旧词）命中 {} 处（须 >0）",
            ha.iter().map(|(_, n)| n).sum::<usize>()
        );
        println!(
            "T1 夹具B（仅豁免件含旧词）命中 {} 处（须 =0）；豁免类 {}",
            hb.iter().map(|(_, n)| n).sum::<usize>(),
            py_list(&eb_keys)
        );
        println!("T2 夹具C（在效面 CRLF）命中 {} 文件（须 >0）", hc.len());
        println!(
            "T2 夹具D（仅豁免件 CRLF）命中 {} 文件（须 =0）；豁免类 {}",
            hd.len(),
            py_list(&ed_keys)
        );
        println!(
            "T1 夹具E（--fix）改 {ef_files} 件／{ef_total} 处（须 1／2），豁免件不动，改后复判命中 {}（须 0）",
            he_after.len()
        );
        Ok(ok)
    })();
    let _ = fs::remove_dir_all(&tmp);
    if result? {
        println!("  ✅ 判据非空：两类缺陷均命中、两类豁免均正确");
        Ok(ExitCode::from(0))
    } else {
        eprintln!("  ❌ 判据可能为空");
        Ok(ExitCode::from(1))
    }
}

pub fn run_cli(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut list = false;
    let mut selftest = false;
    let mut fix = false;
    let mut scan_root: Option<String> = None;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--list" => list = true,
            "--selftest" => selftest = true,
            "--fix" => fix = true,
            "--root" => {
                i += 1;
                let v = argv.get(i).context("--root 缺参数值")?;
                scan_root = Some(v.clone());
            }
            other => bail!("未知参数：{other}"),
        }
        i += 1;
    }
    if selftest {
        return cmd_selftest();
    }
    let target: PathBuf = match scan_root {
        Some(p) => {
            let pb = PathBuf::from(p);
            if pb.is_absolute() { pb } else { root.join(pb) }
        }
        None => root.join("05-卷册大纲"),
    }
    .components()
    .collect();
    if list {
        println!("对象：{}", target.display());
        println!("判据：T1 在效面「{TARGET}」= 0；T2 在效面 .md 含 CRLF/孤立 CR = 0");
        println!("修正：--fix 把在效面「{TARGET}」替换为「{REPLACEMENT}」（写后回读断言）");
        println!(
            "豁免：E1 备份件（.preback/.bak/.pre-/.pre_b）｜E2 历史复核登记件（目录审阅复核纠正对照表-*.md）"
        );
        return Ok(ExitCode::from(0));
    }
    if !target.exists() {
        eprintln!("依赖缺失：{}", target.display());
        return Ok(ExitCode::from(2));
    }
    if fix {
        let (files, total, skipped) = apply_fix(&target)?;
        println!("[fix] 改 {files} 件／{total} 处：{TARGET} → {REPLACEMENT}");
        for s in &skipped {
            eprintln!("  跳过（非 UTF-8）：{s}");
        }
    }
    let (hits, exempt) = run(&target);
    let (eol_hits, eol_exempt) = run_eol(&target);
    Ok(ExitCode::from(report(
        &target,
        &hits,
        &exempt,
        &eol_hits,
        &eol_exempt,
    )))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn exempt_classes() {
        assert_eq!(is_exempt("x.md.bak_t1"), Some("E1-backup"));
        assert_eq!(is_exempt("x.md.pre-20261001"), Some("E1-backup"));
        assert_eq!(
            is_exempt("目录审阅复核纠正对照表-2026-09-23.md"),
            Some("E2-review-record")
        );
        assert_eq!(is_exempt("normal.md"), None);
    }
}
