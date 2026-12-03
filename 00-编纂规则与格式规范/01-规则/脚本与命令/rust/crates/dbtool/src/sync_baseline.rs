//! `dbtool sync-baseline` —— 第二件：05-卷册大纲/目录口径同步
//! （替代 `sync_refactor2026_baseline.py`；只读或仅重写标记块）。
//!
//! `index.html` 页首 `doc-metrics` 为唯一权威口径。本件检测五维漂移：
//!   * 维度一 口径三元组／四元组（标记块内 drift、现在时态 stale、历史豁免）；
//!   * 维度四 present-stale-blind（INFO，只报不改判定）；
//!   * 维度二 ref-stale（指向已归档目录文件且无归档标注）；
//!   * 维度三 pending-stale（未消解 ⬜ 待填单元格）；
//!   * 维度五 dm-stale（doc-metrics 附近独立数字形旧口径）；
//!
//! 另校验 index.html JSON-LD 口径与 92 号文 frontmatter 口径。
//!
//! `--check` 检测（默认）；`--sync` 仅重写标记块内基准行与 BEGIN 日期戳；
//! `--list` 打印权威基准；`--selftest` 负向夹具；`--verbose` 列出全部豁免命中。

use anyhow::Result;
use chrono::Local;
use regex::Regex;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

fn begin_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"^\s*<!--\s*BEGIN 口径基准（脚本自动维护[^>]*?）\s*-->\s*$").expect("BEGIN")
    })
}

fn end_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"^\s*<!--\s*END 口径基准（脚本自动维护）\s*-->\s*$").expect("END")
    })
}

fn quad_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(
            r"(\d{1,3})\s*卷\s*(\d{1,4})\s*章(?:\s*([\d, ]{2,9})\s*节)(?:\s*([\d, ]{1,9})\s*小节)?",
        )
        .expect("QUAD")
    })
}

fn present_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"(适用范围|本书全部|全书全部|现行大纲目录|现行目录|当前大纲)").expect("PRESENT")
    })
}

fn present_extra_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(现行口径|现行基准|当前口径)").expect("PRESENT_EXTRA"))
}

fn other_base_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(
            r"(磁盘实况|冻结基准|数据基线|旧\s*\d+\s*卷|12\s*卷\s*181|19\s*卷\s*355|355\s*章口径)",
        )
        .expect("OTHER_BASE")
    })
}

fn dm_standalone_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"doc-metrics[^。\n]{0,32}?(?P<num>\d{1,4})\s*(?P<unit>[卷章节])").expect("DM")
    })
}

fn hist_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"(修订（|已同步|数据基线|→|已归档|已被取代|取代并归档|历史记录|演进为|口径由|下称「目录页」)")
            .expect("HIST")
    })
}

fn archived_ref_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"大纲目录-12卷\.md|S-me目录预览|S-me\.md").expect("ARCHIVED"))
}

fn archive_noted_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"(已归档|已被取代|取代并归档|归档于|已自本目录|被本目录|随.*归档|原指向)")
            .expect("ARCHIVE_NOTED")
    })
}

fn superseded_head_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"(已被取代|已清零|历史存档|不再填写|仅作历史)").expect("SUPERSEDED")
    })
}

fn hist_file_head_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"(日期.{0,4}2026-|复核日期|生成日期|制定人|修订记录|本报告为|属历史记录|历史存档|已被取代|已清零|仅作)")
            .expect("HIST_FILE")
    })
}

fn inline_code_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"`[^`]*`").expect("inline code"))
}

fn pending_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"\|\s*⬜\s*\|").expect("pending"))
}

type V = (i64, i64, i64, Option<i64>);

fn num(s: Option<&str>) -> Option<i64> {
    s.map(|x| {
        x.replace([',', ' ', '\u{3000}', '\u{00a0}'], "")
            .parse::<i64>()
            .unwrap_or(0)
    })
}

fn seg(n: Option<i64>) -> String {
    match n {
        None => "—".to_string(),
        Some(n) => {
            let digits = n.abs().to_string();
            let mut out = String::new();
            let chars: Vec<char> = digits.chars().collect();
            for (i, c) in chars.iter().enumerate() {
                if i > 0 && (chars.len() - i) % 3 == 0 {
                    out.push(' ');
                }
                out.push(*c);
            }
            if n < 0 { format!("-{out}") } else { out }
        }
    }
}

