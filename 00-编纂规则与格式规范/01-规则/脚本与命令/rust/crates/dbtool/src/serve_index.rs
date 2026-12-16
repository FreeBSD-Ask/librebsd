//! 目录页服务器（生产实现）。
//!
//! 2026-12-14 由 `00-编纂规则与格式规范/01-规则/脚本与命令/serve_refactor2026.py`
//! 迁入 Rust（009）。行为契约由第十一件 `dbtool audit-server-contract` 核验，八项不变：
//!
//! 1. docroot 白名单：只服务 `/`、`/index.html`、`/favicon.ico`，其余 404；
//!    **结构上没有目录列表能力**（不解析路径、不读目录）。
//! 2. 传输压缩：按需读盘并预压 gzip 缓存；`Accept-Encoding: gzip` 时发送。
//! 3. 缓存语义：`Cache-Control: no-cache`（允许存储、强制再验证）；磁盘未变回 304。
//! 4. 新鲜度：资产 mtime 变即重读重压，重装配后无需重启服务。
//! 5. 安全响应头：nosniff／no-referrer／DENY／Permissions-Policy／COOP／CORP。
//! 6. 只读：仅 GET/HEAD，其余 501。
//! 7. 幂等：端口被占用即静默退出（退出码 0）。
//! 8. PID 文件与错误日志落在 `%LOCALAPPDATA%\senseindex\`。

use anyhow::{Context, Result};
use flate2::Compression;
use flate2::write::GzEncoder;
use std::collections::HashMap;
use std::io::{BufRead, BufReader, Read, Write};
use std::net::{TcpListener, TcpStream};
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

const SERVER_NAME: &str = "senseindex/2.0";

/// docroot 白名单：请求路径 → 相对 docroot 的磁盘路径。**只列此处**，其余一律 404。
const ALLOW: &[(&str, &str)] = &[
    ("/", "index.html"),
    ("/index.html", "index.html"),
    ("/favicon.ico", "assets/favicon.ico"),
];

const CACHE_HEADERS: &[(&str, &str)] = &[("Cache-Control", "no-cache"), ("Pragma", "no-cache")];

const SECURITY_HEADERS: &[(&str, &str)] = &[
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
    ("X-Frame-Options", "DENY"),
    (
        "Permissions-Policy",
        "geolocation=(), microphone=(), camera=(), payment=(), usb=()",
    ),
    ("Cross-Origin-Opener-Policy", "same-origin"),
    ("Cross-Origin-Resource-Policy", "same-origin"),
    // HSTS 仅在 HTTPS 下有意义，本服务为 HTTP，刻意不发送。
];

fn content_type(path: &Path) -> &'static str {
    match path
        .extension()
        .and_then(|e| e.to_str())
        .map(|e| e.to_ascii_lowercase())
        .as_deref()
    {
        Some("html") => "text/html; charset=utf-8",
        Some("ico") => "image/x-icon",
        Some("css") => "text/css; charset=utf-8",
        Some("js") => "text/javascript; charset=utf-8",
        Some("svg") => "image/svg+xml",
        Some("json") => "application/json; charset=utf-8",
        _ => "application/octet-stream",
    }
}

/// 一份磁盘资产的只读快照（含预压缩体）。
#[derive(Clone)]
struct Asset {
    raw: Arc<[u8]>,
    gzip: Arc<[u8]>,
    mtime: u64,
    ctype: &'static str,
}

impl Asset {
    fn load(path: &Path) -> std::io::Result<Self> {
        let raw = std::fs::read(path)?;
        let mtime = std::fs::metadata(path)?
            .modified()?
            .duration_since(UNIX_EPOCH)
            .map(|d| d.as_secs())
            .unwrap_or(0);
        // mtime=0：同内容必得同压缩字节，便于回归对照。
        let mut enc = GzEncoder::new(Vec::new(), Compression::new(6));
        enc.write_all(&raw)?;
        let gzip = enc.finish()?;
        Ok(Self {
            raw: raw.into(),
            gzip: gzip.into(),
            mtime,
            ctype: content_type(path),
        })
    }
}

type Cache = Arc<Mutex<HashMap<String, Asset>>>;

/// 按需读盘＋预压缓存；mtime 变了就重读。
fn asset(rel: &str, root: &Path, cache: &Cache) -> Option<Asset> {
    let p = root.join(rel);
    let mtime = std::fs::metadata(&p)
        .and_then(|m| m.modified())
        .ok()?
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0);
    {
        let guard = cache.lock().ok()?;
        if let Some(a) = guard.get(rel)
            && a.mtime == mtime
        {
            return Some(a.clone());
        }
    }
    let a = Asset::load(&p).ok()?;
    if let Ok(mut guard) = cache.lock() {
        guard.insert(rel.to_string(), a.clone());
    }
    Some(a)
}

