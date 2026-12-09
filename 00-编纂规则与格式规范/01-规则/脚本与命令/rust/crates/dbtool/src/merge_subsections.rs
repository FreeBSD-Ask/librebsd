//! outline.txt 第四级小节行合并器（ADR-0020，Task 5.4b 唯一写者）。
//!
//! 把各卷 fragment（`映射/design/fragments/V{NN}.tsv`）按卷序合并进
//! `05-卷册大纲/目录/data/outline.txt`：复合键 `V{卷}/C{章}/S{节}/P{小节}` 状态机定位；
//! 放行条件＝`title-design/approved/V{NN}.title.ok` 存在且其 `ledger_sha256` 与当前
//! `title-design/V{NN}.tsv` 字节 sha256 一致（拒绝卷保留原行）；以 fragment 为真值做
//! 增／改／删，`--check` dry-run 报告漂移、`--write` 落盘、`--selftest` 合成夹具自检。
//! `--root` 语义为大纲根（默认 `05-卷册大纲`），与全局 `--root`（仓库根）同名，见 main.rs 预剥离。

use anyhow::Result;
use regex::Regex;
use sha2::{Digest, Sha256};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

const CN2: &str = "一二三四五六七八九十";
const FRAG_COLS: [&str; 5] = ["vol", "chapter", "sec_no", "sub_no", "title"];

macro_rules! esay {
    ($($arg:tt)*) => {{
        eprint!("{}{}", format!($($arg)*), crate::cli_io::nl());
        use std::io::Write as _;
        let _ = std::io::stderr().flush();
    }};
}

macro_rules! say {
    ($($arg:tt)*) => {{
        print!("{}{}", format!($($arg)*), crate::cli_io::nl());
        use std::io::Write as _;
        let _ = std::io::stdout().flush();
    }};
}

fn rx(pat: &str) -> Regex {
    Regex::new(pat).expect("内置正则应可编译")
}

fn cn_digit(c: char) -> Option<i32> {
    CN2.chars().position(|x| x == c).map(|i| i as i32 + 1)
}

fn cn2int(s: &str) -> Option<i32> {
    // 注意：str::find / position 返回字节偏移，中文数字须按 chars() 位置取（Python index 为字符序）。
    if !s.is_empty() && s.chars().all(|c| c.is_ascii_digit()) {
        return s.parse::<i32>().ok();
    }
    if s == "十" {
        return Some(10);
    }
    if let Some((a, b)) = s.split_once('十') {
        let bi = if b.is_empty() {
            Some(0)
        } else {
            b.chars().next().and_then(cn_digit)
        };
        if a.is_empty() {
            return Some(10 + bi.unwrap_or(0));
        }
        let ai = a.chars().next().and_then(cn_digit);
        if let (Some(ai), Some(bi)) = (ai, bi) {
            return Some(ai * 10 + bi);
        }
        return None;
    }
    if s.chars().count() == 1 {
        return cn_digit(s.chars().next().unwrap());
    }
    None
}

fn sha256_file(p: &Path) -> Option<String> {
    let bytes = fs::read(p).ok()?;
    let mut h = Sha256::new();
    h.update(&bytes);
    Some(hex(&h.finalize()))
}

fn hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{x:02x}")).collect()
}

struct Tsv {
    header: Vec<String>,
    rows: Vec<std::collections::HashMap<String, String>>,
}

fn read_tsv(p: &Path) -> Tsv {
    if !p.exists() {
        return Tsv {
            header: Vec::new(),
            rows: Vec::new(),
        };
    }
    let txt = fs::read_to_string(p).unwrap_or_default();
    let lines: Vec<&str> = txt.lines().filter(|l| !l.trim().is_empty()).collect();
    if lines.is_empty() {
        return Tsv {
            header: Vec::new(),
            rows: Vec::new(),
        };
    }
    let hdr: Vec<String> = lines[0].split('\t').map(|h| h.trim().to_string()).collect();
    let rows = lines[1..]
        .iter()
        .map(|ln| {
            let cells: Vec<&str> = ln.split('\t').collect();
            let mut m = std::collections::HashMap::new();
            for (i, h) in hdr.iter().enumerate() {
                m.insert(h.clone(), cells.get(i).copied().unwrap_or("").to_string());
            }
            m
        })
        .collect();
    Tsv { header: hdr, rows }
}

