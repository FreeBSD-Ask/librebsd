#![expect(
    missing_docs,
    clippy::expect_used,
    clippy::too_many_lines,
    clippy::format_push_string,
    clippy::unwrap_used,
    clippy::needless_borrow,
    clippy::items_after_statements,
    clippy::format_collect,
    clippy::default_trait_access,
    clippy::missing_errors_doc,
    reason = "CLI/移植模块剩余风格 lint 不影响正确性，后续逐步收敛"
)]
//! TUHS Wiki 独立 SQL 复核器（替代 `verify_tuhs_wiki_sql.py`）：
//! 对 `tuhs_wiki.duckdb` 以独立 SQL 与独立文件系统扫描复算 V1–V5、V10、V12。
//!
//! 独立性：不复用主验证器任何函数／常量；SQL 自写，哈希现算。V1 页面清单派生自写
//! `?do=index` 协议（SSRF 防线：只放行 http/https、无内嵌凭据、全局地址；连接钉定
//! 已校验 IP）。HTTPS 经 curl 子进程（`--resolve` 钉定、`--noproxy`、禁自动重定向），
//! 零新 Rust TLS 依赖（2026-12-08 ykla 批准）。
//! `--offline` 不重派生，只比对 `crawl_runs` 基线与 `pages` 集合。
//! 结果写 `verification`（`SQL-` 前缀）；编码 UTF-8 无 BOM、LF。

use anyhow::Result;
use regex::Regex;
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::fs;
use std::io::Write;
use std::net::{IpAddr, Ipv4Addr, Ipv6Addr, SocketAddr, ToSocketAddrs};
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode, Stdio};
use std::time::{Duration, Instant};

const STORAGE_PREFIX: &str = "v2.";
const DOKU: &str = "https://wiki.tuhs.org/doku.php";
const INDEX_USER_AGENT: &str = "librebsd-tuhs-wiki-sqlverify/1.0 (+https://wiki.tuhs.org; independent SQL re-check for a BSD history project; contact: ykla)";
const NAMESPACES: [&str; 14] = [
    "systems",
    "source",
    "features",
    "events",
    "people",
    "anecdotes",
    "images",
    "glossary",
    "publications",
    "misc",
    "wiki",
    "blog",
    "playground",
    "refnotes",
];
const TOP_PAGES: [&str; 2] = ["start", "syste"];
const TOP_SENTINEL: &str = "(top)";
const DNS_TIMEOUT: f64 = 10.0;
const MAX_REDIRECTS: usize = 5;

const ALLOWED_TEXT_EXT: [&str; 2] = ["md", "wikitext"];
const TRANSIENT_SUFFIX: [&str; 2] = ["wal", "tmp"];
const MAGIC_SIGNATURES: [(&[u8], &str); 5] = [
    (b"%PDF-", "pdf"),
    (b"PK\x03\x04", "zip"),
    (b"\x89PNG", "png"),
    (b"GIF8", "gif"),
    (b"\xff\xd8\xff", "jpeg"),
];
const REQUIRED_TABLES: [&str; 10] = [
    "pages",
    "fulltext",
    "fulltext_blocks",
    "links",
    "excluded_items",
    "conversions",
    "crawl_runs",
    "crawl_log",
    "verification",
    "schema_meta",
];

fn rx(pat: &str) -> Regex {
    Regex::new(pat).expect("内置正则应可编译")
}

macro_rules! say {
    ($($t:tt)*) => {{
        print!("{}{}", format!($($t)*), crate::cli_io::nl());
        use std::io::Write as _;
        let _ = std::io::stdout().flush();
    }};
}

macro_rules! esay {
    ($($t:tt)*) => {{
        eprint!("{}{}", format!($($t)*), crate::cli_io::nl());
        use std::io::Write as _;
        let _ = std::io::stderr().flush();
    }};
}

// ── 基础工具 ────────────────────────────────────────────────────────────

fn now_iso() -> String {
    chrono::Local::now().to_rfc3339_opts(chrono::SecondsFormat::Secs, false)
}

fn sha256_bytes(data: &[u8]) -> String {
    let mut h = Sha256::new();
    h.update(data);
    h.finalize().iter().map(|x| format!("{x:02x}")).collect()
}

fn sha256_file(path: &Path) -> std::io::Result<String> {
    let data = fs::read(path)?;
    Ok(sha256_bytes(&data))
}

/// 页面集合排序后以 LF 连接取 SHA-256（与抓取器同一口径，独立实现）。
fn sha256_page_set(page_ids: &BTreeSet<String>) -> String {
    sha256_bytes(
        page_ids
            .iter()
            .cloned()
            .collect::<Vec<_>>()
            .join("\n")
            .as_bytes(),
    )
}

/// 最长命名空间前缀；顶层页记 (top)。
fn namespace_of(page_id: &str, namespaces: &[String]) -> String {
    let mut best: Option<&str> = None;
    for ns in namespaces {
        if (page_id == ns || page_id.starts_with(&format!("{ns}:")))
            && best.is_none_or(|b| ns.len() > b.len())
        {
            best = Some(ns);
        }
    }
    best.map_or_else(|| TOP_SENTINEL.to_string(), ToString::to_string)
}

fn fmt_items(items: &[String], limit: usize) -> String {
    if items.is_empty() {
        return "（无）".to_string();
    }
    let mut shown = items
        .iter()
        .take(limit)
        .cloned()
        .collect::<Vec<_>>()
        .join("; ");
    if items.len() > limit {
        shown.push_str(&format!(" …（共 {} 项）", items.len()));
    }
    shown
}

fn clip(text: &str, limit: usize) -> String {
    let n = text.chars().count();
    if n <= limit {
        text.to_string()
    } else {
        format!(
            "{}…（已截断）",
            text.chars().take(limit).collect::<String>()
        )
    }
}

#[derive(Clone)]
struct CheckResult {
    check_id: String,
    name: String,
    expected: String,
    actual: String,
    passed: Option<bool>,
    detail: String,
    skipped: bool,
}

impl CheckResult {
    fn new(
        check_id: &str,
        name: &str,
        expected: &str,
        actual: &str,
        passed: Option<bool>,
        detail: impl Into<String>,
    ) -> Self {
        CheckResult {
            check_id: check_id.to_string(),
            name: name.to_string(),
            expected: expected.to_string(),
            actual: actual.to_string(),
            passed,
            detail: detail.into(),
            skipped: false,
        }
    }
    fn status(&self) -> &'static str {
        if self.skipped {
            return "INFO";
        }
        if self.passed == Some(true) {
            "PASS"
        } else {
            "FAIL"
        }
    }
}

fn detail_or(problems: &[String], ok_text: &str) -> String {
    if problems.is_empty() {
        ok_text.to_string()
    } else {
        problems.join("\n")
    }
}

fn fail(check_id: &str, name: &str, expected: &str, actual: &str, detail: &str) -> CheckResult {
    CheckResult::new(check_id, name, expected, actual, Some(false), detail)
}

// ── DuckDB CLI 访问 ─────────────────────────────────────────────────────

#[derive(Clone)]
struct Db {
    path: PathBuf,
}

impl Db {
    fn query(&self, sql: &str) -> Result<Vec<Value>, String> {
        let out = Command::new(crate::duck::cli_exe())
            .arg("-readonly")
            .arg("-json")
            .arg("-c")
            .arg(sql)
            .arg(&self.path)
            .output()
            .map_err(|e| format!("无法执行 duckdb：{e}"))?;
        if !out.status.success() {
            return Err(format!(
                "SQL 失败：{}（{sql}）",
                String::from_utf8_lossy(&out.stderr).trim()
            ));
        }
        let text = String::from_utf8_lossy(&out.stdout);
        let t = text.trim();
        if t.is_empty() {
            return Ok(Vec::new());
        }
        match serde_json::from_str::<Value>(t) {
            Ok(Value::Array(a)) => Ok(a),
            Ok(other) => Err(format!("期望 JSON 数组，实得：{other}")),
            Err(e) => Err(format!("JSON 解析失败：{e}")),
        }
    }

    fn exec(&self, sql: &str) -> Result<(), String> {
        let out = Command::new(crate::duck::cli_exe())
            .arg("-c")
            .arg(sql)
            .arg(&self.path)
            .output()
            .map_err(|e| format!("无法执行 duckdb：{e}"))?;
        if !out.status.success() {
            return Err(format!(
                "SQL 写失败：{}",
                String::from_utf8_lossy(&out.stderr).trim()
            ));
        }
        Ok(())
    }

    fn scalar(&self, sql: &str) -> Result<Option<Value>, String> {
        let rows = self.query(sql)?;
        Ok(rows
            .first()
            .and_then(|r| r.as_object())
            .and_then(|m| m.values().next())
            .cloned())
    }
}

fn v_str(v: Option<&Value>) -> String {
    match v {
        Some(Value::String(s)) => s.clone(),
        Some(Value::Null) | None => String::new(),
        Some(other) => other.to_string(),
    }
}

fn v_i64(v: Option<&Value>) -> i64 {
    match v {
        Some(Value::Number(n)) => n.as_i64().unwrap_or(0),
        Some(Value::String(s)) => s.parse().unwrap_or(0),
        _ => 0,
    }
}

// ── SSRF 防线（独立实现）────────────────────────────────────────────────

#[derive(Debug)]
struct SsrfBlocked(String);

impl std::fmt::Display for SsrfBlocked {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}", self.0)
    }
}

struct Target {
    host: String,
    port: u16,
}

fn parse_target(url: &str) -> std::result::Result<Target, SsrfBlocked> {
    let (rest, scheme) = match url.split_once("://") {
        Some((s, r)) => (r, s.to_lowercase()),
        None => return Err(SsrfBlocked("malformed_url:no scheme".into())),
    };
    if scheme != "http" && scheme != "https" {
        return Err(SsrfBlocked("scheme_not_allowed".into()));
    }
    let authority_end = rest.find(['/', '?', '#']).unwrap_or(rest.len());
    let authority = rest.get(..authority_end).unwrap_or("");
    let (userinfo, hostport) = match authority.rsplit_once('@') {
        Some((u, h)) => (Some(u), h),
        None => (None, authority),
    };
    if let Some(ui) = userinfo
        && !ui.is_empty()
    {
        return Err(SsrfBlocked("credentials_in_url".into()));
    }
    let (host, port_str) = if hostport.starts_with('[') {
        match hostport.find(']') {
            Some(end) => {
                let host = &hostport.get(1..end).unwrap_or("");
                let after = &hostport.get((end).saturating_add(1)..).unwrap_or("");
                let port = after.strip_prefix(':').map(ToString::to_string);
                (host.to_string(), port)
            }
            None => return Err(SsrfBlocked("malformed_url:Invalid IPv6 URL".into())),
        }
    } else {
        match hostport.rsplit_once(':') {
            Some((h, p)) => (h.to_string(), Some(p.to_string())),
            None => (hostport.to_string(), None),
        }
    };
    if host.is_empty() {
        return Err(SsrfBlocked("empty_host".into()));
    }
    let port: u16 = match port_str.as_deref() {
        None | Some("") => {
            if scheme == "https" {
                443
            } else {
                80
            }
        }
        Some(p) => match p.parse::<u16>() {
            Ok(v) => v,
            Err(_) => return Err(SsrfBlocked("invalid_port".into())),
        },
    };
    Ok(Target { host, port })
}

