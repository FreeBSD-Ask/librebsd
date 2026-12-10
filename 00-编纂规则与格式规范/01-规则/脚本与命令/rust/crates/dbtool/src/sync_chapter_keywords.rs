//! 章节检索关键词库同步器（替代 sync_chapter_keywords.py）。
//!
//! 职责：SUMMARY.md 每次更新时，同批把 `05-卷册大纲/chapter_keywords.json` 对齐到磁盘实况。
//! 库结构：键＝`V%02d-C%03d`，值＝{volume,title,subs,keywords}。
//! 语义：volume／title／subs 一律由磁盘重算；keywords **只增不删**（既有条目原样保留，
//! 新增章按 H1 与节题拉丁词元派生临时词表 ≤8）；归一化小写、仅留中日韩与字母数字；
//! 无章号结构的卷不入库。`--check` 漂移报告（有结构漂移 exit 1）、`--write` 写盘、
//! `--list` 只打印统计、`--selftest` 负向夹具自检。

use anyhow::Result;
use regex::Regex;
use serde_json::Value;
use std::collections::BTreeMap;
use std::fs;
use std::path::Path;
use std::process::ExitCode;

macro_rules! say {
    ($($t:tt)*) => {{
        print!("{}{}", format!($($t)*), crate::cli_io::nl());
        use std::io::Write as _;
        let _ = std::io::stdout().flush();
    }};
}

fn rx(pat: &str) -> Regex {
    Regex::new(pat).expect("内置正则应可编译")
}

const STOP: [&str; 37] = [
    "bsd",
    "unix",
    "os",
    "history",
    "computer",
    "software",
    "system",
    "technology",
    "project",
    "community",
    "development",
    "open",
    "source",
    "free",
    "internet",
    "the",
    "and",
    "for",
    "with",
    "from",
    "into",
    "over",
    "under",
    "about",
    "its",
    "his",
    "her",
    "their",
    "this",
    "that",
    "these",
    "those",
    "new",
    "old",
    "early",
    "late",
    "modern",
];

fn norm(s: &str) -> String {
    rx(r"[^0-9a-z\u3400-\u4dbf\u4e00-\u9fff]+")
        .replace_all(&s.to_lowercase(), "")
        .to_string()
}

/// 取首个 `# ` 标题（跳过 YAML frontmatter 与空行）。
fn h1(path: &Path) -> Option<String> {
    let text = fs::read_to_string(path).ok()?;
    let mut in_fm = false;
    for ln in text.split('\n') {
        let s = ln;
        if s.trim() == "---" {
            in_fm = !in_fm;
            continue;
        }
        if in_fm || s.trim().is_empty() {
            continue;
        }
        if let Some(rest) = s.strip_prefix("# ") {
            return Some(rest.trim().to_string());
        }
        if s.starts_with('#') {
            continue;
        }
        return None;
    }
    None
}

/// 新增章的临时词表：H1 与节题中的拉丁词元（≤8）。
fn derive(h1_text: &str, subs: &[String]) -> Vec<String> {
    let pool: Vec<String> = std::iter::once(h1_text.to_string())
        .chain(subs.iter().cloned())
        .collect();
    let latin = rx(r"[A-Za-z][A-Za-z0-9.+-]{1,}");
    let term = rx(r"^[a-z0-9][a-z0-9._+-]{1,39}$");
    let mut out: Vec<String> = Vec::new();
    let mut seen: std::collections::HashSet<String> = std::collections::HashSet::new();
    for text in &pool {
        for tok in latin.find_iter(text) {
            let t = tok
                .as_str()
                .to_lowercase()
                .trim_matches(|c| c == '.' || c == '-' || c == '+')
                .to_string();
            if t.chars().count() < 2
                || STOP.contains(&t.as_str())
                || seen.contains(&t)
                || !term.is_match(&t)
            {
                continue;
            }
            seen.insert(t.clone());
            out.push(t);
            if out.len() >= 8 {
                out.sort();
                return out;
            }
        }
    }
    out.sort();
    out
}

#[derive(Clone)]
struct Row {
    ch: i32,
    vn: i32,
    volume: String,
    title: String,
    subs: Vec<String>,
    h1: String,
}