/// 放行卷集合 {vol: reason}。
fn approved_vols(mapdir: &Path) -> std::collections::BTreeMap<i32, String> {
    let mut ok = std::collections::BTreeMap::new();
    let td = mapdir.join("title-design");
    let ap = td.join("approved");
    let rd = match fs::read_dir(&ap) {
        Ok(rd) => rd,
        Err(_) => return ok,
    };
    let name_re = rx(r"^V(\d{1,3})\.title\.ok$");
    let mut names: Vec<String> = rd
        .filter_map(|e| e.ok())
        .filter_map(|e| e.file_name().to_str().map(|s| s.to_string()))
        .collect();
    names.sort();
    for fnm in names {
        let vn = match name_re
            .captures(&fnm)
            .and_then(|c| c[1].parse::<i32>().ok())
        {
            Some(v) => v,
            None => continue,
        };
        let ledger = td.join(format!("V{vn:02}.tsv"));
        let mut want: Option<String> = None;
        if let Ok(txt) = fs::read_to_string(ap.join(&fnm)) {
            for ln in txt.lines() {
                if ln.trim().to_lowercase().starts_with("ledger_sha256=") {
                    want = Some(ln.split('=').nth(1).unwrap_or("").trim().to_lowercase());
                    break;
                }
            }
        }
        match want {
            None => {
                ok.insert(vn, "拒绝：title.ok 无 ledger_sha256".into());
            }
            Some(_) if !ledger.exists() => {
                ok.insert(vn, format!("拒绝：台账 {} 缺", ledger.display()));
            }
            Some(w) if sha256_file(&ledger).as_deref() != Some(&w) => {
                ok.insert(
                    vn,
                    "拒绝：ledger_sha256 与当前台账不符（批准失效，须重批）".into(),
                );
            }
            _ => {
                ok.insert(vn, "OK".into());
            }
        }
    }
    ok
}

struct Frag {
    sub: i32,
    title: String,
    evidence: String,
}

/// fragments → {vol: {(M,N): [Frag]}}（已按 sub_no 升序）。
fn load_fragments(
    mapdir: &Path,
) -> std::collections::BTreeMap<i32, std::collections::BTreeMap<(i32, i32), Vec<Frag>>> {
    let mut out: std::collections::BTreeMap<
        i32,
        std::collections::BTreeMap<(i32, i32), Vec<Frag>>,
    > = std::collections::BTreeMap::new();
    let fdir = mapdir.join("design").join("fragments");
    let rd = match fs::read_dir(&fdir) {
        Ok(rd) => rd,
        Err(_) => return out,
    };
    let name_re = rx(r"^V(\d{1,3})\.tsv$");
    let mut names: Vec<String> = rd
        .filter_map(|e| e.ok())
        .filter_map(|e| e.file_name().to_str().map(|s| s.to_string()))
        .collect();
    names.sort();
    for fnm in names {
        let vn = match name_re
            .captures(&fnm)
            .and_then(|c| c[1].parse::<i32>().ok())
        {
            Some(v) => v,
            None => continue,
        };
        let tsv = read_tsv(&fdir.join(&fnm));
        if tsv.header.is_empty() {
            continue;
        }
        let missing: Vec<&str> = FRAG_COLS
            .iter()
            .filter(|c| !tsv.header.iter().any(|h| h == **c))
            .copied()
            .collect();
        if !missing.is_empty() {
            esay!("FATAL fragment {} 缺列 {:?}", fnm, missing);
            std::process::exit(2);
        }
        let sub_re = rx(r"^(\d{1,3})\.(\d{1,3})\.(\d{1,4})$");
        for r in &tsv.rows {
            let sub_no = r.get("sub_no").map(|s| s.trim()).unwrap_or("");
            let ms = match sub_re.captures(sub_no) {
                Some(c) => c,
                None => {
                    esay!("FATAL fragment {fnm} sub_no 形制非法：{sub_no:?}");
                    std::process::exit(2);
                }
            };
            let m = ms[1].parse::<i32>().unwrap_or(0);
            let n = ms[2].parse::<i32>().unwrap_or(0);
            let p = ms[3].parse::<i32>().unwrap_or(0);
            out.entry(vn)
                .or_default()
                .entry((m, n))
                .or_default()
                .push(Frag {
                    sub: p,
                    title: r
                        .get("title")
                        .map(|s| s.trim().to_string())
                        .unwrap_or_default(),
                    evidence: r
                        .get("evidence")
                        .map(|s| s.trim().to_string())
                        .unwrap_or_default(),
                });
        }
    }
    for v in out.values_mut() {
        for list in v.values_mut() {
            list.sort_by_key(|f| f.sub);
        }
    }
    out
}

