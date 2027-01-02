//! TUHS Wiki 史料库 V1–V12 完整性与保真验证（替代 `verify_tuhs_wiki.py`）。
//!
//! 对 `03-原始史料库/16-TUHS-Wiki史料/tuhs_wiki.duckdb` 与同目录语料执行 V1–V12 判据，
//! 逐项打印 PASS／FAIL／INFO，结果写 `verification`（同轮同判据先清后写）。
//! V1 页面清单守恒／V2 双形态落盘／V3 Markdown 覆盖／V4 外链闭合／V5 键与去重／
//! V6 原文抽样重取／V7 运行时版本与结构／V8 EXPORT／IMPORT 可恢复性／V9 幂等二跑／
//! V10 二进制禁入／V11 转换保真抽查／V12 转换台账。
//! HTTPS 抓取经 curl 子进程＋已校验 IP 钉定（零新 Rust TLS 依赖，2026-12-08 ykla 批准）。

use anyhow::Result;
use regex::Regex;
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet};
use std::fs;
use std::io::Write;
use std::net::{IpAddr, Ipv4Addr, Ipv6Addr, SocketAddr, ToSocketAddrs};
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode, Stdio};
use std::time::{Duration, Instant};

const STORAGE_REQUIRED: &str = "v2.0.0";
const DOKU: &str = "https://wiki.tuhs.org/doku.php";
const USER_AGENT: &str = "librebsd-tuhs-wiki-verify/1.0 (+https://wiki.tuhs.org; academic corpus verification for a BSD history project; contact: ykla)";
const CONVERTER_VERSION_FALLBACK: &str = "tuhs-md/1.0";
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
const NAMESPACE_SENTINEL: &str = "(top)";
const BASELINE_EXPECTED: i64 = 232;
const MIN_HOST_INTERVAL: f64 = 1.5;
const HTTP_TIMEOUT: u64 = 40;
const DNS_TIMEOUT: f64 = 10.0;
const RETRY_DELAYS: [u64; 3] = [2, 4, 8];
const MAX_REDIRECTS: usize = 5;
const ALLOWED_TEXT_EXT: [&str; 2] = ["md", "wikitext"];
const IMAGE_EXT: [&str; 10] = [
    "jpg", "jpeg", "png", "gif", "svg", "webp", "ico", "bmp", "tif", "tiff",
];
const MAGIC_SIGNATURES: [(&[u8], &str); 5] = [
    (b"%PDF-", "pdf"),
    (b"PK\x03\x04", "zip"),
    (b"\x89PNG", "png"),
    (b"GIF8", "gif"),
    (b"\xff\xd8\xff", "jpeg"),
];
const EXPECTED_TABLES: [&str; 11] = [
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
    "update_log",
];
const EXPECTED_VIEWS: [&str; 1] = ["v_page_documents"];
const COUNT_TABLES: [&str; 5] = [
    "pages",
    "fulltext",
    "fulltext_blocks",
    "links",
    "conversions",
];
const ALLOWED_LINK_STATUS: [&str; 5] = [
    "fetched",
    "wayback",
    "excluded",
    "failed",
    "needs_ocr_deferred",
];
const MAX_EXTERNAL_REFETCH_BYTES: u64 = 5 * 1024 * 1024;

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

// ── 基础工具 ───────────────────────────────────────────────────────────

fn now_iso() -> String {
    chrono::Local::now().to_rfc3339_opts(chrono::SecondsFormat::Secs, false)
}

fn sha256_hex(data: &[u8]) -> String {
    let mut h = Sha256::new();
    h.update(data);
    h.finalize().iter().map(|x| format!("{x:02x}")).collect()
}

fn normalize_newlines(text: &str) -> String {
    text.replace("\r\n", "\n").replace('\r', "\n")
}

fn read_text(path: &Path) -> String {
    let bytes = fs::read(path).unwrap_or_default();
    normalize_newlines(&String::from_utf8_lossy(&bytes))
}

fn escape_like(value: &str) -> String {
    value
        .replace('\\', "\\\\")
        .replace('%', "\\%")
        .replace('_', "\\_")
}

fn clip(text: &str, limit: usize) -> String {
    if text.chars().count() <= limit {
        text.to_string()
    } else {
        format!(
            "{}…（已截断）",
            text.chars().take(limit).collect::<String>()
        )
    }
}

fn short_list(items: &[String], limit: usize) -> String {
    if items.is_empty() {
        return "（无）".to_string();
    }
    let mut text = items
        .iter()
        .take(limit)
        .cloned()
        .collect::<Vec<_>>()
        .join("、");
    if items.len() > limit {
        text.push_str(&format!(" …另有 {} 条", items.len().saturating_sub(limit)));
    }
    text
}

fn unique_list(items: Vec<String>) -> Vec<String> {
    let mut seen: HashSet<String> = HashSet::new();
    let mut out: Vec<String> = Vec::new();
    for item in items {
        if seen.insert(item.clone()) {
            out.push(item);
        }
    }
    out
}

fn namespace_of(page_id: &str, namespaces: &[String]) -> String {
    let mut best: Option<&str> = None;
    for ns in namespaces {
        if (page_id == ns || page_id.starts_with(&format!("{ns}:")))
            && best.is_none_or(|b| ns.len() > b.len())
        {
            best = Some(ns);
        }
    }
    best.map_or_else(|| NAMESPACE_SENTINEL.to_string(), ToString::to_string)
}

/// Python `%r` 风格列表：['a', 'b']。
fn py_list(items: &[String]) -> String {
    format!(
        "[{}]",
        items
            .iter()
            .map(|s| format!("'{}'", s.replace('\'', "\\'")))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

fn val_str(v: &Value) -> String {
    match v {
        Value::String(s) => s.clone(),
        Value::Null => String::new(),
        Value::Bool(b) => (if *b { "True" } else { "False" }).to_string(),
        Value::Number(n) => n.to_string(),
        other => other.to_string(),
    }
}

fn v_i64(v: Option<&Value>) -> i64 {
    match v {
        Some(Value::Number(n)) => n.as_i64().unwrap_or(0),
        Some(Value::String(s)) => s.parse().unwrap_or(0),
        _ => 0,
    }
}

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
    let authority = &rest[..authority_end];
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
                let host = &hostport[1..end];
                let after = &hostport[end.saturating_add(1)..];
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
            u32::MAX << (32u32.saturating_sub(prefix))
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
            u128::MAX << (128u32.saturating_sub(prefix))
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
        return Some(Ipv4Addr::from((val & 0xFFFF_FFFF) as u32));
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
            e if e.starts_with("#x") || e.starts_with("#X") => u32::from_str_radix(&e[2..], 16)
                .ok()
                .and_then(char::from_u32)
                .map(|c| c.to_string()),
            e if e.starts_with('#') => e[1..]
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
        if b[i] == b'%' && i.saturating_add(2) < b.len() {
            let h = u8::from_str_radix(&s[i.saturating_add(1)..i.saturating_add(3)], 16);
            if let Ok(v) = h {
                out.push(v);
                i = i.saturating_add(3);
                continue;
            }
        }
        out.push(b[i]);
        i = i.saturating_add(1);
    }
    String::from_utf8_lossy(&out).to_string()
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
        Some(i) => &path[..=i],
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
) -> Result<(u16, Vec<u8>, String), String> {
    let mut current = url.to_string();
    for _hop in 0..=max_redirects {
        let target = parse_target(&current).map_err(|e| e.0)?;
        let addresses =
            resolve_global(&target.host, target.port, (timeout as f64).min(DNS_TIMEOUT))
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
                _ => {
                    let code = status.unwrap_or(0);
                    if code >= 400 {
                        return Err(format!("http_{code}"));
                    }
                    return Ok((code, body_data, current.clone()));
                }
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

// ── 网络客户端（限流＋重试；SSRF 校验复用上方独立实现）──────────────────

struct NetClient {
    min_interval: f64,
    timeout: u64,
    attempts: usize,
    last_host: std::cell::RefCell<HashMap<String, Instant>>,
    requests: usize,
    failures: usize,
}

impl NetClient {
    fn new() -> Self {
        NetClient {
            min_interval: MIN_HOST_INTERVAL,
            timeout: HTTP_TIMEOUT,
            attempts: 3,
            last_host: std::cell::RefCell::new(HashMap::new()),
            requests: 0,
            failures: 0,
        }
    }

    fn throttle(&self, host: &str) {
        let mut map = self.last_host.borrow_mut();
        if let Some(last) = map.get(host).copied() {
            let wait = self.min_interval - last.elapsed().as_secs_f64();
            if wait > 0.0 {
                std::thread::sleep(Duration::from_secs_f64(wait));
            }
        }
        map.insert(host.to_string(), Instant::now());
    }

    fn fetch(&mut self, url: &str) -> (Option<Vec<u8>>, Option<String>) {
        let mut last_error: Option<String> = None;
        for attempt in 1..=self.attempts {
            let headers = [("User-Agent", USER_AGENT), ("Accept", "*/*")];
            let res = http_get_checked(
                url,
                &headers,
                self.timeout,
                Some(&|h: &str| self.throttle(h)),
                MAX_REDIRECTS,
            );
            match res {
                Ok((_st, body, _final_url)) => {
                    self.requests = self.requests.saturating_add(1);
                    return (Some(body), None);
                }
                Err(e) => {
                    self.failures = self.failures.saturating_add(1);
                    if e.starts_with("http_") {
                        let code: u32 = e.trim_start_matches("http_").parse().unwrap_or(0);
                        last_error = Some(format!("http_{code}"));
                        if code < 500 && code != 429 {
                            return (None, last_error);
                        }
                    } else if is_ssrf_code(&e) {
                        last_error = Some(format!("ssrf_blocked:{e}"));
                        if !e.starts_with("dns_") {
                            return (None, last_error);
                        }
                    } else {
                        last_error = Some(e);
                    }
                }
            }
            if attempt < self.attempts {
                let delay = RETRY_DELAYS
                    [(attempt.saturating_sub(1)).min(RETRY_DELAYS.len().saturating_sub(1))];
                std::thread::sleep(Duration::from_secs(delay));
            }
        }
        (
            None,
            Some(last_error.unwrap_or_else(|| "unknown_error".into())),
        )
    }
}

fn is_ssrf_code(e: &str) -> bool {
    e.starts_with("dns_")
        || e.starts_with("non_global")
        || e.starts_with("scheme_")
        || e.starts_with("credentials")
        || e.starts_with("malformed")
        || e.starts_with("invalid_port")
        || e.starts_with("empty_host")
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

    fn table_count(&self, table: &str) -> Result<usize, String> {
        let rows = self.query(&format!("SELECT COUNT(*) FROM \"{table}\""))?;
        Ok(rows
            .first()
            .and_then(|r| r.as_object())
            .and_then(|m| m.values().next())
            .map_or(0, |v| v_i64(Some(v)) as usize))
    }
}

// ── 结果与上下文 ───────────────────────────────────────────────────────

#[derive(Clone)]
struct Check {
    check_id: String,
    name: String,
    status: String,
    expected: String,
    actual: String,
    lines: Vec<String>,
}

impl Check {
    fn new(check_id: &str, name: &str) -> Self {
        Check {
            check_id: check_id.to_string(),
            name: name.to_string(),
            status: "PASS".into(),
            expected: String::new(),
            actual: String::new(),
            lines: Vec::new(),
        }
    }
    fn fail(&mut self, message: &str) {
        self.status = "FAIL".into();
        self.lines.push(format!("FAIL｜{message}"));
    }
    fn info(&mut self, message: &str) {
        self.lines.push(format!("INFO｜{message}"));
    }
    fn skip(&mut self, message: &str) {
        if self.status != "FAIL" {
            self.status = "SKIP".into();
        }
        self.lines.push(format!("SKIP｜{message}"));
    }
    fn note(&mut self, message: &str) {
        self.lines.push(format!("· {message}"));
    }
}

fn check_names(id: &str) -> &'static str {
    match id {
        "V1" => "页面清单守恒",
        "V2" => "双形态落盘与哈希",
        "V3" => "Markdown 覆盖与 HTML 残留",
        "V4" => "外链闭合",
        "V5" => "键与去重",
        "V6" => "原文抽样重取",
        "V7" => "运行时版本与结构",
        "V8" => "可恢复性（EXPORT／IMPORT）",
        "V9" => "幂等二跑",
        "V10" => "二进制禁入",
        "V11" => "转换保真抽查",
        _ => "转换台账",
    }
}

struct VerifyContext<'a> {
    db: &'a Db,
    root: PathBuf,
    skip_network: bool,
    sample: usize,
    tempdirs: Vec<PathBuf>,
    net: NetClient,
    tmp_parent: PathBuf,
}

impl<'a> VerifyContext<'a> {
    fn new(
        db: &'a Db,
        root: PathBuf,
        skip_network: bool,
        sample: usize,
        tmp_parent: PathBuf,
    ) -> Self {
        VerifyContext {
            db,
            root,
            skip_network,
            sample,
            tempdirs: Vec::new(),
            net: NetClient::new(),
            tmp_parent,
        }
    }

    fn new_tempdir(&mut self, tag: &str) -> PathBuf {
        let _ = fs::create_dir_all(&self.tmp_parent);
        let stamp = chrono::Local::now().timestamp_nanos_opt().unwrap_or(0);
        let path = self
            .tmp_parent
            .join(format!("verify_{tag}_{}_{stamp}", std::process::id()));
        let _ = fs::create_dir_all(&path);
        self.tempdirs.push(path.clone());
        path
    }

    fn cleanup(&mut self) {
        for p in &self.tempdirs {
            let _ = fs::remove_dir_all(p);
        }
        self.tempdirs.clear();
        let _ = fs::remove_dir(&self.tmp_parent);
    }
}

fn print_result(result: &Check, verbose: bool, limit: usize) {
    if !verbose {
        return;
    }
    let mut line = format!("[{}] {}", result.check_id, result.status);
    if !result.expected.is_empty() {
        line.push_str(&format!(" ｜期望：{}", result.expected));
    }
    if !result.actual.is_empty() {
        line.push_str(&format!(" ｜实测：{}", result.actual));
    }
    say!("{line}");
    for (index, item) in result.lines.iter().enumerate() {
        if index >= limit {
            say!(
                "    …另有 {} 条明细",
                result.lines.len().saturating_sub(limit)
            );
            break;
        }
        say!("    {item}");
    }
}