/// IPv4 是否全局地址（IANA 特殊用途段之外）。
fn is_global_v4(a: Ipv4Addr) -> bool {
    let o = a.octets();
    let in_net = |net: [u8; 4], prefix: u32| -> bool {
        let ip = u32::from(a);
        let n = u32::from(Ipv4Addr::from(net));
        let mask = if prefix == 0 {
            0
        } else {
            u32::MAX << (32usize.saturating_sub(usize::try_from(prefix).unwrap_or(usize::MAX)))
        };
        ip & mask == n & mask
    };
    !(in_net([0, 0, 0, 0], 8)
        || in_net([10, 0, 0, 0], 8)
        || in_net([100, 64, 0, 0], 10)
        || in_net([127, 0, 0, 0], 8)
        || in_net([169, 254, 0, 0], 16)
        || in_net([172, 16, 0, 0], 12)
        || in_net([192, 0, 0, 0], 24)
        || in_net([192, 0, 2, 0], 24)
        || in_net([192, 168, 0, 0], 16)
        || in_net([198, 18, 0, 0], 15)
        || in_net([198, 51, 100, 0], 24)
        || in_net([203, 0, 113, 0], 24)
        || in_net([224, 0, 0, 0], 4)
        || o[0] >= 240)
}

/// IPv6 是否全局地址（对齐 ipaddress 的 _`private_networks` 口径）。
fn is_global_v6(a: Ipv6Addr) -> bool {
    let seg = a.segments();
    let in_prefix = |net: [u16; 8], prefix: u32| -> bool {
        let ip = u128::from(a);
        let n = u128::from(Ipv6Addr::from(net));
        let mask = if prefix == 0 {
            0
        } else {
            u128::MAX << (128usize.saturating_sub(usize::try_from(prefix).unwrap_or(usize::MAX)))
        };
        ip & mask == n & mask
    };
    if a.is_loopback() || a.is_unspecified() || a.is_multicast() {
        return false;
    }
    if in_prefix([0x100, 0, 0, 0, 0, 0, 0, 0], 64) // 100::/64 黑洞
        || in_prefix([0xfc00, 0, 0, 0, 0, 0, 0, 0], 7) // ULA
        || in_prefix([0xfe80, 0, 0, 0, 0, 0, 0, 0], 10) // 链路本地
        || in_prefix([0x2001, 0xdb8, 0, 0, 0, 0, 0, 0], 32) // 文档
        || in_prefix([0x2001, 0x10, 0, 0, 0, 0, 0, 0], 28)
        || in_prefix([0x2001, 0, 0, 0, 0, 0, 0, 0], 23) // 含 2001::/32 等
        || (seg[0] == 0 && seg[1] == 0 && seg[2] == 0 && seg[3] == 0 && seg[4] == 0xffff)
    // ::ffff:0:0/96
    {
        return false;
    }
    true
}

fn is_global(ip: IpAddr) -> bool {
    match ip {
        IpAddr::V4(a) => is_global_v4(a),
        IpAddr::V6(a) => is_global_v6(a),
    }
}

fn embedded_ipv4(a: Ipv6Addr) -> Option<Ipv4Addr> {
    let seg = a.segments();
    let val = u128::from(a);
    // 64:ff9b::/96 与 64:ff9b:1::/48 取低 32 位；2002::/16 取第 2、3 段。
    let nat64_known = seg[0] == 0x64 && seg[1] == 0xff9b && seg[2..6].iter().all(|x| *x == 0);
    let nat64_local = seg[0] == 0x64 && seg[1] == 0xff9b && seg[2] == 1;
    if nat64_known || nat64_local {
        return Some(Ipv4Addr::from(
            u32::try_from(val & 0xFFFF_FFFF).unwrap_or_default(),
        ));
    }
    if seg[0] == 0x2002 {
        let v4 = (u32::from(seg[1]) << 16) | u32::from(seg[2]);
        return Some(Ipv4Addr::from(v4));
    }
    None
}

fn parse_ip_literal(host: &str) -> Option<IpAddr> {
    host.parse::<IpAddr>().ok().or_else(|| {
        // 去除 IPv6 zone id
        host.split('%')
            .next()
            .and_then(|h| h.parse::<IpAddr>().ok())
    })
}

fn resolve_global(
    host: &str,
    port: u16,
    timeout: f64,
) -> std::result::Result<Vec<String>, SsrfBlocked> {
    // 字面量地址直接判，不经 DNS。
    if let Some(ip) = parse_ip_literal(host) {
        if !is_global(ip) {
            return Err(SsrfBlocked(format!("non_global_address:{ip}")));
        }
        if let IpAddr::V6(v6) = ip
            && let Some(emb) = embedded_ipv4(v6)
            && !is_global_v4(emb)
        {
            return Err(SsrfBlocked(format!("non_global_embedded:{emb}")));
        }
        return Ok(vec![ip.to_string()]);
    }
    let (tx, rxch) = std::sync::mpsc::channel();
    let host_owned = host.to_string();
    std::thread::spawn(move || {
        let res = (host_owned.as_str(), port)
            .to_socket_addrs()
            .map(Iterator::collect::<Vec<SocketAddr>>)
            .map_err(|e| e.to_string());
        let _ = tx.send(res);
    });
    let infos = match rxch.recv_timeout(Duration::from_secs_f64(timeout)) {
        Ok(Ok(v)) => v,
        Ok(Err(e)) => return Err(SsrfBlocked(format!("dns_error:{e}"))),
        Err(_) => return Err(SsrfBlocked("dns_timeout".into())),
    };
    let mut addresses: Vec<String> = Vec::new();
    for info in infos {
        let ip = info.ip();
        if !is_global(ip) {
            return Err(SsrfBlocked(format!("non_global_address:{ip}")));
        }
        if let IpAddr::V6(v6) = ip
            && let Some(emb) = embedded_ipv4(v6)
            && !is_global_v4(emb)
        {
            return Err(SsrfBlocked(format!("non_global_embedded:{emb}")));
        }
        if !addresses.contains(&ip.to_string()) {
            addresses.push(ip.to_string());
        }
    }
    if addresses.is_empty() {
        return Err(SsrfBlocked("dns_no_address".into()));
    }
    Ok(addresses)
}

fn ssrf_rejection(url: &str, timeout: f64) -> Option<String> {
    match parse_target(url) {
        Ok(t) => match resolve_global(&t.host, t.port, timeout) {
            Ok(_) => None,
            Err(e) => Some(e.0),
        },
        Err(e) => Some(e.0),
    }
}

// ── HTTPS 抓取：curl 子进程＋IP 钉定（零新 Rust 依赖，ADR 批准）──────────

fn http_unescape(s: &str) -> String {
    let mut out = String::new();
    let mut it = s.chars().peekable();
    while let Some(c) = it.next() {
        if c != '&' {
            out.push(c);
            continue;
        }
        let mut ent = String::new();
        while let Some(&n) = it.peek() {
            if n == ';' {
                it.next();
                break;
            }
            if ent.len() > 10 || n.is_whitespace() {
                break;
            }
            ent.push(n);
            it.next();
        }
        let rep = match ent.as_str() {
            "amp" => Some("&".to_string()),
            "lt" => Some("<".to_string()),
            "gt" => Some(">".to_string()),
            "quot" => Some("\"".to_string()),
            "apos" => Some("'".to_string()),
            "nbsp" => Some("\u{a0}".to_string()),
            e if e.starts_with("#x") || e.starts_with("#X") => {
                u32::from_str_radix(&e.get(2..).unwrap_or(""), 16)
                    .ok()
                    .and_then(char::from_u32)
                    .map(|c| c.to_string())
            }
            e if e.starts_with('#') => e
                .get(1..)
                .unwrap_or("")
                .parse::<u32>()
                .ok()
                .and_then(char::from_u32)
                .map(|c| c.to_string()),
            _ => None,
        };
        if let Some(r) = rep {
            out.push_str(&r)
        } else {
            out.push('&');
            out.push_str(&ent);
        }
    }
    out
}

fn percent_decode(s: &str) -> String {
    let b = s.as_bytes();
    let mut out: Vec<u8> = Vec::new();
    let mut i = 0;
    while i < b.len() {
        if b.get(i).copied().unwrap_or_default() == b'%' && (i).saturating_add(2) < b.len() {
            let h = u8::from_str_radix(
                &s.get((i).saturating_add(1)..(i).saturating_add(3))
                    .unwrap_or(""),
                16,
            );
            if let Ok(v) = h {
                out.push(v);
                i = (i).saturating_add(3);
                continue;
            }
        }
        out.push(b.get(i).copied().unwrap_or_default());
        i = (i).saturating_add(1);
    }
    String::from_utf8_lossy(&out).to_string()
}

fn percent_encode(s: &str) -> String {
    let mut out = String::new();
    for b in s.bytes() {
        if b.is_ascii_alphanumeric() || b"-._~".contains(&b) {
            out.push(char::from(b));
        } else {
            out.push_str(&format!("%{b:02X}"));
        }
    }
    out
}

fn urljoin(base: &str, loc: &str) -> String {
    if loc.starts_with("http://") || loc.starts_with("https://") {
        return loc.to_string();
    }
    let scheme = base.split_once("://").map_or("https", |x| x.0);
    if let Some(rest) = loc.strip_prefix("//") {
        return format!("{scheme}://{rest}");
    }
    let after_scheme = base.split_once("://").map_or("", |x| x.1);
    let authority = after_scheme.split('/').next().unwrap_or("");
    if loc.starts_with('/') {
        return format!("{scheme}://{authority}{loc}");
    }
    let path = base
        .split_once("://")
        .map_or("", |x| x.1)
        .split_once('/')
        .map_or("", |x| x.1);
    let dir = match path.rfind('/') {
        Some(i) => &path.get(..=i).unwrap_or(""),
        None => "",
    };
    format!("{scheme}://{authority}/{dir}{loc}")
}

fn read_headers(path: &Path) -> (Option<u16>, Option<String>) {
    let text = fs::read_to_string(path).unwrap_or_default();
    let mut status: Option<u16> = None;
    let mut location: Option<String> = None;
    for line in text.lines() {
        if let Some(rest) = line.strip_prefix("HTTP/") {
            status = rest
                .split_whitespace()
                .nth(1)
                .and_then(|x| x.parse::<u16>().ok());
        } else if let Some((k, v)) = line.split_once(':')
            && k.eq_ignore_ascii_case("location")
        {
            location = Some(v.trim().to_string());
        }
    }
    (status, location)
}

/// GET 一个不可信 URL，全程在线校验；返回 (正文, 最终 URL)。
fn http_get_checked(
    url: &str,
    headers: &[(&str, &str)],
    timeout: u64,
    throttle: Option<&dyn Fn(&str)>,
    max_redirects: usize,
) -> Result<(Vec<u8>, String), String> {
    let mut current = url.to_string();
    for _hop in 0..=max_redirects {
        let target = parse_target(&current).map_err(|e| e.0)?;
        let addresses = resolve_global(
            &target.host,
            target.port,
            (f64::from(u32::try_from(timeout).unwrap_or(u32::MAX))).min(DNS_TIMEOUT),
        )
        .map_err(|e| e.0)?;
        let mut next_url: Option<String> = None;
        let mut last_error: Option<String> = None;
        for address in &addresses {
            if let Some(th) = throttle {
                th(&target.host);
            }
            let stamp = format!(
                "{}_{}",
                std::process::id(),
                chrono::Local::now().timestamp_nanos_opt().unwrap_or(0)
            );
            let hdr = std::env::temp_dir().join(format!(".tuhs_hdr_{stamp}"));
            let body = std::env::temp_dir().join(format!(".tuhs_body_{stamp}"));
            // O_EXCL 原子占位：curl 只会写入我们刚创建的普通文件，不跟随预置符号链接。
            let prep = (|| -> std::io::Result<()> {
                fs::OpenOptions::new()
                    .write(true)
                    .create_new(true)
                    .open(&hdr)?;
                fs::OpenOptions::new()
                    .write(true)
                    .create_new(true)
                    .open(&body)?;
                Ok(())
            })();
            if let Err(e) = prep {
                let _ = fs::remove_file(&hdr);
                let _ = fs::remove_file(&body);
                last_error = Some(format!("临时文件创建失败：{e}"));
                continue;
            }
            let mut cmd = Command::new("curl");
            cmd.arg("-s")
                .arg("-S")
                .arg("--noproxy")
                .arg("*")
                .arg("--proto")
                .arg("=http,https")
                .arg("--max-redirs")
                .arg("0")
                .arg("--max-time")
                .arg(timeout.to_string())
                .arg("-D")
                .arg(&hdr)
                .arg("-o")
                .arg(&body)
                .arg("--resolve")
                .arg(format!("{}:{}:{}", target.host, target.port, address));
            for (k, v) in headers {
                cmd.arg("-H").arg(format!("{k}: {v}"));
            }
            cmd.arg(&current);
            let out = cmd.output();
            let res = match out {
                Ok(o) => o,
                Err(e) => {
                    last_error = Some(format!("curl 不可用：{e}"));
                    continue;
                }
            };
            let (status, location) = read_headers(&hdr);
            let body_data = fs::read(&body).unwrap_or_default();
            let _ = fs::remove_file(&hdr);
            let _ = fs::remove_file(&body);
            if !res.status.success() {
                last_error = Some(String::from_utf8_lossy(&res.stderr).trim().to_string());
                continue;
            }
            match status {
                Some(code) if (301..=308).contains(&code) => {
                    let loc = location.unwrap_or_default();
                    if loc.is_empty() {
                        return Err(format!("http_{code}_no_location"));
                    }
                    next_url = Some(urljoin(&current, &loc));
                    break;
                }
                _ => return Ok((body_data, current.clone())),
            }
        }
        if let Some(n) = next_url {
            current = n
        } else {
            if let Some(e) = last_error {
                return Err(e);
            }
            return Err("no_address_succeeded".into());
        }
    }
    Err("too_many_redirects".into())
}

