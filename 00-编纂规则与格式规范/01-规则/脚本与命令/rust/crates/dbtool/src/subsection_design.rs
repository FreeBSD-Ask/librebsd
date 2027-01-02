//! `dbtool audit-subsection-design` —— 第三十八件：小节设计台账一致性门禁
//! （替代 `audit_subsection_design.py`；ADR-0020，2026-11-06 Task 5.4a 立）。
//!
//! 判据：D1 `目录/data/outline.txt` 小节行 ↔ `映射/design/V{NN}.tsv` 台账双射；
//! D2 设计台账 ↔ 树内 `M.N.P-*.md` 双射；L 有台账且树内有小节 .md 的卷须有
//! `映射/title-design/approved/V{NN}.land.ok`（kind=landing）。
//! 零态合法；表头违约 exit 2；缺 outline exit 2。
//!
//! 用法：默认检查（退出码 0／1／2）／`--root`／`--map`／`--check`（兼容）／`--selftest`。

use anyhow::Result;
use regex::Regex;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

const DEFAULT_ROOT: &str = "05-卷册大纲";
const CN2: &str = "一二三四五六七八九十";
const DESIGN_COLS: [&str; 6] = [
    "subsection_id",
    "vol",
    "chapter",
    "section",
    "title",
    "order",
];

type Key3 = (u32, u32, u32);
type VolMap = BTreeMap<u32, BTreeSet<Key3>>;
type Row = (String, String, String);

fn vol_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^第(\d{1,3})卷(?:-(?P<slug>.+))?$").expect("VOL_RE"))
}

fn ch_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^第(\d{1,3})章(?:-(?P<slug>.+))?$").expect("CH_RE"))
}

fn sec_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(\d{1,3})\.(\d{1,3})-(?P<slug>.+)$").expect("SEC_RE"))
}

fn sub_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"^(\d{1,3})\.(\d{1,3})\.(\d{1,4})-(?P<slug>.+\.md)$").expect("SUB_RE")
    })
}

fn js_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^V(\d{1,3})\.tsv$").expect("DESIGN_FILE"))
}

fn land_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^V(\d{1,3})\.land\.ok$").expect("LAND"))
}

fn sid_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^V\d+\.(\d+)\.(\d+)\.(\d+)$").expect("SID"))
}

fn vol_head_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^#\s*第\s*([一二三四五六七八九十]+)卷").expect("VOL_HEAD"))
}

fn outline_sub_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^  -\s+(\d{1,3})\.(\d{1,3})\.(\d{1,4})\s").expect("OUTLINE_SUB"))
}

/// 中文数字 → int（1—99；阿拉伯直返；失败 None）。逐分支复刻 Python
/// （`in` 为子串判定，故 `"二十"` 亦命中；空串按 Python 真值参与）。
fn cn2_index(sub: &str) -> Option<usize> {
    let hay: Vec<char> = CN2.chars().collect();
    let needle: Vec<char> = sub.chars().collect();
    if needle.is_empty() {
        return Some(0);
    }
    hay.windows(needle.len())
        .position(|w| w == needle.as_slice())
}

fn cn2int(s: &str) -> Option<u32> {
    if !s.is_empty() && s.chars().all(|c| c.is_ascii_digit()) {
        return s.parse().ok();
    }
    if let Some(i) = cn2_index(s) {
        return Some((i as u32).saturating_add(1));
    }
    if s.starts_with('十') {
        let rest: Vec<char> = s.chars().skip(1).collect();
        if let Some(c) = rest.first()
            && let Some(i) = cn2_index(&c.to_string())
        {
            return Some(10u32.saturating_add(i as u32).saturating_add(1));
        }
        return None;
    }
    if let Some(pos) = s.find('十') {
        let a = &s[..pos];
        let b = &s[pos.saturating_add('十'.len_utf8())..];
        if a.is_empty() {
            return None;
        }
        if let (Some(ai), Some(bi)) = (cn2_index(a), cn2_index(b)) {
            let bpart = if b.is_empty() {
                0
            } else {
                (bi as u32).saturating_add(1)
            };
            return Some(
                ((ai as u32).saturating_add(1))
                    .saturating_mul(10)
                    .saturating_add(bpart),
            );
        }
    }
    None
}