// ── 结构计数（独立实现，不调用抓取器函数）──────────────────────────────

fn inline_link_count(text: &str) -> usize {
    if text.is_empty() {
        return 0;
    }
    let images = rx(r"\{\{([^{}]*)\}\}").find_iter(text).count();
    let mut links = 0usize;
    let rest = rx(r"\[\[([^\[\]]*)\]\]").replace_all(text, |caps: &regex::Captures| {
        let inner = &caps[1];
        if inner.starts_with('(') || inner.contains("(:)") {
            return " ".to_string();
        }
        let target = inner.split('|').next().unwrap_or("").trim();
        if target.starts_with("this>") || target.starts_with("doku>") {
            return " ".to_string();
        }
        let head = target.split(':').next().unwrap_or("");
        if head.contains('>')
            && target
                .split('>')
                .next()
                .is_some_and(|h| h.chars().all(char::is_alphabetic))
        {
            return " ".to_string();
        }
        links = links.saturating_add(1);
        " ".to_string()
    });
    let mut bare = 0usize;
    for m in rx(r#"https?://[^\s\[\]{}<>"|]+"#).find_iter(&rest) {
        let ok = match rest[..m.start()].chars().next_back() {
            None => true,
            Some(c) => !(c.is_alphanumeric() || c == '_' || c == '"' || c == '\'' || c == '='),
        };
        if ok {
            bare = bare.saturating_add(1);
        }
    }
    images.saturating_add(links).saturating_add(bare)
}

fn wikitext_table_cells(line: &str) -> Option<Vec<String>> {
    let stripped = line.trim();
    if stripped.is_empty() {
        return None;
    }
    let is_header = stripped.starts_with('^');
    let separator = if is_header { '^' } else { '|' };
    let mut body = if stripped.starts_with(['|', '^']) {
        &stripped[1..]
    } else {
        stripped
    };
    if body.ends_with('|') || body.ends_with('^') {
        body = &body[..body.len().saturating_sub(1)];
    }
    let cells: Vec<String> = body
        .split(separator)
        .map(|c| c.trim().to_string())
        .collect();
    if cells.is_empty() || cells.iter().all(|c| c.is_empty() || c == "-") {
        return None;
    }
    Some(cells)
}

fn consume_wikitext_table(lines: &[String], mut index: usize) -> (usize, usize, usize) {
    let mut rows = 0usize;
    let mut links = 0usize;
    while index < lines.len() && rx(r"^\s*[|^]").is_match(&lines[index]) {
        if let Some(cells) = wikitext_table_cells(&lines[index]) {
            rows = rows.saturating_add(1);
            for cell in cells {
                links = links.saturating_add(inline_link_count(&cell));
            }
        }
        index = index.saturating_add(1);
    }
    (rows, links, index)
}

/// Wikitext 标题行 `== 题 ==`（对应 `HEADING_RE，手工复刻` `\1` 回引）。
fn wikitext_heading(line: &str) -> Option<String> {
    let t = line.trim();
    let lead = t.chars().take_while(|c| *c == '=').count();
    if !(2..=6).contains(&lead) {
        return None;
    }
    let trail = t.chars().rev().take_while(|c| *c == '=').count();
    if trail < lead {
        return None;
    }
    let inner = &t[lead..t.len().saturating_sub(trail)];
    Some(inner.trim().to_string())
}

fn wikitext_structure(text: &str) -> BTreeMap<&'static str, usize> {
    let mut counts: BTreeMap<&'static str, usize> = [
        ("headings", 0),
        ("links", 0),
        ("code_blocks", 0),
        ("table_rows", 0),
    ]
    .into_iter()
    .collect();
    let text = normalize_newlines(text);
    let lines: Vec<String> = text.split('\n').map(ToString::to_string).collect();
    let mut index = 0usize;
    while index < lines.len() {
        let line = &lines[index];
        if let Some(opened) = rx(r"(?i)^\s*<(code|file)([^>]*)>(.*)$").captures(line) {
            let tag = opened[1].to_lowercase();
            *counts.get_mut("code_blocks").unwrap() =
                (*counts.get_mut("code_blocks").unwrap()).saturating_add(1);
            let rest = &opened[3];
            if rx(&format!(r"(?i)</{tag}>\s*$")).is_match(rest) {
                index = index.saturating_add(1);
                continue;
            }
            index = index.saturating_add(1);
            while index < lines.len() {
                if rx(&format!(r"(?i)</{tag}>")).is_match(&lines[index]) {
                    index = index.saturating_add(1);
                    break;
                }
                index = index.saturating_add(1);
            }
            continue;
        }
        if rx(r"(?is)^\s*<nowiki>.*?</nowiki>\s*$").is_match(line) {
            index = index.saturating_add(1);
            continue;
        }
        if let Some(heading) = wikitext_heading(line)
            && !heading.is_empty()
        {
            *counts.get_mut("headings").unwrap() =
                (*counts.get_mut("headings").unwrap()).saturating_add(1);
            *counts.get_mut("links").unwrap() =
                (*counts.get_mut("links").unwrap()).saturating_add(inline_link_count(&heading));
            index = index.saturating_add(1);
            continue;
        }
        if rx(r"^\s*[|^]").is_match(line) {
            let (rows, links, next) = consume_wikitext_table(&lines, index);
            *counts.get_mut("table_rows").unwrap() =
                (*counts.get_mut("table_rows").unwrap()).saturating_add(rows);
            *counts.get_mut("links").unwrap() =
                (*counts.get_mut("links").unwrap()).saturating_add(links);
            index = next;
            continue;
        }
        if rx(r"^\s*(?:\*|-)\s+").is_match(line) || rx(r"^\s{0,2}\d+\.\s+").is_match(line) {
            while index < lines.len()
                && (rx(r"^\s*(?:\*|-)\s+").is_match(&lines[index])
                    || rx(r"^\s{0,2}\d+\.\s+").is_match(&lines[index]))
            {
                *counts.get_mut("links").unwrap() = (*counts.get_mut("links").unwrap())
                    .saturating_add(inline_link_count(&lines[index]));
                index = index.saturating_add(1);
            }
            continue;
        }
        if rx(r"^ {2,}\S").is_match(line) {
            *counts.get_mut("code_blocks").unwrap() =
                (*counts.get_mut("code_blocks").unwrap()).saturating_add(1);
            while index < lines.len() && rx(r"^ {2,}\S").is_match(&lines[index]) {
                index = index.saturating_add(1);
            }
            continue;
        }
        if line.trim().is_empty() {
            index = index.saturating_add(1);
            continue;
        }
        let mut paragraph: Vec<String> = Vec::new();
        while index < lines.len()
            && !lines[index].trim().is_empty()
            && !rx(r"^\s*(?:={2,6}|<(?:code|file|nowiki)\b|[|^]|(?:\*|-)\s+)")
                .is_match(&lines[index])
            && !rx(r"^\s{0,2}\d+\.\s+").is_match(&lines[index])
            && !rx(r"^ {2,}\S").is_match(&lines[index])
        {
            paragraph.push(lines[index].clone());
            index = index.saturating_add(1);
        }
        if paragraph.is_empty() {
            paragraph.push(line.clone());
            index = index.saturating_add(1);
        }
        *counts.get_mut("links").unwrap() = (*counts.get_mut("links").unwrap())
            .saturating_add(inline_link_count(&paragraph.join("\n")));
    }
    counts
}

fn md_structure(markdown: &str) -> BTreeMap<&'static str, usize> {
    let mut counts: BTreeMap<&'static str, usize> = [
        ("headings", 0),
        ("links", 0),
        ("code_blocks", 0),
        ("table_rows", 0),
    ]
    .into_iter()
    .collect();
    let mut in_fence = false;
    for line in normalize_newlines(markdown).split('\n') {
        if line.trim().starts_with("```") {
            if !in_fence {
                *counts.get_mut("code_blocks").unwrap() =
                    (*counts.get_mut("code_blocks").unwrap()).saturating_add(1);
            }
            in_fence = !in_fence;
            continue;
        }
        if in_fence {
            continue;
        }
        if rx(r"^#{1,6}\s+").is_match(line) {
            *counts.get_mut("headings").unwrap() =
                (*counts.get_mut("headings").unwrap()).saturating_add(1);
        }
        if rx(r"^\s*[|^]").is_match(line) && !rx(r"^\s*\|[\s:\-|]+\|\s*$").is_match(line) {
            *counts.get_mut("table_rows").unwrap() =
                (*counts.get_mut("table_rows").unwrap()).saturating_add(1);
        }
        *counts.get_mut("links").unwrap() = (*counts.get_mut("links").unwrap()).saturating_add(
            line.matches("](")
                .count()
                .saturating_add(rx(r"<https?://[^>\s]+>").find_iter(line).count()),
        );
    }
    counts
}

const VOID_TAGS: [&str; 14] = [
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source",
    "track", "wbr",
];
const SKIP_TAGS: [&str; 18] = [
    "script", "style", "nav", "header", "footer", "aside", "form", "noscript", "svg", "iframe",
    "button", "select", "input", "template", "link", "meta", "title", "head",
];

#[derive(Default)]
struct HtmlStructure {
    skip_depth: i32,
    pre_depth: i32,
    counts: BTreeMap<&'static str, usize>,
    row_cells: usize,
    in_heading: bool,
    heading_parts: Vec<String>,
}

impl HtmlStructure {
    fn new() -> Self {
        HtmlStructure {
            counts: [
                ("headings", 0),
                ("links", 0),
                ("code_blocks", 0),
                ("table_rows", 0),
            ]
            .into_iter()
            .collect(),
            ..Default::default()
        }
    }

    fn start_tag(&mut self, tag: &str) {
        let tag = tag.to_lowercase();
        if self.skip_depth > 0 {
            if !VOID_TAGS.contains(&tag.as_str()) {
                self.skip_depth = self.skip_depth.saturating_add(1);
            }
            return;
        }
        if SKIP_TAGS.contains(&tag.as_str()) {
            self.skip_depth = self.skip_depth.saturating_add(1);
            return;
        }
        if tag == "pre" {
            self.pre_depth = self.pre_depth.saturating_add(1);
            *self.counts.get_mut("code_blocks").unwrap() =
                (*self.counts.get_mut("code_blocks").unwrap()).saturating_add(1);
            return;
        }
        if self.pre_depth > 0 {
            return;
        }
        match tag.as_str() {
            "h1" | "h2" | "h3" | "h4" | "h5" | "h6" => {
                self.in_heading = true;
                self.heading_parts = Vec::new();
            }
            "a" | "img" => {
                *self.counts.get_mut("links").unwrap() =
                    (*self.counts.get_mut("links").unwrap()).saturating_add(1)
            }
            "tr" => self.row_cells = 0,
            "td" | "th" => self.row_cells = self.row_cells.saturating_add(1),
            _ => {}
        }
    }

    fn data(&mut self, data: &str) {
        if self.in_heading {
            self.heading_parts.push(data.to_string());
        }
    }

    fn end_tag(&mut self, tag: &str) {
        let tag = tag.to_lowercase();
        if self.skip_depth > 0 {
            self.skip_depth = self.skip_depth.saturating_sub(1);
            return;
        }
        if tag == "pre" {
            self.pre_depth = (self.pre_depth.saturating_sub(1)).max(0);
            return;
        }
        if tag == "tr" && self.row_cells > 0 {
            *self.counts.get_mut("table_rows").unwrap() =
                (*self.counts.get_mut("table_rows").unwrap()).saturating_add(1);
            self.row_cells = 0;
        }
        if ["h1", "h2", "h3", "h4", "h5", "h6"].contains(&tag.as_str()) && self.in_heading {
            if !self.heading_parts.join("").trim().is_empty() {
                *self.counts.get_mut("headings").unwrap() =
                    (*self.counts.get_mut("headings").unwrap()).saturating_add(1);
            }
            self.in_heading = false;
            self.heading_parts = Vec::new();
        }
    }
}

/// 事件式 HTML 记号化（对应 `HTMLParser` 的 start／end／data 事件；rawtext 元素按整段吞）。
fn html_structure(source: &str) -> BTreeMap<&'static str, usize> {
    let mut st = HtmlStructure::new();
    let s = source;
    let b: Vec<char> = s.chars().collect();
    let mut i = 0usize;
    let mut text = String::new();
    let rawtext = ["script", "style", "textarea", "title"];
    while i < b.len() {
        if b[i] != '<' {
            text.push(b[i]);
            i = i.saturating_add(1);
            continue;
        }
        // 注释／声明／CDATA
        if b[i..].starts_with(&['<', '!', '-', '-']) {
            if let Some(end) = s[i.saturating_add(4)..].find("-->") {
                i = i.saturating_add(4).saturating_add(end).saturating_add(3);
            } else {
                i = b.len();
            }
            continue;
        }
        if b[i..].starts_with(&['<', '!']) || b[i..].starts_with(&['<', '?']) {
            match b[i..].iter().position(|c| *c == '>') {
                Some(off) => i = i.saturating_add(off.saturating_add(1)),
                None => i = b.len(),
            }
            continue;
        }
        let closing = b.get(i.saturating_add(1)) == Some(&'/');
        let mut j = i.saturating_add(1).saturating_add(usize::from(closing));
        let name_start = j;
        while j < b.len() && (b[j].is_ascii_alphanumeric() || b[j] == '-') {
            j = j.saturating_add(1);
        }
        let name: String = b[name_start..j].iter().collect::<String>().to_lowercase();
        // 找标签结束（跳过引号内）
        let mut quote: Option<char> = None;
        let mut k = j;
        while k < b.len() {
            let c = b[k];
            match quote {
                Some(q) => {
                    if c == q {
                        quote = None;
                    }
                }
                None => {
                    if c == '"' || c == '\'' {
                        quote = Some(c);
                    } else if c == '>' {
                        break;
                    }
                }
            }
            k = k.saturating_add(1);
        }
        let self_closing = k > 0 && b.get(k.wrapping_sub(1)) == Some(&'/');
        if !text.is_empty() {
            st.data(&http_unescape(&text));
            text.clear();
        }
        if closing {
            st.end_tag(&name);
            i = k.saturating_add(1);
            continue;
        }
        st.start_tag(&name);
        i = k.saturating_add(1);
        if rawtext.contains(&name.as_str()) && !self_closing {
            // 吞到配对结束标签
            let close = format!("</{name}");
            if let Some(off) = s[i..].to_lowercase().find(&close) {
                let inner = &s[i..i.saturating_add(off)];
                st.data(inner);
                i = i.saturating_add(off).saturating_add(close.len());
                // 跳过 >
                while i < b.len() && b[i] != '>' {
                    i = i.saturating_add(1);
                }
                st.end_tag(&name);
                i = i.saturating_add(1);
            } else {
                st.data(&s[i..]);
                i = b.len();
            }
        }
    }
    if !text.is_empty() {
        st.data(&http_unescape(&text));
    }
    st.counts
}