fn http_date(epoch: u64) -> String {
    let dt = chrono::DateTime::from_timestamp(epoch as i64, 0).unwrap_or_default();
    dt.format("%a, %d %b %Y %H:%M:%S GMT").to_string()
}

fn parse_http_date(s: &str) -> Option<u64> {
    use chrono::NaiveDateTime;
    let cleaned = s.trim().trim_end_matches("GMT").trim();
    let naive = NaiveDateTime::parse_from_str(cleaned, "%a, %d %b %Y %H:%M:%S").ok()?;
    let t = naive.and_utc().timestamp();
    (t >= 0).then_some(t as u64)
}

fn header<'a>(headers: &'a [(String, String)], name: &str) -> Option<&'a str> {
    headers
        .iter()
        .find(|(k, _)| k.eq_ignore_ascii_case(name))
        .map(|(_, v)| v.as_str())
}

fn write_common(w: &mut impl Write, code: u16, reason: &str) -> std::io::Result<()> {
    write!(
        w,
        "HTTP/1.1 {code} {reason}\r\nServer: {SERVER_NAME}\r\nDate: {}\r\n",
        http_date(
            SystemTime::now()
                .duration_since(UNIX_EPOCH)
                .map(|d| d.as_secs())
                .unwrap_or(0)
        )
    )
}

fn respond(
    w: &mut impl Write,
    method: &str,
    target: &str,
    headers: &[(String, String)],
    root: &Path,
    cache: &Cache,
) -> std::io::Result<()> {
    let head_only = method == "HEAD";
    let rel = ALLOW.iter().find(|(p, _)| *p == target).map(|(_, r)| *r);
    let Some(rel) = rel else {
        let body = b"HTTP 404\n";
        write_common(w, 404, "Not Found")?;
        write!(
            w,
            "Content-Type: text/plain; charset=utf-8\r\nContent-Length: {}\r\n",
            body.len()
        )?;
        for (k, v) in CACHE_HEADERS.iter().chain(SECURITY_HEADERS) {
            write!(w, "{k}: {v}\r\n")?;
        }
        w.write_all(b"\r\n")?;
        if !head_only {
            w.write_all(body)?;
        }
        return w.flush();
    };
    let Some(a) = asset(rel, root, cache) else {
        let body = b"HTTP 500\n";
        write_common(w, 500, "Internal Server Error")?;
        write!(
            w,
            "Content-Type: text/plain; charset=utf-8\r\nContent-Length: {}\r\n",
            body.len()
        )?;
        w.write_all(b"\r\n")?;
        if !head_only {
            w.write_all(body)?;
        }
        return w.flush();
    };

    // 条件请求：仅在没有 If-None-Match 时按 If-Modified-Since 判 304。
    if header(headers, "If-None-Match").is_none()
        && let Some(ims) = header(headers, "If-Modified-Since").and_then(parse_http_date)
        && a.mtime <= ims
    {
        write_common(w, 304, "Not Modified")?;
        for (k, v) in CACHE_HEADERS {
            write!(w, "{k}: {v}\r\n")?;
        }
        w.write_all(b"\r\n")?;
        return w.flush();
    }

    let want_gz = header(headers, "Accept-Encoding")
        .map(|v| v.contains("gzip"))
        .unwrap_or(false);
    let body: &[u8] = if want_gz { &a.gzip } else { &a.raw };
    write_common(w, 200, "OK")?;
    write!(
        w,
        "Content-Type: {}\r\nContent-Length: {}\r\n",
        a.ctype,
        body.len()
    )?;
    for (k, v) in CACHE_HEADERS.iter().chain(SECURITY_HEADERS) {
        write!(w, "{k}: {v}\r\n")?;
    }
    if want_gz {
        write!(w, "Content-Encoding: gzip\r\nVary: Accept-Encoding\r\n")?;
    }
    write!(w, "Last-Modified: {}\r\n", http_date(a.mtime))?;
    w.write_all(b"\r\n")?;
    if !head_only {
        w.write_all(body)?;
    }
    w.flush()
}

