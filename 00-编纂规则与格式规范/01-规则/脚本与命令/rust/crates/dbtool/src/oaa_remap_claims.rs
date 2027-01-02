//! 大纲 claims 清单回映检查器（F 线烟测修复件；替代 `oaa_remap_claims.py`）。
//!
//! 只读比对 `beacon/claims_F`*.txt 与现行大纲树，给出每条原路径的候选或 UNMATCHED，
//! **绝不改 claims 文件、绝不猜测多候选**；`--write [--apply]` 为写模式（默认 dry-run）：
//! 任一条 AMBIGUOUS／UNMATCHED 即拒绝写盘（exit 2，零写入）；写前零副本打印 SHA-256，
//! 写后断言行数不变且每条路径在盘存在，二跑幂等。检查侧 exit 0 仅当存在率或唯一回映率 100%。

use anyhow::Result;
use regex::Regex;
use sha2::{Digest, Sha256};
use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

fn rx(pat: &str) -> Regex {
    Regex::new(pat).expect("内置正则应可编译")
}

fn rel_for_display(repo: &Path, path: &Path) -> String {
    let abs = if path.is_absolute() {
        path.to_path_buf()
    } else {
        std::env::current_dir().map_or_else(|_| path.to_path_buf(), |c| c.join(path))
    };
    match abs.strip_prefix(repo) {
        Ok(r) => r.to_string_lossy().replace('\\', "/"),
        Err(_) => abs.to_string_lossy().replace('\\', "/"),
    }
}

fn vol_no(name: &str) -> Option<i32> {
    rx(r"^第(\d+)卷")
        .captures(name)
        .and_then(|c| c[1].parse().ok())
}

fn strip_chap(name: &str) -> String {
    rx(r"^第\d+章-").replace(name, "").to_string()
}

fn strip_num(name: &str) -> String {
    rx(r"^[\d.]+-").replace(name, "").to_string()
}

fn stem(name: &str) -> &str {
    name.strip_suffix(".md").unwrap_or(name)
}

fn parse_claim(rel: &str) -> Option<(i32, String, String, bool)> {
    let normalized = rel.replace('\\', "/");
    let parts: Vec<&str> = normalized.split('/').collect();
    if parts.len() < 3 {
        return None;
    }
    let v = vol_no(parts[1])?;
    let mids = &parts[2..parts.len().saturating_sub(1)];
    let chap = if mids.is_empty() {
        String::new()
    } else {
        strip_chap(mids[0])
    };
    let sect = strip_num(stem(parts[parts.len().saturating_sub(1)]));
    Some((v, chap, sect, !mids.is_empty()))
}

type SecIndex = HashMap<(i32, String, String), Vec<String>>;
type VolIndex = HashMap<(i32, String), Vec<String>>;

fn sorted_entries(dir: &Path) -> Vec<PathBuf> {
    let mut v: Vec<PathBuf> = fs::read_dir(dir).map_or_default(|rd| {
        rd.filter_map(std::result::Result::ok)
            .map(|e| e.path())
            .collect()
    });
    v.sort();
    v
}

fn build_index(repo: &Path, root_dir: &Path) -> (SecIndex, VolIndex) {
    let mut sec: SecIndex = HashMap::new();
    let mut volidx: VolIndex = HashMap::new();
    let chap_re = rx(r"^第\d+章-");
    for vp in sorted_entries(root_dir) {
        if !vp.is_dir() {
            continue;
        }
        let vol = vp.file_name().and_then(|n| n.to_str()).unwrap_or("");
        let Some(v) = vol_no(vol) else { continue };
        for cp in sorted_entries(&vp) {
            let chap = cp.file_name().and_then(|n| n.to_str()).unwrap_or("");
            if !chap_re.is_match(chap) || !cp.is_dir() {
                continue;
            }
            let ct = strip_chap(chap);
            for ep in sorted_entries(&cp) {
                let ent = ep.file_name().and_then(|n| n.to_str()).unwrap_or("");
                let st = if ep.is_dir() {
                    strip_num(ent)
                } else if ent.ends_with(".md") {
                    strip_num(ent.strip_suffix(".md").unwrap_or(ent))
                } else {
                    continue;
                };
                let relp = rel_for_display(repo, &ep);
                sec.entry((v, ct.clone(), st.clone()))
                    .or_default()
                    .push(relp.clone());
                volidx.entry((v, st.clone())).or_default().push(relp);
            }
        }
    }
    (sec, volidx)
}

