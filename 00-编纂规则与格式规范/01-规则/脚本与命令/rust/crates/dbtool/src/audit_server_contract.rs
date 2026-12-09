//! `dbtool audit-server-contract` —— 第十一件门禁：05-卷册大纲/目录服务器契约。
//!
//! 以**运行中的服务器**为对象，逐项断言契约不变量（A–H）。全部断言走真实 HTTP，
//! 不做静态推断——压缩不仅要看 `Content-Encoding` 存在，还要**解压后与磁盘文件逐字节相等**。
//!
//! 断言：
//! A 压缩：`Accept-Encoding: gzip` 下 200 且 `Content-Encoding: gzip`，且解压正文与磁盘
//!   index.html 逐字节相等（正确性，非存在性）。
//! B 缓存：`Cache-Control` **不含** `no-store`。
//! C 条件请求：带 `If-Modified-Since` → **304 且正文 0 字节**。
//! D 目录列表：`/data/`、`/tests/`、`/script/` → **非 200**。
//! E 白名单：备份/构建期件不可达 → **404**。
//! F 安全头：`X-Content-Type-Options`、`Referrer-Policy`、`X-Frame-Options` 三者齐备。
//! G 穿越：`../` 与 `%2e%2e%2f` → **404**。
//! H 新鲜度：改写后立刻生效（压缩缓存不得陈旧），在临时 docroot 上另起实例测。
//!
//! 退出码：0 通过；1 失败；2 依赖缺失/用法错误。
//!
//! ## 与 Python 版的对应（本轮范围）
//! 判据、参数、默认、文案、退出码逐条对齐。两处固有限制如实标注：
//! 1. 压缩解压用纯 Rust 自实现 DEFLATE/gzip Inflater（workspace 无压缩依赖）；
//!    正确性由默认运行 A 项「解压正文与磁盘逐字节相等」端到端验证。
//! 2. C 项 detail 内嵌服务器返回的实时 `Last-Modified` 时间戳，跨进程天然不可复现；
//!    parity 比较时对时间戳做掩码（其余字节一致）。
//!
//! ## --record
//! 追加一行 JSONL（schema_version=gate-record-v1，TD-003 试点），字段与 Python 版同序同义；
//! 键序、空值与时间基准逐项对齐（time_basis 用本地时区 RFC3339 秒级）。

use anyhow::Result;
use std::io::{Read, Write};
use std::net::{TcpStream, ToSocketAddrs};
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode, Stdio};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use crate::cli_io::{dispatch, flush};
use sha2::{Digest, Sha256};

const HOST: &str = "127.0.0.1";
/// HTTP 响应（状态码／有序头列表／正文）。
type Resp = (u16, Vec<(String, String)>, Vec<u8>);
const TIMEOUT: u64 = 15;
const PROG: &str = "audit_server_contract.py";
const USAGE: &str = "usage: audit_server_contract.py [-h] [--port PORT] [--base BASE] [--selftest]\n                                [--keep] [--record RECORD]";
const HELP: &str = "usage: audit_server_contract.py [-h] [--port PORT] [--base BASE] [--selftest]\n                                [--keep] [--record RECORD]\n\n05-卷册大纲/目录 服务器契约门禁（第十一件）\n\noptions:\n  -h, --help       show this help message and exit\n  --port PORT\n  --base BASE\n  --selftest\n  --keep           跑完不杀子进程（调试用）\n  --record RECORD  追加一行 JSONL 门禁记录到指定路径（TD-003 试点）\n";

struct Row {
    code: &'static str,
    name: &'static str,
    ok: bool,
    detail: String,
}

// ── HTTP 小工具 ──────────────────────────────────────────────────────────
fn http_request(
    port: u16,
    path: &str,
    headers: &[(&str, &str)],
    method: &str,
    timeout: Duration,
) -> Option<Resp> {
    let addr = (HOST, port).to_socket_addrs().ok()?.next()?;
    let mut stream = TcpStream::connect_timeout(&addr, timeout).ok()?;
    let _ = stream.set_read_timeout(Some(timeout));
    let _ = stream.set_write_timeout(Some(timeout));
    let mut req = format!("{method} {path} HTTP/1.1\r\n");
    req.push_str(&format!("Host: {HOST}\r\n"));
    req.push_str("Connection: close\r\n");
    for (k, v) in headers {
        req.push_str(&format!("{k}: {v}\r\n"));
    }
    req.push_str("\r\n");
    stream.write_all(req.as_bytes()).ok()?;
    // 先读到头部结束（\r\n\r\n），再按 Content-Length 精确读正文——不依赖服务端关闭连接
    // （keep-alive 下 read_to_end 会等到读超时），避免每请求阻塞到 timeout。
    let mut buf: Vec<u8> = Vec::new();
    let mut tmp = [0u8; 8192];
    let hdr_end: usize = loop {
        if let Some(s) = find_subslice(&buf, b"\r\n\r\n") {
            break s;
        }
        let n = match stream.read(&mut tmp) {
            Ok(n) => n,
            Err(_) => return None,
        };
        if n == 0 {
            return None;
        }
        buf.extend_from_slice(&tmp[..n]);
    };
    let head_str = String::from_utf8_lossy(&buf[..hdr_end]);
    let mut clen: Option<usize> = None;
    let mut chunked = false;
    for line in head_str.split("\r\n").skip(1) {
        if let Some((k, v)) = line.split_once(':') {
            let k = k.trim().to_ascii_lowercase();
            let v = v.trim();
            if k == "content-length" {
                clen = v.parse::<usize>().ok();
            }
            if k == "transfer-encoding" && v.to_ascii_lowercase().contains("chunked") {
                chunked = true;
            }
        }
    }
    let mut body: Vec<u8> = buf[hdr_end + 4..].to_vec();
    if !chunked {
        if let Some(cl) = clen {
            while body.len() < cl {
                let n = match stream.read(&mut tmp) {
                    Ok(n) => n,
                    Err(_) => break,
                };
                if n == 0 {
                    break;
                }
                body.extend_from_slice(&tmp[..n]);
            }
        } else {
            let _ = stream.read_to_end(&mut body);
        }
    } else {
        let _ = stream.read_to_end(&mut body);
    }
    let mut raw: Vec<u8> = Vec::with_capacity(buf.len() + body.len());
    raw.extend_from_slice(&buf[..hdr_end]);
    raw.extend_from_slice(b"\r\n\r\n");
    raw.extend_from_slice(&body);
    parse_response(&raw)
}

