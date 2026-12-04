//! `dbtool audit-temp-residue` —— 第四十件：临时文件残留门禁
//! （替代 `audit_temp_residue.py`；工程实践规则 §12）。
//!
//! 判据：①备份后缀族（.bak/.prebak/.orig/.rej/~ 等）②`__pycache__`/.pyc ③错名目录
//! （…/零宽/BOM/[MASKED]/[path]/前导 `._` /尾部 `~`）④任务临时目录（`_audit_tmp`/`_tmp_*`）。
//! 作用域：`--scope repo`（默认，只扫 Git 跟踪树）｜`all`（含 script/_tmp/review_logs）。
//! 退出码：0 干净；1 有残留；2 环境/用法错误。
//!
//! 用法：`audit-temp-residue [--scope repo|all] [--json] [--limit N] [--selftest]`。

use anyhow::Result;
use regex::Regex;
use std::collections::HashSet;
use std::fs;
use std::path::Path;
use std::process::{Command, ExitCode};
use std::sync::OnceLock;

const PROG: &str = "audit_temp_residue.py";
const USAGE: &str = "usage: audit_temp_residue.py [-h] [--scope {repo,all}] [--selftest] [--json]\n                             [--limit LIMIT]";
const HELP: &str = "usage: audit_temp_residue.py [-h] [--scope {repo,all}] [--selftest] [--json]\n                             [--limit LIMIT]\n\n临时文件残留门禁（第四十件）\n\noptions:\n  -h, --help          show this help message and exit\n  --scope {repo,all}\n  --selftest\n  --json\n  --limit LIMIT\n";

const MALFORMED: [&str; 5] = ["…", "\u{200b}", "\u{feff}", "[MASKED]", "[path]"];
const LOCAL_TOPS: [&str; 3] = ["script", "_tmp", "review_logs"];
const SKIP_TOPS: [&str; 8] = [
    ".git",
    "12-数据库备份",
    "dvd6",
    ".trae",
    ".zcode",
    "node_modules",
    ".qoder",
    "旧大纲-20261023",
];

fn backup_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"(?i)\.(bak|bak-[^./]*|bak_[^./]*|prebak[^./]*|pre|orig|rej)$|\.bak\.[0-9]+$|-(bak)$|~$")
            .expect("BACKUP_RE")
    })
}