fn sub_line(sec: (i32, i32), p: i32, title: &str, evid: &str) -> String {
    let num = format!("{}.{}.{}", sec.0, sec.1, p);
    if !evid.is_empty() {
        format!("  - {num} {title}@@〔{evid}〕")
    } else {
        format!("  - {num} {title}")
    }
}

struct St {
    v: Option<i32>,
    c: Option<i32>,
    sec: Option<(i32, i32)>,
    sec_subs_start: usize,
}

/// 节收尾：按 fragment 重写本节小节行（更新／插入／删除）。
fn flush_secsubs(
    st: &mut St,
    out: &mut Vec<String>,
    frags: &std::collections::BTreeMap<i32, std::collections::BTreeMap<(i32, i32), Vec<Frag>>>,
    allowed: &std::collections::BTreeMap<i32, String>,
    report: &mut Vec<String>,
    changed: &mut bool,
) {
    let (v, sec, start) = match (st.v, st.sec, st.sec_subs_start) {
        (Some(v), Some(sec), start) => (v, sec, start),
        _ => return,
    };
    let want: Option<&Vec<Frag>> = if allowed.get(&v).map(|s| s.as_str()) == Some("OK") {
        frags.get(&v).and_then(|m| m.get(&sec))
    } else {
        None
    };
    let want = match want {
        Some(w) => w,
        None => return,
    };
    let want_keys: std::collections::HashSet<i32> = want.iter().map(|f| f.sub).collect();
    let sub_re = rx(r"^  -\s+(\d{1,3})\.(\d{1,3})\.(\d{1,4})(\s+)(.*)$");
    let mut have: std::collections::HashSet<i32> = std::collections::HashSet::new();
    let mut body: Vec<(bool, String, i32)> = Vec::new();
    for ln in &out[start..] {
        match sub_re.captures(ln) {
            None => body.push((false, ln.clone(), 0)),
            Some(ms) => {
                let p = ms[3].parse::<i32>().unwrap_or(0);
                have.insert(p);
                body.push((true, ln.clone(), p));
            }
        }
    }
    let mut rebuilt: Vec<String> = Vec::new();
    let mut emitted: std::collections::HashSet<i32> = std::collections::HashSet::new();
    let mut inserted = false;
    for item in body {
        if !item.0 {
            if !inserted {
                for f in want {
                    if !emitted.contains(&f.sub) && !have.contains(&f.sub) {
                        rebuilt.push(sub_line(sec, f.sub, &f.title, &f.evidence));
                        emitted.insert(f.sub);
                        *changed = true;
                        report.push(format!(
                            "V{:02} {}.{}.{} 增 {:?}",
                            v,
                            sec.0,
                            sec.1,
                            f.sub,
                            f.title.chars().take(20).collect::<String>()
                        ));
                        inserted = true;
                    }
                }
            }
            rebuilt.push(item.1);
            continue;
        }
        let p = item.2;
        if want_keys.contains(&p) {
            let f = want.iter().find(|x| x.sub == p).unwrap();
            let new = sub_line(sec, p, &f.title, &f.evidence);
            if new != item.1 {
                *changed = true;
                report.push(format!(
                    "V{:02} {}.{}.{} 改 {:?}",
                    v,
                    sec.0,
                    sec.1,
                    p,
                    f.title.chars().take(20).collect::<String>()
                ));
            } else {
                report.push(format!("V{:02} {}.{}.{} 同", v, sec.0, sec.1, p));
            }
            rebuilt.push(new);
            emitted.insert(p);
        } else {
            *changed = true;
            report.push(format!(
                "V{:02} {}.{}.{} 删（fragment 外）",
                v, sec.0, sec.1, p
            ));
        }
    }
    if !inserted {
        for f in want {
            if !emitted.contains(&f.sub) && !have.contains(&f.sub) {
                rebuilt.push(sub_line(sec, f.sub, &f.title, &f.evidence));
                emitted.insert(f.sub);
                *changed = true;
                report.push(format!(
                    "V{:02} {}.{} 增 {:?}",
                    v,
                    sec.0,
                    sec.1,
                    f.title.chars().take(20).collect::<String>()
                ));
            }
        }
    }
    out.truncate(start);
    out.extend(rebuilt);
}