fn fmt_v(v: &V) -> String {
    let mut s = format!(
        "{} 卷 {} 章 {} 节",
        seg(Some(v.0)),
        seg(Some(v.1)),
        seg(Some(v.2))
    );
    if let Some(sub) = v.3 {
        s.push_str(&format!(" {} 小节", seg(Some(sub))));
    }
    s
}

fn fmt_opt(v: &[Option<i64>]) -> String {
    let mut s = format!(
        "{} 卷 {} 章 {} 节",
        seg(v.first().copied().flatten()),
        seg(v.get(1).copied().flatten()),
        seg(v.get(2).copied().flatten())
    );
    if v.len() > 3 {
        if let Some(sub) = v[3] {
            s.push_str(&format!(" {} 小节", seg(Some(sub))));
        }
    }
    s
}

fn parse_authoritative(root: &Path) -> Result<V> {
    let html = fs::read_to_string(root.join("05-卷册大纲/目录/index.html"))?;
    let get = |label: &str| -> Option<i64> {
        let pat = format!(r"{label}</span><strong[^>]*>\s*(\d+)\s*</strong>");
        Regex::new(&pat)
            .ok()?
            .captures(&html)
            .and_then(|c| c.get(1))
            .and_then(|m| m.as_str().parse().ok())
    };
    let Some(vol) = get("总卷数") else {
        anyhow::bail!("错误：无法从 index.html 解析 doc-metrics 权威三元组")
    };
    let Some(ch) = get("总章数") else {
        anyhow::bail!("错误：无法从 index.html 解析 doc-metrics 权威三元组")
    };
    let Some(sec) = get("总节数") else {
        anyhow::bail!("错误：无法从 index.html 解析 doc-metrics 权威三元组")
    };
    Ok((vol, ch, sec, get("总小节数")))
}

fn parse_jsonld(root: &Path) -> Option<Vec<Option<i64>>> {
    let html = fs::read_to_string(root.join("05-卷册大纲/目录/index.html")).ok()?;
    let re = Regex::new(r"(?s)<script[^>]*application/ld\+json[^>]*>(.*?)</script>").ok()?;
    let blob = re.captures(&html)?.get(1)?.as_str().to_string();
    let grab = |name: &str| -> Option<i64> {
        let pat = format!(r#""name"\s*:\s*"{name}"\s*,\s*"value"\s*:\s*(\d+)"#);
        Regex::new(&pat)
            .ok()?
            .captures(&blob)
            .and_then(|c| c.get(1))
            .and_then(|m| m.as_str().parse().ok())
    };
    let vol = grab("卷数")?;
    let ch = grab("章数")?;
    let sec = grab("节数")?;
    Some(vec![Some(vol), Some(ch), Some(sec), grab("小节数")])
}

fn char_slice_before(s: &str, byte_start: usize, n: usize) -> String {
    let chars: Vec<char> = s[..byte_start].chars().collect();
    let start = chars.len().saturating_sub(n);
    chars[start..].iter().collect()
}

fn declared_of(m: &regex::Captures) -> (Option<i64>, Option<i64>, Option<i64>, Option<i64>) {
    (
        num(m.get(1).map(|x| x.as_str())),
        num(m.get(2).map(|x| x.as_str())),
        num(m.get(3).map(|x| x.as_str())),
        num(m.get(4).map(|x| x.as_str())),
    )
}

fn classify_triple(ln: &str, m: &regex::Captures, v: &V, in_block: bool) -> &'static str {
    let d = declared_of(m);
    let same = d.0 == Some(v.0)
        && d.1 == Some(v.1)
        && (d.2.is_none() || d.2 == Some(v.2))
        && (d.3.is_none() || v.3.is_none() || d.3 == v.3);
    let start = m.get(0).map(|x| x.start()).unwrap_or(0);
    let prefix = char_slice_before(ln, start, 48);
    if in_block {
        return if same { "ok" } else { "drift" };
    }
    if other_base_re().is_match(&prefix) {
        return "exempt";
    }
    if present_re().is_match(ln) && !hist_re().is_match(ln) {
        return if same { "ok" } else { "stale" };
    }
    if !same && present_extra_re().is_match(ln) && !hist_re().is_match(ln) {
        return "blind";
    }
    "exempt"
}