/// 逐路径断言返回 404（E 白名单与 G 路径穿越共用）：非 404 或连接失败都记违规。
fn assert_404(port: u16, paths: &[&str], timeout: Duration) -> Vec<String> {
    let mut bad = Vec::new();
    for p in paths.iter().copied() {
        match http_request(port, p, &[], "GET", timeout) {
            Some((st, _, _)) => {
                if st != 404 {
                    bad.push(format!("{}→{}", p, st));
                }
            }
            None => bad.push(format!("{}→OSError", p)),
        }
    }
    bad
}

/// 解析 HTTP 响应：状态行 + 头部 + 正文。正文取法：Content-Length 优先，否则读到 EOF
/// （客户端发 `Connection: close`，服务端必关闭，故 EOF 兜底等价且稳健）。
fn parse_response(raw: &[u8]) -> Option<Resp> {
    let sep = find_subslice(raw, b"\r\n\r\n")?;
    let head = &raw[..sep];
    let body_all = &raw[sep + 4..];
    let head_str = String::from_utf8_lossy(head);
    let mut lines = head_str.split("\r\n");
    let status_line = lines.next()?;
    let mut parts = status_line.split(' ');
    let _http = parts.next()?;
    let code: u16 = parts.next()?.parse().ok()?;
    let mut headers: Vec<(String, String)> = Vec::new();
    let mut content_length: Option<usize> = None;
    let mut chunked = false;
    for line in lines {
        if line.is_empty() {
            continue;
        }
        if let Some(idx) = line.find(':') {
            let k = line[..idx].trim().to_string();
            let v = line[idx + 1..].trim().to_string();
            if k.eq_ignore_ascii_case("content-length") {
                content_length = v.parse().ok();
            }
            if k.eq_ignore_ascii_case("transfer-encoding")
                && v.to_ascii_lowercase().contains("chunked")
            {
                chunked = true;
            }
            headers.push((k, v));
        }
    }
    let body = if chunked {
        dechunk(body_all)
    } else if let Some(n) = content_length {
        body_all.iter().take(n).cloned().collect()
    } else {
        body_all.to_vec()
    };
    Some((code, headers, body))
}

fn dechunk(data: &[u8]) -> Vec<u8> {
    let mut out = Vec::new();
    let mut i = 0;
    while i < data.len() {
        let mut j = i;
        while j + 1 < data.len() && !(data[j] == b'\r' && data[j + 1] == b'\n') {
            j += 1;
        }
        let size_str = String::from_utf8_lossy(&data[i..j]);
        let size = usize::from_str_radix(size_str.trim(), 16).unwrap_or(0);
        i = j + 2;
        if size == 0 {
            break;
        }
        if i + size > data.len() {
            out.extend_from_slice(&data[i..]);
            break;
        }
        out.extend_from_slice(&data[i..i + size]);
        i += size + 2;
    }
    out
}

fn find_subslice(haystack: &[u8], needle: &[u8]) -> Option<usize> {
    if needle.is_empty() || haystack.len() < needle.len() {
        return None;
    }
    (0..=haystack.len() - needle.len()).find(|&i| &haystack[i..i + needle.len()] == needle)
}

fn hdr_get<'a>(headers: &'a [(String, String)], name: &str) -> Option<&'a str> {
    headers
        .iter()
        .find(|(k, _)| k.eq_ignore_ascii_case(name))
        .map(|(_, v)| v.as_str())
}

fn free_port() -> Option<u16> {
    let s = std::net::TcpListener::bind((HOST, 0)).ok()?;
    s.local_addr().ok().map(|a| a.port())
}

fn wait_ready(port: u16) -> bool {
    for _ in 0..80 {
        if http_request(
            port,
            "/",
            &[("Accept-Encoding", "identity")],
            "GET",
            Duration::from_secs(TIMEOUT),
        )
        .is_some()
        {
            return true;
        }
        std::thread::sleep(Duration::from_millis(100));
    }
    false
}

// ── gzip / DEFLATE Inflater（RFC 1952 + RFC 1951，纯 Rust）───────────────
struct BitReader<'a> {
    data: &'a [u8],
    byte_pos: usize,
    bit_pos: u32,
}

impl<'a> BitReader<'a> {
    fn new(data: &'a [u8]) -> Self {
        BitReader {
            data,
            byte_pos: 0,
            bit_pos: 0,
        }
    }
    fn bit(&mut self) -> Option<u32> {
        if self.byte_pos >= self.data.len() {
            return None;
        }
        let b = (self.data[self.byte_pos] >> self.bit_pos) & 1;
        self.bit_pos += 1;
        if self.bit_pos == 8 {
            self.bit_pos = 0;
            self.byte_pos += 1;
        }
        Some(b as u32)
    }
    fn bits(&mut self, n: u32) -> Option<u32> {
        let mut v = 0u32;
        for i in 0..n {
            v |= self.bit()? << i;
        }
        Some(v)
    }
    fn align_byte(&mut self) {
        if self.bit_pos != 0 {
            self.bit_pos = 0;
            self.byte_pos += 1;
        }
    }
}

const MAXBITLEN: usize = 15;

#[derive(Clone)]
struct Huffman {
    count: [u16; MAXBITLEN + 1],
    symbol: Vec<u16>,
}

