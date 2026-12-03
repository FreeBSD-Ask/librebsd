//! `dbtool audit-spec-pairing` —— 第四十九件：建议书—specs 四件套配对与三位编号
//! （替代 `audit_spec_pairing.py`；只读）。
//!
//! N1 编号连续；N2 四件套齐且非空；N3 建议书同号配对（NNN≥007）；N4 frontmatter
//! 必填与枚举；N5 索引双向覆盖；N6 无游离目录；N7 建议书／任务书反向配对。
//! 001—006 为历史豁免。退出码 0/1。`--list` 打印编号与状态；`--selftest` 正负夹具。

use anyhow::{Context, Result, bail};
use regex::Regex;
use std::collections::{HashMap, HashSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

const FOUR: [&str; 4] = ["spec.md", "plan.md", "tasks.md", "checklist.md"];
const LEGACY_MAX: usize = 6;
const STATUSES: [&str; 5] = ["draft", "approved", "in-progress", "closed", "retired"];
const REQUIRED_FM: [&str; 7] = [
    "title",
    "version",
    "status",
    "owner",
    "created",
    "updated",
    "recommendation",
];

fn spec_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(\d{3})-([a-z0-9][a-z0-9-]*)$").expect("spec dir regex"))
}

fn rec_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(\d{3})-(.*(?:建议书|任务书).*)\.md$").expect("rec regex"))
}

fn date_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^\d{4}-\d{2}-\d{2}$").expect("date regex"))
}

fn index_row_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?m)^\|\s*(\d{3})\s*\|").expect("index row regex"))
}

fn read_text(path: &Path) -> String {
    fs::read_to_string(path)
        .map(|s| s.strip_prefix('\u{feff}').unwrap_or(&s).to_string())
        .unwrap_or_default()
}

fn frontmatter(text: &str) -> HashMap<String, String> {
    let mut out = HashMap::new();
    if !text.starts_with("---") {
        return out;
    }
    let Some(end) = text[3..].find("\n---").map(|i| i + 3) else {
        return out;
    };
    let block = &text[3..end];
    for line in block.split('\n') {
        if line.is_empty()
            || line.starts_with(' ')
            || line.starts_with('\t')
            || line.starts_with('#')
        {
            continue;
        }
        let Some((k, v)) = line.split_once(':') else {
            continue;
        };
        let key = k.trim().to_string();
        let mut value = v.trim().to_string();
        let chars: Vec<char> = value.chars().collect();
        if chars.len() >= 2
            && chars[0] == chars[chars.len() - 1]
            && (chars[0] == '"' || chars[0] == '\'')
        {
            value = chars[1..chars.len() - 1].iter().collect();
        }
        if !key.is_empty() {
            out.insert(key, value);
        }
    }
    out
}

fn spec_dirs(root: &Path) -> Vec<PathBuf> {
    let base = root.join("specs");
    if !base.is_dir() {
        return Vec::new();
    }
    let mut dirs: Vec<PathBuf> = fs::read_dir(&base)
        .map(|rd| {
            rd.flatten()
                .filter(|e| e.file_type().map(|t| t.is_dir()).unwrap_or(false))
                .map(|e| e.path())
                .filter(|p| {
                    p.file_name()
                        .map(|n| spec_re().is_match(&n.to_string_lossy()))
                        .unwrap_or(false)
                })
                .collect()
        })
        .unwrap_or_default();
    dirs.sort();
    dirs
}

fn num_of(dir: &Path) -> usize {
    let Some(name) = dir.file_name() else {
        return 0;
    };
    let name = name.to_string_lossy().into_owned();
    spec_re()
        .captures(&name)
        .and_then(|c| c.get(1))
        .and_then(|m| m.as_str().parse().ok())
        .unwrap_or(0)
}

fn index_numbers(root: &Path) -> HashSet<usize> {
    let text = read_text(&root.join("specs/README.md"));
    index_row_re()
        .captures_iter(&text)
        .filter_map(|c| c.get(1).and_then(|m| m.as_str().parse().ok()))
        .collect()
}

fn join_nums(nums: &[usize]) -> String {
    nums.iter()
        .map(|n| format!("{:03}", n))
        .collect::<Vec<_>>()
        .join("、")
}

