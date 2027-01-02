//! `dbtool audit-tool-registry` —— 第四十八件：S09 全局工具表校验
//! （替代 `audit_tool_registry.py`；只读）。
//!
//! B1 工具总表.tsv 存在且表头 21 字段全等；B2 必填非空；B3 lifecycle 枚举；
//! B4 path 在磁盘存在；B5 tracked 与 `git ls-files` 一致；B6 stable 三判据
//! （`tracked＋规则引用＋selftest；last_verified` 空仅 WARN）；B7 id／path 唯一；
//! B8 固定目录顶层 `.py/.mjs/.js/.sql` 无未入表孤儿；B9 one-shot 清单 tracked=true
//! 即 FAIL，stale／unknown 只统计；B10 `工具总表.md` 的 stable 计数与 TSV 复算一致；
//! B11 两 TSV 直角引号 0 处。
//!
//! 退出码：0＝PASS；1＝FAIL。`--selftest` 七项（干净样本＋M1—M6）。

use anyhow::{Context, Result, bail};
use regex::Regex;
use std::collections::{HashMap, HashSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};
use std::sync::OnceLock;

const FIXED_DIR: &str = "00-编纂规则与格式规范/01-规则/脚本与命令";
const OUT_REL: &str = "specs/006-toolchain-db-standardization/deliverables/S09";
const REQUIRED: [&str; 9] = [
    "tool_id",
    "name",
    "path",
    "category",
    "language",
    "purpose",
    "owner",
    "lifecycle",
    "tracked",
];
const LIFECYCLES: [&str; 5] = [
    "stable",
    "experimental",
    "deprecated",
    "one-shot",
    "external",
];
const HEADER: [&str; 21] = [
    "tool_id",
    "name",
    "path",
    "category",
    "language",
    "entrypoint",
    "purpose",
    "owner",
    "created_at",
    "last_modified",
    "lifecycle",
    "tracked",
    "rule_references",
    "gates",
    "dependencies",
    "invocation",
    "exit_codes",
    "last_verified",
    "verification_method",
    "risk",
    "notes",
];

fn stable_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"stable (\d+)").expect("stable count regex"))
}

fn py_list<S: AsRef<str>>(items: &[S]) -> String {
    format!(
        "[{}]",
        items
            .iter()
            .map(|x| {
                let v = x.as_ref().replace('\\', "\\\\").replace('\'', "\\'");
                format!("'{v}'")
            })
            .collect::<Vec<_>>()
            .join(", ")
    )
}

fn git_tracked(root: &Path) -> HashSet<String> {
    let out = Command::new(exe_resolve::resolve("git"))
        .args(["ls-files", "-z"])
        .current_dir(root)
        .output();
    let Ok(out) = out else { return HashSet::new() };
    if !out.status.success() {
        return HashSet::new();
    }
    String::from_utf8_lossy(&out.stdout)
        .split('\0')
        .filter(|s| !s.is_empty())
        .map(|s| s.replace('\\', "/"))
        .collect()
}

/// 最小 TSV 解析（支持双引号字段与 `""` 转义，与 csv 方言对齐）。
fn parse_tsv_line(line: &str) -> Vec<String> {
    let mut fields = Vec::new();
    let mut cur = String::new();
    let mut in_quotes = false;
    let mut chars = line.chars().peekable();
    while let Some(c) = chars.next() {
        if in_quotes {
            if c == '"' {
                if chars.peek() == Some(&'"') {
                    cur.push('"');
                    chars.next();
                } else {
                    in_quotes = false;
                }
            } else {
                cur.push(c);
            }
        } else if c == '"' && cur.is_empty() {
            in_quotes = true;
        } else if c == '\t' {
            fields.push(std::mem::take(&mut cur));
        } else {
            cur.push(c);
        }
    }
    fields.push(cur);
    fields
}

type TsvRows = Vec<HashMap<String, String>>;