fn build_huffman(lengths: &[u8]) -> Option<Huffman> {
    let n = lengths.len();
    let mut count = [0u16; MAXBITLEN + 1];
    for &l in lengths {
        if l as usize > MAXBITLEN {
            return None; // 码长非法（损坏输入）：防越界，直接降级为失败
        }
        count[l as usize] += 1;
    }
    count[0] = 0;
    // 超额（over-subscribed）校验：zlib 的 left 法；不足（incomplete）允许。
    let mut left: i32 = 1;
    for (len, c) in count.iter().enumerate().skip(1) {
        left <<= 1;
        left -= *c as i32;
        if left < 0 {
            return None;
        }
        let _ = len;
    }
    // canonical 起始偏移：offs[len] = Σ(count[1..len])；offs[1] = 0。
    let mut offs = [0u16; MAXBITLEN + 1];
    for len in 1..MAXBITLEN {
        offs[len + 1] = offs[len] + count[len];
    }
    let mut symbol = vec![0u16; n];
    for (s, &l) in lengths.iter().enumerate() {
        if l != 0 {
            symbol[offs[l as usize] as usize] = s as u16;
            offs[l as usize] += 1;
        }
    }
    Some(Huffman { count, symbol })
}

fn decode(br: &mut BitReader, h: &Huffman) -> Option<u16> {
    let mut code = 0i32;
    let mut first = 0i32;
    let mut index = 0i32;
    for len in 1..=MAXBITLEN {
        code |= br.bit()? as i32;
        let cnt = h.count[len] as i32;
        if code - first < cnt {
            return Some(h.symbol[(index + (code - first)) as usize]);
        }
        index += cnt;
        first += cnt;
        first <<= 1;
        code <<= 1;
    }
    None
}

const LENGTH_BASE: [u16; 29] = [
    3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131,
    163, 195, 227, 258,
];
const LENGTH_EXTRA: [u8; 29] = [
    0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0,
];
const DIST_BASE: [u16; 30] = [
    1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537,
    2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577,
];
const DIST_EXTRA: [u8; 30] = [
    0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13,
    13,
];

fn fixed_lit_lengths() -> Vec<u8> {
    let mut v = Vec::with_capacity(288);
    for s in 0..288u16 {
        let l = if s < 144 {
            8
        } else if s < 256 {
            9
        } else if s < 280 {
            7
        } else {
            8
        };
        v.push(l);
    }
    v
}

fn inflate_block(
    br: &mut BitReader,
    lit: &Huffman,
    dist: &Huffman,
    out: &mut Vec<u8>,
) -> Option<()> {
    loop {
        let sym = decode(br, lit)?;
        if sym == 256 {
            return Some(());
        } else if sym < 256 {
            out.push(sym as u8);
        } else {
            let idx = (sym - 257) as usize;
            if idx >= 29 {
                return None;
            }
            let length = LENGTH_BASE[idx] as usize + br.bits(LENGTH_EXTRA[idx] as u32)? as usize;
            let dsym = decode(br, dist)? as usize;
            if dsym >= 30 {
                return None;
            }
            let distance = DIST_BASE[dsym] as usize + br.bits(DIST_EXTRA[dsym] as u32)? as usize;
            if distance == 0 || distance > out.len() {
                return None;
            }
            let start = out.len() - distance;
            for k in 0..length {
                let b = out[start + k];
                out.push(b);
            }
        }
    }
}

fn inflate(data: &[u8]) -> Option<Vec<u8>> {
    let mut br = BitReader::new(data);
    let mut out: Vec<u8> = Vec::new();
    loop {
        let final_bit = br.bit()?;
        let btype = br.bits(2)?;
        match btype {
            0 => {
                br.align_byte();
                let len = br.bits(16)? as usize;
                let nlen = br.bits(16)? as usize;
                if (len as u16) != !(nlen as u16) {
                    return None;
                }
                for _ in 0..len {
                    out.push(br.bits(8)? as u8);
                }
            }
            1 => {
                let lit = build_huffman(&fixed_lit_lengths())?;
                let dist = build_huffman(&[5u8; 30])?;
                inflate_block(&mut br, &lit, &dist, &mut out)?;
            }
            2 => {
                let hlit = br.bits(5)? as usize + 257;
                let hdist = br.bits(5)? as usize + 1;
                let hclen = br.bits(4)? as usize + 4;
                const ORDER: [usize; 19] = [
                    16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15,
                ];
                let mut cl = [0u8; 19];
                for i in 0..hclen {
                    cl[ORDER[i]] = br.bits(3)? as u8;
                }
                let clh = build_huffman(&cl)?;
                let total = hlit + hdist;
                let mut lengths = vec![0u8; total];
                let mut i = 0;
                while i < total {
                    let sym = decode(&mut br, &clh)?;
                    match sym {
                        0..=15 => {
                            lengths[i] = sym as u8;
                            i += 1;
                        }
                        16 => {
                            let prev = *lengths.get(i.checked_sub(1)?).unwrap_or(&0);
                            let rep = br.bits(2)? as usize + 3;
                            for _ in 0..rep {
                                if i >= total {
                                    return None;
                                }
                                lengths[i] = prev;
                                i += 1;
                            }
                        }
                        17 => {
                            let rep = br.bits(3)? as usize + 3;
                            for _ in 0..rep {
                                if i >= total {
                                    return None;
                                }
                                lengths[i] = 0;
                                i += 1;
                            }
                        }
                        18 => {
                            let rep = br.bits(7)? as usize + 11;
                            for _ in 0..rep {
                                if i >= total {
                                    return None;
                                }
                                lengths[i] = 0;
                                i += 1;
                            }
                        }
                        _ => return None,
                    }
                }
                let lit = build_huffman(&lengths[..hlit])?;
                let dist = build_huffman(&lengths[hlit..])?;
                inflate_block(&mut br, &lit, &dist, &mut out)?;
            }
            _ => return None,
        }
        if final_bit == 1 {
            break;
        }
    }
    Some(out)
}

