//! `dbtool audit-tag-ledger` —— 第四十六件：里程碑标签台账门禁（G-01）
//! （替代 `audit_tag_ledger.py`）。
//!
//! 对象：仓库 annotated tag 集合 ↔ `01-项目管理/02-工程决策与技术债/里程碑标签台账.tsv`
//! （唯一台账）。判据：
//!
//! - T1 台账覆盖双向相等——git tag 集合 == 台账 tag 列（缺行／多行均 FAIL）；
//! - T2 台账 target_sha 在仓库中可解析（`git cat-file -e <sha>^{commit}`）；
//! - T3 台账 target_sha == 该 tag **当前**指向的提交（检测 tag 被移动／force 改写）；
//! - T4 新增 lightweight：tag 提交日期 ≥ CUTOFF 且对象类型非 tag → FAIL；存量 → WARN；
//! - T5 命名形态 `<项目>-<状态>-<YYYYMMDD>`；存量旧代命名 → WARN（不回改历史）。
//!
//! 用法：`--check`（默认动作）／`--dump`（只增不改）／`--list`（摘要）／`--selftest`。
//! 退出码：0 无 FAIL／1 有 FAIL／2 致命（git 不可用、台账缺失、参数互斥）。

use anyhow::Result;
use regex::Regex;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};
use std::sync::OnceLock;

const CUTOFF: &str = "2026-11-17";
const HEADER: &str = "tag\tobject_type\ttarget_sha\tcommit_date\tsubject\n";

fn name_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^[a-z0-9][a-z0-9-]*-[a-z0-9-]*-\d{8}$").expect("NAME_RE"))
}

#[derive(Clone, Debug)]
struct TagInfo {
    object_type: String,
    target: String,
    date: String,
    subject: String,
}

/// 台账：键集合 + 首次出现顺序（`--list` 的对象类型计数按 Python dict 插入序）。
#[derive(Default)]
struct LedgerFile {
    map: BTreeMap<String, TagInfo>,
    order: Vec<String>,
}

impl LedgerFile {
    fn insert(&mut self, key: String, info: TagInfo) {
        if !self.map.contains_key(&key) {
            self.order.push(key.clone());
        }
        self.map.insert(key, info);
    }
}

/// Python `repr(str)`：含 `'` 且不含 `"` 时改用双引号。
fn py_str_repr(s: &str) -> String {
    let quote = if s.contains('\'') && !s.contains('"') {
        '"'
    } else {
        '\''
    };
    let mut out = String::with_capacity(s.len() + 2);
    out.push(quote);
    for c in s.chars() {
        match c {
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\'' if quote == '\'' => out.push_str("\\'"),
            '"' if quote == '"' => out.push_str("\\\""),
            c if (c as u32) < 0x20 || c as u32 == 0x7f => {
                out.push_str(&format!("\\x{:02x}", c as u32));
            }
            c => out.push(c),
        }
    }
    out.push(quote);
    out
}

fn py_list(items: &[String]) -> String {
    let parts: Vec<String> = items.iter().map(|s| py_str_repr(s)).collect();
    format!("[{}]", parts.join(", "))
}

fn ledger_path(root: &Path) -> PathBuf {
    root.join("01-项目管理")
        .join("02-工程决策与技术债")
        .join("里程碑标签台账.tsv")
}

fn git_out(args: &[&str], cwd: &Path) -> Option<String> {
    let out = Command::new(exe_resolve::resolve("git"))
        .args(args)
        .current_dir(cwd)
        .output()
        .ok()?;
    if !out.status.success() {
        return None;
    }
    Some(String::from_utf8_lossy(&out.stdout).into_owned())
}

fn collect_tags(root: &Path) -> Option<BTreeMap<String, TagInfo>> {
    let fmt = "--format=%(refname:short)\t%(objecttype)\t%(*objectname)\t%(objectname)";
    let stdout = git_out(&["for-each-ref", "refs/tags", fmt], root)?;
    let mut map = BTreeMap::new();
    for raw in stdout.split('\n') {
        let line = raw.strip_suffix('\r').unwrap_or(raw);
        if line.trim().is_empty() {
            continue;
        }
        let parts: Vec<&str> = line.split('\t').collect();
        let name = parts.first().copied().unwrap_or("");
        let otype = parts.get(1).copied().unwrap_or("");
        let peeled = parts.get(2).copied().unwrap_or("");
        let obj = parts.get(3).copied().unwrap_or("");
        let target = if peeled.is_empty() { obj } else { peeled };
        let (date, subject) = match git_out(&["log", "-1", "--format=%cs\t%s", target], root) {
            Some(s) => {
                let body = s.trim_end_matches('\n');
                let mut it = body.splitn(2, '\t');
                let d = it.next().unwrap_or("").to_string();
                let subj = it.next().unwrap_or("").to_string();
                (d, subj)
            }
            None => (String::new(), String::new()),
        };
        map.insert(
            name.to_string(),
            TagInfo {
                object_type: otype.to_string(),
                target: target.to_string(),
                date,
                subject,
            },
        );
    }
    Some(map)
}

