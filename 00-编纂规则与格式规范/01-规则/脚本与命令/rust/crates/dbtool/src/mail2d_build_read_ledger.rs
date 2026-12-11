//! mail2d 已读区间台账 `mail2d_read_ledger.json` 生成器（替代 mail2d_build_read_ledger.py）。
//!
//! 口径：`records`＝每库已判读区间（行序、左闭右开，合并自现存批次 spec，下界）；
//! `read_effective`＝catalog completed 库取全库封数、其余取 read_judged；status／messages
//! 以 catalog 为真值；预建 spec（`queued: true` 且尚无 claim_map）不计入已读。
//! 两入口：重建（无参，spec → 台账）与追加（`--append <JSONL>`，现有台账＋批内追加件，
//! 按 key 合并去重后原子落盘；派生值一律按重建口径重算）。`--selftest` 判据非空自检。
//!
//! JSON 以保序结构读写（Python dict 语义）：追加时未被点名的库条目逐字不动。

use anyhow::Result;
use serde::de::{MapAccess, SeqAccess, Visitor};
use serde::{Deserialize, Deserializer};
use std::collections::BTreeMap;
use std::fmt;
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

macro_rules! say {
    ($($t:tt)*) => {{
        print!("{}{}", format!($($t)*), crate::cli_io::nl());
        use std::io::Write as _;
        let _ = std::io::stdout().flush();
    }};
}

fn abspath(p: &Path) -> PathBuf {
    let joined = if p.is_absolute() {
        p.to_path_buf()
    } else {
        std::env::current_dir().unwrap_or_default().join(p)
    };
    let mut out = PathBuf::new();
    for c in joined.components() {
        match c {
            std::path::Component::CurDir => {}
            std::path::Component::ParentDir => {
                out.pop();
            }
            other => out.push(other.as_os_str()),
        }
    }
    out
}

// ── 保序 JSON 值 ──────────────────────────────────────────────────────

#[derive(Clone, PartialEq)]
enum OV {
    Null,
    Bool(bool),
    Int(i64),
    Float(f64),
    Str(String),
    Arr(Vec<OV>),
    Obj(Vec<(String, OV)>),
}

impl OV {
    fn get(&self, k: &str) -> Option<&OV> {
        match self {
            OV::Obj(m) => m.iter().find(|(n, _)| n == k).map(|(_, v)| v),
            _ => None,
        }
    }
    fn as_str(&self) -> Option<&str> {
        match self {
            OV::Str(s) => Some(s),
            _ => None,
        }
    }
    fn as_i64(&self) -> Option<i64> {
        match self {
            OV::Int(n) => Some(*n),
            OV::Float(f) if f.fract() == 0.0 => Some(*f as i64),
            _ => None,
        }
    }
    fn is_truthy(&self) -> bool {
        match self {
            OV::Null => false,
            OV::Bool(b) => *b,
            OV::Int(n) => *n != 0,
            OV::Float(f) => *f != 0.0,
            OV::Str(s) => !s.is_empty(),
            OV::Arr(a) => !a.is_empty(),
            OV::Obj(m) => !m.is_empty(),
        }
    }
}

impl<'de> Deserialize<'de> for OV {
    fn deserialize<D>(deserializer: D) -> std::result::Result<OV, D::Error>
    where
        D: Deserializer<'de>,
    {
        struct V;
        impl<'de> Visitor<'de> for V {
            type Value = OV;
            fn expecting(&self, f: &mut fmt::Formatter) -> fmt::Result {
                f.write_str("任意 JSON 值")
            }
            fn visit_bool<E>(self, v: bool) -> std::result::Result<OV, E> {
                Ok(OV::Bool(v))
            }
            fn visit_i64<E>(self, v: i64) -> std::result::Result<OV, E> {
                Ok(OV::Int(v))
            }
            fn visit_u64<E>(self, v: u64) -> std::result::Result<OV, E> {
                Ok(OV::Int(v as i64))
            }
            fn visit_f64<E>(self, v: f64) -> std::result::Result<OV, E> {
                Ok(OV::Float(v))
            }
            fn visit_str<E>(self, v: &str) -> std::result::Result<OV, E> {
                Ok(OV::Str(v.to_string()))
            }
            fn visit_string<E>(self, v: String) -> std::result::Result<OV, E> {
                Ok(OV::Str(v))
            }
            fn visit_unit<E>(self) -> std::result::Result<OV, E> {
                Ok(OV::Null)
            }
            fn visit_none<E>(self) -> std::result::Result<OV, E> {
                Ok(OV::Null)
            }
            fn visit_seq<S>(self, mut seq: S) -> std::result::Result<OV, S::Error>
            where
                S: SeqAccess<'de>,
            {
                let mut out = Vec::new();
                while let Some(x) = seq.next_element::<OV>()? {
                    out.push(x);
                }
                Ok(OV::Arr(out))
            }
            fn visit_map<M>(self, mut map: M) -> std::result::Result<OV, M::Error>
            where
                M: MapAccess<'de>,
            {
                let mut out = Vec::new();
                while let Some((k, v)) = map.next_entry::<String, OV>()? {
                    out.push((k, v));
                }
                Ok(OV::Obj(out))
            }
        }
        deserializer.deserialize_any(V)
    }
}

fn jstr(s: &str) -> String {
    serde_json::to_string(s).unwrap_or_default()
}

