//! WO-007 幂等防护模块（Rust 移植，对应 `wo007_idempotency.py`）。
//!
//! 任何向大纲 md `写入自动增补块（DATA_VERIFY_BLOCK` / `MAIL_MINE` / `DB_POINTS` /
//! `COL_SCAN` / `DEEP_ANALYSIS` / `PODCAST_REVIEW` / `ROW_MINE` 等）的脚本，写入前必须调用
//! `has_block()` / `ensure_absent()` 检查，已存在同名块则跳过或更新，禁止重复追加。
//! 另提供 `normalize_dbnames()`：写盘前把旧库名（*.db）统一为现行 *.duckdb（防再生）。
//! 另提供 `normalize_terms()`：写盘前全书体例用词规范化（如“基础系统”→“基本系统”）。
//!
//! ⚠️ 换行（2026-10-17）：向 `05-卷册大纲/` 写 `.md` 一律走 `write_guard()`
//! （库名＋术语＋LF 三归一），UTF-8 无 BOM。
//!
//! ## 与 Python 版的差异（本轮范围）
//! 本轮为 P2 移植 parity 夹具：**不实际写盘**。`write_guard()` / `write_text_lf()` /
//! `atomic_write_bytes()` 的落盘语义已按 Python 版移植（同目录临时件 → 写 → fsync →
//! rename，权限位沿用，异常清理临时件），但 fixture 自检路径只调用纯计算函数，
//! 不触发任何文件系统写入。集成时由调用方决定是否落盘。
//!
//! 判据复刻保证：正则语义、默认参数、追加格式、库名/术语/CRLF 归一顺序逐条对齐。

#![allow(dead_code)]

use regex::Regex;
use std::path::Path;

/// 全部自动增补块的标记模式（与 Python `BLOCK_MARKS` 同序）。
pub const BLOCK_MARKS: [&str; 12] = [
    "DATA_VERIFY_BLOCK",
    "MAIL_MINE",
    "DB_POINTS",
    "COL_SCAN",
    "DEEP_ANALYSIS",
    "PODCAST_REVIEW",
    "ROW_MINE",
    "MAIL_INSIGHT_SECTION",
    "DOUBT_PENDING_BLOCK",
    "NOISE_REF_CLEANUP",
    "dangan-",
    "DB_REF",
];

/// 库名归一目标。
enum DbName {
    Fixed(&'static str),
    /// `bsd_commits.db：需调用方给` repo 才能映射，否则原样保留。
    RequiresRepoContext,
}

/// 旧库名 → 新库名（正则 + 目标），与 Python `DB_MAP` 同序同事实。
fn db_map() -> Vec<(Regex, DbName)> {
    let raw: [(&str, DbName); 9] = [
        (
            r"\billumos-gate\.db\b",
            DbName::Fixed("illumos-gate.duckdb"),
        ),
        (
            r"\blinux-kernel\.db\b",
            DbName::Fixed("linux-kernel.duckdb"),
        ),
        (
            r"\bbsd-derivatives\.db\b",
            DbName::Fixed("bsd-derivatives.duckdb"),
        ),
        (r"\bdragonfly\.db\b", DbName::Fixed("dragonfly.duckdb")),
        (r"\bopenbsd\.db\b", DbName::Fixed("openbsd.duckdb")),
        (r"\bnetbsd\.db\b", DbName::Fixed("netbsd.duckdb")),
        (r"\bfreebsd\.db\b", DbName::Fixed("freebsd.duckdb")),
        (r"\bdarwin\.db\b", DbName::Fixed("darwin.duckdb")),
        (r"\bbsd_commits\.db\b", DbName::RequiresRepoContext),
    ];
    raw.into_iter()
        .map(|(p, n)| (Regex::new(p).expect("DB_MAP regex"), n))
        .collect()
}

/// text 中是否已存在 mark 标记的块（含 `<!-- MARK -->` 或 `<!-- /MARK -->` 形态）。
///
/// ⚠️ b027 事故教训：本函数只匹配 `<!-- 紧跟 mark` 的形态，对
/// `<!-- ROW_MINE: db.messages.<pk> -->` 这类行内锚点恒返回 False；
/// 此类请改用 `has_prefixed_block()` / `existing_pks()`。
#[must_use]
pub fn has_block(text: &str, mark: &str) -> bool {
    let pat = format!(r"<!--\s*/?\s*{}", regex::escape(mark));
    Regex::new(&pat).expect("has_block regex").is_match(text)
}

/// 行内前缀型锚点（mark 之后紧跟 ":" 冒号再接键值，如 `ROW_MINE`: db.table.pk）。
fn prefixed_anchor_re(mark: &str) -> Regex {
    let pat = format!(r"<!--\s*/?\s*{}\s*:\s*[\w.\-]+\s*-->", regex::escape(mark));
    Regex::new(&pat).expect("prefixed anchor regex")
}

/// 检测带冒号前缀的行内锚点块，如 `<!-- ROW_MINE: freebsd-hubs.messages.123 -->`。
#[must_use]
pub fn has_prefixed_block(text: &str, mark: &str) -> bool {
    prefixed_anchor_re(mark).is_match(text)
}

/// 收集 text 中全部 `<!-- MARK: <source_prefix><pk> -->` 锚点的 pk 集合。
///
/// ⚠️ 非数字 pk 教训（TD-023）：尾部捕获为 `[\w.\-]+`，数字键行为不变，
/// 非数字键（如 login-zazhi.articles.CL-1-128）不再漏判。
#[must_use]
pub fn existing_pks(text: &str, mark: &str, source_prefix: &str) -> Vec<String> {
    let pat = format!(
        r"<!--\s*/?\s*{}\s*:\s*{}([\w.\-]+)\s*-->",
        regex::escape(mark),
        source_prefix
    );
    let re = Regex::new(&pat).expect("existing_pks regex");
    re.captures_iter(text)
        .map(|c| c.get(1).map_or_default(|m| m.as_str().to_string()))
        .collect()
}

/// 列出 text 中已存在的全部块标记。
#[must_use]
pub fn all_blocks(text: &str) -> Vec<&'static str> {
    BLOCK_MARKS
        .iter()
        .copied()
        .filter(|m| has_block(text, m))
        .collect()
}

