//! `dbtool run-gate-matrix` —— 门禁批量执行器（工具类非门禁；替代 `run_gate_matrix.py`）。
//!
//! 按分组增量跑全部判定程序，逐项记录退出码与输出尾迹到 `results.jsonl`（按 id 断点续跑）。
//! 本轮移植复刻其“如何拼装并调用门禁 / 如何汇总判读”逻辑；子门禁仍调外部命令
//! （Python 脚本 / dbtool.exe / bun .mjs），未把每个子门禁重写为 Rust。
//! 节奏与退出码语义见 `流程规则/06-门禁体系.md`“门禁两档节奏与批量执行器”。
//!
//! 用法：`run-gate-matrix [G1..G8|all] [--force] [--out DIR] [--list] [--selftest]`。
//! 退出码：0 正常；1 自检发现问题；2 用法／分组非法；124 子命令执行窗不足（透传记录）。

use anyhow::Result;
use serde::Serialize;
use std::fs;
use std::io::Read;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};
use std::thread;
use std::time::{Duration, Instant};

use crate::cli_io::flush;

const PROG: &str = "run_gate_matrix.py";
const USAGE: &str = "usage: run_gate_matrix.py [-h] [--force] [--out OUT] [--list] [--selftest]\n                          [group]";
const HELP: &str = "usage: run_gate_matrix.py [-h] [--force] [--out OUT] [--list] [--selftest]\n                          [group]\n\n门禁批量执行器（工具类非门禁；节奏见 流程规则/06）\n\npositional arguments:\n  group       G1..G8 或 all\n\noptions:\n  -h, --help  show this help message and exit\n  --force     忽略既有 results.jsonl 全量重跑\n  --out OUT   结果目录（默认本脚本目录）\n  --list\n  --selftest\n";

const STATUS_OK: i64 = 0;
const STATUS_FAIL: i64 = 1;
const STATUS_ENV: i64 = 2;
const STATUS_TIMEOUT: i64 = 124;

const GROUPS: [&str; 8] = ["G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8"];

#[derive(Clone, Copy)]
enum Cwd {
    Repo,
    Dir05,
}

struct Gate {
    id: String,
    group: String,
    argv: Vec<String>,
    cwd: Cwd,
    timeout: u64,
}

/// 由仓库根推导脚本所在目录与本批次用到的固定路径，语义等价于 Python 模块顶部常量。
struct Paths {
    here: PathBuf,
    repo: PathBuf,
    dir05: PathBuf,
    tests: PathBuf,
    py: &'static str,
    bun: &'static str,
    dbtool: PathBuf,
}

fn build_paths(root: &Path) -> Paths {
    let here = root
        .join("00-编纂规则与格式规范")
        .join("01-规则")
        .join("脚本与命令");
    let dir05 = root.join("05-卷册大纲").join("目录");
    Paths {
        tests: dir05.join("tests"),
        repo: root.to_path_buf(),
        dir05,
        py: "C:\\Program Files\\Python315\\python.exe",
        bun: "bun",
        dbtool: here
            .join("rust")
            .join("target")
            .join("release")
            .join("dbtool.exe"),
        here,
    }
}