/// Python `json.dumps(..., ensure_ascii=False, indent=N)` 形态。
fn dump_py(v: &OV, indent: usize, level: usize) -> String {
    let pad = |n: usize| " ".repeat(n * indent);
    match v {
        OV::Null => "null".into(),
        OV::Bool(b) => (if *b { "true" } else { "false" }).into(),
        OV::Int(n) => n.to_string(),
        OV::Float(f) => {
            if f.fract() == 0.0 {
                format!("{f:.1}")
            } else {
                f.to_string()
            }
        }
        OV::Str(s) => jstr(s),
        OV::Arr(a) => {
            if a.is_empty() {
                return "[]".into();
            }
            let inner: Vec<String> = a
                .iter()
                .map(|x| format!("{}{}", pad(level + 1), dump_py(x, indent, level + 1)))
                .collect();
            format!("[\n{}\n{}]", inner.join(",\n"), pad(level))
        }
        OV::Obj(o) => {
            if o.is_empty() {
                return "{}".into();
            }
            let inner: Vec<String> = o
                .iter()
                .map(|(k, val)| {
                    format!(
                        "{}{}: {}",
                        pad(level + 1),
                        jstr(k),
                        dump_py(val, indent, level + 1)
                    )
                })
                .collect();
            format!("{{\n{}\n{}}}", inner.join(",\n"), pad(level))
        }
    }
}

// ── 基础 ──────────────────────────────────────────────────────────────

#[derive(Clone, PartialEq, Debug)]
struct Merged {
    lo: i64,
    hi: i64,
    tags: Vec<Option<String>>,
    source: String,
}

impl Merged {
    fn to_ov(&self) -> OV {
        OV::Obj(vec![
            ("lo".into(), OV::Int(self.lo)),
            ("hi".into(), OV::Int(self.hi)),
            (
                "tags".into(),
                OV::Arr(
                    self.tags
                        .iter()
                        .map(|t| match t {
                            Some(s) => OV::Str(s.clone()),
                            None => OV::Null,
                        })
                        .collect(),
                ),
            ),
            ("source".into(), OV::Str(self.source.clone())),
        ])
    }
}

#[derive(Clone, PartialEq)]
struct Item {
    messages: i64,
    status: String,
    read_spec: i64,
    read_judged: i64,
    queued_spec: i64,
    read_effective: i64,
    status_source: String,
    records: Vec<Merged>,
    queued_records: Vec<Merged>,
}

impl Item {
    fn to_ov(&self) -> OV {
        OV::Obj(vec![
            ("messages".into(), OV::Int(self.messages)),
            ("status".into(), OV::Str(self.status.clone())),
            ("read_spec".into(), OV::Int(self.read_spec)),
            ("read_judged".into(), OV::Int(self.read_judged)),
            ("queued_spec".into(), OV::Int(self.queued_spec)),
            ("read_effective".into(), OV::Int(self.read_effective)),
            ("status_source".into(), OV::Str(self.status_source.clone())),
            (
                "records".into(),
                OV::Arr(self.records.iter().map(|m| m.to_ov()).collect()),
            ),
            (
                "queued_records".into(),
                OV::Arr(self.queued_records.iter().map(|m| m.to_ov()).collect()),
            ),
        ])
    }
}

/// 保序 items（Python dict）。
#[derive(Clone, Default)]
struct Items {
    order: Vec<String>,
    map: BTreeMap<String, Item>,
}

impl Items {
    fn insert(&mut self, k: String, v: Item) {
        if !self.map.contains_key(&k) {
            self.order.push(k.clone());
        }
        self.map.insert(k, v);
    }
    fn get(&self, k: &str) -> Option<&Item> {
        self.map.get(k)
    }
    fn len(&self) -> usize {
        self.map.len()
    }
    fn values(&self) -> impl Iterator<Item = &Item> {
        self.map.values()
    }
    fn to_ov(&self) -> OV {
        OV::Obj(
            self.order
                .iter()
                .filter_map(|k| self.map.get(k).map(|v| (k.clone(), v.to_ov())))
                .collect(),
        )
    }
}

type Iv = BTreeMap<String, Vec<(i64, i64, Option<String>)>>;

const NOTE: &str = "records 为**已判读**区间（行序、左闭右开），合并自现存批次 spec（下界）；带 \"queued\": true 且尚无 claim_map 的预建 spec 不计入 records，另记 queued_records。read_effective 对 catalog completed 库取全库封数（权威），其余取 read_judged；read_spec（旧口径）仍为全部 spec 覆盖之和，保留供对照。";

const SCOPE_DIRS: [&str; 5] = [
    "01-freebsd",
    "02-netbsd",
    "03-openbsd",
    "04-dragonfly",
    "06-other-bsd",
];

fn discover_scope(maildir: &Path) -> std::collections::HashSet<String> {
    let mut scope = std::collections::HashSet::new();
    for d in SCOPE_DIRS {
        for sub in ["db", "duckdb"] {
            let dir = maildir.join(d).join(sub);
            if let Ok(rd) = fs::read_dir(&dir) {
                for e in rd.filter_map(|e| e.ok()) {
                    let n = e.file_name().to_string_lossy().to_string();
                    if n.ends_with(".duckdb") {
                        scope.insert(n[..n.len() - 7].to_string());
                    }
                }
            }
        }
    }
    scope
}

fn merge(spans: &[(i64, i64, Option<String>)]) -> (Vec<Merged>, i64) {
    let mut sorted = spans.to_vec();
    sorted.sort_by(|a, b| (a.0, a.1, &a.2).cmp(&(b.0, b.1, &b.2)));
    let mut m: Vec<Merged> = Vec::new();
    for (a, b, t) in sorted {
        if let Some(last) = m.last_mut() {
            if a <= last.hi {
                last.hi = last.hi.max(b);
                last.tags.push(t);
                continue;
            }
        }
        m.push(Merged {
            lo: a,
            hi: b,
            tags: vec![t],
            source: String::new(),
        });
    }
    for x in &mut m {
        x.source = "spec".into();
    }
    let cov: i64 = m.iter().map(|x| x.hi - x.lo).sum();
    (m, cov)
}

