//! `dbtool md-quote-glyphs` —— 第二十四件门禁：全库 Markdown 直角引号清零
//! （替代 audit_md_quote_glyphs.py）。
//!
//! 判据（与 Python 版逐项一致）：
//!   T1 直角引号清零：六个码位（U+300C U+300D U+300E U+300F U+FF62 U+FF63）
//!      出现即 FAIL（退出码 1）。扫描面＝仓库树内入库 `.md`：跳过 `.git`／
//!      `node_modules` 等不入库目录（清单见 `SKIP_DIRS`），顶层 `script/` 整树
//!      跳过（根 `.gitignore` 排除），其下 `01-规则/script/` 仍入库故只在根层跳过。
//!      UTF-8 不可解码者与 open 抛错者（walk 与 open 之间被并发清理）均计数披露、
//!      不阻断判据。
//!   T2 弯引号配对净差（INFO，不计 FAIL）：逐文件统计 “／” 与 ‘／’ 净差，
//!      仅汇总披露——批前既有失衡（OCR 档案为主）不属本件判据。
//!
//! 文件发现口径与 Python 版相同：自仓库根递归 walk（非 `git ls-files`），
//! 目录跳过清单同源。输出行、汇总行与退出码逐项对齐；`--json` 采用 Python
//! `json.dumps(ensure_ascii=False, indent=1)` 的版式。

use anyhow::{Result, bail};
use std::fs;
use std::io::ErrorKind;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

/// 不入库工作区：与根 `.gitignore` 及 Python 版 `SKIP_DIRS` 同口径。
const SKIP_DIRS: &[&str] = &[
    ".git",
    "node_modules",
    ".venv",
    "__pycache__",
    ".workbuddy",
    ".trae",
    ".zcode",
    ".qoder",
    ".github",
    ".gitbook",
    "_tmp",
    "specs",
    "dvd6",
];

/// 顶层 `script/` 整树不入库，只在根层跳过。
const SKIP_TOPLEVEL_ONLY: &[&str] = &["script"];

/// 直角引号六码位（按码位比较，不回写字形）。
const CORNER: [char; 6] = [
    '\u{300c}', '\u{300d}', '\u{300e}', '\u{300f}', '\u{ff62}', '\u{ff63}',
];

struct Args {
    selftest: bool,
    json: bool,
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let args = parse(argv)?;
    if args.selftest {
        return selftest();
    }
    let scan = scan(root)?;
    let ok = scan.bad.is_empty();
    if args.json {
        print!("{}", json_report(&scan, root));
    } else {
        print_report(&scan, ok);
    }
    Ok(ExitCode::from(if ok { 0 } else { 1 }))
}

fn parse(argv: &[String]) -> Result<Args> {
    let mut args = Args {
        selftest: false,
        json: false,
    };
    for a in argv {
        match a.as_str() {
            "--selftest" => args.selftest = true,
            "--json" => args.json = true,
            other => bail!("未知参数：{other}"),
        }
    }
    Ok(args)
}

struct Scan {
    total: usize,
    /// (相对路径, 该文件直角引号处数)
    bad: Vec<(String, usize)>,
    undecodable: usize,
    /// (相对路径, 异常类型名)
    unreadable: Vec<(String, String)>,
    /// 弯引号失衡文件数（dq 或 sq 非零）
    t2_files: usize,
    /// 开双引号净差之和
    t2_delta: i64,
}

fn scan(root: &Path) -> Result<Scan> {
    let root_abs = std::path::absolute(root)?;
    let mut files = Vec::new();
    collect_md(&root_abs, true, &mut files);
    let mut out = Scan {
        total: 0,
        bad: Vec::new(),
        undecodable: 0,
        unreadable: Vec::new(),
        t2_files: 0,
        t2_delta: 0,
    };
    for path in files {
        out.total += 1;
        let rel = path
            .strip_prefix(&root_abs)
            .unwrap_or(&path)
            .to_string_lossy()
            .into_owned();
        let raw = match fs::read(&path) {
            Ok(b) => b,
            Err(e) => {
                out.unreadable.push((rel, error_kind_name(&e).to_string()));
                continue;
            }
        };
        let body = raw.strip_prefix(b"\xef\xbb\xbf").unwrap_or(&raw);
        let Ok(text) = std::str::from_utf8(body) else {
            out.undecodable += 1;
            continue;
        };
        let n = count_corner(text);
        if n > 0 {
            out.bad.push((rel, n));
        }
        let (dq, sq) = pair_delta(text);
        if dq != 0 || sq != 0 {
            out.t2_files += 1;
            out.t2_delta += dq;
        }
    }
    Ok(out)
}