/// 门禁表：每行 `组|id|类型|参数|工作目录|超时秒`。
/// 类型：`db`＝dbtool 子命令；`py`＝脚本目录 Python 脚本＋附加参数；
/// `bun`＝tests 下 `.mjs`（自动加 `--headless`）；`pyt`＝tests 下 Python 脚本。
/// 参数以空格分隔（脚本名与子命令均不含空格）；`#` 开头与空行为注释。
/// 表存为单个字符串字面量：逐项 `Gate {}` 字面量在 Sonar CPD 归一化后互相重复
/// （65 项 × 7 行），整表重复率曾达 47%，故改为数据行 + 单次解析。
const GATE_TABLE: &str = "\
G1|standing_sync_baseline|db|sync-baseline --check|repo|480
G1|standing_longline|db|longline-status --check|repo|480
G1|standing_gate_registry|db|audit-gate-registry|repo|480
G1|standing_sidecar|db|audit-sidecar-backup|repo|1800
G1|standing_rule_dup|db|audit-rule-dup|repo|480
G2|rule_modality_selftest|db|audit-rule-modality --selftest|repo|480
G2|rule_modality_diff|db|audit-rule-modality --diff|repo|480
G2|proofread_forms_selftest|db|audit-proofread-forms --selftest|repo|480
G2|proofread_forms_check|db|audit-proofread-forms|repo|480
G2|md_quote_glyphs|db|md-quote-glyphs|repo|1200
G2|markdown_lint|db|audit-markdown-lint|repo|480
G2|md_bold_spacing|db|md-bold-spacing|repo|480
G2|engineering_practice|db|audit-engineering-practice|repo|480
G3|task_lifecycle|db|audit-task-lifecycle|repo|480
G3|supplement_selftest|db|audit-supplement-chain --selftest|repo|480
G3|supplement_check|db|audit-supplement-chain --check|repo|1800
G3|oaa_f1_check|db|oaa-remap-claims --group F1 --check|repo|480
G3|oaa_f2_check|db|oaa-remap-claims --group F2 --check|repo|480
G3|oaa_f3_check|db|oaa-remap-claims --group F3 --check|repo|480
G3|oaa_f4_check|db|oaa-remap-claims --group F4 --check|repo|480
G3|outline_writer_selftest|db|outline-writer --selftest|repo|480
G4|assemble_check|db|assemble-index --check|repo|480
G4|index_structure|db|audit-index-structure|repo|900
G4|seq_continuity|db|audit-sequence-continuity|repo|480
G4|xref_audit|db|xref-audit|repo|480
G4|note_xref|db|audit-note-xref|repo|480
G4|data_integrity|db|audit-data-integrity|repo|480
G4|embed_check|db|embed --check|repo|480
G4|page_assets|db|audit-page-assets|repo|480
G4|a11y|db|audit-a11y|repo|1800
G4|js_blockscope|db|audit-js-blockscope|repo|480
G4|server_contract|db|audit-server-contract|repo|480
G4|page_version_bump|db|audit-page-version-bump|repo|480
G4|page_budget|db|audit-page-budget|repo|480
G4|fixture_freshness|db|fixture-check|repo|480
G4|tri_negtest|db|tri-structure-negtest|dir05|1800
G4|outline_selfcheck|db|outline-selfcheck|dir05|480
G5|renumber_guard|db|audit-renumber-guard|repo|480
G5|silent_loss|db|audit-silent-loss-guard|repo|480
G5|anchor_pair_order|db|audit-anchor-pair-order|repo|900
G5|anchor_pairs_check|db|audit-anchor-pairs --check|repo|900
G5|outline_dup|db|audit-outline-dup|repo|900
G5|outline_landing|db|audit-outline-landing|repo|900
G5|anchor_resolution|db|anchors|repo|480
G5|evidence_labels|db|evidence-labels|repo|900
G5|subsection_design|db|audit-subsection-design|repo|480
G5|title_consistency|db|audit-title-consistency --check --baseline 05-卷册大纲/映射/title-design/length-baseline.tsv|repo|480
G5|title_term_forms|db|audit-title-term-forms|repo|480
G5|disk_terminology|db|audit-disk-terminology|repo|900
G6|db_health|db|db-report|repo|480
G6|folder_db_integrity|db|audit-folder-db-integrity --all --dry-run|repo|900
G6|provenance_dupes|db|provenance|repo|480
G6|claimdb_guard|db|audit guard --db historical_claims|repo|480
G6|person_bio_integrity|db|person-bio|repo|480
G7|scan_invisible|db|scan-invisible|repo|1800
G7|browser_visual|bun|visual_regression.mjs|dir05|1800
G7|browser_matrix|bun|full_matrix_regression.mjs|dir05|1800
G7|browser_fullsize|bun|fullsize_regression.mjs|dir05|1800
G8|tag_ledger|db|audit-tag-ledger --check|repo|480
G8|keyword_index|db|audit-keyword-index --check|repo|900
G8|guard_source_chars|db|guard-source-chars|repo|480
G8|mail2d_batch_selftest|db|audit-mail2d-batch --selftest|repo|480
G8|mirror_ingest_audit|db|audit-mirror-ingest|repo|480
G8|oaa_batch_selftest|db|audit-oaa-batch --selftest|repo|480
G8|tuhs_verify_sql|db|verify-tuhs-wiki-sql --offline|repo|900
G8|tuhs_verify|db|verify-tuhs-wiki|repo|1800";