fn handle_conn(stream: TcpStream, root: Arc<PathBuf>, cache: Cache) {
    let _ = stream.set_nodelay(true);
    let read_side = match stream.try_clone() {
        Ok(s) => s,
        Err(_) => return,
    };
    let mut reader = BufReader::new(read_side);
    let mut writer = stream;
    loop {
        let mut line = String::new();
        match reader.read_line(&mut line) {
            Ok(0) => return,
            Ok(_) => {}
            Err(_) => return,
        }
        if line.trim().is_empty() {
            continue;
        }
        let mut parts = line.split_whitespace();
        let (Some(method), Some(target), Some(_version)) =
            (parts.next(), parts.next(), parts.next())
        else {
            let _ = writer.write_all(b"HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\n\r\n");
            return;
        };
        let mut headers: Vec<(String, String)> = Vec::new();
        loop {
            let mut h = String::new();
            if reader.read_line(&mut h).is_err() || h.is_empty() {
                return;
            }
            let h = h.trim_end_matches(['\r', '\n']);
            if h.is_empty() {
                break;
            }
            if let Some((k, v)) = h.split_once(':') {
                headers.push((k.trim().to_string(), v.trim().to_string()));
            }
            if headers.len() > 128 {
                return;
            }
        }
        let keep = match header(&headers, "Connection") {
            Some(v) if v.eq_ignore_ascii_case("close") => false,
            Some(v) if v.eq_ignore_ascii_case("keep-alive") => true,
            _ => true,
        };
        let ok = match method {
            "GET" | "HEAD" => respond(&mut writer, method, target, &headers, &root, &cache).is_ok(),
            _ => {
                let body = b"HTTP 501\n";
                let mut out = Vec::new();
                let _ = write_common(&mut out, 501, "Not Implemented");
                let _ = write!(
                    out,
                    "Content-Type: text/plain; charset=utf-8\r\nContent-Length: {}\r\n\r\n",
                    body.len()
                );
                if method != "HEAD" {
                    out.extend_from_slice(body);
                }
                writer.write_all(&out).is_ok() && writer.flush().is_ok()
            }
        };
        if !ok || !keep {
            return;
        }
    }
}

/// 默认 docroot：仓库根（向上找 AGENTS.md）下的 `05-卷册大纲/目录`。
fn default_root() -> PathBuf {
    let mut cur = std::env::current_dir().unwrap_or_else(|_| PathBuf::from("."));
    loop {
        if cur.join("AGENTS.md").is_file() {
            return cur.join("05-卷册大纲").join("目录");
        }
        if !cur.pop() {
            return PathBuf::from("05-卷册大纲").join("目录");
        }
    }
}

fn lan_ip() -> String {
    let s = match std::net::UdpSocket::bind("0.0.0.0:0") {
        Ok(s) => s,
        Err(_) => return "127.0.0.1".to_string(),
    };
    if s.connect("8.8.8.8:80").is_err() {
        return "127.0.0.1".to_string();
    }
    s.local_addr()
        .map(|a| a.ip().to_string())
        .unwrap_or_else(|_| "127.0.0.1".to_string())
}

fn pid_dir() -> PathBuf {
    std::env::var_os("LOCALAPPDATA")
        .map(PathBuf::from)
        .unwrap_or_default()
        .join("senseindex")
}

fn write_pid(port: u16, path: &str) -> Option<PathBuf> {
    let p = if path.is_empty() {
        pid_dir().join(format!("serve_refactor2026_{port}.pid"))
    } else {
        PathBuf::from(path)
    };
    if let Some(parent) = p.parent()
        && !parent.as_os_str().is_empty()
    {
        let _ = std::fs::create_dir_all(parent);
    }
    std::fs::write(&p, format!("{}\n", std::process::id()))
        .ok()
        .map(|_| p)
}

fn report_failure(e: &str) {
    let d = pid_dir();
    let _ = std::fs::create_dir_all(&d);
    if let Ok(mut f) = std::fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open(d.join("serve_refactor2026.err.log"))
    {
        let _ = writeln!(
            f,
            "{} {}",
            chrono::Utc::now().format("%Y-%m-%dT%H:%M:%SZ"),
            e
        );
    }
}

fn is_addr_in_use(e: &std::io::Error) -> bool {
    matches!(e.raw_os_error(), Some(10048 | 10013))
}

/// 小工具：对一个已运行实例发一次原始 HTTP 请求，返回（状态码、头文本、正文）。
fn probe(port: u16, raw: &str) -> Option<(u16, String, Vec<u8>)> {
    let mut s = TcpStream::connect(("127.0.0.1", port)).ok()?;
    s.set_read_timeout(Some(Duration::from_secs(10))).ok()?;
    s.write_all(raw.as_bytes()).ok()?;
    s.flush().ok()?;
    let mut buf = Vec::new();
    let _ = s.read_to_end(&mut buf);
    let split = buf.windows(4).position(|w| w == b"\r\n\r\n")?;
    let head = String::from_utf8_lossy(&buf[..split]).to_string();
    let body = buf[split + 4..].to_vec();
    let code = head
        .lines()
        .next()?
        .split_whitespace()
        .nth(1)?
        .parse()
        .ok()?;
    Some((code, head, body))
}

