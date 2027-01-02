//! `dbtool premerge-keyguard` —— experimental `门禁：merge_subsections` 前置键集守卫
//! （替代 `premerge_keyguard.py`；只读，不写任何文件）。
//!
//! 判据：逐卷比对 `映射/design/fragments/V{NN}.tsv` 的键集（vol, `sub_no）与`
//! `目录/data/outline.txt` 四级行键集（卷, M.N.P）；键差非零即 FAIL 并列出卷号与差样。
//! 全库一致（或仅 `--vol` 白名单）方可行 `merge --write`。
//!
//! 退出码：0＝安全（PASS）／1＝有键差（FAIL）；参数错误／根不可读时非 0。
//!
//! 用法：`--root <大纲树根，缺省 05-卷册大纲>`／`--vol <V75 或 75，只核该卷>`。

use anyhow::Result;
use regex::Regex;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

const DEFAULT_ROOT: &str = "05-卷册大纲";
const CN2: &str = "一二三四五六七八九十";

/// 复刻 Python `print` 的平台行尾（Windows `\r\n`／其余 `\n`）：
/// 本源脚本未 `reconfigure(newline="\n")`，故须随平台。
const NL: &str = if cfg!(windows) { "\r\n" } else { "\n" };

type Key = (u32, String);
type VolKeys = BTreeMap<u32, BTreeSet<Key>>;

fn frag_name_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^V(\d{1,3})\.tsv$").expect("FRAG_NAME"))
}

fn vol_head_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^# 第(.+?)卷").expect("VOL_HEAD"))
}

fn outline_line_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^  - (\d+\.\d+\.\d+) ").expect("OUTLINE_LINE"))
}

/// Python `str.index` 语义：返回子串首次出现的字符下标（空串返回 0）。
fn cn2_index(sub: &str) -> Option<usize> {
    let hay: Vec<char> = CN2.chars().collect();
    let needle: Vec<char> = sub.chars().collect();
    if needle.is_empty() {
        return Some(0);
    }
    if needle.len() > hay.len() {
        return None;
    }
    hay.windows(needle.len())
        .position(|w| w == needle.as_slice())
}

/// 中文数字 → int（逐分支复刻 Python `cn2int`）。
fn cn2int(s: &str) -> Option<u32> {
    if !s.is_empty() && s.chars().all(|c| c.is_ascii_digit()) {
        return s.parse::<u32>().ok();
    }
    if s.contains('十') {
        let mut it = s.splitn(2, '十');
        let a = it.next().unwrap_or("");
        let b = it.next().unwrap_or("");
        let av = if a.is_empty() {
            1u32
        } else {
            (cn2_index(a)? as u32).saturating_add(1)
        };
        let bv = if b.is_empty() {
            0u32
        } else {
            (cn2_index(b)? as u32).saturating_add(1)
        };
        return Some(av.saturating_mul(10).saturating_add(bv));
    }
    if let Some(i) = cn2_index(s) {
        return Some((i as u32).saturating_add(1));
    }
    None
}

/// Python 元组列表 repr：`[(76, '1.1.1'), (76, '1.1.2')]`。
fn py_tuples(items: &[Key]) -> String {
    let parts: Vec<String> = items
        .iter()
        .map(|(v, s)| {
            let esc = s.replace('\\', "\\\\").replace('\'', "\\'");
            format!("({v}, '{esc}')")
        })
        .collect();
    format!("[{}]", parts.join(", "))
}

/// 简易 TSV 记录切分：按 `\n` 分行、去尾部 `\r`、跳过空行、按 `\t` 分列。
/// 与 `csv.DictReader(delimiter="\t")` 在无引号字段（本台账实况）下等价。
fn read_records(text: &str) -> Vec<Vec<String>> {
    let mut out = Vec::new();
    for raw in text.split('\n') {
        let line = raw.strip_suffix('\r').unwrap_or(raw);
        if line.is_empty() {
            continue;
        }
        out.push(line.split('\t').map(ToString::to_string).collect());
    }
    out
}