fn load_tsv(path: &Path) -> Result<(Vec<String>, TsvRows)> {
    let text = fs::read_to_string(path).with_context(|| format!("读取失败：{}", path.display()))?;
    let mut lines = text.split('\n').filter(|l| !l.is_empty());
    let header: Vec<String> = lines.next().map_or_default(parse_tsv_line);
    let mut rows = Vec::new();
    for line in lines {
        if line.trim().is_empty() {
            continue;
        }
        let fields = parse_tsv_line(line);
        let mut row = HashMap::new();
        for (i, h) in header.iter().enumerate() {
            row.insert(h.clone(), fields.get(i).cloned().unwrap_or_default());
        }
        rows.push(row);
    }
    Ok((header, rows))
}

struct CheckOut {
    errors: Vec<String>,
    warns: Vec<String>,
    stats: HashMap<String, usize>,
}

fn check(root: &Path, tracked: Option<&HashSet<String>>) -> Result<CheckOut> {
    let owned;
    let tracked = if let Some(t) = tracked { t } else {
        owned = git_tracked(root);
        &owned
    };
    let out_dir = root.join(OUT_REL);
    let tsv = out_dir.join("工具总表.tsv");
    let one = out_dir.join("one-shot清单.tsv");
    let md = out_dir.join("工具总表.md");
    let mut errors = Vec::new();
    let mut warns = Vec::new();
    let mut stats: HashMap<String, usize> = HashMap::new();

    if !tsv.exists() {
        errors.push(format!(
            "B1 缺失 {}",
            tsv.strip_prefix(root)
                .unwrap_or(&tsv)
                .to_string_lossy()
                .replace('\\', "/")
        ));
        return Ok(CheckOut {
            errors,
            warns,
            stats,
        });
    }
    let (header, rows) = load_tsv(&tsv)?;
    if header.iter().map(String::as_str).collect::<Vec<_>>() != HEADER {
        errors.push(format!(
            "B1 表头漂移：{} ≠ {}",
            py_list(&header),
            py_list(&HEADER)
        ));
    }
    stats.insert("rows".into(), rows.len());
    if rows.is_empty() {
        errors.push("B1 表为空".into());
        return Ok(CheckOut {
            errors,
            warns,
            stats,
        });
    }

    let mut seen_ids: HashMap<String, usize> = HashMap::new();
    let mut seen_paths: HashMap<String, usize> = HashMap::new();
    for (i, r) in rows.iter().enumerate() {
        let no = i.saturating_add(2);
        let field = |k: &str| r.get(k).cloned().unwrap_or_default();
        for f in REQUIRED {
            if field(f).trim().is_empty() {
                errors.push(format!("B2 行{no} {} 必填字段空：{f}", field("path")));
            }
        }
        let life = field("lifecycle").trim().to_string();
        if !life.is_empty() && !LIFECYCLES.contains(&life.as_str()) {
            errors.push(format!(
                "B3 行{no} {} lifecycle 非法：{life}",
                field("path")
            ));
        }
        let rel = field("path").replace('\\', "/");
        if !rel.is_empty() && !root.join(&rel).exists() {
            errors.push(format!("B4 行{no} path 不存在：{rel}"));
        }
        let is_trk = field("tracked").trim() == "true";
        let in_git = tracked.contains(&rel);
        if !rel.is_empty() && is_trk != in_git {
            errors.push(format!(
                "B5 行{no} tracked 不一致：表={} 真值={}：{rel}",
                if is_trk { "true" } else { "false" },
                if in_git { "true" } else { "false" }
            ));
        }
        if life == "stable" {
            if !is_trk {
                errors.push(format!("B6 行{no} stable 但未 tracked：{rel}"));
            }
            if field("rule_references").trim().is_empty() {
                errors.push(format!("B6 行{no} stable 但无规则引用：{rel}"));
            }
            if field("verification_method").trim() != "selftest" {
                errors.push(format!("B6 行{no} stable 但无 selftest 声明：{rel}"));
            }
            if field("last_verified").trim().is_empty() {
                warns.push(format!(
                    "B6 行{no} stable 缺 90 天调用证据（last_verified 空）：{rel}"
                ));
            }
        }
        *seen_ids.entry(field("tool_id")).or_insert(0) = (*seen_ids.entry(field("tool_id")).or_insert(0)).saturating_add(1);
        *seen_paths.entry(rel).or_insert(0) = (*seen_paths.entry(rel).or_insert(0)).saturating_add(1);
    }

    let dup_ids: Vec<&String> = seen_ids
        .iter()
        .filter(|(_, v)| **v > 1)
        .map(|(k, _)| k)
        .collect();
    let dup_paths: Vec<&String> = seen_paths
        .iter()
        .filter(|(_, v)| **v > 1)
        .map(|(k, _)| k)
        .collect();
    if !dup_ids.is_empty() {
        errors.push(format!("B7 tool_id 重复：{}", py_list(&dup_ids)));
    }
    if !dup_paths.is_empty() {
        errors.push(format!("B7 path 重复：{}", py_list(&dup_paths)));
    }

    let fixed = root.join(FIXED_DIR);
    let mut orphans: Vec<String> = Vec::new();
    if fixed.exists() {
        if let Ok(rd) = fs::read_dir(&fixed) {
            for e in rd.flatten() {
                if !e.file_type().is_ok_and(|t| t.is_file()) {
                    continue;
                }
                let name = e.file_name().to_string_lossy().into_owned();
                let ext = name
                    .rsplit_once('.')
                    .map_or_default(|(_, x)| format!(".{}", x.to_lowercase()));
                if !matches!(ext.as_str(), ".py" | ".mjs" | ".js" | ".sql") {
                    continue;
                }
                let rel = format!("{FIXED_DIR}/{name}");
                if !seen_paths.contains_key(&rel) {
                    orphans.push(rel);
                }
            }
        }
        orphans.sort();
        if !orphans.is_empty() {
            errors.push(format!(
                "B8 孤儿未入表 {} 件：{}",
                orphans.len(),
                py_list(&orphans[..orphans.len().min(10)])
            ));
        }
    }
    stats.insert(
        "orphans".into(),
        if fixed.exists() { orphans.len() } else { 0 },
    );

    if one.exists() {
        let (_h, orows) = load_tsv(&one)?;
        let bad: Vec<String> = orows
            .iter()
            .filter(|r| r.get("tracked").map(String::as_str) == Some("true"))
            .map(|r| r.get("path").cloned().unwrap_or_default())
            .collect();
        if !bad.is_empty() {
            errors.push(format!(
                "B9 one-shot 清单含已跟踪件 {}：{}",
                bad.len(),
                py_list(&bad[..bad.len().min(5)])
            ));
        }
        stats.insert("oneshot".into(), orows.len());
        let stale = orows
            .iter()
            .filter(|r| r.get("ttl").map(String::as_str) == Some("stale"))
            .count();
        let unknown = orows
            .iter()
            .filter(|r| r.get("ttl").map(String::as_str) == Some("unknown"))
            .count();
        stats.insert("stale".into(), stale);
        stats.insert("unknown".into(), unknown);
        if stale > 0 {
            warns.push(format!(
                "B9 清理候选 {stale} 件（TTL 超期，不自动删除，执行见 S11 机制）"
            ));
        }
    } else {
        errors.push("B9 缺失 one-shot清单.tsv".into());
    }

    if md.exists() {
        let text =
            fs::read_to_string(&md).with_context(|| format!("读取失败：{}", md.display()))?;
        let n_stable = rows
            .iter()
            .filter(|r| r.get("lifecycle").map(String::as_str) == Some("stable"))
            .count();
        if let Some(c) = stable_re().captures(&text) {
            let n: usize = c
                .get(1)
                .map_or("0", |m| m.as_str())
                .parse()
                .unwrap_or(0);
            if n != n_stable {
                errors.push(format!("B10 dashboard stable {n} ≠ TSV 复算 {n_stable}"));
            }
        } else {
            errors.push("B10 dashboard 缺 stable 计数".into());
        }
    } else {
        errors.push("B10 缺失 工具总表.md".into());
    }

    let corner = ['\u{300C}', '\u{300D}', '\u{300E}', '\u{300F}'];
    for (p, label) in [(&tsv, "工具总表.tsv"), (&one, "one-shot清单.tsv")] {
        if p.exists() {
            let txt = fs::read_to_string(p).unwrap_or_default();
            let hits: usize = corner.iter().map(|c| txt.matches(*c).count()).sum();
            if hits > 0 {
                errors.push(format!("B11 {label} 含直角引号 {hits} 处（生成器应弯化）"));
            }
        }
    }

    stats.insert(
        "stable".into(),
        rows.iter()
            .filter(|r| r.get("lifecycle").map(String::as_str) == Some("stable"))
            .count(),
    );
    Ok(CheckOut {
        errors,
        warns,
        stats,
    })
}