#[derive(Clone)]
struct Residue {
    path: String,
    kind: &'static str,
    detail: String,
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

fn git_tracked(root: &Path) -> HashSet<String> {
    let out = Command::new("git")
        .args(["ls-files", "-z"])
        .current_dir(root)
        .output();
    match out {
        Ok(o) => String::from_utf8_lossy(&o.stdout)
            .split('\0')
            .filter(|s| !s.is_empty())
            .map(|s| s.to_string())
            .collect(),
        Err(_) => HashSet::new(),
    }
}

/// 由跟踪文件集合推导"含跟踪后代的目录"集合，语义等价于
/// Python `any(t.startswith(prefix) for t in tracked)`。
fn tracked_dirs(tracked: &HashSet<String>) -> HashSet<String> {
    let mut dirs = HashSet::new();
    for t in tracked {
        let mut start = 0usize;
        while let Some(p) = t[start..].find('/') {
            let cut = start + p;
            dirs.insert(t[..cut].to_string());
            start = cut + 1;
        }
    }
    dirs
}

fn push(out: &mut Vec<Residue>, path: String, kind: &'static str, detail: String) {
    out.push(Residue { path, kind, detail });
}

fn scan(walk_root: &Path, scope: &str, tracked: &HashSet<String>, base_mode: bool) -> Vec<Residue> {
    let mut out: Vec<Residue> = Vec::new();
    let tdirs = tracked_dirs(tracked);
    let mut comp: Vec<String> = Vec::new();
    walk_dir(
        walk_root, scope, tracked, &tdirs, base_mode, &mut comp, &mut out,
    );
    out
}

fn join_rel(comp: &[String], name: &str) -> String {
    if comp.is_empty() {
        name.to_string()
    } else {
        format!("{}/{}", comp.join("/"), name)
    }
}

#[allow(clippy::too_many_arguments)]
fn walk_dir(
    dir: &Path,
    scope: &str,
    tracked: &HashSet<String>,
    tdirs: &HashSet<String>,
    base_mode: bool,
    comp: &mut Vec<String>,
    out: &mut Vec<Residue>,
) {
    if !base_mode && !comp.is_empty() {
        let top = comp[0].as_str();
        if SKIP_TOPS.contains(&top) {
            return;
        }
        if scope == "repo" && LOCAL_TOPS.contains(&top) {
            return;
        }
    }
    let Ok(rd) = fs::read_dir(dir) else {
        return;
    };
    let mut dirs: Vec<String> = Vec::new();
    let mut files: Vec<String> = Vec::new();
    for e in rd.flatten() {
        let name = e.file_name().to_string_lossy().into_owned();
        let is_dir = e.file_type().map(|t| t.is_dir()).unwrap_or(false);
        if is_dir {
            dirs.push(name);
        } else {
            files.push(name);
        }
    }
    dirs.retain(|d| d != ".git" && d != "node_modules");

    for dn in &dirs {
        let child_rel = join_rel(comp, dn);
        let flag = base_mode || tdirs.contains(&child_rel);
        if !flag {
            continue;
        }
        if MALFORMED.iter().any(|b| dn.contains(b)) || dn.starts_with("._") || dn.ends_with('~') {
            push(out, child_rel.clone(), "错名目录", dn.clone());
        }
        if dn == "__pycache__" {
            push(
                out,
                child_rel.clone(),
                "__pycache__",
                "缓存目录".to_string(),
            );
        }
        if dn.starts_with("_audit_tmp") || dn.starts_with("_tmp_") {
            push(out, child_rel.clone(), "任务临时目录", dn.clone());
        }
    }

    for fnm in &files {
        let frel = join_rel(comp, fnm);
        let flag = base_mode || tracked.contains(&frel);
        let is_backup = backup_re().is_match(fnm);
        let is_pyc = fnm.ends_with(".pyc") || fnm.ends_with(".pyo");
        if flag && is_backup {
            push(out, frel, "备份后缀", fnm.clone());
        } else if flag && is_pyc {
            push(out, frel, ".pyc", fnm.clone());
        }
    }

    for dn in &dirs {
        comp.push(dn.clone());
        walk_dir(&dir.join(dn), scope, tracked, tdirs, base_mode, comp, out);
        comp.pop();
    }
}

fn json_escape(s: &str) -> String {
    let mut o = String::with_capacity(s.len() + 2);
    for c in s.chars() {
        match c {
            '"' => o.push_str("\\\""),
            '\\' => o.push_str("\\\\"),
            '\n' => o.push_str("\\n"),
            '\r' => o.push_str("\\r"),
            '\t' => o.push_str("\\t"),
            '\u{08}' => o.push_str("\\b"),
            '\u{0c}' => o.push_str("\\f"),
            c if (c as u32) < 0x20 => o.push_str(&format!("\\u{:04x}", c as u32)),
            c => o.push(c),
        }
    }
    o
}

fn render_json(scope: &str, residues: &[Residue]) -> String {
    let mut s = String::new();
    s.push_str("{\n");
    s.push_str(&format!("  \"scope\": \"{}\",\n", json_escape(scope)));
    s.push_str(&format!("  \"count\": {},\n", residues.len()));
    if residues.is_empty() {
        s.push_str("  \"items\": []\n");
    } else {
        s.push_str("  \"items\": [\n");
        for (idx, r) in residues.iter().enumerate() {
            s.push_str("    {\n");
            s.push_str(&format!("      \"path\": \"{}\",\n", json_escape(&r.path)));
            s.push_str(&format!("      \"kind\": \"{}\",\n", json_escape(r.kind)));
            s.push_str(&format!(
                "      \"detail\": \"{}\"\n",
                json_escape(&r.detail)
            ));
            if idx + 1 < residues.len() {
                s.push_str("    },\n");
            } else {
                s.push_str("    }\n");
            }
        }
        s.push_str("  ]\n");
    }
    s.push('}');
    s
}

fn unique_temp(tag: &str) -> std::path::PathBuf {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    std::env::temp_dir().join(format!("{tag}_{}_{}", std::process::id(), nanos))
}

fn selftest(out: &mut String) -> u8 {
    let mut failures: Vec<String> = Vec::new();
    let td = unique_temp("temp_residue_st1");
    let _ = fs::remove_dir_all(&td);
    let _ = fs::create_dir_all(&td);
    let _ = fs::write(td.join("tracked.txt"), "x");
    let _ = fs::write(td.join("a.bak"), "x");
    let _ = fs::write(td.join("b.orig"), "x");
    let _ = fs::write(td.join("c~"), "x");
    let _ = fs::create_dir_all(td.join("__pycache__"));
    let _ = fs::write(td.join("__pycache__").join("m.pyc"), "x");
    let _ = fs::create_dir_all(td.join("…bad"));
    let _ = fs::create_dir_all(td.join("._hidden"));
    let _ = fs::create_dir_all(td.join("_audit_tmp_x"));
    let tracked: HashSet<String> = ["tracked.txt".to_string()].into_iter().collect();
    let got = scan(&td, "all", &tracked, true);
    let kinds: HashSet<&str> = got.iter().map(|r| r.kind).collect();
    for k in ["备份后缀", "__pycache__", "错名目录", "任务临时目录"] {
        if !kinds.contains(k) {
            failures.push(format!("正例未检出：{k}"));
        }
    }
    if got.iter().filter(|r| r.kind == "备份后缀").count() < 3 {
        failures.push("备份后缀检出不全".to_string());
    }
    let _ = fs::remove_dir_all(&td);

    let td2 = unique_temp("temp_residue_st2");
    let _ = fs::remove_dir_all(&td2);
    let _ = fs::create_dir_all(&td2);
    let _ = fs::write(td2.join("clean.txt"), "x");
    let tracked2: HashSet<String> = ["clean.txt".to_string()].into_iter().collect();
    let got2 = scan(&td2, "all", &tracked2, true);
    if !got2.is_empty() {
        let names: Vec<String> = got2.iter().map(|r| r.path.clone()).collect();
        failures.push(format!("净目录误报：{:?}", names));
    }
    let _ = fs::remove_dir_all(&td2);

    if !failures.is_empty() {
        out.push_str("SELFTEST FAIL\n");
        for f in &failures {
            out.push_str(&format!("- {f}\n"));
        }
        return 1;
    }
    out.push_str("SELFTEST PASS：正例四类全检出＋净目录零误报\n");
    0
}

struct Opts {
    scope: String,
    selftest: bool,
    json: bool,
    limit: i64,
}

enum Parse {
    Opts(Opts),
    Help,
    Err(String),
}

fn parse_int(s: &str) -> Option<i64> {
    let t = s.trim();
    let t2: String = t.chars().filter(|c| *c != '_').collect();
    t2.parse::<i64>().ok()
}

fn is_neg_int(s: &str) -> bool {
    let b = s.as_bytes();
    b.len() > 1 && b[0] == b'-' && b[1..].iter().all(|c| c.is_ascii_digit())
}

fn parse(args: &[String]) -> Parse {
    let mut scope = String::from("repo");
    let mut selftest = false;
    let mut json = false;
    let mut limit: i64 = 20;
    let mut unknown: Vec<String> = Vec::new();
    let mut i = 0;
    while i < args.len() {
        let a = args[i].as_str();
        if a == "-h" || a == "--help" {
            return Parse::Help;
        } else if let Some(rest) = a.strip_prefix("--scope=") {
            if rest != "repo" && rest != "all" {
                return Parse::Err(format!(
                    "argument --scope: invalid choice: '{rest}' (choose from 'repo', 'all')"
                ));
            }
            scope = rest.to_string();
        } else if a == "--scope" {
            match args.get(i + 1) {
                None => return Parse::Err("argument --scope: expected one argument".into()),
                Some(v) if v.starts_with('-') && v != "-" && !is_neg_int(v) => {
                    return Parse::Err("argument --scope: expected one argument".into());
                }
                Some(v) => {
                    if v != "repo" && v != "all" {
                        return Parse::Err(format!(
                            "argument --scope: invalid choice: '{v}' (choose from 'repo', 'all')"
                        ));
                    }
                    scope = v.clone();
                    i += 1;
                }
            }
        } else if let Some(rest) = a.strip_prefix("--limit=") {
            match parse_int(rest) {
                Some(v) => limit = v,
                None => {
                    return Parse::Err(format!("argument --limit: invalid int value: '{rest}'"));
                }
            }
        } else if a == "--limit" {
            match args.get(i + 1) {
                None => return Parse::Err("argument --limit: expected one argument".into()),
                Some(v) if v.starts_with('-') && v != "-" && !is_neg_int(v) => {
                    return Parse::Err("argument --limit: expected one argument".into());
                }
                Some(v) => match parse_int(v) {
                    Some(x) => {
                        limit = x;
                        i += 1;
                    }
                    None => {
                        return Parse::Err(format!("argument --limit: invalid int value: '{v}'"));
                    }
                },
            }
        } else if a == "--selftest" {
            selftest = true;
        } else if a == "--json" {
            json = true;
        } else {
            unknown.push(a.to_string());
        }
        i += 1;
    }
    if !unknown.is_empty() {
        return Parse::Err(format!("unrecognized arguments: {}", unknown.join(" ")));
    }
    Parse::Opts(Opts {
        scope,
        selftest,
        json,
        limit,
    })
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let opts = match parse(args) {
        Parse::Help => {
            flush(HELP, "");
            return Ok(ExitCode::SUCCESS);
        }
        Parse::Err(msg) => {
            let err = format!("{USAGE}\n{PROG}: error: {msg}\n");
            flush("", &err);
            return Ok(ExitCode::from(2));
        }
        Parse::Opts(o) => o,
    };

    let mut out = String::new();
    if opts.selftest {
        let code = selftest(&mut out);
        flush(&out, "");
        return Ok(ExitCode::from(code));
    }

    let tracked = git_tracked(root);
    let residues = scan(root, &opts.scope, &tracked, false);
    out.push_str(&format!(
        "临时文件残留门禁（第四十件）｜scope={}｜残留 {} 项\n",
        opts.scope,
        residues.len()
    ));

    let n = residues.len() as i64;
    let take: usize = if opts.limit >= 0 {
        opts.limit.min(n).max(0) as usize
    } else {
        let t = n + opts.limit;
        if t < 0 { 0 } else { t as usize }
    };
    for r in residues.iter().take(take) {
        out.push_str(&format!("  [{}] {}\n", r.kind, r.path));
    }
    if n > opts.limit {
        out.push_str(&format!("  …（其余 {} 项）\n", n - opts.limit));
    }
    if opts.json {
        out.push_str(&render_json(&opts.scope, &residues));
        out.push('\n');
    }
    if !residues.is_empty() {
        out.push_str("FAIL：存在残留；处置走 cleanup_temp.py --plan → ykla 审 → --apply\n");
        flush(&out, "");
        return Ok(ExitCode::from(1));
    }
    out.push_str("PASS：零残留\n");
    flush(&out, "");
    Ok(ExitCode::SUCCESS)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn backup_pattern() {
        for f in [
            "a.bak",
            "b.orig",
            "c~",
            "x.pre",
            "y.rej",
            "z.bak.123",
            "w-bak",
        ] {
            assert!(backup_re().is_match(f), "{f}");
        }
        for f in ["a.txt", "b.md", "c.py"] {
            assert!(!backup_re().is_match(f), "{f}");
        }
    }

    #[test]
    fn json_shape() {
        let rs = vec![Residue {
            path: "a.bak".into(),
            kind: "备份后缀",
            detail: "a.bak".into(),
        }];
        let s = render_json("repo", &rs);
        assert!(s.contains("\"count\": 1"));
        assert!(s.contains("\"path\": \"a.bak\""));
    }
}