struct IndexClient {
    timeout: u64,
    min_interval: f64,
    retries: usize,
    last_call: Instant,
    requests: usize,
}

impl IndexClient {
    fn new(timeout: u64) -> Self {
        IndexClient {
            timeout,
            min_interval: 1.5,
            retries: 3,
            last_call: Instant::now().checked_sub(Duration::from_secs(10)).unwrap(),
            requests: 0,
        }
    }

    fn get_text(&mut self, url: &str) -> Result<String, String> {
        let mut last_error: Option<String> = None;
        for attempt in 0..self.retries {
            let wait = self.min_interval - self.last_call.elapsed().as_secs_f64();
            if wait > 0.0 {
                std::thread::sleep(Duration::from_secs_f64(wait));
            }
            self.last_call = Instant::now();
            let res = http_get_checked(
                url,
                &[("User-Agent", INDEX_USER_AGENT)],
                self.timeout,
                None,
                MAX_REDIRECTS,
            );
            match res {
                Ok((body, _final_url)) => {
                    self.requests = (self.requests).saturating_add(1);
                    return Ok(String::from_utf8_lossy(&body).to_string());
                }
                Err(e) => {
                    if e.starts_with("dns_") {
                        last_error = Some(format!("SSRF 拦截（{e}）"));
                    } else if e.contains("non_global")
                        || e.starts_with("scheme_")
                        || e.starts_with("credentials")
                        || e.starts_with("malformed")
                        || e.starts_with("invalid_port")
                        || e.starts_with("empty_host")
                    {
                        return Err(format!("SSRF 拦截（{e}）：{url}"));
                    } else {
                        last_error = Some(e);
                    }
                }
            }
            if (attempt).saturating_add(1) < self.retries {
                std::thread::sleep(Duration::from_secs(1 << (attempt.saturating_add(1))));
            }
        }
        Err(format!(
            "索引请求失败（{} 次）：{}：{}",
            self.retries,
            url,
            last_error.unwrap_or_default()
        ))
    }
}

fn parse_index_document(text: &str) -> (BTreeSet<String>, BTreeSet<String>, BTreeSet<i64>) {
    let decoded = http_unescape(text);
    let mut page_ids: BTreeSet<String> = BTreeSet::new();
    for cap in rx(r#"doku\.php\?id=([^"'<>\s&]+)"#).captures_iter(&decoded) {
        let value = percent_decode(&cap[1]).trim().to_string();
        if !value.is_empty() {
            page_ids.insert(value);
        }
    }
    let mut subs: BTreeSet<String> = BTreeSet::new();
    for cap in rx(r#"idx=([^"'<>\s&]+)"#).captures_iter(&decoded) {
        let value = percent_decode(&cap[1]).trim().to_string();
        if !value.is_empty() && value.contains(':') {
            subs.insert(value);
        }
    }
    let offsets: BTreeSet<i64> = rx(r"[?&]s=(\d+)")
        .captures_iter(&decoded)
        .filter_map(|c| c[1].parse().ok())
        .collect();
    (page_ids, subs, offsets)
}

struct Derived {
    pages: BTreeSet<String>,
    baseline: usize,
    page_set_sha256: String,
    namespace_counts: BTreeMap<String, i64>,
    errors: Vec<String>,
    http_requests: usize,
}

fn counts_of(pages: &BTreeSet<String>, namespaces: &[String]) -> BTreeMap<String, i64> {
    let mut c: BTreeMap<String, i64> = BTreeMap::new();
    for k in pages {
        *c.entry(namespace_of(k, namespaces)).or_insert(0) =
            (*c.entry(namespace_of(k, namespaces)).or_insert(0)).saturating_add(1);
    }
    c
}

fn derive_scope_online(timeout: u64) -> Derived {
    let mut client = IndexClient::new(timeout);
    let mut queue: Vec<String> = NAMESPACES.iter().map(ToString::to_string).collect();
    let mut visited_ns: Vec<String> = Vec::new();
    let mut pages: BTreeSet<String> = BTreeSet::new();
    let mut errors: Vec<String> = Vec::new();
    while let Some(ns) = queue.first().cloned() {
        queue.remove(0);
        if visited_ns.contains(&ns) {
            continue;
        }
        visited_ns.push(ns.clone());
        let mut todo_offsets: Vec<Option<i64>> = vec![None];
        let mut fetched_offsets: BTreeSet<i64> = BTreeSet::new();
        while let Some(offset) = todo_offsets.first().copied() {
            todo_offsets.remove(0);
            if let Some(off) = offset {
                if fetched_offsets.contains(&off) {
                    continue;
                }
                fetched_offsets.insert(off);
            }
            let mut url = format!("{DOKU}?do=index&idx={}", percent_encode(&ns));
            if let Some(off) = offset {
                url.push_str(&format!("&s={off}"));
            }
            let text = match client.get_text(&url) {
                Ok(t) => t,
                Err(exc) => {
                    errors.push(format!(
                        "{}{}: {}",
                        ns,
                        offset.map_or_default(|o| format!("@{o}")),
                        exc
                    ));
                    todo_offsets.clear();
                    break;
                }
            };
            let (found_pages, found_subs, found_offsets) = parse_index_document(&text);
            pages.extend(found_pages);
            let mut subs_sorted: Vec<String> = found_subs.iter().cloned().collect();
            subs_sorted.sort();
            for sub in subs_sorted {
                let head = sub.split(':').next().unwrap_or("");
                if NAMESPACES.contains(&head) && !visited_ns.contains(&sub) && !queue.contains(&sub)
                {
                    queue.push(sub);
                }
            }
            let mut offs_sorted: Vec<i64> = found_offsets.iter().copied().collect();
            offs_sorted.sort_unstable();
            for value in offs_sorted {
                if !fetched_offsets.contains(&value) && !todo_offsets.contains(&Some(value)) {
                    todo_offsets.push(Some(value));
                }
            }
        }
    }
    for p in TOP_PAGES {
        pages.insert(p.to_string());
    }
    let mut known_ns: Vec<String> = visited_ns.clone();
    for ns in NAMESPACES {
        if !known_ns.contains(&ns.to_string()) {
            known_ns.push(ns.to_string());
        }
    }
    known_ns.sort();
    let namespace_counts = counts_of(&pages, &known_ns);
    let baseline = pages.len();
    Derived {
        page_set_sha256: sha256_page_set(&pages),
        baseline,
        pages,
        namespace_counts,
        errors,
        http_requests: client.requests,
    }
}

fn scope_from_page_set(page_ids: &BTreeSet<String>) -> Derived {
    let namespaces: Vec<String> = NAMESPACES.iter().map(ToString::to_string).collect();
    let pages = page_ids.clone();
    Derived {
        baseline: pages.len(),
        page_set_sha256: sha256_page_set(&pages),
        namespace_counts: counts_of(&pages, &namespaces),
        pages,
        errors: Vec::new(),
        http_requests: 0,
    }
}

// ── 判据实现（V1–V5、V10、V12）─────────────────────────────────────────

fn v_disp(v: Option<&Value>) -> String {
    match v {
        None | Some(Value::Null) => "None".to_string(),
        Some(Value::String(s)) => s.clone(),
        Some(Value::Bool(b)) => (if *b { "True" } else { "False" }).to_string(),
        Some(Value::Number(n)) => n.to_string(),
        Some(other) => other.to_string(),
    }
}

fn counts_json(v: Option<&Value>) -> BTreeMap<String, i64> {
    let mut out = BTreeMap::new();
    if let Some(Value::Object(m)) = v {
        for (k, val) in m {
            out.insert(k.clone(), v_i64(Some(val)));
        }
    }
    out
}

