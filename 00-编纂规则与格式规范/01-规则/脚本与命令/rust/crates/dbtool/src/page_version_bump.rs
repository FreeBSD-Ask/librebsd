//! `dbtool audit-page-version-bump` —— 第十八件：页面版本号递增兜底门禁
//! （替代 `audit_page_version_bump.py`；只读）。
//!
//! 以 git 为参照：`HEAD` 版 `05-卷册大纲/目录/index.html` vs 工作区同件——
//! 口径三元组（`N 卷 N 章 N 节`）或注数（`class="src"` 计数）发生变化、而页面
//! 版本号未变 → FAIL（提示本批须刷新版本时间戳）。版本号支持时间戳新形
//! `YYYY.MM.DD-HH:MM` 与过渡期旧形 `X.Y.Z`。
//!
//! 退出码：0＝PASS 或 SKIP（无 git HEAD 参照）；1＝FAIL；2＝自身异常。
//! `--selftest` 判据非空（未刷新须 FAIL／已刷新 PASS／双形态提取器）。

use anyhow::{Context, Result, bail};
use regex::Regex;
use std::fs;
use std::path::Path;
use std::process::{Command, ExitCode};
use std::sync::OnceLock;

const REL: &str = "05-卷册大纲/目录/index.html";

fn ver_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r#"class="page-version"[^>]*>(\d{4}\.\d{2}\.\d{2}-\d{2}:\d{2}|\d+\.\d+\.\d+)<"#)
            .expect("version regex")
    })
}

fn metric_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(\d+ 卷 \d+ 章 \d+ 节)").expect("metric regex"))
}

#[derive(Clone, Debug, PartialEq, Eq)]
struct Extracted {
    ver: Option<String>,
    metric: Option<String>,
    notes: usize,
}

fn extract(text: &str) -> Extracted {
    let ver = ver_re()
        .captures(text)
        .and_then(|c| c.get(1))
        .map(|m| m.as_str().to_string());
    let metric = metric_re()
        .captures(text)
        .and_then(|c| c.get(1))
        .map(|m| m.as_str().to_string());
    Extracted {
        ver,
        metric,
        notes: text.matches("class=\"src\"").count(),
    }
}

/// 返回 (ok, reason)。
fn judge(old: &Extracted, new: &Extracted) -> (bool, String) {
    let (Some(nv), Some(nm)) = (new.ver.as_deref(), new.metric.as_deref()) else {
        return (false, "版本号或口径串缺失".to_string());
    };
    let om = old.metric.as_deref().unwrap_or("None");
    let ov = old.ver.as_deref().unwrap_or("None");
    let changed = old.metric != new.metric || old.notes != new.notes;
    if changed && new.ver == old.ver {
        return (
            false,
            format!(
                "结构/注数已变（口径 {}→{}，注 {}→{}）而版本号未递增（仍 {}）",
                om, nm, old.notes, new.notes, nv
            ),
        );
    }
    if !changed && new.ver != old.ver {
        return (
            true,
            format!("版本号已递增 {}→{}（无结构变化——允许，如校准批）", ov, nv),
        );
    }
    (
        true,
        format!("一致（口径 {}／注 {}／版本 {}）", nm, new.notes, nv),
    )
}

fn head_text(root: &Path) -> Option<String> {
    let out = Command::new(exe_resolve::resolve("git"))
        .args(["show", &format!("HEAD:{REL}")])
        .current_dir(root)
        .output()
        .ok()?;
    if !out.status.success() {
        return None;
    }
    Some(String::from_utf8_lossy(&out.stdout).into_owned())
}

pub(crate) fn selftest() -> ExitCode {
    let old = Extracted {
        ver: Some("3.0.20".to_string()),
        metric: Some("65 卷 469 章 3467 节".to_string()),
        notes: 1194,
    };
    let new_bad = Extracted {
        ver: Some("3.0.20".to_string()),
        metric: Some("65 卷 470 章 3467 节".to_string()),
        notes: 1194,
    };
    let new_ok = Extracted {
        ver: Some("2026.10.10-14:28".to_string()),
        metric: Some("65 卷 470 章 3467 节".to_string()),
        notes: 1195,
    };
    let (ok1, _) = judge(&old, &new_bad);
    let (ok2, _) = judge(&old, &new_ok);
    let t_old = "<span class=\"page-version\" title=\"x\">3.0.20</span> 统计：65 卷 469 章 3467 节";
    let t_new = "<span class=\"page-version\" title=\"x\">2026.10.10-14:28</span> 统计：65 卷 470 章 3467 节";
    let eo = extract(t_old);
    let en = extract(t_new);
    let pass = !ok1
        && ok2
        && eo.ver.as_deref() == Some("3.0.20")
        && eo.metric.as_deref() == Some("65 卷 469 章 3467 节")
        && en.ver.as_deref() == Some("2026.10.10-14:28")
        && en.metric.as_deref() == Some("65 卷 470 章 3467 节");
    if !pass {
        eprintln!("第十八件 --selftest：FAIL（judge／extract 夹具未按预期）");
        return ExitCode::from(1);
    }
    println!(
        "第十八件 --selftest：PASS（未刷新须 FAIL／已刷新 PASS／旧形与时间戳双形态提取器正确）"
    );
    ExitCode::from(0)
}

fn run_gate(root: &Path) -> Result<ExitCode> {
    let Some(h) = head_text(root) else {
        println!("第十八件：SKIP（无 git HEAD 参照——首次提交或非 git 环境）");
        return Ok(ExitCode::from(0));
    };
    let old = extract(&h);
    let path = root.join(REL);
    let text =
        fs::read_to_string(&path).with_context(|| format!("读取失败：{}", path.display()))?;
    let new = extract(&text);
    let (ok, reason) = judge(&old, &new);
    if !ok {
        eprintln!("第十八件：FAIL——{reason}");
        return Ok(ExitCode::from(1));
    }
    println!("第十八件：PASS——{reason}");
    Ok(ExitCode::from(0))
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut selftest_flag = false;
    for a in argv {
        match a.as_str() {
            "--selftest" => selftest_flag = true,
            other => bail!("未知参数：{other}"),
        }
    }
    if selftest_flag {
        return Ok(selftest());
    }
    run_gate(root)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn extract_and_judge() {
        let t_old =
            "<span class=\"page-version\" title=\"x\">3.0.20</span> 统计：65 卷 469 章 3467 节";
        let t_new = "<span class=\"page-version\" title=\"x\">2026.10.10-14:28</span> 统计：65 卷 470 章 3467 节";
        let eo = extract(t_old);
        let en = extract(t_new);
        assert_eq!(eo.ver.as_deref(), Some("3.0.20"));
        assert_eq!(en.ver.as_deref(), Some("2026.10.10-14:28"));
        let same_bad = Extracted {
            ver: eo.ver.clone(),
            metric: Some("65 卷 470 章 3467 节".to_string()),
            notes: eo.notes,
        };
        assert!(!judge(&eo, &same_bad).0);
    }
}