fn collect_spec_spans(spec_dir: &Path, review_logs: &Path) -> (Iv, Iv, Vec<String>) {
    let mut iv: Iv = BTreeMap::new();
    let mut ivq: Iv = BTreeMap::new();
    let mut skipped: Vec<String> = Vec::new();
    let mut files: Vec<PathBuf> = fs::read_dir(spec_dir)
        .map(|rd| {
            rd.filter_map(|e| e.ok())
                .map(|e| e.path())
                .filter(|p| {
                    p.file_name()
                        .and_then(|n| n.to_str())
                        .map(|n| n.starts_with("_batch_") && n.ends_with(".json"))
                        .unwrap_or(false)
                })
                .collect()
        })
        .unwrap_or_default();
    files.sort();
    for f in files {
        let name = f
            .file_name()
            .and_then(|n| n.to_str())
            .unwrap_or("")
            .to_string();
        let doc: OV = match fs::read_to_string(&f)
            .ok()
            .and_then(|t| serde_json::from_str(&t).ok())
        {
            Some(v) => v,
            None => {
                skipped.push(name);
                continue;
            }
        };
        let lib = doc
            .get("lib")
            .and_then(|x| x.as_str())
            .map(|s| s.to_string());
        let off = doc.get("offset").and_then(|x| x.as_i64());
        let n = doc.get("n").and_then(|x| x.as_i64());
        let (Some(lib), Some(off), Some(n)) = (lib, off, n) else {
            skipped.push(name);
            continue;
        };
        let tag = doc
            .get("tag")
            .and_then(|x| x.as_str())
            .map(|s| s.to_string());
        if tag.clone().unwrap_or_default().ends_with("dry001") {
            continue;
        }
        let queued = doc.get("queued").map(|x| x.is_truthy()).unwrap_or(false)
            && !review_logs
                .join(format!(
                    "{}_claim_map.json",
                    tag.clone().unwrap_or_default()
                ))
                .exists();
        let entry = (off, off + n, tag);
        if queued {
            ivq.entry(lib).or_default().push(entry);
        } else {
            iv.entry(lib).or_default().push(entry);
        }
    }
    (iv, ivq, skipped)
}

type Fallback = BTreeMap<String, (Option<i64>, String)>;

fn spans_from_ledger(ledger: &OV) -> (Iv, Iv, Fallback) {
    let mut iv: Iv = BTreeMap::new();
    let mut ivq: Iv = BTreeMap::new();
    let mut fallback: BTreeMap<String, (Option<i64>, String)> = BTreeMap::new();
    if let Some(OV::Obj(items)) = ledger.get("items") {
        for (lib, it) in items {
            if let OV::Obj(_) = it {
                fallback.insert(
                    lib.clone(),
                    (
                        it.get("messages").and_then(|x| x.as_i64()),
                        it.get("status")
                            .and_then(|x| x.as_str())
                            .unwrap_or("")
                            .to_string(),
                    ),
                );
            }
            for (field, pool) in [("records", &mut iv), ("queued_records", &mut ivq)] {
                if let Some(OV::Arr(recs)) = it.get(field) {
                    for rec in recs {
                        if rec.get("lo").and_then(|x| x.as_i64()).is_none() {
                            continue;
                        }
                        let lo = rec.get("lo").and_then(|x| x.as_i64()).unwrap_or(0);
                        let hi = rec.get("hi").and_then(|x| x.as_i64()).unwrap_or(0);
                        let tags: Vec<Option<String>> = match rec.get("tags") {
                            Some(OV::Arr(a)) if !a.is_empty() => a
                                .iter()
                                .map(|t| t.as_str().map(|s| s.to_string()))
                                .collect(),
                            _ => vec![
                                rec.get("tag")
                                    .and_then(|t| t.as_str())
                                    .map(|s| s.to_string()),
                            ],
                        };
                        for tag in tags {
                            pool.entry(lib.clone()).or_default().push((lo, hi, tag));
                        }
                    }
                }
            }
        }
    }
    (iv, ivq, fallback)
}

#[derive(Clone)]
struct AppendRec {
    lib: String,
    lo: i64,
    hi: i64,
    tag: String,
    queued: bool,
}

fn read_append_file(path: &Path) -> (Option<Vec<AppendRec>>, Option<String>) {
    let p = abspath(path);
    if !p.exists() {
        return (None, Some(format!("追加件不存在：{}", p.display())));
    }
    let text = match fs::read_to_string(&p) {
        Ok(t) => t,
        Err(e) => return (None, Some(format!("追加件读取失败：{e}"))),
    };
    let mut out: Vec<AppendRec> = Vec::new();
    for (no, line) in text.split('\n').enumerate() {
        if line.trim().is_empty() {
            continue;
        }
        let v: OV = match serde_json::from_str(line) {
            Ok(v) => v,
            Err(e) => {
                return (
                    None,
                    Some(format!("追加件第 {} 行不是合法 JSON：{e}", no + 1)),
                );
            }
        };
        if !matches!(v, OV::Obj(_)) {
            return (None, Some(format!("追加件第 {} 行须为 JSON 对象", no + 1)));
        }
        let lib = v.get("lib").and_then(|x| x.as_str()).map(|s| s.to_string());
        let lo = v.get("lo").and_then(|x| x.as_i64());
        let hi = v.get("hi").and_then(|x| x.as_i64());
        let mut tag = v.get("tag").and_then(|x| x.as_str()).map(|s| s.to_string());
        if tag.is_none() {
            if let Some(OV::Arr(tags)) = v.get("tags") {
                if let Some(first) = tags.first() {
                    tag = first.as_str().map(|s| s.to_string());
                }
            }
        }
        let (Some(lib), Some(lo), Some(hi)) = (lib, lo, hi) else {
            return (
                None,
                Some(format!("追加件第 {} 行缺 lib／lo／hi（须为整数）", no + 1)),
            );
        };
        if lo < 0 || hi < lo {
            return (
                None,
                Some(format!("追加件第 {} 行区间非法：lo={lo} hi={hi}", no + 1)),
            );
        }
        out.push(AppendRec {
            lib,
            lo,
            hi,
            tag: tag.unwrap_or_default(),
            queued: v.get("queued").map(|x| x.is_truthy()).unwrap_or(false),
        });
    }
    (Some(out), None)
}