fn validate(root: &Path) -> Vec<(&'static str, String)> {
    let mut problems: Vec<(&'static str, String)> = Vec::new();
    let base = root.join("specs");
    if !base.is_dir() {
        return vec![("N0", "specs/ 目录不存在".to_string())];
    }
    if !base.join("README.md").is_file() {
        problems.push(("N0", "specs/README.md 不存在".to_string()));
    }
    let dirs = spec_dirs(root);
    if dirs.is_empty() {
        problems.push(("N1", "specs/ 下无 NNN-slug 目录".to_string()));
        return problems;
    }
    let nums: Vec<usize> = dirs.iter().map(|d| num_of(d)).collect();
    let uniq: HashSet<usize> = nums.iter().copied().collect();
    if uniq.len() != nums.len() {
        problems.push(("N1", format!("编号重复：{:?}", nums)));
    }
    let expected: Vec<usize> = (1..=nums.len()).collect();
    let mut sorted_nums = nums.clone();
    sorted_nums.sort();
    if sorted_nums != expected {
        let missing: Vec<usize> = (1..=nums.len()).filter(|n| !uniq.contains(n)).collect();
        let extra: Vec<usize> = nums.iter().copied().filter(|n| *n > nums.len()).collect();
        let mut extra_sorted = extra;
        extra_sorted.sort();
        let mut detail = Vec::new();
        if !missing.is_empty() {
            detail.push(format!("缺号 {}", join_nums(&missing)));
        }
        if !extra_sorted.is_empty() {
            detail.push(format!("越界 {}", join_nums(&extra_sorted)));
        }
        problems.push(("N1", format!("编号不连续：{}", detail.join("；"))));
    }

    for d in &dirs {
        let name = d
            .file_name()
            .map(|n| n.to_string_lossy().into_owned())
            .unwrap_or_default();
        let n = num_of(d);
        let missing: Vec<&str> = FOUR
            .iter()
            .copied()
            .filter(|f| !d.join(f).is_file())
            .collect();
        let empty: Vec<&str> = FOUR
            .iter()
            .copied()
            .filter(|f| d.join(f).is_file() && read_text(&d.join(f)).trim().is_empty())
            .collect();
        if !missing.is_empty() {
            problems.push(("N2", format!("{name} 缺 {}", missing.join("、"))));
        }
        if !empty.is_empty() {
            problems.push(("N2", format!("{name} 的空文件：{}", empty.join("、"))));
        }
        if n <= LEGACY_MAX {
            continue;
        }
        let fm = frontmatter(&read_text(&d.join("spec.md")));
        let rec = fm.get("recommendation").cloned().unwrap_or_default();
        let rec = rec.trim().to_string();
        if rec.is_empty() {
            problems.push(("N3", format!("{name} 缺 recommendation: 字段")));
        } else {
            let rec_path = root.join(&rec);
            if !rec_path.is_file() {
                problems.push(("N3", format!("{name} recommendation 指向不存在：{rec}")));
            } else {
                let rn = rec_path
                    .file_name()
                    .map(|x| x.to_string_lossy().into_owned())
                    .unwrap_or_default();
                if !rn.starts_with(&format!("{:03}-", n)) {
                    problems.push((
                        "N3",
                        format!("{name} recommendation 文件名非 {:03}- 开头：{rn}", n),
                    ));
                } else {
                    let rec_text = read_text(&rec_path);
                    if !rec_text.contains(&name) && !rec_text.contains(&format!("specs/{name}")) {
                        problems.push(("N3", format!("{name} 建议书未回指 spec 包目录名")));
                    }
                }
            }
        }
        for key in REQUIRED_FM {
            if fm.get(key).map(|v| v.trim().is_empty()).unwrap_or(true) {
                problems.push(("N4", format!("{name} 缺 frontmatter 字段 {key}")));
            }
        }
        let status = fm.get("status").cloned().unwrap_or_default();
        let status = status.trim();
        if !status.is_empty() && !STATUSES.contains(&status) {
            problems.push(("N4", format!("{name} status={status} 不在枚举内")));
        }
        for key in ["created", "updated"] {
            let value = fm.get(key).cloned().unwrap_or_default();
            let value = value.trim();
            if !value.is_empty() && !date_re().is_match(value) {
                problems.push(("N4", format!("{name} {key}={value} 非 YYYY-MM-DD")));
            }
        }
    }

    let indexed = index_numbers(root);
    let disk: HashSet<usize> = nums.iter().copied().collect();
    if indexed != disk {
        let missing: Vec<usize> = disk.difference(&indexed).copied().collect();
        let orphan: Vec<usize> = indexed.difference(&disk).copied().collect();
        let mut missing_sorted = missing;
        missing_sorted.sort();
        let mut orphan_sorted = orphan;
        orphan_sorted.sort();
        let mut detail = Vec::new();
        if !missing_sorted.is_empty() {
            detail.push(format!("目录未入索引 {}", join_nums(&missing_sorted)));
        }
        if !orphan_sorted.is_empty() {
            detail.push(format!("索引行无目录 {}", join_nums(&orphan_sorted)));
        }
        problems.push(("N5", detail.join("；")));
    }

    if let Ok(rd) = fs::read_dir(&base) {
        let mut entries: Vec<PathBuf> = rd.flatten().map(|e| e.path()).collect();
        entries.sort();
        for d in entries {
            if !d.is_dir() {
                continue;
            }
            let name = d
                .file_name()
                .map(|n| n.to_string_lossy().into_owned())
                .unwrap_or_default();
            if !spec_re().is_match(&name) {
                problems.push(("N6", format!("游离目录：specs/{name}")));
            }
        }
    }

    let rec_dir = root.join("01-项目管理").join("01-编纂规划与报告归档");
    if rec_dir.is_dir() {
        let mut files: Vec<PathBuf> = fs::read_dir(&rec_dir)
            .map(|rd| {
                rd.flatten()
                    .filter(|e| e.file_type().map(|t| t.is_file()).unwrap_or(false))
                    .map(|e| e.path())
                    .filter(|p| p.extension().map(|x| x == "md").unwrap_or(false))
                    .collect()
            })
            .unwrap_or_default();
        files.sort();
        for f in files {
            let name = f
                .file_name()
                .map(|n| n.to_string_lossy().into_owned())
                .unwrap_or_default();
            let Some(c) = rec_re().captures(&name) else {
                continue;
            };
            let n: usize = c.get(1).and_then(|m| m.as_str().parse().ok()).unwrap_or(0);
            if n <= LEGACY_MAX {
                continue;
            }
            if !dirs.iter().any(|d| {
                d.file_name()
                    .map(|x| x.to_string_lossy().starts_with(&format!("{:03}-", n)))
                    .unwrap_or(false)
            }) {
                problems.push(("N7", format!("建议书／任务书无同号 spec：{name}")));
            }
        }
    }
    problems
}

fn run_check(root: &Path) -> u8 {
    let problems = validate(root);
    if problems.is_empty() {
        println!(
            "[PASS] 第四十九件：specs/ 编号 001—{:03} 连续，四件套齐，配对与索引一致",
            spec_dirs(root).len()
        );
        return 0;
    }
    for (code, detail) in &problems {
        println!("[FAIL] {code} {detail}");
    }
    println!("[FAIL] 第四十九件：{} 项问题", problems.len());
    1
}

fn run_list(root: &Path) -> u8 {
    println!("编号  slug  四件套  建议书");
    for d in spec_dirs(root) {
        let name = d
            .file_name()
            .map(|n| n.to_string_lossy().into_owned())
            .unwrap_or_default();
        let n = num_of(&d);
        let four = if FOUR.iter().all(|f| d.join(f).is_file()) {
            "齐"
        } else {
            "缺"
        };
        let fm = frontmatter(&read_text(&d.join("spec.md")));
        let rec = fm
            .get("recommendation")
            .cloned()
            .unwrap_or_else(|| "—".to_string());
        println!("{:03}  {}  {}  {}", n, &name[4..], four, rec);
    }
    0
}

fn write_file(path: &Path, text: &str) -> Result<()> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent)?;
    }
    fs::write(path, text)?;
    Ok(())
}