fn classify_dm(ln: &str, v: &V) -> bool {
    if quad_re().is_match(ln) {
        return false;
    }
    for dm in dm_standalone_re().captures_iter(ln) {
        let unit = dm.name("unit").map(|m| m.as_str()).unwrap_or("");
        let idx = match unit {
            "卷" => 0,
            "章" => 1,
            _ => 2,
        };
        let n: i64 = dm
            .name("num")
            .and_then(|m| m.as_str().parse().ok())
            .unwrap_or(0);
        let want = match idx {
            0 => v.0,
            1 => v.1,
            _ => v.2,
        };
        if n != want
            && (present_re().is_match(ln) || present_extra_re().is_match(ln))
            && !hist_re().is_match(ln)
            && !other_base_re().is_match(ln)
        {
            return true;
        }
    }
    false
}

fn target_files(root: &Path) -> Vec<PathBuf> {
    let target = root.join("05-卷册大纲/目录");
    let mut files: Vec<PathBuf> = Vec::new();
    let mut dir_md: Vec<PathBuf> = fs::read_dir(&target)
        .map(|rd| {
            rd.flatten()
                .map(|e| e.path())
                .filter(|p| p.is_file() && p.extension().map(|x| x == "md").unwrap_or(false))
                .collect()
        })
        .unwrap_or_default();
    dir_md.sort_by_key(|p| p.file_name().map(|n| n.to_string_lossy().to_lowercase()));
    files.extend(dir_md);
    let agents = root.join("AGENTS.md");
    if agents.exists() {
        files.push(agents);
    }
    let rules = root.join("00-编纂规则与格式规范/01-规则");
    let mut rule_md: Vec<PathBuf> = fs::read_dir(&rules)
        .map(|rd| {
            rd.flatten()
                .map(|e| e.path())
                .filter(|p| p.is_file() && p.extension().map(|x| x == "md").unwrap_or(false))
                .collect()
        })
        .unwrap_or_default();
    rule_md.sort_by_key(|p| p.file_name().map(|n| n.to_string_lossy().to_lowercase()));
    files.extend(rule_md);
    files
}

#[allow(dead_code)]
struct Hit {
    file: PathBuf,
    line: usize,
    text: String,
    declared: (Option<i64>, Option<i64>, Option<i64>, Option<i64>),
}

struct ScanOut {
    drift: Vec<Hit>,
    stale: Vec<Hit>,
    exempt: Vec<Hit>,
    ok: Vec<Hit>,
    ref_stale: Vec<(PathBuf, usize, String)>,
    pending_stale: Vec<(PathBuf, usize, String)>,
    blind: Vec<Hit>,
    dm_stale: Vec<(PathBuf, usize, String)>,
}

fn scan(root: &Path, v: &V) -> ScanOut {
    let mut out = ScanOut {
        drift: Vec::new(),
        stale: Vec::new(),
        exempt: Vec::new(),
        ok: Vec::new(),
        ref_stale: Vec::new(),
        pending_stale: Vec::new(),
        blind: Vec::new(),
        dm_stale: Vec::new(),
    };
    for fp in target_files(root) {
        let Ok(text) = fs::read_to_string(&fp) else {
            continue;
        };
        let lines: Vec<&str> = text.split('\n').collect();
        let head: String = lines
            .iter()
            .take(12)
            .copied()
            .collect::<Vec<_>>()
            .join("\n");
        let superseded = superseded_head_re().is_match(&head);
        let hist_file = hist_file_head_re().is_match(&head);
        let mut in_block = false;
        for (i, ln) in lines.iter().enumerate() {
            let no = i + 1;
            if begin_re().is_match(ln) {
                in_block = true;
                continue;
            }
            if end_re().is_match(ln) {
                in_block = false;
                continue;
            }
            for m in quad_re().captures_iter(ln) {
                let cat = classify_triple(ln, &m, v, in_block);
                let declared = declared_of(&m);
                let hit = || Hit {
                    file: fp.clone(),
                    line: no,
                    text: ln.trim().to_string(),
                    declared,
                };
                match cat {
                    "ok" => out.ok.push(hit()),
                    "drift" => out.drift.push(hit()),
                    "stale" => out.stale.push(hit()),
                    "blind" => {
                        let mut h = hit();
                        h.text = ln.trim().chars().take(150).collect();
                        out.blind.push(h);
                    }
                    _ => {
                        let mut h = hit();
                        h.text = ln.trim().chars().take(120).collect();
                        out.exempt.push(h);
                    }
                }
            }
            if classify_dm(ln, v) {
                out.dm_stale
                    .push((fp.clone(), no, ln.trim().chars().take(150).collect()));
            }
            if archived_ref_re().is_match(ln) && !archive_noted_re().is_match(ln) && !hist_file {
                out.ref_stale
                    .push((fp.clone(), no, ln.trim().chars().take(150).collect()));
            }
            let plain = inline_code_re().replace_all(ln, "").to_string();
            if pending_re().is_match(&plain) && !superseded {
                out.pending_stale
                    .push((fp.clone(), no, ln.trim().chars().take(150).collect()));
            }
        }
    }
    out
}