fn covered(pool: &Iv, lib: &str, lo: i64, hi: i64, tag: &str) -> bool {
    pool.get(lib)
        .map(|v| {
            v.iter()
                .any(|(a, b, t)| t.as_deref() == Some(tag) && *a <= lo && *b >= hi)
        })
        .unwrap_or(false)
}

fn apply_appends(
    iv: &mut Iv,
    ivq: &mut Iv,
    records: &[AppendRec],
) -> (usize, usize, Vec<AppendRec>) {
    let mut added = 0usize;
    let mut dup = 0usize;
    let mut added_recs: Vec<AppendRec> = Vec::new();
    for rec in records {
        let (pool, other): (&mut Iv, &Iv) = if rec.queued { (ivq, &*iv) } else { (iv, &*ivq) };
        if covered(pool, &rec.lib, rec.lo, rec.hi, &rec.tag)
            || covered(other, &rec.lib, rec.lo, rec.hi, &rec.tag)
        {
            dup += 1;
            continue;
        }
        pool.entry(rec.lib.clone())
            .or_default()
            .push((rec.lo, rec.hi, Some(rec.tag.clone())));
        added += 1;
        added_recs.push(rec.clone());
    }
    (added, dup, added_recs)
}

fn derive_item(
    tot: i64,
    stt: &str,
    spans: &[(i64, i64, Option<String>)],
    qspans: &[(i64, i64, Option<String>)],
) -> Item {
    let (merged, cov_judged) = merge(spans);
    let (merged_q, cov_q) = merge(qspans);
    let read_spec = (cov_judged + cov_q).min(tot);
    let read_judged = cov_judged.min(tot);
    let queued_spec = cov_q.min(tot);
    let (read_eff, src) = if stt == "completed" {
        (tot, "catalog-completed")
    } else {
        (read_judged, "spec-only")
    };
    Item {
        messages: tot,
        status: stt.to_string(),
        read_spec,
        read_judged,
        queued_spec,
        read_effective: read_eff,
        status_source: src.to_string(),
        records: merged,
        queued_records: merged_q,
    }
}

fn build_items(
    catalog: &OV,
    scope: &std::collections::HashSet<String>,
    iv: &Iv,
    ivq: &Iv,
    fallback: Option<&BTreeMap<String, (Option<i64>, String)>>,
) -> Items {
    let mut order: Vec<String> = Vec::new();
    let mut base: BTreeMap<String, (Option<i64>, String)> = BTreeMap::new();
    if let Some(OV::Arr(cat_items)) = catalog.get("items") {
        for x in cat_items {
            let Some(db) = x.get("db").and_then(|d| d.as_str()) else {
                continue;
            };
            let lib = db.strip_suffix(".duckdb").unwrap_or(db).to_string();
            base.insert(
                lib.clone(),
                (
                    x.get("messages").and_then(|v| v.as_i64()),
                    x.get("traversal_status")
                        .and_then(|v| v.as_str())
                        .unwrap_or("")
                        .to_string(),
                ),
            );
            order.push(lib);
        }
    }
    if let Some(fb) = fallback {
        for (lib, ms) in fb {
            if !base.contains_key(lib) {
                base.insert(lib.clone(), ms.clone());
                order.push(lib.clone());
            }
        }
    }
    let mut items = Items::default();
    for lib in order {
        if !scope.is_empty() && !scope.contains(&lib) {
            continue;
        }
        let (tot, stt) = base[&lib].clone();
        let Some(tot) = tot else { continue };
        items.insert(
            lib.clone(),
            derive_item(
                tot,
                &stt,
                iv.get(&lib).map(|v| v.as_slice()).unwrap_or(&[]),
                ivq.get(&lib).map(|v| v.as_slice()).unwrap_or(&[]),
            ),
        );
    }
    items
}

fn render(items: &Items, updated: Option<String>, note: Option<String>) -> OV {
    OV::Obj(vec![
        (
            "updated".into(),
            OV::Str(updated.unwrap_or_else(|| chrono::Local::now().date_naive().to_string())),
        ),
        (
            "note".into(),
            OV::Str(note.unwrap_or_else(|| NOTE.to_string())),
        ),
        ("items".into(), items.to_ov()),
    ])
}

fn dumps(out: &OV, indent: usize) -> String {
    format!("{}\n", dump_py(out, indent, 0))
}

fn detect_indent(raw: &[u8]) -> usize {
    let text = String::from_utf8_lossy(raw).to_string();
    for line in text.split('\n').skip(1) {
        if line.trim().is_empty() {
            continue;
        }
        let n = line.len() - line.trim_start_matches(' ').len();
        if n > 0 && line.trim_start().starts_with('"') {
            return n;
        }
        break;
    }
    1
}