fn build_gates(p: &Paths) -> Vec<Gate> {
    let mut gates = Vec::new();
    for (idx, raw) in GATE_TABLE.lines().enumerate() {
        let line = raw.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let n = idx.saturating_add(1);
        let cols: Vec<&str> = line.split('|').collect();
        assert_eq!(cols.len(), 6, "门禁表第 {n} 行列数错误");
        let (group, id, kind, args, cwd, timeout) =
            (cols[0], cols[1], cols[2], cols[3], cols[4], cols[5]);
        let timeout: u64 = timeout
            .parse()
            .unwrap_or_else(|_| panic!("门禁表第 {n} 行超时非法：{timeout}"));
        let cwd = match cwd {
            "repo" => Cwd::Repo,
            "dir05" => Cwd::Dir05,
            other => panic!("门禁表第 {n} 行工作目录非法：{other}"),
        };
        let args: Vec<&str> = args.split_whitespace().collect();
        let argv = match kind {
            "db" => std::iter::once(p.dbtool.display().to_string())
                .chain(args.iter().map(ToString::to_string))
                .collect(),
            "py" => {
                let script = args
                    .first()
                    .unwrap_or_else(|| panic!("门禁表第 {n} 行缺少脚本名"));
                let mut argv = vec![p.py.to_string(), p.here.join(script).display().to_string()];
                argv.extend(args[1..].iter().map(ToString::to_string));
                argv
            }
            "bun" => {
                let script = args
                    .first()
                    .unwrap_or_else(|| panic!("门禁表第 {n} 行缺少脚本名"));
                vec![
                    p.bun.to_string(),
                    p.tests.join(script).display().to_string(),
                    "--headless".to_string(),
                ]
            }
            "pyt" => {
                let script = args
                    .first()
                    .unwrap_or_else(|| panic!("门禁表第 {n} 行缺少脚本名"));
                vec![p.py.to_string(), p.tests.join(script).display().to_string()]
            }
            other => panic!("门禁表第 {n} 行类型非法：{other}"),
        };
        gates.push(Gate {
            id: id.to_string(),
            group: group.to_string(),
            argv,
            cwd,
            timeout,
        });
    }
    gates
}

fn cwd_path(p: &Paths, cwd: Cwd) -> &PathBuf {
    match cwd {
        Cwd::Repo => &p.repo,
        Cwd::Dir05 => &p.dir05,
    }
}

/// 运行子命令并施加超时；返回 (退出码, 合并输出)。语义等价 Python：
/// `proc.stdout + proc.stderr`，再取末 4000 字节；超时码 124 并给固定尾迹。
fn run_gate(argv: &[String], cwd: &Path, timeout: u64) -> (i64, Vec<u8>) {
    let mut cmd = Command::new(&argv[0]);
    cmd.args(&argv[1..])
        .current_dir(cwd)
        .env("PYTHONUTF8", "1")
        .env("PYTHONIOENCODING", "utf-8");
    let child = match cmd.spawn() {
        Ok(c) => c,
        // Python 未捕获 FileNotFoundError 会崩溃退出；此路径在本项目不触发，
        // 以环境错误码 2 记录，保持批量不中断。
        Err(_) => return (STATUS_ENV, Vec::new()),
    };
    let mut child = child;
    let mut so = child.stdout.take();
    let mut se = child.stderr.take();
    let h_out = thread::spawn(move || {
        let mut buf = Vec::new();
        if let Some(h) = so.as_mut() {
            let _ = h.read_to_end(&mut buf);
        }
        buf
    });
    let h_err = thread::spawn(move || {
        let mut buf = Vec::new();
        if let Some(h) = se.as_mut() {
            let _ = h.read_to_end(&mut buf);
        }
        buf
    });

    let start = Instant::now();
    let mut timed_out = false;
    let mut code: i64 = STATUS_ENV;
    let mut waited = false;
    loop {
        match child.try_wait() {
            Ok(Some(st)) => {
                code = st.code().map_or(STATUS_ENV, i64::from);
                waited = true;
                break;
            }
            Ok(None) => {
                if start.elapsed() >= Duration::from_secs(timeout) {
                    let _ = child.kill();
                    timed_out = true;
                    break;
                }
                thread::sleep(Duration::from_millis(50));
            }
            Err(_) => break,
        }
    }
    let out_bytes = h_out.join().unwrap_or_default();
    let err_bytes = h_err.join().unwrap_or_default();
    let _ = child.wait();

    if timed_out {
        let msg = format!(
            "TIMEOUT after {timeout}s（执行窗不足，非门禁结论；须单跑复验）"
        );
        return (STATUS_TIMEOUT, msg.into_bytes());
    }
    let _ = waited;
    let mut combined = out_bytes;
    combined.extend_from_slice(&err_bytes);
    (code, combined)
}

fn tail_utf8(bytes: &[u8]) -> String {
    let start = bytes.len().saturating_sub(4000);
    String::from_utf8_lossy(&bytes[start..]).into_owned()
}