fn base_name(p: &Path) -> String {
    p.file_name()
        .map(|n| n.to_string_lossy().into_owned())
        .unwrap_or_default()
}

fn cmd_check(root: &Path, v: &V, verbose: bool) -> u8 {
    let s = scan(root, v);
    println!("权威基准：{}", fmt_v(v));
    println!("标记块内声明：一致 {} 处", s.ok.len());
    if !s.drift.is_empty() {
        println!(
            "❌ marker-drift（标记块内过时，运行 --sync 修复）：{} 处",
            s.drift.len()
        );
        for h in &s.drift {
            println!(
                "  {} L{}: {}",
                base_name(&h.file),
                h.line,
                h.text.chars().take(120).collect::<String>()
            );
        }
    }
    if !s.stale.is_empty() {
        println!(
            "❌ present-stale（标记块外现在时态旧口径，需人工）：{} 处",
            s.stale.len()
        );
        for h in &s.stale {
            println!(
                "  {} L{}: {}",
                base_name(&h.file),
                h.line,
                h.text.chars().take(120).collect::<String>()
            );
        }
    }
    if !s.ref_stale.is_empty() {
        println!(
            "❌ ref-stale（指向已归档目录文件且无归档标注，需人工）：{} 处",
            s.ref_stale.len()
        );
        for (f, i, ln) in s.ref_stale.iter().take(20) {
            println!("  {} L{i}: {}", base_name(f), ln);
        }
        if s.ref_stale.len() > 20 {
            println!("  ... +{} more", s.ref_stale.len() - 20);
        }
    }
    if !s.pending_stale.is_empty() {
        println!(
            "❌ pending-stale（未消解 ⬜ 待填标记且无取代声明，需人工）：{} 处",
            s.pending_stale.len()
        );
        for (f, i, ln) in s.pending_stale.iter().take(20) {
            println!("  {} L{i}: {}", base_name(f), ln);
        }
        if s.pending_stale.len() > 20 {
            println!("  ... +{} more", s.pending_stale.len() - 20);
        }
    }
    println!(
        "豁免命中（历史快照/数据基线，不处置）：{} 处",
        s.exempt.len()
    );
    if !s.blind.is_empty() {
        println!(
            "⚠️ INFO｜present-stale-blind（语义为现在时态、但 PRESENT_RE 未覆盖的旧口径，{} 处）——**不改判定，请人工核**：",
            s.blind.len()
        );
        for h in &s.blind {
            println!(
                "  ~ {} L{}: {}",
                base_name(&h.file),
                h.line,
                h.text.chars().take(130).collect::<String>()
            );
        }
    }
    if verbose {
        for h in &s.exempt {
            println!("  ~ {} L{}: {}", base_name(&h.file), h.line, h.text);
        }
    }

    let jsonld = parse_jsonld(root);
    let jsonld_bad = match jsonld {
        None => {
            println!(
                "❌ jsonld-missing（index.html 未找到 application/ld+json 块或其卷/章/节字段）：需人工"
            );
            1
        }
        Some(j) => {
            let jvec: Vec<Option<i64>> = j;
            let vvec: Vec<Option<i64>> = vec![Some(v.0), Some(v.1), Some(v.2), v.3];
            if jvec != vvec {
                println!(
                    "❌ jsonld-drift（JSON-LD {} ≠ 权威基准 {}）：需同步",
                    fmt_opt(&jvec),
                    fmt_v(v)
                );
                1
            } else {
                println!("JSON-LD 口径：一致（{}）", fmt_opt(&jvec));
                0
            }
        }
    };

    // 92 号文 frontmatter 口径
    let f92 = root.join("05-卷册大纲/目录/92-目录内容调整建议书-综合释疑库与未实施建议.md");
    let mut d92_bad = 0;
    match fs::read_to_string(&f92) {
        Ok(text) => {
            let head: String = text.split('\n').take(10).collect::<Vec<_>>().join("\n");
            let re = Regex::new(
                r"([\d, ]{1,9}) 卷 ([\d, ]{1,9}) 章 ([\d, ]{1,9}) 节(?:\s*([\d, ]{1,9})\s*小节)?",
            )
            .unwrap();
            let d92 = re.captures(&head).map(|m| {
                (
                    num(m.get(1).map(|x| x.as_str())),
                    num(m.get(2).map(|x| x.as_str())),
                    num(m.get(3).map(|x| x.as_str())),
                    num(m.get(4).map(|x| x.as_str())),
                )
            });
            let same = d92 == Some((Some(v.0), Some(v.1), Some(v.2), v.3));
            if same {
                println!("92号文 frontmatter 口径：一致（{}）", fmt_v(v));
            } else {
                let shown = match d92 {
                    Some(d) => format!("{d:?}"),
                    None => "None".to_string(),
                };
                println!(
                    "❌ 92号文口径漂移：frontmatter 现 {shown} ≠ 权威基准 {}（施工后未回写）",
                    fmt_v(v)
                );
                d92_bad = 1;
            }
        }
        Err(_) => {
            println!("（92号文口径校验跳过）");
        }
    }

    if !s.dm_stale.is_empty() {
        println!(
            "❌ dm-stale（doc-metrics 独立数字形旧口径——TRIPLE_RE 漏检形，2026-10-17 新判据，需人工）：{} 处",
            s.dm_stale.len()
        );
        for (f, i, ln) in s.dm_stale.iter().take(20) {
            println!("  {} L{i}: {}", base_name(f), ln);
        }
    }

    let bad = s.drift.len()
        + s.stale.len()
        + s.ref_stale.len()
        + s.pending_stale.len()
        + s.dm_stale.len()
        + jsonld_bad
        + d92_bad;
    if bad == 0 {
        println!("✅ 零未处置漂移");
    } else {
        println!("⚠️ 未处置漂移 {bad} 处");
    }
    if bad == 0 { 0 } else { 1 }
}

