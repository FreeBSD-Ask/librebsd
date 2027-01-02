//! `dbtool audit-mirror-ingest` —— 第二十五件门禁：大纲树根级派生件入库白名单校验
//! （替代 `audit_mirror_ingest.py`；只读，selftest 在 `script/` 下建临时夹具）。
//!
//! 对象：`05-卷册大纲/` 根级三件派生权威件（`SUMMARY.md`／`chapter_keywords.json`／
//! `theme_index.json`）。判据：
//!   * E1 存在：文件在磁盘上存在；
//!   * E2 已跟踪：`git ls-files --error-unmatch` 命中；
//!   * E3 未被忽略：`git check-ignore -v --no-index` 命中模式不是否定式（`!` 开头；
//!     `-v` 在仅否定式命中时也返回 0，故须解析模式首字符）；
//!   * E4 不在忽略清单：`git status --porcelain --ignored -z` 中不被 `!!` 条目覆盖
//!     （整体忽略的父目录条目按前缀归属）。
//!
//! 退出码：0＝全部通过；1＝任一判据失败；2＝git 不可用／自身异常。
//! `--list` 打印三件四项状态；`--selftest` 判据非空（夹具命中 E1／E2／E3／E4）。
#![expect(
    clippy::print_stdout,
    clippy::print_stderr,
    reason = "CLI 工具正常输出"
)]

use anyhow::{Context, Result, bail};
use std::fs;
use std::path::Path;
use std::process::{Command, ExitCode};

const ROOT_DIR: &str = "05-卷册大纲";
const TARGETS: [&str; 3] = ["SUMMARY.md", "chapter_keywords.json", "theme_index.json"];
const SELFTEST_REL: &str = "script/_mirror_ingest_selftest";

fn git(args: &[&str], root: &Path) -> Result<std::process::Output> {
    Command::new(exe_resolve::resolve("git"))
        .args(args)
        .current_dir(root)
        .output()
        .with_context(|| format!("执行 git {} 失败", args.join(" ")))
}

fn code_text(code: &str) -> &'static str {
    match code {
        "E1" => "文件不存在",
        "E2" => "未被 git 跟踪",
        "E3" => "被 .gitignore 命中",
        "E4" => "出现在 git status --ignored 的忽略清单",
        _ => "",
    }
}

#[derive(Default)]
struct State {
    path: String,
    exists: bool,
    tracked: bool,
    ignored: bool,
    ignore_rule: String,
    status_ignored: bool,
    fails: Vec<&'static str>,
}

fn inspect(root: &Path, rel: &str) -> Result<State> {
    let mut st = State {
        path: rel.to_string(),
        exists: root.join(rel).exists(),
        ..State::default()
    };

    let r = git(&["ls-files", "--error-unmatch", "--", rel], root)?;
    st.tracked = r.status.success();
    if !st.exists {
        st.fails.push("E1");
    }
    if !st.tracked {
        st.fails.push("E2");
    }

    let r = git(&["check-ignore", "-v", "--no-index", "--", rel], root)?;
    let out = String::from_utf8_lossy(&r.stdout).trim().to_string();
    let rule = out.split('\t').next().unwrap_or("").to_string();
    let pattern = if rule.matches(':').count() >= 2 {
        rule.splitn(3, ':').nth(2).unwrap_or("").to_string()
    } else {
        String::new()
    };
    if !out.is_empty() && !pattern.starts_with('!') {
        st.ignored = true;
        st.ignore_rule = rule;
        st.fails.push("E3");
    }

    let r = git(
        &["status", "--porcelain", "--ignored", "-z", "--", rel],
        root,
    )?;
    for ent in r.stdout.split(|b| *b == 0) {
        if ent.is_empty() {
            continue;
        }
        let line = String::from_utf8_lossy(ent);
        if line.len() < 3 {
            continue;
        }
        let code = &line[..2];
        let path = &line[3..];
        let covered = rel == path.trim_end_matches('/') || {
            let mut prefix = path.trim_end_matches('/').to_string();
            prefix.push('/');
            rel.starts_with(&prefix)
        };
        if code == "!!" && covered {
            st.status_ignored = true;
            break;
        }
    }
    if st.status_ignored {
        st.fails.push("E4");
    }
    Ok(st)
}

fn line_of(st: &State) -> String {
    format!(
        "  {} {:<24} 存在={} 跟踪={} 忽略={} 忽略清单={}{}",
        if st.fails.is_empty() { "PASS" } else { "FAIL" },
        st.path.rsplit('/').next().unwrap_or(&st.path),
        if st.exists { "Y" } else { "N" },
        if st.tracked { "Y" } else { "N" },
        if st.ignored { "Y" } else { "N" },
        if st.status_ignored { "Y" } else { "N" },
        if st.ignore_rule.is_empty() {
            String::new()
        } else {
            format!("（规则 {}）", st.ignore_rule)
        }
    )
}

fn targets(root: &Path) -> Result<Vec<State>> {
    let mut v = Vec::new();
    for name in TARGETS {
        v.push(inspect(root, &format!("{ROOT_DIR}/{name}"))?);
    }
    Ok(v)
}