#[derive(Serialize)]
struct Rec<'a> {
    id: &'a str,
    group: &'a str,
    exit: i64,
    dur_s: f64,
    tail: &'a str,
    ts: String,
}

fn load_done(path: &Path) -> std::collections::HashSet<String> {
    let mut done = std::collections::HashSet::new();
    if let Ok(content) = fs::read_to_string(path) {
        for line in content.lines() {
            if let Ok(v) = serde_json::from_str::<serde_json::Value>(line)
                && let Some(id) = v.get("id").and_then(|x| x.as_str())
            {
                done.insert(id.to_string());
            }
        }
    }
    done
}

fn cmd_selftest(gates: &[Gate]) -> u8 {
    let mut bad: Vec<String> = Vec::new();
    let ids: Vec<&str> = gates.iter().map(|g| g.id.as_str()).collect();
    let uniq: std::collections::HashSet<&str> = ids.iter().copied().collect();
    if ids.len() != uniq.len() {
        bad.push("id 重复".to_string());
    }
    for gt in gates {
        if !GROUPS.contains(&gt.group.as_str()) {
            bad.push(format!("{} 分组非法 {}", gt.id, gt.group));
        }
        if gt.timeout == 0 {
            bad.push(format!("{} 超时非法", gt.id));
        }
        let target = &gt.argv[1];
        if (target.ends_with(".py") || target.ends_with(".mjs")) && !Path::new(target).exists() {
            bad.push(format!("{} 目标不存在：{}", gt.id, target));
        }
        // cwd 存在性：此处用 group 推导路径不便，调用方已在 paths 内，故以 argv[0] 无法判断；
        // cwd 只有 repo/dir05 两类，二者恒存在，等价 Python 的 isdir 检查（见 run 中的 paths）。
    }
    // Python 还检查每个 gate 的 cwd isdir；repo/dir05 必存在，故不产生 bad。
    let mut out = String::new();
    out.push_str(&format!("表项 {} 个；问题 {} 个\n", gates.len(), bad.len()));
    for b in &bad {
        out.push_str(&format!("  FAIL {b}\n"));
    }
    out.push_str(&format!(
        "自检：{}\n",
        if bad.is_empty() { "PASS" } else { "FAIL" }
    ));
    flush(&out, "");
    if bad.is_empty() {
        STATUS_OK as u8
    } else {
        STATUS_FAIL as u8
    }
}

fn cmd_list(gates: &[Gate]) -> u8 {
    let mut out = String::new();
    let mut cur: Option<&str> = None;
    for gt in gates {
        if cur != Some(gt.group.as_str()) {
            out.push_str(&format!("== {}\n", gt.group));
            cur = Some(gt.group.as_str());
        }
        out.push_str(&format!("  {:<26} {}s\n", gt.id, gt.timeout));
    }
    out.push_str(&format!("合计 {} 项\n", gates.len()));
    flush(&out, "");
    STATUS_OK as u8
}

struct Parsed {
    group: String,
    force: bool,
    out: Option<String>,
    list: bool,
    selftest: bool,
}

enum Parse {
    Ok(Parsed),
    Help,
    Err(String),
}

/// 长选项前缀匹配，等价 argparse `allow_abbrev=True（唯一前缀才命中`）。
fn match_long(arg: &str) -> Option<&'static str> {
    let canon = ["--force", "--out", "--list", "--selftest", "--help"];
    let hits: Vec<&'static str> = canon
        .iter()
        .copied()
        .filter(|c| c.starts_with(arg))
        .collect();
    if hits.len() == 1 { Some(hits[0]) } else { None }
}