fn run(root: &Path, tracked: Option<&HashSet<String>>, quiet: bool) -> Result<u8> {
    let out = check(root, tracked)?;
    if !quiet {
        println!(
            "工具总表 {} 行；stable {}；one-shot {}（stale {}／unknown {}）；孤儿 {}",
            out.stats.get("rows").copied().unwrap_or(0),
            out.stats.get("stable").copied().unwrap_or(0),
            out.stats.get("oneshot").copied().unwrap_or(0),
            out.stats.get("stale").copied().unwrap_or(0),
            out.stats.get("unknown").copied().unwrap_or(0),
            out.stats.get("orphans").copied().unwrap_or(0)
        );
    }
    for w in &out.warns {
        println!("WARN {w}");
    }
    for e in &out.errors {
        println!("FAIL {e}");
    }
    if out.errors.is_empty() {
        println!("RESULT: PASS");
        Ok(0)
    } else {
        println!("RESULT: FAIL（{} 条）", out.errors.len());
        Ok(1)
    }
}

fn temp_dir(tag: &str) -> PathBuf {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map_or(0, |d| d.as_nanos());
    std::env::temp_dir().join(format!("{tag}_{}_{}", std::process::id(), nanos))
}

fn write_fixture(root: &Path, rows: &[HashMap<String, String>]) -> Result<()> {
    let fixed = root.join(FIXED_DIR);
    let out = root.join(OUT_REL);
    fs::create_dir_all(&fixed)?;
    fs::create_dir_all(&out)?;
    fs::write(
        fixed.join("a.py"),
        "\"\"\"A 测试工具。\"\"\"\nimport argparse\nap=argparse.ArgumentParser()\nap.add_argument(\"--selftest\",action=\"store_true\")\n",
    )?;
    let text = format!(
        "{}\n{}",
        HEADER.join("\t"),
        rows.iter()
            .map(|r| HEADER
                .iter()
                .map(|h| r.get(*h).cloned().unwrap_or_default())
                .collect::<Vec<_>>()
                .join("\t"))
            .collect::<Vec<_>>()
            .join("\n")
    );
    fs::write(out.join("工具总表.tsv"), text + "\n")?;
    fs::write(
        out.join("one-shot清单.tsv"),
        "path\text\tbytes\tdate_asof\tdate_source\tage_days\tttl\ttracked\tpurpose\n",
    )?;
    let n_stable = rows
        .iter()
        .filter(|r| r.get("lifecycle").map(String::as_str) == Some("stable"))
        .count();
    fs::write(
        out.join("工具总表.md"),
        format!("# t\n\n- 生命周期：stable {n_stable}／experimental 0\n"),
    )?;
    Ok(())
}