struct Stats {
    total: usize,
    exist: usize,
    unique: usize,
    amb: usize,
    unmatch: usize,
}

/// 回映结果行：(原行, 回映后路径或 None)。
type Resolved = Vec<(String, Option<String>)>;

/// → (results, stats)；results 每行为 (原行, 回映后路径或 None)。
fn resolve_all(repo: &Path, claims_file: &Path, root_name: &str) -> Option<(Resolved, Stats)> {
    let root_dir = repo.join(root_name);
    if !root_dir.is_dir() {
        eprintln!("错误：根目录不存在 {}", root_dir.display());
        return None;
    }
    let raw = fs::read_to_string(claims_file).unwrap_or_default();
    let (sec, volidx) = build_index(repo, &root_dir);
    let mut results: Vec<(String, Option<String>)> = Vec::new();
    let mut st = Stats {
        total: 0,
        exist: 0,
        unique: 0,
        amb: 0,
        unmatch: 0,
    };
    for l in raw.split('\n') {
        let s = l.trim();
        if s.is_empty() || s.starts_with('#') {
            results.push((l.to_string(), Some(l.to_string())));
            continue;
        }
        st.total = st.total.saturating_add(1);
        if repo.join(s).exists() {
            st.exist = st.exist.saturating_add(1);
            results.push((l.to_string(), Some(s.to_string())));
            continue;
        }
        let Some((v, chap, sect, has_chap)) = parse_claim(s) else {
            st.unmatch = st.unmatch.saturating_add(1);
            results.push((l.to_string(), None));
            continue;
        };
        let cands: &Vec<String> = if has_chap {
            sec.get(&(v, chap, sect)).unwrap_or(&EMPTY)
        } else {
            volidx.get(&(v, sect)).unwrap_or(&EMPTY)
        };
        match cands.len() {
            1 => {
                st.unique = st.unique.saturating_add(1);
                results.push((l.to_string(), Some(cands[0].clone())));
            }
            n if n > 1 => {
                st.amb = st.amb.saturating_add(1);
                results.push((l.to_string(), None));
            }
            _ => {
                st.unmatch = st.unmatch.saturating_add(1);
                results.push((l.to_string(), None));
            }
        }
    }
    Some((results, st))
}

static EMPTY: Vec<String> = Vec::new();

fn rewrite(repo: &Path, claims_file: &Path, root_name: &str, apply: bool, stamp: &str) -> i32 {
    let Some((results, st)) = resolve_all(repo, claims_file, root_name) else {
        return 2;
    };
    if stamp.is_empty() || stamp.contains('/') || stamp.contains('\\') || stamp.contains(':') {
        eprintln!("[check] 非法 --stamp：'{stamp}'（禁路径分隔符与空值）");
        return 2;
    }
    if st.amb > 0 || st.unmatch > 0 {
        println!(
            "[check] 存在歧义 {}／未匹配 {} —— 拒绝写盘（零写入）",
            st.amb, st.unmatch
        );
        return 2;
    }
    let new_lines: Vec<String> = results
        .iter()
        .map(|(old, new)| new.clone().unwrap_or_else(|| old.clone()))
        .collect();
    let changed = results
        .iter()
        .filter(|(old, new)| match new {
            Some(n) => n.trim() != old.trim(),
            None => false,
        })
        .count();
    let total = st.total;
    println!(
        "[plan] 总条数 {} | 已存在 {} | 回映 {} | 改写 {} | 歧义 0 | 未匹配 0",
        total, st.exist, st.unique, changed
    );
    if total == 0 {
        eprintln!("[check] 清单为空（0 条路径）——拒绝写盘（零写入）");
        return 2;
    }
    if !apply {
        println!("[dry] 未写盘（加 --apply 执行）");
        return 0;
    }
    let mut body = new_lines.join("\n");
    if !body.ends_with('\n') {
        body.push('\n');
    }
    if body.contains('\u{feff}') || body.contains('\r') {
        eprintln!("[check] 产物编码违规（BOM／CRLF）——零写入");
        return 2;
    }
    let old_lines = raw_lines_of(claims_file);
    let old_sha = fs::read(claims_file).map_or_default(|b| {
        Sha256::digest(&b)
            .iter()
            .map(|x| format!("{x:02x}"))
            .collect::<String>()
    });
    println!("[sha-before] {old_sha}（零副本；留痕与回滚由 Git 承担，2026-10-23 旁路备份封禁令）");
    if let Err(e) = fs::write(claims_file, &body) {
        eprintln!("[check] 写入失败：{e}（零写入）");
        return 2;
    }
    let again = fs::read_to_string(claims_file).unwrap_or_default();
    let n_old = old_lines
        .iter()
        .filter(|l| !l.trim().is_empty() && !l.trim().starts_with('#'))
        .count();
    let n_new = again
        .split('\n')
        .filter(|l| !l.trim().is_empty() && !l.trim().starts_with('#'))
        .count();
    let mut missing: Vec<String> = Vec::new();
    for l in again.split('\n') {
        let s = l.trim();
        if s.is_empty() || s.starts_with('#') {
            continue;
        }
        let full = repo.join(s);
        if !(full.is_dir() || (full.is_file() && s.ends_with(".md"))) {
            missing.push(s.to_string());
        }
    }
    if n_old != n_new || !missing.is_empty() {
        eprintln!(
            "[check] 写后断言失败：行数 {}→{}、不在盘 {} 条 {:?}",
            n_old,
            n_new,
            missing.len(),
            &missing[..missing.len().min(3)]
        );
        return 2;
    }
    println!("[assert] 回读：行数 {n_new} 不变、全部路径在盘存在（{n_new}/{n_new}）");
    let st2 = match resolve_all(repo, claims_file, root_name) {
        Some((_, s)) => s,
        None => return 2,
    };
    println!(
        "[idempotent] 二跑：已存在 {} | 回映 {} | 改动 {}（应 0）",
        st2.exist, st2.unique, st2.unique
    );
    i32::from(st2.unique != 0)
}