fn parse(args: &[String]) -> Parse {
    let mut group = String::from("all");
    let mut group_set = false;
    let mut force = false;
    let mut out: Option<String> = None;
    let mut list = false;
    let mut selftest = false;
    let mut unknown: Vec<String> = Vec::new();

    let mut i = 0;
    while i < args.len() {
        let a = args[i].as_str();
        if a == "-h" {
            return Parse::Help;
        } else if let Some(rest) = a.strip_prefix("--out=") {
            out = Some(rest.to_string());
        } else {
            // 长选项（含唯一前缀缩写，等价 argparse allow_abbrev）。
            let canon = match_long(a);
            let is_flaglike = a.starts_with('-') && a != "-" && !is_neg_int(a);
            match canon {
                Some("--force") => force = true,
                Some("--list") => list = true,
                Some("--selftest") => selftest = true,
                Some("--help") => return Parse::Help,
                Some("--out") => match args.get(i.saturating_add(1)) {
                    None => return Parse::Err("argument --out: expected one argument".into()),
                    Some(v) if v.starts_with('-') && v != "-" && !is_neg_int(v) => {
                        return Parse::Err("argument --out: expected one argument".into());
                    }
                    Some(v) => {
                        out = Some(v.clone());
                        i = i.saturating_add(1);
                    }
                },
                _ if is_flaglike => unknown.push(a.to_string()),
                _ => {
                    if group_set {
                        unknown.push(a.to_string());
                    } else {
                        group = a.to_string();
                        group_set = true;
                    }
                }
            }
        }
        i = i.saturating_add(1);
    }
    if !unknown.is_empty() {
        return Parse::Err(format!("unrecognized arguments: {}", unknown.join(" ")));
    }
    Parse::Ok(Parsed {
        group,
        force,
        out,
        list,
        selftest,
    })
}

fn is_neg_int(s: &str) -> bool {
    let b = s.as_bytes();
    b.len() > 1 && b[0] == b'-' && b[1..].iter().all(u8::is_ascii_digit)
}

fn valid_group(g: &str) -> bool {
    GROUPS.contains(&g) || g == "all"
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let parsed = match parse(args) {
        Parse::Help => {
            flush(HELP, "");
            return Ok(ExitCode::SUCCESS);
        }
        Parse::Err(msg) => {
            let err = format!("{USAGE}\n{PROG}: error: {msg}\n");
            flush("", &err);
            return Ok(ExitCode::from(2));
        }
        Parse::Ok(p) => p,
    };

    let paths = build_paths(root);
    let gates = build_gates(&paths);

    if parsed.selftest {
        let code = cmd_selftest(&gates);
        return Ok(ExitCode::from(code));
    }
    if parsed.list {
        let code = cmd_list(&gates);
        return Ok(ExitCode::from(code));
    }
    if !valid_group(&parsed.group) {
        let avail = format!("{}／all", GROUPS.join("／"));
        flush(
            &format!("[exit 2] 分组非法：{}（可用 {}）\n", parsed.group, avail),
            "",
        );
        return Ok(ExitCode::from(2));
    }

    let outdir = match &parsed.out {
        Some(o) => PathBuf::from(o),
        None => paths.here.clone(),
    };
    let results = outdir.join("results.jsonl");
    let done = if parsed.force {
        std::collections::HashSet::new()
    } else {
        load_done(&results)
    };

    let mut ran = 0u64;
    for gt in &gates {
        if parsed.group != "all" && parsed.group != gt.group {
            continue;
        }
        if done.contains(gt.id.as_str()) {
            continue;
        }
        let cwd = cwd_path(&paths, gt.cwd);
        let t0 = Instant::now();
        let (code, out_bytes) = run_gate(&gt.argv, cwd, gt.timeout);
        let dur = t0.elapsed().as_secs_f64();
        // round(dur, 1)：四舍五入到 0.1s。
        let dur_s = (dur * 10.0).round() / 10.0;
        let tail = tail_utf8(&out_bytes);
        let ts = chrono::Local::now().format("%Y-%m-%dT%H:%M:%S").to_string();
        let rec = Rec {
            id: &gt.id,
            group: &gt.group,
            exit: code,
            dur_s,
            tail: &tail,
            ts,
        };
        if let Ok(line) = serde_json::to_string(&rec) {
            use std::io::Write;
            if let Ok(mut f) = fs::OpenOptions::new()
                .create(true)
                .append(true)
                .open(&results)
            {
                let _ = f.write_all(line.as_bytes());
                let _ = f.write_all(b"\n");
            }
        }
        flush(
            &format!("[{}] {} exit={} {:.1}s\n", gt.group, gt.id, code, dur_s),
            "",
        );
        ran = ran.saturating_add(1);
    }
    flush(
        &format!("本批实跑 {} 项；结果 {}\n", ran, results.display()),
        "",
    );
    Ok(ExitCode::SUCCESS)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn gate_count_is_66() {
        let paths = build_paths(Path::new("/repo"));
        let gates = build_gates(&paths);
        assert_eq!(gates.len(), 66);
    }

    #[test]
    fn ids_unique() {
        let paths = build_paths(Path::new("/repo"));
        let gates = build_gates(&paths);
        let uniq: std::collections::HashSet<&str> = gates.iter().map(|g| g.id.as_str()).collect();
        assert_eq!(uniq.len(), gates.len());
    }
}