fn read_ledger(path: &Path) -> Option<LedgerFile> {
    let text = fs::read_to_string(path).ok()?;
    let mut lf = LedgerFile::default();
    for raw in text.split('\n') {
        let line = raw.strip_suffix('\r').unwrap_or(raw);
        if line.trim().is_empty() || line.starts_with("tag\t") {
            continue;
        }
        let parts: Vec<&str> = line.split('\t').collect();
        if parts.len() < 3 {
            continue;
        }
        let info = TagInfo {
            object_type: parts[1].to_string(),
            target: parts[2].to_string(),
            date: parts.get(3).map(|s| s.to_string()).unwrap_or_default(),
            subject: parts.get(4).map(|s| s.to_string()).unwrap_or_default(),
        };
        lf.insert(parts[0].to_string(), info);
    }
    Some(lf)
}

fn cmd_dump(root: &Path, ledger: &Path) -> u8 {
    let Some(tags) = collect_tags(root) else {
        println!("[exit 2] git 不可用");
        return 2;
    };
    let rows = read_ledger(ledger).unwrap_or_default();
    let added: Vec<&String> = tags.keys().filter(|k| !rows.map.contains_key(*k)).collect();
    if let Some(p) = ledger.parent() {
        let _ = fs::create_dir_all(p);
    }
    if !ledger.exists() {
        let _ = fs::write(ledger, HEADER);
    }
    let mut appended = String::new();
    for t in &added {
        let d = &tags[*t];
        appended.push_str(&format!(
            "{}\t{}\t{}\t{}\t{}\n",
            t, d.object_type, d.target, d.date, d.subject
        ));
    }
    let write_res = fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open(ledger)
        .and_then(|mut f| std::io::Write::write_all(&mut f, appended.as_bytes()));
    if let Err(e) = write_res {
        println!("[exit 2] 台账写入失败：{}", e);
        return 2;
    }
    println!(
        "台账：新增 {} 行，共 {} 行（只增不改；sha 变更请人工核对，勿静默覆盖）",
        added.len(),
        rows.map.len() + added.len()
    );
    0
}

fn cmd_list(ledger: &Path) -> u8 {
    let Some(rows) = read_ledger(ledger) else {
        println!("台账缺失：{}", ledger.display());
        return 2;
    };
    let mut by_type: Vec<(String, usize)> = Vec::new();
    for key in &rows.order {
        let t = &rows.map[key].object_type;
        match by_type.iter_mut().find(|(n, _)| n == t) {
            Some(e) => e.1 += 1,
            None => by_type.push((t.clone(), 1)),
        }
    }
    let repr = if by_type.is_empty() {
        "{}".to_string()
    } else {
        let parts: Vec<String> = by_type
            .iter()
            .map(|(k, v)| format!("{}: {}", py_str_repr(k), v))
            .collect();
        format!("{{{}}}", parts.join(", "))
    };
    println!("台账行数 {}｜对象类型 {}", rows.map.len(), repr);
    for t in rows.map.keys().take(10) {
        let d = &rows.map[t];
        println!(
            "  {:<40} {} {}",
            t,
            d.object_type,
            &d.target[..10.min(d.target.len())]
        );
    }
    0
}