fn frag_keys(mapdir: &Path) -> VolKeys {
    let mut out = VolKeys::new();
    let fd = mapdir.join("design").join("fragments");
    let Ok(rd) = fs::read_dir(&fd) else {
        return out;
    };
    let mut names: Vec<String> = rd
        .flatten()
        .map(|e| e.file_name().to_string_lossy().into_owned())
        .collect();
    names.sort();
    for fn_name in names {
        let Some(caps) = frag_name_re().captures(&fn_name) else {
            continue;
        };
        let Ok(v) = caps.get(1).unwrap().as_str().parse::<u32>() else {
            continue;
        };
        let Ok(text) = fs::read_to_string(fd.join(&fn_name)) else {
            continue;
        };
        let recs = read_records(&text);
        if recs.is_empty() {
            out.insert(v, BTreeSet::new());
            continue;
        }
        let header = &recs[0];
        // Python：缺 sub_no 列时首个数据行触发 KeyError → 整体提前返回已积累结果。
        let Some(idx) = header.iter().position(|h| h == "sub_no") else {
            return out;
        };
        let mut keys = BTreeSet::new();
        for r in &recs[1..] {
            let val = if idx < r.len() {
                r[idx].trim().to_string()
            } else {
                "None".to_string()
            };
            keys.insert((v, val));
        }
        out.insert(v, keys);
    }
    out
}

fn outline_keys(root: &Path) -> std::io::Result<VolKeys> {
    let p = root.join("目录").join("data").join("outline.txt");
    let text = fs::read_to_string(&p)?;
    let mut out = VolKeys::new();
    let mut vol: Option<u32> = None;
    for raw in text.split('\n') {
        let line = raw.strip_suffix('\r').unwrap_or(raw);
        if let Some(c) = vol_head_re().captures(line) {
            vol = cn2int(c.get(1).unwrap().as_str());
        }
        if let Some(c) = outline_line_re().captures(line)
            && let Some(v) = vol
        {
            out.entry(v)
                .or_default()
                .insert((v, c.get(1).unwrap().as_str().to_string()));
        }
    }
    Ok(out)
}

fn parse_want(s: &str) -> Option<u32> {
    if !s.is_empty() && s.chars().all(|c| c.is_ascii_digit()) {
        s.parse::<u32>().ok()
    } else {
        s.get(1..).and_then(|x| x.parse::<u32>().ok())
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let mut root_arg: Option<String> = None;
    let mut vol_arg: Option<String> = None;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--root" => {
                i = i.saturating_add(1);
                root_arg = args.get(i).cloned();
            }
            "--vol" => {
                i = i.saturating_add(1);
                vol_arg = args.get(i).cloned();
            }
            other => anyhow::bail!("未知参数：{other}"),
        }
        i = i.saturating_add(1);
    }
    let vol_root: PathBuf = match root_arg {
        Some(r) => {
            let p = PathBuf::from(r);
            if p.is_absolute() { p } else { root.join(p) }
        }
        None => root.join(DEFAULT_ROOT),
    };
    let mapdir = vol_root.join("映射");
    let fk = frag_keys(&mapdir);
    let ok = outline_keys(&vol_root)?;
    let mut vols: BTreeSet<u32> = BTreeSet::new();
    vols.extend(fk.keys().copied());
    vols.extend(ok.keys().copied());
    let want: Option<u32> = vol_arg.as_deref().and_then(parse_want);

    let empty: BTreeSet<Key> = BTreeSet::new();
    let mut bad: Vec<(u32, Vec<Key>, Vec<Key>)> = Vec::new();
    for &v in &vols {
        if let Some(w) = want
            && v != w
        {
            continue;
        }
        let f = fk.get(&v).unwrap_or(&empty);
        let o = ok.get(&v).unwrap_or(&empty);
        let d1: Vec<Key> = f.difference(o).take(3).cloned().collect();
        let d2: Vec<Key> = o.difference(f).take(3).cloned().collect();
        if !d1.is_empty() || !d2.is_empty() {
            bad.push((v, d1, d2));
        }
    }

    print!(
        "扫描卷数={}（fragments 有账 {}／outline 有行 {}）{NL}",
        vols.len(),
        fk.len(),
        ok.len()
    );
    if !bad.is_empty() {
        for (v, d1, d2) in &bad {
            print!(
                "FAIL V{:03} fragments缺于outline={} outline缺于fragments={}{NL}",
                v,
                py_tuples(d1),
                py_tuples(d2)
            );
        }
        print!(
            "键集守卫：FAIL {} 卷——禁止跑 merge --write（他线在途或台账失步）{NL}",
            bad.len()
        );
        return Ok(ExitCode::from(1));
    }
    print!("键集守卫：PASS 全库一致——merge --write 可行{NL}");
    Ok(ExitCode::from(0))
}