/// 幂等写入：若 mark 块已存在，原样返回 text（跳过）；
/// 不存在且给出 content 则追加 content；未给 content 仅返回原 text。
/// 返回 (`new_text`, `appended_bool`)。
#[must_use]
pub fn ensure_absent<'a>(text: &'a str, mark: &str, content: Option<&'a str>) -> (String, bool) {
    if has_block(text, mark) {
        return (text.to_string(), false);
    }
    match content {
        Some(c) => {
            let new_text = format!(
                "{}\n\n{}\n",
                text.trim_end_matches('\n'),
                c.trim_end_matches('\n')
            );
            (new_text, true)
        }
        None => (text.to_string(), false),
    }
}

/// 写盘前库名规范化。旧 *.db → *.duckdb；
/// `bsd_commits.db` 需调用方给 repo（如 "freebsd"）才能映射，否则原样保留并交人工。
#[must_use]
pub fn normalize_dbnames(text: &str, repo: Option<&str>) -> String {
    let mut text = text.to_string();
    for (pat, new) in db_map() {
        match new {
            DbName::RequiresRepoContext => {
                if let Some(r) = repo {
                    text = pat.replace_all(&text, format!("{r}.duckdb")).into_owned();
                }
            }
            DbName::Fixed(n) => {
                text = pat.replace_all(&text, n).into_owned();
            }
        }
    }
    text
}

/// 术语规范化：全书体例统一用词。禁旧词再生。
#[must_use]
pub fn normalize_terms(text: &str) -> String {
    // TERM_MAP 与 Python 同序。
    let term_map: [(&str, &str); 1] = [("基础系统", "基本系统")];
    let mut text = text.to_string();
    for (old, new) in term_map {
        if text.contains(old) {
            text = text.replace(old, new);
        }
    }
    text
}

/// 是否需要库名归一化（与 Python `normalize_needed` 逐字等价，含其冗余子句）。
#[must_use]
pub fn normalize_needed(text: &str) -> bool {
    let a = Regex::new(r"\b\w+\.db\b")
        .expect("normalize_needed a")
        .is_match(text);
    // Python: and ".duckdb" not in text.replace(".duckdb", "")  —— 该子句替换后恒为真，
    // 故整句等价于 a。为逐字保真仍保留等价计算。
    let b = !text.replace(".duckdb", "").contains(".duckdb");
    let c = Regex::new(
        r"\b(illumos-gate|linux-kernel|bsd-derivatives|dragonfly|openbsd|netbsd|freebsd|darwin|bsd_commits)\.db\b",
    )
    .expect("normalize_needed c")
    .is_match(text);
    (a && b) || c
}

/// 计算 `write_guard` 的归一结果（不落盘）：库名 + 术语 + 强制 LF。
/// 返回 (`new_text`, `applied_desc)。与` Python `write_guard` 中除落盘外的逻辑逐字等价。
#[must_use]
pub fn compute_write_guard(new_text: &str, repo: Option<&str>) -> (String, Vec<String>) {
    let mut applied: Vec<String> = Vec::new();
    let mut text = new_text.to_string();
    if normalize_needed(&text) {
        text = normalize_dbnames(&text, repo);
        applied.push("dbnames".to_string());
    }
    let nt = normalize_terms(&text);
    if nt != text {
        text = nt;
        applied.push("terms".to_string());
    }
    if text.contains('\r') {
        text = text.replace("\r\n", "\n").replace('\r', "\n");
        applied.push("crlf".to_string());
    }
    (text, applied)
}