/// 合并 → (新全文 or None, 报告行列表, 拒绝卷存在)。None＝无变更。
fn merge(
    outline_path: &Path,
    frags: &std::collections::BTreeMap<i32, std::collections::BTreeMap<(i32, i32), Vec<Frag>>>,
    allowed: &std::collections::BTreeMap<i32, String>,
    strict: bool,
) -> (Option<String>, Vec<String>, bool) {
    let txt = fs::read_to_string(outline_path).unwrap_or_default();
    let mut lines: Vec<String> = txt.split('\n').map(|s| s.to_string()).collect();
    if lines.last().map(|s| s.is_empty()).unwrap_or(false) {
        lines.pop();
    }
    let mut report: Vec<String> = Vec::new();
    let mut changed = false;
    let mut st = St {
        v: None,
        c: None,
        sec: None,
        sec_subs_start: 0,
    };
    let mut out: Vec<String> = Vec::new();

    let vol_re = rx(r"^#\s*第\s*([一二三四五六七八九十]+)卷");
    let ch_re = rx(r"^##\s*第\s*(\d{1,3})\s*章");
    let sec_re = rx(r"^-(\s*)(\d{1,3})\.(\d{1,3})(\s+)(.*)$");
    let sub_re = rx(r"^  -\s+(\d{1,3})\.(\d{1,3})\.(\d{1,4})(\s+)(.*)$");

    for raw in &lines {
        let line = raw.trim_end().to_string();
        if let Some(ms) = vol_re.captures(&line) {
            flush_secsubs(&mut st, &mut out, frags, allowed, &mut report, &mut changed);
            st.sec = None;
            st.v = cn2int(&ms[1]);
            out.push(line);
            continue;
        }
        if let Some(ms) = ch_re.captures(&line) {
            flush_secsubs(&mut st, &mut out, frags, allowed, &mut report, &mut changed);
            st.sec = None;
            st.c = ms[1].parse::<i32>().ok();
            out.push(line);
            continue;
        }
        if let Some(ms) = sec_re.captures(&line) {
            if st.v.is_some() && st.c.is_some() {
                flush_secsubs(&mut st, &mut out, frags, allowed, &mut report, &mut changed);
                st.sec = Some((
                    ms[2].parse::<i32>().unwrap_or(0),
                    ms[3].parse::<i32>().unwrap_or(0),
                ));
                out.push(line);
                st.sec_subs_start = out.len();
                continue;
            }
        }
        if st.sec.is_some() && sub_re.is_match(&line) {
            out.push(line);
            continue;
        }
        flush_secsubs(&mut st, &mut out, frags, allowed, &mut report, &mut changed);
        st.sec = None;
        out.push(line);
    }
    flush_secsubs(&mut st, &mut out, frags, allowed, &mut report, &mut changed);

    for vn in frags.keys() {
        let r = match allowed.get(vn) {
            Some(r) => r.clone(),
            None => "拒绝：无 title.ok".to_string(),
        };
        if r != "OK" {
            report.push(format!("V{vn:02} {r}"));
        }
    }
    let refused = strict && report.iter().any(|r| r.contains("拒绝"));
    if refused {
        return (None, report, true);
    }
    if !changed {
        return (None, report, false);
    }
    let mut s = out.join("\n");
    s.push('\n');
    (Some(s), report, false)
}