// ── MT19937＋Python random.sample（V6／V11 抽样复刻）───────────────────

struct Mt {
    mt: [u32; 624],
    idx: usize,
}

impl Mt {
    fn new(seed: u32) -> Self {
        let mut m = Mt {
            mt: [0; 624],
            idx: 624,
        };
        m.init_genrand(19650218);
        // init_by_array([seed])
        let key = [seed];
        let mut i = 1usize;
        let mut j = 0usize;
        let mut k = 624.max(key.len());
        while k > 0 {
            let prev = m.mt[i.saturating_sub(1)];
            m.mt[i] = (m.mt[i] ^ ((prev ^ (prev >> 30)).wrapping_mul(1664525)))
                .wrapping_add(key[j])
                .wrapping_add(j as u32);
            i = i.saturating_add(1);
            j = j.saturating_add(1);
            if i >= 624 {
                m.mt[0] = m.mt[623];
                i = 1;
            }
            if j >= key.len() {
                j = 0;
            }
            k = k.saturating_sub(1);
        }
        let mut k: usize = 623;
        while k > 0 {
            let prev = m.mt[i.saturating_sub(1)];
            m.mt[i] =
                (m.mt[i] ^ ((prev ^ (prev >> 30)).wrapping_mul(1566083941))).wrapping_sub(i as u32);
            i = i.saturating_add(1);
            if i >= 624 {
                m.mt[0] = m.mt[623];
                i = 1;
            }
            k = k.saturating_sub(1);
        }
        m.mt[0] = 0x8000_0000;
        m
    }

    fn init_genrand(&mut self, s: u32) {
        self.mt[0] = s;
        for i in 1..624 {
            self.mt[i] = 1812433253u32
                .wrapping_mul(self.mt[i.saturating_sub(1)] ^ (self.mt[i.saturating_sub(1)] >> 30))
                .wrapping_add(i as u32);
        }
        self.idx = 624;
    }

    fn next_u32(&mut self) -> u32 {
        if self.idx >= 624 {
            for i in 0..624 {
                let y = (self.mt[i] & 0x8000_0000)
                    | (self.mt[(i.saturating_add(1)) % 624] & 0x7fff_ffff);
                let mut next = self.mt[(i.saturating_add(397)) % 624] ^ (y >> 1);
                if y & 1 != 0 {
                    next ^= 0x9908_b0df;
                }
                self.mt[i] = next;
            }
            self.idx = 0;
        }
        let mut y = self.mt[self.idx];
        self.idx = self.idx.saturating_add(1);
        y ^= y >> 11;
        y ^= (y << 7) & 0x9d2c_5680;
        y ^= (y << 15) & 0xefc6_0000;
        y ^= y >> 18;
        y
    }

    fn getrandbits(&mut self, k: u32) -> u32 {
        if k == 0 {
            return 0;
        }
        self.next_u32() >> (32u32.saturating_sub(k))
    }

    fn randbelow(&mut self, n: usize) -> usize {
        let k = n.max(1).bit_width();
        loop {
            let r = self.getrandbits(k) as usize;
            if r < n {
                return r;
            }
        }
    }

    /// Python `random.sample(population, k)`。
    fn sample<T: Clone>(&mut self, population: &[T], k: usize) -> Vec<T> {
        let n = population.len();
        let k = k.min(n);
        let mut result: Vec<Option<T>> = vec![None; k];
        let mut setsize = 21usize;
        if k > 5 {
            let val = (k.saturating_mul(3)) as f64;
            setsize = setsize.saturating_add(4usize.pow((val.log(4.0)).ceil() as u32));
        }
        if n <= setsize {
            let mut pool: Vec<T> = population.to_vec();
            for (i, slot) in result.iter_mut().enumerate() {
                let j = self.randbelow(n.saturating_sub(i));
                *slot = Some(pool[j].clone());
                pool[j] = pool[n.saturating_sub(i).saturating_sub(1)].clone();
            }
        } else {
            let mut selected: HashSet<usize> = HashSet::new();
            for slot in &mut result {
                let mut j = self.randbelow(n);
                while selected.contains(&j) {
                    j = self.randbelow(n);
                }
                selected.insert(j);
                *slot = Some(population[j].clone());
            }
        }
        result.into_iter().map(|x| x.unwrap()).collect()
    }
}

// ── V1 页面清单派生 ────────────────────────────────────────────────────

