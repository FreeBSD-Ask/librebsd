//! `dbtool audit-page-budget` —— 目录页资源预算门禁（ADR-0003 §13 的执行器）。
//!
//! 判据（离线可跑，不依赖浏览器）：
//!   * B  行为层 JS gzip ≤ 50 KB（排除 gzip+base64 数据块、ui-strings 与 ld+json）；
//!   * C  CSS 扣内嵌字体 gzip ≤ 20 KB；
//!   * R  整页 raw ≤ 500 B/小节，硬顶 10 MB；
//!   * G  整页 gzip ≤ 120 B/小节，硬顶 2.5 MB（level 6）。
//!
//! DOM 元素／全节点两档（≤3.5×／≤9× 小节数）属浏览器侧抽查，不在本件判据。
//!
//! 退出码：0＝全项通过；1＝任一判据越界；2＝输入缺失或小节数为 0。
//! `--selftest` 造正负夹具（合规页须 PASS、超限页须 FAIL 且命中对应判据）。

use anyhow::{Context, Result, bail};
use flate2::Compression;
use flate2::write::GzEncoder;
use regex::Regex;
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

/// 行为层 gzip 上限（字节）。
const BEHAVIOR_GZ_MAX: usize = 50 * 1024;
/// CSS 扣字体 gzip 上限（字节）。
const CSS_GZ_MAX: usize = 20 * 1024;
/// 整页 raw 每小节字节。
const RAW_PER_SUB: usize = 500;
/// 整页 raw 硬顶。
const RAW_HARD_MAX: usize = 10 * 1024 * 1024;
/// 整页 gzip 每小节字节。
const GZ_PER_SUB: usize = 120;
/// 整页 gzip 硬顶。
const GZ_HARD_MAX: usize = 5 * 512 * 1024; // 2.5 MB

fn re_script() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?s)<script\b([^>]*)>(.*?)</script>").expect("script re"))
}

fn re_style() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?s)<style\b[^>]*>(.*?)</style>").expect("style re"))
}

fn re_base64() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"base64,[A-Za-z0-9+/=]+").expect("base64 re"))
}

fn re_sub() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?m)^  - \d+(?:\.\d+)+\s").expect("sub re"))
}

fn gz(bytes: &[u8]) -> usize {
    let mut enc = GzEncoder::new(Vec::new(), Compression::new(6));
    if enc.write_all(bytes).is_err() {
        return 0;
    }
    enc.finish().map(|v| v.len()).unwrap_or(0)
}

struct Stats {
    subs: usize,
    raw: usize,
    gz: usize,
    behavior_gz: usize,
    css_nofont_gz: usize,
}

fn measure(html: &str, subs: usize) -> Stats {
    let raw_bytes = html.as_bytes();
    let mut behavior = String::new();
    for c in re_script().captures_iter(html) {
        let attrs = c.get(1).map(|m| m.as_str()).unwrap_or("");
        let body = c.get(2).map(|m| m.as_str()).unwrap_or("");
        let is_data = attrs.contains("application/gzip+base64")
            || attrs.contains("id=\"ui-strings\"")
            || attrs.contains("application/ld+json");
        if !is_data {
            behavior.push_str(body);
        }
    }
    let css_raw: String = re_style()
        .captures_iter(html)
        .filter_map(|c| c.get(1).map(|m| m.as_str().to_string()))
        .collect();
    let css_nofont = re_base64().replace_all(&css_raw, "");
    Stats {
        subs,
        raw: raw_bytes.len(),
        gz: gz(raw_bytes),
        behavior_gz: gz(behavior.as_bytes()),
        css_nofont_gz: gz(css_nofont.as_bytes()),
    }
}

fn judge(s: &Stats) -> Vec<(&'static str, bool, String)> {
    if s.subs == 0 {
        return vec![];
    }
    let mut out = Vec::new();
    out.push((
        "B",
        s.behavior_gz <= BEHAVIOR_GZ_MAX,
        format!("行为层 gzip {} B ≤ {} B", s.behavior_gz, BEHAVIOR_GZ_MAX),
    ));
    out.push((
        "C",
        s.css_nofont_gz <= CSS_GZ_MAX,
        format!("CSS 扣字体 gzip {} B ≤ {} B", s.css_nofont_gz, CSS_GZ_MAX),
    ));
    out.push((
        "R",
        s.raw <= RAW_PER_SUB * s.subs && s.raw <= RAW_HARD_MAX,
        format!(
            "整页 raw {} B ≤ {} B（{} B/小节 × {} 小节）且 ≤ {} B",
            s.raw,
            RAW_PER_SUB * s.subs,
            s.raw / s.subs.max(1),
            s.subs,
            RAW_HARD_MAX
        ),
    ));
    out.push((
        "G",
        s.gz <= GZ_PER_SUB * s.subs && s.gz <= GZ_HARD_MAX,
        format!(
            "整页 gzip {} B ≤ {} B（{} B/小节 × {} 小节）且 ≤ {} B",
            s.gz,
            GZ_PER_SUB * s.subs,
            s.gz / s.subs.max(1),
            s.subs,
            GZ_HARD_MAX
        ),
    ));
    out
}