fn raw_lines_of(path: &Path) -> Vec<String> {
    fs::read_to_string(path)
        .unwrap_or_default()
        .split('\n')
        .map(ToString::to_string)
        .collect()
}

fn check(repo: &Path, claims_file: &Path, root_name: &str) -> (i32, Vec<String>) {
    let root_dir = repo.join(root_name);
    if !root_dir.is_dir() {
        eprintln!("错误：根目录不存在 {}", root_dir.display());
        return (2, Vec::new());
    }
    let rels: Vec<String> = fs::read_to_string(claims_file)
        .unwrap_or_default()
        .lines()
        .map(|l| l.trim().to_string())
        .filter(|l| !l.is_empty() && !l.starts_with('#'))
        .collect();
    let (sec, volidx) = build_index(repo, &root_dir);
    let mut lines: Vec<String> = Vec::new();
    let (mut n_exist, mut n_unique, mut n_amb, mut n_unmatch) = (0usize, 0usize, 0usize, 0usize);
    for rel in &rels {
        if repo.join(rel).exists() {
            n_exist = n_exist.saturating_add(1);
            lines.push(format!("{rel} → EXISTS"));
            continue;
        }
        let Some((v, chap, sect, has_chap)) = parse_claim(rel) else {
            n_unmatch = n_unmatch.saturating_add(1);
            lines.push(format!("{rel} → UNMATCHED（无法解析卷/章/节）"));
            continue;
        };
        let cands: &Vec<String> = if has_chap {
            sec.get(&(v, chap, sect)).unwrap_or(&EMPTY)
        } else {
            volidx.get(&(v, sect)).unwrap_or(&EMPTY)
        };
        match cands.len() {
            0 => {
                n_unmatch = n_unmatch.saturating_add(1);
                lines.push(format!("{rel} → UNMATCHED"));
            }
            1 => {
                n_unique = n_unique.saturating_add(1);
                lines.push(format!("{rel} → {}", cands[0]));
            }
            n => {
                n_amb = n_amb.saturating_add(1);
                lines.push(format!("{rel} → AMBIGUOUS({n}): {}", cands.join(" | ")));
            }
        }
    }
    let total = rels.len();
    let resolved = n_exist.saturating_add(n_unique);
    let exist_rate = if total > 0 {
        n_exist as f64 / total as f64
    } else {
        0.0
    };
    let uniq_rate = if total > 0 {
        resolved as f64 / total as f64
    } else {
        0.0
    };
    let ok = total > 0 && (n_exist == total || resolved == total);
    lines.push(String::new());
    lines.push(format!("清单：{}", rel_for_display(repo, claims_file)));
    lines.push(format!("根目录：{root_name}"));
    lines.push(format!("总条数：{total}"));
    lines.push(format!(
        "存在：{n_exist}（存在率 {:.2}%）",
        exist_rate * 100.0
    ));
    lines.push(format!("可唯一回映：{n_unique}"));
    lines.push(format!("歧义：{n_amb}"));
    lines.push(format!("未匹配：{n_unmatch}"));
    lines.push(format!(
        "唯一回映率（存在∪唯一 / 总数）：{:.2}%",
        uniq_rate * 100.0
    ));
    lines.push(format!("判定：{}", if ok { "PASS" } else { "FAIL" }));
    (i32::from(!ok), lines)
}

