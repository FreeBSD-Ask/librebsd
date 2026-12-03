//! `dbtool fixture-check` —— 第十三件门禁：测试夹具新鲜度（替代 audit_fixture_freshness.py）。
//!
//! 判据（默认面，与 Python 版逐项一致）：
//!   - 口径族：夹具中 `N 卷 N 章 N 节` 三元组须唯一且等于内容源派生值；
//!   - 溯源注族：夹具中 `注 N`／`注计数N`／`notes: N` 须等于内容源 `@@` 定界数；
//!   - 豁免防腐烂：豁免文件须存在且仍含非现行三元组（当前零豁免，机制保留）；
//!   - 判据覆盖：非豁免夹具中口径／注各至少命中一处（否则判据空转）。
//!
//! 真值源＝`05-卷册大纲/目录/data/outline.txt`；夹具＝`05-卷册大纲/目录/tests/*.mjs`。
//! H 线（`--h-line`，Task 8.2 mail2d 三判据）随 Task 8.2 归档（2026-12-02 由 008 取代，
//! `script/_db_row_mining/` 已不存在），不再移植；如需复启按归档件重建。

use anyhow::{Result, bail};
use regex::Regex;
use std::collections::BTreeSet;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

const TESTS_REL: &str = "05-卷册大纲/目录/tests";
const OUTLINE_REL: &str = "05-卷册大纲/目录/data/outline.txt";

struct Args {
    tests: PathBuf,
    outline: PathBuf,
    selftest: bool,
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let args = parse(root, argv)?;
    if args.selftest {
        return selftest();
    }
    for (p, what) in [(&args.tests, "夹具目录"), (&args.outline, "内容源")] {
        if !p.exists() {
            eprintln!("依赖缺失：{} 不存在（{}）", p.display(), what);
            return Ok(ExitCode::from(2));
        }
    }
    let truth = derive_truth(&args.outline)?;
    let (triples, notes) = scan_fixtures(&args.tests)?;
    let rows = evaluate(&truth, &triples, &notes);
    let fails = report(&rows, &args.tests);
    Ok(ExitCode::from(if fails > 0 { 1 } else { 0 }))
}

fn parse(root: &Path, argv: &[String]) -> Result<Args> {
    let mut tests = root.join(TESTS_REL);
    let mut outline = root.join(OUTLINE_REL);
    let mut selftest = false;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--tests-dir" => {
                i += 1;
                tests = PathBuf::from(
                    argv.get(i)
                        .ok_or_else(|| anyhow::anyhow!("--tests-dir 缺参数"))?,
                );
            }
            "--outline" => {
                i += 1;
                outline = PathBuf::from(
                    argv.get(i)
                        .ok_or_else(|| anyhow::anyhow!("--outline 缺参数"))?,
                );
            }
            "--selftest" => selftest = true,
            other => bail!("未知参数：{other}"),
        }
        i += 1;
    }
    Ok(Args {
        tests,
        outline,
        selftest,
    })
}

#[derive(Default, Clone, Copy)]
struct Truth {
    vol: usize,
    ch: usize,
    sec: usize,
    src: usize,
}

fn derive_truth(outline: &Path) -> Result<Truth> {
    let text = fs::read_to_string(outline)?;
    let mut t = Truth::default();
    for raw in text.split('\n') {
        let line = raw.trim_end();
        if line.trim().is_empty() {
            continue;
        }
        if line.starts_with("# ") {
            t.vol += 1;
        } else if line.starts_with("## ") {
            t.ch += 1;
        } else if line.starts_with("- ") {
            t.sec += 1;
            if line.contains("@@") {
                t.src += 1;
            }
        }
    }
    Ok(t)
}

struct TripleHit {
    file: String,
    line: usize,
    text: String,
    value: (usize, usize, usize),
}

struct NoteHit {
    file: String,
    line: usize,
    text: String,
    value: usize,
}

fn scan_fixtures(tests: &Path) -> Result<(Vec<TripleHit>, Vec<NoteHit>)> {
    let mut triples = Vec::new();
    let mut notes = Vec::new();
    let triple_re = Regex::new(r"(\d+)\s*卷\s*(\d+)\s*章\s*(\d+)\s*节")?;
    let note_re = Regex::new(r"注(?:计数)?\s*(\d+)")?;
    let notes_const_re = Regex::new(r"\bnotes\s*[:=]\s*(\d+)")?;
    let mut files: Vec<PathBuf> = fs::read_dir(tests)?
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.extension().and_then(|s| s.to_str()) == Some("mjs"))
        .collect();
    files.sort();
    for f in files {
        let name = f
            .file_name()
            .and_then(|s| s.to_str())
            .unwrap_or("")
            .to_string();
        let text = fs::read_to_string(&f)?;
        for (i, line) in text.split('\n').enumerate() {
            for m in triple_re.captures_iter(line) {
                let g: Vec<usize> = (1..=3)
                    .map(|k| {
                        m.get(k)
                            .and_then(|x| x.as_str().parse::<usize>().ok())
                            .unwrap_or(0)
                    })
                    .collect();
                triples.push(TripleHit {
                    file: name.clone(),
                    line: i + 1,
                    text: m.get(0).map(|x| x.as_str().to_string()).unwrap_or_default(),
                    value: (g[0], g[1], g[2]),
                });
            }
            for m in note_re.captures_iter(line) {
                let v = m
                    .get(1)
                    .and_then(|x| x.as_str().parse::<usize>().ok())
                    .unwrap_or(0);
                notes.push(NoteHit {
                    file: name.clone(),
                    line: i + 1,
                    text: m.get(0).map(|x| x.as_str().to_string()).unwrap_or_default(),
                    value: v,
                });
            }
            for m in notes_const_re.captures_iter(line) {
                let v = m
                    .get(1)
                    .and_then(|x| x.as_str().parse::<usize>().ok())
                    .unwrap_or(0);
                notes.push(NoteHit {
                    file: name.clone(),
                    line: i + 1,
                    text: m.get(0).map(|x| x.as_str().to_string()).unwrap_or_default(),
                    value: v,
                });
            }
        }
    }
    Ok((triples, notes))
}

