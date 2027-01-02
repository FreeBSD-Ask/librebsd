//! `dbtool audit-note-xref` —— 第十四件门禁：目录页注文引用四判据
//! （移植 `audit_note_xref.py`；只读，不写盘）。
//!
//! 对象：内容层 `05-卷册大纲/目录/data/outline.txt`（卷／章／节题与 `@@` 注的
//! 唯一编辑入口）；P4 另读页面数据层 `05-卷册大纲/目录/data/catalog.json` 的 `refs`。
//!
//! 判据（与 Python 版逐项一致）：
//!   P1 引号节名存在性（FAIL）：注内 `N.M“节名”` 引号节名须与现存节题匹配。
//!   P2 章号与节号存在性（FAIL）：注内「第X卷 第 Y 章 · Z.W」指位须真实存在；
//!      显式标注「旧／原／迁入／并入／拆分」等溯源声明者（非现行指位）剔除。
//!   P3 自指卷号（仅复核清单，不判 FAIL）：指向「本卷第 Y 章」者列出供人工复核。
//!   P4 ref 编号著录完备性（FAIL）：注内 `ref N` 须在 `catalog.json#refs` 有非空
//!      著录；`SRC-mat:N` 系内部史料编号，不在判据面内。
//!   P5 主体—谓词误配（仅复核清单，不判 FAIL）：三类高频误配模式列入 `--list`。
//!
//! 输出版式、明细集合与退出码对齐 Python：P1／P2／P4 任一命中 → 打印 `FAIL：`
//! 汇总并退出码 1；否则 PASS，退出码 0。`--list` 只打印 P3／P5 清单，恒退出码 0。
//! `--selftest` 以等价夹具自证判据非空（含 P1／P2／P4 正向、干净件负向与 T3）。
//!
//! 已知边界（与 Python 不同处，均不影响现行内容源）：①汉字卷号无法解析时
//! Python 抛 ValueError，此处按“未知卷”处理（不产生命中）；②`catalog.json#refs`
//! 出现非字符串非空值（Python 会在 `.strip()` 处抛异常）时此处按空著录处理；
//! ③P1／P2 明细中的 `…[:N]` 截取按字符计，与 Python 码点口径一致；④内容源或
//! `catalog.json` 缺失／无法解析时 Python 抛 traceback（退出码 1），此处由入口
//! 统一报 `[FAIL]` 并退出码 2。

use anyhow::{Result, bail};
use regex::Regex;
use std::collections::{HashMap, HashSet};
use std::fs;
use std::path::Path;
use std::process::ExitCode;
use std::sync::OnceLock;

/// 中文数字字符集（与 Python `CN` 的键同集：〇—九、十、百）。
const CN_CHARS: &str = "〇一二三四五六七八九十百";

fn cn_digit(s: &str) -> Option<i64> {
    let mut it = s.chars();
    let c = it.next()?;
    if it.next().is_some() {
        return None;
    }
    match c {
        '〇' => Some(0),
        '一' => Some(1),
        '二' => Some(2),
        '三' => Some(3),
        '四' => Some(4),
        '五' => Some(5),
        '六' => Some(6),
        '七' => Some(7),
        '八' => Some(8),
        '九' => Some(9),
        '十' => Some(10),
        _ => None,
    }
}