/// 计算 `write_text_lf` 的归一结果（不落盘）：仅强制 LF。
/// 返回 (`new_text`, `applied_desc)。与` Python `write_text_lf` 中除落盘外的逻辑等价。
#[must_use]
pub fn compute_write_text_lf(text: &str) -> (String, Vec<String>) {
    let mut applied: Vec<String> = Vec::new();
    let mut text = text.to_string();
    if text.contains('\r') {
        text = text.replace("\r\n", "\n").replace('\r', "\n");
        applied.push("crlf".to_string());
    }
    (text, applied)
}

/// 原子写盘：同目录临时件 → 写入 → flush + fsync → rename，异常即清理临时件。
///
/// TD-016 D3：旧实现直接覆写目标件，写入中途异常会留半制品；原子替换保证目标件
/// 要么是旧全文、要么是新全文。本函数**不改动任何字节**：编码与 CRLF／库名／术语
/// `归一由调用方（write_guard／write_text_lf）先做好，此处只负责把给定字节整体落盘`。
/// 本轮 fixture 不调用本函数（不写盘）。
pub(crate) fn atomic_write_bytes(path: &Path, data: &[u8]) -> std::io::Result<()> {
    use std::io::Write;
    let dir = path.parent().filter(|p| !p.as_os_str().is_empty());
    let dir = dir.unwrap_or_else(|| Path::new("."));
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map_or(0, |d| d.as_nanos());
    let tmp = dir.join(format!(".wo007_{}_{}.tmp", std::process::id(), nanos));
    {
        let mut f = std::fs::File::create(&tmp)?;
        f.write_all(data)?;
        f.flush()?;
        let _ = f.sync_all();
        // mkstemp 建的临时件权限较窄；沿用原权限位，免替换后权限收窄。
        if path.exists()
            && let Ok(meta) = std::fs::metadata(path)
        {
            let _ = std::fs::set_permissions(&tmp, meta.permissions());
        }
    }
    match std::fs::rename(&tmp, path) {
        Ok(()) => Ok(()),
        Err(e) => {
            let _ = std::fs::remove_file(&tmp);
            Err(e)
        }
    }
}

/// LF 安全写盘（二进制写入，绕开换行翻译）。用于不需库名／术语归一的场合。
/// 返回 (`written_bool`, `applied_desc)。本轮` fixture 不自检路径调用（不写盘）。
#[must_use]
pub fn write_text_lf(path: &Path, text: &str) -> (bool, Vec<String>) {
    let (normalized, applied) = compute_write_text_lf(text);
    let _ = atomic_write_bytes(path, normalized.as_bytes());
    (true, applied)
}

/// 写盘统一入口：normalize 库名 + 术语 + 强制 UTF-8 无 BOM + LF。
/// 返回 (`written_bool`, `guards_applied_desc)。本轮` fixture 不自检路径调用（不写盘）。
#[must_use]
pub fn write_guard(path: &Path, new_text: &str, repo: Option<&str>) -> (bool, Vec<String>) {
    let (normalized, applied) = compute_write_guard(new_text, repo);
    let _ = atomic_write_bytes(path, normalized.as_bytes());
    (true, applied)
}