fn selftest() -> Result<u8> {
    let mut fails: Vec<String> = Vec::new();
    let base_row = |rel: &str| {
        let mut row: HashMap<String, String> = HEADER
            .iter()
            .map(|h| ((*h).to_string(), String::new()))
            .collect();
        for (k, v) in [
            ("tool_id", "T-GA-001"),
            ("name", "a.py"),
            ("path", rel),
            ("category", "gate"),
            ("language", "python"),
            ("entrypoint", "python a.py"),
            ("purpose", "A 测试工具。"),
            ("owner", "ykla"),
            ("created_at", "2026-01-01"),
            ("last_modified", "2026-01-01"),
            ("lifecycle", "stable"),
            ("tracked", "true"),
            ("rule_references", "00-编纂规则与格式规范/01-规则/x.md"),
            ("gates", "第X件"),
            ("invocation", "python a.py --selftest"),
            ("exit_codes", "0=ok;1=fail"),
            ("last_verified", ""),
            ("verification_method", "selftest"),
            ("risk", "high"),
            ("notes", ""),
        ] {
            row.insert(k.to_string(), v.to_string());
        }
        row
    };

    let rel_a = format!("{FIXED_DIR}/a.py");
    let tracked_a: HashSet<String> = [rel_a.clone()].into_iter().collect();

    type Mut = fn(&mut Vec<HashMap<String, String>>, &Path);
    let cases: Vec<(&str, Mut, &str, bool)> = vec![
        ("干净样本", |_r, _f| {}, "", false),
        (
            "M1 必填缺失",
            |r, _f| {
                r[0].insert("purpose".into(), String::new());
            },
            "B2",
            true,
        ),
        (
            "M2 lifecycle 非法",
            |r, _f| {
                r[0].insert("lifecycle".into(), "zombie".into());
            },
            "B3",
            true,
        ),
        (
            "M3 stable 缺 selftest",
            |r, _f| {
                r[0].insert("verification_method".into(), String::new());
            },
            "B6",
            true,
        ),
        (
            "M4 tracked 不一致",
            |r, _f| {
                r[0].insert("lifecycle".into(), "experimental".into());
                r[0].insert("tracked".into(), "false".into());
            },
            "B5",
            true,
        ),
        (
            "M5 id/path 重复",
            |r, _f| {
                let r2 = r[0].clone();
                r.push(r2);
            },
            "B7",
            true,
        ),
        (
            "M6 孤儿未入表",
            |_r, f| {
                let _ = fs::write(f.join("b.py"), "\"\"\"B 孤儿。\"\"\"\n");
            },
            "B8",
            true,
        ),
    ];

    for (name, mutate, want_code, want_error) in cases {
        let td = temp_dir("toolreg_selftest");
        let _ = fs::remove_dir_all(&td);
        let mut rows = vec![base_row(&rel_a)];
        // 先建目录，M6 需要 fixed 目录存在。
        fs::create_dir_all(td.join(FIXED_DIR))?;
        mutate(&mut rows, &td.join(FIXED_DIR));
        write_fixture(&td, &rows)?;
        let code = run(&td, Some(&tracked_a), true)?;
        let errs = check(&td, Some(&tracked_a))?.errors;
        let hit = errs.iter().any(|e| e.starts_with(want_code));
        if want_error && (code == 0 || !hit) {
            fails.push(format!(
                "{name}: 期望 {want_code} 命中，实际 code={code} errors={:?}",
                &errs[..errs.len().min(3)]
            ));
        }
        if !want_error && code != 0 {
            fails.push(format!(
                "{name}: 期望 PASS，实际 code={code} errors={:?}",
                &errs[..errs.len().min(3)]
            ));
        }
        let _ = fs::remove_dir_all(&td);
    }

    if !fails.is_empty() {
        for f in &fails {
            println!("FAIL {f}");
        }
        println!("SELFTEST: FAIL（{}/7）", fails.len());
        return Ok(1);
    }
    println!("SELFTEST: PASS（7/7：干净样本＋M1—M6）");
    Ok(0)
}