fn scan(out_dir: &Path) -> Vec<Row> {
    let volno = rx(r"^第(\d+)卷");
    let chno = rx(r"^第(\d+)章");
    let secfile = rx(r"^(\d+\.\d+(?:\.\d+)?)-.*\.md$");
    let secnum = rx(r"^(\d+)\.(\d+)");
    let mut vols: Vec<String> = fs::read_dir(out_dir)
        .map(|rd| {
            rd.filter_map(|e| e.ok())
                .map(|e| e.file_name().to_string_lossy().to_string())
                .filter(|d| out_dir.join(d).is_dir() && volno.is_match(d))
                .collect()
        })
        .unwrap_or_default();
    vols.sort_by_key(|d| {
        volno
            .captures(d)
            .and_then(|c| c[1].parse::<i32>().ok())
            .unwrap_or(0)
    });
    let mut rows: Vec<Row> = Vec::new();
    for v in vols {
        let vdir = out_dir.join(&v);
        let mut chs: Vec<String> = fs::read_dir(&vdir)
            .map(|rd| {
                rd.filter_map(|e| e.ok())
                    .map(|e| e.file_name().to_string_lossy().to_string())
                    .filter(|d| vdir.join(d).is_dir() && chno.is_match(d))
                    .collect()
            })
            .unwrap_or_default();
        chs.sort_by_key(|d| {
            chno.captures(d)
                .and_then(|c| c[1].parse::<i32>().ok())
                .unwrap_or(0)
        });
        for c in chs {
            let cdir = vdir.join(&c);
            let gn: i32 = chno
                .captures(&c)
                .and_then(|x| x[1].parse().ok())
                .unwrap_or(0);
            let mut files: Vec<String> = fs::read_dir(&cdir)
                .map(|rd| {
                    rd.filter_map(|e| e.ok())
                        .map(|e| e.file_name().to_string_lossy().to_string())
                        .collect()
                })
                .unwrap_or_default();
            files.sort();
            let mut secs: Vec<String> = files
                .iter()
                .filter(|f| secfile.is_match(f))
                .cloned()
                .collect();
            secs.sort_by_key(|f| {
                secnum
                    .captures(f)
                    .map(|m| {
                        (
                            m[1].parse::<i64>().unwrap_or(0),
                            m[2].parse::<i64>().unwrap_or(0),
                        )
                    })
                    .unwrap_or((0, 0))
            });
            let mut sub_rows: Vec<String> = Vec::new();
            for f in &secs {
                let num = rx(r"^(\d+\.\d+(?:\.\d+)?)-")
                    .captures(f)
                    .map(|m| m[1].to_string())
                    .unwrap_or_default();
                let mut t =
                    h1(&cdir.join(f)).unwrap_or_else(|| f[..f.len().saturating_sub(3)].to_string());
                t = rx(&format!(r"^{}\s*", regex::escape(&num)))
                    .replace(&t, "")
                    .to_string();
                sub_rows.push(format!("{num} {}", norm(&t)).trim().to_string());
            }
            let ch_h1 = h1(&cdir.join("概述.md")).unwrap_or_else(|| c.clone());
            let title = rx(&format!(r"^第\s*{}\s*章\s*", gn))
                .replace(&ch_h1, "")
                .trim()
                .to_string();
            rows.push(Row {
                ch: gn,
                vn: volno
                    .captures(&v)
                    .and_then(|x| x[1].parse().ok())
                    .unwrap_or(0),
                volume: v.clone(),
                title: norm(&title),
                subs: sub_rows,
                h1: ch_h1,
            });
        }
    }
    rows
}

#[derive(Clone)]
struct Chapter {
    volume: String,
    title: String,
    subs: Vec<String>,
    keywords: Vec<String>,
}

#[derive(Clone, Default)]
struct Book {
    order: Vec<String>,
    map: BTreeMap<String, Chapter>,
}

impl Book {
    fn insert(&mut self, k: String, c: Chapter) {
        if !self.map.contains_key(&k) {
            self.order.push(k.clone());
        }
        self.map.insert(k, c);
    }
    fn get(&self, k: &str) -> Option<&Chapter> {
        self.map.get(k)
    }
    fn contains_key(&self, k: &str) -> bool {
        self.map.contains_key(k)
    }
    fn len(&self) -> usize {
        self.map.len()
    }
}