fn wait_ready(port: u16) -> bool {
    for _ in 0..100 {
        if TcpStream::connect(("127.0.0.1", port)).is_ok() {
            return true;
        }
        std::thread::sleep(Duration::from_millis(50));
    }
    false
}

pub struct Args {
    pub root: Option<PathBuf>,
    pub port: u16,
    pub bind: String,
    pub pidfile: String,
    pub no_pidfile: bool,
    pub selftest: bool,
}

pub fn run(args: &Args) -> Result<u8> {
    if args.selftest {
        return Ok(selftest());
    }
    let root = args.root.clone().unwrap_or_else(default_root);
    let root = std::path::absolute(&root).unwrap_or(root);
    for rel in ALLOW.iter().map(|(_, r)| *r) {
        let p = root.join(rel);
        if !p.is_file() {
            eprintln!("白名单资产缺失：{}", p.display());
            report_failure(&format!("白名单资产缺失：{}", p.display()));
            return Ok(2);
        }
    }
    let cache: Cache = Arc::new(Mutex::new(HashMap::new()));
    let t0 = std::time::Instant::now();
    for (_, rel) in ALLOW {
        let _ = asset(rel, &root, &cache);
    }
    let warm = t0.elapsed();

    let listener = match TcpListener::bind((args.bind.as_str(), args.port)) {
        Ok(l) => l,
        Err(e) if is_addr_in_use(&e) => {
            eprintln!("port {} busy; an instance is already up", args.port);
            return Ok(0);
        }
        Err(e) => {
            report_failure(&format!("绑定 {}:{} 失败：{e}", args.bind, args.port));
            return Err(e).context("绑定端口失败");
        }
    };
    let pid = if args.no_pidfile {
        None
    } else {
        write_pid(args.port, &args.pidfile)
    };
    println!("senseindex/2.0 listening on {}:{}", args.bind, args.port);
    println!("  docroot : {}", root.display());
    println!("  本机    : http://127.0.0.1:{}/", args.port);
    if args.bind == "0.0.0.0" {
        println!("  局域网  : http://{}:{}/", lan_ip(), args.port);
    }
    println!(
        "  白名单  : {}",
        ALLOW.iter().map(|(p, _)| *p).collect::<Vec<_>>().join(", ")
    );
    println!("  预热    : {} ms（gzip 预压缩已缓存）", warm.as_millis());
    if let Some(p) = &pid {
        println!("  pid     : {}（{}）", std::process::id(), p.display());
    }
    println!("Ctrl+C 停止");

    let root = Arc::new(root);
    for stream in listener.incoming() {
        match stream {
            Ok(s) => {
                let root = Arc::clone(&root);
                let cache = Arc::clone(&cache);
                std::thread::spawn(move || handle_conn(s, root, cache));
            }
            Err(_) => continue,
        }
    }
    Ok(0)
}

/// 在指定地址起服务器线程（供门禁同进程使用；不派生任何子进程）。
pub(crate) fn spawn_server_on(host: &str, port: u16, root: PathBuf) -> bool {
    let Ok(listener) = TcpListener::bind((host, port)) else {
        return false;
    };
    let cache: Cache = Arc::new(Mutex::new(HashMap::new()));
    let root = Arc::new(root);
    std::thread::spawn(move || {
        for stream in listener.incoming().flatten() {
            let root = Arc::clone(&root);
            let cache = Arc::clone(&cache);
            std::thread::spawn(move || handle_conn(stream, root, cache));
        }
    });
    true
}

fn check(name: &str, cond: bool, fails: &mut Vec<String>) {
    println!("  [{}] {}", if cond { "PASS" } else { "FAIL" }, name);
    if !cond {
        fails.push(name.to_string());
    }
}

