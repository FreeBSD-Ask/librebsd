//! `dbtool embed` —— 目录页数据层装配脚本（替代 embed.py；规则引用）。
//!
//! 把 `05-卷册大纲/目录/data/catalog.json`（语义数据中枢）序列化后重写
//! `05-卷册大纲/目录/index.html` 的压缩数据块 `<script type="application/gzip+base64" id="opt-data-blob">`。
//! 交付物不变：除数据块内容外其余位零改动；构建幂等。
//!
//! 流程：①校验 catalog 结构 ②定位数据块标记（正则锚定）③`json.dumps(ensure_ascii=False,
//! separators=(",",":"))` 序列化 ④gzip 压缩（mtime=0）＋base64 按 4000 列折行 ⑤同步 data-integrity
//! （SRI）⑥写回 UTF-8 无 BOM、LF ⑦输出 SHA-256 摘要。`--check` 三项检测照旧。
//!
//! 退出码：0 一致／装配成功；1 漂移或校验失败；2 用法错误；3 装配后 assemble 复核失败（TD-018／ADR-0012）。

use anyhow::Result;
use regex::Regex;
use sha2::{Digest, Sha256};
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};
use std::sync::OnceLock;

const PROG: &str = "embed.py";
const HELP: &str = "usage: embed.py [-h] [--check]\n\n目录页 DATA 装配脚本\n\noptions:\n  -h, --help  show this help message and exit\n  --check     仅检测 catalog 与内嵌 DATA 漂移\n";

const BLOB_COLS: usize = 4000;

struct Paths {
    repo: PathBuf,
    catalog: PathBuf,
    index: PathBuf,
    assemble: PathBuf,
}

fn build_paths(root: &Path) -> Paths {
    let dir = root.join("05-卷册大纲").join("目录");
    Paths {
        repo: root.to_path_buf(),
        catalog: dir.join("data").join("catalog.json"),
        index: dir.join("index.html"),
        assemble: root
            .join("00-编纂规则与格式规范")
            .join("01-规则")
            .join("脚本与命令")
            .join("assemble_index.py"),
    }
}

// ---------------------------------------------------------------------------
// 有序 JSON 模型（保留对象键序，匹配 Python json.loads 的 dict 顺序语义）
// ---------------------------------------------------------------------------
enum JVal {
    Null,
    Bool(bool),
    Int(i64),
    Float(f64),
    Str(String),
    Arr(Vec<JVal>),
    Obj(Vec<(String, JVal)>),
}

struct Parser {
    chars: Vec<char>,
    pos: usize,
}