fn parse(args: &[String]) -> Opts {
    let mut o = Opts {
        root: PathBuf::from("05-卷册大纲"),
        map: String::new(),
        vols: String::new(),
        write: false,
        check: false,
        strict: false,
        selftest: false,
    };
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--root" => {
                if i + 1 < args.len() {
                    o.root = PathBuf::from(&args[i + 1]);
                    i += 2;
                    continue;
                }
            }
            "--map" => {
                if i + 1 < args.len() {
                    o.map = args[i + 1].clone();
                    i += 2;
                    continue;
                }
            }
            "--vols" => {
                if i + 1 < args.len() {
                    o.vols = args[i + 1].clone();
                    i += 2;
                    continue;
                }
            }
            "--write" => o.write = true,
            "--check" => o.check = true,
            "--strict" => o.strict = true,
            "--selftest" => o.selftest = true,
            _ => {}
        }
        i += 1;
    }
    o
}

struct Opts {
    root: PathBuf,
    map: String,
    vols: String,
    write: bool,
    check: bool,
    strict: bool,
    selftest: bool,
}

fn main_flow(o: &Opts) -> i32 {
    if o.selftest {
        return cmd_selftest();
    }
    let mapdir: PathBuf = if o.map.is_empty() {
        o.root.join("映射")
    } else {
        PathBuf::from(&o.map)
    };
    let outline_p = o.root.join("目录").join("data").join("outline.txt");
    if !outline_p.exists() {
        say!("FATAL 缺 {}", outline_p.display());
        return 2;
    }
    let mut allowed = approved_vols(&mapdir);
    if !o.vols.is_empty() {
        let keep: std::collections::HashSet<i32> = o
            .vols
            .split(',')
            .map(|t| {
                let t = t.trim();
                if t.chars().all(|c| c.is_ascii_digit()) && !t.is_empty() {
                    t.parse::<i32>().unwrap_or(0)
                } else {
                    cn2int(t.strip_prefix('第').unwrap_or(t)).unwrap_or(0)
                }
            })
            .collect();
        for vn in allowed.keys().copied().collect::<Vec<_>>() {
            if !keep.contains(&vn) {
                allowed.insert(vn, "跳过：--vols 过滤".into());
            }
        }
    }
    let frags = load_fragments(&mapdir);
    if frags.is_empty() {
        say!("合并器：零态（无 fragment）——outline 不动");
        return 0;
    }
    let (new, report, refused) = merge(&outline_p, &frags, &allowed, o.strict);
    for r in &report {
        say!("  {r}");
    }
    if refused {
        say!("合并器：存在拒绝卷（--strict）");
        return 1;
    }
    match new {
        None => {
            say!("合并器：无变更（幂等）");
            0
        }
        Some(txt) => {
            if o.write {
                fs::write(&outline_p, txt).expect("写 outline.txt 失败");
                say!("合并器：已写盘（UTF-8 无 BOM、LF）——请随即跑 assemble_index.py 重装配＋L19");
                0
            } else {
                say!("合并器：dry-run 有变更（--write 落盘）");
                1
            }
        }
    }
}

fn mk(path: &Path, text: &str) {
    if let Some(d) = path.parent() {
        let _ = fs::create_dir_all(d);
    }
    let _ = fs::write(path, text);
}