pub fn run_cli(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut scan_root: Option<String> = None;
    let mut selftest_flag = false;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--check" => {}
            "--selftest" => selftest_flag = true,
            "--root" => {
                i = i.saturating_add(1);
                scan_root = Some(argv.get(i).context("--root 缺参数值")?.clone());
            }
            other => bail!("未知参数：{other}"),
        }
        i = i.saturating_add(1);
    }
    if selftest_flag {
        return Ok(ExitCode::from(selftest()?));
    }
    let base: PathBuf = match scan_root {
        Some(r) => {
            let pb = PathBuf::from(r);
            if pb.is_absolute() { pb } else { root.join(pb) }
        }
        None => root.to_path_buf(),
    }
    .components()
    .collect();
    Ok(ExitCode::from(run(&base, None, false)?))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tsv_parser_quotes() {
        assert_eq!(parse_tsv_line("a\tb\tc"), vec!["a", "b", "c"]);
        assert_eq!(parse_tsv_line("a\t\"b\tc\"\td"), vec!["a", "b\tc", "d"]);
        assert_eq!(parse_tsv_line("a\t\"b\"\"c\""), vec!["a", "b\"c"]);
    }

    #[test]
    fn header_shape() {
        assert_eq!(HEADER.len(), 21);
        assert_eq!(REQUIRED.len(), 9);
    }
}