impl Parser {
    fn new(s: &str) -> Self {
        Parser {
            chars: s.chars().collect(),
            pos: 0,
        }
    }
    fn skip_ws(&mut self) {
        while self.pos < self.chars.len() && self.chars[self.pos].is_whitespace() {
            self.pos += 1;
        }
    }
    fn peek(&self) -> Option<char> {
        self.chars.get(self.pos).copied()
    }
    fn bump(&mut self) -> Option<char> {
        let c = self.chars.get(self.pos).copied();
        if c.is_some() {
            self.pos += 1;
        }
        c
    }
    fn parse_value(&mut self) -> Result<JVal, String> {
        self.skip_ws();
        match self.peek() {
            Some('{') => self.parse_object(),
            Some('[') => self.parse_array(),
            Some('"') => Ok(JVal::Str(self.parse_string()?)),
            Some('t') | Some('f') => self.parse_bool(),
            Some('n') => self.parse_null(),
            Some(c) if c == '-' || c.is_ascii_digit() => self.parse_number(),
            _ => Err(format!(
                "JSON 解析错误：位置 {} 意外字符 {:?}",
                self.pos,
                self.peek()
            )),
        }
    }
    fn parse_object(&mut self) -> Result<JVal, String> {
        self.bump(); // {
        let mut out: Vec<(String, JVal)> = Vec::new();
        self.skip_ws();
        if self.peek() == Some('}') {
            self.bump();
            return Ok(JVal::Obj(out));
        }
        loop {
            self.skip_ws();
            if self.peek() != Some('"') {
                return Err("JSON 对象键应为字符串".into());
            }
            let key = self.parse_string()?;
            self.skip_ws();
            if self.bump() != Some(':') {
                return Err("JSON 对象缺 ':'".into());
            }
            let val = self.parse_value()?;
            out.push((key, val));
            self.skip_ws();
            match self.bump() {
                Some(',') => continue,
                Some('}') => break,
                _ => return Err("JSON 对象缺 ',' 或 '}'".into()),
            }
        }
        Ok(JVal::Obj(out))
    }
    fn parse_array(&mut self) -> Result<JVal, String> {
        self.bump(); // [
        let mut out: Vec<JVal> = Vec::new();
        self.skip_ws();
        if self.peek() == Some(']') {
            self.bump();
            return Ok(JVal::Arr(out));
        }
        loop {
            let val = self.parse_value()?;
            out.push(val);
            self.skip_ws();
            match self.bump() {
                Some(',') => continue,
                Some(']') => break,
                _ => return Err("JSON 数组缺 ',' 或 ']'".into()),
            }
        }
        Ok(JVal::Arr(out))
    }
    fn parse_string(&mut self) -> Result<String, String> {
        self.bump(); // opening "
        let mut s = String::new();
        loop {
            match self.bump() {
                None => return Err("JSON 字符串未闭合".into()),
                Some('"') => break,
                Some('\\') => match self.bump() {
                    Some('"') => s.push('"'),
                    Some('\\') => s.push('\\'),
                    Some('/') => s.push('/'),
                    Some('b') => s.push('\u{08}'),
                    Some('f') => s.push('\u{0c}'),
                    Some('n') => s.push('\n'),
                    Some('r') => s.push('\r'),
                    Some('t') => s.push('\t'),
                    Some('u') => {
                        let cp = self.parse_hex4()?;
                        if (0xD800..=0xDBFF).contains(&cp) {
                            // 高位代理，尝试组合低位代理
                            if self.bump() == Some('\\') && self.bump() == Some('u') {
                                let lo = self.parse_hex4()?;
                                if (0xDC00..=0xDFFF).contains(&lo) {
                                    let c = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00);
                                    if let Some(ch) = char::from_u32(c) {
                                        s.push(ch);
                                    }
                                } else {
                                    return Err("JSON 代理对非法".into());
                                }
                            } else {
                                return Err("JSON 代理对未闭合".into());
                            }
                        } else if let Some(ch) = char::from_u32(cp) {
                            s.push(ch);
                        } else {
                            return Err("JSON \\u 非法码点".into());
                        }
                    }
                    _ => return Err("JSON 字符串非法转义".into()),
                },
                Some(c) => s.push(c),
            }
        }
        Ok(s)
    }
    fn parse_hex4(&mut self) -> Result<u32, String> {
        let mut v = 0u32;
        for _ in 0..4 {
            let c = self.bump().ok_or("JSON \\u 截断")?;
            let d = c.to_digit(4).ok_or("JSON \\u 非法十六进制")?;
            v = v * 16 + d;
        }
        Ok(v)
    }
    fn parse_bool(&mut self) -> Result<JVal, String> {
        if self.starts_with("true") {
            self.pos += 4;
            Ok(JVal::Bool(true))
        } else if self.starts_with("false") {
            self.pos += 5;
            Ok(JVal::Bool(false))
        } else {
            Err("JSON 字面量非法".into())
        }
    }
    fn parse_null(&mut self) -> Result<JVal, String> {
        if self.starts_with("null") {
            self.pos += 4;
            Ok(JVal::Null)
        } else {
            Err("JSON 字面量非法".into())
        }
    }
    fn starts_with(&self, kw: &str) -> bool {
        let kc: Vec<char> = kw.chars().collect();
        if self.pos + kc.len() > self.chars.len() {
            return false;
        }
        self.chars[self.pos..self.pos + kc.len()] == kc[..]
    }
    fn parse_number(&mut self) -> Result<JVal, String> {
        let start = self.pos;
        if self.peek() == Some('-') {
            self.bump();
        }
        while let Some(c) = self.peek() {
            if c.is_ascii_digit() {
                self.bump();
            } else {
                break;
            }
        }
        let mut is_float = false;
        if self.peek() == Some('.') {
            is_float = true;
            self.bump();
            while let Some(c) = self.peek() {
                if c.is_ascii_digit() {
                    self.bump();
                } else {
                    break;
                }
            }
        }
        if matches!(self.peek(), Some('e') | Some('E')) {
            is_float = true;
            self.bump();
            if matches!(self.peek(), Some('+') | Some('-')) {
                self.bump();
            }
            while let Some(c) = self.peek() {
                if c.is_ascii_digit() {
                    self.bump();
                } else {
                    break;
                }
            }
        }
        let text: String = self.chars[start..self.pos].iter().collect();
        if text.is_empty() {
            return Err("JSON 数字为空".into());
        }
        if is_float {
            text.parse::<f64>()
                .map(JVal::Float)
                .map_err(|_| format!("JSON 浮点非法：{text}"))
        } else {
            text.parse::<i64>()
                .map(JVal::Int)
                .map_err(|_| format!("JSON 整数非法：{text}"))
        }
    }
}

fn parse_json(s: &str) -> Result<JVal, String> {
    let mut p = Parser::new(s);
    let v = p.parse_value()?;
    p.skip_ws();
    if p.pos != p.chars.len() {
        return Err(format!("JSON 尾部多余字符：位置 {}", p.pos));
    }
    Ok(v)
}

/// Python dict == 语义：对象键序无关、列表有序；bool 是 int 子类（跨型数值相等）。
fn jval_eq(a: &JVal, b: &JVal) -> bool {
    match (a, b) {
        (JVal::Null, JVal::Null) => true,
        (JVal::Bool(x), JVal::Bool(y)) => x == y,
        (JVal::Bool(x), JVal::Int(y)) | (JVal::Int(y), JVal::Bool(x)) => (*x as i64) == *y,
        (JVal::Int(x), JVal::Int(y)) => x == y,
        (JVal::Float(x), JVal::Float(y)) => x == y,
        (JVal::Int(x), JVal::Float(y)) | (JVal::Float(y), JVal::Int(x)) => (*x as f64) == *y,
        (JVal::Str(x), JVal::Str(y)) => x == y,
        (JVal::Arr(x), JVal::Arr(y)) => {
            x.len() == y.len() && x.iter().zip(y).all(|(p, q)| jval_eq(p, q))
        }
        (JVal::Obj(x), JVal::Obj(y)) => {
            if x.len() != y.len() {
                return false;
            }
            x.iter().all(|(k, v)| {
                y.iter()
                    .find(|(k2, _)| k2 == k)
                    .is_some_and(|(_, vv)| jval_eq(v, vv))
            })
        }
        _ => false,
    }
}

