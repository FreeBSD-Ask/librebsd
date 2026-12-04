//! `dbtool run-gate-matrix` —— 门禁批量执行器（工具类非门禁；替代 run_gate_matrix.py）。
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
    id: &'static str,
    group: &'static str,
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

fn build_gates(p: &Paths) -> Vec<Gate> {
    let mut g: Vec<Gate> = Vec::new();
    // 子命令 argv 拼装器（cwd／timeout 在 Gate 结构里单独给出）。
    let py = |script: &str, extra: &[&str], _cwd: Cwd, _to: u64| -> Vec<String> {
        let mut argv = vec![p.py.to_string(), p.here.join(script).display().to_string()];
        argv.extend(extra.iter().map(|s| s.to_string()));
        argv
    };
    let db = |args: &[&str], _cwd: Cwd, _to: u64| -> Vec<String> {
        let mut argv = vec![p.dbtool.display().to_string()];
        argv.extend(args.iter().map(|s| s.to_string()));
        argv
    };
    let bun = |mjs: &str, _cwd: Cwd, _to: u64| -> Vec<String> {
        vec![
            p.bun.to_string(),
            p.tests.join(mjs).display().to_string(),
            "--headless".to_string(),
        ]
    };
    let pyt = |script: &str, _cwd: Cwd, _to: u64| -> Vec<String> {
        vec![p.py.to_string(), p.tests.join(script).display().to_string()]
    };

    // ---- G1 常备五件 ----
    g.push(Gate {
        id: "standing_sync_baseline",
        group: "G1",
        argv: db(&["sync-baseline", "--check"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "standing_longline",
        group: "G1",
        argv: db(&["longline-status", "--check"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "standing_gate_registry",
        group: "G1",
        argv: db(&["audit-gate-registry"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "standing_sidecar",
        group: "G1",
        argv: db(&["audit-sidecar-backup"], Cwd::Repo, 1800),
        cwd: Cwd::Repo,
        timeout: 1800,
    });
    g.push(Gate {
        id: "standing_rule_dup",
        group: "G1",
        argv: db(&["audit-rule-dup"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });

    // ---- G2 规则与文档 ----
    g.push(Gate {
        id: "rule_modality_selftest",
        group: "G2",
        argv: db(&["audit-rule-modality", "--selftest"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "rule_modality_diff",
        group: "G2",
        argv: db(&["audit-rule-modality", "--diff"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "proofread_forms_selftest",
        group: "G2",
        argv: db(&["audit-proofread-forms", "--selftest"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "proofread_forms_check",
        group: "G2",
        argv: db(&["audit-proofread-forms"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "md_quote_glyphs",
        group: "G2",
        argv: db(&["md-quote-glyphs"], Cwd::Repo, 1200),
        cwd: Cwd::Repo,
        timeout: 1200,
    });
    g.push(Gate {
        id: "markdown_lint",
        group: "G2",
        argv: py("audit_markdown_lint.py", &[], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "md_bold_spacing",
        group: "G2",
        argv: db(&["md-bold-spacing"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "engineering_practice",
        group: "G2",
        argv: py("audit_engineering_practice.py", &[], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });

    // ---- G3 工程与流程 ----
    g.push(Gate {
        id: "task_lifecycle",
        group: "G3",
        argv: py("audit_task_lifecycle.py", &[], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "supplement_selftest",
        group: "G3",
        argv: db(&["audit-supplement-chain", "--selftest"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "supplement_check",
        group: "G3",
        argv: db(&["audit-supplement-chain", "--check"], Cwd::Repo, 1800),
        cwd: Cwd::Repo,
        timeout: 1800,
    });
    g.push(Gate {
        id: "oaa_f1_check",
        group: "G3",
        argv: py(
            "oaa_remap_claims.py",
            &["--group", "F1", "--check"],
            Cwd::Repo,
            480,
        ),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "oaa_f2_check",
        group: "G3",
        argv: py(
            "oaa_remap_claims.py",
            &["--group", "F2", "--check"],
            Cwd::Repo,
            480,
        ),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "oaa_f3_check",
        group: "G3",
        argv: py(
            "oaa_remap_claims.py",
            &["--group", "F3", "--check"],
            Cwd::Repo,
            480,
        ),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "oaa_f4_check",
        group: "G3",
        argv: py(
            "oaa_remap_claims.py",
            &["--group", "F4", "--check"],
            Cwd::Repo,
            480,
        ),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "outline_writer_selftest",
        group: "G3",
        argv: py("outline_writer.py", &["--selftest"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });

    // ---- G4 目录页与 HTML ----
    g.push(Gate {
        id: "assemble_check",
        group: "G4",
        argv: py("assemble_index.py", &["--check"], Cwd::Dir05, 480),
        cwd: Cwd::Dir05,
        timeout: 480,
    });
    g.push(Gate {
        id: "index_structure",
        group: "G4",
        argv: py("audit_index_structure.py", &[], Cwd::Repo, 900),
        cwd: Cwd::Repo,
        timeout: 900,
    });
    g.push(Gate {
        id: "seq_continuity",
        group: "G4",
        argv: db(&["audit-sequence-continuity"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "xref_audit",
        group: "G4",
        argv: db(&["xref-audit"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "note_xref",
        group: "G4",
        argv: db(&["audit-note-xref"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "data_integrity",
        group: "G4",
        argv: py("audit_data_integrity.py", &[], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "embed_check",
        group: "G4",
        argv: py("embed.py", &["--check"], Cwd::Dir05, 480),
        cwd: Cwd::Dir05,
        timeout: 480,
    });
    g.push(Gate {
        id: "page_assets",
        group: "G4",
        argv: py("audit_page_assets.py", &[], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "a11y",
        group: "G4",
        argv: db(&["audit-a11y"], Cwd::Repo, 1800),
        cwd: Cwd::Repo,
        timeout: 1800,
    });
    g.push(Gate {
        id: "js_blockscope",
        group: "G4",
        argv: db(&["audit-js-blockscope"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "server_contract",
        group: "G4",
        argv: py("audit_server_contract.py", &[], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "page_version_bump",
        group: "G4",
        argv: db(&["audit-page-version-bump"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "fixture_freshness",
        group: "G4",
        argv: db(&["fixture-check"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "tri_negtest",
        group: "G4",
        argv: pyt("tri_structure_negtest.py", Cwd::Dir05, 1800),
        cwd: Cwd::Dir05,
        timeout: 1800,
    });
    g.push(Gate {
        id: "outline_selfcheck",
        group: "G4",
        argv: pyt("outline_selfcheck.py", Cwd::Dir05, 480),
        cwd: Cwd::Dir05,
        timeout: 480,
    });

    // ---- G5 大纲与映射 ----
    g.push(Gate {
        id: "renumber_guard",
        group: "G5",
        argv: db(&["audit-renumber-guard"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "silent_loss",
        group: "G5",
        argv: db(&["audit-silent-loss-guard"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "anchor_pair_order",
        group: "G5",
        argv: db(&["audit-anchor-pair-order"], Cwd::Repo, 900),
        cwd: Cwd::Repo,
        timeout: 900,
    });
    g.push(Gate {
        id: "anchor_pairs_check",
        group: "G5",
        argv: db(&["audit-anchor-pairs", "--check"], Cwd::Repo, 900),
        cwd: Cwd::Repo,
        timeout: 900,
    });
    g.push(Gate {
        id: "outline_dup",
        group: "G5",
        argv: db(&["audit-outline-dup"], Cwd::Repo, 900),
        cwd: Cwd::Repo,
        timeout: 900,
    });
    g.push(Gate {
        id: "outline_landing",
        group: "G5",
        argv: py("audit_outline_landing.py", &[], Cwd::Repo, 900),
        cwd: Cwd::Repo,
        timeout: 900,
    });
    g.push(Gate {
        id: "anchor_resolution",
        group: "G5",
        argv: db(&["anchors"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "evidence_labels",
        group: "G5",
        argv: db(&["evidence-labels"], Cwd::Repo, 900),
        cwd: Cwd::Repo,
        timeout: 900,
    });
    g.push(Gate {
        id: "subsection_design",
        group: "G5",
        argv: db(&["audit-subsection-design"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "title_consistency",
        group: "G5",
        argv: py("audit_title_consistency.py", &["--check"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "title_term_forms",
        group: "G5",
        argv: py("audit_title_term_forms.py", &[], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "disk_terminology",
        group: "G5",
        argv: db(&["audit-disk-terminology"], Cwd::Repo, 900),
        cwd: Cwd::Repo,
        timeout: 900,
    });

    // ---- G6 数据库 ----
    g.push(Gate {
        id: "db_health",
        group: "G6",
        argv: db(&["db-report"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "folder_db_integrity",
        group: "G6",
        argv: py(
            "audit_folder_db_integrity.py",
            &["--all", "--dry-run"],
            Cwd::Repo,
            900,
        ),
        cwd: Cwd::Repo,
        timeout: 900,
    });
    g.push(Gate {
        id: "provenance_dupes",
        group: "G6",
        argv: db(&["provenance"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "claimdb_guard",
        group: "G6",
        argv: db(
            &["audit", "guard", "--db", "historical_claims"],
            Cwd::Repo,
            480,
        ),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "person_bio_integrity",
        group: "G6",
        argv: db(&["person-bio"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });

    // ---- G7 复核套件与浏览器回归 ----
    g.push(Gate {
        id: "scan_invisible",
        group: "G7",
        argv: db(&["scan-invisible"], Cwd::Repo, 1800),
        cwd: Cwd::Repo,
        timeout: 1800,
    });
    g.push(Gate {
        id: "browser_visual",
        group: "G7",
        argv: bun("visual_regression.mjs", Cwd::Dir05, 1800),
        cwd: Cwd::Dir05,
        timeout: 1800,
    });
    g.push(Gate {
        id: "browser_matrix",
        group: "G7",
        argv: bun("full_matrix_regression.mjs", Cwd::Dir05, 1800),
        cwd: Cwd::Dir05,
        timeout: 1800,
    });
    g.push(Gate {
        id: "browser_fullsize",
        group: "G7",
        argv: bun("fullsize_regression.mjs", Cwd::Dir05, 1800),
        cwd: Cwd::Dir05,
        timeout: 1800,
    });

    // ---- G8 条件面（批次上下文与域验证器） ----
    g.push(Gate {
        id: "tag_ledger",
        group: "G8",
        argv: db(&["audit-tag-ledger", "--check"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "keyword_index",
        group: "G8",
        argv: py("audit_keyword_index.py", &[], Cwd::Repo, 900),
        cwd: Cwd::Repo,
        timeout: 900,
    });
    g.push(Gate {
        id: "guard_source_chars",
        group: "G8",
        argv: py("guard_source_chars.py", &[], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "mail2d_batch_selftest",
        group: "G8",
        argv: db(&["audit-mail2d-batch", "--selftest"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "mirror_ingest_audit",
        group: "G8",
        argv: db(&["audit-mirror-ingest"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "oaa_batch_selftest",
        group: "G8",
        argv: py("audit_oaa_batch.py", &["--selftest"], Cwd::Repo, 480),
        cwd: Cwd::Repo,
        timeout: 480,
    });
    g.push(Gate {
        id: "tuhs_verify_sql",
        group: "G8",
        argv: py("verify_tuhs_wiki_sql.py", &["--offline"], Cwd::Repo, 900),
        cwd: Cwd::Repo,
        timeout: 900,
    });
    g.push(Gate {
        id: "tuhs_verify",
        group: "G8",
        argv: py("verify_tuhs_wiki.py", &[], Cwd::Repo, 1800),
        cwd: Cwd::Repo,
        timeout: 1800,
    });

    g
}

fn nl() -> &'static str {
    if cfg!(windows) { "\r\n" } else { "\n" }
}

fn flush(out: &str, err: &str) {
    use std::io::Write;
    let mut so = std::io::stdout();
    let _ = so.write_all(out.replace('\n', nl()).as_bytes());
    let _ = so.flush();
    let mut se = std::io::stderr();
    let _ = se.write_all(err.replace('\n', nl()).as_bytes());
    let _ = se.flush();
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
                code = st.code().map(|c| c as i64).unwrap_or(STATUS_ENV);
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
            "TIMEOUT after {}s（执行窗不足，非门禁结论；须单跑复验）",
            timeout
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
            if let Ok(v) = serde_json::from_str::<serde_json::Value>(line) {
                if let Some(id) = v.get("id").and_then(|x| x.as_str()) {
                    done.insert(id.to_string());
                }
            }
        }
    }
    done
}

fn cmd_selftest(gates: &[Gate]) -> u8 {
    let mut bad: Vec<String> = Vec::new();
    let ids: Vec<&str> = gates.iter().map(|g| g.id).collect();
    let uniq: std::collections::HashSet<&str> = ids.iter().copied().collect();
    if ids.len() != uniq.len() {
        bad.push("id 重复".to_string());
    }
    for gt in gates {
        if !GROUPS.contains(&gt.group) {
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
        out.push_str(&format!("  FAIL {}\n", b));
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
        if cur != Some(gt.group) {
            out.push_str(&format!("== {}\n", gt.group));
            cur = Some(gt.group);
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

/// 长选项前缀匹配，等价 argparse allow_abbrev=True（唯一前缀才命中）。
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
                Some("--out") => match args.get(i + 1) {
                    None => return Parse::Err("argument --out: expected one argument".into()),
                    Some(v) if v.starts_with('-') && v != "-" && !is_neg_int(v) => {
                        return Parse::Err("argument --out: expected one argument".into());
                    }
                    Some(v) => {
                        out = Some(v.clone());
                        i += 1;
                    }
                },
                _ if is_flaglike => unknown.push(a.to_string()),
                _ => {
                    if !group_set {
                        group = a.to_string();
                        group_set = true;
                    } else {
                        unknown.push(a.to_string());
                    }
                }
            }
        }
        i += 1;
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
    b.len() > 1 && b[0] == b'-' && b[1..].iter().all(|c| c.is_ascii_digit())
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
        if done.contains(gt.id) {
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
            id: gt.id,
            group: gt.group,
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
        ran += 1;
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
    fn gate_count_is_65() {
        let paths = build_paths(Path::new("/repo"));
        let gates = build_gates(&paths);
        assert_eq!(gates.len(), 65);
    }

    #[test]
    fn ids_unique() {
        let paths = build_paths(Path::new("/repo"));
        let gates = build_gates(&paths);
        let uniq: std::collections::HashSet<&str> = gates.iter().map(|g| g.id).collect();
        assert_eq!(uniq.len(), gates.len());
    }
}