fn load_current(path: &Path) -> std::result::Result<Book, i32> {
    if !path.exists() {
        return Ok(Book::default());
    }
    let text = fs::read_to_string(path).unwrap_or_default();
    let doc: Value = match serde_json::from_str(&text) {
        Ok(v) => v,
        Err(exc) => {
            say!("FATAL 现有 chapter_keywords.json 无法解析：{exc}");
            return Err(2);
        }
    };
    if let Value::Object(m) = &doc {
        if m.contains_key("chapters") {
            say!(
                "FATAL chapter_keywords.json 为结构化文档（含 meta/chapters 等顶层键），现由 sync_outline_mirror.py --write 生成；本器与之写者冲突待裁定，拒绝继续（不写盘）。"
            );
            return Err(2);
        }
    }
    let mut out: Book = Book::default();
    if let Value::Object(m) = doc {
        for (k, v) in m {
            out.insert(
                k,
                Chapter {
                    volume: v.get("volume").map(vs).unwrap_or_default(),
                    title: v.get("title").map(vs).unwrap_or_default(),
                    subs: v
                        .get("subs")
                        .and_then(|x| x.as_array())
                        .map(|a| a.iter().map(vs).collect())
                        .unwrap_or_default(),
                    keywords: v
                        .get("keywords")
                        .and_then(|x| x.as_array())
                        .map(|a| a.iter().map(vs).collect())
                        .unwrap_or_default(),
                },
            );
        }
    }
    Ok(out)
}

fn vs(v: &Value) -> String {
    match v {
        Value::String(s) => s.clone(),
        other => other.to_string(),
    }
}

fn build(rows: &[Row], cur: &Book) -> (Book, Vec<String>) {
    let term = rx(r"^[a-z0-9][a-z0-9._+-]{1,39}$");
    let mut out: Book = Book::default();
    let mut derived: Vec<String> = Vec::new();
    for r in rows {
        let key = format!("V{:02}-C{:03}", r.vn, r.ch);
        let prev = cur.get(&key).cloned();
        let mut kws: Vec<String> = prev
            .as_ref()
            .map(|p| {
                p.keywords
                    .iter()
                    .filter(|k| term.is_match(k))
                    .cloned()
                    .collect()
            })
            .unwrap_or_default();
        if kws.is_empty() {
            kws = derive(&r.h1, &r.subs);
            derived.push(key.clone());
        }
        out.insert(
            key,
            Chapter {
                volume: r.volume.clone(),
                title: r.title.clone(),
                subs: r.subs.clone(),
                keywords: kws,
            },
        );
    }
    (out, derived)
}

fn ch_key(k: &str) -> (i64, i64) {
    rx(r"^V(\d+)-C(\d+)$")
        .captures(k)
        .map(|m| (m[1].parse().unwrap_or(0), m[2].parse().unwrap_or(0)))
        .unwrap_or((
            0,
            if k.chars().all(|c| c.is_ascii_digit()) {
                k.parse().unwrap_or(0)
            } else {
                0
            },
        ))
}

fn py_repr(s: &str) -> String {
    let q = if s.contains('\'') && !s.contains('"') {
        '"'
    } else {
        '\''
    };
    format!("{q}{s}{q}")
}