fn cmd_sync(root: &Path, v: &V) -> Result<u8> {
    let stamp = Local::now().format("%Y-%m-%d").to_string();
    let mut changed: Vec<(String, String)> = Vec::new();
    for fp in target_files(root) {
        let Ok(text) = fs::read_to_string(&fp) else {
            continue;
        };
        let lines: Vec<&str> = text.split('\n').collect();
        let mut out: Vec<String> = Vec::new();
        let mut in_block = false;
        let mut dirty = false;
        for ln in lines {
            if begin_re().is_match(ln) {
                in_block = true;
                out.push(format!(
                    "<!-- BEGIN 口径基准（脚本自动维护，勿手改数字，最后同步 {stamp}） -->"
                ));
                continue;
            }
            if end_re().is_match(ln) {
                in_block = false;
                out.push(ln.to_string());
                continue;
            }
            if in_block {
                if let Some(m) = quad_re().captures(ln) {
                    let mut repl = format!("{} 卷 {} 章", seg(Some(v.0)), seg(Some(v.1)));
                    if m.get(3).is_some() {
                        repl.push_str(&format!(" {} 节", seg(Some(v.2))));
                    }
                    if m.get(4).is_some() {
                        repl.push_str(&format!(" {} 小节", seg(v.3)));
                    }
                    let whole = m.get(0).unwrap();
                    let new = format!("{}{}{}", &ln[..whole.start()], repl, &ln[whole.end()..]);
                    if new != ln {
                        dirty = true;
                        changed.push((base_name(&fp), new.trim().chars().take(120).collect()));
                    }
                    out.push(new);
                    continue;
                }
            }
            out.push(ln.to_string());
        }
        if dirty {
            let joined = out.join("\n").replace("\r\n", "\n");
            fs::write(&fp, joined.as_bytes())?;
        }
    }
    if changed.is_empty() {
        println!("--sync 无变更（标记块内已与权威基准一致，幂等）");
    } else {
        println!("--sync 更新 {} 行：", changed.len());
        for (name, ln) in &changed {
            println!("  {name}: {ln}");
        }
    }
    Ok(0)
}

