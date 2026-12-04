//! `dbtool xref-audit` —— 第五件：目录页交叉引用悬空审计
//! （替代 `xref_audit.py`；只读）。
//!
//! 四类形制（长优先）：
//!   * A  第X卷第M章 / X卷第M章；
//!   * B1 卷X 第N章；
//!   * B2 卷X N.M（可续 `/、–—-` 接同卷节号）；
//!   * B3 卷X / 卷 N / 第X卷（裸卷引用）。
//!
//! 历史层引用（前后 25 字符含历史词，或 8 字符内 `；`＋引用序列）豁免。
//!
//! 退出码：0 无悬空；1 有悬空。`--selftest` 负向夹具双向验证。

use anyhow::Result;
use regex::Regex;
use std::collections::{HashMap, HashSet};
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

fn cn_num() -> &'static HashMap<&'static str, i64> {
    static M: OnceLock<HashMap<&'static str, i64>> = OnceLock::new();
    M.get_or_init(|| {
        let mut m = HashMap::new();
        let pairs = [
            ("一", 1),
            ("二", 2),
            ("三", 3),
            ("四", 4),
            ("五", 5),
            ("六", 6),
            ("七", 7),
            ("八", 8),
            ("九", 9),
            ("十", 10),
            ("十一", 11),
            ("十二", 12),
            ("十三", 13),
            ("十四", 14),
            ("十五", 15),
            ("十六", 16),
            ("十七", 17),
            ("十八", 18),
            ("十九", 19),
            ("二十", 20),
            ("二十一", 21),
            ("二十二", 22),
            ("二十三", 23),
            ("二十四", 24),
            ("二十五", 25),
            ("二十六", 26),
            ("二十七", 27),
            ("二十八", 28),
            ("二十九", 29),
            ("三十", 30),
            ("三十一", 31),
            ("三十二", 32),
            ("三十三", 33),
            ("三十四", 34),
            ("三十五", 35),
            ("三十六", 36),
            ("三十七", 37),
            ("三十八", 38),
            ("三十九", 39),
            ("四十", 40),
            ("四十一", 41),
            ("四十二", 42),
            ("四十三", 43),
            ("四十四", 44),
            ("四十五", 45),
            ("四十六", 46),
            ("四十七", 47),
            ("四十八", 48),
            ("四十九", 49),
            ("五十", 50),
            ("五十一", 51),
            ("五十二", 52),
            ("五十三", 53),
            ("五十四", 54),
            ("五十五", 55),
            ("五十六", 56),
            ("五十七", 57),
            ("五十八", 58),
            ("五十九", 59),
            ("六十", 60),
            ("六十一", 61),
        ];
        for (k, v) in pairs {
            m.insert(k, v);
        }
        m
    })
}

fn cn2int(s: &str) -> Option<i64> {
    if !s.is_empty() && s.chars().all(|c| c.is_ascii_digit()) {
        return s.parse().ok();
    }
    cn_num().get(s).copied()
}

fn num_cn() -> &'static str {
    r"[\d零一二三四五六七八九十]{1,3}"
}

fn pat() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        let n = num_cn();
        let s = format!(
            r"第?\s*(?P<a>{n})\s*卷\s*第\s*(?P<ach>\d{{1,3}})\s*章|卷\s*(?P<b1>{n})\s*第\s*(?P<b1ch>\d{{1,3}})\s*章|卷\s*(?P<b2>{n})\s*(?P<b2ch>\d{{1,3}})\.(?P<b2sec>\d{{1,3}})|卷\s*(?P<c>{n})|第\s*(?P<e>{n})\s*卷"
        );
        Regex::new(&s).expect("PAT")
    })
}

fn cont_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"\s*[/、–—-]\s*(\d{1,3})\.(\d{1,3})").expect("CONT"))
}

fn hist_pat() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"迁入|迁出|并入|归卷|自原|自第|自卷|移入|待考|历史层|冻结基准|改指|拆卷|已撤|旧大纲-20261023|05-卷册大纲|重构大纲书目述评|陈旧卷号")
            .expect("HIST")
    })
}

fn hist_seq() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"；\s*(?:第\s*)?[\d零一二三四五六七八九十]{1,3}\s*卷|卷\s*[0-9一二三四五六七八九十]{1,3}\s*；")
            .expect("HIST_SEQ")
    })
}

fn tag_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"<[^>]+>").expect("tag"))
}

fn src_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r#"(?s)<span class="src">(.*?)</span>"#).expect("src"))
}