fn check_v1(db: &Db, derived: Option<&Derived>, derive_error: Option<&str>) -> CheckResult {
    let cid = "SQL-V1";
    let name = "页面清单守恒（独立复算）";
    let rows = match db.query(
        "SELECT run_id, scope_json, page_baseline FROM crawl_runs ORDER BY started_at DESC NULLS LAST, run_id DESC LIMIT 1",
    ) {
        Ok(r) => r,
        Err(e) => {
            return fail(cid, name, "crawl_runs 至少 1 条批次基线", "crawl_runs 0 行", &format!("库内无抓取批次基线，无法核对页面清单（{e}）"))
        }
    };
    let Some(row) = rows.first() else {
        return fail(
            cid,
            name,
            "crawl_runs 至少 1 条批次基线",
            "crawl_runs 0 行",
            "库内无抓取批次基线，无法核对页面清单",
        );
    };
    let run_id = v_str(row.get("run_id"));
    let scope_json = v_str(row.get("scope_json"));
    let run_baseline = row.get("page_baseline").cloned();
    let scope: Value = if scope_json.is_empty() {
        Value::Object(Default::default())
    } else {
        match serde_json::from_str(&scope_json) {
            Ok(v) => v,
            Err(exc) => {
                return fail(
                    cid,
                    name,
                    "scope_json 可解析",
                    "解析失败",
                    &format!("run_id={run_id} scope_json 解析失败：{exc}"),
                );
            }
        }
    };
    let baseline = scope.get("baseline").cloned();
    let baseline_sha = scope.get("page_set_sha256").cloned();
    let baseline_counts = counts_json(scope.get("namespace_counts"));
    let page_rows = db
        .query("SELECT page_key, namespace FROM pages WHERE source_kind = 'wiki' AND status = 'active' ORDER BY page_key")
        .unwrap_or_default();
    if page_rows.is_empty() {
        return fail(
            cid,
            name,
            "至少 1 个 wiki active 页",
            "0 页",
            &format!("判据为空：pages 无 wiki active 行（run_id={run_id}）"),
        );
    }
    let page_keys: Vec<String> = page_rows.iter().map(|r| v_str(r.get("page_key"))).collect();
    let page_set: BTreeSet<String> = page_keys.iter().cloned().collect();
    let actual_sha = sha256_page_set(&page_set);
    let mut actual_counts: BTreeMap<String, i64> = BTreeMap::new();
    for r in &page_rows {
        *actual_counts.entry(v_str(r.get("namespace"))).or_insert(0) =
            (*actual_counts.entry(v_str(r.get("namespace"))).or_insert(0)).saturating_add(1);
    }
    let mut problems: Vec<String> = Vec::new();
    if baseline.as_ref().map_or(-1, |b| v_i64(Some(b)))
        != i64::try_from(page_keys.len()).unwrap_or_default()
    {
        problems.push(format!(
            "基线页数 {} != 实测 {}",
            v_disp(baseline.as_ref()),
            page_keys.len()
        ));
    }
    if let Some(rb) = &run_baseline
        && !rb.is_null()
        && v_i64(Some(rb)) != v_i64(baseline.as_ref())
    {
        problems.push(format!(
            "crawl_runs.page_baseline {} != scope.baseline {}",
            v_disp(Some(rb)),
            v_disp(baseline.as_ref())
        ));
    }
    let bsha = v_str(baseline_sha.as_ref());
    if bsha != actual_sha {
        problems.push(format!(
            "集合 SHA-256 不一致：基线 {}… / 实测 {}…",
            bsha.chars().take(16).collect::<String>(),
            actual_sha.chars().take(16).collect::<String>()
        ));
    }
    if baseline_counts != actual_counts {
        let mut diff: Vec<String> = Vec::new();
        let keys: BTreeSet<String> = baseline_counts
            .keys()
            .chain(actual_counts.keys())
            .cloned()
            .collect();
        for ns in keys {
            let want = baseline_counts.get(&ns).copied().unwrap_or(0);
            let got = actual_counts.get(&ns).copied().unwrap_or(0);
            if want != got {
                diff.push(format!("{ns}: 基线 {want} / 实测 {got}"));
            }
        }
        problems.push(format!("逐命名空间计数不一致：{}", fmt_items(&diff, 20)));
    }
    let mut info_lines: Vec<String> = Vec::new();
    if let Some(err) = derive_error {
        problems.push(format!("重新派生失败：{err}"));
    } else if let Some(d) = derived {
        let missing: Vec<String> = d.pages.difference(&page_set).cloned().collect();
        let extra: Vec<String> = page_set.difference(&d.pages).cloned().collect();
        if !d.errors.is_empty() {
            problems.push(format!(
                "派生过程存在索引错误：{}",
                fmt_items(&d.errors, 10)
            ));
        }
        if Some(i64::try_from(d.baseline).unwrap_or_default())
            != baseline.as_ref().map(|b| v_i64(Some(b)))
        {
            problems.push(format!(
                "派生页数 {} != 基线 {}",
                d.baseline,
                v_disp(baseline.as_ref())
            ));
        }
        if d.page_set_sha256 != bsha {
            problems.push("派生集合 SHA-256 与基线不一致".into());
        }
        if d.namespace_counts != baseline_counts {
            problems.push("派生逐命名空间计数与基线不一致".into());
        }
        if !missing.is_empty() {
            problems.push(format!(
                "派生有而 pages 缺失（漏抓）：{}",
                fmt_items(&missing, 20)
            ));
        }
        if !extra.is_empty() {
            problems.push(format!(
                "pages 有而派生无（多余）：{}",
                fmt_items(&extra, 20)
            ));
        }
        info_lines.push(format!("重新派生完成，请求 {} 次", d.http_requests));
    } else {
        info_lines.push("未重派生（--offline）：仅比对 crawl_runs 基线与 pages 集合".into());
    }
    let expected = format!(
        "基线 {} 页，集合 SHA-256 {}…，逐命名空间计数与 pages 一致",
        v_disp(baseline.as_ref()),
        bsha.chars().take(16).collect::<String>()
    );
    let actual = format!(
        "{} 页，SHA-256 {}…，命名空间 {} 个",
        page_keys.len(),
        actual_sha.chars().take(16).collect::<String>(),
        actual_counts.len()
    );
    let mut detail_lines = vec![format!("run_id={run_id}")];
    detail_lines.extend(info_lines);
    detail_lines.extend(problems.clone());
    CheckResult::new(
        cid,
        name,
        &expected,
        &actual,
        Some(problems.is_empty()),
        detail_lines.join("\n"),
    )
}

fn check_v2(db: &Db, root: &Path) -> CheckResult {
    let cid = "SQL-V2";
    let name = "双形态落盘与 Markdown 哈希（独立复算）";
    let rows = db
        .query("SELECT page_key, wikitext_path, md_path, sha256_markdown FROM pages WHERE source_kind = 'wiki' AND status = 'active' ORDER BY page_key")
        .unwrap_or_default();
    if rows.is_empty() {
        return fail(
            cid,
            name,
            "至少 1 个 wiki active 页",
            "0 页",
            "判据为空：pages 无 wiki active 行",
        );
    }
    let mut missing_path: Vec<String> = Vec::new();
    let mut missing_wt: Vec<String> = Vec::new();
    let mut empty_wt: Vec<String> = Vec::new();
    let mut missing_md: Vec<String> = Vec::new();
    let mut bad_hash: Vec<String> = Vec::new();
    let mut checked = 0usize;
    for r in &rows {
        let key = v_str(r.get("page_key"));
        let wt_rel = v_str(r.get("wikitext_path"));
        let md_rel = v_str(r.get("md_path"));
        let recorded = v_str(r.get("sha256_markdown"));
        if wt_rel.is_empty() || md_rel.is_empty() {
            missing_path.push(key);
            continue;
        }
        let wt = root.join(&wt_rel);
        let md = root.join(&md_rel);
        if !wt.exists() {
            missing_wt.push(format!("{key}（{wt_rel}）"));
        } else if fs::metadata(&wt).map_or(1, |m| m.len()) == 0 {
            empty_wt.push(format!("{key}（{wt_rel}）"));
        }
        if !md.exists() {
            missing_md.push(format!("{key}（{md_rel}）"));
            continue;
        }
        let digest = sha256_file(&md).unwrap_or_default();
        checked = (checked).saturating_add(1);
        if recorded.is_empty() {
            bad_hash.push(format!(
                "{key}：sha256_markdown 为空，实测 {}…",
                digest.chars().take(12).collect::<String>()
            ));
        } else if digest != recorded {
            bad_hash.push(format!(
                "{key}：记录 {}… / 实测 {}…",
                recorded.chars().take(12).collect::<String>(),
                digest.chars().take(12).collect::<String>()
            ));
        }
    }
    let mut problems: Vec<String> = Vec::new();
    if !missing_path.is_empty() {
        problems.push(format!("路径字段缺失：{}", fmt_items(&missing_path, 20)));
    }
    if !missing_wt.is_empty() {
        problems.push(format!(".wikitext 缺失：{}", fmt_items(&missing_wt, 20)));
    }
    if !empty_wt.is_empty() {
        problems.push(format!(".wikitext 为空：{}", fmt_items(&empty_wt, 20)));
    }
    if !missing_md.is_empty() {
        problems.push(format!(".md 缺失：{}", fmt_items(&missing_md, 20)));
    }
    if !bad_hash.is_empty() {
        problems.push(format!("Markdown 哈希不符：{}", fmt_items(&bad_hash, 20)));
    }
    let expected = format!(
        "{} 页 .wikitext／.md 齐备、.wikitext 非空、md 哈希一致",
        rows.len()
    );
    let actual = format!(
        "核验 {} 页（实算哈希 {checked}），缺 wt {}、空 wt {}、缺 md {}、哈希不符 {}",
        rows.len(),
        missing_wt.len(),
        empty_wt.len(),
        missing_md.len(),
        bad_hash.len()
    );
    CheckResult::new(
        cid,
        name,
        &expected,
        &actual,
        Some(problems.is_empty()),
        detail_or(&problems, "全部一致"),
    )
}

/// 匹配 HTML 标签（对应 Python 的 `HTML_TAG_RE，但无` lookahead：
/// 先匹配标签名，再手工检查其后的字符属 [\s/>]）。
fn html_tags(text: &str) -> Vec<String> {
    let re = rx(
        r"(?i)</?(?:html|head|body|script|style|div|span|table|thead|tbody|tfoot|tr|td|th|ul|ol|li|p|a|img|h[1-6]|nav|header|footer|aside|form|input|button|textarea|select|iframe|frame|frameset|meta|link|section|article|main|pre|code|blockquote|dl|dt|dd|figure|figcaption|svg|noscript|template)([^<>\n]{0,300})>",
    );
    re.captures_iter(text)
        .filter(|c| {
            let rest = &c[1];
            match rest.chars().next() {
                None => true,
                Some(ch) => ch.is_whitespace() || ch == '/' || ch == '>',
            }
        })
        .map(|c| c[0].to_string())
        .collect()
}

fn check_v3(db: &Db) -> CheckResult {
    let cid = "SQL-V3";
    let name = "Markdown 覆盖与 HTML 残留（独立复算）";
    let total = db
        .scalar("SELECT COUNT(*) FROM pages")
        .ok()
        .flatten()
        .map_or(0, |v| v_i64(Some(&v)));
    if total == 0 {
        return fail(cid, name, "至少 1 页", "0 页", "判据为空：pages 无行");
    }
    let col = |sql: &str, key: &str| -> Vec<String> {
        db.query(sql)
            .unwrap_or_default()
            .iter()
            .map(|r| v_str(r.get(key)))
            .collect()
    };
    let no_fulltext = col(
        "SELECT p.page_key FROM pages p LEFT JOIN fulltext f ON p.page_key = f.page_key WHERE f.page_key IS NULL ORDER BY p.page_key",
        "page_key",
    );
    let multi: Vec<String> = db
        .query("SELECT page_key, COUNT(*) FROM fulltext GROUP BY page_key HAVING COUNT(*) > 1 ORDER BY page_key")
        .unwrap_or_default()
        .iter()
        .map(|r| format!("{}={}", v_str(r.get("page_key")), v_i64(r.get("count_star()"))))
        .collect();
    let count_mismatch: Vec<String> = db
        .query("SELECT page_key, char_count, length(content) FROM fulltext WHERE char_count IS DISTINCT FROM length(content) ORDER BY page_key")
        .unwrap_or_default()
        .iter()
        .map(|r| format!("{}：char_count {} / length {}", v_str(r.get("page_key")), v_i64(r.get("char_count")), v_i64(r.get("length(content)"))))
        .collect();
    let no_blocks = col(
        "SELECT f.page_key FROM fulltext f LEFT JOIN (SELECT DISTINCT page_key FROM fulltext_blocks) b ON f.page_key = b.page_key WHERE length(f.content) > 0 AND b.page_key IS NULL ORDER BY f.page_key",
        "page_key",
    );
    let mut html_hits: Vec<String> = Vec::new();
    let fence = rx(r"(?s)```[^\n]*\n.*?(?:```|\z)");
    let inline_code = rx(r"`+[^`\n]*?`+");
    for r in db
        .query("SELECT page_key, content, extraction_method FROM fulltext WHERE length(content) > 0 ORDER BY page_key")
        .unwrap_or_default()
    {
        let key = v_str(r.get("page_key"));
        let content = v_str(r.get("content"));
        let method = v_str(r.get("extraction_method"));
        if method == "pdf-text" || method == "pdf-ocr" {
            continue;
        }
        let stripped = fence.replace_all(&content, "").to_string();
        let stripped = inline_code.replace_all(&stripped, "").to_string();
        let mut found: BTreeSet<String> = BTreeSet::new();
        for tag in html_tags(&stripped) {
            found.insert(tag.trim().to_string());
        }
        if !found.is_empty() {
            html_hits.push(format!("{key}：{}", fmt_items(&found.into_iter().collect::<Vec<_>>(), 5)));
        }
    }
    let mut problems: Vec<String> = Vec::new();
    if !no_fulltext.is_empty() {
        problems.push(format!("缺 fulltext：{}", fmt_items(&no_fulltext, 20)));
    }
    if !multi.is_empty() {
        problems.push(format!(
            "fulltext 多行（UNIQUE 失效）：{}",
            fmt_items(&multi, 20)
        ));
    }
    if !count_mismatch.is_empty() {
        problems.push(format!(
            "char_count 与 length(content) 不符：{}",
            fmt_items(&count_mismatch, 20)
        ));
    }
    if !no_blocks.is_empty() {
        problems.push(format!("非空正文无块：{}", fmt_items(&no_blocks, 20)));
    }
    if !html_hits.is_empty() {
        problems.push(format!(
            "HTML 标签残留（剥围栏与行内代码后）：{}",
            fmt_items(&html_hits, 20)
        ));
    }
    let expected =
        "每页恰 1 条 fulltext；char_count == length(content)；非空页至少 1 块；无 HTML 残留";
    let actual = format!(
        "{total} 页：缺 fulltext {}、多行 {}、char_count 不符 {}、无块 {}、HTML 残留 {}",
        no_fulltext.len(),
        multi.len(),
        count_mismatch.len(),
        no_blocks.len(),
        html_hits.len()
    );
    CheckResult::new(
        cid,
        name,
        expected,
        &actual,
        Some(problems.is_empty()),
        detail_or(&problems, "全部一致"),
    )
}