/// 递归收集 `.md` 文件（os.walk 口径：列目录失败即忽略，不中断）。
fn collect_md(dir: &Path, top: bool, out: &mut Vec<PathBuf>) {
    let Ok(entries) = fs::read_dir(dir) else {
        return;
    };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            let name = entry.file_name();
            let name = name.to_string_lossy();
            let skip = SKIP_DIRS.contains(&name.as_ref())
                || (top && SKIP_TOPLEVEL_ONLY.contains(&name.as_ref()));
            if !skip {
                collect_md(&path, false, out);
            }
        } else if is_md(&path) {
            out.push(path);
        }
    }
}

fn is_md(path: &Path) -> bool {
    path.file_name()
        .and_then(|n| n.to_str())
        .is_some_and(|n| n.to_lowercase().ends_with(".md"))
}

fn count_corner(text: &str) -> usize {
    text.chars().filter(|c| CORNER.contains(c)).count()
}

/// 返回（“／” 净差，“／” 净差）。
fn pair_delta(text: &str) -> (i64, i64) {
    let mut dq = 0i64;
    let mut sq = 0i64;
    for c in text.chars() {
        match c {
            '\u{201c}' => dq += 1,
            '\u{201d}' => dq -= 1,
            '\u{2018}' => sq += 1,
            '\u{2019}' => sq -= 1,
            _ => {}
        }
    }
    (dq, sq)
}

/// 与 Python 异常类型名对齐（`unreadable_sample` 与 INFO 行使用）。
fn error_kind_name(e: &std::io::Error) -> &'static str {
    match e.kind() {
        ErrorKind::NotFound => "FileNotFoundError",
        ErrorKind::PermissionDenied => "PermissionError",
        ErrorKind::IsADirectory => "IsADirectoryError",
        ErrorKind::NotADirectory => "NotADirectoryError",
        _ => "OSError",
    }
}

fn print_report(scan: &Scan, ok: bool) {
    println!(
        "扫描 .md {} 个（不可解码 {}、不可读 {}）",
        scan.total,
        scan.undecodable,
        scan.unreadable.len()
    );
    for (rel, kind) in scan.unreadable.iter().take(10) {
        println!("   INFO 不可读 {rel}（{kind}，披露不阻断）");
    }
    let chars: usize = scan.bad.iter().map(|(_, n)| n).sum();
    println!(
        "T1 直角引号：{chars} 处 / {} 文件 -> {}",
        scan.bad.len(),
        if ok { "PASS" } else { "FAIL" }
    );
    for (rel, n) in scan.bad.iter().take(20) {
        println!("   FAIL {rel} ×{n}");
    }
    println!(
        "T2 弯引号净差披露（INFO）：{} 文件，开引号净差 {}",
        scan.t2_files, scan.t2_delta
    );
}

/// Python `json.dumps(..., ensure_ascii=False, indent=1)` 版式。
fn json_report(scan: &Scan, root: &Path) -> String {
    let chars: usize = scan.bad.iter().map(|(_, n)| n).sum();
    let mut s = String::from("{\n");
    s.push_str(&format!(
        " \"gate\": {},\n",
        jstr("第二十四件 audit_md_quote_glyphs")
    ));
    s.push_str(&format!(" \"root\": {},\n", jstr(&root.to_string_lossy())));
    s.push_str(&format!(" \"md_files\": {},\n", scan.total));
    s.push_str(&format!(" \"undecodable\": {},\n", scan.undecodable));
    s.push_str(&format!(" \"unreadable\": {},\n", scan.unreadable.len()));
    s.push_str(&format!(
        " \"unreadable_note\": {},\n",
        jstr(
            "INFO only：walk 与 open 之间被并发清理者计数披露，\
             不阻断判据（否则会裸抛异常、全库防线空转）"
        )
    ));
    push_pair_list(
        &mut s,
        "unreadable_sample",
        &scan.unreadable.iter().take(20).cloned().collect::<Vec<_>>(),
    );
    s.push_str(&format!(" \"T1_corner_files\": {},\n", scan.bad.len()));
    s.push_str(&format!(" \"T1_corner_chars\": {chars},\n"));
    push_num_list(
        &mut s,
        "T1_sample",
        &scan.bad.iter().take(30).cloned().collect::<Vec<_>>(),
    );
    s.push_str(&format!(
        " \"T2_pair_imbalance_files\": {},\n",
        scan.t2_files
    ));
    s.push_str(&format!(
        " \"T2_pair_imbalance_open_delta\": {},\n",
        scan.t2_delta
    ));
    s.push_str(&format!(
        " \"T2_note\": {}\n",
        jstr("INFO only：批前既有失衡（OCR 档案为主）不属本件判据，另案处置")
    ));
    s.push_str("}\n");
    s
}

fn push_pair_list(out: &mut String, key: &str, items: &[(String, String)]) {
    if items.is_empty() {
        out.push_str(&format!(" \"{key}\": [],\n"));
        return;
    }
    out.push_str(&format!(" \"{key}\": [\n"));
    for (i, (a, b)) in items.iter().enumerate() {
        out.push_str("  [\n");
        out.push_str(&format!("   {},\n", jstr(a)));
        out.push_str(&format!("   {}\n", jstr(b)));
        out.push_str(&format!(
            "  ]{}\n",
            if i + 1 == items.len() { "" } else { "," }
        ));
    }
    out.push_str(" ],\n");
}