fn make_pkg(
    root: &Path,
    n: usize,
    slug: &str,
    rec: Option<&str>,
    with_fm: bool,
) -> Result<PathBuf> {
    let d = root.join("specs").join(format!("{:03}-{slug}", n));
    fs::create_dir_all(&d)?;
    let mut fm = String::new();
    if with_fm {
        fm.push_str("---\n");
        fm.push_str(&format!("title: 测试规格 {n:03}\n"));
        fm.push_str("version: 1.0.0\n");
        fm.push_str("status: in-progress\n");
        fm.push_str("owner: ykla\n");
        fm.push_str("created: 2026-11-29\n");
        fm.push_str("updated: 2026-11-29\n");
        if let Some(r) = rec {
            fm.push_str(&format!("recommendation: {r}\n"));
        }
        fm.push_str("---\n");
    }
    write_file(&d.join("spec.md"), &format!("{fm}# spec {n:03}\n"))?;
    write_file(&d.join("plan.md"), &format!("# plan {n:03}\n"))?;
    write_file(
        &d.join("tasks.md"),
        &format!("# tasks {n:03}\n\n- [ ] T001 test\n"),
    )?;
    write_file(
        &d.join("checklist.md"),
        &format!("# checklist {n:03}\n\n- [ ] Check 001 test\n"),
    )?;
    Ok(d)
}