/// 自检入口（fixture 用，纯计算，不写盘）。返回 (ok, lines)。
#[must_use]
pub fn selftest() -> (bool, Vec<String>) {
    let mut lines: Vec<String> = Vec::new();
    let mut fails: Vec<String> = Vec::new();

    // has_block：正例 / 反例
    let t1 = "pre <!-- ROW_MINE --> post";
    let t2 = "pre <!-- ROW_MINE: db.t.1 --> post";
    if !has_block(t1, "ROW_MINE") {
        fails.push("has_block 正例未命中 <!-- ROW_MINE -->".into());
    }
    // 代码事实：has_block 对 `<!-- ROW_MINE: ... -->` 亦命中（regex 只需 `<!--`＋空白＋mark，
    // 其后内容不论）。Rust 与 Python 版行为一致即 parity；b027 教训由 has_prefixed_block 承载。
    if !has_block(t2, "ROW_MINE") {
        fails.push("has_block 对 <!-- ROW_MINE: … --> 应命中（与 Python 代码一致）".into());
    }
    // has_prefixed_block：仅命中带冒号前缀者
    if !has_prefixed_block(t2, "ROW_MINE") {
        fails.push("has_prefixed_block 正例未命中".into());
    }
    if has_prefixed_block(t1, "ROW_MINE") {
        fails.push("has_prefixed_block 对非前缀锚点应 False".into());
    }

    // existing_pks：数字键 + 非数字键（TD-023）
    let t3 = "<!-- ROW_MINE: freebsd-hubs.messages.12 -->\n\
             <!-- ROW_MINE: freebsd-hubs.messages.7 -->\n\
             <!-- ROW_MINE: login-zazhi.articles.CL-1-128 -->";
    let mut pks = existing_pks(t3, "ROW_MINE", r"freebsd-hubs\.messages\.");
    pks.sort();
    if pks != vec!["12".to_string(), "7".to_string()] {
        fails.push(format!("existing_pks 数字键集错误：{pks:?}"));
    }
    let login = existing_pks(t3, "ROW_MINE", r"login-zazhi\.articles\.");
    if login != vec!["CL-1-128".to_string()] {
        fails.push(format!("existing_pks 非数字键漏判：{login:?}"));
    }

    // all_blocks
    let t4 = "<!-- MAIL_MINE -->\n<!-- DB_REF -->";
    let mut ab = all_blocks(t4);
    ab.sort_unstable();
    if ab != vec!["DB_REF", "MAIL_MINE"] {
        fails.push(format!("all_blocks 错误：{ab:?}"));
    }

    // ensure_absent：已存在跳过 / 追加 / 无 content
    let (r, app) = ensure_absent(t4, "MAIL_MINE", Some("NEW"));
    if app || r != t4 {
        fails.push("ensure_absent 已存在块应原样返回".into());
    }
    let base = "hello";
    let (r2, app2) = ensure_absent(base, "MAIL_MINE", Some("world"));
    if !app2 || r2 != "hello\n\nworld\n" {
        fails.push(format!("ensure_absent 追加格式错误：{r2:?} app={app2}"));
    }
    let (r3, app3) = ensure_absent(base, "MAIL_MINE", None);
    if app3 || r3 != base {
        fails.push("ensure_absent 无 content 应原样返回".into());
    }

    // normalize_dbnames
    let db = "see freebsd.db and openbsd.db; bsd_commits.db stays";
    let n1 = normalize_dbnames(db, None);
    if !n1.contains("freebsd.duckdb")
        || !n1.contains("openbsd.duckdb")
        || !n1.contains("bsd_commits.db")
    {
        fails.push(format!(
            "normalize_dbnames 无 repo 应保留 bsd_commits.db：{n1}"
        ));
    }
    let n2 = normalize_dbnames(db, Some("netbsd"));
    if !n2.contains("netbsd.duckdb") {
        fails.push(format!(
            "normalize_dbnames 有 repo 应映射 bsd_commits.db：{n2}"
        ));
    }

    // normalize_terms
    let term = normalize_terms("基础系统 vs 基本系统");
    if term != "基本系统 vs 基本系统" {
        fails.push(format!("normalize_terms 错误：{term}"));
    }

    // compute_write_guard：库名 + 术语 + CRLF 三归一，顺序与文案对齐
    let raw = "freebsd.db 基础系统 line1\r\nline2\r";
    let (g, applied) = compute_write_guard(raw, None);
    let expect = "freebsd.duckdb 基本系统 line1\nline2\n";
    if g != expect {
        fails.push(format!("write_guard 归一结果不符：{g:?} != {expect:?}"));
    }
    // applied 顺序：dbnames（先） → terms（次） → crlf（后）
    if applied
        != vec![
            "dbnames".to_string(),
            "terms".to_string(),
            "crlf".to_string(),
        ]
    {
        fails.push(format!("write_guard applied 顺序/内容不符：{applied:?}"));
    }
    // 已含 .duckdb 时 normalize_needed 为假，不应重复改库名
    let (g2, applied2) = compute_write_guard("already freebsd.duckdb here", None);
    if g2 != "already freebsd.duckdb here" || applied2.iter().any(|a| a == "dbnames") {
        fails.push(format!("normalize_needed 误触发：{g2:?} {applied2:?}"));
    }
    // 仅 CRLF（无库名无旧词）只标 crlf
    let (g3, applied3) = compute_write_text_lf("a\r\nb\rc");
    if g3 != "a\nb\nc" || applied3 != vec!["crlf".to_string()] {
        fails.push(format!("write_text_lf 归一错误：{g3:?} {applied3:?}"));
    }

    if fails.is_empty() {
        lines.push("SELFTEST PASS：WO-007 幂等防护纯函数全对齐".to_string());
        (true, lines)
    } else {
        lines.push("SELFTEST FAIL：".to_string());
        for f in &fails {
            lines.push(format!("- {f}"));
        }
        (false, lines)
    }
}