fn write_atomic(path: &Path, text: &str) -> std::io::Result<()> {
    let path = abspath(path);
    let tmp = PathBuf::from(format!("{}.tmp-{}", path.display(), std::process::id()));
    let res = (|| -> std::io::Result<()> {
        let mut f = fs::File::create(&tmp)?;
        f.write_all(text.as_bytes())?;
        f.flush()?;
        f.sync_all()?;
        drop(f);
        let back = fs::read(&tmp)?;
        assert!(back == text.as_bytes(), "临时件回读与入参不一致，终止写盘");
        fs::rename(&tmp, &path)
    })();
    if res.is_err() {
        let _ = fs::remove_file(&tmp);
    }
    res
}

fn print_summary(items: &Items, lp: &Path) {
    let tot_msg: i64 = items.values().map(|v| v.messages).sum();
    let tot_eff: i64 = items.values().map(|v| v.read_effective).sum();
    let tot_spec: i64 = items.values().map(|v| v.read_spec).sum();
    let tot_q: i64 = items.values().map(|v| v.queued_spec).sum();
    let done = items.values().filter(|v| v.status == "completed").count();
    say!("[ledger] {}", lp.display());
    say!("  库 {} ｜ 全库 {} 封", items.len(), tot_msg);
    if tot_msg <= 0 {
        return;
    }
    say!(
        "  已读（权威口径 read_effective）{}（{:.1}%）｜ 旧口径 read_spec {}（{:.1}%）｜ 其中预建待判读 {}",
        tot_eff,
        tot_eff as f64 * 100.0 / tot_msg as f64,
        tot_spec,
        tot_spec as f64 * 100.0 / tot_msg as f64,
        tot_q
    );
    say!(
        "  completed 库 {} ｜ 未闭环 {} ｜ 剩余 {} 封",
        done,
        items.len() - done,
        tot_msg - tot_eff
    );
    say!("\n  未闭环库补挖起点（按剩余封数升序，前 15）：");
    let mut pend: Vec<(&String, &Item)> = items
        .order
        .iter()
        .filter_map(|k| items.get(k).map(|v| (k, v)))
        .filter(|(_, v)| v.status != "completed")
        .collect();
    pend.sort_by_key(|(_, v)| v.messages - v.read_effective);
    for (k, v) in pend.iter().take(15) {
        let hi = v.records.iter().map(|m| m.hi).max().unwrap_or(0);
        say!(
            "    {:<22} 全库 {:7} ｜ 已读 {:7} ｜ 剩余 {:6} ｜ 建议 offset {}{}",
            k,
            v.messages,
            v.read_effective,
            v.messages - v.read_effective,
            hi,
            if v.queued_spec != 0 {
                format!("  (+预建队列 {})", v.queued_spec)
            } else {
                String::new()
            }
        );
    }
}

// ── 重建／追加入口 ──────────────────────────────────────────────────────

struct Ctx {
    maildir: PathBuf,
}

fn cmd_rebuild(
    c: &Ctx,
    spec_dir: &Path,
    review_logs: Option<&Path>,
    catalog_path: Option<&Path>,
    ledger_path: Option<&Path>,
    maildir: Option<&Path>,
    quiet: bool,
) -> std::result::Result<(Items, PathBuf), String> {
    let review_logs = review_logs
        .map(|p| p.to_path_buf())
        .unwrap_or_else(|| spec_dir.join("review_logs"));
    let catalog_path = catalog_path
        .map(|p| p.to_path_buf())
        .unwrap_or_else(|| spec_dir.join("mail2d_catalog_by_size.json"));
    let ledger_path = ledger_path
        .map(|p| p.to_path_buf())
        .unwrap_or_else(|| spec_dir.join("mail2d_read_ledger.json"));
    let catalog: OV = match fs::read_to_string(&catalog_path)
        .ok()
        .and_then(|t| serde_json::from_str(&t).ok())
    {
        Some(v) => v,
        None => {
            return Err(format!(
                "catalog 不可读或非合法 JSON：{}",
                catalog_path.display()
            ));
        }
    };
    let (iv, ivq, skipped) = collect_spec_spans(spec_dir, &review_logs);
    let scope = discover_scope(maildir.unwrap_or(&c.maildir));
    let items = build_items(&catalog, &scope, &iv, &ivq, None);
    let out = render(&items, None, None);
    write_atomic(&ledger_path, &dumps(&out, 1)).map_err(|e| format!("写台账失败：{e}"))?;
    if !quiet {
        for name in &skipped {
            say!("  ⚠ spec 跳过（无法解析或缺 lib／offset／n）：{name}");
        }
        print_summary(&items, &ledger_path);
    }
    Ok((items, ledger_path))
}