/// 汉字数字 → 整数（位值解析，等价 Python `cn2int`）。
fn cn2int(s: &str) -> Option<i64> {
    let s = s.trim();
    if s.is_empty() {
        return None;
    }
    if s.chars().all(|c| c.is_ascii_digit()) {
        return s.parse().ok();
    }
    if let Some(pos) = s.find('百') {
        let (a, rest) = s.split_at(pos);
        let b = &rest['百'.len_utf8()..];
        if !a.is_empty() && cn_digit(a).is_none() {
            return None;
        }
        let av = (if a.is_empty() { 1 } else { cn_digit(a)? }).saturating_mul(100);
        if b.is_empty() {
            return Some(av);
        }
        return Some(av.saturating_add(cn2int(b)?));
    }
    if let Some(pos) = s.find('十') {
        let (a, rest) = s.split_at(pos);
        let b = &rest['十'.len_utf8()..];
        if (!a.is_empty() && cn_digit(a).is_none()) || (!b.is_empty() && cn_digit(b).is_none()) {
            return None;
        }
        let av = if a.is_empty() { 1 } else { cn_digit(a)? };
        let bv = if b.is_empty() { 0 } else { cn_digit(b)? };
        return Some(av.saturating_mul(10).saturating_add(bv));
    }
    if s.chars().count() == 1 {
        return cn_digit(s);
    }
    None
}

fn compile(cell: &'static OnceLock<Regex>, pat: &str) -> &'static Regex {
    cell.get_or_init(|| Regex::new(pat).expect("静态正则"))
}

fn vol_title_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, &format!("^第([{CN_CHARS}]+)卷"))
}

fn ch_title_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, r"^第\s*(\d+)\s*章")
}

fn sec_line_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, r"^- (\d+)\.(\d+)\s+")
}

fn cn_vol_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, &format!("第([{CN_CHARS}]+)卷"))
}

fn ar_vol_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, r"卷\s*(\d+)")
}

fn ch_ref_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, r"第\s*(\d+)\s*章")
}

/// Python `SEC` 为 `(?<!\d)(\d+)\.(\d+)(?!\d)`；Rust regex 不支持环视，改由
/// `sec_raw_re` 逐个捕获后手工核对前后边界。
fn sec_raw_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, r"(\d+)\.(\d+)")
}

fn qname_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, r#"(\d+)\.(\d+)[“"]([^”"]{1,50})[”"]"#)
}

fn proven_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(
        &R,
        r"(自第?[〇一二三四五六七八九十百\d]+卷\s*旧\d+|自\s*\d+\s*旧|原第[〇一二三四五六七八九十百]+卷|\b原\b|旧第\d+章|旧\s*第?\d+[\.\d]*\s*章?|迁入|并入|拆分|移入|迁自|沿用冻结|体例调整|注销|失据|按先例|源自卷)",
    )
}

fn live_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, r"分工|另见|正身|见|归|指")
}

fn ref_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, r"\bref\s?(\d{1,5})")
}

fn split_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, r"[；;。]\s*")
}

fn norm_re_head() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, r"^\d+\.\d+\s*")
}

fn norm_re_ws() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    compile(&R, r"\s+")
}

fn subject_patterns() -> [(&'static Regex, &'static str); 3] {
    static FOUND: OnceLock<Regex> = OnceLock::new();
    static PROJ: OnceLock<Regex> = OnceLock::new();
    static OS: OnceLock<Regex> = OnceLock::new();
    [
        (
            compile(&FOUND, r"基金会[^。；〔〕]{0,14}(发布|释出|发行)"),
            "基金会（法人）＋版本／发行谓词：制品面应归项目或发布工程团队",
        ),
        (
            compile(
                &PROJ,
                r"项目[^。；〔〕]{0,10}(注册|年报|财务报表|商标权|法人登记)",
            ),
            "项目（共同体）＋法人谓词：法人面应归基金会",
        ),
        (
            compile(&OS, r"操作系统[^。；〔〕]{0,10}(选举|改选|任命)"),
            "操作系统（制品）＋授权结构谓词：职位面应归团队与职位",
        ),
    ]
}

fn norm(s: &str) -> String {
    let head = norm_re_head().replace(s, "");
    norm_re_ws().replace_all(&head, "").into_owned()
}

/// Python 的 `s[:n]` 按码点截取。
fn take_chars(s: &str, n: usize) -> String {
    s.chars().take(n).collect()
}