/// gzip 解压：解析 RFC 1952 头（含 FLG 可选字段）后解压 DEFLATE 流，忽略尾部 CRC/ISIZE。
fn gzip_decompress(data: &[u8]) -> Option<Vec<u8>> {
    if data.len() < 10 || data[0] != 0x1f || data[1] != 0x8b {
        return None;
    }
    let flg = data[3];
    let mut pos = 10usize;
    if flg & 0x04 != 0 {
        // FEXTRA
        if pos + 2 > data.len() {
            return None;
        }
        let xlen = data[pos] as usize | (data[pos + 1] as usize) << 8;
        pos += 2 + xlen;
    }
    if flg & 0x08 != 0 {
        // FNAME
        while pos < data.len() && data[pos] != 0 {
            pos += 1;
        }
        pos += 1;
    }
    if flg & 0x10 != 0 {
        // FCOMMENT
        while pos < data.len() && data[pos] != 0 {
            pos += 1;
        }
        pos += 1;
    }
    if flg & 0x02 != 0 {
        // FHCRC
        pos += 2;
    }
    if pos > data.len() {
        return None;
    }
    inflate(&data[pos..])
}

// ── 断言集 ───────────────────────────────────────────────────────────────
struct Ctx {
    index: PathBuf,
    server: PathBuf,
}

fn run_contract(port: u16, ctx: &Ctx) -> Vec<Row> {
    let mut out: Vec<Row> = Vec::new();
    let timeout = Duration::from_secs(TIMEOUT);

    // A 压缩 + 正文正确性
    let mut last_mod: Option<String> = None;
    match http_request(port, "/", &[("Accept-Encoding", "gzip")], "GET", timeout) {
        Some((st, hd, body)) => {
            let enc = hdr_get(&hd, "Content-Encoding").unwrap_or("");
            let ok0 = st == 200 && enc.eq_ignore_ascii_case("gzip");
            let mut ok = ok0;
            let mut detail = format!(
                "status={} encoding={}",
                st,
                hdr_get(&hd, "Content-Encoding").unwrap_or("None")
            );
            if ok {
                match gzip_decompress(&body) {
                    None => {
                        ok = false;
                        detail = "gzip 解压失败".to_string();
                    }
                    Some(plain) => {
                        let disk = std::fs::read(&ctx.index).unwrap_or_default();
                        if plain == disk {
                            detail = format!(
                                "gzip {} B → 解压 {} B，与磁盘逐字节相等",
                                body.len(),
                                plain.len()
                            );
                        } else {
                            ok = false;
                            detail = format!(
                                "解压正文与磁盘不符（{} vs {} 字节）",
                                plain.len(),
                                disk.len()
                            );
                        }
                    }
                }
            }
            last_mod = hdr_get(&hd, "Last-Modified").map(|s| s.to_string());
            out.push(Row {
                code: "A",
                name: "传输压缩（gzip）且正文逐字节正确",
                ok,
                detail,
            });
        }
        None => {
            out.push(Row {
                code: "A",
                name: "传输压缩（gzip）且正文逐字节正确",
                ok: false,
                detail: "OSError".to_string(),
            });
        }
    }

    // B 缓存语义
    match http_request(port, "/", &[], "GET", timeout) {
        Some((_st, hd, _)) => {
            let cc = hdr_get(&hd, "Cache-Control").unwrap_or("");
            let ok = !cc.to_ascii_lowercase().contains("no-store");
            out.push(Row {
                code: "B",
                name: "Cache-Control 不含 no-store（否则 304 不可达）",
                ok,
                detail: format!("Cache-Control='{cc}'"),
            });
        }
        None => {
            out.push(Row {
                code: "B",
                name: "Cache-Control 不含 no-store（否则 304 不可达）",
                ok: false,
                detail: "OSError".to_string(),
            });
        }
    }

    // C 条件请求 → 304
    let ims: Vec<(&str, &str)> = match &last_mod {
        Some(m) => vec![("If-Modified-Since", m.as_str())],
        None => vec![],
    };
    match http_request(port, "/", &ims, "GET", timeout) {
        Some((st, _hd, body)) => {
            let ok = st == 304 && body.is_empty();
            out.push(Row {
                code: "C",
                name: "条件请求回 304 且正文 0 字节",
                ok,
                detail: format!(
                    "status={} body={} B（Last-Modified={}）",
                    st,
                    body.len(),
                    last_mod.as_deref().unwrap_or("None")
                ),
            });
        }
        None => {
            out.push(Row {
                code: "C",
                name: "条件请求回 304 且正文 0 字节",
                ok: false,
                detail: "OSError".to_string(),
            });
        }
    }

    // D 目录列表
    let mut bad: Vec<String> = Vec::new();
    for p in ["/data/", "/tests/", "/script/", "/"] {
        match http_request(port, p, &[], "GET", timeout) {
            Some((st, _, _)) => {
                if p == "/" {
                    continue;
                }
                if st == 200 {
                    bad.push(format!("{}→200", p));
                }
            }
            None => bad.push(format!("{}→OSError", p)),
        }
    }
    out.push(Row {
        code: "D",
        name: "目录列表不可枚举（/data/、/tests/、/script/ 非 200）",
        ok: bad.is_empty(),
        detail: format!(
            "违规：{}",
            if bad.is_empty() {
                "无".to_string()
            } else {
                bad.join(", ")
            }
        ),
    });

    // E 白名单
    let bad = assert_404(
        port,
        &[
            "/index.html.bak-20260917",
            "/data/outline.txt.bak83",
            "/data/catalog.json",
            "/_prep_20260915/",
            "/server/README.md",
        ],
        timeout,
    );
    out.push(Row {
        code: "E",
        name: "docroot 白名单：备份与构建期件一律 404",
        ok: bad.is_empty(),
        detail: format!(
            "违规：{}",
            if bad.is_empty() {
                "无".to_string()
            } else {
                bad.join(", ")
            }
        ),
    });

    // F 安全头
    let need = [
        "X-Content-Type-Options",
        "Referrer-Policy",
        "X-Frame-Options",
    ];
    match http_request(port, "/", &[], "GET", timeout) {
        Some((_, hd, _)) => {
            let miss: Vec<&str> = need
                .iter()
                .copied()
                .filter(|n| hdr_get(&hd, n).is_none())
                .collect();
            out.push(Row {
                code: "F",
                name: "安全响应头齐备（nosniff/Referrer-Policy/XFO）",
                ok: miss.is_empty(),
                detail: format!(
                    "缺失：{}",
                    if miss.is_empty() {
                        "无".to_string()
                    } else {
                        miss.join(", ")
                    }
                ),
            });
        }
        None => {
            out.push(Row {
                code: "F",
                name: "安全响应头齐备（nosniff/Referrer-Policy/XFO）",
                ok: false,
                detail: "OSError".to_string(),
            });
        }
    }

    // G 路径穿越
    let bad = assert_404(
        port,
        &["/../AGENTS.md", "/%2e%2e%2fAGENTS.md", "/..%2fAGENTS.md"],
        timeout,
    );
    out.push(Row {
        code: "G",
        name: "路径穿越拦截（../ 与 %2e%2e%2f 一律 404）",
        ok: bad.is_empty(),
        detail: format!(
            "违规：{}",
            if bad.is_empty() {
                "无".to_string()
            } else {
                bad.join(", ")
            }
        ),
    });

    // H 新鲜度
    out.push(check_freshness(&ctx.server));
    out
}