fn py_str_repr(s: &str) -> String {
    let quote = if s.contains('\'') && !s.contains('"') {
        '"'
    } else {
        '\''
    };
    let mut out = String::with_capacity(s.len().saturating_add(2));
    out.push(quote);
    for c in s.chars() {
        match c {
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\'' if quote == '\'' => out.push_str("\\'"),
            '"' if quote == '"' => out.push_str("\\\""),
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

fn py_int_triples(items: &[Key3]) -> String {
    let parts: Vec<String> = items
        .iter()
        .map(|(a, b, c)| format!("({a}, {b}, {c})"))
        .collect();
    format!("[{}]", parts.join(", "))
}

fn py_str_triples(items: &[Row]) -> String {
    let parts: Vec<String> = items
        .iter()
        .map(|(a, b, c)| {
            format!(
                "({}, {}, {})",
                py_str_repr(a),
                py_str_repr(b),
                py_str_repr(c)
            )
        })
        .collect();
    format!("[{}]", parts.join(", "))
}

fn read_tsv(path: &Path) -> Option<Vec<BTreeMap<String, String>>> {
    let text = fs::read_to_string(path).ok()?;
    let lines: Vec<&str> = text
        .split('\n')
        .map(|ln| ln.strip_suffix('\r').unwrap_or(ln))
        .filter(|ln| !ln.trim().is_empty())
        .collect();
    if lines.is_empty() {
        return Some(Vec::new());
    }
    let head: Vec<&str> = lines[0].split('\t').collect();
    let mut rows = Vec::new();
    for ln in &lines[1..] {
        let mut parts: Vec<&str> = ln.split('\t').collect();
        while parts.len() < head.len() {
            parts.push("");
        }
        let mut d = BTreeMap::new();
        for (i, h) in head.iter().enumerate() {
            d.insert((*h).to_string(), parts[i].to_string());
        }
        rows.push(d);
    }
    Some(rows)
}

fn outline_sub_keys(outline_path: &Path) -> Result<VolMap> {
    let text = fs::read_to_string(outline_path)?;
    let mut by_vol: VolMap = BTreeMap::new();
    let mut v: Option<u32> = None;
    for raw in text.split('\n') {
        let line = raw.strip_suffix('\r').unwrap_or(raw);
        let line = line.trim_end();
        if line.trim().is_empty() {
            continue;
        }
        if line.starts_with("## ") {
            continue;
        }
        if line.starts_with("# ") {
            v = vol_head_re()
                .captures(line)
                .and_then(|c| c.get(1))
                .and_then(|m| cn2int(m.as_str()));
            continue;
        }
        if let Some(c) = outline_sub_re().captures(line)
            && let Some(vol) = v
        {
            let m: u32 = c.get(1).unwrap().as_str().parse().unwrap_or(0);
            let n: u32 = c.get(2).unwrap().as_str().parse().unwrap_or(0);
            let p: u32 = c.get(3).unwrap().as_str().parse().unwrap_or(0);
            by_vol.entry(vol).or_default().insert((m, n, p));
        }
    }
    Ok(by_vol)
}

fn tree_sub_keys(root: &Path) -> VolMap {
    let mut by_vol: VolMap = BTreeMap::new();
    let Ok(vols) = fs::read_dir(root) else {
        return by_vol;
    };
    let mut vol_names: Vec<String> = Vec::new();
    for e in vols.flatten() {
        if e.path().is_dir() {
            vol_names.push(e.file_name().to_string_lossy().into_owned());
        }
    }
    vol_names.sort();
    for vname in vol_names {
        let Some(caps) = vol_re().captures(&vname) else {
            continue;
        };
        let Ok(vn) = caps.get(1).unwrap().as_str().parse::<u32>() else {
            continue;
        };
        let vfull = root.join(&vname);
        let Ok(chaps) = fs::read_dir(&vfull) else {
            continue;
        };
        let mut ch_names: Vec<String> = Vec::new();
        for e in chaps.flatten() {
            if e.path().is_dir() {
                ch_names.push(e.file_name().to_string_lossy().into_owned());
            }
        }
        ch_names.sort();
        for cname in ch_names {
            if !ch_re().is_match(&cname) {
                continue;
            }
            let cfull = vfull.join(&cname);
            let Ok(secs) = fs::read_dir(&cfull) else {
                continue;
            };
            let mut sec_names: Vec<String> = Vec::new();
            for e in secs.flatten() {
                if e.path().is_dir() {
                    sec_names.push(e.file_name().to_string_lossy().into_owned());
                }
            }
            sec_names.sort();
            for sname in sec_names {
                if !sec_re().is_match(&sname) {
                    continue;
                }
                let sfull = cfull.join(&sname);
                let Ok(files) = fs::read_dir(&sfull) else {
                    continue;
                };
                let mut names: Vec<String> = Vec::new();
                for e in files.flatten() {
                    if e.path().is_file() {
                        names.push(e.file_name().to_string_lossy().into_owned());
                    }
                }
                names.sort();
                for f in names {
                    if f == ".gitkeep" || !f.ends_with(".md") {
                        continue;
                    }
                    if let Some(m) = sub_re().captures(&f) {
                        let a: u32 = m.get(1).unwrap().as_str().parse().unwrap_or(0);
                        let b: u32 = m.get(2).unwrap().as_str().parse().unwrap_or(0);
                        let c: u32 = m.get(3).unwrap().as_str().parse().unwrap_or(0);
                        by_vol.entry(vn).or_default().insert((a, b, c));
                    }
                }
            }
        }
    }
    by_vol
}

fn design_sub_keys(mapdir: &Path) -> (VolMap, Vec<String>) {
    let mut by_vol: VolMap = BTreeMap::new();
    let mut bad: Vec<String> = Vec::new();
    let ddir = mapdir.join("design");
    let Ok(entries) = fs::read_dir(&ddir) else {
        return (by_vol, bad);
    };
    let mut names: Vec<String> = entries
        .flatten()
        .map(|e| e.file_name().to_string_lossy().into_owned())
        .collect();
    names.sort();
    for fn_name in names {
        let Some(mm) = js_re().captures(&fn_name) else {
            continue;
        };
        let Ok(vn) = mm.get(1).unwrap().as_str().parse::<u32>() else {
            continue;
        };
        let Some(rows) = read_tsv(&ddir.join(&fn_name)) else {
            continue;
        };
        if !rows.is_empty() {
            let have: BTreeSet<&str> = rows[0].keys().map(String::as_str).collect();
            let mut miss: Vec<String> = DESIGN_COLS
                .iter()
                .filter(|c| !have.contains(**c))
                .map(|c| (*c).to_string())
                .collect();
            miss.sort();
            if !miss.is_empty() {
                bad.push(format!("V{:03} 台账缺列 {}", vn, py_list(&miss)));
                continue;
            }
        }
        for r in &rows {
            let sid = r.get("subsection_id").map_or("", |s| s.trim());
            if let Some(m3) = sid_re().captures(sid) {
                let a: u32 = m3.get(1).unwrap().as_str().parse().unwrap_or(0);
                let b: u32 = m3.get(2).unwrap().as_str().parse().unwrap_or(0);
                let c: u32 = m3.get(3).unwrap().as_str().parse().unwrap_or(0);
                by_vol.entry(vn).or_default().insert((a, b, c));
            } else {
                let short: String = sid.chars().take(30).collect();
                bad.push(format!("V{vn:03} subsection_id 形制非法：{short}"));
            }
        }
    }
    (by_vol, bad)
}

fn land_ok_vols(approved_dir: &Path) -> BTreeSet<u32> {
    let mut out = BTreeSet::new();
    let Ok(entries) = fs::read_dir(approved_dir) else {
        return out;
    };
    let mut names: Vec<String> = entries
        .flatten()
        .map(|e| e.file_name().to_string_lossy().into_owned())
        .collect();
    names.sort();
    for fn_name in names {
        let Some(mm) = land_re().captures(&fn_name) else {
            continue;
        };
        if let Ok(text) = fs::read_to_string(approved_dir.join(&fn_name)) {
            let hit = text
                .split('\n')
                .any(|ln| ln.trim().to_lowercase().starts_with("kind=landing"));
            if hit && let Ok(v) = mm.get(1).unwrap().as_str().parse::<u32>() {
                out.insert(v);
            }
        }
    }
    out
}

fn add(res: &mut Vec<Row>, no: &str, ok: bool, detail: String) {
    res.push((
        no.to_string(),
        if ok { "PASS".into() } else { "FAIL".into() },
        detail,
    ));
}

fn run_gate(root: &Path, mapdir: &Path) -> Result<Vec<Row>> {
    let outline_p = root.join("目录").join("data").join("outline.txt");
    let approved_dir = mapdir.join("title-design").join("approved");
    if !outline_p.exists() {
        println!("FATAL 缺 {}（四级 outline 真值）", outline_p.display());
        std::process::exit(2);
    }
    let okeys = outline_sub_keys(&outline_p)?;
    let tkeys = tree_sub_keys(root);
    let (dkeys, dbad) = design_sub_keys(mapdir);
    let lands = land_ok_vols(&approved_dir);
    let mut res: Vec<Row> = Vec::new();

    let mut all_vols: BTreeSet<u32> = BTreeSet::new();
    all_vols.extend(okeys.keys());
    all_vols.extend(dkeys.keys());
    all_vols.extend(tkeys.keys());
    if all_vols.is_empty() && dbad.is_empty() {
        add(
            &mut res,
            "D1",
            true,
            "零态：无 outline 小节行、无设计台账".into(),
        );
        add(&mut res, "D2", true, "零态：树内无小节 .md".into());
        add(&mut res, "L", true, "零态：无落盘卷".into());
        return Ok(res);
    }

    // D1 outline ↔ 设计台账
    let mut d1_bad: Vec<String> = Vec::new();
    let empty_set: BTreeSet<Key3> = BTreeSet::new();
    for vn in &all_vols {
        let ov = okeys.get(vn).unwrap_or(&empty_set);
        let dv = dkeys.get(vn).unwrap_or(&empty_set);
        if ov.is_empty() && dv.is_empty() {
            continue;
        }
        if !ov.is_empty() && dv.is_empty() {
            d1_bad.push(format!("V{:03} 有 {} 行无台账", vn, ov.len()));
        } else if !dv.is_empty() && ov.is_empty() {
            d1_bad.push(format!("V{:03} 台账 {} 行无 outline 行", vn, dv.len()));
        } else if ov != dv {
            let od: Vec<Key3> = ov.difference(dv).take(3).copied().collect();
            let dd: Vec<Key3> = dv.difference(ov).take(3).copied().collect();
            d1_bad.push(format!(
                "V{:03} 差集 outline-台账={} 台账-outline={}",
                vn,
                py_int_triples(&od),
                py_int_triples(&dd)
            ));
        }
    }
    let ghost = d1_bad.iter().filter(|x| x.contains("无台账")).count();
    let orphan = d1_bad.iter().filter(|x| x.contains("无 outline")).count();
    let suffix = if dbad.is_empty() {
        String::new()
    } else {
        format!(" 违约={}", py_list(&dbad[..dbad.len().min(2)]))
    };
    add(
        &mut res,
        "D1",
        d1_bad.is_empty() && dbad.is_empty(),
        format!(
            "vols={} ghost={} orphan={}{}",
            all_vols.len(),
            ghost,
            orphan,
            suffix
        ),
    );

    // D2 设计台账 ↔ 树内 .md
    let mut d2_bad: Vec<String> = Vec::new();
    for vn in &all_vols {
        let dv = dkeys.get(vn).unwrap_or(&empty_set);
        let tv = tkeys.get(vn).unwrap_or(&empty_set);
        if dv.is_empty() && tv.is_empty() {
            continue;
        }
        if !dv.is_empty() && dv != tv {
            let d1: Vec<Key3> = dv.difference(tv).take(3).copied().collect();
            let t1: Vec<Key3> = tv.difference(dv).take(3).copied().collect();
            d2_bad.push(format!(
                "V{:03} 台账-树={} 树-台账={}",
                vn,
                py_int_triples(&d1),
                py_int_triples(&t1)
            ));
        } else if dv.is_empty() && !tv.is_empty() && okeys.contains_key(vn) {
            d2_bad.push(format!("V{:03} 树 {} 件无台账", vn, tv.len()));
        }
    }
    add(
        &mut res,
        "D2",
        d2_bad.is_empty(),
        format!("vols={} mismatch={}", all_vols.len(), d2_bad.len()),
    );

    // L 落盘批准标记
    let mut l_bad: Vec<String> = Vec::new();
    for vn in &all_vols {
        let has_d = dkeys.get(vn).is_some_and(|s| !s.is_empty());
        let has_t = tkeys.get(vn).is_some_and(|s| !s.is_empty());
        if has_d && has_t && !lands.contains(vn) {
            l_bad.push(format!("V{vn:03}"));
        }
    }
    add(
        &mut res,
        "L",
        l_bad.is_empty(),
        format!(
            "需 land.ok 卷={} 缺={}",
            lands.len(),
            py_list(&l_bad[..l_bad.len().min(5)])
        ),
    );
    Ok(res)
}

// ---------------------------------------------------------------- selftest

fn mk(path: &Path, text: &str) {
    if let Some(p) = path.parent() {
        let _ = fs::create_dir_all(p);
    }
    fs::write(path, text).expect("write fixture");
}

fn build_fixture(base: &Path) -> (PathBuf, PathBuf) {
    let root = base.join("05-卷册大纲");
    let mapdir = root.join("映射");
    mk(
        &root.join("目录").join("data").join("outline.txt"),
        "# 第一卷  合成甲\n## 第 1 章 甲一\n- 1.1 甲一节\n  - 1.1.1 甲一一\n  - 1.1.2 甲一二\n",
    );
    mk(
        &root
            .join("第01卷-合成甲")
            .join("第1章-甲一")
            .join("1.1-甲一节")
            .join("1.1.1-甲一一.md"),
        "# 1.1.1 甲一一\n",
    );
    mk(
        &root
            .join("第01卷-合成甲")
            .join("第1章-甲一")
            .join("1.1-甲一节")
            .join("1.1.2-甲一二.md"),
        "# 1.1.2 甲一二\n",
    );
    mk(
        &mapdir.join("design").join("V01.tsv"),
        "subsection_id\tvol\tchapter\tsection\ttitle\torder\nV01.1.1.1\t01\t1\t1\t甲一一\t1\nV01.1.1.2\t01\t1\t1\t甲一二\t2\n",
    );
    mk(
        &mapdir
            .join("title-design")
            .join("approved")
            .join("V01.land.ok"),
        "kind=landing\nvol=V01\n",
    );
    (root, mapdir)
}

fn selftest() -> u8 {
    let base = std::env::temp_dir().join(format!(
        "subsec_design_{}_{}",
        std::process::id(),
        std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map_or(0, |d| d.as_nanos())
    ));
    let mut ok: Vec<String> = Vec::new();
    let mut bad: Vec<String> = Vec::new();
    let mut check = |name: &str, cond: bool, detail: String| {
        if cond {
            ok.push(format!("{name} {detail}"));
        } else {
            bad.push(format!("{name} {detail}"));
        }
    };

    let (root, mapdir) = build_fixture(&base);
    let r = run_gate(&root, &mapdir).expect("run_gate");
    let fails: Vec<Row> = r.iter().filter(|x| x.1 == "FAIL").cloned().collect();
    check(
        "正例全 PASS",
        fails.is_empty(),
        format!("{} 项 FAIL {}", fails.len(), py_str_triples(&fails)),
    );

    // 负向 1：outline 幽灵小节行
    let op = root.join("目录").join("data").join("outline.txt");
    let orig = fs::read_to_string(&op).expect("read outline");
    mk(&op, &format!("{orig}  - 1.1.3 幽灵\n"));
    check(
        "负向 D1 幽灵行",
        run_gate(&root, &mapdir).expect("run_gate")[0].1 == "FAIL",
        String::new(),
    );
    mk(&op, &orig.replace("  - 1.1.3 幽灵\n", ""));

    // 负向 2：树缺 .md
    let miss = root
        .join("第01卷-合成甲")
        .join("第1章-甲一")
        .join("1.1-甲一节")
        .join("1.1.2-甲一二.md");
    let tmp = PathBuf::from(format!("{}.tmp", miss.display()));
    fs::rename(&miss, &tmp).expect("rename md");
    check(
        "负向 D2 缺 .md",
        run_gate(&root, &mapdir).expect("run_gate")[1].1 == "FAIL",
        String::new(),
    );
    fs::rename(&tmp, &miss).expect("restore md");

    // 负向 3：台账游离行
    mk(
        &mapdir.join("design").join("V01.tsv"),
        "subsection_id\tvol\tchapter\tsection\ttitle\torder\nV01.1.1.1\t01\t1\t1\t甲一一\t1\nV01.1.1.2\t01\t1\t1\t甲一二\t2\nV01.1.1.9\t01\t1\t1\t游离\t9\n",
    );
    check(
        "负向 D2 游离台账行",
        run_gate(&root, &mapdir).expect("run_gate")[1].1 == "FAIL",
        String::new(),
    );

    // 负向 4：缺 land.ok
    mk(
        &mapdir.join("design").join("V01.tsv"),
        "subsection_id\tvol\tchapter\tsection\ttitle\torder\nV01.1.1.1\t01\t1\t1\t甲一一\t1\nV01.1.1.2\t01\t1\t1\t甲一二\t2\n",
    );
    let lk = mapdir
        .join("title-design")
        .join("approved")
        .join("V01.land.ok");
    let ltmp = PathBuf::from(format!("{}.tmp", lk.display()));
    fs::rename(&lk, &ltmp).expect("rename land");
    check(
        "负向 L 缺 land.ok",
        run_gate(&root, &mapdir).expect("run_gate")[2].1 == "FAIL",
        String::new(),
    );
    fs::rename(&ltmp, &lk).expect("restore land");

    for x in &ok {
        println!("  [PASS] {x}");
    }
    for x in &bad {
        println!("  [FAIL] {x}");
    }
    println!(
        "自检 {} 项，失败 {} 项",
        ok.len().saturating_add(bad.len()),
        bad.len()
    );
    let _ = fs::remove_dir_all(&base);
    u8::from(!bad.is_empty())
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut root_arg: Option<String> = None;
    let mut map_arg: Option<String> = None;
    let mut selftest_flag = false;
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--scan-root" => {
                i = i.saturating_add(1);
                root_arg = argv.get(i).cloned();
            }
            "--map" => {
                i = i.saturating_add(1);
                map_arg = argv.get(i).cloned();
            }
            "--check" => {}
            "--selftest" => selftest_flag = true,
            other => anyhow::bail!("未知参数：{other}"),
        }
        i = i.saturating_add(1);
    }
    if selftest_flag {
        return Ok(ExitCode::from(selftest()));
    }
    let root_dir = root_arg.map_or_else(|| root.join(DEFAULT_ROOT), PathBuf::from);
    let mapdir = map_arg.map_or_else(|| root_dir.join("映射"), PathBuf::from);
    println!("小节设计台账一致性门禁（第三十八件）");
    let res = run_gate(&root_dir, &mapdir)?;
    let mut n_fail: usize = 0;
    for (no, st, detail) in &res {
        println!("  {st} {no} {detail}");
        if st == "FAIL" {
            n_fail = n_fail.saturating_add(1);
        }
    }
    println!(
        "合计 {} 条：PASS {}／FAIL {}",
        res.len(),
        res.len().saturating_sub(n_fail),
        n_fail
    );
    Ok(ExitCode::from(u8::from(n_fail > 0)))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cn2int_matches_python() {
        assert_eq!(cn2int("7"), Some(7));
        assert_eq!(cn2int("一"), Some(1));
        assert_eq!(cn2int("十"), Some(10));
        assert_eq!(cn2int("十一"), Some(11));
        assert_eq!(cn2int("二十三"), Some(23));
        assert_eq!(cn2int("二十"), Some(20));
        assert_eq!(cn2int("七十"), Some(70));
        assert_eq!(cn2int("abc"), None);
    }

    #[test]
    fn py_reprs() {
        assert_eq!(py_list(&[]), "[]");
        assert_eq!(py_int_triples(&[(1, 1, 3)]), "[(1, 1, 3)]");
        assert_eq!(
            py_str_triples(&[("D1".into(), "FAIL".into(), "x".into())]),
            "[('D1', 'FAIL', 'x')]"
        );
    }
}