fn check_v4(db: &Db) -> CheckResult {
    let cid = "SQL-V4";
    let name = "外链闭合（独立复算）";
    let total = db
        .scalar("SELECT COUNT(*) FROM pages")
        .ok()
        .flatten()
        .map_or(0, |v| v_i64(Some(&v)));
    if total == 0 {
        return fail(cid, name, "至少 1 页", "0 页", "判据为空：pages 无行");
    }
    let set = |sql: &str, key: &str| -> BTreeSet<String> {
        db.query(sql)
            .unwrap_or_default()
            .iter()
            .map(|r| v_str(r.get(key)))
            .collect()
    };
    let link_urls = set(
        "SELECT DISTINCT target_url FROM links WHERE target_kind = 'external'",
        "target_url",
    );
    let page_urls = set(
        "SELECT DISTINCT canonical_url FROM pages WHERE source_kind = 'external'",
        "canonical_url",
    );
    let excluded = set("SELECT DISTINCT url FROM excluded_items", "url");
    let failed = set(
        "SELECT DISTINCT url FROM crawl_log WHERE url_kind = 'external' AND (error_type IS NOT NULL OR (http_status IS NOT NULL AND http_status >= 400))",
        "url",
    );
    let deferred = set(
        "SELECT DISTINCT canonical_url FROM pages WHERE status = 'needs_ocr_deferred'",
        "canonical_url",
    );
    let mut covered: BTreeSet<String> = page_urls.clone();
    covered.extend(excluded.iter().cloned());
    covered.extend(failed.iter().cloned());
    covered.extend(deferred.iter().cloned());
    let uncovered: Vec<String> = link_urls.difference(&covered).cloned().collect();
    let orphan: Vec<String> = page_urls.difference(&link_urls).cloned().collect();
    let mut problems: Vec<String> = Vec::new();
    if !link_urls.is_empty() && covered.is_empty() {
        problems.push("links 有外链但四类台账全为空（疑似静默丢失）".into());
    }
    if !uncovered.is_empty() {
        problems.push(format!(
            "links 外链未被任何台账覆盖：{}",
            fmt_items(&uncovered, 20)
        ));
    }
    let expected =
        "links 外链 URL ⊆ pages 外链行 ∪ excluded_items ∪ crawl_log 失败 URL ∪ needs_ocr_deferred";
    let actual = format!(
        "links 外链 {} 个；覆盖 {}，未覆盖 {}；pages 外链 {}，无对应链接 {}",
        link_urls.len(),
        (link_urls.len()).saturating_sub(uncovered.len()),
        uncovered.len(),
        page_urls.len(),
        orphan.len()
    );
    let mut detail: Vec<String> = vec![format!(
        "excluded {}／crawl_log 失败 {}／needs_ocr_deferred {}",
        excluded.len(),
        failed.len(),
        deferred.len()
    )];
    detail.extend(problems.clone());
    if !orphan.is_empty() {
        detail.push(format!(
            "pages 外链无对应 links 行（反向披露，不判 FAIL）：{}",
            fmt_items(&orphan, 20)
        ));
    }
    CheckResult::new(
        cid,
        name,
        expected,
        &actual,
        Some(problems.is_empty()),
        detail.join("\n"),
    )
}

fn check_v5(db: &Db) -> CheckResult {
    let cid = "SQL-V5";
    let name = "键与去重（独立复算）";
    let total = db
        .scalar("SELECT COUNT(*) FROM pages")
        .ok()
        .flatten()
        .map_or(0, |v| v_i64(Some(&v)));
    if total == 0 {
        return fail(cid, name, "至少 1 页", "0 页", "判据为空：pages 无行");
    }
    let rows3 = |sql: &str, ka: &str, kb: &str, kc: &str| -> Vec<String> {
        db.query(sql)
            .unwrap_or_default()
            .iter()
            .map(|r| {
                format!(
                    "{}{}{}×{}",
                    v_str(r.get(ka)),
                    kb,
                    v_str(r.get(kb)),
                    v_i64(r.get(kc))
                )
            })
            .collect()
    };
    let dup_page_key: Vec<String> = db
        .query("SELECT page_key, COUNT(*) FROM pages GROUP BY page_key HAVING COUNT(*) > 1 ORDER BY page_key")
        .unwrap_or_default()
        .iter()
        .map(|r| format!("{}×{}", v_str(r.get("page_key")), v_i64(r.get("count_star()"))))
        .collect();
    let dup_block: Vec<String> = db
        .query("SELECT page_key, block_index, COUNT(*) FROM fulltext_blocks GROUP BY page_key, block_index HAVING COUNT(*) > 1 ORDER BY page_key, block_index")
        .unwrap_or_default()
        .iter()
        .map(|r| format!("{}#{}×{}", v_str(r.get("page_key")), v_i64(r.get("block_index")), v_i64(r.get("count_star()"))))
        .collect();
    let dup_external: Vec<String> = db
        .query("SELECT canonical_url, COUNT(*) FROM pages WHERE source_kind = 'external' GROUP BY canonical_url HAVING COUNT(*) > 1 ORDER BY canonical_url")
        .unwrap_or_default()
        .iter()
        .map(|r| format!("{}×{}", v_str(r.get("canonical_url")), v_i64(r.get("count_star()"))))
        .collect();
    let dup_conversion: Vec<String> = db
        .query("SELECT page_key, converter, COUNT(*) FROM conversions GROUP BY page_key, converter HAVING COUNT(*) > 1 ORDER BY page_key, converter")
        .unwrap_or_default()
        .iter()
        .map(|r| format!("{}/{}×{}", v_str(r.get("page_key")), v_str(r.get("converter")), v_i64(r.get("count_star()"))))
        .collect();
    let _ = rows3;
    let mut problems: Vec<String> = Vec::new();
    if !dup_page_key.is_empty() {
        problems.push(format!("page_key 重复：{}", fmt_items(&dup_page_key, 20)));
    }
    if !dup_block.is_empty() {
        problems.push(format!(
            "(page_key, block_index) 重复：{}",
            fmt_items(&dup_block, 20)
        ));
    }
    if !dup_external.is_empty() {
        problems.push(format!(
            "外链归一 URL 重复：{}",
            fmt_items(&dup_external, 20)
        ));
    }
    if !dup_conversion.is_empty() {
        problems.push(format!(
            "(page_key, converter) 重复：{}",
            fmt_items(&dup_conversion, 20)
        ));
    }
    let expected =
        "page_key／(page_key, block_index)／外链归一 URL／(page_key, converter) 重复均为 0";
    let actual = format!(
        "重复 {}／{}／{}／{}",
        dup_page_key.len(),
        dup_block.len(),
        dup_external.len(),
        dup_conversion.len()
    );
    CheckResult::new(
        cid,
        name,
        expected,
        &actual,
        Some(problems.is_empty()),
        detail_or(&problems, "无重复"),
    )
}

fn walk_files(dir: &Path, out: &mut Vec<PathBuf>) {
    if let Ok(rd) = fs::read_dir(dir) {
        for e in rd.filter_map(std::result::Result::ok) {
            let p = e.path();
            if p.is_dir() {
                walk_files(&p, out);
            } else {
                out.push(p);
            }
        }
    }
}

fn check_v10(root: &Path, db_path: &Path) -> CheckResult {
    let cid = "SQL-V10";
    let name = "二进制禁入（独立扫描）";
    if !root.exists() {
        return fail(
            cid,
            name,
            "语料目录存在",
            &format!("不存在：{}", root.display()),
            "语料目录缺失，无法扫描",
        );
    }
    let db_resolved = fs::canonicalize(db_path).unwrap_or_else(|_| db_path.to_path_buf());
    let mut violations_ext: Vec<String> = Vec::new();
    let mut violations_magic: Vec<String> = Vec::new();
    let mut transient: Vec<String> = Vec::new();
    let mut file_count = 0usize;
    let mut files: Vec<PathBuf> = Vec::new();
    walk_files(root, &mut files);
    files.sort();
    let db_name = db_path.file_name().and_then(|n| n.to_str()).unwrap_or("");
    for path in files {
        if !path.is_file() {
            continue;
        }
        let resolved = fs::canonicalize(&path).unwrap_or_else(|_| path.clone());
        if resolved == db_resolved {
            continue;
        }
        let suffix = path
            .extension()
            .and_then(|s| s.to_str())
            .unwrap_or("")
            .to_lowercase();
        let fname = path.file_name().and_then(|n| n.to_str()).unwrap_or("");
        if TRANSIENT_SUFFIX.contains(&suffix.as_str()) && fname.starts_with(db_name) {
            transient.push(format!("{}（库临时件）", rel_display(root, &path)));
            continue;
        }
        file_count = (file_count).saturating_add(1);
        if !ALLOWED_TEXT_EXT.contains(&suffix.as_str()) {
            violations_ext.push(format!(
                "{}（{}）",
                rel_display(root, &path),
                if suffix.is_empty() {
                    "无扩展名".to_string()
                } else {
                    suffix.clone()
                }
            ));
        }
        let head = fs::read(&path).map(|b| b.get(..b.len().min(8)).unwrap_or(&[]).to_vec());
        match head {
            Err(e) => {
                violations_magic.push(format!("{}（读取失败：{e}）", rel_display(root, &path)));
            }
            Ok(head) => {
                for (magic, kind) in MAGIC_SIGNATURES {
                    if head.starts_with(magic) {
                        violations_magic.push(format!("{}（{kind}）", rel_display(root, &path)));
                        break;
                    }
                }
            }
        }
    }
    let mut problems: Vec<String> = Vec::new();
    if !violations_ext.is_empty() {
        problems.push(format!("扩展名不允许：{}", fmt_items(&violations_ext, 20)));
    }
    if !violations_magic.is_empty() {
        problems.push(format!(
            "文件头魔数命中：{}",
            fmt_items(&violations_magic, 20)
        ));
    }
    let expected = "目录内仅 .md／.wikitext（库文件本身除外）；二进制魔数命中 0";
    let actual = format!(
        "扫描 {file_count} 个文件；扩展名违规 {}，魔数命中 {}",
        violations_ext.len(),
        violations_magic.len()
    );
    let mut detail: Vec<String> = if problems.is_empty() {
        vec!["全部为纯文本".into()]
    } else {
        problems.clone()
    };
    if !transient.is_empty() {
        detail.push(format!(
            "库临时件（不判违规）：{}",
            fmt_items(&transient, 20)
        ));
    }
    CheckResult::new(
        cid,
        name,
        expected,
        &actual,
        Some(problems.is_empty()),
        detail.join("\n"),
    )
}

fn rel_display(root: &Path, p: &Path) -> String {
    p.strip_prefix(root).map_or_else(
        |_| p.to_string_lossy().to_string(),
        |r| r.to_string_lossy().replace('\\', "/"),
    )
}