fn run_checks(
    root: &Path,
    ledger: &Path,
    cutoff: &str,
    verbose: bool,
) -> (Vec<String>, Option<String>) {
    let no_fails = Vec::new;
    let Some(tags) = collect_tags(root) else {
        return (no_fails(), Some("git 不可用".to_string()));
    };
    let Some(rows) = read_ledger(ledger) else {
        return (
            no_fails(),
            Some(format!("台账缺失：{}（先跑 --dump）", ledger.display())),
        );
    };

    let mut fails: Vec<String> = Vec::new();
    let mut warns: Vec<String> = Vec::new();

    let tag_keys: BTreeSet<&String> = tags.keys().collect();
    let row_keys: BTreeSet<&String> = rows.map.keys().collect();
    let miss: Vec<&String> = tag_keys.difference(&row_keys).copied().collect();
    let extra: Vec<&String> = row_keys.difference(&tag_keys).copied().collect();
    if !miss.is_empty() {
        let show: Vec<String> = miss.iter().take(5).map(|s| (*s).clone()).collect();
        fails.push(format!(
            "T1 tag 未入台账 {} 个：{}",
            miss.len(),
            py_list(&show)
        ));
    }
    if !extra.is_empty() {
        let show: Vec<String> = extra.iter().take(5).map(|s| (*s).clone()).collect();
        fails.push(format!(
            "T1 台账含不存在的 tag {} 个：{}",
            extra.len(),
            py_list(&show)
        ));
    }

    for t in tag_keys.intersection(&row_keys) {
        let d = &tags[*t];
        let r = &rows.map[*t];
        let catfile_arg = format!("{}^{{commit}}", r.target);
        if git_out(&["cat-file", "-e", &catfile_arg], root).is_none() {
            fails.push(format!(
                "T2 台账 target 不可解析：{} -> {}",
                t,
                &r.target[..12.min(r.target.len())]
            ));
        } else if r.target != d.target {
            fails.push(format!(
                "T3 tag 指向与台账不符（疑似移动／force）：{} 台账={} 现={}",
                t,
                &r.target[..12.min(r.target.len())],
                &d.target[..12.min(d.target.len())]
            ));
        }
        if d.object_type != "tag" {
            if !d.date.is_empty() && d.date.as_str() >= cutoff {
                fails.push(format!(
                    "T4 新增 lightweight tag（应 annotated）：{}（{}）",
                    t, d.date
                ));
            } else {
                warns.push(format!("T4 存量 lightweight：{}", t));
            }
        }
        if !name_re().is_match(t) {
            warns.push(format!("T5 旧代命名（不回改）：{}", t));
        }
    }

    if verbose {
        println!("{}", "=".repeat(72));
        println!("里程碑标签台账门禁（第四十六件；G-01）");
        println!("{}", "=".repeat(72));
        let annotated = tags.values().filter(|d| d.object_type == "tag").count();
        println!(
            "tag 总数 {}｜台账 {} 行｜annotated {}｜lightweight {}",
            tags.len(),
            rows.map.len(),
            annotated,
            tags.len() - annotated
        );
        for w in &warns {
            println!("  WARN {}", w);
        }
        for f in &fails {
            println!("  FAIL {}", f);
        }
        println!(
            "判定：{}（FAIL {}／WARN {}）",
            if fails.is_empty() { "PASS" } else { "FAIL" },
            fails.len(),
            warns.len()
        );
    }
    (fails, None)
}

fn nanos() -> u128 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0)
}

fn git_quiet(args: &[&str], cwd: &Path, env: &[(String, String)]) {
    let mut cmd = Command::new(exe_resolve::resolve("git"));
    cmd.args(args).current_dir(cwd);
    for (k, v) in env {
        cmd.env(k, v);
    }
    let status = cmd.output().map(|o| o.status).expect("git run");
    assert!(status.success(), "git {:?}", args);
}

fn init_tmp_repo(base: &Path) -> PathBuf {
    let p = base.join(format!(
        "tagledger_selftest_{}_{}",
        std::process::id(),
        nanos()
    ));
    fs::create_dir_all(&p).expect("mkdir");
    let env = [
        (
            "GIT_AUTHOR_DATE".to_string(),
            "2026-11-17T10:00:00".to_string(),
        ),
        (
            "GIT_COMMITTER_DATE".to_string(),
            "2026-11-17T10:00:00".to_string(),
        ),
    ];
    git_quiet(&["init", "-q"], &p, &env);
    git_quiet(&["config", "user.email", "t@t"], &p, &[]);
    git_quiet(&["config", "user.name", "t"], &p, &[]);
    fs::write(p.join("a.txt"), "x").expect("write a.txt");
    git_quiet(&["add", "a.txt"], &p, &[]);
    git_quiet(&["commit", "-q", "-m", "init"], &p, &env);
    git_quiet(
        &["tag", "-a", "proj-alpha-20261117", "-m", "milestone"],
        &p,
        &[],
    );
    p
}

fn write_ledger(path: &Path, rows: &[String]) {
    let mut content = HEADER.to_string();
    for r in rows {
        content.push_str(r);
        content.push('\n');
    }
    fs::write(path, content).expect("write ledger");
}