/// Python `SEC.search` 的等价实现（首个满足前后非数字边界的 `N.M`）。
fn find_sec(s: &str) -> Option<(u32, u32)> {
    for m in sec_raw_re().captures_iter(s) {
        let whole = m.get(0)?;
        let before = s[..whole.start()].chars().next_back();
        let after = s[whole.end()..].chars().next();
        let bad_before = before.is_some_and(char::is_numeric);
        let bad_after = after.is_some_and(char::is_numeric);
        if bad_before || bad_after {
            continue;
        }
        let n = m[1].parse::<u32>().ok()?;
        let mm = m[2].parse::<u32>().ok()?;
        return Some((n, mm));
    }
    None
}

/// 卷引用：先 CN 卷（`第X卷`）后阿拉伯卷（`卷 N`），与 Python 追加顺序一致。
fn iter_volrefs(s: &str) -> Vec<(Option<i64>, usize)> {
    let mut out = Vec::new();
    for c in cn_vol_re().captures_iter(s) {
        if let Some(whole) = c.get(0) {
            let pos = s[..whole.start()].chars().count();
            out.push((cn2int(&c[1]), pos));
        }
    }
    for c in ar_vol_re().captures_iter(s) {
        if let Some(whole) = c.get(0) {
            let pos = s[..whole.start()].chars().count();
            out.push((c[1].parse::<i64>().ok(), pos));
        }
    }
    out
}

/// 一个卷 token 的子句：`(vol, char_pos, tail)`。
fn clauses(seg: &str, chars: &[char]) -> Vec<(i64, usize, String)> {
    let vr: Vec<(i64, usize)> = iter_volrefs(seg)
        .into_iter()
        .filter_map(|(v, p)| v.map(|v| (v, p)))
        .collect();
    let n = chars.len();
    let mut out = Vec::with_capacity(vr.len());
    for (k, &(v, p)) in vr.iter().enumerate() {
        let end = vr.get(k.saturating_add(1)).map_or(n, |x| x.1);
        let lo = p.min(n);
        let hi = end.min(n);
        let tail = if lo >= hi {
            String::new()
        } else {
            chars[lo..hi].iter().collect()
        };
        out.push((v, p, tail));
    }
    out
}

/// 卷→章之后 ≤16 字符内出现指位动词视为活指位。
fn live_from(chars: &[char], end_char: usize) -> bool {
    if end_char >= chars.len() {
        return false;
    }
    let hi = (end_char.saturating_add(16)).min(chars.len());
    let window: String = chars[end_char..hi].iter().collect();
    live_re().is_match(&window)
}

#[derive(Default)]
struct Outline {
    /// 行序（0 基）→ 该行所处卷号。
    vol_by_ln: Vec<Option<i64>>,
    chapters: HashMap<i64, HashSet<u32>>,
    sections: HashMap<(i64, u32), HashSet<(u32, u32)>>,
    title: HashMap<(i64, u32, u32, u32), String>,
}

impl Outline {
    fn new(lines: &[&str]) -> Self {
        let mut o = Outline {
            vol_by_ln: vec![None; lines.len()],
            ..Default::default()
        };
        let mut vol: Option<i64> = None;
        let mut ch: Option<u32> = None;
        for (i, l) in lines.iter().enumerate() {
            if let Some(sub) = l.strip_prefix("# ") {
                vol = vol_title_re().captures(sub).and_then(|c| cn2int(&c[1]));
                ch = None;
                if let Some(v) = vol.filter(|v| *v != 0) {
                    o.chapters.entry(v).or_default();
                }
            } else if let Some(sub) = l.strip_prefix("## ") {
                ch = ch_title_re()
                    .captures(sub)
                    .and_then(|c| c[1].parse::<u32>().ok());
                if let (Some(v), Some(c)) = (vol.filter(|v| *v != 0), ch.filter(|c| *c != 0))
                    && let Some(set) = o.chapters.get_mut(&v)
                {
                    set.insert(c);
                }
            } else if let Some(body) = l.strip_prefix("- ")
                && let Some(c) = sec_line_re().captures(l)
                && let (Some(v), Some(cn)) = (vol.filter(|v| *v != 0), ch.filter(|c| *c != 0))
            {
                let n = c[1].parse::<u32>().unwrap_or(u32::MAX);
                let mm = c[2].parse::<u32>().unwrap_or(u32::MAX);
                o.sections.entry((v, cn)).or_default().insert((n, mm));
                let title = body.split("@@").next().unwrap_or("").trim().to_string();
                o.title.insert((v, cn, n, mm), title);
            }
            o.vol_by_ln[i] = vol;
        }
        o
    }