fn check_v12(db: &Db, root: &Path) -> CheckResult {
    let cid = "SQL-V12";
    let name = "转换台账（独立复算）";
    let total = db
        .scalar("SELECT COUNT(*) FROM pages")
        .ok()
        .flatten()
        .map_or(0, |v| v_i64(Some(&v)));
    if total == 0 {
        return fail(cid, name, "至少 1 页", "0 页", "判据为空：pages 无行");
    }
    // schema_meta 有两种形态：R1-2 统一后的宽表（单行多列）与规范的键值式
    // （folder_db_common_schema.sql: key/value）。宽表优先，列不存在时回退键值式。
    let meta = db
        .query("SELECT converter_version AS value FROM schema_meta WHERE converter_version IS NOT NULL LIMIT 1")
        .or_else(|_| db.query("SELECT value FROM schema_meta WHERE key = 'converter_version'"))
        .unwrap_or_default();
    let expected_version = meta.first().map(|r| v_str(r.get("value")));
    let missing: Vec<String> = db
        .query("SELECT p.page_key FROM pages p LEFT JOIN conversions c ON p.page_key = c.page_key WHERE c.page_key IS NULL ORDER BY p.page_key")
        .unwrap_or_default()
        .iter()
        .map(|r| v_str(r.get("page_key")))
        .collect();
    let version_rows = db
        .query("SELECT converter_version, COUNT(*) FROM conversions GROUP BY converter_version ORDER BY converter_version")
        .unwrap_or_default();
    let mut bad_version: Vec<String> = Vec::new();
    for r in &version_rows {
        let version = v_str(r.get("converter_version"));
        let count = v_i64(r.get("count_star()"));
        match &expected_version {
            None => bad_version.push(format!(
                "{}×{}（schema_meta 缺 converter_version）",
                if version.is_empty() {
                    "NULL".into()
                } else {
                    version.clone()
                },
                count
            )),
            Some(ev) if &version != ev => bad_version.push(format!(
                "{}×{}（期望 {}）",
                if version.is_empty() {
                    "NULL".into()
                } else {
                    version.clone()
                },
                count,
                ev
            )),
            _ => {}
        }
    }
    let mut md_mismatch: Vec<String> = Vec::new();
    for r in db
        .query("SELECT c.page_key, c.md_sha256, p.md_path, p.sha256_markdown FROM conversions c JOIN pages p ON p.page_key = c.page_key WHERE c.md_sha256 IS NOT NULL ORDER BY c.page_key")
        .unwrap_or_default()
    {
        let key = v_str(r.get("page_key"));
        let md_sha = v_str(r.get("md_sha256"));
        let md_path = v_str(r.get("md_path"));
        let page_sha = v_str(r.get("sha256_markdown"));
        if md_path.is_empty() {
            md_mismatch.push(format!("{key}：有 md_sha256 但无 md_path"));
            continue;
        }
        let target = root.join(&md_path);
        if !target.exists() {
            md_mismatch.push(format!("{key}：{md_path} 不存在"));
            continue;
        }
        let digest = sha256_file(&target).unwrap_or_default();
        if digest != md_sha {
            md_mismatch.push(format!(
                "{key}：conversions {}… / 实测 {}…",
                md_sha.chars().take(12).collect::<String>(),
                digest.chars().take(12).collect::<String>()
            ));
        } else if !page_sha.is_empty() && digest != page_sha {
            md_mismatch.push(format!(
                "{key}：pages.sha256_markdown {}… / 实测 {}…",
                page_sha.chars().take(12).collect::<String>(),
                digest.chars().take(12).collect::<String>()
            ));
        }
    }
    let missing_sha: Vec<String> = db
        .query("SELECT c.page_key FROM conversions c JOIN pages p ON p.page_key = c.page_key WHERE c.md_sha256 IS NULL AND p.status = 'active' ORDER BY c.page_key")
        .unwrap_or_default()
        .iter()
        .map(|r| v_str(r.get("page_key")))
        .collect();
    let mut problems: Vec<String> = Vec::new();
    if !missing.is_empty() {
        problems.push(format!("缺 conversions 行：{}", fmt_items(&missing, 20)));
    }
    if !bad_version.is_empty() {
        problems.push(format!(
            "converter_version 与 schema_meta 不一致：{}",
            fmt_items(&bad_version, 20)
        ));
    }
    if !missing_sha.is_empty() {
        problems.push(format!(
            "active 页 conversions.md_sha256 为空：{}",
            fmt_items(&missing_sha, 20)
        ));
    }
    if !md_mismatch.is_empty() {
        problems.push(format!(
            "md_sha256 与文件／pages 不一致：{}",
            fmt_items(&md_mismatch, 20)
        ));
    }
    let expected = "每页 1 条 conversions；converter_version == schema_meta.converter_version；md_sha256 == 文件 SHA-256";
    let actual = format!(
        "{total} 页：缺台账 {}、版本不符 {}、缺哈希 {}、哈希不符 {}；schema_meta 版本 {}",
        missing.len(),
        bad_version.len(),
        missing_sha.len(),
        md_mismatch.len(),
        expected_version.unwrap_or_else(|| "缺失".into())
    );
    CheckResult::new(
        cid,
        name,
        expected,
        &actual,
        Some(problems.is_empty()),
        detail_or(&problems, "台账完整"),
    )
}

fn run_checks(
    db: &Db,
    root: &Path,
    derived: Option<&Derived>,
    derive_error: Option<&str>,
) -> Vec<CheckResult> {
    vec![
        check_v1(db, derived, derive_error),
        check_v2(db, root),
        check_v3(db),
        check_v4(db),
        check_v5(db),
        check_v10(root, &db.path),
        check_v12(db, root),
    ]
}

fn print_results(results: &[CheckResult], offline: bool) {
    for item in results {
        say!("[{}] {} {}", item.status(), item.check_id, item.name);
        say!("       期望：{}", item.expected);
        say!("       实测：{}", item.actual);
        if !item.detail.is_empty() {
            for line in item.detail.split('\n') {
                if !line.trim().is_empty() {
                    say!("       说明：{line}");
                }
            }
        }
    }
    if offline {
        say!("[INFO] --offline：V1 未重派生站点索引，仅比对 crawl_runs 基线与 pages 集合");
    }
}

// ── 输出与落库 ─────────────────────────────────────────────────────────

fn sql_lit(s: &str) -> String {
    format!("'{}'", s.replace('\'', "''"))
}

fn write_verification(
    db: &Db,
    results: &[CheckResult],
    round_name: &str,
    run_id: Option<&str>,
) -> Result<usize, String> {
    db.exec(&format!(
        "DELETE FROM verification WHERE round = {} AND check_id LIKE 'SQL-%'",
        sql_lit(round_name)
    ))?;
    let mut next_id = db
        .scalar("SELECT COALESCE(MAX(id), 0) FROM verification")
        .ok()
        .flatten()
        .map_or(0, |v| v_i64(Some(&v)));
    let stamp = now_iso();
    let mut sql = String::new();
    for item in results {
        next_id = (next_id).saturating_add(1);
        sql.push_str(&format!(
            "INSERT INTO verification (id, run_id, round, check_id, check_name, expected, actual, passed, detail, verified_at) VALUES ({}, {}, {}, {}, {}, {}, {}, {}, {}, {});\n",
            next_id,
            run_id.map_or_else(|| "NULL".into(), sql_lit),
            sql_lit(round_name),
            sql_lit(&item.check_id),
            sql_lit(&item.name),
            sql_lit(&clip(&item.expected, 800)),
            sql_lit(&clip(&item.actual, 800)),
            match item.passed {
                Some(true) => "TRUE".to_string(),
                Some(false) => "FALSE".to_string(),
                None => "NULL".to_string(),
            },
            sql_lit(&clip(&item.detail, 3500)),
            sql_lit(&stamp)
        ));
    }
    if !sql.is_empty() {
        db.exec(&sql)?;
    }
    Ok(results.len())
}

fn check_runtime(db: &Db, repo: &Path) -> (Option<String>, Option<String>) {
    let version = match crate::duck::cli_version() {
        Ok(v) => v,
        Err(e) => return (Some(format!("读取 duckdb 版本失败：{e}")), None),
    };
    let baseline_path =
        repo.join("00-编纂规则与格式规范/01-规则/脚本与命令/duckdb-version-baseline.txt");
    // 基线文件为说明性长文，唯一机读口径是其中的 `duckdb==X.Y.Z` 钉定串。
    let baseline = rx(r"duckdb==([0-9]+\.[0-9]+\.[0-9]+)")
        .captures(&fs::read_to_string(&baseline_path).unwrap_or_default())
        .map_or_default(|c| c[1].to_string());
    if !baseline.is_empty() && version != baseline {
        return (
            Some(format!("duckdb 运行时版本 {version} != {baseline}")),
            None,
        );
    }
    let rows = match db.query("SELECT database_name, tags FROM duckdb_databases()") {
        Ok(r) => r,
        Err(e) => return (Some(format!("读取 duckdb_databases() 失败：{e}")), None),
    };
    let mut storage: Option<String> = None;
    for r in &rows {
        match r.get("tags") {
            Some(Value::Object(m)) => {
                if let Some(Value::String(v)) = m.get("storage_version") {
                    storage = Some(v.clone());
                    break;
                }
            }
            Some(Value::String(s)) => {
                if let Some(pos) = s.find("storage_version") {
                    let rest = &s.get(pos..).unwrap_or("");
                    if let Some(eq) = rest.find('=') {
                        let val: String = rest
                            .get((eq).saturating_add(1)..)
                            .unwrap_or("")
                            .chars()
                            .take_while(|c| *c != ',' && *c != '}' && *c != ']')
                            .collect();
                        storage = Some(
                            val.trim_matches(|c| c == '\'' || c == '"' || c == ' ')
                                .to_string(),
                        );
                        break;
                    }
                }
            }
            _ => {}
        }
    }
    match storage {
        None => (
            Some("未能读取存储版本（duckdb_databases().tags）".to_string()),
            None,
        ),
        Some(sv) if !sv.starts_with(STORAGE_PREFIX) => (
            Some(format!("存储版本 {sv} 不满足 {STORAGE_PREFIX}0.0+")),
            Some(sv),
        ),
        Some(sv) => (None, Some(sv)),
    }
}

// ── 自检（七类缺陷夹具）───────────────────────────────────────────────

const MD_START: &str = "# UNIX Heritage Wiki\n\nWelcome to the TUHS wiki archive.\n";
const WT_START: &str = "====== UNIX Heritage Wiki ======\n\nWelcome to the TUHS wiki archive.\n";
const MD_ALICE: &str = "## Alice\n\nAlice wrote early UNIX utilities.\n";
const WT_ALICE: &str = "===== Alice =====\n\nAlice wrote early UNIX utilities.\n";
const MD_EXTERNAL: &str = "# Example Page\n\nExternal reference body.\n";
const EXTERNAL_URL: &str = "https://example.org/a";
const EXTERNAL_PAGE_KEY: &str = "ext:0000000000000001";

fn write_text(path: &Path, text: &str) {
    if let Some(d) = path.parent() {
        let _ = fs::create_dir_all(d);
    }
    let _ = fs::write(path, text.as_bytes());
}

fn char_len(s: &str) -> usize {
    s.chars().count()
}

fn exec_script(db_path: &Path, script: &str) -> Result<(), String> {
    let mut child = Command::new(crate::duck::cli_exe())
        .arg(db_path)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(|e| format!("无法执行 duckdb：{e}"))?;
    if let Some(mut stdin) = child.stdin.take() {
        stdin
            .write_all(script.as_bytes())
            .map_err(|e| format!("写 duckdb stdin 失败：{e}"))?;
    }
    let out = child.wait_with_output().map_err(|e| e.to_string())?;
    if !out.status.success() {
        return Err(format!(
            "架构脚本执行失败：{}",
            String::from_utf8_lossy(&out.stderr).trim()
        ));
    }
    Ok(())
}