fn cmd_selftest() -> i32 {
    let base = std::env::temp_dir().join(format!("merge_subs_selftest_{}", std::process::id()));
    let _ = fs::remove_dir_all(&base);
    let mut ok: Vec<String> = Vec::new();
    let mut bad: Vec<String> = Vec::new();
    let root = base.join("05-卷册大纲");
    let mapdir = root.join("映射");
    let outline_p = root.join("目录").join("data").join("outline.txt");
    let ledger = mapdir.join("title-design").join("V01.tsv");
    let ap_ok = mapdir
        .join("title-design")
        .join("approved")
        .join("V01.title.ok");
    let frag = mapdir.join("design").join("fragments").join("V01.tsv");
    mk(
        &outline_p,
        "# 第一卷  合成甲\n## 第 1 章 甲一\n- 1.1 甲一节\n- 1.2 甲二节\n",
    );
    mk(&ledger, "subsection_id\ttitle\nV01.1.1.1\t甲一一\n");
    mk(
        &ap_ok,
        &format!(
            "kind=title\nvol=V01\nledger_sha256={}\n",
            sha256_file(&ledger).unwrap_or_default()
        ),
    );
    mk(
        &frag,
        "vol\tchapter\tsec_no\tsub_no\ttitle\tstatus\tevidence\n01\t1\t1.1\t1.1.1\t甲一一\t已批\t\n01\t1\t1.1\t1.1.2\t甲一二\t空骨架\t\n",
    );

    // 正例 1：有变更；写回后幂等二跑零差
    let (new, _rep, _) = merge(
        &outline_p,
        &load_fragments(&mapdir),
        &approved_vols(&mapdir),
        false,
    );
    let has_change = new
        .as_deref()
        .map(|t| t.contains("1.1.1") && t.contains("1.1.2"))
        .unwrap_or(false);
    if has_change {
        ok.push("正例 有变更".into());
    } else {
        bad.push("正例 有变更".into());
    }
    if let Some(t) = &new {
        mk(&outline_p, t);
    }
    let new2 = merge(
        &outline_p,
        &load_fragments(&mapdir),
        &approved_vols(&mapdir),
        false,
    )
    .0;
    if new2.is_none() {
        ok.push("正例 幂等二跑零差".into());
    } else {
        bad.push("正例 幂等二跑零差".into());
    }

    // 正例 2：fragment 删行 → outline 同步删
    mk(
        &frag,
        "vol\tchapter\tsec_no\tsub_no\ttitle\tstatus\tevidence\n01\t1\t1.1\t1.1.1\t甲一一\t已批\t\n",
    );
    let new3 = merge(
        &outline_p,
        &load_fragments(&mapdir),
        &approved_vols(&mapdir),
        false,
    )
    .0;
    let deleted = new3
        .as_deref()
        .map(|t| !t.contains("1.1.2"))
        .unwrap_or(false);
    if deleted {
        ok.push("正例 删行同步".into());
    } else {
        bad.push("正例 删行同步".into());
    }
    // 恢复两行 fragment 与正例全文
    mk(
        &frag,
        "vol\tchapter\tsec_no\tsub_no\ttitle\tstatus\tevidence\n01\t1\t1.1\t1.1.1\t甲一一\t已批\t\n01\t1\t1.1\t1.1.2\t甲一二\t空骨架\t\n",
    );
    if let Some(t) = &new {
        mk(&outline_p, t);
    }

    // 负向 1：改台账不重批（hash 失效）→ 拒绝且 outline 不动
    mk(&ledger, "subsection_id\ttitle\nV01.1.1.1\t改题\n");
    let before = fs::read_to_string(&outline_p).unwrap_or_default();
    let (new4, rep4, _) = merge(
        &outline_p,
        &load_fragments(&mapdir),
        &approved_vols(&mapdir),
        false,
    );
    if new4.is_none() && fs::read_to_string(&outline_p).unwrap_or_default() == before {
        ok.push("负向 hash 失效拒绝".into());
    } else {
        bad.push("负向 hash 失效拒绝".into());
    }
    // 负向 2：strict 下拒绝卷的报告含「拒绝」
    if rep4.iter().any(|r| r.contains("拒绝")) {
        ok.push("负向 strict 报告拒绝".into());
    } else {
        bad.push("负向 strict 报告拒绝".into());
    }

    let _ = fs::remove_dir_all(&base);
    for x in &ok {
        say!("  [PASS] {x} ");
    }
    for x in &bad {
        say!("  [FAIL] {x} ");
    }
    say!("自检 {} 项，失败 {} 项", ok.len() + bad.len(), bad.len());
    if bad.is_empty() { 0 } else { 1 }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let o = parse(args);
    // --root 是大纲根（默认 05-卷册大纲）；全局 --root（仓库根）已在 main.rs 预剥离回填。
    let base = root.join(&o.root);
    let effective = Opts {
        root: base,
        map: o.map.clone(),
        vols: o.vols.clone(),
        write: o.write,
        check: o.check,
        strict: o.strict,
        selftest: o.selftest,
    };
    Ok(ExitCode::from(main_flow(&effective) as u8))
}