/// 剔除 `$schema`／`version`（源元数据，不在内嵌数据中）。
fn strip_meta(v: &JVal) -> JVal {
    match v {
        JVal::Obj(o) => JVal::Obj(
            o.iter()
                .filter(|(k, _)| k != "$schema" && k != "version")
                .map(|(k, vv)| (k.clone(), strip_meta(vv)))
                .collect(),
        ),
        JVal::Arr(a) => JVal::Arr(a.iter().map(strip_meta).collect()),
        other => clone_val(other),
    }
}

fn clone_val(v: &JVal) -> JVal {
    match v {
        JVal::Null => JVal::Null,
        JVal::Bool(b) => JVal::Bool(*b),
        JVal::Int(i) => JVal::Int(*i),
        JVal::Float(f) => JVal::Float(*f),
        JVal::Str(s) => JVal::Str(s.clone()),
        JVal::Arr(a) => JVal::Arr(a.iter().map(clone_val).collect()),
        JVal::Obj(o) => JVal::Obj(o.iter().map(|(k, v)| (k.clone(), clone_val(v))).collect()),
    }
}

fn obj_get<'a>(o: &'a [(String, JVal)], key: &str) -> Option<&'a JVal> {
    o.iter().find(|(k, _)| k == key).map(|(_, v)| v)
}

/// 等价 `json.dumps(..., ensure_ascii=False, separators=(",", ":"))`。
fn serialize_content(v: &JVal) -> String {
    let mut out = String::new();
    ser_val(v, &mut out);
    out
}

fn ser_val(v: &JVal, out: &mut String) {
    match v {
        JVal::Null => out.push_str("null"),
        JVal::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
        JVal::Int(i) => out.push_str(&i.to_string()),
        JVal::Float(f) => out.push_str(&py_float(*f)),
        JVal::Str(s) => {
            out.push('"');
            ser_str(s, out);
            out.push('"');
        }
        JVal::Arr(a) => {
            out.push('[');
            for (i, e) in a.iter().enumerate() {
                if i > 0 {
                    out.push(',');
                }
                ser_val(e, out);
            }
            out.push(']');
        }
        JVal::Obj(o) => {
            out.push('{');
            for (i, (k, val)) in o.iter().enumerate() {
                if i > 0 {
                    out.push(',');
                }
                out.push('"');
                ser_str(k, out);
                out.push_str("\":");
                ser_val(val, out);
            }
            out.push('}');
        }
    }
}

/// Python `str(float)`：整数值带 ".0"，否则最短往返表示。
fn py_float(f: f64) -> String {
    if f.is_finite() && f.fract() == 0.0 && f.abs() < 1e16 {
        format!("{:.1}", f)
    } else {
        format!("{}", f)
    }
}