fn insert_sql(table: &str, cols: &[(&str, String)]) -> String {
    let names: Vec<&str> = cols.iter().map(|(k, _)| *k).collect();
    let vals: Vec<String> = cols.iter().map(|(_, v)| v.clone()).collect();
    format!(
        "INSERT INTO {table} ({}) VALUES ({});\n",
        names.join(", "),
        vals.join(", ")
    )
}

fn s_lit(v: &str) -> String {
    sql_lit(v)
}

fn n_lit(v: i64) -> String {
    v.to_string()
}

fn build_fixture(db_path: &Path, root: &Path, schema_text: &str, drop_block_unique: bool) {
    if let Some(d) = db_path.parent() {
        let _ = fs::create_dir_all(d);
    }
    let script: String = if drop_block_unique {
        schema_text
            .lines()
            .filter(|l| !l.contains("UNIQUE(page_key, block_index)"))
            .collect::<Vec<_>>()
            .join("\n")
    } else {
        schema_text.to_string()
    };
    exec_script(db_path, &script).expect("架构脚本");

    write_text(&root.join("raw/wiki/start.wikitext"), WT_START);
    write_text(&root.join("raw/wiki/start.md"), MD_START);
    write_text(&root.join("raw/wiki/people/alice.wikitext"), WT_ALICE);
    write_text(&root.join("raw/wiki/people/alice.md"), MD_ALICE);
    write_text(
        &root.join("raw/external/example.org/0000000000000001.md"),
        MD_EXTERNAL,
    );

    let mut sql = String::new();
    let pages: [(&str, &str, &str, &str, &str, &str); 3] = [
        (
            "1",
            "start",
            "wiki",
            TOP_SENTINEL,
            "UNIX Heritage Wiki",
            "raw/wiki/start.md",
        ),
        (
            "2",
            "people:alice",
            "wiki",
            "people",
            "Alice",
            "raw/wiki/people/alice.md",
        ),
        (
            "3",
            EXTERNAL_PAGE_KEY,
            "external",
            "(external)",
            "Example Page",
            "raw/external/example.org/0000000000000001.md",
        ),
    ];
    for (id, key, kind, ns, title, md) in pages {
        let url = if kind == "wiki" {
            format!("{DOKU}?id={key}")
        } else {
            EXTERNAL_URL.to_string()
        };
        let wt = if kind == "wiki" {
            format!("raw/wiki/{}.wikitext", key.replace(':', "/"))
        } else {
            String::new()
        };
        let md_text = match key {
            "start" => MD_START,
            "people:alice" => MD_ALICE,
            _ => MD_EXTERNAL,
        };
        let mut cols: Vec<(&str, String)> = vec![
            ("id", n_lit(id.parse().unwrap())),
            ("page_key", s_lit(key)),
            ("source_kind", s_lit(kind)),
            ("namespace", s_lit(ns)),
            ("title", s_lit(title)),
            ("url", s_lit(&url)),
            ("canonical_url", s_lit(&url)),
            ("depth", n_lit(0)),
            ("status", s_lit("active")),
            ("md_path", s_lit(md)),
            ("sha256_markdown", s_lit(&sha256_bytes(md_text.as_bytes()))),
            (
                "char_count",
                n_lit(i64::try_from(char_len(md_text)).unwrap_or_default()),
            ),
            ("fetch_mode", s_lit("live")),
            (
                "extraction_method",
                s_lit(if kind == "wiki" { "wikitext" } else { "html" }),
            ),
            (
                "converter",
                s_lit(if kind == "wiki" {
                    "dokuwiki-wikitext"
                } else {
                    "html-to-md"
                }),
            ),
            ("sha256_source", s_lit(&"0".repeat(64))),
        ];
        if !wt.is_empty() {
            cols.push(("wikitext_path", s_lit(&wt)));
        }
        sql.push_str(&insert_sql("pages", &cols));
    }
    let fulltexts: [(&str, &str); 3] = [
        ("start", MD_START),
        ("people:alice", MD_ALICE),
        (EXTERNAL_PAGE_KEY, MD_EXTERNAL),
    ];
    for (i, (key, body)) in fulltexts.iter().enumerate() {
        sql.push_str(&insert_sql(
            "fulltext",
            &[
                (
                    "id",
                    n_lit((i64::try_from(i).unwrap_or(i64::MAX)).saturating_add(1)),
                ),
                ("page_key", s_lit(key)),
                ("content", s_lit(body)),
                (
                    "char_count",
                    n_lit(i64::try_from(char_len(body)).unwrap_or_default()),
                ),
                ("extraction_method", s_lit("wikitext")),
                ("encoding", s_lit("utf-8")),
                ("line_ending", s_lit("lf")),
            ],
        ));
    }
    let blocks: [(&str, &str); 3] = [
        ("start", "UNIX Heritage Wiki"),
        ("people:alice", "Alice"),
        (EXTERNAL_PAGE_KEY, "Example Page"),
    ];
    for (i, (key, heading)) in blocks.iter().enumerate() {
        sql.push_str(&insert_sql(
            "fulltext_blocks",
            &[
                (
                    "id",
                    n_lit((i64::try_from(i).unwrap_or(i64::MAX)).saturating_add(1)),
                ),
                ("page_key", s_lit(key)),
                ("block_index", n_lit(0)),
                ("block_type", s_lit("heading")),
                ("block_level", n_lit(1)),
                ("heading_path", s_lit(heading)),
                ("block_content", s_lit(heading)),
            ],
        ));
    }
    sql.push_str(&insert_sql(
        "links",
        &[
            ("id", n_lit(1)),
            ("source_page_key", s_lit("start")),
            ("target_kind", s_lit("external")),
            ("target_url", s_lit(EXTERNAL_URL)),
            ("resolution_status", s_lit("fetched")),
        ],
    ));
    sql.push_str(&insert_sql(
        "links",
        &[
            ("id", n_lit(2)),
            ("source_page_key", s_lit("start")),
            ("target_kind", s_lit("internal")),
            ("target_url", s_lit(&format!("{DOKU}?id=people:alice"))),
            ("target_page_key", s_lit("people:alice")),
            ("resolution_status", s_lit("fetched")),
        ],
    ));
    let conversions: [(&str, &str, &str, &str, &str); 3] = [
        (
            "start",
            "dokuwiki-wikitext",
            "wiki",
            &"0".repeat(64),
            &sha256_bytes(MD_START.as_bytes()),
        ),
        (
            "people:alice",
            "dokuwiki-wikitext",
            "wiki",
            &"0".repeat(64),
            &sha256_bytes(MD_ALICE.as_bytes()),
        ),
        (
            EXTERNAL_PAGE_KEY,
            "html-to-md",
            "external",
            &"1".repeat(64),
            &sha256_bytes(MD_EXTERNAL.as_bytes()),
        ),
    ];
    for (i, (key, converter, kind, src_sha, md_sha)) in conversions.iter().enumerate() {
        sql.push_str(&insert_sql(
            "conversions",
            &[
                (
                    "id",
                    n_lit((i64::try_from(i).unwrap_or(i64::MAX)).saturating_add(1)),
                ),
                ("page_key", s_lit(key)),
                ("converter", s_lit(converter)),
                ("converter_version", s_lit("tuhs-md/1.0")),
                ("source_kind", s_lit(kind)),
                ("source_sha256", s_lit(src_sha)),
                ("md_sha256", s_lit(md_sha)),
            ],
        ));
    }
    let ghost_scope = serde_json::json!({
        "baseline": 2,
        "page_set_sha256": sha256_page_set(&{
            let mut x = BTreeSet::new(); x.insert("start".to_string()); x.insert("people:alice".to_string()); x
        }),
        "namespace_counts": {"people": 1, "(top)": 1},
    });
    sql.push_str(&insert_sql(
        "crawl_runs",
        &[
            ("run_id", s_lit("selftest-run")),
            ("started_at", s_lit(&now_iso())),
            ("finished_at", s_lit(&now_iso())),
            ("scope_json", s_lit(&ghost_scope.to_string())),
            ("page_baseline", n_lit(2)),
            ("page_fetched", n_lit(2)),
            ("external_fetched", n_lit(1)),
            ("excluded", n_lit(0)),
            ("failed", n_lit(0)),
            ("status", s_lit("completed")),
            ("tool_version", s_lit("tuhs-md/1.0")),
        ],
    ));
    for (k, v) in [
        ("converter_version", "tuhs-md/1.0"),
        ("page_baseline", "2"),
        ("schema_version", "1.0"),
    ] {
        sql.push_str(&insert_sql(
            "schema_meta",
            &[("key", s_lit(k)), ("value", s_lit(v))],
        ));
    }
    exec_script(db_path, &sql).expect("夹具数据");
}

fn inject_defects(db_path: &Path, root: &Path) {
    let _ = fs::remove_file(root.join("raw/wiki/people/alice.md"));
    let _ = fs::write(
        root.join("raw/wiki/start.md"),
        format!("{MD_START}tampered line\n").as_bytes(),
    );
    let _ = fs::create_dir_all(root.join("raw/external/example.org"));
    let _ = fs::write(
        root.join("raw/external/example.org/unix-manual.pdf"),
        b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n",
    );
    let db = Db {
        path: db_path.to_path_buf(),
    };
    let ghost = BTreeSet::from([
        "features:ghost".to_string(),
        "people:alice".to_string(),
        "start".to_string(),
    ]);
    let scope = serde_json::json!({
        "baseline": ghost.len(),
        "page_set_sha256": sha256_page_set(&ghost),
        "namespace_counts": {"features": 1, "people": 1, "(top)": 1},
    });
    let mut sql = format!(
        "UPDATE crawl_runs SET scope_json = {}, page_baseline = {};\n",
        sql_lit(&scope.to_string()),
        ghost.len()
    );
    sql.push_str(&insert_sql(
        "links",
        &[
            ("id", n_lit(3)),
            ("source_page_key", s_lit("start")),
            ("target_kind", s_lit("external")),
            ("target_url", s_lit("https://example.org/unclosed")),
            ("resolution_status", s_lit("queued")),
        ],
    ));
    sql.push_str(&insert_sql(
        "fulltext_blocks",
        &[
            ("id", n_lit(10)),
            ("page_key", s_lit("start")),
            ("block_index", n_lit(0)),
            ("block_type", s_lit("paragraph")),
            ("block_content", s_lit("duplicate block")),
        ],
    ));
    sql.push_str(&format!(
        "DELETE FROM conversions WHERE page_key = {};\n",
        sql_lit(EXTERNAL_PAGE_KEY)
    ));
    db.exec(&sql).expect("注入缺陷");
}

// ── 自检主函数 ─────────────────────────────────────────────────────────