fn derive_page_set(
    net: &mut NetClient,
) -> std::result::Result<(BTreeSet<String>, BTreeMap<String, usize>), String> {
    let mut queue: Vec<String> = NAMESPACES.iter().map(ToString::to_string).collect();
    let mut seen: Vec<String> = Vec::new();
    let mut pages: BTreeSet<String> = BTreeSet::new();
    let mut index_counts: BTreeMap<String, usize> = BTreeMap::new();
    let mut errors: Vec<String> = Vec::new();
    while let Some(current) = queue.first().cloned() {
        queue.remove(0);
        if seen.contains(&current) {
            continue;
        }
        seen.push(current.clone());
        let mut offsets_done: BTreeSet<usize> = BTreeSet::new();
        let mut todo: Vec<(String, Option<usize>)> = vec![(current.clone(), None)];
        while let Some((ns, offset)) = todo.first().cloned() {
            todo.remove(0);
            if let Some(off) = offset {
                if offsets_done.contains(&off) {
                    continue;
                }
                offsets_done.insert(off);
            }
            let mut url = format!("{DOKU}?do=index&idx={}", percent_encode_keep(&ns, ":"));
            if let Some(off) = offset {
                url.push_str(&format!("&s={off}"));
            }
            let (body, error) = net.fetch(&url);
            let Some(body) = body else {
                errors.push(format!(
                    "{}{}: {}",
                    ns,
                    offset.map_or_default(|o| format!("@{o}")),
                    error.unwrap_or_default()
                ));
                break;
            };
            let text = String::from_utf8_lossy(&body).to_string();
            let ids: Vec<String> = rx(r#"doku\.php\?id=([^"&'#]+)"#)
                .captures_iter(&text)
                .map(|c| percent_decode(&c[1]).trim().to_string())
                .collect();
            for item in &ids {
                if !item.is_empty() {
                    pages.insert(item.clone());
                }
            }
            *index_counts.entry(ns.clone()).or_insert(0) =
                (*index_counts.entry(ns.clone()).or_insert(0)).saturating_add(ids.len());
            for cap in rx(r#"idx=([^"&'>]+)"#).captures_iter(&text) {
                let sub = percent_decode(&cap[1]).trim().to_string();
                if !sub.is_empty()
                    && sub.contains(':')
                    && NAMESPACES.contains(&sub.split(':').next().unwrap_or(""))
                    && !seen.contains(&sub)
                    && !queue.contains(&sub)
                {
                    queue.push(sub);
                }
            }
            for cap in rx(r"(?:&amp;|&)s=(\d+)").captures_iter(&text) {
                let value: usize = cap[1].parse().unwrap_or(0);
                if !offsets_done.contains(&value) && !todo.iter().any(|(_, o)| *o == Some(value)) {
                    todo.push((ns.clone(), Some(value)));
                }
            }
        }
    }
    for p in TOP_PAGES {
        pages.insert(p.to_string());
    }
    if !errors.is_empty() {
        return Err(format!(
            "索引请求失败：{}",
            errors
                .iter()
                .take(5)
                .cloned()
                .collect::<Vec<_>>()
                .join("；")
        ));
    }
    Ok((pages, index_counts))
}

fn percent_encode_keep(s: &str, safe: &str) -> String {
    let mut out = String::new();
    for b in s.bytes() {
        if b.is_ascii_alphanumeric() || b"-._~".contains(&b) || safe.as_bytes().contains(&b) {
            out.push(b as char);
        } else {
            out.push_str(&format!("%{b:02X}"));
        }
    }
    out
}

// ── V1–V5 ────────────────────────���────────────────────────────────────

fn py_disp(v: Option<&Value>) -> String {
    match v {
        None | Some(Value::Null) => "None".to_string(),
        Some(Value::String(s)) => s.clone(),
        Some(Value::Bool(b)) => (if *b { "True" } else { "False" }).to_string(),
        Some(Value::Number(n)) => n.to_string(),
        Some(other) => other.to_string(),
    }
}

fn ns_key(v: Option<&Value>) -> String {
    match v {
        Some(Value::String(s)) => s.clone(),
        Some(Value::Null) | None => "None".to_string(),
        Some(other) => other.to_string(),
    }
}

fn check_v1(ctx: &mut VerifyContext) -> Check {
    let mut r = Check::new("V1", check_names("V1"));
    r.expected = "派生集合 == crawl_runs 基线 == pages(wiki)，逐命名空间计数一致".into();
    let runs = ctx.db.query(
        "SELECT run_id, scope_json, page_baseline FROM crawl_runs WHERE status LIKE 'completed%' OR status = 'running' ORDER BY COALESCE(finished_at, started_at) DESC LIMIT 1",
    ).unwrap_or_default();
    if runs.is_empty() {
        let total = ctx.db.table_count("pages").unwrap_or(0);
        r.actual = format!("crawl_runs 基线记录 0 条；pages 行 {total}");
        r.fail("库为空或缺 crawl_runs 基线（首轮抓取未完成），V1 无法成立");
        return r;
    }
    let row = &runs[0];
    let run_id = val_str(row.get("run_id").unwrap_or(&Value::Null));
    let scope_json = val_str(row.get("scope_json").unwrap_or(&Value::Null));
    let scope: Value = if let Ok(v) = serde_json::from_str(if scope_json.is_empty() {
        "{}"
    } else {
        &scope_json
    }) {
        v
    } else {
        r.fail(&format!(
            "crawl_runs.scope_json 不是合法 JSON（run={run_id}）"
        ));
        return r;
    };
    let wiki_rows = ctx
        .db
        .query("SELECT page_key, namespace, status FROM pages WHERE source_kind = 'wiki'")
        .unwrap_or_default();
    let mut keys: Vec<String> = wiki_rows
        .iter()
        .map(|x| val_str(x.get("page_key").unwrap_or(&Value::Null)))
        .collect();
    keys.sort();
    let baseline = scope.get("baseline").cloned();
    r.actual = format!(
        "wiki 页 {}；基线 {}（run={}）",
        keys.len(),
        py_disp(baseline.as_ref()),
        run_id
    );
    if keys.is_empty() {
        r.fail("pages 中 source_kind='wiki' 页面 0 条");
        return r;
    }
    if baseline.as_ref().map_or(-1, |b| v_i64(Some(b))) != keys.len() as i64 {
        r.fail(&format!(
            "基线页数 {} ≠ pages wiki 页数 {}",
            py_disp(baseline.as_ref()),
            keys.len()
        ));
    }
    let actual_sha = sha256_hex(keys.join("\n").as_bytes());
    let scope_sha = scope.get("page_set_sha256").cloned().unwrap_or(Value::Null);
    if val_str(&scope_sha) != actual_sha {
        r.fail(&format!(
            "页面集合 SHA-256 不符：基线 {}… 实测 {}…",
            py_disp(Some(&scope_sha))
                .chars()
                .take(16)
                .collect::<String>(),
            actual_sha.chars().take(16).collect::<String>()
        ));
    }
    let namespaces: Vec<String> = match scope.get("namespaces") {
        Some(Value::Array(a)) if !a.is_empty() => a.iter().map(val_str).collect(),
        _ => NAMESPACES.iter().map(ToString::to_string).collect(),
    };
    let mut expected_counts: BTreeMap<String, i64> = BTreeMap::new();
    if let Some(Value::Object(m)) = scope.get("namespace_counts") {
        for (k, v) in m {
            expected_counts.insert(k.clone(), v_i64(Some(v)));
        }
    }
    let mut computed: BTreeMap<String, i64> = BTreeMap::new();
    for row in &wiki_rows {
        let key = val_str(row.get("page_key").unwrap_or(&Value::Null));
        let ns = ns_key(row.get("namespace"));
        let want = namespace_of(&key, &namespaces);
        if ns != want {
            r.fail(&format!("命名空间归属不符：{key} 库内={ns} 期望={want}"));
        }
        let e = computed.entry(ns).or_insert(0);
        *e = e.saturating_add(1);
    }
    let all_keys: BTreeSet<String> = computed
        .keys()
        .chain(expected_counts.keys())
        .cloned()
        .collect();
    for ns in all_keys {
        let got = computed.get(&ns).copied().unwrap_or(0);
        let want = expected_counts.get(&ns).copied().unwrap_or(0);
        if got != want {
            r.fail(&format!("命名空间计数不符：{ns} 库内={got} 基线={want}"));
        }
    }
    if baseline.as_ref().map_or(-1, |b| v_i64(Some(b))) != BASELINE_EXPECTED {
        r.info(&format!(
            "基线 {} 与规格实测口径 {} 不同（仅披露）",
            py_disp(baseline.as_ref()),
            BASELINE_EXPECTED
        ));
    }
    if ctx.skip_network {
        r.skip("页面清单重派生 SKIP（--skip-network）；离线三方比对已完成");
        return r;
    }
    match derive_page_set(&mut ctx.net) {
        Err(exc) => {
            r.fail(&format!("索引派生失败：{exc}"));
            return r;
        }
        Ok((derived, index_counts)) => {
            r.note(&format!(
                "派生 {} 页；索引请求命名空间 {} 个",
                derived.len(),
                index_counts.len()
            ));
            let key_set: BTreeSet<String> = keys.iter().cloned().collect();
            let missing: Vec<String> = key_set.difference(&derived).cloned().collect();
            let extra: Vec<String> = derived.difference(&key_set).cloned().collect();
            if !missing.is_empty() {
                r.fail(&format!(
                    "库内有而派生无（消失页面）{} 个：{}",
                    missing.len(),
                    short_list(&missing, 20)
                ));
            }
            if !extra.is_empty() {
                r.fail(&format!(
                    "派生有而库内无（漏抓页面）{} 个：{}",
                    extra.len(),
                    short_list(&extra, 20)
                ));
            }
            if derived.len() as i64 != baseline.as_ref().map_or(-1, |b| v_i64(Some(b))) {
                r.fail(&format!(
                    "派生页数 {} ≠ 基线 {}（清单漂移，须重跑抓取并更新基线）",
                    derived.len(),
                    py_disp(baseline.as_ref())
                ));
            }
        }
    }
    r
}

fn check_v2(ctx: &mut VerifyContext) -> Check {
    let mut r = Check::new("V2", check_names("V2"));
    r.expected =
        "wiki 页 .wikitext／.md 存在非空；sha256_markdown 与 .md 一致；无 failed 页".into();
    let rows = ctx
        .db
        .query("SELECT page_key, source_kind, status, wikitext_path, md_path, sha256_markdown FROM pages ORDER BY page_key")
        .unwrap_or_default();
    let mut wiki_checked = 0usize;
    let mut external_checked = 0usize;
    for row in &rows {
        let key = val_str(row.get("page_key").unwrap_or(&Value::Null));
        let kind = val_str(row.get("source_kind").unwrap_or(&Value::Null));
        let status = val_str(row.get("status").unwrap_or(&Value::Null));
        let wikitext_rel = val_str(row.get("wikitext_path").unwrap_or(&Value::Null));
        let md_rel = val_str(row.get("md_path").unwrap_or(&Value::Null));
        let md_sha = val_str(row.get("sha256_markdown").unwrap_or(&Value::Null));
        if kind == "wiki" {
            if status == "failed" {
                r.fail(&format!("{key}: status=failed（无落盘，验证器不得放行）"));
                continue;
            }
            wiki_checked = wiki_checked.saturating_add(1);
            for (label, rel) in [("wikitext", &wikitext_rel), ("md", &md_rel)] {
                if rel.is_empty() {
                    r.fail(&format!("{key}: {label}_path 为空"));
                    continue;
                }
                let path = ctx.root.join(rel);
                if !path.is_file() {
                    r.fail(&format!("{key}: {label} 文件缺失（{rel}）"));
                } else if fs::metadata(&path).map_or(0, |m| m.len()) == 0 {
                    r.fail(&format!("{key}: {label} 文件为空（{rel}）"));
                }
            }
            if !md_rel.is_empty() && !md_sha.is_empty() {
                let path = ctx.root.join(&md_rel);
                if path.is_file() && sha256_hex(&fs::read(&path).unwrap_or_default()) != md_sha {
                    r.fail(&format!("{key}: sha256_markdown 与 .md 实测不符"));
                }
            }
        } else if status == "active" {
            external_checked = external_checked.saturating_add(1);
            if md_rel.is_empty() {
                r.fail(&format!("{key}: external active 页 md_path 为空"));
                continue;
            }
            let path = ctx.root.join(&md_rel);
            if !path.is_file() {
                r.fail(&format!("{key}: external .md 缺失（{md_rel}）"));
            } else if !md_sha.is_empty()
                && sha256_hex(&fs::read(&path).unwrap_or_default()) != md_sha
            {
                r.fail(&format!("{key}: sha256_markdown 与 .md 实测不符"));
            }
        } else if status == "needs_ocr_deferred"
            && !md_rel.is_empty()
            && !ctx.root.join(&md_rel).is_file()
        {
            r.fail(&format!(
                "{key}: needs_ocr_deferred 页 .md 缺失（{md_rel}）"
            ));
        }
    }
    r.actual = format!("已核 wiki 页 {wiki_checked}、active 外链页 {external_checked}");
    r
}

fn check_v3(ctx: &mut VerifyContext) -> Check {
    let mut r = Check::new("V3", check_names("V3"));
    r.expected = "每页 1 条 fulltext；char_count == len(content)；非空页有块；无 HTML 残留".into();
    let page_keys: BTreeSet<String> = ctx
        .db
        .query("SELECT page_key FROM pages")
        .unwrap_or_default()
        .iter()
        .map(|x| val_str(x.get("page_key").unwrap_or(&Value::Null)))
        .collect();
    let text_keys: BTreeSet<String> = ctx
        .db
        .query("SELECT page_key FROM fulltext")
        .unwrap_or_default()
        .iter()
        .map(|x| val_str(x.get("page_key").unwrap_or(&Value::Null)))
        .collect();
    let missing: Vec<String> = page_keys.difference(&text_keys).cloned().collect();
    let extra: Vec<String> = text_keys.difference(&page_keys).cloned().collect();
    if !missing.is_empty() {
        r.fail(&format!(
            "{} 页无 fulltext：{}",
            missing.len(),
            short_list(&missing, 20)
        ));
    }
    if !extra.is_empty() {
        r.fail(&format!(
            "{} 条 fulltext 无对应页面：{}",
            extra.len(),
            short_list(&extra, 20)
        ));
    }
    let mut bad_char: Vec<String> = Vec::new();
    let mut residue: Vec<String> = Vec::new();
    let fence = rx(r"(?ms)^[ \t]*```[^\n]*\n.*?^[ \t]*```[ \t]*$");
    let html_res = rx(
        r"(?i)</?(?:html|script|div|p|body|style|table|tr|td|th|a|span|meta|link|frame|frameset)\b[^>\n]{0,300}>",
    );
    for row in ctx
        .db
        .query("SELECT page_key, content, char_count, extraction_method FROM fulltext ORDER BY page_key")
        .unwrap_or_default()
    {
        let key = val_str(row.get("page_key").unwrap_or(&Value::Null));
        let body = val_str(row.get("content").unwrap_or(&Value::Null));
        let char_count = v_i64(row.get("char_count"));
        let method = val_str(row.get("extraction_method").unwrap_or(&Value::Null));
        if char_count != body.chars().count() as i64 {
            bad_char.push(format!("{key}（char_count={char_count} len={}）", body.chars().count()));
        }
        if method == "pdf-text" || method == "pdf-ocr" {
            continue;
        }
        let stripped = fence.replace_all(&body, "").to_string();
        let hits: Vec<String> = html_res.find_iter(&stripped).map(|m| m.as_str().to_string()).collect();
        if !hits.is_empty() {
            residue.push(format!("{key}（{}）", short_list(&hits, 3)));
        }
    }
    if !bad_char.is_empty() {
        r.fail(&format!(
            "char_count 与正文长度不符 {} 条：{}",
            bad_char.len(),
            short_list(&bad_char, 20)
        ));
    }
    if !residue.is_empty() {
        r.fail(&format!(
            "正文含 HTML 标签残留 {} 页：{}",
            residue.len(),
            short_list(&residue, 20)
        ));
    }
    let no_block = ctx
        .db
        .query("SELECT p.page_key FROM pages p JOIN fulltext f USING (page_key) WHERE p.status NOT IN ('failed', 'empty') AND length(f.content) > 0 AND NOT EXISTS (SELECT 1 FROM fulltext_blocks b WHERE b.page_key = p.page_key) ORDER BY p.page_key")
        .unwrap_or_default();
    if !no_block.is_empty() {
        let list: Vec<String> = no_block
            .iter()
            .map(|x| val_str(x.get("page_key").unwrap_or(&Value::Null)))
            .collect();
        r.fail(&format!(
            "{} 个非空页无 fulltext_blocks：{}",
            no_block.len(),
            short_list(&list, 20)
        ));
    }
    r.actual = format!(
        "页面 {}、fulltext {}、块覆盖缺 {}",
        page_keys.len(),
        text_keys.len(),
        no_block.len()
    );
    r
}

fn set_of_col(rows: &[Value], key: &str) -> BTreeSet<String> {
    rows.iter()
        .map(|r| val_str(r.get(key).unwrap_or(&Value::Null)))
        .collect()
}

fn check_v4(ctx: &mut VerifyContext) -> Check {
    let mut r = Check::new("V4", check_names("V4"));
    r.expected = "external 链接状态属于 {fetched, wayback, excluded, failed, needs_ocr_deferred} 且 URL 可追溯".into();
    let links = ctx
        .db
        .query("SELECT target_url, resolution_status FROM links WHERE target_kind = 'external' ORDER BY target_url")
        .unwrap_or_default();
    let mut bad_pairs: Vec<String> = Vec::new();
    let mut bad_status = 0usize;
    for row in &links {
        let url = val_str(row.get("target_url").unwrap_or(&Value::Null));
        let status = val_str(row.get("resolution_status").unwrap_or(&Value::Null));
        if !ALLOWED_LINK_STATUS.contains(&status.as_str()) {
            bad_status = bad_status.saturating_add(1);
            bad_pairs.push(format!("{url}→{status}"));
        }
    }
    let bad_pairs = unique_list(bad_pairs);
    if !bad_pairs.is_empty() {
        r.fail(&format!(
            "分辨率状态越界 {} 条：{}",
            bad_status,
            short_list(&bad_pairs, 20)
        ));
    }
    let external_urls = set_of_col(
        &ctx.db
            .query("SELECT canonical_url FROM pages WHERE source_kind = 'external'")
            .unwrap_or_default(),
        "canonical_url",
    );
    let excluded_urls = set_of_col(
        &ctx.db
            .query("SELECT url FROM excluded_items")
            .unwrap_or_default(),
        "url",
    );
    let failed_log_urls = set_of_col(
        &ctx.db.query("SELECT url FROM crawl_log WHERE url IS NOT NULL AND (error_type IS NOT NULL OR http_status >= 400)").unwrap_or_default(),
        "url",
    );
    let mut unresolved: Vec<String> = Vec::new();
    for row in &links {
        let url = val_str(row.get("target_url").unwrap_or(&Value::Null));
        if external_urls.contains(&url)
            || excluded_urls.contains(&url)
            || failed_log_urls.contains(&url)
        {
            continue;
        }
        let sql = format!(
            "SELECT 1 FROM crawl_log WHERE error_detail LIKE {} ESCAPE '\\\\' LIMIT 1",
            sql_str(&format!("%{}%", escape_like(&url)))
        );
        let hit = ctx.db.query(&sql).unwrap_or_default();
        if !hit.is_empty() {
            continue;
        }
        unresolved.push(url);
    }
    let unresolved = unique_list(unresolved);
    if !unresolved.is_empty() {
        r.fail(&format!(
            "未闭合外链 {} 条：{}",
            unresolved.len(),
            short_list(&unresolved, 20)
        ));
    }
    let mut status_counts: BTreeMap<String, usize> = BTreeMap::new();
    for row in &links {
        let status = val_str(row.get("resolution_status").unwrap_or(&Value::Null));
        let e = status_counts.entry(status).or_insert(0);
        *e = e.saturating_add(1);
    }
    let mut actual = format!(
        "外链 {} 条；状态分布 {}",
        links.len(),
        py_dict(&status_counts)
    );
    if !bad_pairs.is_empty() {
        actual.push_str(&format!("；越界示例 {}", short_list(&bad_pairs, 5)));
    }
    r.actual = actual;
    r
}

fn check_v5(ctx: &mut VerifyContext) -> Check {
    let mut r = Check::new("V5", check_names("V5"));
    r.expected = "四类重复计数均为 0".into();
    let queries: [(&str, &str); 4] = [
        (
            "page_key",
            "SELECT page_key, COUNT(*) FROM pages GROUP BY 1 HAVING COUNT(*) > 1",
        ),
        (
            "(page_key, block_index)",
            "SELECT page_key, block_index FROM fulltext_blocks GROUP BY 1, 2 HAVING COUNT(*) > 1",
        ),
        (
            "external 归一 URL",
            "SELECT canonical_url, COUNT(*) FROM pages WHERE source_kind = 'external' GROUP BY 1 HAVING COUNT(*) > 1",
        ),
        (
            "(page_key, converter)",
            "SELECT page_key, converter FROM conversions GROUP BY 1, 2 HAVING COUNT(*) > 1",
        ),
    ];
    let mut summary: Vec<String> = Vec::new();
    for (label, sql) in queries {
        let duplicates = ctx.db.query(sql).unwrap_or_default();
        summary.push(format!("{label}={}", duplicates.len()));
        if !duplicates.is_empty() {
            let firsts: Vec<String> = duplicates
                .iter()
                .map(|row| {
                    row.as_object()
                        .and_then(|m| m.values().next())
                        .map_or_default(|v| py_disp(Some(v)))
                })
                .collect();
            r.fail(&format!(
                "{label} 重复 {} 组：{}",
                duplicates.len(),
                short_list(&firsts, 20)
            ));
        }
    }
    r.actual = summary.join("；");
    r
}

fn sql_str(s: &str) -> String {
    format!("'{}'", s.replace('\'', "''"))
}

fn py_tuple(items: &[String]) -> String {
    if items.len() == 1 {
        format!("('{}',)", items[0].replace('\'', "\\'"))
    } else {
        format!(
            "({})",
            items
                .iter()
                .map(|s| format!("'{}'", s.replace('\'', "\\'")))
                .collect::<Vec<_>>()
                .join(", ")
        )
    }
}

fn py_dict(m: &BTreeMap<String, usize>) -> String {
    format!(
        "{{{}}}",
        m.iter()
            .map(|(k, v)| format!("'{}': {}", k.replace('\'', "\\'"), v))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

// ── V6–V12 ────────────────────────────────────────────────────────────

fn check_v6(ctx: &mut VerifyContext) -> Check {
    let mut r = Check::new("V6", check_names("V6"));
    r.expected = "wiki 抽样重取字节 SHA-256 == sha256_source；外链差异只记 INFO".into();
    if ctx.skip_network {
        r.skip("原文抽样重取 SKIP（--skip-network）");
        return r;
    }
    let wiki_rows = ctx
        .db
        .query("SELECT page_key, sha256_source FROM pages WHERE source_kind = 'wiki' AND status = 'active' AND sha256_source IS NOT NULL ORDER BY page_key")
        .unwrap_or_default();
    let mut rng = Mt::new(20261025);
    let wiki_sample = rng.sample(&wiki_rows, ctx.sample.min(wiki_rows.len()));
    let mut mismatched: Vec<String> = Vec::new();
    let mut failed: Vec<String> = Vec::new();
    for row in &wiki_sample {
        let key = val_str(row.get("page_key").unwrap_or(&Value::Null));
        let stored = val_str(row.get("sha256_source").unwrap_or(&Value::Null));
        let url = format!("{DOKU}?do=export_raw&id={}", percent_encode_keep(&key, ":"));
        let (body, error) = ctx.net.fetch(&url);
        match body {
            None => failed.push(format!("{key}: {}", error.unwrap_or_default())),
            Some(body) => {
                let actual = sha256_hex(&body);
                if actual != stored {
                    mismatched.push(format!(
                        "{key}: 库内 {}… 实测 {}…",
                        stored.chars().take(12).collect::<String>(),
                        actual.chars().take(12).collect::<String>()
                    ));
                }
            }
        }
    }
    if !mismatched.is_empty() {
        r.fail(&format!(
            "wiki 页原文哈希不符 {} 页：{}",
            mismatched.len(),
            short_list(&mismatched, 20)
        ));
    }
    if !failed.is_empty() {
        r.fail(&format!(
            "wiki 页重取失败（已重试 3 次）{} 页：{}",
            failed.len(),
            short_list(&failed, 20)
        ));
    }
    let external_rows = ctx
        .db
        .query("SELECT page_key, canonical_url, sha256_source, source_bytes FROM pages WHERE source_kind = 'external' AND status = 'active' AND sha256_source IS NOT NULL ORDER BY page_key")
        .unwrap_or_default();
    let external_sample = rng.sample(&external_rows, 10.min(external_rows.len()));
    let mut changed = 0usize;
    let mut skipped_large = 0usize;
    for row in &external_sample {
        let key = val_str(row.get("page_key").unwrap_or(&Value::Null));
        let url = val_str(row.get("canonical_url").unwrap_or(&Value::Null));
        let stored = val_str(row.get("sha256_source").unwrap_or(&Value::Null));
        let size = row.get("source_bytes").map(|v| v_i64(Some(v)));
        if let Some(sz) = size
            && sz > MAX_EXTERNAL_REFETCH_BYTES as i64
        {
            skipped_large = skipped_large.saturating_add(1);
            continue;
        }
        let (body, error) = ctx.net.fetch(&url);
        match body {
            None => failed.push(format!("{key}: {}", error.unwrap_or_default())),
            Some(body) => {
                if sha256_hex(&body) != stored {
                    changed = changed.saturating_add(1);
                    r.info(&format!("changed_since_crawl：{key}（{url}）"));
                }
            }
        }
    }
    if !failed.is_empty() {
        r.fail(&format!(
            "重取失败（已重试 3 次）{} 页：{}",
            failed.len(),
            short_list(&failed, 20)
        ));
    }
    r.actual = format!(
        "wiki 抽样 {}／外链抽样 {}；外链变化 {}、跳过大体量 {}",
        wiki_sample.len(),
        external_sample.len(),
        changed,
        skipped_large
    );
    r
}

type ConstraintList = Vec<(&'static str, Vec<&'static str>)>;

fn expected_constraints() -> Vec<(&'static str, ConstraintList)> {
    vec![
        (
            "pages",
            vec![("PRIMARY KEY", vec!["id"]), ("UNIQUE", vec!["page_key"])],
        ),
        (
            "fulltext",
            vec![("PRIMARY KEY", vec!["id"]), ("UNIQUE", vec!["page_key"])],
        ),
        (
            "fulltext_blocks",
            vec![
                ("PRIMARY KEY", vec!["id"]),
                ("UNIQUE", vec!["page_key", "block_index"]),
            ],
        ),
        (
            "links",
            vec![
                ("PRIMARY KEY", vec!["id"]),
                (
                    "UNIQUE",
                    vec!["source_page_key", "target_url", "target_kind"],
                ),
            ],
        ),
        (
            "excluded_items",
            vec![
                ("PRIMARY KEY", vec!["id"]),
                ("UNIQUE", vec!["url", "item_kind"]),
            ],
        ),
        (
            "conversions",
            vec![
                ("PRIMARY KEY", vec!["id"]),
                ("UNIQUE", vec!["page_key", "converter"]),
            ],
        ),
        ("crawl_runs", vec![("PRIMARY KEY", vec!["run_id"])]),
        ("crawl_log", vec![("PRIMARY KEY", vec!["id"])]),
        ("verification", vec![("PRIMARY KEY", vec!["id"])]),
        ("schema_meta", vec![("PRIMARY KEY", vec!["key"])]),
        ("update_log", vec![("PRIMARY KEY", vec!["id"])]),
    ]
}

fn check_v7(ctx: &mut VerifyContext, repo: &Path) -> Check {
    let mut r = Check::new("V7", check_names("V7"));
    let version = crate::duck::cli_version().unwrap_or_default();
    let baseline = rx(r"duckdb==([0-9]+\.[0-9]+\.[0-9]+)")
        .captures(
            &fs::read_to_string(
                repo.join("00-编纂规则与格式规范/01-规则/脚本与命令/duckdb-version-baseline.txt"),
            )
            .unwrap_or_default(),
        )
        .map_or_default(|c| c[1].to_string());
    r.expected = format!(
        "duckdb {baseline}；存储 {STORAGE_REQUIRED}+；基表 11、视图 1；主键与唯一约束齐备；无 BLOB"
    );
    if !baseline.is_empty() && version != baseline {
        r.fail(&format!("duckdb 运行时 {version} ≠ {baseline}"));
    }
    let mut storage_versions: Vec<String> = Vec::new();
    for row in ctx
        .db
        .query("SELECT tags FROM duckdb_databases()")
        .unwrap_or_default()
    {
        match row.get("tags") {
            Some(Value::Object(m)) => {
                if let Some(Value::String(v)) = m.get("storage_version") {
                    storage_versions.push(v.clone());
                }
            }
            Some(Value::String(sv)) => {
                if let Some(pos) = sv.find("storage_version") {
                    let rest = &sv[pos..];
                    if let Some(eq) = rest.find('=') {
                        let val: String = rest[eq.saturating_add(1)..]
                            .chars()
                            .take_while(|c| *c != ',' && *c != '}' && *c != ']')
                            .collect();
                        storage_versions.push(
                            val.trim_matches(|c| c == '\'' || c == '"' || c == ' ')
                                .to_string(),
                        );
                    }
                }
            }
            _ => {}
        }
    }
    if !storage_versions
        .iter()
        .any(|v| v.starts_with(STORAGE_REQUIRED))
    {
        r.fail(&format!(
            "存储版本未达 {STORAGE_REQUIRED}：{}",
            if storage_versions.is_empty() {
                "（空）".to_string()
            } else {
                py_list(&storage_versions)
            }
        ));
    }
    let tables: Vec<String> = ctx
        .db
        .query("SELECT table_name FROM information_schema.tables WHERE table_schema = 'main' AND table_type = 'BASE TABLE' ORDER BY table_name")
        .unwrap_or_default()
        .iter()
        .map(|x| val_str(x.get("table_name").unwrap_or(&Value::Null)))
        .collect();
    let views: Vec<String> = ctx
        .db
        .query("SELECT table_name FROM information_schema.tables WHERE table_schema = 'main' AND table_type = 'VIEW' ORDER BY table_name")
        .unwrap_or_default()
        .iter()
        .map(|x| val_str(x.get("table_name").unwrap_or(&Value::Null)))
        .collect();
    if tables.len() != EXPECTED_TABLES.len() {
        r.fail(&format!(
            "基表 {} 张 ≠ {}：{}",
            tables.len(),
            EXPECTED_TABLES.len(),
            py_list(&tables)
        ));
    }
    let ts: BTreeSet<String> = tables.iter().cloned().collect();
    let es: BTreeSet<String> = EXPECTED_TABLES.iter().map(ToString::to_string).collect();
    if ts != es {
        r.fail(&format!(
            "基表名单不符：缺 {}；多 {}",
            short_list(&es.difference(&ts).cloned().collect::<Vec<_>>(), 20),
            short_list(&ts.difference(&es).cloned().collect::<Vec<_>>(), 20)
        ));
    }
    if views
        != EXPECTED_VIEWS
            .iter()
            .map(ToString::to_string)
            .collect::<Vec<_>>()
    {
        r.fail(&format!("视图名单不符：{}", py_list(&views)));
    }
    let mut actual_constraints: BTreeMap<String, BTreeSet<(String, Vec<String>)>> = BTreeMap::new();
    for row in ctx
        .db
        .query("SELECT table_name, constraint_type, constraint_column_names FROM duckdb_constraints() WHERE schema_name = 'main' AND constraint_type IN ('PRIMARY KEY', 'UNIQUE')")
        .unwrap_or_default()
    {
        let table = val_str(row.get("table_name").unwrap_or(&Value::Null));
        let ctype = val_str(row.get("constraint_type").unwrap_or(&Value::Null));
        let cols: Vec<String> = match row.get("constraint_column_names") {
            Some(Value::Array(a)) => a.iter().map(val_str).collect(),
            _ => Vec::new(),
        };
        actual_constraints.entry(table).or_default().insert((ctype, cols));
    }
    let mut missing_constraints: Vec<String> = Vec::new();
    for (table, wanted) in expected_constraints() {
        for (ctype, columns) in wanted {
            let key = (
                ctype.to_string(),
                columns.iter().map(ToString::to_string).collect::<Vec<_>>(),
            );
            if !actual_constraints
                .get(table)
                .is_some_and(|s| s.contains(&key))
            {
                missing_constraints.push(format!("{table}.{ctype}{}", py_tuple(&key.1)));
            }
        }
    }
    if !missing_constraints.is_empty() {
        r.fail(&format!(
            "约束缺失：{}",
            short_list(&missing_constraints, 20)
        ));
    }
    let blob_columns = ctx
        .db
        .query("SELECT table_name, column_name, data_type FROM information_schema.columns WHERE data_type ILIKE '%blob%'")
        .unwrap_or_default();
    if !blob_columns.is_empty() {
        let list: Vec<String> = blob_columns
            .iter()
            .map(|x| {
                format!(
                    "{}.{}",
                    val_str(x.get("table_name").unwrap_or(&Value::Null)),
                    val_str(x.get("column_name").unwrap_or(&Value::Null))
                )
            })
            .collect();
        r.fail(&format!("存在 BLOB 列：{}", short_list(&list, 20)));
    }
    r.actual = format!(
        "duckdb {}；存储 {}；基表 {}、视图 {}；BLOB 列 {}",
        version,
        py_list(&storage_versions),
        tables.len(),
        views.len(),
        blob_columns.len()
    );
    r
}

fn parquet_count(dir: &Path) -> usize {
    fs::read_dir(dir).map_or(0, |rd| {
        rd.filter_map(std::result::Result::ok)
            .filter(|e| e.path().extension().and_then(|s| s.to_str()) == Some("parquet"))
            .count()
    })
}

fn duck_export(db: &Db, dir: &Path) -> Result<(), String> {
    let target = dir.to_string_lossy().replace('\\', "/").replace('\'', "''");
    db.exec(&format!("EXPORT DATABASE '{target}' (FORMAT PARQUET)"))
}

fn duck_import(db: &Db, dir: &Path) -> Result<(), String> {
    let target = dir.to_string_lossy().replace('\\', "/").replace('\'', "''");
    db.exec(&format!("IMPORT DATABASE '{target}'"))
}

fn check_v8(ctx: &mut VerifyContext) -> Check {
    let mut r = Check::new("V8", check_names("V8"));
    r.expected = "EXPORT → IMPORT 后 11 表行数逐一相等".into();
    let work = ctx.new_tempdir("v8");
    let export_dir = work.join("export");
    let _ = fs::create_dir_all(&export_dir);
    let import_db = work.join("import.duckdb");
    let mut exported = 0usize;
    let mut compared = 0usize;
    if let Err(e) = duck_export(ctx.db, &export_dir) {
        r.fail(&format!("EXPORT／IMPORT 失败：{e}"))
    } else {
        exported = parquet_count(&export_dir);
        let imported = Db {
            path: import_db.clone(),
        };
        match duck_import(&imported, &export_dir) {
            Err(e) => r.fail(&format!("EXPORT／IMPORT 失败：{e}")),
            Ok(()) => {
                for table in EXPECTED_TABLES {
                    let before = ctx.db.table_count(table).unwrap_or(0);
                    let after = imported.table_count(table).unwrap_or(0);
                    compared = compared.saturating_add(1);
                    if before != after {
                        r.fail(&format!("{table} 行数不符：主库 {before}／导入 {after}"));
                    }
                }
            }
        }
    }
    let _ = fs::remove_dir_all(&work);
    r.actual = format!("导出 parquet {exported} 个；比对表 {compared} 张");
    r
}

fn check_v9(ctx: &mut VerifyContext, repo: &Path) -> Check {
    let mut r = Check::new("V9", check_names("V9"));
    r.expected =
        "二跑后 pages／fulltext／fulltext_blocks／links／conversions 行数与 page_key 集合不变"
            .into();
    if ctx.skip_network {
        r.skip("幂等二跑 SKIP（--skip-network）");
        return r;
    }
    let crawl_script = repo.join("00-编纂规则与格式规范/01-规则/脚本与命令/tuhs_wiki_crawl.py");
    if !crawl_script.is_file() {
        r.fail(&format!("抓取器不存在：{}", crawl_script.display()));
        return r;
    }
    let incomplete = ctx
        .db
        .query("SELECT COUNT(*) FROM pages WHERE source_kind = 'wiki' AND (status <> 'active' OR md_path IS NULL)")
        .unwrap_or_default()
        .first()
        .and_then(|x| x.as_object())
        .and_then(|m| m.values().next())
        .map_or(0, |v| v_i64(Some(v)));
    if incomplete > 0 {
        r.skip(&format!(
            "存在 {incomplete} 个非 active 或缺 md_path 的 wiki 页，幂等二跑前置不成立（先修 V2）"
        ));
        return r;
    }
    let rows = ctx
        .db
        .query("SELECT page_key, md_path FROM pages WHERE source_kind = 'wiki' AND md_path IS NOT NULL")
        .unwrap_or_default();
    let missing_md: Vec<String> = rows
        .iter()
        .filter(|x| {
            let rel = val_str(x.get("md_path").unwrap_or(&Value::Null));
            !ctx.root.join(rel).is_file()
        })
        .map(|x| val_str(x.get("page_key").unwrap_or(&Value::Null)))
        .collect();
    if !missing_md.is_empty() {
        r.skip(&format!(
            "{} 个 wiki 页 .md 缺失，幂等二跑会改写真实语料，跳过",
            missing_md.len()
        ));
        return r;
    }
    let scope_row = ctx.db.query(
        "SELECT scope_json FROM crawl_runs WHERE status LIKE 'completed%' OR status = 'running' ORDER BY COALESCE(finished_at, started_at) DESC LIMIT 1",
    ).unwrap_or_default();
    let mut baseline: i64 = 0;
    if let Some(row) = scope_row.first()
        && let Ok(v) =
            serde_json::from_str::<Value>(&val_str(row.get("scope_json").unwrap_or(&Value::Null)))
    {
        baseline = v.get("baseline").map_or(0, |b| v_i64(Some(b)));
    }
    let wiki_count = ctx
        .db
        .query("SELECT COUNT(*) FROM pages WHERE source_kind = 'wiki'")
        .unwrap_or_default()
        .first()
        .and_then(|x| x.as_object())
        .and_then(|m| m.values().next())
        .map_or(0, |v| v_i64(Some(v)));
    if baseline <= 0 || wiki_count != baseline {
        r.skip(&format!(
            "库内 wiki 页 {wiki_count} ≠ 基线 {}，未完成全量抓取；二跑会补抓缺失页并改写语料，故跳过",
            if baseline == 0 { "（缺）".to_string() } else { baseline.to_string() }
        ));
        return r;
    }
    let before_counts: Vec<(&str, usize)> = COUNT_TABLES
        .iter()
        .map(|t| (*t, ctx.db.table_count(t).unwrap_or(0)))
        .collect();
    let before_keys: BTreeSet<String> = ctx
        .db
        .query("SELECT page_key FROM pages")
        .unwrap_or_default()
        .iter()
        .map(|x| val_str(x.get("page_key").unwrap_or(&Value::Null)))
        .collect();
    let work = ctx.new_tempdir("v9");
    let temp_db = work.join("tuhs_wiki.duckdb");
    let export_dir = work.join("export");
    let _ = fs::create_dir_all(&export_dir);
    let mut early_fail: Option<String> = None;
    if let Err(e) = duck_export(ctx.db, &export_dir) {
        early_fail = Some(format!("幂等二跑异常：{e}"));
    }
    if early_fail.is_none() {
        let copied = Db {
            path: temp_db.clone(),
        };
        if let Err(e) = duck_import(&copied, &export_dir) {
            early_fail = Some(format!("幂等二跑异常：{e}"));
        }
    }
    let _ = fs::remove_dir_all(&export_dir);
    if let Some(msg) = early_fail {
        r.fail(&msg);
        let _ = fs::remove_dir_all(&work);
        return r;
    }
    let command = Command::new("python")
        .arg("-X")
        .arg("utf8")
        .arg(&crawl_script)
        .arg("--db")
        .arg(&temp_db)
        .arg("--root")
        .arg(&ctx.root)
        .arg("--wiki-only")
        .arg("--resume")
        .output();
    let outp = match command {
        Ok(o) => o,
        Err(e) => {
            r.fail(&format!("幂等二跑异常：{e}"));
            let _ = fs::remove_dir_all(&work);
            return r;
        }
    };
    if !outp.status.success() {
        let text = format!(
            "{}{}",
            String::from_utf8_lossy(&outp.stderr),
            String::from_utf8_lossy(&outp.stdout)
        );
        let tail: Vec<String> = text
            .trim()
            .split('\n')
            .collect::<Vec<_>>()
            .iter()
            .rev()
            .take(6)
            .map(ToString::to_string)
            .collect::<Vec<_>>()
            .into_iter()
            .rev()
            .collect();
        r.fail(&format!(
            "抓取器二跑退出码 {}：{}",
            outp.status.code().unwrap_or(-1),
            tail.join("；")
        ));
        let _ = fs::remove_dir_all(&work);
        return r;
    }
    let verify_db = Db {
        path: temp_db.clone(),
    };
    for (table, before) in &before_counts {
        let after = verify_db.table_count(table).unwrap_or(0);
        if after != *before {
            r.fail(&format!("{table} 行数变化：{before} → {after}"));
        }
    }
    let after_keys: BTreeSet<String> = verify_db
        .query("SELECT page_key FROM pages")
        .unwrap_or_default()
        .iter()
        .map(|x| val_str(x.get("page_key").unwrap_or(&Value::Null)))
        .collect();
    if after_keys != before_keys {
        let added: Vec<String> = after_keys.difference(&before_keys).cloned().collect();
        let removed: Vec<String> = before_keys.difference(&after_keys).cloned().collect();
        r.fail(&format!(
            "page_key 集合变化：新增 {}；消失 {}",
            short_list(&added, 20),
            short_list(&removed, 20)
        ));
    }
    let stdout = String::from_utf8_lossy(&outp.stdout);
    let last = stdout.trim().split('\n').next_back().unwrap_or("");
    r.note(&format!("二跑输出末行：{}", py_list(&[last.to_string()])));
    let _ = fs::remove_dir_all(&work);
    r.actual = format!(
        "行数 {}",
        COUNT_TABLES
            .iter()
            .map(|t| format!("{}={}", t, ctx.db.table_count(t).unwrap_or(0)))
            .collect::<Vec<_>>()
            .join("／")
    );
    r
}

fn check_v10(ctx: &mut VerifyContext) -> Check {
    let mut r = Check::new("V10", check_names("V10"));
    r.expected =
        "语料目录只允许 .md／.wikitext（raw/media 明示图片与库文件除外）；魔数扫描为零".into();
    if !ctx.root.is_dir() {
        r.fail(&format!("语料目录不存在：{}", ctx.root.display()));
        return r;
    }
    let mut violations: Vec<String> = Vec::new();
    let mut magic_hits: Vec<String> = Vec::new();
    let mut ext_counts: BTreeMap<String, usize> = BTreeMap::new();
    let mut inspected = 0usize;
    let mut files: Vec<PathBuf> = Vec::new();
    collect_files(&ctx.root, &mut files);
    files.sort();
    for path in files {
        if !path.is_file() {
            continue;
        }
        let relative = path
            .strip_prefix(&ctx.root)
            .map_or_default(|x| x.to_string_lossy().replace('\\', "/"));
        let name = path.file_name().and_then(|n| n.to_str()).unwrap_or("");
        if name.starts_with("tuhs_wiki.duckdb") {
            continue;
        }
        inspected = inspected.saturating_add(1);
        let suffix = path
            .extension()
            .and_then(|s| s.to_str())
            .unwrap_or("")
            .to_lowercase();
        *ext_counts
            .entry(if suffix.is_empty() {
                "（无扩展名）".to_string()
            } else {
                format!(".{suffix}")
            })
            .or_insert(0) = (*ext_counts
            .entry(if suffix.is_empty() {
                "（无扩展名）".to_string()
            } else {
                format!(".{suffix}")
            })
            .or_insert(0))
        .saturating_add(1);
        let allowed = ALLOWED_TEXT_EXT.contains(&suffix.as_str())
            || (IMAGE_EXT.contains(&suffix.as_str()) && relative.contains("raw/media"));
        if !allowed {
            violations.push(format!("扩展名不允许：{relative}"));
        }
        if let Ok(head) = fs::read(&path) {
            let head = &head[..head.len().min(16)];
            for (magic, kind) in MAGIC_SIGNATURES {
                if head.starts_with(magic) {
                    magic_hits.push(format!("{relative}（{kind}）"));
                    break;
                }
            }
        }
    }
    if !violations.is_empty() {
        r.fail(&format!(
            "非文本文件 {} 个：{}",
            violations.len(),
            short_list(&violations, 20)
        ));
    }
    if !magic_hits.is_empty() {
        r.fail(&format!(
            "文件头魔数命中 {} 个：{}",
            magic_hits.len(),
            short_list(&magic_hits, 20)
        ));
    }
    let counts: BTreeMap<String, usize> = ext_counts;
    r.actual = format!(
        "扫描文件 {inspected} 个；扩展名分布 {}",
        counts
            .iter()
            .map(|(k, v)| format!("'{k}': {v}"))
            .collect::<Vec<_>>()
            .join(", ")
            .pipe(|s| format!("{{{s}}}"))
    );
    r
}

trait Pipe: Sized {
    fn pipe<R>(self, f: impl FnOnce(Self) -> R) -> R {
        f(self)
    }
}
impl<T> Pipe for T {}

fn collect_files(dir: &Path, out: &mut Vec<PathBuf>) {
    if let Ok(rd) = fs::read_dir(dir) {
        for e in rd.filter_map(std::result::Result::ok) {
            let p = e.path();
            if p.is_dir() {
                collect_files(&p, out);
            } else {
                out.push(p);
            }
        }
    }
}

fn check_v11(ctx: &mut VerifyContext) -> Check {
    let mut r = Check::new("V11", check_names("V11"));
    r.expected =
        "抽样页 标题／链接／代码块差异为 0；表格行数 wiki 为 0、外链 HTML 按 ±20% 容差（Markdown 无法表达嵌套表／rowspan）".into();
    let rows = ctx
        .db
        .query("SELECT page_key, source_kind, wikitext_path, md_path, canonical_url, content_type FROM pages WHERE status = 'active' AND md_path IS NOT NULL ORDER BY page_key")
        .unwrap_or_default();
    if rows.is_empty() {
        r.fail("无 active 且已落盘 .md 的页面可抽样");
        return r;
    }
    let mut rng = Mt::new(20261025 + 11);
    let sample = rng.sample(&rows, ctx.sample.min(rows.len()));
    let mut wiki_compared = 0usize;
    let mut external_compared = 0usize;
    let mut external_skipped = 0usize;
    let mut diffs: Vec<String> = Vec::new();
    let fields = ["headings", "links", "code_blocks", "table_rows"];
    for row in &sample {
        let key = val_str(row.get("page_key").unwrap_or(&Value::Null));
        let kind = val_str(row.get("source_kind").unwrap_or(&Value::Null));
        let wikitext_rel = val_str(row.get("wikitext_path").unwrap_or(&Value::Null));
        let md_rel = val_str(row.get("md_path").unwrap_or(&Value::Null));
        let canonical_url = val_str(row.get("canonical_url").unwrap_or(&Value::Null));
        let content_type = val_str(row.get("content_type").unwrap_or(&Value::Null));
        let md_path = ctx.root.join(&md_rel);
        if !md_path.is_file() {
            diffs.push(format!("{key}: .md 缺失，无法比对"));
            continue;
        }
        let target = read_text(&md_path);
        let source_counts: BTreeMap<&'static str, usize>;
        if kind == "wiki" {
            if wikitext_rel.is_empty() || !ctx.root.join(&wikitext_rel).is_file() {
                diffs.push(format!("{key}: .wikitext 缺失，无法比对"));
                continue;
            }
            source_counts = wikitext_structure(&read_text(&ctx.root.join(&wikitext_rel)));
            wiki_compared = wiki_compared.saturating_add(1);
        } else {
            if ctx.skip_network {
                external_skipped = external_skipped.saturating_add(1);
                continue;
            }
            let ctype = content_type.to_lowercase();
            if !ctype.contains("html") {
                external_skipped = external_skipped.saturating_add(1);
                continue;
            }
            let (body, error) = ctx.net.fetch(&canonical_url);
            match body {
                None => {
                    diffs.push(format!(
                        "{key}: 源站重取失败（{}）",
                        error.unwrap_or_default()
                    ));
                    continue;
                }
                Some(body) => {
                    source_counts = html_structure(&String::from_utf8_lossy(&body));
                    external_compared = external_compared.saturating_add(1);
                }
            }
        }
        let md_counts = md_structure(&target);
        for field in fields {
            let src = *source_counts.get(field).unwrap_or(&0);
            let dst = *md_counts.get(field).unwrap_or(&0);
            if src == dst {
                continue;
            }
            if field == "table_rows"
                && kind == "external"
                && ((dst as i64).saturating_sub(src as i64)).abs()
                    <= std::cmp::max(2, (src as f64 * 0.2) as i64)
            {
                {
                    r.info(&format!(
                        "{key}: table_rows 源={src} md={dst}（Markdown 表格限制，容差内）"
                    ));
                    continue;
                }
            }
            if field == "headings"
                && kind == "external"
                && src > 0
                && dst == 0
                && md_counts.get("table_rows").copied().unwrap_or(0) > 0
            {
                r.info(&format!(
                    "{key}: headings 源={src} md=0（布局表折叠为单元格，标题层级未保留）"
                ));
                continue;
            }
            diffs.push(format!("{key}: {field} 源={src} md={dst}"));
        }
    }
    if !diffs.is_empty() {
        r.fail(&format!(
            "结构计数差异 {} 处：{}",
            diffs.len(),
            short_list(&diffs, 20)
        ));
    }
    if external_skipped > 0 {
        r.info(&format!(
            "外链页 {external_skipped} 个未比对{}",
            if ctx.skip_network {
                "（--skip-network）"
            } else {
                "（非 HTML／重取不可用）"
            }
        ));
    }
    r.actual = format!(
        "抽样 {} 页；wiki 比对 {}、外链比对 {}、外链跳过 {}",
        sample.len(),
        wiki_compared,
        external_compared,
        external_skipped
    );
    r
}

fn check_v12(ctx: &mut VerifyContext) -> Check {
    let mut r = Check::new("V12", check_names("V12"));
    r.expected =
        "每页有 conversions 行；converter_version 与 schema_meta 一致；md_sha256 与文件一致".into();
    let meta = match ctx
        .db
        .query("SELECT value FROM schema_meta WHERE key = 'converter_version'")
    {
        Ok(v) => v,
        Err(e) => {
            r.expected = "判据正常执行".into();
            r.actual = e;
            r.fail("判据执行异常（已转 FAIL，未中断整轮）");
            return r;
        }
    };
    let expected_version = meta
        .first()
        .map_or_default(|x| val_str(x.get("value").unwrap_or(&Value::Null)));
    let expected_version = if expected_version.is_empty() {
        CONVERTER_VERSION_FALLBACK.to_string()
    } else {
        expected_version
    };
    if meta.is_empty() {
        r.fail("schema_meta 缺 converter_version 键");
    } else {
        r.note(&format!("schema_meta.converter_version={expected_version}"));
    }
    let mut pages: BTreeMap<String, (String, String, String)> = BTreeMap::new();
    for row in ctx
        .db
        .query("SELECT page_key, status, md_path, sha256_markdown FROM pages")
        .unwrap_or_default()
    {
        pages.insert(
            val_str(row.get("page_key").unwrap_or(&Value::Null)),
            (
                val_str(row.get("status").unwrap_or(&Value::Null)),
                val_str(row.get("md_path").unwrap_or(&Value::Null)),
                val_str(row.get("sha256_markdown").unwrap_or(&Value::Null)),
            ),
        );
    }
    let conversions = ctx
        .db
        .query("SELECT page_key, converter, converter_version, md_sha256 FROM conversions ORDER BY page_key")
        .unwrap_or_default();
    let covered: BTreeSet<String> = conversions
        .iter()
        .map(|x| val_str(x.get("page_key").unwrap_or(&Value::Null)))
        .collect();
    let page_keys: BTreeSet<String> = pages.keys().cloned().collect();
    let missing: Vec<String> = page_keys.difference(&covered).cloned().collect();
    if !missing.is_empty() {
        r.fail(&format!(
            "{} 页无 conversions 行：{}",
            missing.len(),
            short_list(&missing, 20)
        ));
    }
    let mut bad_version: Vec<String> = Vec::new();
    let mut bad_hash: Vec<String> = Vec::new();
    let mut unchecked = 0usize;
    for row in &conversions {
        let key = val_str(row.get("page_key").unwrap_or(&Value::Null));
        let converter = val_str(row.get("converter").unwrap_or(&Value::Null));
        let version = val_str(row.get("converter_version").unwrap_or(&Value::Null));
        let md_sha = row.get("md_sha256").cloned().unwrap_or(Value::Null);
        if version != expected_version {
            bad_version.push(format!("{key}／{converter}={version}"));
        }
        let (status, md_rel, sha) =
            pages
                .get(&key)
                .cloned()
                .unwrap_or((String::new(), String::new(), String::new()));
        if md_sha.is_null() {
            if status == "active" {
                bad_hash.push(format!("{key}: active 页 md_sha256 为空"));
            } else {
                unchecked = unchecked.saturating_add(1);
            }
            continue;
        }
        if md_rel.is_empty() {
            bad_hash.push(format!("{key}: md_path 为空"));
            continue;
        }
        let path = ctx.root.join(&md_rel);
        if !path.is_file() {
            bad_hash.push(format!("{key}: .md 缺失（{md_rel}）"));
            continue;
        }
        if sha256_hex(&fs::read(&path).unwrap_or_default()) != val_str(&md_sha) {
            bad_hash.push(format!("{key}: md_sha256 与 .md 实测不符"));
        }
        let _ = sha;
    }
    if !bad_version.is_empty() {
        r.fail(&format!(
            "converter_version 不符 {} 条：{}",
            bad_version.len(),
            short_list(&bad_version, 20)
        ));
    }
    if !bad_hash.is_empty() {
        r.fail(&format!(
            "md_sha256 校验失败 {} 条：{}",
            bad_hash.len(),
            short_list(&bad_hash, 20)
        ));
    }
    r.actual = format!(
        "页面 {}、conversions {}；覆盖缺 {}、版本不符 {}、哈希不符 {}、无哈希记录 {}",
        pages.len(),
        conversions.len(),
        missing.len(),
        bad_version.len(),
        bad_hash.len(),
        unchecked
    );
    r
}

// ── 运行与写库 ────────────────────────────────────────────────────────

fn run_all(
    ctx: &mut VerifyContext,
    repo: &Path,
    only: Option<&[&str]>,
    verbose: bool,
) -> Vec<Check> {
    let ids = [
        "V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8", "V9", "V10", "V11", "V12",
    ];
    let mut results: Vec<Check> = Vec::new();
    for id in ids {
        if let Some(o) = only
            && !o.contains(&id)
        {
            continue;
        }
        let prev_hook = std::panic::take_hook();
        std::panic::set_hook(Box::new(|_| {}));
        let res = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| match id {
            "V1" => check_v1(ctx),
            "V2" => check_v2(ctx),
            "V3" => check_v3(ctx),
            "V4" => check_v4(ctx),
            "V5" => check_v5(ctx),
            "V6" => check_v6(ctx),
            "V7" => check_v7(ctx, repo),
            "V8" => check_v8(ctx),
            "V9" => check_v9(ctx, repo),
            "V10" => check_v10(ctx),
            "V11" => check_v11(ctx),
            _ => check_v12(ctx),
        }));
        std::panic::set_hook(prev_hook);
        let result = match res {
            Ok(r) => r,
            Err(payload) => {
                let msg = payload
                    .downcast_ref::<&str>()
                    .map(ToString::to_string)
                    .or_else(|| payload.downcast_ref::<String>().cloned())
                    .unwrap_or_default();
                let mut r = Check::new(id, check_names(id));
                r.expected = "判据正常执行".into();
                r.actual = format!("panic: {msg}");
                r.fail("判据执行异常（已转 FAIL，未中断整轮）");
                r
            }
        };
        print_result(&result, verbose, 30);
        results.push(result);
    }
    results
}

fn write_verification(
    db: &Db,
    round_name: &str,
    results: &[Check],
    run_id: &str,
) -> Result<usize, String> {
    let exists = db
        .query("SELECT 1 FROM information_schema.tables WHERE table_schema = 'main' AND table_name = 'verification'")
        .unwrap_or_default();
    if exists.is_empty() {
        say!("[warn] 库内无 verification 表，跳过结果写入");
        return Ok(0);
    }
    let mut seq = db
        .query("SELECT COALESCE(MAX(id), 0) FROM verification")
        .unwrap_or_default()
        .first()
        .and_then(|x| x.as_object())
        .and_then(|m| m.values().next())
        .map_or(0, |v| v_i64(Some(v)));
    let mut written = 0usize;
    for result in results {
        db.exec(&format!(
            "DELETE FROM verification WHERE round = {} AND check_id = {}",
            sql_str(round_name),
            sql_str(&result.check_id)
        ))?;
        seq = seq.saturating_add(1);
        let passed = match result.status.as_str() {
            "PASS" => "TRUE",
            "FAIL" => "FALSE",
            _ => "NULL",
        };
        let detail_text = result.lines.join("\n");
        let detail = if detail_text.is_empty() {
            "NULL".to_string()
        } else {
            sql_str(&clip(&detail_text, 4000))
        };
        db.exec(&format!(
            "INSERT INTO verification (id, run_id, round, check_id, check_name, expected, actual, passed, detail, verified_at) VALUES ({}, {}, {}, {}, {}, {}, {}, {}, {}, {})",
            seq,
            sql_str(run_id),
            sql_str(round_name),
            sql_str(&result.check_id),
            sql_str(&result.name),
            sql_str(&clip(&result.expected, 500)),
            sql_str(&clip(&result.actual, 500)),
            passed,
            detail,
            sql_str(&now_iso())
        ))?;
        written = written.saturating_add(1);
    }
    Ok(written)
}

fn latest_run_id(db: &Db) -> String {
    db.query(
        "SELECT run_id FROM crawl_runs ORDER BY COALESCE(finished_at, started_at) DESC LIMIT 1",
    )
    .unwrap_or_default()
    .first()
    .map(|x| val_str(x.get("run_id").unwrap_or(&Value::Null)))
    .filter(|s| !s.is_empty())
    .unwrap_or_else(|| format!("verify-{}", chrono::Local::now().format("%Y%m%dT%H%M%S")))
}

// ── 自检（离线）：正常夹具与六类缺陷 ──────────────────────────────────

const FIXTURE_WT_TESTER: &str = "====== Tester ======

Paragraph with [[https://example.org/paper|link]].

  * item

<code text>
code
</code>

^ H ^ V ^
| a | 1 |
";
const FIXTURE_MD_TESTER: &str = "# Tester

Paragraph with [link](https://example.org/paper).

- item

```text
code
```

| H | V |
| --- | --- |
| a | 1 |
";
const FIXTURE_WT_SYSTEMS: &str = "====== Sys ======

Text only.
";
const FIXTURE_MD_SYSTEMS: &str = "# Sys

Text only.
";
const FIXTURE_MD_EXTERNAL: &str = "# Paper

See [source](https://example.org/paper).
";

fn write_text_file(path: &Path, text: &str) -> String {
    if let Some(d) = path.parent() {
        let _ = fs::create_dir_all(d);
    }
    let data = normalize_newlines(text);
    let _ = fs::write(path, data.as_bytes());
    sha256_hex(data.as_bytes())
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

fn build_fixture(case_dir: &Path, repo: &Path) -> (Db, PathBuf, PathBuf) {
    let _ = fs::create_dir_all(case_dir);
    let root = case_dir.join("corpus");
    let db_path = case_dir.join("tuhs_wiki.duckdb");
    let wt_tester = root.join("raw/wiki/people/tester.wikitext");
    let md_tester = root.join("raw/wiki/people/tester.md");
    let wt_systems = root.join("raw/wiki/systems/sys.wikitext");
    let md_systems = root.join("raw/wiki/systems/sys.md");
    let md_external = root.join("raw/external/example.org/paper.md");
    let hash_wt_tester = write_text_file(&wt_tester, FIXTURE_WT_TESTER);
    let hash_md_tester = write_text_file(&md_tester, FIXTURE_MD_TESTER);
    let hash_wt_systems = write_text_file(&wt_systems, FIXTURE_WT_SYSTEMS);
    let hash_md_systems = write_text_file(&md_systems, FIXTURE_MD_SYSTEMS);
    let hash_md_external = write_text_file(&md_external, FIXTURE_MD_EXTERNAL);

    let schema_path = repo.join("00-编纂规则与格式规范/01-规则/脚本与命令/tuhs_wiki_schema.sql");
    let schema_text = fs::read_to_string(schema_path).expect("架构 SQL 存在");
    exec_script(&db_path, &schema_text).expect("架构脚本");
    let db = Db {
        path: db_path.clone(),
    };
    let mut sql = String::new();
    sql.push_str(
        "INSERT INTO schema_meta (key, value) VALUES ('converter_version', 'tuhs-md/1.0');\n",
    );
    sql.push_str("INSERT INTO schema_meta (key, value) VALUES ('page_baseline', '2');\n");
    type PageRow<'a> = (
        i64,
        &'a str,
        &'a str,
        &'a str,
        &'a str,
        &'a str,
        i64,
        Option<&'a str>,
        &'a str,
        &'a str,
        &'a str,
        usize,
    );
    let pages: [PageRow; 3] = [
        (
            1,
            "people:tester",
            "wiki",
            "people",
            "Tester",
            "https://wiki.tuhs.org/doku.php?id=people:tester",
            0,
            Some("raw/wiki/people/tester.wikitext"),
            "raw/wiki/people/tester.md",
            &hash_wt_tester,
            &hash_md_tester,
            FIXTURE_MD_TESTER.chars().count(),
        ),
        (
            2,
            "systems:sys",
            "wiki",
            "systems",
            "Sys",
            "https://wiki.tuhs.org/doku.php?id=systems:sys",
            0,
            Some("raw/wiki/systems/sys.wikitext"),
            "raw/wiki/systems/sys.md",
            &hash_wt_systems,
            &hash_md_systems,
            FIXTURE_MD_SYSTEMS.chars().count(),
        ),
        (
            3,
            "ext:paper",
            "external",
            "(external)",
            "Paper",
            "https://example.org/paper",
            1,
            None,
            "raw/external/example.org/paper.md",
            &"0".repeat(64),
            &hash_md_external,
            FIXTURE_MD_EXTERNAL.chars().count(),
        ),
    ];
    for (id, key, kind, ns, title, url, depth, wt, md, src_sha, md_sha, chars) in pages {
        sql.push_str(&format!(
            "INSERT INTO pages (id, page_key, source_kind, namespace, title, url, canonical_url, depth, fetched_at, fetch_mode, wikitext_path, md_path, sha256_source, sha256_markdown, char_count, extraction_method, converter, status, notes) VALUES ({}, {}, {}, {}, {}, {}, {}, {}, {}, 'live', {}, {}, {}, {}, {}, 'wikitext', 'x', 'active', NULL);\n",
            id,
            sql_str(key),
            sql_str(kind),
            sql_str(ns),
            sql_str(title),
            sql_str(url),
            sql_str(url),
            depth,
            sql_str(&now_iso()),
            wt.map_or_else(|| "NULL".into(), sql_str),
            sql_str(md),
            sql_str(src_sha),
            sql_str(md_sha),
            chars
        ));
    }
    let contents: [(&str, &str); 3] = [
        ("people:tester", FIXTURE_MD_TESTER),
        ("systems:sys", FIXTURE_MD_SYSTEMS),
        ("ext:paper", FIXTURE_MD_EXTERNAL),
    ];
    for (index, (key, content)) in contents.iter().enumerate() {
        sql.push_str(&format!(
            "INSERT INTO fulltext (id, page_key, content, char_count, extraction_method) VALUES ({}, {}, {}, {}, 'wikitext');\n",
            index.saturating_add(1),
            sql_str(key),
            sql_str(content),
            content.chars().count()
        ));
        sql.push_str(&format!(
            "INSERT INTO fulltext_blocks (id, page_key, block_index, block_type, block_content) VALUES ({}, {}, 0, 'paragraph', 'fixture');\n",
            index.saturating_add(1),
            sql_str(key)
        ));
    }
    let conversions: [(i64, &str, &str, &str, &str); 3] = [
        (
            1,
            "people:tester",
            "dokuwiki-wikitext",
            &hash_wt_tester,
            &hash_md_tester,
        ),
        (
            2,
            "systems:sys",
            "dokuwiki-wikitext",
            &hash_wt_systems,
            &hash_md_systems,
        ),
        (
            3,
            "ext:paper",
            "html-to-md",
            &"0".repeat(64),
            &hash_md_external,
        ),
    ];
    for (id, key, converter, src_sha, md_sha) in conversions {
        sql.push_str(&format!(
            "INSERT INTO conversions (id, page_key, converter, converter_version, source_kind, source_sha256, md_sha256) VALUES ({}, {}, {}, 'tuhs-md/1.0', 'wiki', {}, {});\n",
            id,
            sql_str(key),
            sql_str(converter),
            sql_str(src_sha),
            sql_str(md_sha)
        ));
    }
    let links: [(i64, &str, &str, &str, &str); 4] = [
        (
            1,
            "people:tester",
            "internal",
            "https://wiki.tuhs.org/doku.php?id=systems:sys",
            "queued",
        ),
        (
            2,
            "people:tester",
            "external",
            "https://example.org/paper",
            "fetched",
        ),
        (
            3,
            "people:tester",
            "external",
            "https://example.org/book.epub",
            "excluded",
        ),
        (
            4,
            "people:tester",
            "external",
            "https://example.org/gone",
            "failed",
        ),
    ];
    for (id, src, kind, url, status) in links {
        sql.push_str(&format!(
            "INSERT INTO links (id, source_page_key, target_kind, target_url, resolution_status) VALUES ({}, {}, {}, {}, {});\n",
            id,
            sql_str(src),
            sql_str(kind),
            sql_str(url),
            sql_str(status)
        ));
    }
    sql.push_str("INSERT INTO excluded_items (id, url, item_kind, reason, evidence_page_key) VALUES (1, 'https://example.org/book.epub', 'book', '夹具排除项', 'people:tester');\n");
    sql.push_str("INSERT INTO crawl_log (id, run_id, url, url_kind, attempt, http_status, error_type, error_detail) VALUES (1, 'fixture-run', 'https://example.org/gone', 'external', 1, 404, 'HTTPError', '404 Not Found');\n");
    let wiki_keys = ["people:tester", "systems:sys"];
    let scope = serde_json::json!({
        "baseline": wiki_keys.len(),
        "page_set_sha256": sha256_hex(wiki_keys.join("\n").as_bytes()),
        "namespace_counts": {"people": 1, "systems": 1},
        "namespaces": ["people", "systems"],
        "top_pages": [],
        "index_page_counts": {},
        "derived_at": now_iso(),
    });
    sql.push_str(&format!(
        "INSERT INTO crawl_runs (run_id, started_at, finished_at, scope_json, page_baseline, status, tool_version) VALUES ('fixture-run', {}, {}, {}, 2, 'completed', 'tuhs-md/1.0');\n",
        sql_str(&now_iso()),
        sql_str(&now_iso()),
        sql_str(&scope.to_string())
    ));
    db.exec(&sql).expect("夹具数据");
    (db, root, db_path)
}

fn cmd_selftest(repo: &Path) -> i32 {
    let mut checks = 0usize;
    let mut failures: Vec<String> = Vec::new();
    macro_rules! check {
        ($label:expr, $cond:expr, $detail:expr) => {{
            checks = checks.saturating_add(1);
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

    let tmp_parent = repo.join("script/_tuhs_verify_tmp");
    let work = tmp_parent.join(format!(
        "verify_selftest_{}_{}",
        std::process::id(),
        chrono::Local::now().timestamp_nanos_opt().unwrap_or(0)
    ));
    let _ = fs::create_dir_all(&work);
    let statuses: Vec<(String, String)> = {
        say!("[selftest] 正常夹具：V1–V12 离线全量");
        let (db, root, _db_path) = build_fixture(&work.join("baseline"), repo);
        let mut ctx = VerifyContext::new(&db, root, true, 30, tmp_parent.clone());
        let results = run_all(&mut ctx, repo, None, false);
        results
            .iter()
            .map(|x| (x.check_id.clone(), x.status.clone()))
            .collect()
    };
    let smap: BTreeMap<String, String> = statuses.iter().cloned().collect();
    let expected: BTreeMap<String, String> = [
        ("V1", "SKIP"),
        ("V2", "PASS"),
        ("V3", "PASS"),
        ("V4", "PASS"),
        ("V5", "PASS"),
        ("V6", "SKIP"),
        ("V7", "PASS"),
        ("V8", "PASS"),
        ("V9", "SKIP"),
        ("V10", "PASS"),
        ("V11", "PASS"),
        ("V12", "PASS"),
    ]
    .iter()
    .map(|(a, b)| (a.to_string(), b.to_string()))
    .collect();
    let smap_disp = format!(
        "{{{}}}",
        smap.iter()
            .map(|(k, v)| format!("'{k}': '{v}'"))
            .collect::<Vec<_>>()
            .join(", ")
    );
    check!("夹具 12 项判据状态符合预期", smap == expected, &smap_disp);
    check!(
        "V8 EXPORT／IMPORT 可恢复",
        smap.get("V8").map(String::as_str) == Some("PASS"),
        smap.get("V8").map_or("", String::as_str)
    );
    check!(
        "V11 结构计数一致",
        smap.get("V11").map(String::as_str) == Some("PASS"),
        smap.get("V11").map_or("", String::as_str)
    );

    type DefectCase = (&'static str, fn(&Db, &Path), &'static str);
    let defects: [DefectCase; 6] = [
        (
            "漏页",
            |c: &Db, _r: &Path| {
                let _ = c.exec("DELETE FROM pages WHERE page_key = 'systems:sys'");
            },
            "V1",
        ),
        (
            "缺 md",
            |_c: &Db, r: &Path| {
                let _ = fs::remove_file(r.join("raw/wiki/people/tester.md"));
            },
            "V2",
        ),
        (
            "md 哈希不符",
            |_c: &Db, r: &Path| {
                let p = r.join("raw/wiki/people/tester.md");
                let mut d = fs::read(&p).unwrap_or_default();
                d.extend_from_slice(b"\ntampered\n");
                let _ = fs::write(&p, d);
            },
            "V2",
        ),
        (
            "HTML 残留",
            |c: &Db, _r: &Path| {
                let _ = c.exec("UPDATE fulltext SET content = content || '<div>x</div>', char_count = char_count + 14 WHERE page_key = 'people:tester'");
            },
            "V3",
        ),
        (
            "二进制混入",
            |_c: &Db, r: &Path| {
                let _ = fs::write(r.join("raw/wiki/people/fake.pdf"), b"%PDF-1.7\nfixture\n");
            },
            "V10",
        ),
        (
            "转换台账缺失",
            |c: &Db, _r: &Path| {
                let _ = c.exec("DELETE FROM conversions WHERE page_key = 'people:tester'");
            },
            "V12",
        ),
    ];
    for (label, mutate, target) in defects {
        let case_dir = work.join(format!("defect_{target}_{checks}"));
        let (db, root, _db_path) = build_fixture(&case_dir, repo);
        mutate(&db, &root);
        let mut ctx = VerifyContext::new(&db, root, true, 30, tmp_parent.clone());
        let results = run_all(&mut ctx, repo, Some(&[target]), false);
        let got = results
            .first()
            .map_or_else(|| "（未执行）".into(), |x| x.status.clone());
        let detail = results.first().map_or_default(|x| {
            x.lines
                .iter()
                .take(2)
                .cloned()
                .collect::<Vec<_>>()
                .join("; ")
        });
        check!(
            &format!("缺陷“{label}”被 {target} 命中（{got}）"),
            got == "FAIL",
            &detail
        );
    }

    say!("[selftest] 空库 fail-closed");
    let empty_dir = work.join("empty");
    let _ = fs::create_dir_all(&empty_dir);
    let empty_db_path = empty_dir.join("tuhs_wiki.duckdb");
    let schema_text = fs::read_to_string(
        repo.join("00-编纂规则与格式规范/01-规则/脚本与命令/tuhs_wiki_schema.sql"),
    )
    .unwrap_or_default();
    exec_script(&empty_db_path, &schema_text).expect("空库架构");
    let empty_db = Db {
        path: empty_db_path.clone(),
    };
    let mut ctx = VerifyContext::new(
        &empty_db,
        empty_dir.join("corpus"),
        true,
        30,
        tmp_parent.clone(),
    );
    let results = run_all(&mut ctx, repo, None, false);
    let smap: BTreeMap<String, String> = results
        .iter()
        .map(|x| (x.check_id.clone(), x.status.clone()))
        .collect();
    let sd = format!(
        "{{{}}}",
        smap.iter()
            .map(|(k, v)| format!("'{k}': '{v}'"))
            .collect::<Vec<_>>()
            .join(", ")
    );
    check!(
        "空库 V1 FAIL 且不崩溃",
        smap.get("V1").map(String::as_str) == Some("FAIL"),
        &sd
    );
    check!(
        "空库其余判据无异常堆栈",
        smap.values()
            .all(|v| v == "PASS" || v == "FAIL" || v == "SKIP"),
        &sd
    );

    let _ = fs::remove_dir_all(&work);
    let _ = fs::remove_dir(&tmp_parent);

    say!("[selftest] 共 {checks} 项，失败 {} 项", failures.len());
    if !failures.is_empty() {
        for name in &failures {
            say!("  - {name}");
        }
        return 1;
    }
    0
}

// ── 入口 ──────────────────────────────────────────────────────────────

struct Opts {
    db: Option<String>,
    root: Option<String>,
    round: String,
    sample: usize,
    skip_network: bool,
    selftest: bool,
}

fn parse_args(args: &[String]) -> std::result::Result<Opts, String> {
    let mut o = Opts {
        db: None,
        root: None,
        round: "R1".into(),
        sample: 30,
        skip_network: false,
        selftest: false,
    };
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--db" | "--root" | "--round" | "--sample" => {
                let key = args[i].clone();
                let v = match args.get(i.saturating_add(1)) {
                    Some(v) => v.clone(),
                    None => return Err(format!("argument {key}: expected one argument")),
                };
                match key.as_str() {
                    "--db" => o.db = Some(v),
                    "--root" => o.root = Some(v),
                    "--round" => o.round = v,
                    _ => match v.parse::<usize>() {
                        Ok(n) => o.sample = n,
                        Err(_) => {
                            return Err(format!("argument --sample: invalid int value: '{v}'"));
                        }
                    },
                }
                i = i.saturating_add(1);
            }
            "--skip-network" => o.skip_network = true,
            "--selftest" => o.selftest = true,
            "-h" | "--help" => {
                say!(
                    "usage: dbtool verify-tuhs-wiki [--db <库>] [--root <语料目录>] [--round R1] [--sample 30] [--skip-network] [--selftest]"
                );
                return Err(String::new());
            }
            other => return Err(format!("unrecognized arguments: {other}")),
        }
        i = i.saturating_add(1);
    }
    Ok(o)
}

fn verify_runtime(repo: &Path) -> i32 {
    let version = crate::duck::cli_version().unwrap_or_default();
    let baseline = rx(r"duckdb==([0-9]+\.[0-9]+\.[0-9]+)")
        .captures(
            &fs::read_to_string(
                repo.join("00-编纂规则与格式规范/01-规则/脚本与命令/duckdb-version-baseline.txt"),
            )
            .unwrap_or_default(),
        )
        .map_or_default(|c| c[1].to_string());
    if !baseline.is_empty() && version != baseline {
        esay!("ERROR: duckdb 版本 {version} 与基线 {baseline} 不符");
        return 2;
    }
    0
}

fn main_flow(repo: &Path, o: &Opts) -> i32 {
    if verify_runtime(repo) != 0 {
        return 2;
    }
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
    if !db_path.is_file() {
        esay!("ERROR: 库不存在：{}", db_path.display());
        return 2;
    }
    let db = Db {
        path: db_path.clone(),
    };
    if db.query("SELECT 1").is_err() {
        esay!("ERROR: 打开库失败");
        return 2;
    }
    let tmp_parent = repo.join("script/_tuhs_verify_tmp");
    let mut ctx = VerifyContext::new(&db, root, o.skip_network, o.sample, tmp_parent);
    let results = run_all(&mut ctx, repo, None, true);
    let run_id = latest_run_id(&db);
    let written = match write_verification(&db, &o.round, &results, &run_id) {
        Ok(n) => n,
        Err(e) => {
            say!("[warn] verification 写入失败：{e}");
            0
        }
    };
    ctx.cleanup();
    let fails: Vec<&Check> = results.iter().filter(|x| x.status == "FAIL").collect();
    let skips = results.iter().filter(|x| x.status == "SKIP").count();
    say!(
        "[summary] 轮次 {}｜PASS {}／FAIL {}／SKIP {}；verification 写入 {} 行",
        o.round,
        results
            .len()
            .saturating_sub(fails.len())
            .saturating_sub(skips),
        fails.len(),
        skips,
        written
    );
    if !fails.is_empty() {
        say!(
            "[summary] 失败判据：{}",
            fails
                .iter()
                .map(|x| x.check_id.clone())
                .collect::<Vec<_>>()
                .join("、")
        );
        return 1;
    }
    0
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

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    match parse_args(args) {
        Ok(o) => Ok(ExitCode::from(main_flow(root, &o) as u8)),
        Err(msg) if msg.is_empty() => Ok(ExitCode::SUCCESS),
        Err(msg) => {
            esay!("dbtool verify-tuhs-wiki: error: {msg}");
            Ok(ExitCode::from(2))
        }
    }
}