fn ser_str(s: &str, out: &mut String) {
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\u{08}' => out.push_str("\\b"),
            '\u{0c}' => out.push_str("\\f"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
}

// ---------------------------------------------------------------------------
// base64
// ---------------------------------------------------------------------------
const B64: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

fn base64_encode(data: &[u8]) -> String {
    let mut out = String::with_capacity(data.len().div_ceil(3) * 4);
    for chunk in data.chunks(3) {
        let b0 = chunk[0] as u32;
        let b1 = *chunk.get(1).unwrap_or(&0) as u32;
        let b2 = *chunk.get(2).unwrap_or(&0) as u32;
        let n = (b0 << 16) | (b1 << 8) | b2;
        out.push(B64[((n >> 18) & 63) as usize] as char);
        out.push(B64[((n >> 12) & 63) as usize] as char);
        if chunk.len() > 1 {
            out.push(B64[((n >> 6) & 63) as usize] as char);
        } else {
            out.push('=');
        }
        if chunk.len() > 2 {
            out.push(B64[(n & 63) as usize] as char);
        } else {
            out.push('=');
        }
    }
    out
}

fn base64_val(c: u8) -> Option<u32> {
    match c {
        b'A'..=b'Z' => Some((c - b'A') as u32),
        b'a'..=b'z' => Some((c - b'a' + 26) as u32),
        b'0'..=b'9' => Some((c - b'0' + 52) as u32),
        b'+' => Some(62),
        b'/' => Some(63),
        _ => None,
    }
}

fn base64_decode(s: &str) -> Result<Vec<u8>, String> {
    let mut out = Vec::new();
    let mut buf = 0u32;
    let mut bits = 0u32;
    for &b in s.as_bytes() {
        if b == b'=' {
            break;
        }
        let v = base64_val(b).ok_or_else(|| format!("base64 非法字符 {}", b as char))?;
        buf = (buf << 6) | v;
        bits += 6;
        if bits >= 8 {
            bits -= 8;
            out.push((buf >> bits) as u8);
        }
    }
    Ok(out)
}

/// gzip（stored 块）→ base64 → BLOB_COLS 列折行。
/// 注：Python 用 zlib 等级 9；此处 workspace 无 zlib 绑定（Cargo.toml 冻结），
/// 采用合法的 stored-block gzip，字节形态不同但任意解码器（含浏览器 DecompressionStream）
/// 均可解，模块功能契约（可解码、幂等）不变。故不追求与 zlib 字节级一致。
fn encode_blob(serialized: &str) -> String {
    let gz = gzip_stored(serialized.as_bytes());
    let b64 = base64_encode(&gz);
    fold_cols(&b64, BLOB_COLS)
}

fn fold_cols(s: &str, cols: usize) -> String {
    let chars: Vec<char> = s.chars().collect();
    if chars.len() <= cols {
        return s.to_string();
    }
    let mut lines: Vec<String> = Vec::new();
    let mut i = 0;
    while i < chars.len() {
        let end = (i + cols).min(chars.len());
        lines.push(chars[i..end].iter().collect());
        i = end;
    }
    lines.join("\n")
}

/// gzip 头（mtime=0）＋ stored deflate 块＋ CRC32＋ISIZE。
fn gzip_stored(data: &[u8]) -> Vec<u8> {
    let mut out = Vec::with_capacity(data.len() + 32);
    out.extend_from_slice(&[0x1f, 0x8b, 0x08, 0x00, 0, 0, 0, 0, 0x00, 0xff]);
    if data.is_empty() {
        out.push(0x01);
        out.extend_from_slice(&0u16.to_le_bytes());
        out.extend_from_slice(&(!0u16).to_le_bytes());
    } else {
        let mut off = 0;
        while off < data.len() {
            let end = (off + 65535).min(data.len());
            let chunk = &data[off..end];
            let last = end == data.len();
            out.push(if last { 0x01 } else { 0x00 });
            out.extend_from_slice(&(chunk.len() as u16).to_le_bytes());
            out.extend_from_slice(&(!(chunk.len() as u16)).to_le_bytes());
            out.extend_from_slice(chunk);
            off = end;
        }
    }
    out.extend_from_slice(&crc32(data).to_le_bytes());
    out.extend_from_slice(&((data.len() as u32).to_le_bytes()));
    out
}

/// 数据块 SRI：对去空白后的 base64 **文本**取 SHA-256（base64，带 padding）。
/// 与页面装载器同口径：`re.sub(r"\s+","",blob_body)` 后对 ASCII 文本哈希，不解码。
fn integrity_of(blob_body: &str) -> String {
    let b64: String = blob_body.chars().filter(|c| !c.is_whitespace()).collect();
    let digest = Sha256::digest(b64.as_bytes());
    format!("sha256-{}", base64_encode(&digest))
}

fn decode_blob(blob_body: &str) -> Result<JVal, String> {
    let b64: String = blob_body.chars().filter(|c| !c.is_whitespace()).collect();
    let raw = base64_decode(&b64)?;
    let out = gunzip(&raw)?;
    let text = String::from_utf8(out).map_err(|e| format!("utf-8 解码失败：{e}"))?;
    parse_json(&text)
}

// ---------------------------------------------------------------------------
// CRC32 (IEEE)
// ---------------------------------------------------------------------------
fn crc32(data: &[u8]) -> u32 {
    let mut crc: u32 = 0xFFFF_FFFF;
    for &b in data {
        crc ^= b as u32;
        for _ in 0..8 {
            let mask = (crc & 1).wrapping_neg();
            crc = (crc >> 1) ^ (0xEDB8_8320 & mask);
        }
    }
    crc ^ 0xFFFF_FFFF
}

// ---------------------------------------------------------------------------
// gzip / DEFLATE 解码（纯 Rust，无外部依赖）
// ---------------------------------------------------------------------------
struct BitReader<'a> {
    data: &'a [u8],
    pos: usize,
    bitbuf: u32,
    bitcnt: u32,
}