fn ch_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r#"id="vol-\d+-ch-(\d+)""#).expect("ch"))
}

fn sn_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r#"<span class="sec-num">([\d.]+)</span>"#).expect("sec-num"))
}

fn strip_tags(s: &str) -> String {
    tag_re()
        .replace_all(s, "")
        .replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&nbsp;", " ")
}

fn char_slice(s: &str, from: usize, to: usize) -> String {
    let chars: Vec<char> = s.chars().collect();
    let start = from.min(chars.len());
    let end = to.min(chars.len());
    chars[start..end].iter().collect()
}

fn is_hist(t: &str, s0: usize, s1: usize) -> bool {
    // s0/s1 为字符索引（Python 语义）。
    let chars: Vec<char> = t.chars().collect();
    let pre: String = chars[s0.saturating_sub(25)..s0.min(chars.len())]
        .iter()
        .collect();
    let post = char_slice(t, s1, s1 + 25);
    let pre8: String = chars[s0.saturating_sub(8)..s0.min(chars.len())]
        .iter()
        .collect();
    let post8 = char_slice(t, s1, s1 + 8);
    hist_pat().is_match(&pre)
        || hist_pat().is_match(&post)
        || hist_seq().is_match(&pre8)
        || hist_seq().is_match(&post8)
}

struct Maps {
    vol_ch: HashMap<i64, HashSet<i64>>,
    vol_sec: HashMap<(i64, i64), HashSet<i64>>,
    maxch: HashMap<i64, i64>,
}