fn diff(cur: &Book, new: &Book) -> Vec<String> {
    let mut d: Vec<String> = Vec::new();
    let keys: Vec<&String> = new.order.iter().collect();
    for key in keys {
        let n = &new.map[key];
        let Some(o) = cur.get(key) else {
            d.push(format!("新增章 {}（{}）", key, n.title));
            continue;
        };
        if o.volume != n.volume {
            d.push(format!(
                "章 {} 卷属 {} → {}",
                key,
                py_repr(&o.volume),
                py_repr(&n.volume)
            ));
        }
        if o.title != n.title {
            d.push(format!(
                "章 {} 题面 {} → {}",
                key,
                py_repr(&o.title),
                py_repr(&n.title)
            ));
        }
        if o.subs != n.subs {
            let gone: Vec<&String> = o.subs.iter().filter(|x| !n.subs.contains(x)).collect();
            let add: Vec<&String> = n.subs.iter().filter(|x| !o.subs.contains(x)).collect();
            d.push(format!(
                "章 {} 节表变化（+{}/−{}）{}{}",
                key,
                add.len(),
                gone.len(),
                if add.is_empty() {
                    String::new()
                } else {
                    format!(
                        "；新增 {}",
                        add.iter()
                            .take(3)
                            .map(|x| x.as_str())
                            .collect::<Vec<_>>()
                            .join("、")
                    )
                },
                if gone.is_empty() {
                    String::new()
                } else {
                    format!(
                        "；移除 {}",
                        gone.iter()
                            .take(3)
                            .map(|x| x.as_str())
                            .collect::<Vec<_>>()
                            .join("、")
                    )
                }
            ));
        }
        if o.keywords != n.keywords {
            d.push(format!(
                "章 {} 词表漂移（{} → {}）",
                key,
                o.keywords.len(),
                n.keywords.len()
            ));
        }
    }
    let mut rest: Vec<&String> = cur.order.iter().filter(|k| !new.contains_key(k)).collect();
    rest.sort_by_key(|k| ch_key(k));
    for key in rest {
        d.push(format!("消失章 {key}（库中存在、磁盘已无）"));
    }
    d
}