struct Row {
    name: &'static str,
    desc: &'static str,
    ok: bool,
    detail: String,
}

fn evaluate(truth: &Truth, triples: &[TripleHit], notes: &[NoteHit]) -> Vec<Row> {
    let want = (truth.vol, truth.ch, truth.sec);
    let mut rows = Vec::new();

    let bad: Vec<&TripleHit> = triples.iter().filter(|t| t.value != want).collect();
    let stale: BTreeSet<&str> = bad.iter().map(|t| t.text.as_str()).collect();
    let detail = if bad.is_empty() {
        format!(
            "内容源 = {} 卷 {} 章 {} 节；非豁免命中 {} 处",
            want.0,
            want.1,
            want.2,
            triples.len()
        )
    } else {
        format!(
            "内容源 = {} 卷 {} 章 {} 节；非豁免命中 {} 处；陈旧值 {}（{}）",
            want.0,
            want.1,
            want.2,
            triples.len(),
            stale.into_iter().collect::<Vec<_>>().join(", "),
            bad.iter()
                .map(|b| format!("{}:{}", b.file, b.line))
                .collect::<Vec<_>>()
                .join(", ")
        )
    };
    rows.push(Row {
        name: "口径族",
        desc: "夹具中 N 卷 N 章 N 节 须唯一且 = 内容源派生值",
        ok: bad.is_empty(),
        detail,
    });

    let want_n = truth.src;
    let bad_n: Vec<&NoteHit> = notes.iter().filter(|n| n.value != want_n).collect();
    let detail = if bad_n.is_empty() {
        format!("内容源 = 注 {}；非豁免命中 {} 处", want_n, notes.len())
    } else {
        let stale: BTreeSet<&str> = bad_n.iter().map(|n| n.text.as_str()).collect();
        format!(
            "内容源 = 注 {}；非豁免命中 {} 处；陈旧值 {}（{}）",
            want_n,
            notes.len(),
            stale.into_iter().collect::<Vec<_>>().join(", "),
            bad_n
                .iter()
                .map(|n| format!("{}:{}", n.file, n.line))
                .collect::<Vec<_>>()
                .join(", ")
        )
    };
    rows.push(Row {
        name: "溯源注族",
        desc: "夹具中 注 N 须 = 内容源 @@ 定界数",
        ok: bad_n.is_empty(),
        detail,
    });

    // 豁免表当前为空（_regr_on_backup.mjs 已于 2026-10-29 淘汰）；机制保留。
    rows.push(Row {
        name: "豁免防腐烂",
        desc: "每条豁免须仍存在且仍含非现行三元组（否则删除该豁免）",
        ok: true,
        detail: "豁免 0 条".to_string(),
    });

    let coverage = !triples.is_empty() && !notes.is_empty();
    rows.push(Row {
        name: "判据覆盖",
        desc: "非豁免夹具中至少各命中一处（否则判据空转）",
        ok: coverage,
        detail: format!("口径命中 {} 处、注命中 {} 处", triples.len(), notes.len()),
    });

    rows
}

fn report(rows: &[Row], tests: &Path) -> usize {
    println!("{}", "=".repeat(72));
    println!("测试夹具新鲜度门禁（第十三件）：{}", tests.display());
    println!("{}", "=".repeat(72));
    let mut fails = 0;
    for r in rows {
        println!(
            "  [{}] {:<8} {}",
            if r.ok { "PASS" } else { "FAIL" },
            r.name,
            r.desc
        );
        println!("           {}", r.detail);
        if !r.ok {
            fails += 1;
        }
    }
    println!("{}", "-".repeat(72));
    println!("  合计 {} 项，FAIL {} 项", rows.len(), fails);
    fails
}

fn selftest() -> Result<ExitCode> {
    let dir = std::env::temp_dir().join(format!("fixfresh_selftest_{}", std::process::id()));
    let _ = fs::remove_dir_all(&dir);
    fs::create_dir_all(&dir)?;
    let truth = Truth {
        vol: 75,
        ch: 539,
        sec: 3918,
        src: 1797,
    };
    // 新鲜件：应 PASS
    let fresh = dir.join("fresh.mjs");
    fs::write(&fresh, "x = `75 卷 539 章 3918 节`; y = `注 1797`;\n")?;
    let (t, n) = scan_fixtures(&dir)?;
    let rows = evaluate(&truth, &t, &n);
    let fails = rows.iter().filter(|r| !r.ok).count();
    if fails != 0 {
        bail!("selftest 新鲜件应 PASS，实得 {} FAIL", fails);
    }
    // 陈旧件：应 FAIL
    fs::write(&fresh, "x = `74 卷 539 章 3918 节`; y = `注 1796`;\n")?;
    let (t, n) = scan_fixtures(&dir)?;
    let rows = evaluate(&truth, &t, &n);
    if rows.iter().all(|r| r.ok) {
        bail!("selftest 陈旧件应 FAIL，实得全 PASS");
    }
    let _ = fs::remove_dir_all(&dir);
    println!("[selftest] 新鲜件 PASS／陈旧件 FAIL 均符合预期");
    Ok(ExitCode::SUCCESS)
}