impl<'a> BitReader<'a> {
    fn new(data: &'a [u8]) -> Self {
        BitReader {
            data,
            pos: 0,
            bitbuf: 0,
            bitcnt: 0,
        }
    }
    fn getbit(&mut self) -> Option<u32> {
        if self.bitcnt == 0 {
            if self.pos >= self.data.len() {
                return None;
            }
            self.bitbuf = self.data[self.pos] as u32;
            self.pos += 1;
            self.bitcnt = 8;
        }
        let b = self.bitbuf & 1;
        self.bitbuf >>= 1;
        self.bitcnt -= 1;
        Some(b)
    }
    fn getbits(&mut self, n: u32) -> Option<u32> {
        let mut v = 0u32;
        for i in 0..n {
            v |= self.getbit()? << i;
        }
        Some(v)
    }
    fn align(&mut self) {
        self.bitcnt = 0;
    }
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

struct Huff {
    count: [i32; 16],
    syms: [u16; 288],
}

fn build_huff(lengths: &[u16], n: usize) -> Option<Huff> {
    let mut count = [0i32; 16];
    for &l in lengths.iter().take(n) {
        count[l as usize] += 1;
    }
    count[0] = 0;
    // 规范 Huffman 的符号数组按码长升序排列：offs[len] = count[1..=len-1] 的前缀和。
    let mut offs = [0i32; 16];
    offs[1] = 0;
    for len in 1..15 {
        offs[len + 1] = offs[len] + count[len];
    }
    let mut syms = [0u16; 288];
    let mut cursor = offs;
    for (i, &l) in lengths.iter().take(n).enumerate() {
        if l != 0 {
            let slot = cursor[l as usize] as usize;
            if slot >= syms.len() {
                return None;
            }
            syms[slot] = i as u16;
            cursor[l as usize] += 1;
        }
    }
    Some(Huff { count, syms })
}

fn decode_sym(br: &mut BitReader, h: &Huff) -> Option<u16> {
    let mut code = 0i32;
    let mut first = 0i32;
    let mut index = 0i32;
    for len in 1..16 {
        code |= br.getbit()? as i32;
        let cnt = h.count[len];
        if code - first < cnt {
            return Some(h.syms[(index + (code - first)) as usize]);
        }
        index += cnt;
        first += cnt;
        first <<= 1;
        code <<= 1;
    }
    None
}

fn fixed_tables() -> (Huff, Huff) {
    let mut lit = [0u16; 288];
    for (i, l) in lit.iter_mut().enumerate() {
        *l = if i <= 143 {
            8
        } else if i <= 255 {
            9
        } else if i <= 279 {
            7
        } else {
            8
        };
    }
    let dist = [0u16; 30];
    (
        build_huff(&lit, 288).expect("fixed lit"),
        build_huff(&dist, 30).expect("fixed dist"),
    )
}

fn inflate_block(br: &mut BitReader, out: &mut Vec<u8>, lit: &Huff, dist: &Huff) -> Option<()> {
    loop {
        let sym = decode_sym(br, lit)?;
        if sym == 256 {
            break;
        } else if sym < 256 {
            out.push(sym as u8);
        } else {
            let dsym = (sym - 257) as usize;
            if dsym >= LENGTH_BASE.len() {
                return None;
            }
            let len = LENGTH_BASE[dsym] as usize + br.getbits(LENGTH_EXTRA[dsym] as u32)? as usize;
            let dsym2 = decode_sym(br, dist)? as usize;
            if dsym2 >= DIST_BASE.len() {
                return None;
            }
            let distv = DIST_BASE[dsym2] as usize + br.getbits(DIST_EXTRA[dsym2] as u32)? as usize;
            if distv > out.len() {
                return None;
            }
            let start = out.len() - distv;
            for i in 0..len {
                let b = out[start + i];
                out.push(b);
            }
        }
    }
    Some(())
}

fn inflate(data: &[u8]) -> Option<Vec<u8>> {
    let mut br = BitReader::new(data);
    let mut out: Vec<u8> = Vec::new();
    loop {
        let bfinal = br.getbit()?;
        let btype = br.getbits(2)?;
        match btype {
            0 => {
                br.align();
                if br.pos + 4 > data.len() {
                    return None;
                }
                let len = data[br.pos] as usize | (data[br.pos + 1] as usize) << 8;
                br.pos += 4;
                if br.pos + len > data.len() {
                    return None;
                }
                out.extend_from_slice(&data[br.pos..br.pos + len]);
                br.pos += len;
            }
            1 => {
                let (lit, dist) = fixed_tables();
                inflate_block(&mut br, &mut out, &lit, &dist)?;
            }
            2 => {
                let hlit = br.getbits(5)? as usize + 257;
                let hdist = br.getbits(5)? as usize + 1;
                let hclen = br.getbits(4)? as usize + 4;
                const ORDER: [usize; 19] = [
                    16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15,
                ];
                let mut cl = [0u16; 19];
                for &idx in ORDER.iter().take(hclen) {
                    cl[idx] = br.getbits(3)? as u16;
                }
                let clh = build_huff(&cl, 19)?;
                let mut lengths: Vec<u16> = Vec::with_capacity(hlit + hdist);
                while lengths.len() < hlit + hdist {
                    let sym = decode_sym(&mut br, &clh)?;
                    match sym {
                        0..=15 => lengths.push(sym),
                        16 => {
                            if lengths.is_empty() {
                                return None;
                            }
                            let prev = *lengths.last().unwrap();
                            let rep = br.getbits(2)? + 3;
                            for _ in 0..rep {
                                lengths.push(prev);
                            }
                        }
                        17 => {
                            let rep = br.getbits(3)? + 3;
                            lengths.resize(lengths.len() + rep as usize, 0);
                        }
                        18 => {
                            let rep = br.getbits(7)? + 11;
                            lengths.resize(lengths.len() + rep as usize, 0);
                        }
                        _ => return None,
                    }
                }
                let lit = build_huff(&lengths[..hlit], hlit)?;
                let dist = build_huff(&lengths[hlit..hlit + hdist], hdist)?;
                inflate_block(&mut br, &mut out, &lit, &dist)?;
            }
            _ => return None,
        }
        if bfinal == 1 {
            break;
        }
    }
    Some(out)
}

fn gunzip(gz: &[u8]) -> Result<Vec<u8>, String> {
    if gz.len() < 18 || gz[0] != 0x1f || gz[1] != 0x8b {
        return Err("gzip 魔数非法".into());
    }
    let flg = gz[3];
    let mut pos = 10usize;
    if flg & 0x04 != 0 {
        if pos + 2 > gz.len() {
            return Err("gzip 截断(FEXTRA)".into());
        }
        let xlen = gz[pos] as usize | (gz[pos + 1] as usize) << 8;
        pos += 2 + xlen;
    }
    if flg & 0x08 != 0 {
        while pos < gz.len() && gz[pos] != 0 {
            pos += 1;
        }
        pos += 1;
    }
    if flg & 0x10 != 0 {
        while pos < gz.len() && gz[pos] != 0 {
            pos += 1;
        }
        pos += 1;
    }
    if flg & 0x02 != 0 {
        pos += 2;
    }
    if pos + 8 > gz.len() {
        return Err("gzip 截断(尾)".into());
    }
    let isize = u32::from_le_bytes([
        gz[gz.len() - 4],
        gz[gz.len() - 3],
        gz[gz.len() - 2],
        gz[gz.len() - 1],
    ]) as usize;
    let crc_stored = u32::from_le_bytes([
        gz[gz.len() - 8],
        gz[gz.len() - 7],
        gz[gz.len() - 6],
        gz[gz.len() - 5],
    ]);
    let raw = &gz[pos..gz.len() - 8];
    let out = inflate(raw).ok_or_else(|| "DEFLATE 解压失败".to_string())?;
    if crc32(&out) != crc_stored {
        return Err("gzip CRC 校验失败".into());
    }
    if (out.len() as u32) != (isize as u32) {
        return Err("gzip 长度校验失败".into());
    }
    Ok(out)
}

// ---------------------------------------------------------------------------
// HTML 重写（四层解耦的数据层）
// ---------------------------------------------------------------------------
fn blob_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r#"(?s)(<script type="application/gzip\+base64" id="opt-data-blob"[^>]*>\n)(.*?)(\n</script>)"#)
            .expect("BLOB_RE")
    })
}