fn cmd_selftest() -> i32 {
    let tmp = std::env::temp_dir().join(format!("kwselftest_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    let c1 = tmp.join("第01卷-t").join("第1章-a");
    if fs::create_dir_all(&c1).is_err() {
        return 1;
    }
    let _ = fs::write(c1.join("概述.md"), "# 第 1 章 Alpha 史\n");
    let _ = fs::write(c1.join("1.1-beta.md"), "# 1.1 Beta 起源\n");
    let rows = scan(&tmp);
    let (base, derived) = build(&rows, &Book::default());
    let ok1 = base.len() == 1
        && base.get("V01-C001").map(|c| c.subs.clone()) == Some(vec!["1.1 beta起源".to_string()]);
    if !ok1 {
        say!("selftest: FAIL 基线（章数或节表不符）");
        let _ = fs::remove_dir_all(&tmp);
        return 1;
    }
    let kw = base
        .get("V01-C001")
        .map(|c| c.keywords.clone())
        .unwrap_or_default();
    if !(kw.contains(&"alpha".to_string()) && kw.contains(&"beta".to_string())) {
        say!("selftest: FAIL 派生词表 {:?}", derived);
        let _ = fs::remove_dir_all(&tmp);
        return 1;
    }
    let _ = fs::write(c1.join("概述.md"), "# 第 1 章 Alpha 新史\n");
    let d1 = diff(&base, &build(&scan(&tmp), &base).0);
    if !d1.iter().any(|x| x.contains("题面")) {
        say!("selftest: FAIL 题面漂移未被捕获");
        let _ = fs::remove_dir_all(&tmp);
        return 1;
    }
    let c2 = tmp.join("第01卷-t").join("第2章-b");
    let _ = fs::create_dir_all(&c2);
    let _ = fs::write(c2.join("概述.md"), "# 第 2 章 Gamma\n");
    let d2 = diff(&base, &build(&scan(&tmp), &base).0);
    if !d2.iter().any(|x| x.contains("新增章")) {
        say!("selftest: FAIL 新增章未被捕获");
        let _ = fs::remove_dir_all(&tmp);
        return 1;
    }
    let (base2, _) = build(&scan(&tmp), &base);
    if !base2.contains_key("V01-C002") {
        say!("selftest: FAIL 新增章未入库");
        let _ = fs::remove_dir_all(&tmp);
        return 1;
    }
    let _ = fs::remove_dir_all(&c2);
    let d3 = diff(&base2, &build(&scan(&tmp), &base2).0);
    if !d3.iter().any(|x| x.contains("消失章")) {
        say!("selftest: FAIL 消失章未被捕获");
        let _ = fs::remove_dir_all(&tmp);
        return 1;
    }
    let _ = fs::remove_dir_all(&tmp);
    say!("selftest: PASS（题面漂移／新增章／消失章三类均被捕获）");
    0
}

// ── JSON 输出（Python json.dump indent=2 保序）─────────────────────────

enum J {
    Str(String),
    Arr(Vec<J>),
    Obj(Vec<(String, J)>),
}

fn dump(j: &J, level: usize) -> String {
    let pad = |n: usize| "  ".repeat(n);
    match j {
        J::Str(s) => serde_json::to_string(s).unwrap_or_default(),
        J::Arr(a) => {
            if a.is_empty() {
                return "[]".into();
            }
            let inner: Vec<String> = a
                .iter()
                .map(|x| format!("{}{}", pad(level + 1), dump(x, level + 1)))
                .collect();
            format!("[\n{}\n{}]", inner.join(",\n"), pad(level))
        }
        J::Obj(o) => {
            if o.is_empty() {
                return "{}".into();
            }
            let inner: Vec<String> = o
                .iter()
                .map(|(k, v)| {
                    format!(
                        "{}{}: {}",
                        pad(level + 1),
                        serde_json::to_string(k).unwrap_or_default(),
                        dump(v, level + 1)
                    )
                })
                .collect();
            format!("{{\n{}\n{}}}", inner.join(",\n"), pad(level))
        }
    }
}

fn book_json(book: &Book) -> String {
    let obj = J::Obj(
        book.order
            .iter()
            .filter_map(|k| book.map.get(k).map(|c| (k.clone(), c)))
            .map(|(k, c)| {
                (
                    k.clone(),
                    J::Obj(vec![
                        ("volume".into(), J::Str(c.volume.clone())),
                        ("title".into(), J::Str(c.title.clone())),
                        (
                            "subs".into(),
                            J::Arr(c.subs.iter().cloned().map(J::Str).collect()),
                        ),
                        (
                            "keywords".into(),
                            J::Arr(c.keywords.iter().cloned().map(J::Str).collect()),
                        ),
                    ]),
                )
            })
            .collect(),
    );
    format!("{}\n", dump(&obj, 0))
}

struct Opts {
    write: bool,
    list: bool,
    selftest: bool,
}

fn parse_args(args: &[String]) -> Opts {
    Opts {
        write: args.iter().any(|a| a == "--write"),
        list: args.iter().any(|a| a == "--list"),
        selftest: args.iter().any(|a| a == "--selftest"),
    }
}

fn main_flow(repo: &Path, o: &Opts) -> i32 {
    if o.selftest {
        return cmd_selftest();
    }
    let out = repo.join("05-卷册大纲");
    let target = out.join("chapter_keywords.json");
    let rows = scan(&out);
    let cur = match load_current(&target) {
        Ok(v) => v,
        Err(c) => return c,
    };
    let (new, derived) = build(&rows, &cur);
    let n_kw: usize = new.map.values().map(|v| v.keywords.len()).sum();
    let vols: std::collections::BTreeSet<&String> = new.map.values().map(|v| &v.volume).collect();
    say!(
        "磁盘章数 {}；库内章数 {}；词条合计 {}；卷数 {}",
        rows.len(),
        cur.len(),
        n_kw,
        vols.len()
    );
    if !derived.is_empty() {
        say!(
            "按 H1/节题派生临时词表的章 {} 个：{}{}",
            derived.len(),
            derived
                .iter()
                .take(20)
                .map(|x| x.as_str())
                .collect::<Vec<_>>()
                .join(","),
            if derived.len() > 20 { "…" } else { "" }
        );
    }
    let d = diff(&cur, &new);
    let structural: Vec<&String> = d.iter().filter(|x| !x.contains("词表漂移")).collect();
    if o.list {
        return 0;
    }
    if d.is_empty() {
        say!("同步校验：PASS（结构逐字段一致，零漂移）");
        return 0;
    }
    say!(
        "同步校验：差异 {} 项（结构 {} 项）：",
        d.len(),
        structural.len()
    );
    for line in d.iter().take(80) {
        say!("  {line}");
    }
    if d.len() > 80 {
        say!("  …（共 {} 项）", d.len());
    }
    if o.write {
        if let Err(e) = fs::write(&target, book_json(&new)) {
            say!("[written] 失败：{e}");
            return 2;
        }
        say!("[written] {}", target.display());
        return 0;
    }
    say!("[dry] 未写盘；加 --write 落盘");
    if structural.is_empty() { 0 } else { 1 }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let o = parse_args(args);
    Ok(ExitCode::from(main_flow(root, &o) as u8))
}