#[allow(clippy::too_many_arguments)]
fn cmd_append(
    _c: &Ctx,
    ledger_path: &Path,
    append_path: &Path,
    catalog_path: Option<&Path>,
    out_path: Option<&Path>,
    quiet: bool,
) -> std::result::Result<(Items, usize, usize, PathBuf), String> {
    let ledger_path = abspath(ledger_path);
    let out_path = out_path
        .map(|p| p.to_path_buf())
        .unwrap_or_else(|| ledger_path.clone());
    let catalog_path = catalog_path.map(|p| p.to_path_buf()).unwrap_or_else(|| {
        ledger_path
            .parent()
            .unwrap_or(Path::new("."))
            .join("mail2d_catalog_by_size.json")
    });
    let (records, err) = read_append_file(append_path);
    if let Some(e) = err {
        return Err(e);
    }
    let records = records.unwrap_or_default();
    let ledger: OV = if ledger_path.exists() {
        match fs::read_to_string(&ledger_path)
            .ok()
            .and_then(|t| serde_json::from_str(&t).ok())
        {
            Some(v) => v,
            None => return Err(format!("现有台账不可解析：{}", ledger_path.display())),
        }
    } else {
        OV::Obj(vec![("items".into(), OV::Obj(Vec::new()))])
    };
    if !matches!(ledger, OV::Obj(_)) {
        return Err(format!(
            "现有台账顶层须为 JSON 对象：{}",
            ledger_path.display()
        ));
    }
    let (mut iv, mut ivq, fallback) = spans_from_ledger(&ledger);
    let (added, dup, added_recs) = apply_appends(&mut iv, &mut ivq, &records);

    let catalog: OV = match fs::read_to_string(&catalog_path)
        .ok()
        .and_then(|t| serde_json::from_str(&t).ok())
    {
        Some(v) => v,
        None => OV::Obj(vec![("items".into(), OV::Arr(Vec::new()))]),
    };
    let mut cat_map: BTreeMap<String, (Option<i64>, String)> = BTreeMap::new();
    if let Some(OV::Arr(cat_items)) = catalog.get("items") {
        for x in cat_items {
            if let Some(db) = x.get("db").and_then(|d| d.as_str()) {
                cat_map.insert(
                    db.strip_suffix(".duckdb").unwrap_or(db).to_string(),
                    (
                        x.get("messages").and_then(|v| v.as_i64()),
                        x.get("traversal_status")
                            .and_then(|v| v.as_str())
                            .unwrap_or("")
                            .to_string(),
                    ),
                );
            }
        }
    }

    let mut items = Items::default();
    if let Some(OV::Obj(entries)) = ledger.get("items") {
        for (k, v) in entries {
            let parsed = item_from_ov(v);
            match parsed {
                Some(it) => items.insert(k.clone(), it),
                None => {
                    // 非标准条目：保留原文（以最小 Item 无法表达时跳过，仅追加模式涉及库才重算）
                }
            }
        }
    }
    let mut changed: Vec<String> = Vec::new();
    let libs: std::collections::BTreeSet<String> = records.iter().map(|r| r.lib.clone()).collect();
    for lib in libs {
        let ms = cat_map
            .get(&lib)
            .cloned()
            .or_else(|| fallback.get(&lib).cloned());
        let Some((Some(tot), stt)) = ms else {
            say!("  ⚠ 追加涉及库 {lib} 既无 catalog 条目也无台账条目，无法定 messages，跳过");
            continue;
        };
        let new = derive_item(
            tot,
            &stt,
            iv.get(&lib).map(|v| v.as_slice()).unwrap_or(&[]),
            ivq.get(&lib).map(|v| v.as_slice()).unwrap_or(&[]),
        );
        let old = items.get(&lib).cloned();
        if old.as_ref() != Some(&new) {
            let mut diffs: Vec<&str> = Vec::new();
            for fld in [
                "read_spec",
                "read_judged",
                "read_effective",
                "queued_spec",
                "records",
                "queued_records",
            ] {
                let same = match (&old, fld) {
                    (Some(o), "read_spec") => o.read_spec == new.read_spec,
                    (Some(o), "read_judged") => o.read_judged == new.read_judged,
                    (Some(o), "read_effective") => o.read_effective == new.read_effective,
                    (Some(o), "queued_spec") => o.queued_spec == new.queued_spec,
                    (Some(o), "records") => o.records == new.records,
                    (Some(o), _) => o.queued_records == new.queued_records,
                    (None, _) => false,
                };
                if !same {
                    diffs.push(fld);
                }
            }
            changed.push(format!("{}（{}）", lib, diffs.join("、")));
            items.insert(lib.clone(), new);
        }
    }

    let mut note = ledger
        .get("note")
        .and_then(|x| x.as_str())
        .unwrap_or(NOTE)
        .to_string();
    if added > 0 {
        let stamp = chrono::Local::now().format("%Y-%m-%d %H:%M").to_string();
        let desc = added_recs
            .iter()
            .map(|r| format!("{}={}({}–{})", r.lib, r.tag, r.lo, r.hi))
            .collect::<Vec<_>>()
            .join("、");
        note = format!(
            "{note}｜{stamp} 台账追加（{desc}；records +{added} 条，read_* 按重建口径重算）"
        );
    }
    let updated = if added == 0 {
        ledger
            .get("updated")
            .and_then(|x| x.as_str())
            .map(|s| s.to_string())
    } else {
        Some(chrono::Local::now().format("%Y-%m-%dT%H:%M").to_string())
    };
    let out = render(&items, updated, Some(note));
    let mut text = dumps(&out, 1);
    let before: Option<Vec<u8>> = fs::read(&out_path).ok();
    if let Some(b) = &before {
        text = dumps(&out, detect_indent(b));
    }
    if before.as_deref() != Some(text.as_bytes()) {
        write_atomic(&out_path, &text).map_err(|e| format!("写台账失败：{e}"))?;
    }
    if !quiet {
        say!(
            "[ledger] {}（追加 {}：新增 {} 条，重复跳过 {} 条；重算库 {} 个）",
            out_path.display(),
            append_path
                .file_name()
                .and_then(|n| n.to_str())
                .unwrap_or(""),
            added,
            dup,
            changed.len()
        );
        for line in &changed {
            say!("    {line}");
        }
        print_summary(&items, &out_path);
    }
    Ok((items, added, dup, out_path))
}