fn mtime_string(epoch_secs: i64) -> String {
    // 渲染为 HTTP-date（GMT），形如 "Sun, 29 Nov 2026 09:57:15 GMT"。
    let dt = chrono::DateTime::from_timestamp(epoch_secs, 0).unwrap_or_default();
    dt.format("%a, %d %b %Y %H:%M:%S GMT").to_string()
}

fn parse_http_date(s: &str) -> Option<i64> {
    // 解析 HTTP-date "%a, %d %b %Y %H:%M:%S GMT" → Unix 秒。
    use chrono::NaiveDateTime;
    let cleaned = s.trim().trim_end_matches("GMT").trim();
    let naive = NaiveDateTime::parse_from_str(cleaned, "%a, %d %b %Y %H:%M:%S").ok()?;
    Some(naive.and_utc().timestamp())
}

fn check_freshness(server: &Path) -> Row {
    let name = "新鲜度：改写后立刻生效（压缩缓存不得陈旧）";
    let timeout = Duration::from_secs(TIMEOUT);
    let port = match free_port() {
        Some(p) => p,
        None => {
            return Row {
                code: "H",
                name,
                ok: false,
                detail: "临时实例未就绪".to_string(),
            };
        }
    };
    // 不用 canonicalize()：Windows 会返回 \\?\C:\... 扩展前缀，Python 侧 os.path.exists
    // 对 白名单件（assets/favicon.ico）判不存在，服务器启动即退出（实测 2026-12-07）。
    let root = std::env::temp_dir().join(format!("srvfresh_{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&root);
    let _ = std::fs::create_dir_all(&root);
    let idx = root.join("index.html");
    let _ = std::fs::write(&idx, "<html>v1</html>");
    let assets = root.join("assets");
    let _ = std::fs::create_dir_all(&assets);
    let _ = std::fs::write(assets.join("favicon.ico"), [0u8]);

    let child = Command::new(python_exe())
        .arg(server)
        .arg("--root")
        .arg(&root)
        .arg("--bind")
        .arg(HOST)
        .arg("--port")
        .arg(port.to_string())
        .arg("--no-pidfile")
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn();
    let mut child = match child {
        Ok(c) => c,
        Err(_) => {
            return Row {
                code: "H",
                name,
                ok: false,
                detail: "临时实例未就绪".to_string(),
            };
        }
    };

    let result = (|| -> Row {
        if !wait_ready(port) {
            return Row {
                code: "H",
                name,
                ok: false,
                detail: "临时实例未就绪".to_string(),
            };
        }
        let lm = http_request(
            port,
            "/",
            &[("Accept-Encoding", "identity")],
            "GET",
            timeout,
        )
        .and_then(|(_, hd, _)| hdr_get(&hd, "Last-Modified").map(|s| s.to_string()));
        // mtime 前进 2 秒
        let t = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map(|d| d.as_secs() as i64 + 2)
            .unwrap_or(0);
        set_file_mtime(&idx, t);
        let _ = std::fs::write(&idx, "<html>v2</html>");
        set_file_mtime(&idx, t);
        match http_request(
            port,
            "/",
            &[("If-Modified-Since", lm.as_deref().unwrap_or(""))],
            "GET",
            timeout,
        ) {
            Some((st, _, body)) => {
                let ok = st == 200 && body.windows(b"v2".len()).any(|w| w == b"v2");
                Row {
                    code: "H",
                    name,
                    ok,
                    detail: format!(
                        "status={} body={}（期望 200 + v2；若为 304 则缓存陈旧）",
                        st,
                        py_bytes_repr(&body[..body.len().min(24)])
                    ),
                }
            }
            None => Row {
                code: "H",
                name,
                ok: false,
                detail: "OSError".to_string(),
            },
        }
    })();

    let _ = child.kill();
    let _ = child.wait();
    let _ = std::fs::remove_dir_all(&root);
    result
}

fn set_file_mtime(path: &Path, epoch_secs: i64) {
    let ft = filetime_from_unix(epoch_secs);
    // File::open 只给 GENERIC_READ；Windows 的 SetFileTime 需 FILE_WRITE_ATTRIBUTES，
    // 只读句柄会静默失败（实测 2026-12-07：H 项改 mtime 无效→服务器仍判 304）。
    let _ = std::fs::OpenOptions::new()
        .write(true)
        .open(path)
        .and_then(|mut f| filetime_set(&mut f, ft));
}

// 简化 filetime：用 std::fs::File 的时间戳。这里用 platform set_file_times via
// std::fs::FileTimes（stable since 1.75）。
fn filetime_from_unix(secs: i64) -> std::fs::FileTimes {
    let t = SystemTime::UNIX_EPOCH + Duration::from_secs(secs.max(0) as u64);
    std::fs::FileTimes::new().set_modified(t)
}

fn filetime_set(f: &mut std::fs::File, times: std::fs::FileTimes) -> std::io::Result<()> {
    f.set_times(times)
}

// Python bytes %r 复刻（对 ASCII 可打印内容给出 b'...'）。
fn py_bytes_repr(b: &[u8]) -> String {
    let mut s = String::from("b'");
    for &c in b {
        match c {
            b'\'' => s.push_str("\\'"),
            b'\\' => s.push_str("\\\\"),
            b'\n' => s.push_str("\\n"),
            b'\r' => s.push_str("\\r"),
            b'\t' => s.push_str("\\t"),
            0x20..=0x7e => s.push(c as char),
            _ => s.push_str(&format!("\\x{:02x}", c)),
        }
    }
    s.push('\'');
    s
}

// ── 内置缺陷服务器（判据非空自检用）─────────────────────────────────────
// 复刻 SimpleHTTPRequestHandler + no-store 的形态：HTTP/1.0，无压缩、no-store、开目录列表、无安全头。
fn start_defective(port: u16) -> Option<(std::net::TcpListener, PathBuf)> {
    let root = std::env::temp_dir().join(format!("srvbad_{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&root);
    let _ = std::fs::create_dir_all(&root);
    let _ = std::fs::write(root.join("index.html"), "<html>bad</html>");
    let data = root.join("data");
    let _ = std::fs::create_dir_all(&data);
    let _ = std::fs::write(data.join("outline.txt.bak83"), "x");
    let listener = std::net::TcpListener::bind((HOST, port)).ok()?;
    Some((listener, root))
}

fn serve_defective(listener: std::net::TcpListener, root: PathBuf) {
    for stream in listener.incoming().flatten() {
        let root = root.clone();
        std::thread::spawn(move || {
            let _ = handle_defective(stream, root);
        });
    }
}

fn handle_defective(mut stream: std::net::TcpStream, root: PathBuf) -> std::io::Result<()> {
    let mut buf = [0u8; 8192];
    let n = stream.read(&mut buf)?;
    if n == 0 {
        return Ok(());
    }
    let req = String::from_utf8_lossy(&buf[..n]);
    let path = req.split_whitespace().nth(1).unwrap_or("/").to_string();
    let ims = req
        .lines()
        .find(|l| l.to_ascii_lowercase().starts_with("if-modified-since:"))
        .and_then(|l| l.split_once(':').map(|x| x.1))
        .map(|s| s.trim().to_string());

    let decoded = url_decode(&path);
    let clean = decoded.split('?').next().unwrap_or("");
    let trimmed = clean.trim_end_matches('/');
    let rel = trimmed.trim_start_matches('/');
    let target = if rel.is_empty() { "index.html" } else { rel };

    let full = root.join(target);
    let meta = match std::fs::metadata(&full) {
        Ok(m) => m,
        Err(_) => {
            // 404
            stream.write_all(b"HTTP/1.0 404 Not Found\r\n")?;
            write_defective_headers(&mut stream, None, None, true)?;
            stream.write_all(b"HTTP 404\n")?;
            return Ok(());
        }
    };

    if meta.is_dir() {
        // 目录列表（SimpleHTTPRequestHandler 对目录回 200 列表）
        stream.write_all(b"HTTP/1.0 200 OK\r\n")?;
        write_defective_headers(&mut stream, None, None, true)?;
        stream.write_all(b"<html><body>Directory listing</body></html>")?;
        return Ok(());
    }

    // 文件：条件请求命中 → 304
    let lm = meta
        .modified()
        .ok()
        .and_then(|t| t.duration_since(UNIX_EPOCH).ok())
        .map(|d| d.as_secs() as i64);
    let lm_str = lm.map(mtime_string);

    let not_modified = match (&ims, lm) {
        (Some(ims), Some(lm)) => parse_http_date(ims)
            .map(|ims_t| lm <= ims_t)
            .unwrap_or(false),
        _ => false,
    };
    if not_modified {
        stream.write_all(b"HTTP/1.0 304 Not Modified\r\n")?;
        write_defective_headers(&mut stream, None, lm_str.as_deref(), false)?;
        return Ok(());
    }

    let content = std::fs::read_to_string(&full).unwrap_or_default();
    stream.write_all(b"HTTP/1.0 200 OK\r\n")?;
    write_defective_headers(&mut stream, lm, lm_str.as_deref(), true)?;
    stream.write_all(content.as_bytes())?;
    Ok(())
}

fn write_defective_headers(
    stream: &mut std::net::TcpStream,
    last_mod: Option<i64>,
    last_mod_str: Option<&str>,
    _with_body: bool,
) -> std::io::Result<()> {
    // 复刻 _DefectiveHandler：Cache-Control: no-store... + Expires: 0，无安全头、无压缩。
    stream.write_all(b"Cache-Control: no-store, no-cache, must-revalidate\r\n")?;
    stream.write_all(b"Expires: 0\r\n")?;
    if let Some(lm) = last_mod_str {
        stream.write_all(format!("Last-Modified: {}\r\n", lm).as_bytes())?;
    }
    let _ = last_mod;
    stream.write_all(b"\r\n")?;
    Ok(())
}

fn url_decode(s: &str) -> String {
    let bytes = s.as_bytes();
    let mut out = Vec::new();
    let mut i = 0;
    while i < bytes.len() {
        match bytes[i] {
            b'%' if i + 2 < bytes.len() => {
                let h = hex_val(bytes[i + 1]);
                let l = hex_val(bytes[i + 2]);
                if let (Some(h), Some(l)) = (h, l) {
                    out.push(h * 16 + l);
                    i += 3;
                } else {
                    out.push(bytes[i]);
                    i += 1;
                }
            }
            b'+' => {
                out.push(b' ');
                i += 1;
            }
            c => {
                out.push(c);
                i += 1;
            }
        }
    }
    String::from_utf8_lossy(&out).into_owned()
}

fn hex_val(b: u8) -> Option<u8> {
    match b {
        b'0'..=b'9' => Some(b - b'0'),
        b'a'..=b'f' => Some(b - b'a' + 10),
        b'A'..=b'F' => Some(b - b'A' + 10),
        _ => None,
    }
}

// ── 报告 / 主流程 ───────────────────────────────────────────────────────
fn report(rows: &[Row], title: &str) -> (usize, String) {
    let mut s = String::new();
    s.push_str(&"=".repeat(72));
    s.push('\n');
    s.push_str(title);
    s.push('\n');
    s.push_str(&"=".repeat(72));
    s.push('\n');
    let mut fails = 0usize;
    for r in rows {
        let tag = if r.ok { "PASS" } else { "FAIL" };
        s.push_str(&format!(
            "  [{}] {:<6} {:<44} {}\n",
            tag, r.code, r.name, r.detail
        ));
        if !r.ok {
            fails += 1;
        }
    }
    s.push_str(&"-".repeat(72));
    s.push('\n');
    s.push_str(&format!("  合计 {} 项，FAIL {} 项\n", rows.len(), fails));
    (fails, s)
}

struct Opts {
    port: Option<u16>,
    base: String,
    selftest: bool,
    keep: bool,
    record: String,
}

type Parse = crate::cli_io::Parsed<Opts>;

fn parse(args: &[String]) -> Parse {
    let mut port: Option<u16> = None;
    let mut base = String::new();
    let mut selftest = false;
    let mut keep = false;
    let mut record = String::new();
    let mut i = 0;
    let mut unknown: Vec<String> = Vec::new();
    while i < args.len() {
        let a = args[i].as_str();
        match a {
            "-h" | "--help" => return Parse::Help,
            "--selftest" => selftest = true,
            "--keep" => keep = true,
            "--port" => match args.get(i + 1) {
                None => return Parse::Err("argument --port: expected one argument".into()),
                Some(v) => match v.parse::<u16>() {
                    Ok(p) => {
                        port = Some(p);
                        i += 1;
                    }
                    Err(_) => {
                        return Parse::Err(format!("argument --port: invalid int value: '{}'", v));
                    }
                },
            },
            "--base" => match args.get(i + 1) {
                None => return Parse::Err("argument --base: expected one argument".into()),
                Some(v) => {
                    base = v.clone();
                    i += 1;
                }
            },
            "--record" => match args.get(i + 1) {
                None => return Parse::Err("argument --record: expected one argument".into()),
                Some(v) => {
                    record = v.clone();
                    i += 1;
                }
            },
            _ => unknown.push(a.to_string()),
        }
        i += 1;
    }
    if !unknown.is_empty() {
        return Parse::Err(format!("unrecognized arguments: {}", unknown.join(" ")));
    }
    Parse::Opts(Opts {
        port,
        base,
        selftest,
        keep,
        record,
    })
}

fn paths(root: &Path) -> (PathBuf, PathBuf) {
    let base = root.join("05-卷册大纲").join("目录");
    let index = base.join("index.html");
    let server = root
        .join("00-编纂规则与格式规范")
        .join("01-规则")
        .join("脚本与命令")
        .join("serve_refactor2026.py");
    (server, index)
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let opts = match dispatch(parse(args), HELP, USAGE, PROG) {
        Ok(o) => o,
        Err(code) => return Ok(code),
    };

    if opts.selftest {
        return Ok(cmd_selftest(root));
    }

    let (server, index) = paths(root);
    if !server.is_file() {
        flush("", &format!("依赖缺失：找不到 {}\n", server.display()));
        return Ok(ExitCode::from(2));
    }
    if !index.is_file() {
        flush("", &format!("依赖缺失：找不到 {}\n", index.display()));
        return Ok(ExitCode::from(2));
    }

    if !opts.base.is_empty() {
        let port: u16 = opts
            .base
            .rsplit(':')
            .next()
            .unwrap_or("")
            .trim_end_matches('/')
            .parse()
            .unwrap_or(0);
        let ctx = Ctx {
            index: index.clone(),
            server: server.clone(),
        };
        let rows = run_contract(port, &ctx);
        let title = format!("服务器契约门禁（外部目标 {}）", opts.base);
        let (fails, rep) = report(&rows, &title);
        let mut out = rep;
        if !opts.record.is_empty() {
            write_record(
                &opts.record,
                &rows,
                &title,
                if fails != 0 { 1 } else { 0 },
                &ctx,
            );
            out.push_str(&format!("  record: {}\n", shown_path(&opts.record)));
        }
        flush(&out, "");
        return Ok(ExitCode::from(if fails != 0 { 1 } else { 0 }));
    }

    let port = opts.port.or_else(free_port).unwrap_or(0);
    let title = format!("服务器契约门禁（第十一件）：{}:{}", HOST, port);

    let (server, _idx) = paths(root);
    let mut child = Command::new(python_exe())
        .arg(&server)
        .arg("--bind")
        .arg(HOST)
        .arg("--port")
        .arg(port.to_string())
        .arg("--no-pidfile")
        .stdout(Stdio::null())
        .stderr(Stdio::piped())
        .spawn()?;

    let ctx = Ctx {
        index: index.clone(),
        server: server.clone(),
    };
    let rows;
    let rep;
    {
        if !wait_ready(port) {
            // 先杀后读：服务器进程仍活着时 read_to_string 会等 stderr EOF 而永久阻塞。
            let _ = child.kill();
            let _ = child.wait();
            let mut err = String::new();
            if let Some(se) = child.stderr.as_mut() {
                let _ = se.read_to_string(&mut err);
            }
            flush("", &format!("服务器未就绪（port={}）：\n{}\n", port, err));
            return Ok(ExitCode::from(2));
        }
        rows = run_contract(port, &ctx);
        let (fails, r) = report(&rows, &title);
        rep = (fails, r);
    }
    if !opts.keep {
        let _ = child.kill();
        let _ = child.wait();
    }
    let (fails, r) = rep;
    let mut out = r;
    if !opts.record.is_empty() {
        write_record(
            &opts.record,
            &rows,
            &title,
            if fails != 0 { 1 } else { 0 },
            &ctx,
        );
        out.push_str(&format!("  record: {}\n", shown_path(&opts.record)));
    }
    flush(&out, "");
    Ok(ExitCode::from(if fails != 0 { 1 } else { 0 }))
}

fn shown_path(s: &str) -> String {
    if cfg!(windows) {
        s.replace('/', "\\")
    } else {
        s.to_string()
    }
}

fn json_esc(s: &str) -> String {
    let mut o = String::from("\"");
    for c in s.chars() {
        match c {
            '"' => o.push_str("\\\""),
            '\\' => o.push_str("\\\\"),
            '\n' => o.push_str("\\n"),
            '\r' => o.push_str("\\r"),
            '\t' => o.push_str("\\t"),
            c if (c as u32) < 0x20 => o.push_str(&format!("\\u{:04x}", c as u32)),
            c => o.push(c),
        }
    }
    o.push('"');
    o
}

fn hex_lower(b: &[u8]) -> String {
    b.iter().map(|x| format!("{x:02x}")).collect()
}

fn file_info_json(path: &Path) -> String {
    let shown = json_esc(&path.display().to_string());
    if !path.is_file() {
        return format!("{{\"path\": {shown}, \"exists\": false}}");
    }
    let bytes = std::fs::read(path).unwrap_or_default();
    let sha = hex_lower(&Sha256::digest(&bytes));
    format!(
        "{{\"path\": {shown}, \"exists\": true, \"bytes\": {}, \"sha256\": \"{sha}\"}}",
        bytes.len()
    )
}

fn write_record(path: &str, rows: &[Row], title: &str, exit_code: i32, ctx: &Ctx) {
    let tb = chrono::Local::now().to_rfc3339_opts(chrono::SecondsFormat::Secs, false);
    let cmd = std::env::args().collect::<Vec<_>>().join(" ");
    let crit: Vec<String> = rows
        .iter()
        .map(|r| {
            format!(
                "{{\"id\": {}, \"name\": {}, \"result\": {}, \"detail\": {}}}",
                json_esc(r.code),
                json_esc(r.name),
                json_esc(if r.ok { "PASS" } else { "FAIL" }),
                json_esc(&r.detail)
            )
        })
        .collect();
    let fails: Vec<String> = rows
        .iter()
        .filter(|r| !r.ok)
        .map(|r| {
            format!(
                "{{\"check_id\": {}, \"reason\": {}}}",
                json_esc(r.code),
                json_esc(&r.detail)
            )
        })
        .collect();
    let line = format!(
        "{{\"schema_version\": \"gate-record-v1\", \"gate\": {{\"id\": \"第十一件\", \"script\": \"audit_server_contract.py\", \"stage\": \"G4\"}}, \"increment\": {}, \"input_version\": {{\"index\": {}, \"server\": {}}}, \"role\": {{\"author\": \"gate\", \"reviewer\": \"未指派\", \"approver\": \"未指派\"}}, \"criteria\": [{}], \"verdict\": \"{}\", \"evidence\": {{\"command\": {}, \"exit_code\": {}, \"title\": {}}}, \"failures\": [{}], \"formal_review\": \"未指派\", \"time_basis\": {}}}\n",
        json_esc(title),
        file_info_json(&ctx.index),
        file_info_json(&ctx.server),
        crit.join(", "),
        if exit_code == 0 { "PASS" } else { "FAIL" },
        json_esc(&cmd),
        exit_code,
        json_esc(title),
        fails.join(", "),
        json_esc(&tb)
    );
    if let Some(parent) = Path::new(path).parent() {
        if !parent.as_os_str().is_empty() {
            let _ = std::fs::create_dir_all(parent);
        }
    }
    if let Ok(mut f) = std::fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open(path)
    {
        use std::io::Write as _;
        let _ = f.write_all(line.as_bytes());
    }
}

fn python_exe() -> String {
    for cand in ["python", "python3", "py"] {
        if which(cand).is_some() {
            // 必须返回绝对路径：裸名会让 Windows 先搜当前目录（CWE-426）。
            return exe_resolve::resolve(cand).to_string_lossy().into_owned();
        }
    }
    exe_resolve::resolve("python")
        .to_string_lossy()
        .into_owned()
}

fn which(name: &str) -> Option<PathBuf> {
    let paths = std::env::var_os("PATH")?;
    for dir in std::env::split_paths(&paths) {
        let p = dir.join(name);
        if p.is_file() {
            return Some(p);
        }
    }
    None
}

fn cmd_selftest(root: &Path) -> ExitCode {
    let (server, _) = paths(root); // 取真实 serve_refactor2026.py（H 项自起临时实例用）；下方 root 会被缺陷服务器临时目录遮蔽
    let port = match free_port() {
        Some(p) => p,
        None => {
            eprintln!("自检失败：无法分配端口");
            return ExitCode::from(2);
        }
    };
    let (listener, root) = match start_defective(port) {
        Some(x) => x,
        None => {
            eprintln!("自检失败：内置缺陷服务器未就绪");
            return ExitCode::from(2);
        }
    };
    let h = std::thread::spawn(move || serve_defective(listener, root));
    let _ = h;

    if !wait_ready(port) {
        eprintln!("自检失败：内置缺陷服务器未就绪");
        return ExitCode::from(2);
    }
    let ctx = Ctx {
        index: PathBuf::from("nonexistent-index"), // A 项会解压失败，符合缺陷服务器无 gzip 语义
        server,
    };
    let rows = run_contract(port, &ctx);
    let title = "判据非空自检：内置缺陷服务器（预期 A/B/D/F 必 FAIL）";
    let (fails, rep) = report(&rows, title);

    let got: Vec<&str> = rows.iter().filter(|r| !r.ok).map(|r| r.code).collect();
    let need = ["A", "B", "D", "F"];
    let missing: Vec<&str> = need.iter().copied().filter(|c| !got.contains(c)).collect();

    let mut out = rep;
    if missing.is_empty() {
        out.push_str(&format!(
            "  ✅ 判据非空：A/B/D/F 全部命中（共 {} 项 FAIL），判据具判别力\n",
            fails
        ));
        flush(&out, "");
        ExitCode::SUCCESS
    } else {
        out.push_str(&format!(
            "  ❌ 判据可能为空：未命中 {}（实际 FAIL 集 = {}）\n",
            missing.join(", "),
            if got.is_empty() {
                "空".to_string()
            } else {
                got.join(",")
            }
        ));
        flush(&out, "");
        ExitCode::from(1)
    }
}