fn doc_metric_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"总卷数</span><strong[^>]*>\s*(\d+)\s*</strong>").expect("doc_metric_re")
    })
}

fn doc_metric_re_n() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"总章数</span><strong[^>]*>\s*(\d+)\s*</strong>").expect("doc_metric_re_n")
    })
}

fn doc_metric_re_s() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"总节数</span><strong[^>]*>\s*(\d+)\s*</strong>").expect("doc_metric_re_s")
    })
}

fn og_desc_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r#"(<meta property="og:description" content=")\d+ 卷 \d+ 章 \d+ 节([^"]*">)"#)
            .expect("og_desc_re")
    })
}

fn meta_desc_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r#"(<meta name="description" content="[^：]*：)\d+ 卷 \d+ 章 \d+ 节"#)
            .expect("meta_desc_re")
    })
}

fn jsonld_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r#"(?s)(<script[^>]*application/ld\+json[^>]*>)(.*?)(</script>)"#)
            .expect("jsonld_re")
    })
}

fn jsonld_metric_re(name: &str) -> Regex {
    Regex::new(&format!(
        r#""name"\s*:\s*"{}"\s*,\s*"value"\s*:\s*(\d+)"#,
        name
    ))
    .expect("jsonld_metric_re")
}

/// 与 `jsonld_metric_re` 同源，但捕获“前缀”以便替换（等价 Python _fix_jsonld 的分组）。
fn jsonld_metric_sync_re(name: &str) -> Regex {
    Regex::new(&format!(
        r#"("name"\s*:\s*"{}"\s*,\s*"value"\s*:\s*)\d+"#,
        name
    ))
    .expect("jsonld_metric_sync_re")
}

/// 同步 og/meta/JSON-LD 三处口径至当前 HTML 的 doc-metrics 三元组。
fn sync_meta_triple(html: &str) -> String {
    let m = doc_metric_re().captures(html);
    let n = doc_metric_re_n().captures(html);
    let s = doc_metric_re_s().captures(html);
    let (m, n, s) = match (m, n, s) {
        (Some(m), Some(n), Some(s)) => (m, n, s),
        _ => return html.to_string(),
    };
    let mv = m.get(1).map_or("", |x| x.as_str());
    let nv = n.get(1).map_or("", |x| x.as_str());
    let sv = s.get(1).map_or("", |x| x.as_str());
    let triple = format!("{} 卷 {} 章 {} 节", mv, nv, sv);

    let html = og_desc_re().replace(html, |c: &regex::Captures| {
        format!("{}{}{}", &c[1], triple, &c[2])
    });
    let html = meta_desc_re().replace(&html, |c: &regex::Captures| format!("{}{}", &c[1], triple));
    let html = jsonld_re().replace(&html, |c: &regex::Captures| {
        let mut blob = c[2].to_string();
        for (name, val) in [("卷数", mv), ("章数", nv), ("节数", sv)] {
            let re = jsonld_metric_sync_re(name);
            blob = re
                .replace(&blob, |x: &regex::Captures| format!("{}{}", &x[1], val))
                .into_owned();
        }
        format!("{}{}{}", &c[1], blob, &c[3])
    });
    html.into_owned()
}

fn jsonld_matches(html: &str) -> bool {
    let m = doc_metric_re().captures(html);
    let n = doc_metric_re_n().captures(html);
    let s = doc_metric_re_s().captures(html);
    let j = jsonld_re().captures(html);
    let (m, n, s, j) = match (m, n, s, j) {
        (Some(m), Some(n), Some(s), Some(j)) => (m, n, s, j),
        _ => return false,
    };
    let mv = m.get(1).map_or("", |x| x.as_str());
    let nv = n.get(1).map_or("", |x| x.as_str());
    let sv = s.get(1).map_or("", |x| x.as_str());
    let blob = &j[2];
    for (name, val) in [("卷数", mv), ("章数", nv), ("节数", sv)] {
        let re = jsonld_metric_re(name);
        match re.captures(blob) {
            Some(mm) => {
                if mm.get(1).map_or("", |x| x.as_str()) != val {
                    return false;
                }
            }
            None => return false,
        }
    }
    true
}