fn cmd_check(root: &Path) -> Result<ExitCode> {
    println!("{}", "=".repeat(72));
    println!("大纲树根级派生件入库白名单校验（第二十五件）");
    println!("{}", "=".repeat(72));
    let mut fails = 0usize;
    for st in targets(root)? {
        println!("{}", line_of(&st));
        for code in &st.fails {
            println!("        [{}] {}", code, code_text(code));
        }
        fails += st.fails.len();
    }
    println!("{}", "-".repeat(72));
    println!("  合计 {} 件，失败判据 {} 项", TARGETS.len(), fails);
    if fails > 0 {
        println!(
            "  处置：根级 JSON 须保留 `.gitignore` 白名单 `!{ROOT_DIR}/chapter_keywords.json` 与 `!{ROOT_DIR}/theme_index.json`；重生成后未跟进者以 `git add -f` 补入并跑本件复核"
        );
        return Ok(ExitCode::from(1));
    }
    Ok(ExitCode::from(0))
}

fn cmd_list(root: &Path) -> Result<ExitCode> {
    for st in targets(root)? {
        println!("{}", line_of(&st));
    }
    Ok(ExitCode::from(0))
}

fn cmd_selftest(root: &Path) -> Result<ExitCode> {
    let fix = root.join(SELFTEST_REL);
    let _ = fs::remove_dir_all(&fix);
    fs::create_dir_all(&fix)?;
    fs::write(fix.join("ignored.json"), "{\"fixture\": 1}\n")?;
    fs::write(fix.join("untracked.md"), "# fixture\n")?;

    let cases: [(&str, String, &[&str]); 3] = [
        (
            "F1 存在但被忽略（未跟踪）",
            format!("{SELFTEST_REL}/ignored.json"),
            &["E2", "E3", "E4"],
        ),
        (
            "F2 未被跟踪",
            format!("{SELFTEST_REL}/untracked.md"),
            &["E2"],
        ),
        (
            "F3 文件不存在",
            format!("{SELFTEST_REL}/absent.json"),
            &["E1"],
        ),
    ];
    let mut ok = true;
    println!("{}", "=".repeat(72));
    println!("判据非空自检：夹具须命中 E1／E2／E3／E4（预期 FAIL）");
    println!("{}", "=".repeat(72));
    for (title, rel, expect) in &cases {
        let st = inspect(root, rel)?;
        let hit = expect.iter().all(|e| st.fails.contains(e));
        ok = ok && hit;
        println!("  [{}] {}", if hit { "PASS" } else { "FAIL" }, title);
        let mut got: Vec<String> = st.fails.iter().map(|s| (*s).to_string()).collect();
        got.sort();
        let py_list = |xs: &[String]| {
            format!(
                "[{}]",
                xs.iter()
                    .map(|x| format!("'{x}'"))
                    .collect::<Vec<_>>()
                    .join(", ")
            )
        };
        let expect_list: Vec<String> = expect.iter().map(|s| (*s).to_string()).collect();
        println!(
            "           期望 {}；实际 {}",
            py_list(&expect_list),
            if got.is_empty() {
                "空".to_string()
            } else {
                py_list(&got)
            }
        );
        if !st.ignore_rule.is_empty() {
            println!("           规则 {}", st.ignore_rule);
        }
    }

    println!("{}", "-".repeat(72));
    println!("正常仓库：根级三件须四项全过（预期 PASS）");
    let mut clean = true;
    for st in targets(root)? {
        println!("{}", line_of(&st));
        clean = clean && st.fails.is_empty();
    }
    ok = ok && clean;

    println!("{}", "-".repeat(72));
    let _ = fs::remove_dir_all(&fix);
    if ok {
        println!("  ✅ 判据非空：E1／E2／E3／E4 均被夹具实测命中，根级三件全过");
        return Ok(ExitCode::from(0));
    }
    eprintln!("  ❌ 判据可能为空或镜像未达标");
    Ok(ExitCode::from(1))
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut list = false;
    let mut selftest = false;
    let mut check = false;
    for a in argv {
        match a.as_str() {
            "--list" => list = true,
            "--selftest" => selftest = true,
            "--check" => check = true,
            other => bail!("未知参数：{other}"),
        }
    }
    let _ = check;
    match git(&["--version"], root) {
        Ok(o) if o.status.success() => {}
        _ => {
            eprintln!("依赖缺失：git 不可用");
            return Ok(ExitCode::from(2));
        }
    }
    if selftest {
        return cmd_selftest(root);
    }
    if list {
        return cmd_list(root);
    }
    cmd_check(root)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn line_width_and_codes() {
        let st = State {
            path: "05-卷册大纲/SUMMARY.md".to_string(),
            exists: true,
            tracked: true,
            ignored: false,
            ignore_rule: String::new(),
            status_ignored: false,
            fails: vec![],
        };
        let l = line_of(&st);
        assert!(l.starts_with("  PASS SUMMARY.md"));
        assert!(l.contains("存在=Y 跟踪=Y 忽略=N 忽略清单=N"));
        assert_eq!(code_text("E1"), "文件不存在");
    }
}