fn cmd_selftest() -> i32 {
    let base = std::env::temp_dir().join(format!("remap_st_{}", std::process::id()));
    let _ = fs::remove_dir_all(&base);
    let mut ok = true;
    let root = base.join("05-卷册大纲/第05卷-x/第050章-y");
    let _ = fs::create_dir_all(root.join("050.1-z"));
    let _ = fs::write(root.join("050.1-z/050.1.1-a.md"), "正文。\n");
    let claims = base.join("claims.txt");
    let _ = fs::write(&claims, "05-卷册大纲/第05卷-x/第050章-y/050.1-z.md\n");
    let rc = rewrite(&base, &claims, "05-卷册大纲", true, "selftest");
    let body = fs::read_to_string(&claims)
        .unwrap_or_default()
        .trim()
        .to_string();
    let good = rc == 0
        && base.join(&body).is_dir()
        && !claims.with_extension("txt.prebak-selftest").exists();
    println!(
        "[selftest] S1 旧式清单回映落盘＋零副本 {}（rc={rc}, {body}）",
        if good { "PASS" } else { "FAIL" }
    );
    ok &= good;
    let bef = fs::read_to_string(&claims).unwrap_or_default();
    let rc2 = rewrite(&base, &claims, "05-卷册大纲", true, "selftest2");
    let idem = rc2 == 0 && fs::read_to_string(&claims).unwrap_or_default() == bef;
    println!(
        "[selftest] S2 二跑幂等（0 改动）{}",
        if idem { "PASS" } else { "FAIL" }
    );
    ok &= idem;
    let _ = fs::write(root.join("050.1-z-b"), "");
    let claims2 = base.join("claims2.txt");
    let _ = fs::write(&claims2, "05-卷册大纲/第05卷-x/第050章-y/050.1-旧.md\n");
    let rc3 = rewrite(&base, &claims2, "05-卷册大纲", true, "selftest3");
    let amb = rc3 == 2
        && fs::read_to_string(&claims2).unwrap_or_default()
            == "05-卷册大纲/第05卷-x/第050章-y/050.1-旧.md\n";
    println!(
        "[selftest] S3 不可解析（未匹配／歧义）拒写（rc={rc3}，零写入）{}",
        if amb { "PASS" } else { "FAIL" }
    );
    ok &= amb;
    let before4 = fs::read_to_string(&claims).unwrap_or_default();
    let rc4 = rewrite(&base, &claims, "05-卷册大纲", true, "selftest2");
    let keep = rc4 == 0
        && fs::read_to_string(&claims).unwrap_or_default() == before4
        && !claims.with_extension("txt.prebak-selftest2").exists();
    println!(
        "[selftest] S4 重复 apply 零副本（rc={rc4}）{}",
        if keep { "PASS" } else { "FAIL" }
    );
    ok &= keep;
    // S5/S6/S7 fail-closed：--apply 无 --write／非法 stamp／空清单
    let empty = base.join("empty.txt");
    let _ = fs::write(&empty, "");
    let rc5 = run_session(
        &base,
        &["--claims", claims.to_str().unwrap_or(""), "--apply"],
    );
    let rc6 = run_session(
        &base,
        &[
            "--claims",
            claims.to_str().unwrap_or(""),
            "--write",
            "--apply",
            "--stamp",
            "bad/stamp",
        ],
    );
    let rc7 = run_session(
        &base,
        &[
            "--claims",
            empty.to_str().unwrap_or(""),
            "--write",
            "--apply",
        ],
    );
    let trio = rc5 == 2
        && rc6 == 2
        && rc7 == 2
        && fs::read_to_string(&empty).unwrap_or_default().is_empty();
    println!(
        "[selftest] S5/S6/S7 fail-closed（apply无write={rc5}／非法stamp={rc6}／空清单={rc7}）{}",
        if trio { "PASS" } else { "FAIL" }
    );
    ok &= trio;
    println!("[selftest] 合计 {}", if ok { "PASS" } else { "FAIL" });
    let _ = fs::remove_dir_all(&base);
    i32::from(!ok)
}