fn sync_integrity(tag_attrs: &str, blob_body: &str) -> String {
    let want = integrity_of(blob_body);
    if tag_attrs.contains("data-integrity=\"") {
        let re = Regex::new(r#"data-integrity="[^"]*""#).expect("integrity_attr_re");
        re.replace(tag_attrs, format!("data-integrity=\"{}\"", want).as_str())
            .into_owned()
    } else {
        format!("{} data-integrity=\"{}\"", tag_attrs, want)
    }
}

// ---------------------------------------------------------------------------
// IO
// ---------------------------------------------------------------------------
fn read_text(p: &Path) -> Result<String, String> {
    std::fs::read_to_string(p).map_err(|e| format!("读取 {} 失败：{}", p.display(), e))
}

fn write_text(p: &Path, s: &str) -> Result<(), String> {
    std::fs::write(p, s.replace("\r\n", "\n").as_bytes())
        .map_err(|e| format!("写入 {} 失败：{}", p.display(), e))
}

fn load_catalog(paths: &Paths) -> Result<JVal, (String, u8)> {
    if !paths.catalog.exists() {
        return Err((
            format!("错误：catalog 不存在：{}", paths.catalog.display()),
            1,
        ));
    }
    let text = read_text(&paths.catalog).map_err(|e| (e, 1))?;
    let data = parse_json(&text).map_err(|e| (format!("错误：catalog 非法 JSON：{}", e), 1))?;
    let persons = obj_get(
        match &data {
            JVal::Obj(o) => o,
            _ => return Err(("错误：catalog.persons 缺失或为空".into(), 1)),
        },
        "persons",
    );
    match persons {
        Some(JVal::Arr(a)) if !a.is_empty() => {}
        _ => return Err(("错误：catalog.persons 缺失或为空".into(), 1)),
    }
    let refs = obj_get(
        match &data {
            JVal::Obj(o) => o,
            _ => return Err(("错误：catalog.refs 缺失或非对象".into(), 1)),
        },
        "refs",
    );
    if !matches!(refs, Some(JVal::Obj(_))) {
        return Err(("错误：catalog.refs 缺失或非对象".into(), 1));
    }
    Ok(data)
}

fn nl() -> &'static str {
    if cfg!(windows) { "\r\n" } else { "\n" }
}

fn flush(out: &str, err: &str) {
    use std::io::Write;
    let mut so = std::io::stdout();
    let _ = so.write_all(out.replace('\n', nl()).as_bytes());
    let _ = so.flush();
    let mut se = std::io::stderr();
    let _ = se.write_all(err.replace('\n', nl()).as_bytes());
    let _ = se.flush();
}

enum ArgParse {
    Check,
    Embed,
    Help,
    Err(String),
}

fn parse_args(args: &[String]) -> ArgParse {
    for a in args {
        match a.as_str() {
            "-h" | "--help" => return ArgParse::Help,
            "--check" => return ArgParse::Check,
            other if other.starts_with('-') && other != "-" => {
                return ArgParse::Err(format!("unrecognized arguments: {}", other));
            }
            _ => {}
        }
    }
    ArgParse::Embed
}

fn cmd_check(paths: &Paths) -> u8 {
    let data = match load_catalog(paths) {
        Ok(d) => d,
        Err((msg, code)) => {
            flush("", &format!("{}\n", msg));
            return code;
        }
    };
    let html = match read_text(&paths.index) {
        Ok(h) => h,
        Err(e) => {
            flush("", &format!("{}\n", e));
            return 1;
        }
    };
    let caps = match blob_re().captures(&html) {
        Some(c) => c,
        None => {
            flush("", "错误：index.html 未定位压缩数据块 opt-data-blob\n");
            return 1;
        }
    };
    let whole = caps.get(0).map_or("", |m| m.as_str());
    let g1 = caps.get(1).map_or("", |m| m.as_str());
    let body = caps.get(2).map_or("", |m| m.as_str());
    let _ = whole;
    let embedded = match decode_blob(body) {
        Ok(e) => e,
        Err(e) => {
            flush("", &format!("错误：数据块解码失败：{}\n", e));
            return 1;
        }
    };
    let content_data = strip_meta(&data);
    let content_embedded = strip_meta(&embedded);
    let same = jval_eq(&content_data, &content_embedded);

    let mut out = String::new();
    if same {
        out.push_str("catalog 与内嵌数据块一致性：✅ 一致\n");
    } else {
        out.push_str("catalog 与内嵌数据块一致性：❌ 漂移\n");
        if let JVal::Obj(dk) = &content_data {
            let embedded_obj: Option<&[(String, JVal)]> = match &content_embedded {
                JVal::Obj(o) => Some(o),
                _ => None,
            };
            for (k, val) in dk {
                let ev = embedded_obj.and_then(|o| obj_get(o, k));
                if !jval_eq(val, ev.unwrap_or(&JVal::Null)) {
                    let elen = match ev {
                        Some(JVal::Arr(a)) => a.len().to_string(),
                        Some(JVal::Obj(o)) => o.len().to_string(),
                        _ => "?".to_string(),
                    };
                    let clen = match val {
                        JVal::Arr(a) => a.len().to_string(),
                        JVal::Obj(o) => o.len().to_string(),
                        _ => "?".to_string(),
                    };
                    out.push_str(&format!(
                        "  漂移字段：{}（内嵌 {} vs catalog {}）\n",
                        k, elen, clen
                    ));
                    break;
                }
            }
        }
        out.push_str("  （运行 python embed.py 装配后重检）\n");
    }

    let synced = sync_meta_triple(&html);
    let meta_ok = (synced == html) && jsonld_matches(&html);
    if meta_ok {
        out.push_str("og/meta/JSON-LD 口径同步：✅ 一致\n");
    } else {
        out.push_str("og/meta/JSON-LD 口径同步：❌ 漂移（embed 装配时自动修正）\n");
    }

    let head = &g1[..g1.len().saturating_sub(2)];
    let want = integrity_of(body);
    let sri_ok = head.contains(&format!("data-integrity=\"{}\"", want));
    if sri_ok {
        out.push_str("数据块 data-integrity 自洽：✅ 一致\n");
    } else {
        out.push_str("数据块 data-integrity 自洽：❌ 漂移（embed 装配时自动修正）\n");
    }

    flush(&out, "");
    if same && meta_ok && sri_ok { 0 } else { 1 }
}