    fn has_ch(&self, vol: i64, ch: u32) -> bool {
        self.chapters.get(&vol).is_some_and(|s| s.contains(&ch))
    }

    fn has_sec(&self, vol: i64, ch: u32, n: u32, mm: u32) -> bool {
        self.sections
            .get(&(vol, ch))
            .is_some_and(|s| s.contains(&(n, mm)))
    }

    fn sec_title(&self, vol: i64, ch: u32, n: u32, mm: u32) -> Option<&str> {
        self.title.get(&(vol, ch, n, mm)).map(String::as_str)
    }
}

#[derive(Default)]
struct Hits {
    p1: Vec<(usize, String, String)>,
    p2: Vec<(usize, String, String)>,
    p3: Vec<(usize, String)>,
}

fn scan(o: &Outline, lines: &[&str]) -> Hits {
    let mut h = Hits::default();
    for (idx, line) in lines.iter().enumerate() {
        if !(line.contains("@@")
            || line.contains("分工")
            || line.contains("另见")
            || line.contains("归第"))
        {
            continue;
        }
        let i = idx.saturating_add(1);
        let own = o.vol_by_ln.get(idx).copied().flatten();
        let line_chars: Vec<char> = line.chars().collect();

        for seg in split_re().split(line) {
            if proven_re().is_match(seg) {
                continue;
            }
            let seg_chars: Vec<char> = seg.chars().collect();
            let cls = clauses(seg, &seg_chars);

            // P2：章号／节号存在性。
            for (vol, _pos, tail) in &cls {
                let tc: Vec<char> = tail.chars().collect();
                let head = take_chars(tail, 28);
                let Some(cm) = ch_ref_re().captures(&head) else {
                    continue;
                };
                let whole = cm.get(0).expect("整匹配");
                let m_end = head[..whole.start()]
                    .chars()
                    .count()
                    .saturating_add(whole.as_str().chars().count());
                if !live_from(&tc, m_end) {
                    continue;
                }
                let ch = match cm[1].parse::<u32>() {
                    Ok(c) => c,
                    Err(_) => continue,
                };
                if !o.has_ch(*vol, ch) {
                    h.p2.push((
                        i,
                        format!("章号不存在：第{vol}卷 第{ch}章"),
                        seg.to_string(),
                    ));
                    continue;
                }
                let sec_head: String = tc[m_end..].iter().take(20).collect();
                if let Some((n, mm)) = find_sec(&sec_head)
                    && !o.has_sec(*vol, ch, n, mm)
                {
                    h.p2.push((
                        i,
                        format!("节号不存在：第{vol}卷第{ch}章 {n}.{mm}"),
                        seg.to_string(),
                    ));
                }
            }

            // P1：引号节名存在性。
            for qm in qname_re().captures_iter(seg) {
                let whole = qm.get(0).expect("整匹配");
                let qstart = seg[..whole.start()].chars().count();
                let quoted = &qm[3];
                let (n, mm) = match (qm[1].parse::<u32>(), qm[2].parse::<u32>()) {
                    (Ok(n), Ok(mm)) => (n, mm),
                    _ => continue,
                };
                let mut host: Option<(i64, u32)> = None;
                if let Some((v, _p, tail)) = cls.iter().rev().find(|cl| cl.1 < qstart) {
                    let tc: Vec<char> = tail.chars().collect();
                    let head = take_chars(tail, 28);
                    if let Some(cm) = ch_ref_re().captures(&head) {
                        let w = cm.get(0).expect("整匹配");
                        let c_end = head[..w.start()]
                            .chars()
                            .count()
                            .saturating_add(w.as_str().chars().count());
                        if live_from(&tc, c_end)
                            && let Ok(c) = cm[1].parse::<u32>()
                            && o.has_ch(*v, c)
                        {
                            host = Some((*v, c));
                        }
                    }
                }
                if let Some((v, c)) = host
                    && o.has_sec(v, c, n, mm)
                {
                    let t = norm(o.sec_title(v, c, n, mm).unwrap_or(""));
                    let q = norm(quoted);
                    if !t.is_empty() && !q.is_empty() && !t.contains(&q) && !q.contains(&t) {
                        h.p1.push((
                            i,
                            format!(
                                "引号节名不符：第{v}卷第{c}章 {n}.{mm} 引「{quoted}」实为「{}」",
                                take_chars(&t, 20)
                            ),
                            seg.to_string(),
                        ));
                    }
                }
            }
        }

        // P3：自指卷号复核清单。
        if let Some(own_v) = own {
            for (vol, pos) in iter_volrefs(line) {
                if vol == Some(own_v) {
                    let head: String = line_chars.iter().skip(pos).take(20).collect();
                    if ch_ref_re().is_match(&head) {
                        h.p3.push((i, line.trim().to_string()));
                        break;
                    }
                }
            }
        }
    }
    h
}