fn item_from_ov(v: &OV) -> Option<Item> {
    let messages = v.get("messages").and_then(|x| x.as_i64())?;
    let mrec = |field: &str| -> Vec<Merged> {
        match v.get(field) {
            Some(OV::Arr(a)) => a
                .iter()
                .filter_map(|r| {
                    Some(Merged {
                        lo: r.get("lo").and_then(|x| x.as_i64())?,
                        hi: r.get("hi").and_then(|x| x.as_i64())?,
                        tags: match r.get("tags") {
                            Some(OV::Arr(ts)) => ts
                                .iter()
                                .map(|t| t.as_str().map(|s| s.to_string()))
                                .collect(),
                            _ => Vec::new(),
                        },
                        source: r
                            .get("source")
                            .and_then(|x| x.as_str())
                            .unwrap_or("")
                            .to_string(),
                    })
                })
                .collect(),
            _ => Vec::new(),
        }
    };
    Some(Item {
        messages,
        status: v
            .get("status")
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .to_string(),
        read_spec: v.get("read_spec").and_then(|x| x.as_i64()).unwrap_or(0),
        read_judged: v.get("read_judged").and_then(|x| x.as_i64()).unwrap_or(0),
        queued_spec: v.get("queued_spec").and_then(|x| x.as_i64()).unwrap_or(0),
        read_effective: v
            .get("read_effective")
            .and_then(|x| x.as_i64())
            .unwrap_or(0),
        status_source: v
            .get("status_source")
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .to_string(),
        records: mrec("records"),
        queued_records: mrec("queued_records"),
    })
}

// ── 自检 ──────────────────────────────────────────────────────────────

fn write_json_file(path: &Path, obj: &OV) {
    if let Some(d) = path.parent() {
        let _ = fs::create_dir_all(d);
    }
    let _ = fs::write(path, format!("{}\n", dump_py(obj, 1, 0)));
}

fn assert_clean_bytes(path: &Path) -> Vec<u8> {
    let raw = fs::read(path).unwrap_or_default();
    assert!(
        !raw.starts_with(&[0xef, 0xbb, 0xbf]),
        "落盘件带 BOM：{}",
        path.display()
    );
    assert!(!raw.contains(&b'\r'), "落盘件含 CR：{}", path.display());
    raw
}