fn run(root: &Path) -> Result<u8> {
    let catalog = root.join("05-卷册大纲").join("目录");
    let html_path = catalog.join("index.html");
    let outline_path = catalog.join("data").join("outline.txt");
    if !html_path.is_file() || !outline_path.is_file() {
        eprintln!(
            "依赖缺失：{} 或 {}",
            html_path.display(),
            outline_path.display()
        );
        return Ok(2);
    }
    let html = fs::read_to_string(&html_path)
        .with_context(|| format!("读取失败：{}", html_path.display()))?;
    let outline = fs::read_to_string(&outline_path)
        .with_context(|| format!("读取失败：{}", outline_path.display()))?;
    let subs = re_sub().find_iter(&outline).count();
    if subs == 0 {
        eprintln!("outline.txt 未解析出小节（{subs}）");
        return Ok(2);
    }
    let s = measure(&html, subs);
    let rows = judge(&s);
    println!("{}", "=".repeat(72));
    println!("目录页资源预算门禁（ADR-0003 §13）");
    println!("{}", "=".repeat(72));
    println!("对象：{}", html_path.display());
    println!("小节数：{subs}（{}）", outline_path.display());
    let mut fails = 0;
    for (code, ok, detail) in &rows {
        println!(
            "  [{}] {}  {}",
            if *ok { "PASS" } else { "FAIL" },
            code,
            detail
        );
        if !ok {
            fails += 1;
        }
    }
    println!("{}", "-".repeat(72));
    println!("  合计 1 件／4 项，FAIL {fails} 项");
    Ok(if fails == 0 { 0 } else { 1 })
}

/// 正负夹具：合规页 PASS、超限页 FAIL 且命中 B／C／R／G。
pub(crate) fn selftest() -> Result<u8> {
    let mut fails: Vec<String> = Vec::new();
    let mut check = |name: &str, cond: bool| {
        println!("  [{}] {}", if cond { "PASS" } else { "FAIL" }, name);
        if !cond {
            fails.push(name.to_string());
        }
    };
    let ok_page = "<html><head><style>body{color:#000}</style></head><body><script>var a=1;</script><script type=\"application/gzip+base64\" id=\"opt-data-blob\">AAAA</script><script type=\"application/json\" id=\"ui-strings\">{}</script><script type=\"application/ld+json\">{}</script></body></html>";
    // 小节数取足够大，避免单节夹具被 gzip 固定开销（约 100 B）误判超限。
    let s_ok = measure(ok_page, 200);
    let rows_ok = judge(&s_ok);
    check("合规页四项全过", rows_ok.iter().all(|(_, ok, _)| *ok));
    // 不可压缩串：xorshift 伪随机可打印字符，避免周期串被 gzip 压回阈值内。
    let incompressible = |n: usize| -> String {
        let mut x: u32 = 0x1234_5678;
        (0..n)
            .map(|_| {
                x ^= x << 13;
                x ^= x >> 17;
                x ^= x << 5;
                (x % 95 + 32) as u8 as char
            })
            .collect()
    };
    let big_script = format!(
        "<html><body><script>{}</script></body></html>",
        incompressible(200 * 1024)
    );
    let s_b = measure(&big_script, 200);
    check(
        "行为层超限命中 B",
        !judge(&s_b)
            .iter()
            .find(|(c, _, _)| *c == "B")
            .map(|(_, ok, _)| *ok)
            .unwrap_or(true),
    );
    let big_css = format!(
        "<html><head><style>{}</style></head><body>a</body></html>",
        "a{content:'".to_string() + &incompressible(100 * 1024) + "'}"
    );
    let s_c = measure(&big_css, 200);
    check(
        "CSS 超限命中 C",
        !judge(&s_c)
            .iter()
            .find(|(c, _, _)| *c == "C")
            .map(|(_, ok, _)| *ok)
            .unwrap_or(true),
    );
    let big_html = "a".repeat(RAW_PER_SUB + 1);
    let s_r = measure(&big_html, 1);
    check(
        "整页 raw 超限命中 R",
        !judge(&s_r)
            .iter()
            .find(|(c, _, _)| *c == "R")
            .map(|(_, ok, _)| *ok)
            .unwrap_or(true),
    );
    let mut s_g = measure(&big_html, 1);
    s_g.raw = 100; // 只让 gzip 判据越界
    s_g.gz = GZ_PER_SUB + 1;
    check(
        "整页 gzip 超限命中 G",
        !judge(&s_g)
            .iter()
            .find(|(c, _, _)| *c == "G")
            .map(|(_, ok, _)| *ok)
            .unwrap_or(true),
    );
    if fails.is_empty() {
        println!("  ✅ 判据非空：四项均可命中");
        Ok(0)
    } else {
        eprintln!("  ❌ 判据可能为空：{}", fails.join("、"));
        Ok(1)
    }
}

pub fn run_cli(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut selftest_flag = false;
    let mut root_override: Option<PathBuf> = None;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--selftest" => selftest_flag = true,
            "--root" => {
                i += 1;
                let v = argv.get(i).context("--root 缺参数值")?;
                root_override = Some(PathBuf::from(v));
            }
            other => bail!("未知参数：{other}"),
        }
        i += 1;
    }
    if selftest_flag {
        return Ok(ExitCode::from(selftest()?));
    }
    let target = root_override.unwrap_or_else(|| root.to_path_buf());
    Ok(ExitCode::from(run(&target)?))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn data_blocks_excluded_from_behavior() {
        let page = "<script>var a=1;</script><script type=\"application/gzip+base64\" id=\"opt-data-blob\">ZZZZ</script>";
        let s = measure(page, 1);
        assert!(s.behavior_gz < 200);
    }

    #[test]
    fn base64_font_stripped() {
        let css = "a{src:url(data:font/woff2;base64,AAAA)}";
        let s = measure(&format!("<style>{css}</style>"), 1);
        assert!(s.css_nofont_gz < 100);
    }

    #[test]
    fn sub_count_regex() {
        let t = "# 第 1 卷 x\n- 1.1 a\n  - 1.1.1 b\n  - 1.1.2 c\n";
        assert_eq!(re_sub().find_iter(t).count(), 2);
    }
}