/// P4：注文 `ref N` 须在 `catalog.json#refs` 有非空著录。
fn scan_refs(
    lines: &[&str],
    refs: &HashMap<String, String>,
    o: Option<&Outline>,
) -> HashMap<String, Vec<(usize, String)>> {
    let mut bad: HashMap<String, Vec<(usize, String)>> = HashMap::new();
    for (idx, line) in lines.iter().enumerate() {
        for m in ref_re().captures_iter(line) {
            let rid = m[1].to_string();
            let ok = refs.get(&rid).is_some_and(|s| !s.trim().is_empty());
            if ok {
                continue;
            }
            let vol = o.and_then(|o| o.vol_by_ln.get(idx).copied().flatten());
            let label = vol.map_or_else(|| "?".into(), |v| format!("卷{v}"));
            bad.entry(rid)
                .or_default()
                .push((idx.saturating_add(1), label));
        }
    }
    bad
}

/// P5：主体—谓词误配复核清单（不判 FAIL）。
fn scan_subject_agency(lines: &[&str]) -> Vec<(usize, String, String)> {
    let mut out = Vec::new();
    for (idx, line) in lines.iter().enumerate() {
        if !(line.contains("@@") || line.contains("分工") || line.contains("另见")) {
            continue;
        }
        for (rx, why) in subject_patterns() {
            if rx.is_match(line) {
                out.push((
                    idx.saturating_add(1),
                    why.to_string(),
                    take_chars(line.trim(), 140),
                ));
            }
        }
    }
    out
}

struct Args {
    list: bool,
    selftest: bool,
}

fn parse(argv: &[String]) -> Result<Args> {
    let mut args = Args {
        list: false,
        selftest: false,
    };
    for a in argv {
        match a.as_str() {
            "--list" => args.list = true,
            "--selftest" => args.selftest = true,
            other => bail!("未知参数：{other}"),
        }
    }
    Ok(args)
}