fn cmd_selftest(_here: &Path) -> i32 {
    let tmp = std::env::temp_dir().join(format!("mail2d_ledger_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    let mut fails: Vec<String> = Vec::new();
    let catalog = OV::Obj(vec![(
        "items".into(),
        OV::Arr(vec![OV::Obj(vec![
            ("db".into(), OV::Str("lib.duckdb".into())),
            ("messages".into(), OV::Int(40)),
            ("traversal_status".into(), OV::Str("in_progress".into())),
        ])]),
    )]);

    // ① 重建基线
    let spec_dir = tmp.join("rebuild");
    let _ = fs::create_dir_all(spec_dir.join("review_logs"));
    write_json_file(&spec_dir.join("mail2d_catalog_by_size.json"), &catalog);
    write_json_file(
        &spec_dir.join("_batch_t_b001.json"),
        &OV::Obj(vec![
            ("lib".into(), OV::Str("lib".into())),
            ("offset".into(), OV::Int(0)),
            ("n".into(), OV::Int(20)),
            ("tag".into(), OV::Str("t_b001".into())),
        ]),
    );
    write_json_file(
        &spec_dir.join("_batch_t_b002.json"),
        &OV::Obj(vec![
            ("lib".into(), OV::Str("lib".into())),
            ("offset".into(), OV::Int(20)),
            ("n".into(), OV::Int(20)),
            ("tag".into(), OV::Str("t_b002".into())),
        ]),
    );
    let c = Ctx {
        maildir: tmp.join("nomail"),
    };
    let (rebuilt, _p) = match cmd_rebuild(
        &c,
        &spec_dir,
        None,
        None,
        None,
        Some(&tmp.join("nomail")),
        true,
    ) {
        Ok(x) => x,
        Err(e) => {
            say!("  ❌ 判据非空自检失败：重建异常 {e}");
            let _ = fs::remove_dir_all(&tmp);
            return 1;
        }
    };

    // ② 追加路径
    let app_dir = tmp.join("append");
    let _ = fs::create_dir_all(&app_dir);
    write_json_file(&app_dir.join("mail2d_catalog_by_size.json"), &catalog);
    let ledger = app_dir.join("mail2d_read_ledger.json");
    write_json_file(
        &ledger,
        &OV::Obj(vec![
            ("updated".into(), OV::Str("2026-10-22".into())),
            ("note".into(), OV::Str("".into())),
            ("items".into(), OV::Obj(Vec::new())),
        ]),
    );
    let append_file = app_dir.join("append.jsonl");
    let _ = fs::write(
        &append_file,
        "{\"lib\": \"lib\", \"lo\": 0, \"hi\": 20, \"tag\": \"t_b001\"}\n{\"lib\": \"lib\", \"lo\": 20, \"hi\": 40, \"tag\": \"t_b002\"}\n",
    );
    let (items, added, dup, out) = match cmd_append(&c, &ledger, &append_file, None, None, true) {
        Ok(x) => x,
        Err(e) => {
            say!("  ❌ 判据非空自检失败：追加异常 {e}");
            let _ = fs::remove_dir_all(&tmp);
            return 1;
        }
    };
    if (added, dup) != (2, 0) {
        fails.push(format!("正例应新增 2 条、重复 0 条，实际 {added}／{dup}"));
    }
    let rebuilt_map: BTreeMap<String, Item> = rebuilt.map.clone();
    if items.map != rebuilt_map {
        fails.push("正例结果与同输入重建不一致".into());
    }
    let rec = items
        .get("lib")
        .map(|x| x.records.clone())
        .unwrap_or_default();
    let want_rec = vec![Merged {
        lo: 0,
        hi: 40,
        tags: vec![Some("t_b001".into()), Some("t_b002".into())],
        source: "spec".into(),
    }];
    if rec != want_rec {
        fails.push(format!("正例 records 未按重建口径合并：{rec:?}"));
    }
    if items.get("lib").map(|x| (x.read_effective, x.read_spec)) != Some((40, 40)) {
        fails.push("正例派生读量不符".into());
    }
    let back: OV = fs::read_to_string(&out)
        .ok()
        .and_then(|t| serde_json::from_str(&t).ok())
        .unwrap_or(OV::Null);
    let back_rec = back
        .get("items")
        .and_then(|x| x.get("lib"))
        .and_then(|x| x.get("records"))
        .cloned();
    if back_rec != Some(OV::Arr(rec.iter().map(|m| m.to_ov()).collect())) {
        fails.push("正例落盘回读与内存结果不符".into());
    }

    // ③ 重复 key
    let raw_before = assert_clean_bytes(&out);
    let (_i2, added2, dup2, out2) = cmd_append(&c, &ledger, &append_file, None, None, true)
        .unwrap_or((Items::default(), 0, 0, out.clone()));
    if added2 != 0 || dup2 != 2 {
        fails.push(format!(
            "重复 key 应新增 0 条、跳过 2 条，实际 {added2}／{dup2}"
        ));
    }
    if assert_clean_bytes(&out2) != raw_before {
        fails.push("重复 key 复跑后台账字节被改写".into());
    }

    // ④ 坏 JSON
    let bad_file = app_dir.join("bad.jsonl");
    let _ = fs::write(
        &bad_file,
        "{\"lib\": \"lib\", \"lo\": 40, \"hi\": 60, \"tag\": \"t_b003\"}\n{坏 JSON\n",
    );
    let rc = if cmd_append(&c, &ledger, &bad_file, None, None, true).is_err() {
        1
    } else {
        0
    };
    if rc != 1 {
        fails.push(format!("坏 JSON 追加件应返回 1，实际 {rc}"));
    }
    if assert_clean_bytes(&out) != raw_before {
        fails.push("坏 JSON 拒收后台账字节被改动".into());
    }

    let _ = fs::remove_dir_all(&tmp);
    if !fails.is_empty() {
        say!("  ❌ 判据非空自检失败：");
        for f in &fails {
            say!("     - {f}");
        }
        return 1;
    }
    say!(
        "  ✅ 判据非空自检通过：正例（空台账＋2 条追加 ≡ 同输入重建）1／1；负例（重复 key 不增行、坏 JSON 拒收且字节不变）2／2"
    );
    0
}

// ── CLI ──────────────────────────────────────────────────────────────

struct Opts {
    append: Option<String>,
    ledger: Option<String>,
    catalog: Option<String>,
    maildir: Option<String>,
    selftest: bool,
}

fn parse_args(args: &[String]) -> Opts {
    let mut o = Opts {
        append: None,
        ledger: None,
        catalog: None,
        maildir: None,
        selftest: false,
    };
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--append" | "--ledger" | "--catalog" | "--maildir" => {
                let key = args[i].clone();
                if let Some(v) = args.get(i + 1) {
                    match key.as_str() {
                        "--append" => o.append = Some(v.clone()),
                        "--ledger" => o.ledger = Some(v.clone()),
                        "--catalog" => o.catalog = Some(v.clone()),
                        _ => o.maildir = Some(v.clone()),
                    }
                    i += 1;
                }
            }
            "--selftest" => o.selftest = true,
            _ => {}
        }
        i += 1;
    }
    o
}

fn main_flow(root: &Path, o: &Opts) -> i32 {
    let here = root.join("00-编纂规则与格式规范/01-规则/脚本与命令");
    let c = Ctx {
        maildir: root.join("03-原始史料库/11-邮件列表史料"),
    };
    if o.selftest {
        return cmd_selftest(&here);
    }
    let maildir = o
        .maildir
        .as_deref()
        .map(PathBuf::from)
        .unwrap_or_else(|| c.maildir.clone());
    let ledger = o
        .ledger
        .as_deref()
        .map(PathBuf::from)
        .unwrap_or_else(|| here.join("mail2d_read_ledger.json"));
    if let Some(app) = &o.append {
        match cmd_append(
            &c,
            &ledger,
            Path::new(app),
            o.catalog.as_deref().map(Path::new),
            None,
            false,
        ) {
            Ok(_) => 0,
            Err(e) => {
                say!("追加失败（未写盘）：{e}");
                1
            }
        }
    } else {
        let catalog = o
            .catalog
            .as_deref()
            .map(PathBuf::from)
            .unwrap_or_else(|| here.join("mail2d_catalog_by_size.json"));
        if !catalog.exists() {
            say!(
                "重建失败：catalog 不存在 {}（本目录为参考件，运行请用 script/_db_row_mining/ 原件）",
                catalog.display()
            );
            return 2;
        }
        match cmd_rebuild(
            &c,
            &here,
            None,
            Some(&catalog),
            Some(&ledger),
            Some(&maildir),
            false,
        ) {
            Ok(_) => 0,
            Err(e) => {
                say!("重建失败：{e}");
                2
            }
        }
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let o = parse_args(args);
    Ok(ExitCode::from(main_flow(root, &o) as u8))
}