fn build_maps(d: &str) -> Maps {
    let mut vol_ch: HashMap<i64, HashSet<i64>> = HashMap::new();
    let mut vol_sec: HashMap<(i64, i64), HashSet<i64>> = HashMap::new();
    let heads: Vec<(usize, i64)> = Regex::new(r#"<section class="doc-block" id="vol-(\d+)""#)
        .unwrap()
        .captures_iter(d)
        .filter_map(|c| {
            let m = c.get(0)?;
            let v = c.get(1)?.as_str().parse().ok()?;
            Some((m.start(), v))
        })
        .collect();
    for (i, (pos, vid)) in heads.iter().enumerate() {
        let s = *pos;
        let e = heads.get(i + 1).map(|(p, _)| *p).unwrap_or(d.len());
        let seg = &d[s..e];
        let chs: HashSet<i64> = ch_re()
            .captures_iter(seg)
            .filter_map(|c| c.get(1)?.as_str().parse().ok())
            .collect();
        vol_ch.insert(*vid, chs.clone());
        let chap_re = Regex::new(&format!(
            r#"<h3 class="chapter" id="vol-{}-ch-(\d+)">"#,
            vid
        ))
        .unwrap();
        let chap_heads: Vec<(usize, i64)> = chap_re
            .captures_iter(seg)
            .filter_map(|c| {
                let m = c.get(0)?;
                let cno = c.get(1)?.as_str().parse().ok()?;
                Some((m.end(), cno))
            })
            .collect();
        for (j, (cpos, cno)) in chap_heads.iter().enumerate() {
            let ce = chap_heads.get(j + 1).map(|(p, _)| *p).unwrap_or(seg.len());
            let cpos_ch = seg[..*cpos].chars().count();
            let ce_ch = seg[..ce].chars().count();
            let area = char_slice(seg, cpos_ch, ce_ch);
            let mut secs = HashSet::new();
            for c in sn_re().captures_iter(&area) {
                let y = c.get(1).map(|m| m.as_str()).unwrap_or("");
                if y.matches('.').count() == 1 {
                    if let Some(part) = y.split('.').nth(1) {
                        if let Ok(n) = part.parse() {
                            secs.insert(n);
                        }
                    }
                }
            }
            vol_sec.insert((*vid, *cno), secs);
        }
    }
    let maxch = vol_ch
        .iter()
        .map(|(v, c)| (*v, c.iter().copied().max().unwrap_or(0)))
        .collect();
    Maps {
        vol_ch,
        vol_sec,
        maxch,
    }
}

fn check(v: Option<i64>, c: Option<i64>, sec: Option<i64>, m: &Maps) -> Option<String> {
    let v = v?;
    if !m.vol_ch.contains_key(&v) {
        return Some("卷不存在".to_string());
    }
    if let Some(c) = c {
        let max = *m.maxch.get(&v).unwrap_or(&0);
        if c > max {
            return Some(format!("章越界（该卷仅 {max} 章）"));
        }
        if !m.vol_ch.get(&v).map(|s| s.contains(&c)).unwrap_or(false) {
            return Some("章号缺失".to_string());
        }
        if let Some(sec) = sec {
            let set = m.vol_sec.get(&(v, c));
            if !set.map(|s| s.contains(&sec)).unwrap_or(false) {
                let n = set.map(|s| s.len()).unwrap_or(0);
                return Some(format!("节号缺失（该章仅 {n} 节）"));
            }
        }
    }
    None
}

struct Bad {
    form: String,
    v: Option<i64>,
    c: Option<i64>,
    sec: Option<i64>,
    why: String,
    ctx: String,
}

fn run_gate(d: &str, selftest: bool) -> i32 {
    let maps = build_maps(d);
    let mut form_stat: [i64; 4] = [0, 0, 0, 0];
    let mut bad_stat: [i64; 4] = [0, 0, 0, 0];
    let form_idx = |f: &str| match f {
        "A" => 0,
        "B1" => 1,
        "B2" => 2,
        _ => 3,
    };
    let mut bad_div: Vec<Bad> = Vec::new();
    let mut hist_refs = 0i64;
    let mut div_ok = 0i64;

    for sm in src_re().captures_iter(d) {
        let raw = sm.get(1).map(|m| m.as_str()).unwrap_or("");
        let t = strip_tags(raw);
        let tchars: Vec<char> = t.chars().collect();
        for caps in pat().captures_iter(&t) {
            let Some(whole) = caps.get(0) else { continue };
            let (form, vch) = if caps.name("a").is_some() {
                ("A", caps.name("a").map(|m| m.as_str()).unwrap_or(""))
            } else if caps.name("b1").is_some() {
                ("B1", caps.name("b1").map(|m| m.as_str()).unwrap_or(""))
            } else if caps.name("b2").is_some() {
                ("B2", caps.name("b2").map(|m| m.as_str()).unwrap_or(""))
            } else if caps.name("c").is_some() {
                ("B3", caps.name("c").map(|m| m.as_str()).unwrap_or(""))
            } else {
                ("B3", caps.name("e").map(|m| m.as_str()).unwrap_or(""))
            };
            // 手工复刻 Python 负面环视：卷起首形制前一字符不得属 NOTBARE。
            if form != "A" && !whole.as_str().starts_with('第') {
                let start_char = t[..whole.start()].chars().count();
                if start_char > 0 {
                    let prev = tchars[start_char - 1];
                    if "本该全各诸同每某两双多前上此彼其".contains(prev) {
                        continue;
                    }
                }
            }
            let (v, c, sec) = if form == "A" {
                (
                    cn2int(vch),
                    caps.name("ach").and_then(|m| m.as_str().parse().ok()),
                    None,
                )
            } else if form == "B1" {
                (
                    cn2int(vch),
                    caps.name("b1ch").and_then(|m| m.as_str().parse().ok()),
                    None,
                )
            } else if form == "B2" {
                (
                    cn2int(vch),
                    caps.name("b2ch").and_then(|m| m.as_str().parse().ok()),
                    caps.name("b2sec").and_then(|m| m.as_str().parse().ok()),
                )
            } else {
                (cn2int(vch), None, None)
            };
            let start_c = t[..whole.start()].chars().count();
            let end_c = t[..whole.end()].chars().count();
            form_stat[form_idx(form)] += 1;
            if is_hist(&t, start_c, end_c) {
                hist_refs += 1;
                continue;
            }
            match check(v, c, sec, &maps) {
                None => div_ok += 1,
                Some(why) => {
                    bad_stat[form_idx(form)] += 1;
                    let from = start_c.saturating_sub(30);
                    let ctx = char_slice(&t, from, end_c + 30);
                    bad_div.push(Bad {
                        form: form.to_string(),
                        v,
                        c,
                        sec,
                        why,
                        ctx,
                    });
                }
            }
            if form == "B2" {
                let mut p = end_c;
                loop {
                    let rest: String = tchars[p.min(tchars.len())..].iter().collect();
                    let Some(cm) = cont_re().captures(&rest) else {
                        break;
                    };
                    let m0 = cm.get(0).unwrap();
                    if m0.start() != 0 {
                        break;
                    }
                    let c2: i64 = cm.get(1).and_then(|m| m.as_str().parse().ok()).unwrap_or(0);
                    let s2: i64 = cm.get(2).and_then(|m| m.as_str().parse().ok()).unwrap_or(0);
                    let cm_end = rest[..m0.end()].chars().count();
                    if !is_hist(&t, start_c, p + cm_end) {
                        match check(v, Some(c2), Some(s2), &maps) {
                            None => div_ok += 1,
                            Some(why2) => {
                                bad_stat[2] += 1;
                                let from = start_c.saturating_sub(30);
                                bad_div.push(Bad {
                                    form: "B2续".to_string(),
                                    v,
                                    c: Some(c2),
                                    sec: Some(s2),
                                    why: why2,
                                    ctx: char_slice(&t, from, p + cm_end + 30),
                                });
                            }
                        }
                    }
                    form_stat[2] += 1;
                    p += cm_end;
                }
            }
        }
    }

    println!(
        "形制命中：A={}  B1={}  B2={}  B3={}",
        form_stat[0], form_stat[1], form_stat[2], form_stat[3]
    );
    println!("历史层引用（豁免）: {hist_refs}");
    println!("分工注有效: {div_ok}");
    let stats = ["A", "B1", "B2", "B3"]
        .iter()
        .enumerate()
        .filter(|(i, _)| bad_stat[*i] > 0)
        .map(|(i, k)| format!("{k}={}", bad_stat[i]))
        .collect::<Vec<_>>()
        .join(" ");
    let extra = if bad_div.is_empty() {
        String::new()
    } else {
        format!("（{stats}）")
    };
    println!("分工注悬空: {} {}", bad_div.len(), extra);
    for b in &bad_div {
        let mut loc = match b.v {
            Some(v) => format!("卷{v}"),
            None => "卷（未解析）".to_string(),
        };
        if let Some(c) = b.c {
            loc.push_str(&format!(" 第{c}章"));
        }
        if let Some(sec) = b.sec {
            if let Some(c) = b.c {
                loc.push_str(&format!(" {c}.{sec}"));
            }
        }
        println!("\n[悬空分工注] {loc} 形制{}：{}", b.form, b.why);
        println!("    ...{}...", b.ctx);
    }
    println!(
        "门禁结论：分工注悬空 {} 处{}",
        bad_div.len(),
        if bad_div.is_empty() {
            "，PASS"
        } else {
            "，FAIL"
        }
    );

    if selftest {
        let ctx_all: Vec<&str> = bad_div.iter().map(|b| b.ctx.as_str()).collect();
        let ok_exempt = !ctx_all.iter().any(|c| c.contains("冻结基准"));
        let ok_pos = bad_div.len() == 3;
        println!(
            "自检·夹具1（冻结基准语境须豁免）: {}",
            if ok_exempt { "PASS" } else { "FAIL" }
        );
        println!(
            "自检·夹具2—4（真悬空须 3 处全数报出）: {}",
            if ok_pos {
                "PASS".to_string()
            } else {
                format!("FAIL（实报 {} 处）", bad_div.len())
            }
        );
        println!(
            "自检结论： {}",
            if ok_exempt && ok_pos { "PASS" } else { "FAIL" }
        );
        return if ok_exempt && ok_pos { 0 } else { 1 };
    }
    if bad_div.is_empty() { 0 } else { 1 }
}

fn selftest_fixture() -> &'static str {
    r#"<section class="doc-block" id="vol-1"><h3 class="chapter" id="vol-1-ch-1">t</h3><ul class="sections"><span class="sec-num">1.1</span></ul></section><span class="src">章号沿用冻结基准（12 卷 181 章）旧第 09 卷第 71 章；现行体系对应本卷第 2 章。</span><span class="src">〔分工·迁移：卷 999 分工〕</span><span class="src">与第 1 卷第 9 章分工</span><span class="src">〔分工·迁移：卷 888 分工〕</span>"#
}

pub fn run(root: &Path, file: Option<&str>, selftest: bool) -> Result<ExitCode> {
    if selftest {
        return Ok(ExitCode::from(run_gate(selftest_fixture(), true) as u8));
    }
    let path: PathBuf = match file {
        Some(f) => {
            let pb = PathBuf::from(f);
            if pb.is_absolute() { pb } else { root.join(pb) }
        }
        None => root.join("05-卷册大纲/目录/index.html"),
    }
    .components()
    .collect();
    let html = std::fs::read_to_string(&path)?;
    Ok(ExitCode::from(run_gate(&html, false) as u8))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cn_numbers() {
        assert_eq!(cn2int("44"), Some(44));
        assert_eq!(cn2int("四十四"), Some(44));
        assert_eq!(cn2int("六十一"), Some(61));
        assert_eq!(cn2int("甲"), None);
    }

    #[test]
    fn tags_stripped() {
        assert_eq!(strip_tags("<b>x</b>&amp;y"), "x&y");
    }
}