pub fn run(repo: &Path, argv: &[String]) -> Result<ExitCode> {
    let args = parse(argv)?;
    if args.selftest {
        return selftest();
    }

    let outline = repo
        .join("05-卷册大纲")
        .join("目录")
        .join("data")
        .join("outline.txt");
    let catalog = repo
        .join("05-卷册大纲")
        .join("目录")
        .join("data")
        .join("catalog.json");

    let raw = fs::read_to_string(&outline)?;
    // Python `read_text` 通用换行：CRLF／CR 归一为 LF。
    let normalized = raw.replace("\r\n", "\n").replace('\r', "\n");
    let lines: Vec<&str> = normalized.split('\n').collect();
    let o = Outline::new(&lines);

    let cat = fs::read_to_string(&catalog)?;
    let json: serde_json::Value = serde_json::from_str(&cat)?;
    let refs: HashMap<String, String> = json
        .get("refs")
        .and_then(|v| v.as_object())
        .map_or_default(|m| {
            m.iter()
                .filter_map(|(k, v)| v.as_str().map(|s| (k.clone(), s.to_string())))
                .collect()
        });

    let h = scan(&o, &lines);
    let p4 = scan_refs(&lines, &refs, Some(&o));
    let p5 = scan_subject_agency(&lines);

    let n_ref: usize = lines.iter().map(|l| ref_re().find_iter(l).count()).sum();
    let mut ids: HashSet<&str> = HashSet::new();
    for l in &lines {
        for m in ref_re().captures_iter(l) {
            ids.insert(m.get(1).expect("分组").as_str());
        }
    }
    let n_ref_id = ids.len();

    if args.list {
        println!("P3 自指卷号复核清单（人工复核，不判 FAIL）：");
        for (i, l) in &h.p3 {
            println!("  L{i}: {l}");
        }
        println!("P5 主体—谓词误配复核清单（人工复核，不判 FAIL）：");
        for (i, why, txt) in &p5 {
            println!("  L{i}: {why}");
            println!("      {txt}");
        }
        return Ok(ExitCode::SUCCESS);
    }

    for (i, why, txt) in &h.p1 {
        println!("[P1] L{i} {why}\n    {}", take_chars(txt, 130));
    }
    for (i, why, txt) in &h.p2 {
        println!("[P2] L{i} {why}\n    {}", take_chars(txt, 130));
    }
    let mut keys: Vec<&String> = p4.keys().collect();
    keys.sort_by_key(|k| k.parse::<i64>().unwrap_or(i64::MAX));
    for rid in keys {
        let locs = &p4[rid];
        let joined = locs
            .iter()
            .take(4)
            .map(|(i, v)| format!("L{i}（{v}）"))
            .collect::<Vec<_>>()
            .join("、");
        let dots = if locs.len() > 4 { "…" } else { "" };
        println!(
            "[P4] ref {rid} 未著录（catalog.json#refs 无非空著录）；出现 {} 处：{joined}{dots}",
            locs.len()
        );
    }
    if !h.p1.is_empty() || !h.p2.is_empty() || !p4.is_empty() {
        let p4_locs: usize = p4.values().map(Vec::len).sum();
        println!(
            "FAIL：P1 {} 条，P2 {} 条，P4 ref 未著录 {} 个编号／{p4_locs} 处",
            h.p1.len(),
            h.p2.len(),
            p4.len()
        );
        return Ok(ExitCode::from(1));
    }
    if !p5.is_empty() {
        println!(
            "[P5] 主体—谓词误配复核清单（{} 条，不判 FAIL，--list 查看）：",
            p5.len()
        );
        for (i, why, txt) in p5.iter().take(8) {
            println!("  L{i}: {why}");
            println!("      {txt}");
        }
    }
    println!(
        "PASS：P1/P2 无失效；P4 ref 著录完备（{n_ref} 处引用／{n_ref_id} 个编号）；\
         P3 自指复核 {} 条、P5 主体误配 {} 条（--list 查看）",
        h.p3.len(),
        p5.len()
    );
    Ok(ExitCode::SUCCESS)
}