pub(crate) fn selftest() -> u8 {
    let mut fails = Vec::new();
    let td = std::env::temp_dir().join(format!("serve_index_selftest_{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&td);
    let _ = std::fs::create_dir_all(td.join("assets"));
    let idx = td.join("index.html");
    let _ = std::fs::write(&idx, "<html>self</html>");
    let _ = std::fs::write(td.join("assets").join("favicon.ico"), [0u8]);

    let p = write_pid(12345, &td.join("x.pid").to_string_lossy());
    check(
        "write_pid 写入当前 PID",
        p.is_some()
            && std::fs::read_to_string(p.unwrap())
                .map(|s| s.trim() == std::process::id().to_string())
                .unwrap_or(false),
        &mut fails,
    );
    check("lan_ip 非空", !lan_ip().is_empty(), &mut fails);

    let listener = TcpListener::bind(("127.0.0.1", 0));
    let Ok(listener) = listener else {
        check("临时实例可绑定", false, &mut fails);
        return finish(fails);
    };
    let port = listener.local_addr().map(|a| a.port()).unwrap_or(0);
    let root = Arc::new(td.clone());
    let cache: Cache = Arc::new(Mutex::new(HashMap::new()));
    let (root2, cache2) = (Arc::clone(&root), Arc::clone(&cache));
    std::thread::spawn(move || {
        for s in listener.incoming().flatten() {
            let (r, c) = (Arc::clone(&root2), Arc::clone(&cache2));
            std::thread::spawn(move || handle_conn(s, r, c));
        }
    });
    check("临时实例就绪", wait_ready(port), &mut fails);

    let get = |path: &str, extra: &str| {
        probe(
            port,
            &format!("GET {path} HTTP/1.1\r\nHost: x\r\nConnection: close\r\n{extra}\r\n"),
        )
    };
    check(
        "GET / 200",
        get("/", "").map(|r| r.0) == Some(200),
        &mut fails,
    );
    check(
        "GET 不存在路径 404",
        get("/__nope__", "").map(|r| r.0) == Some(404),
        &mut fails,
    );
    let gz = get("/", "Accept-Encoding: gzip\r\n");
    check(
        "gzip 协商并解压回原文",
        gz.as_ref()
            .map(|(st, h, b)| {
                *st == 200 && h.to_ascii_lowercase().contains("content-encoding: gzip") && {
                    use flate2::read::GzDecoder;
                    let mut out = Vec::new();
                    GzDecoder::new(&b[..]).read_to_end(&mut out).is_ok()
                        && out == b"<html>self</html>"
                }
            })
            .unwrap_or(false),
        &mut fails,
    );
    let lm = get("/", "")
        .and_then(|(_, h, _)| {
            h.lines()
                .find(|l| l.to_ascii_lowercase().starts_with("last-modified:"))
                .map(|l| l[14..].trim().to_string())
        })
        .unwrap_or_default();
    check(
        "条件请求 304 且正文为空",
        probe(
            port,
            &format!(
                "GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\nIf-Modified-Since: {lm}\r\n\r\n"
            ),
        )
        .map(|(st, _, b)| st == 304 && b.is_empty())
        .unwrap_or(false),
        &mut fails,
    );
    check(
        "POST 501",
        probe(
            port,
            "POST / HTTP/1.1\r\nHost: x\r\nContent-Length: 0\r\nConnection: close\r\n\r\n",
        )
        .map(|r| r.0)
            == Some(501),
        &mut fails,
    );
    check(
        "HEAD 200 且正文为空",
        probe(
            port,
            "HEAD / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n",
        )
        .map(|(st, _, b)| st == 200 && b.is_empty())
        .unwrap_or(false),
        &mut fails,
    );
    let _ = std::fs::remove_dir_all(&td);
    finish(fails)
}

fn finish(fails: Vec<String>) -> u8 {
    if fails.is_empty() {
        println!("[PASS] serve-index selftest 全过");
        0
    } else {
        println!("[FAIL] serve-index selftest 失败 {} 项", fails.len());
        1
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn http_date_roundtrip() {
        let t = 1_700_000_000u64;
        let s = http_date(t);
        assert_eq!(parse_http_date(&s), Some(t));
    }

    #[test]
    fn allow_table_is_three_paths() {
        assert_eq!(ALLOW.len(), 3);
        for (_, rel) in ALLOW {
            assert!(!rel.contains(".."));
        }
    }

    #[test]
    fn content_types() {
        assert_eq!(
            content_type(Path::new("a.html")),
            "text/html; charset=utf-8"
        );
        assert_eq!(content_type(Path::new("a.ico")), "image/x-icon");
        assert_eq!(content_type(Path::new("a.bin")), "application/octet-stream");
    }

    #[test]
    fn gzip_is_deterministic() {
        let td = std::env::temp_dir().join(format!("serve_gz_{}", std::process::id()));
        let _ = std::fs::create_dir_all(&td);
        let p = td.join("x.html");
        std::fs::write(&p, b"hello").unwrap();
        let a = Asset::load(&p).unwrap();
        let b = Asset::load(&p).unwrap();
        assert_eq!(&*a.gzip, &*b.gzip);
        let _ = std::fs::remove_dir_all(&td);
    }
}