fn cmd_selftest() -> u8 {
    let mut ok = true;
    let repo = init_tmp_repo(&std::env::temp_dir());
    let led = repo.join("ledger.tsv");

    let Some(tags) = collect_tags(&repo) else {
        println!("[FAIL] 自检夹具：collect_tags 失败");
        let _ = fs::remove_dir_all(&repo);
        return 1;
    };
    let sha = tags
        .get("proj-alpha-20261117")
        .expect("alpha tag")
        .target
        .clone();

    // 正例
    write_ledger(
        &led,
        &[format!(
            "proj-alpha-20261117\ttag\t{}\t2026-11-17\tmilestone",
            sha
        )],
    );
    let (fails, _) = run_checks(&repo, &led, CUTOFF, false);
    let pass = fails.is_empty();
    println!(
        "[{}] 正例：FAIL={}（期望 0）",
        if pass { "PASS" } else { "FAIL" },
        fails.len()
    );
    ok &= pass;

    // T1 缺行
    write_ledger(&led, &[]);
    let (fails, _) = run_checks(&repo, &led, CUTOFF, false);
    let hit = fails.iter().any(|x| x.starts_with("T1 tag 未入台账"));
    println!(
        "[{}] 负例 T1 缺行：{}",
        if hit { "PASS" } else { "FAIL" },
        py_list(&fails[..fails.len().min(1)])
    );
    ok &= hit;

    // T2 sha 不可解析
    let zero = "0".repeat(40);
    write_ledger(
        &led,
        &[format!(
            "proj-alpha-20261117\ttag\t{}\t2026-11-17\tmilestone",
            zero
        )],
    );
    let (fails, _) = run_checks(&repo, &led, CUTOFF, false);
    let hit = fails
        .iter()
        .any(|x| x.starts_with("T2 台账 target 不可解析"));
    println!(
        "[{}] 负例 T2 sha 不可解析：{}",
        if hit { "PASS" } else { "FAIL" },
        py_list(&fails[..fails.len().min(1)])
    );
    ok &= hit;

    // T4 新增 lightweight
    git_quiet(&["tag", "proj-beta-20261118"], &repo, &[]);
    write_ledger(
        &led,
        &[
            format!("proj-alpha-20261117\ttag\t{}\t2026-11-17\tmilestone", sha),
            format!("proj-beta-20261118\ttag\t{}\t2026-11-17\tinit", sha),
        ],
    );
    let (fails, _) = run_checks(&repo, &led, CUTOFF, false);
    let hit = fails.iter().any(|x| x.starts_with("T4 新增 lightweight"));
    println!(
        "[{}] 负例 T4 lightweight：{}",
        if hit { "PASS" } else { "FAIL" },
        py_list(&fails[..fails.len().min(1)])
    );
    ok &= hit;

    let _ = fs::remove_dir_all(&repo);
    println!("自检：{}", if ok { "PASS" } else { "FAIL" });
    if ok { 0 } else { 1 }
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut check = false;
    let mut dump = false;
    let mut list = false;
    let mut selftest_flag = false;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--check" => check = true,
            "--dump" => dump = true,
            "--list" => list = true,
            "--selftest" => selftest_flag = true,
            other => anyhow::bail!("未知参数：{other}"),
        }
        i += 1;
    }
    if [check, dump, list, selftest_flag]
        .iter()
        .filter(|b| **b)
        .count()
        > 1
    {
        println!("[exit 2] 参数互斥：--check／--dump／--list／--selftest 只能取一");
        return Ok(ExitCode::from(2));
    }
    let git_ok = Command::new(exe_resolve::resolve("git"))
        .arg("--version")
        .output()
        .map(|o| o.status.success())
        .unwrap_or(false);
    if !git_ok {
        println!("[exit 2] git 不可用");
        return Ok(ExitCode::from(2));
    }
    let ledger = ledger_path(root);
    let rc = if selftest_flag {
        cmd_selftest()
    } else if dump {
        cmd_dump(root, &ledger)
    } else if list {
        cmd_list(&ledger)
    } else {
        let (fails, err) = run_checks(root, &ledger, CUTOFF, true);
        if let Some(e) = err {
            println!("[exit 2] {}", e);
            return Ok(ExitCode::from(2));
        }
        if fails.is_empty() { 0 } else { 1 }
    };
    Ok(ExitCode::from(rc))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn name_re_accepts_new_style() {
        assert!(name_re().is_match("librebsd-pre-gc-20261029"));
        assert!(name_re().is_match("outline-oldtree-restored-20261029"));
        assert!(name_re().is_match("proj-alpha-20261117"));
    }

    #[test]
    fn name_re_rejects_old_style() {
        assert!(!name_re().is_match("outline-rollout-V01-20261106"));
        assert!(!name_re().is_match("outline-rollout-v01-20261030-t"));
        assert!(!name_re().is_match("pre-refactor-2026"));
    }

    #[test]
    fn py_repr_matches_python_quoting() {
        assert_eq!(py_str_repr("abc"), "'abc'");
        assert_eq!(py_str_repr("a'b"), "\"a'b\"");
        assert_eq!(py_str_repr("a\"b"), "'a\"b'");
        assert_eq!(py_str_repr("a\\b"), "'a\\\\b'");
        assert_eq!(py_list(&["a'b".to_string()]), "[\"a'b\"]");
        assert_eq!(py_list(&[]), "[]");
    }
}