fn run_session(repo: &Path, args: &[&str]) -> i32 {
    let owned: Vec<String> = args.iter().map(ToString::to_string).collect();
    match parse_args(&owned) {
        Ok(o) => exec(repo, &o),
        Err(ParseFail::Code(c)) => c,
        Err(ParseFail::Msg(m)) => {
            eprintln!("dbtool oaa-remap-claims: error: {m}");
            2
        }
    }
}

enum ParseFail {
    Msg(String),
    Code(i32),
}

struct Opts {
    claims: Option<String>,
    group: Option<String>,
    root: String,
    check: bool,
    write: bool,
    apply: bool,
    stamp: String,
    report: Option<String>,
    selftest: bool,
}

fn parse_args(args: &[String]) -> std::result::Result<Opts, ParseFail> {
    let mut o = Opts {
        claims: None,
        group: None,
        root: "05-卷册大纲".into(),
        check: false,
        write: false,
        apply: false,
        stamp: "20261022".into(),
        report: None,
        selftest: false,
    };
    let mut i = 0;
    while i < args.len() {
        let a = args[i].as_str();
        match a {
            "--claims" | "--group" | "--root" | "--stamp" | "--report" => {
                let v = match args.get(i.saturating_add(1)) {
                    Some(v) => v.clone(),
                    None => {
                        return Err(ParseFail::Msg(format!(
                            "argument {a}: expected one argument"
                        )));
                    }
                };
                match a {
                    "--claims" => o.claims = Some(v),
                    "--group" => o.group = Some(v),
                    "--root" => o.root = v,
                    "--stamp" => o.stamp = v,
                    _ => o.report = Some(v),
                }
                i = i.saturating_add(1);
            }
            "--check" => o.check = true,
            "--write" => o.write = true,
            "--apply" => o.apply = true,
            "--selftest" => o.selftest = true,
            "-h" | "--help" => return Err(ParseFail::Code(0)),
            other => return Err(ParseFail::Msg(format!("unrecognized arguments: {other}"))),
        }
        i = i.saturating_add(1);
    }
    Ok(o)
}

fn exec(repo: &Path, o: &Opts) -> i32 {
    if o.selftest {
        return cmd_selftest();
    }
    let claims = match (&o.claims, &o.group) {
        (Some(c), _) => c.clone(),
        (None, Some(g)) => {
            if !["F1", "F2", "F3", "F4"].contains(&g.as_str()) {
                eprintln!(
                    "dbtool oaa-remap-claims: error: argument --group: invalid choice: '{g}' (choose from 'F1', 'F2', 'F3', 'F4')"
                );
                return 2;
            }
            repo.join("script/_db_row_mining/audit_outline/beacon")
                .join(format!("claims_{g}.txt"))
                .to_string_lossy()
                .to_string()
        }
        (None, None) => {
            eprintln!("dbtool oaa-remap-claims: error: 需要 --claims FILE 或 --group F1..F4");
            return 2;
        }
    };
    let cp = Path::new(&claims);
    if !cp.exists() {
        eprintln!("错误：claims 文件不存在 {claims}");
        return 2;
    }
    if !cp.is_file() {
        eprintln!("错误：--claims 须为文件（当前为目录或非文件）：{claims}");
        return 2;
    }
    if o.apply && !o.write {
        eprintln!("[check] --apply 须与 --write 同用（禁止静默退化为 --check）");
        return 2;
    }
    if o.write {
        return rewrite(repo, cp, &o.root, o.apply, &o.stamp);
    }
    let (rc, lines) = check(repo, cp, &o.root);
    if rc == 2 {
        return 2;
    }
    let text = format!("{}\n", lines.join("\n"));
    print!("{text}");
    if let Some(rep) = &o.report {
        if let Some(parent) = Path::new(rep).parent() {
            let _ = fs::create_dir_all(parent);
        }
        let _ = fs::write(rep, &text);
    }
    rc
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let code = match parse_args(args) {
        Ok(o) => exec(root, &o),
        Err(ParseFail::Code(c)) => c,
        Err(ParseFail::Msg(m)) => {
            eprintln!("dbtool oaa-remap-claims: error: {m}");
            2
        }
    };
    Ok(ExitCode::from(code as u8))
}