fn cn2int_ok() -> bool {
    let cases: [(&str, i64); 12] = [
        ("九", 9),
        ("十", 10),
        ("十二", 12),
        ("十四", 14),
        ("十九", 19),
        ("二十", 20),
        ("二十一", 21),
        ("三十", 30),
        ("三十九", 39),
        ("四十九", 49),
        ("一百", 100),
        ("〇", 0),
    ];
    cases.iter().all(|(k, v)| cn2int(k) == Some(*v))
}

fn py_sorted_keys(p4: &HashMap<String, Vec<(usize, String)>>) -> String {
    let mut keys: Vec<&String> = p4.keys().collect();
    keys.sort();
    let inner = keys
        .iter()
        .map(|k| format!("'{k}'"))
        .collect::<Vec<_>>()
        .join(", ");
    format!("[{inner}]")
}

fn selftest() -> Result<ExitCode> {
    // P1／P2 正向夹具（与 Python `--selftest` 同件）。
    let src = [
        "# 第一卷  A",
        "## 第 1 章  c",
        "- 1.1 x@@〔第三十三卷第 12 章分工〕",
        "## 第 5 章  z",
        "- 5.9 标题甲@@〔第一卷第 5 章 5.9“双柱”节分工〕",
    ];
    let o = Outline::new(&src);
    let h = scan(&o, &src);
    let hit = h.p2.iter().any(|e| e.2.contains("第三十三卷"))
        && h.p1.iter().any(|e| e.2.contains("双柱"));

    // P4 正反夹具：未著录 99999 命中，已著录 12 不命中。
    let mut refs = HashMap::new();
    refs.insert("12".to_string(), "X. 有著录[M]. 2020.".to_string());
    let p4 = scan_refs(
        &[
            "a@@〔溯源：ref 99999（未著录）〕",
            "b@@〔溯源：ref 12（已著录）〕",
        ],
        &refs,
        None,
    );
    let hit4 = p4.contains_key("99999") && !p4.contains_key("12");

    // 干净件负向夹具：P1（引号节名与节题一致）、P2（章／节均存在）、P4（ref 已著录）均零命中。
    let clean = [
        "# 第一卷  A",
        "## 第 5 章  z",
        "- 5.9 标题甲@@〔第一卷第 5 章 5.9“标题甲”节分工：另见 ref 12〕",
    ];
    let co = Outline::new(&clean);
    let ch = scan(&co, &clean);
    let clean_ok =
        ch.p1.is_empty() && ch.p2.is_empty() && scan_refs(&clean, &refs, Some(&co)).is_empty();

    let rc_cn = cn2int_ok();
    let ok = hit && hit4 && clean_ok && rc_cn;
    println!(
        "selftest: {} (P1 {}, P2 {}, P4 {})",
        if ok { "PASS" } else { "FAIL" },
        h.p1.len(),
        h.p2.len(),
        py_sorted_keys(&p4)
    );
    println!(
        "T3 cn2int 位值解析: {}",
        if rc_cn { "PASS" } else { "FAIL" }
    );
    Ok(ExitCode::from(u8::from(!ok)))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn fixture() -> ([&'static str; 5], Outline) {
        let lines = [
            "# 第一卷  A",
            "## 第 1 章  c",
            "- 1.1 x@@〔第三十三卷第 12 章分工〕",
            "## 第 5 章  z",
            "- 5.9 标题甲@@〔第一卷第 5 章 5.9“双柱”节分工〕",
        ];
        let o = Outline::new(&lines);
        (lines, o)
    }

    #[test]
    fn cn_numerals_match_python() {
        for (s, v) in [
            ("九", 9),
            ("十", 10),
            ("十二", 12),
            ("十四", 14),
            ("十九", 19),
            ("二十", 20),
            ("二十一", 21),
            ("三十", 30),
            ("三十九", 39),
            ("四十九", 49),
            ("一百", 100),
            ("〇", 0),
        ] {
            assert_eq!(cn2int(s), Some(v), "{s}");
        }
        assert_eq!(cn2int(""), None);
    }

    #[test]
    fn outline_parses_vol_ch_sec_title() {
        let (_, o) = fixture();
        assert!(o.has_ch(1, 1));
        assert!(o.has_ch(1, 5));
        assert!(o.has_sec(1, 5, 5, 9));
        assert_eq!(o.sec_title(1, 5, 5, 9), Some("5.9 标题甲"));
        assert!(!o.has_ch(33, 12));
    }

    #[test]
    fn p2_missing_chapter_detected() {
        let (lines, o) = fixture();
        let h = scan(&o, &lines);
        assert_eq!(h.p2.len(), 1);
        assert!(h.p2[0].1.contains("章号不存在"));
    }

    #[test]
    fn p1_quoted_title_mismatch_detected_and_match_passes() {
        let (lines, o) = fixture();
        let h = scan(&o, &lines);
        assert_eq!(h.p1.len(), 1);
        assert!(h.p1[0].1.contains("引号节名不符"));

        let clean = [
            "# 第一卷  A",
            "## 第 5 章  z",
            "- 5.9 标题甲@@〔第一卷第 5 章 5.9“标题甲”节分工〕",
        ];
        let co = Outline::new(&clean);
        assert!(scan(&co, &clean).p1.is_empty());
    }

    #[test]
    fn p2_existing_chapter_and_section_pass() {
        let clean = [
            "# 第一卷  A",
            "## 第 5 章  z",
            "- 5.9 标题甲@@〔第一卷第 5 章 5.9 节另见〕",
        ];
        let co = Outline::new(&clean);
        assert!(scan(&co, &clean).p2.is_empty());
        // 章存在但节不存在 → P2 命中。
        let bad = [
            "# 第一卷  A",
            "## 第 5 章  z",
            "- 5.9 标题甲@@〔第一卷第 5 章 5.8 节另见〕",
        ];
        let bo = Outline::new(&bad);
        let h = scan(&bo, &bad);
        assert_eq!(h.p2.len(), 1);
        assert!(h.p2[0].1.contains("节号不存在"));
    }

    #[test]
    fn p4_registered_passes_unregistered_fails() {
        let mut refs = HashMap::new();
        refs.insert("12".to_string(), "X. 有著录[M]. 2020.".to_string());
        let p4 = scan_refs(
            &[
                "a@@〔溯源：ref 99999（未著录）〕",
                "b@@〔溯源：ref 12（已著录）〕",
            ],
            &refs,
            None,
        );
        assert!(p4.contains_key("99999"));
        assert!(!p4.contains_key("12"));
        assert_eq!(p4["99999"].len(), 1);
        // 空著录等同未著录。
        let blank = HashMap::from([("12".to_string(), "   ".to_string())]);
        let p4b = scan_refs(&["c@@〔ref 12〕"], &blank, None);
        assert!(p4b.contains_key("12"));
    }

    #[test]
    fn p3_self_reference_listed_not_failing() {
        let lines = [
            "# 第一卷  A",
            "## 第 5 章  z",
            "- 5.9 标题甲@@〔第一卷第 5 章 5.9“标题甲”节分工〕",
        ];
        let o = Outline::new(&lines);
        let h = scan(&o, &lines);
        assert!(!h.p3.is_empty());
        assert!(h.p1.is_empty());
        assert!(h.p2.is_empty());
    }

    #[test]
    fn proven_clause_is_excluded() {
        let lines = [
            "# 第一卷  A",
            "## 第 1 章  c",
            "- 1.1 x@@〔原第三十三卷第 12 章之内容分归各处〕",
        ];
        let o = Outline::new(&lines);
        let h = scan(&o, &lines);
        assert!(h.p2.is_empty());
    }

    #[test]
    fn subject_agency_scan_flags_foundation_release() {
        let lines = ["- x@@〔基金会发布新版本〕"];
        let p5 = scan_subject_agency(&lines);
        assert_eq!(p5.len(), 1);
        assert!(p5[0].1.contains("基金会"));
    }
}