fn selftest() -> u8 {
    let v: V = (74, 521, 3691, Some(0));
    let cases: [(&str, &str, bool, Option<&str>, bool); 11] = [
        (
            "四级一致（块内）判 ok",
            "- 05-卷册大纲/目录口径：74 卷 521 章 3691 节 0 小节",
            true,
            Some("ok"),
            false,
        ),
        (
            "四级小节数漂移（块内）判 drift",
            "- 05-卷册大纲/目录口径：74 卷 521 章 3691 节 5 小节",
            true,
            Some("drift"),
            false,
        ),
        (
            "旧三连形现在时态须判 stale",
            "- 现行大纲目录 `x/index.html` 的 doc-metrics 67 卷 482 章 3468 节",
            false,
            Some("stale"),
            false,
        ),
        (
            "新独立数字形（旧判据漏检）须判 dm_stale",
            "- **卷数核对**：须与现行口径一致（`x/index.html` 的 doc-metrics 26 卷；过渡期以磁盘为锚）",
            false,
            None,
            true,
        ),
        (
            "独立数字形-章",
            "- **章数核对**：须与现行口径章数一致（`x/index.html` 的 doc-metrics 240 章）",
            false,
            None,
            true,
        ),
        (
            "独立数字形-现值一致不判",
            "- **卷数核对**：须与现行口径卷数一致（`x/index.html` 的 doc-metrics 74 卷）",
            false,
            None,
            false,
        ),
        (
            "历史豁免行不判 dm_stale（无三连形，triple=None）",
            "- 历史记录：原现行口径 26 卷（已于 2026-09-20 取代）",
            false,
            None,
            false,
        ),
        (
            "另一套基准（磁盘实况）豁免",
            "当前磁盘实况 19卷355章；现行大纲目录 67 卷 482 章 3468 节",
            false,
            Some("exempt"),
            false,
        ),
        (
            "标记块内漂移判 drift",
            "- 05-卷册大纲/目录口径：67 卷 482 章 3468 节",
            true,
            Some("drift"),
            false,
        ),
        (
            "标记块内一致判 ok",
            "- 05-卷册大纲/目录口径：74 卷 521 章 3691 节",
            true,
            Some("ok"),
            false,
        ),
        (
            "历史标记（修订）豁免不判盲区",
            "- 现行口径 67 卷 482 章 3468 节（修订（2026-09-20）：已按 74 卷演进）",
            false,
            Some("exempt"),
            false,
        ),
    ];
    let mut bad = 0;
    for (name, ln, in_blk, want_cat, want_dm) in cases {
        let got_cat = quad_re()
            .captures(ln)
            .map(|m| classify_triple(ln, &m, &v, in_blk));
        let got_dm = classify_dm(ln, &v);
        if got_cat != want_cat || got_dm != want_dm {
            bad += 1;
            println!(
                "  ✗ {name}：triple={got_cat:?}（期望 {want_cat:?}）dm_stale={got_dm}（期望 {want_dm}）"
            );
        }
    }
    println!(
        "sync_refactor2026_baseline --selftest：{}/{} {}",
        cases.len() - bad,
        cases.len(),
        if bad == 0 { "PASS" } else { "FAIL" }
    );
    if bad == 0 { 0 } else { 1 }
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut check = false;
    let mut sync = false;
    let mut list = false;
    let mut selftest_flag = false;
    let mut verbose = false;
    for a in argv {
        match a.as_str() {
            "--check" => check = true,
            "--sync" => sync = true,
            "--list" => list = true,
            "--selftest" => selftest_flag = true,
            "--verbose" => verbose = true,
            other => anyhow::bail!("未知参数：{other}"),
        }
    }
    let _ = check;
    if selftest_flag {
        return Ok(ExitCode::from(selftest()));
    }
    let v = match parse_authoritative(root) {
        Ok(v) => v,
        Err(e) => {
            eprintln!("{e}");
            return Ok(ExitCode::from(1));
        }
    };
    if list {
        println!("权威基准（index.html doc-metrics）：{}", fmt_v(&v));
        return Ok(ExitCode::from(0));
    }
    if sync {
        return Ok(ExitCode::from(cmd_sync(root, &v)?));
    }
    Ok(ExitCode::from(cmd_check(root, &v, verbose)))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn seg_and_fmt() {
        assert_eq!(seg(Some(3918)), "3 918");
        assert_eq!(seg(Some(19363)), "19 363");
        assert_eq!(seg(None), "—");
        assert_eq!(
            fmt_v(&(75, 539, 3918, Some(19363))),
            "75 卷 539 章 3 918 节 19 363 小节"
        );
    }

    #[test]
    fn classify_basic() {
        let v = (74, 521, 3691, Some(0));
        let m = quad_re().captures("74 卷 521 章 3691 节").unwrap();
        assert_eq!(
            classify_triple("74 卷 521 章 3691 节", &m, &v, false),
            "exempt"
        );
        let m2 = quad_re()
            .captures("现行大纲目录 67 卷 482 章 3468 节")
            .unwrap();
        assert_eq!(
            classify_triple("现行大纲目录 67 卷 482 章 3468 节", &m2, &v, false),
            "stale"
        );
    }
}