fn make_rec(root: &Path, n: usize, slug: &str) -> Result<PathBuf> {
    let p = root
        .join("01-项目管理/01-编纂规划与报告归档")
        .join(format!("{n:03}-测试建议书-20261129.md"));
    write_file(
        &p,
        &format!("# {n:03} 测试建议书\n\n**配对规格**：`specs/{n:03}-{slug}/`\n"),
    )?;
    Ok(p)
}

fn write_index(root: &Path, nums: &[usize]) -> Result<()> {
    let mut rows = String::from(
        "# specs 索引\n\n| 编号 | slug | 建议书 | 四件套 | 状态 | 备注 |\n| ---- | ---- | ------ | ------ | ---- | ---- |\n",
    );
    for n in nums {
        rows.push_str(&format!(
            "| {n:03} | test | — | 齐 | in-progress | 夹具 |\n"
        ));
    }
    write_file(&root.join("specs/README.md"), &rows)
}

fn positive(tmp: &Path) -> Result<()> {
    for n in 1..=LEGACY_MAX {
        make_pkg(tmp, n, &format!("legacy-{n:02}"), None, false)?;
    }
    make_rec(tmp, 7, "new-seven")?;
    make_pkg(
        tmp,
        7,
        "new-seven",
        Some("01-项目管理/01-编纂规划与报告归档/007-测试建议书-20261129.md"),
        true,
    )?;
    write_index(tmp, &[1, 2, 3, 4, 5, 6, 7])
}

fn codes(root: &Path) -> Vec<&'static str> {
    validate(root).into_iter().map(|(c, _)| c).collect()
}