fn push_num_list(out: &mut String, key: &str, items: &[(String, usize)]) {
    if items.is_empty() {
        out.push_str(&format!(" \"{key}\": [],\n"));
        return;
    }
    out.push_str(&format!(" \"{key}\": [\n"));
    for (i, (a, n)) in items.iter().enumerate() {
        out.push_str("  [\n");
        out.push_str(&format!("   {},\n", jstr(a)));
        out.push_str(&format!("   {n}\n"));
        out.push_str(&format!(
            "  ]{}\n",
            if i + 1 == items.len() { "" } else { "," }
        ));
    }
    out.push_str(" ],\n");
}

fn jstr(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\u{8}' => out.push_str("\\b"),
            '\u{c}' => out.push_str("\\f"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

pub(crate) fn selftest() -> Result<ExitCode> {
    let dir = std::env::temp_dir().join(format!("mdquote_selftest_{}", std::process::id()));
    let _ = fs::remove_dir_all(&dir);
    fs::create_dir_all(&dir)?;
    fs::write(dir.join("good.md"), "中文引号“成对”与‘单引’。\n")?;
    fs::write(
        dir.join("bad.md"),
        format!(
            "夹具{}直角{}与{}白双{}。\n",
            '\u{300c}', '\u{300d}', '\u{300e}', '\u{300f}'
        ),
    )?;
    // 围栏代码块内不豁免（与 Python 版一致：逐字符计数，无上下文判断）。
    fs::write(dir.join("code.md"), "```\n\u{300c}块内\u{300d}\n```\n")?;
    // 仅有开引号：T2 净差 +1，但不得阻断（INFO）。
    fs::write(dir.join("imb.md"), "失衡“\n")?;
    // 不可解码：计数披露，不计入 T1／T2。
    fs::write(dir.join("raw.md"), b"\xff\xfe")?;

    let first = scan(&dir)?;
    let n_of = |name: &str| {
        first
            .bad
            .iter()
            .find(|(r, _)| r.ends_with(name))
            .map(|(_, n)| *n)
            .unwrap_or(0)
    };
    if first.total != 5
        || n_of("bad.md") != 4
        || n_of("code.md") != 2
        || !first.unreadable.is_empty()
        || first.undecodable != 1
    {
        bail!(
            "selftest 夹具命中不符：total={} bad={:?} und={} unread={:?}",
            first.total,
            first.bad,
            first.undecodable,
            first.unreadable
        );
    }
    if first.t2_files != 1 || first.t2_delta != 1 {
        bail!(
            "selftest 弯引号净差披露不符：files={} delta={}",
            first.t2_files,
            first.t2_delta
        );
    }
    // 删去 T1 夹具后须归零（PASS），失衡与不可解码仍披露但不阻断。
    fs::remove_file(dir.join("bad.md"))?;
    fs::remove_file(dir.join("code.md"))?;
    let second = scan(&dir)?;
    if !second.bad.is_empty()
        || second.total != 3
        || second.undecodable != 1
        || second.t2_files != 1
    {
        bail!(
            "selftest 删夹具后应 PASS 且披露保留：total={} bad={:?} und={} t2={}",
            second.total,
            second.bad,
            second.undecodable,
            second.t2_files
        );
    }
    let _ = fs::remove_dir_all(&dir);
    println!(
        "[selftest] PASS（bad.md 4 处、代码块 2 处、删后归零、净差 INFO 不阻断、不可解码计数披露）"
    );
    Ok(ExitCode::SUCCESS)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn counts_all_six_corner_glyphs() {
        let text = format!(
            "{}{}{}{}{}{}",
            '\u{300c}', '\u{300d}', '\u{300e}', '\u{300f}', '\u{ff62}', '\u{ff63}'
        );
        assert_eq!(count_corner(&text), 6);
        assert_eq!(count_corner("无直角引号“弯引号”"), 0);
    }

    #[test]
    fn code_fence_is_not_exempt() {
        let text = "```\n\u{300c}代码内\u{300d}\n```\n";
        assert_eq!(count_corner(text), 2);
    }

    #[test]
    fn pair_delta_counts_both_quote_families() {
        assert_eq!(pair_delta("“a”‘b’"), (0, 0));
        assert_eq!(pair_delta("“a"), (1, 0));
        assert_eq!(pair_delta("‘b"), (0, 1));
    }

    #[test]
    fn error_kind_names_align_with_python() {
        let e = std::io::Error::from(ErrorKind::NotFound);
        assert_eq!(error_kind_name(&e), "FileNotFoundError");
        let e = std::io::Error::from(ErrorKind::PermissionDenied);
        assert_eq!(error_kind_name(&e), "PermissionError");
        let e = std::io::Error::other("x");
        assert_eq!(error_kind_name(&e), "OSError");
    }
}