fn run_assembly_check(paths: &Paths) -> bool {
    let output = Command::new("python")
        .arg(paths.assemble.display().to_string())
        .arg("--check")
        .current_dir(&paths.repo)
        .env("PYTHONUTF8", "1")
        .env("PYTHONIOENCODING", "utf-8")
        .output();
    match output {
        Ok(o) => {
            if o.status.code().unwrap_or(-1) != 0 {
                let mut combined = o.stdout;
                combined.extend_from_slice(&o.stderr);
                let text = String::from_utf8_lossy(&combined);
                let lines: Vec<&str> = text.trim().lines().collect();
                let start = lines.len().saturating_sub(20);
                println!(
                    "[assembly] FAIL（assemble_index.py --check exit {}）",
                    o.status.code().unwrap_or(-1)
                );
                for line in &lines[start..] {
                    println!("  {}", line);
                }
                false
            } else {
                println!("[assembly] PASS");
                true
            }
        }
        Err(e) => {
            println!("[assembly] FAIL（无法启动 assemble_index.py：{}）", e);
            false
        }
    }
}

fn cmd_embed(paths: &Paths) -> u8 {
    let data = match load_catalog(paths) {
        Ok(d) => d,
        Err((msg, code)) => {
            flush("", &format!("{}\n", msg));
            return code;
        }
    };
    let html = match read_text(&paths.index) {
        Ok(h) => h,
        Err(e) => {
            flush("", &format!("{}\n", e));
            return 1;
        }
    };
    let caps = match blob_re().captures(&html) {
        Some(c) => c,
        None => {
            flush("", "错误：index.html 未定位压缩数据块 opt-data-blob\n");
            return 1;
        }
    };
    let m_start = caps.get(0).map_or(0, |m| m.start());
    let m_end = caps.get(0).map_or(0, |m| m.end());
    let g1 = caps.get(1).map_or("", |m| m.as_str());
    let body_old = caps.get(2).map_or("", |m| m.as_str());

    let content = strip_meta(&data);
    let serialized = serialize_content(&content);
    let body_new = encode_blob(&serialized);
    let head = &g1[..g1.len().saturating_sub(2)];
    let tail = ">\n";
    let new_head = sync_integrity(head, &body_new);
    let mut new_html = String::new();
    new_html.push_str(&html[..m_start]);
    new_html.push_str(&new_head);
    new_html.push_str(tail);
    new_html.push_str(&body_new);
    new_html.push_str(&html[m_end..]);
    new_html = sync_meta_triple(&new_html);

    let mut out = String::new();
    if new_html == html {
        out.push_str("embed：无变更（catalog 与内嵌数据块已一致，幂等）\n");
    } else {
        if let Err(e) = write_text(&paths.index, &new_html) {
            flush("", &format!("{}\n", e));
            return 1;
        }
        out.push_str(&format!(
            "embed：已装配（数据块正文 {} → {} 字符）\n",
            body_old.chars().count(),
            body_new.chars().count()
        ));
    }
    let digest = Sha256::digest(serialized.as_bytes());
    let hex: String = digest.iter().map(|b| format!("{:02x}", b)).collect();
    out.push_str(&format!("SHA-256（序列化 DATA）：{}…\n", &hex[..16]));
    flush(&out, "");

    if !run_assembly_check(paths) {
        return 3;
    }
    0
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let paths = build_paths(root);
    match parse_args(args) {
        ArgParse::Help => {
            flush(HELP, "");
            Ok(ExitCode::SUCCESS)
        }
        ArgParse::Err(msg) => {
            let err = format!("{USAGE}\n{PROG}: error: {msg}\n");
            flush("", &err);
            Ok(ExitCode::from(2))
        }
        ArgParse::Check => Ok(ExitCode::from(cmd_check(&paths))),
        ArgParse::Embed => Ok(ExitCode::from(cmd_embed(&paths))),
    }
}

const USAGE: &str = "usage: embed.py [-h] [--check]";

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn base64_roundtrip() {
        for s in ["", "a", "ab", "abc", "hello world", "𝕏𝕐"] {
            let enc = base64_encode(s.as_bytes());
            let dec = base64_decode(&enc).unwrap();
            assert_eq!(dec, s.as_bytes());
        }
    }

    #[test]
    fn crc32_known() {
        // CRC32("123456789") = 0xCBF43926
        assert_eq!(crc32(b"123456789"), 0xCBF4_3926);
    }

    #[test]
    fn gzip_roundtrip() {
        for data in ["", "hello", "𝕏".repeat(5000).as_str()] {
            let gz = gzip_stored(data.as_bytes());
            let out = gunzip(&gz).unwrap();
            assert_eq!(out, data.as_bytes());
        }
    }

    #[test]
    fn serialize_helpers() {
        let v = JVal::Obj(vec![
            ("a".into(), JVal::Int(1)),
            ("b".into(), JVal::Str("x/y\tz".into())),
            ("c".into(), JVal::Arr(vec![JVal::Bool(true), JVal::Null])),
        ]);
        let s = serialize_content(&v);
        assert_eq!(s, r#"{"a":1,"b":"x/y\tz","c":[true,null]}"#);
    }
}