fn py_sorted_codes(codes: &[&str]) -> String {
    let mut c = codes.to_vec();
    c.sort();
    format!(
        "[{}]",
        c.iter()
            .map(|x| format!("'{x}'"))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

fn temp_dir(tag: &str) -> PathBuf {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    std::env::temp_dir().join(format!("{tag}_{}_{}", std::process::id(), nanos))
}

fn selftest() -> Result<u8> {
    let base = temp_dir("spec_pairing");
    let _ = fs::remove_dir_all(&base);
    fs::create_dir_all(&base)?;
    let mut passed = 0usize;
    let mut total = 0usize;

    // 正向
    total += 1;
    let tmp = base.join("positive");
    fs::create_dir_all(&tmp)?;
    positive(&tmp)?;
    if validate(&tmp).is_empty() {
        passed += 1;
        println!("[PASS] 正向夹具零问题");
    } else {
        println!("[FAIL] 正向夹具仍有问题");
    }

    let mut case = |name: &str, mutate: &dyn Fn(&Path) -> Result<()>, expect: &str| -> Result<()> {
        total += 1;
        let tmp = base.join(format!("case{total}"));
        fs::create_dir_all(&tmp)?;
        positive(&tmp)?;
        mutate(&tmp)?;
        let cs = codes(&tmp);
        if cs.contains(&expect) {
            passed += 1;
            println!("[PASS] {name} 命中 {expect}");
        } else {
            println!("[FAIL] {name} 期望 {expect}，实得 {}", py_sorted_codes(&cs));
        }
        Ok(())
    };

    case(
        "缺 checklist",
        &|r| {
            fs::remove_file(r.join("specs/007-new-seven/checklist.md"))?;
            Ok(())
        },
        "N2",
    )?;
    case(
        "recommendation 他号",
        &|r| {
            let p = r.join("specs/007-new-seven/spec.md");
            let text = read_text(&p).replace(
                "recommendation: 01-项目管理/01-编纂规划与报告归档/007-测试建议书-20261129.md",
                "recommendation: 01-项目管理/01-编纂规划与报告归档/008-测试建议书-20261129.md",
            );
            write_file(&p, &text)
        },
        "N3",
    )?;
    case(
        "建议书未回指",
        &|r| {
            let p = r.join("01-项目管理/01-编纂规划与报告归档/007-测试建议书-20261129.md");
            write_file(&p, "# 007 测试建议书\n")
        },
        "N3",
    )?;
    case(
        "缺 status",
        &|r| {
            let p = r.join("specs/007-new-seven/spec.md");
            let text = read_text(&p).replace("status: in-progress\n", "");
            write_file(&p, &text)
        },
        "N4",
    )?;
    case(
        "目录未入索引",
        &|r| {
            make_rec(r, 8, "new-eight")?;
            make_pkg(
                r,
                8,
                "new-eight",
                Some("01-项目管理/01-编纂规划与报告归档/008-测试建议书-20261129.md"),
                true,
            )?;
            Ok(())
        },
        "N5",
    )?;
    case(
        "索引行无目录",
        &|r| write_index(r, &[1, 2, 3, 4, 5, 6, 7, 9]),
        "N5",
    )?;
    case(
        "编号缺号",
        &|r| {
            fs::rename(r.join("specs/007-new-seven"), r.join("specs/008-new-seven"))?;
            write_index(r, &[1, 2, 3, 4, 5, 6, 8])
        },
        "N1",
    )?;
    case(
        "游离目录",
        &|r| {
            fs::create_dir_all(r.join("specs/notes"))?;
            Ok(())
        },
        "N6",
    )?;
    case(
        "建议书无同号 spec",
        &|r| {
            write_file(
                &r.join("01-项目管理/01-编纂规划与报告归档/008-测试建议书-20261129.md"),
                "# 008 测试建议书\n",
            )
        },
        "N7",
    )?;
    case(
        "任务书无同号 spec",
        &|r| {
            write_file(
                &r.join("01-项目管理/01-编纂规划与报告归档/008-测试任务书-20261129.md"),
                "# 008 测试任务书\n",
            )
        },
        "N7",
    )?;

    let _ = fs::remove_dir_all(&base);
    println!(
        "[{}] selftest {}/{}",
        if passed == total { "PASS" } else { "FAIL" },
        passed,
        total
    );
    Ok(if passed == total { 0 } else { 1 })
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut list = false;
    let mut selftest_flag = false;
    let mut scan_root: Option<String> = None;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--list" => list = true,
            "--selftest" => selftest_flag = true,
            "--check" => {}
            "--root" => {
                i += 1;
                scan_root = Some(argv.get(i).context("--root 缺参数值")?.clone());
            }
            other => bail!("未知参数：{other}"),
        }
        i += 1;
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
    if list {
        return Ok(ExitCode::from(run_list(&base)));
    }
    Ok(ExitCode::from(run_check(&base)))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn frontmatter_scalars() {
        let fm = frontmatter("---\ntitle: \"x\"\nstatus: closed\nnested:\n  a: b\n---\nbody");
        assert_eq!(fm.get("title").unwrap(), "x");
        assert_eq!(fm.get("status").unwrap(), "closed");
        assert!(!fm.contains_key("a"));
    }

    #[test]
    fn num_parse() {
        assert_eq!(num_of(Path::new("specs/007-slug")), 7);
        assert_eq!(num_of(Path::new("specs/012-x")), 12);
    }
}