fn cmd_selftest(repo: &Path) -> i32 {
    say!("[selftest] 独立 SQL 复核器七项缺陷夹具");
    let mut failures: Vec<String> = Vec::new();
    let mut checks = 0usize;

    macro_rules! check {
        ($label:expr, $cond:expr, $detail:expr) => {{
            checks = (checks).saturating_add(1);
            if $cond {
                say!("  PASS {}", $label);
            } else {
                say!("  FAIL {} {}", $label, $detail);
                failures.push($label.to_string());
            }
        }};
    }

    say!("[selftest] SSRF 防线（字面量地址，无需联网）");
    check!(
        "SSRF：file:// 被拒",
        ssrf_rejection("file:///etc/passwd", DNS_TIMEOUT).as_deref() == Some("scheme_not_allowed"),
        ""
    );
    check!(
        "SSRF：回环 IPv4 被拒",
        ssrf_rejection("https://127.0.0.1/", DNS_TIMEOUT)
            .unwrap_or_default()
            .starts_with("non_global_address:"),
        ""
    );
    check!(
        "SSRF：云元数据地址被拒",
        ssrf_rejection("https://169.254.169.254/latest/", DNS_TIMEOUT)
            .unwrap_or_default()
            .starts_with("non_global_address:"),
        ""
    );
    check!(
        "SSRF：URL 内嵌凭据被拒",
        ssrf_rejection("http://u:p@example.com/", DNS_TIMEOUT).as_deref()
            == Some("credentials_in_url"),
        ""
    );
    check!(
        "SSRF：IPv6 回环被拒",
        ssrf_rejection("http://[::1]/", DNS_TIMEOUT)
            .unwrap_or_default()
            .starts_with("non_global_address:"),
        ""
    );
    check!(
        "SSRF：畸形 IPv6 方括号按拒绝记录（不抛异常）",
        ssrf_rejection("http://[::1/", DNS_TIMEOUT)
            .unwrap_or_default()
            .starts_with("malformed_url:"),
        ""
    );
    check!(
        "SSRF：NAT64 知名前缀内嵌回环被拒",
        ssrf_rejection("https://[64:ff9b::7f00:1]/", DNS_TIMEOUT)
            .unwrap_or_default()
            .starts_with("non_global_embedded:"),
        ""
    );
    check!(
        "SSRF：NAT64 本地前缀内嵌回环被拒",
        ssrf_rejection("https://[64:ff9b:1::7f00:1]/", DNS_TIMEOUT).is_some(),
        ""
    );
    check!(
        "SSRF：6to4 内嵌回环被拒",
        ssrf_rejection("https://[2002:7f00:1::]/", DNS_TIMEOUT).is_some(),
        ""
    );
    check!(
        "SSRF：内嵌 IPv4 解嵌（NAT64 本地前缀）",
        embedded_ipv4("64:ff9b:1::7f00:1".parse::<Ipv6Addr>().unwrap())
            == Some(Ipv4Addr::LOCALHOST),
        ""
    );
    check!(
        "SSRF：内嵌 IPv4 解嵌（6to4）",
        embedded_ipv4("2002:7f00:1::".parse::<Ipv6Addr>().unwrap()) == Some(Ipv4Addr::LOCALHOST),
        ""
    );
    check!(
        "SSRF：NAT64 内嵌公网地址不误杀",
        ssrf_rejection("https://[64:ff9b::808:808]/", DNS_TIMEOUT).is_none(),
        ""
    );
    check!(
        "SSRF：端口非法被拒",
        ssrf_rejection("http://example.com:70000/", DNS_TIMEOUT).as_deref() == Some("invalid_port"),
        ""
    );

    let schema_path = repo.join("00-编纂规则与格式规范/01-规则/脚本与命令/tuhs_wiki_schema.sql");
    if !schema_path.exists() {
        esay!("ERROR: 缺少架构 SQL：{}", schema_path.display());
        return 2;
    }
    let schema_text = fs::read_to_string(&schema_path).unwrap_or_default();

    let script_dir = repo.join("script");
    let workdir = script_dir.join(format!("_tuhs_sql_selftest_{}", std::process::id()));
    if workdir.exists() {
        let _ = fs::remove_dir_all(&workdir);
    }
    let clean_root = workdir.join("clean_root");
    let defect_root = workdir.join("defect_root");
    let _ = fs::create_dir_all(&script_dir);
    let clean_db = clean_root.join("tuhs_wiki.duckdb");
    let defect_db = defect_root.join("tuhs_wiki.duckdb");

    build_fixture(&clean_db, &clean_root, &schema_text, false);
    let db = Db {
        path: clean_db.clone(),
    };
    let results = run_checks(&db, &clean_root, None, None);
    for item in &results {
        check!(
            format!("干净夹具 {} 判 PASS", item.check_id),
            item.passed == Some(true),
            format!("{}｜{}", item.actual, item.detail)
        );
    }

    build_fixture(&defect_db, &defect_root, &schema_text, true);
    inject_defects(&defect_db, &defect_root);
    let db2 = Db {
        path: defect_db.clone(),
    };
    let derived = scope_from_page_set(&BTreeSet::from([
        "features:ghost".to_string(),
        "people:alice".to_string(),
        "start".to_string(),
    ]));
    let bad_results = run_checks(&db2, &defect_root, Some(&derived), None);
    let index: HashMap<String, &CheckResult> = bad_results
        .iter()
        .map(|x| (x.check_id.clone(), x))
        .collect();
    let expectations = [
        ("SQL-V1", "features:ghost"),
        ("SQL-V2", "people:alice"),
        ("SQL-V4", "unclosed"),
        ("SQL-V5", "start"),
        ("SQL-V10", "unix-manual.pdf"),
        ("SQL-V12", EXTERNAL_PAGE_KEY),
    ];
    for (check_id, marker) in expectations {
        let item = index.get(check_id).expect("判据存在");
        let hit = item.passed == Some(false) && item.detail.contains(marker);
        check!(
            format!("缺陷夹具 {check_id} 命中（{marker}）"),
            hit,
            format!(
                "passed={:?} detail={}",
                item.passed,
                clip(&item.detail, 300)
            )
        );
    }
    let v3 = index.get("SQL-V3").expect("V3 存在");
    check!(
        "缺陷夹具 SQL-V3 未受污染",
        v3.passed == Some(true),
        format!("{}｜{}", v3.actual, v3.detail)
    );
    let v1_detail = results
        .iter()
        .filter(|x| x.check_id == "SQL-V1")
        .map(|x| x.detail.clone())
        .collect::<String>();
    check!("离线 V1 披露未重派生", v1_detail.contains("未重派生"), "");

    let _ = fs::remove_dir_all(&workdir);
    say!("[selftest] 共 {checks} 项，失败 {} 项", failures.len());
    if !failures.is_empty() {
        for label in &failures {
            say!("  - {label}");
        }
        return 1;
    }
    say!("[selftest] 全过：七类缺陷均被对应判据命中，干净夹具七项全 PASS");
    0
}

// ── 入口 ───────────────────────────────────────────────────────────────

struct Opts {
    db: Option<String>,
    root: Option<String>,
    round: String,
    offline: bool,
    selftest: bool,
}

fn parse_args(args: &[String]) -> Result<Opts, String> {
    let mut o = Opts {
        db: None,
        root: None,
        round: "R2SQL".into(),
        offline: false,
        selftest: false,
    };
    let mut i = 0;
    while i < args.len() {
        match args.get(i).cloned().unwrap_or_default().as_str() {
            "--db" | "--root" | "--round" => {
                let key = args.get(i).cloned().unwrap_or_default().clone();
                let v = match args.get((i).saturating_add(1)) {
                    Some(v) => v.clone(),
                    None => return Err(format!("argument {key}: expected one argument")),
                };
                match key.as_str() {
                    "--db" => o.db = Some(v),
                    "--root" => o.root = Some(v),
                    _ => o.round = v,
                }
                i = (i).saturating_add(1);
            }
            "--offline" => o.offline = true,
            "--selftest" => o.selftest = true,
            "-h" | "--help" => {
                say!(
                    "usage: dbtool verify-tuhs-wiki-sql [--db <库>] [--root <语料目录>] [--round R2SQL] [--offline] [--selftest]"
                );
                return Err(String::new());
            }
            other => return Err(format!("unrecognized arguments: {other}")),
        }
        i = (i).saturating_add(1);
    }
    Ok(o)
}

fn main_flow(repo: &Path, o: &Opts) -> i32 {
    if o.selftest {
        return cmd_selftest(repo);
    }
    let db_path = match &o.db {
        Some(p) => abs_from(repo, p),
        None => repo.join("03-原始史料库/16-TUHS-Wiki史料/tuhs_wiki.duckdb"),
    };
    let root = match &o.root {
        Some(p) => abs_from(repo, p),
        None => db_path.parent().map_or_default(Path::to_path_buf),
    };
    if !db_path.exists() {
        esay!("ERROR: 库不存在：{}", db_path.display());
        return 2;
    }
    if !root.exists() {
        esay!("ERROR: 语料目录不存在：{}", root.display());
        return 2;
    }
    let db = Db {
        path: db_path.clone(),
    };
    if let Err(e) = db.query("SELECT 1") {
        esay!("ERROR: 打开库失败：{e}");
        return 2;
    }
    let (error, storage) = check_runtime(&db, repo);
    if let Some(e) = error {
        esay!("ERROR: {e}");
        return 2;
    }
    let storage = storage.unwrap_or_default();
    let existing: BTreeSet<String> = db
        .query("SELECT table_name FROM information_schema.tables")
        .unwrap_or_default()
        .iter()
        .map(|r| v_str(r.get("table_name")))
        .collect();
    let missing: Vec<String> = REQUIRED_TABLES
        .iter()
        .filter(|t| !existing.contains(**t))
        .map(ToString::to_string)
        .collect();
    if !missing.is_empty() {
        esay!("ERROR: 架构不符，缺表：{}", fmt_items(&missing, 20));
        return 2;
    }
    let run_id: Option<String> = db
        .query("SELECT run_id FROM crawl_runs ORDER BY started_at DESC NULLS LAST, run_id DESC LIMIT 1")
        .unwrap_or_default()
        .first()
        .map(|r| v_str(r.get("run_id")));
    let version = crate::duck::cli_version().unwrap_or_default();
    say!("[run] db={}", py_path_display(&db_path));
    say!("[run] root={}", py_path_display(&root));
    say!(
        "[run] round={} duckdb={} storage={} offline={}",
        o.round,
        version,
        storage,
        o.offline
    );

    let mut derived: Option<Derived> = None;
    let mut derive_error: Option<String> = None;
    if !o.offline {
        say!("[derive] 独立请求 ?do=index 重派生页面清单（同主机 ≥1.5 秒间隔）…");
        let d = derive_scope_online(30);
        if d.errors.is_empty() {
            say!(
                "[derive] 派生完成：{} 页，SHA-256 {}…，请求 {} 次",
                d.baseline,
                d.page_set_sha256.chars().take(16).collect::<String>(),
                d.http_requests
            );
            derived = Some(d);
        } else {
            let err = d.errors.join("；");
            say!("[derive] 失败：{err}");
            derive_error = Some(err);
        }
    }
    let results = run_checks(&db, &root, derived.as_ref(), derive_error.as_deref());
    print_results(&results, o.offline);
    let written = match write_verification(&db, &results, &o.round, run_id.as_deref()) {
        Ok(n) => n,
        Err(e) => {
            esay!("ERROR: 写 verification 失败：{e}");
            return 2;
        }
    };
    let failed: Vec<String> = results
        .iter()
        .filter(|x| x.passed == Some(false))
        .map(|x| x.check_id.clone())
        .collect();
    say!(
        "[verification] 写入 {written} 行（round={}，前缀 SQL-）",
        o.round
    );
    say!(
        "[summary] PASS {}／FAIL {}{}",
        (results.len()).saturating_sub(failed.len()),
        failed.len(),
        if failed.is_empty() {
            String::new()
        } else {
            format!("：{}", failed.join(", "))
        }
    );
    i32::from(!failed.is_empty())
}

fn abs_from(repo: &Path, p: &str) -> PathBuf {
    let x = Path::new(p);
    let joined = if x.is_absolute() {
        x.to_path_buf()
    } else {
        repo.join(x)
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

fn py_path_display(p: &Path) -> String {
    if cfg!(windows) {
        p.display().to_string().replace('/', "\\")
    } else {
        p.display().to_string()
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    match parse_args(args) {
        Ok(o) => Ok(ExitCode::from(
            u8::try_from(main_flow(root, &o)).unwrap_or_default(),
        )),
        Err(msg) if msg.is_empty() => Ok(ExitCode::SUCCESS),
        Err(msg) => {
            esay!("dbtool verify-tuhs-wiki-sql: error: {msg}");
            Ok(ExitCode::from(2))
        }
    }
}
