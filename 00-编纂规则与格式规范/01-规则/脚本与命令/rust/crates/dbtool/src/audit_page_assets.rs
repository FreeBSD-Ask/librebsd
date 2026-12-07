//! 第九件：05-卷册大纲/目录 页面资产层完整性门禁（替代 audit_page_assets.py）。
//!
//! 覆盖既有八件门禁的共同盲区：内嵌字体子集覆盖度（B）、品牌派生件形制（C）、
//! 自包含性（D）、测试夹具口径与未决项交叉核验（E）。A—E 五组判据；0 异常 exit 0，
//! 有异常 exit 1。`--root <dir>` 指定被审计树根（备份件／快照交叉验证与负向测试）；
//! `--selftest` 为 E4 判据非空自检（临时最小树四用例）。
//!
//! 字体解码按 ADR-0029：woff2-patched 0.4.0＋ttf-parser 0.25.1 纯 Rust 解码，B2 保持
//! 独立解析；tgz 现场交叉核验移出门禁（核验留 `font_subset_rebuild.py` 维护模式）。

use anyhow::Result;
use regex::Regex;
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::collections::{BTreeSet, HashSet};
use std::fs;
use std::io::Cursor;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

/// 五层解耦装配源（第八件 assemble_index 的输入）。
const SRC_FILES: [(&str, &str); 9] = [
    ("内容层", "data/outline.txt"),
    ("文案层", "data/ui-strings.json"),
    ("格式层", "assets/doc.css"),
    ("现代化层", "assets/modern.css"),
    ("行为层", "assets/doc.js"),
    ("行为层", "assets/theme-preset.js"),
    ("页壳", "assets/page.template.html"),
    ("数据层", "data/catalog.json"),
    ("数据层", "data/schema.jsonld"),
];
const FONT_FAMILY: &str = "LXGW WenKai Screen";
const NOTE: &str = "〔待补／待重建〕";

/// 判据输出与计数（对应 Python rec／info／FAILS／INFOS）。
struct Ctx {
    root: PathBuf,
    fails: Vec<String>,
    infos: Vec<String>,
}

impl Ctx {
    fn rec(&mut self, label: &str, ok: bool, detail: &str) -> bool {
        let mut line = if ok { "PASS | " } else { "FAIL | " }.to_string();
        line.push_str(label);
        if !detail.is_empty() {
            line.push_str(" | ");
            line.push_str(detail);
        }
        println!("{line}");
        if !ok {
            self.fails.push(label.to_string());
        }
        ok
    }

    fn info(&mut self, label: &str, detail: &str) {
        println!("INFO | {label} | {detail}");
        self.infos.push(format!("{label}：{detail}"));
    }
}

fn rx(pat: &str) -> Regex {
    Regex::new(pat).expect("内置正则应可编译")
}

fn read_text(p: &Path) -> String {
    fs::read_to_string(p).unwrap_or_default()
}

fn base64_decode(s: &str) -> Option<Vec<u8>> {
    let mut out = Vec::with_capacity(s.len() / 4 * 3);
    let mut buf = 0u32;
    let mut bits = 0u32;
    for c in s.bytes() {
        let v = match c {
            b'A'..=b'Z' => c - b'A',
            b'a'..=b'z' => c - b'a' + 26,
            b'0'..=b'9' => c - b'0' + 52,
            b'+' => 62,
            b'/' => 63,
            b'=' => break,
            _ => continue,
        } as u32;
        buf = (buf << 6) | v;
        bits += 6;
        if bits >= 8 {
            bits -= 8;
            out.push((buf >> bits) as u8);
            buf &= (1 << bits) - 1;
        }
    }
    Some(out)
}

fn base64_encode(data: &[u8]) -> String {
    const TBL: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let mut s = String::with_capacity(data.len().div_ceil(3) * 4);
    for chunk in data.chunks(3) {
        let b = [
            chunk[0],
            *chunk.get(1).unwrap_or(&0),
            *chunk.get(2).unwrap_or(&0),
        ];
        let n = ((b[0] as u32) << 16) | ((b[1] as u32) << 8) | (b[2] as u32);
        s.push(TBL[(n >> 18) as usize & 63] as char);
        s.push(TBL[(n >> 12) as usize & 63] as char);
        s.push(if chunk.len() > 1 {
            TBL[(n >> 6) as usize & 63] as char
        } else {
            '='
        });
        s.push(if chunk.len() > 2 {
            TBL[n as usize & 63] as char
        } else {
            '='
        });
    }
    s
}

/// woff2 → TTF → cmap 码位集合（B2 独立解析，ADR-0029）。
fn woff2_cmap(blob: &[u8]) -> std::result::Result<HashSet<u32>, String> {
    let mut cur = Cursor::new(blob.to_vec());
    let ttf = woff2_patched::convert_woff2_to_ttf(&mut cur)
        .map_err(|e| format!("woff2-patched：{e:?}"))?;
    let face = ttf_parser::Face::parse(&ttf, 0).map_err(|e| format!("ttf-parser：{e:?}"))?;
    let mut cps = HashSet::new();
    if let Some(cmap) = face.tables().cmap {
        for st in cmap.subtables {
            st.codepoints(|cp| {
                cps.insert(cp);
            });
        }
    }
    Ok(cps)
}

/// 页面全部可见字符（与 font_subset_rebuild.extract_visible_chars 同源同义）。
fn extract_visible_chars(src: &str, root: &Path) -> Vec<char> {
    let mut chars: BTreeSet<char> = BTreeSet::new();
    if let Some(bs) = src.find("<body") {
        let be = src[bs..]
            .find("</body>")
            .map(|x| x + bs)
            .unwrap_or_else(|| src.len().saturating_sub(1));
        let mut body = src[bs..be].to_string();
        body = rx(r"(?s)<script[^>]*>.*?</script>")
            .replace_all(&body, "")
            .to_string();
        body = rx(r"(?s)<style[^>]*>.*?</style>")
            .replace_all(&body, "")
            .to_string();
        let text = rx(r"<[^>]+>").replace_all(&body, "");
        chars.extend(text.chars());
    }
    let cat_path = root.join("data/catalog.json");
    if cat_path.is_file() {
        if let Ok(txt) = fs::read_to_string(&cat_path) {
            if let Ok(v) = serde_json::from_str::<Value>(&txt) {
                fn walk(v: &Value, out: &mut BTreeSet<char>) {
                    match v {
                        Value::String(s) => out.extend(s.chars()),
                        Value::Array(a) => a.iter().for_each(|x| walk(x, out)),
                        Value::Object(m) => m.values().for_each(|x| walk(x, out)),
                        _ => {}
                    }
                }
                walk(&v, &mut chars);
            }
        }
    }
    for extra in ["assets/doc.js", "assets/theme-preset.js"] {
        let p = root.join(extra);
        if p.is_file() {
            if let Ok(s) = fs::read_to_string(&p) {
                chars.extend(s.chars());
            }
        }
    }
    chars
        .into_iter()
        .filter(|c| {
            let cp = *c as u32;
            cp >= 0x20 && !(0x7f..0xa0).contains(&cp) && !"\"\\{}[]:,.".contains(*c)
        })
        .collect()
}

fn parse_cmap_text(text: &str) -> HashSet<u32> {
    let mut cps = HashSet::new();
    for ln in text.lines() {
        let ln = ln.trim();
        if ln.is_empty() || ln.starts_with('#') {
            continue;
        }
        let (a, b) = match ln.split_once('-') {
            Some((a, b)) => (
                u32::from_str_radix(a, 16).unwrap_or(0),
                u32::from_str_radix(b, 16).unwrap_or(0),
            ),
            None => {
                let v = u32::from_str_radix(ln, 16).unwrap_or(0);
                (v, v)
            }
        };
        for c in a..=b {
            cps.insert(c);
        }
    }
    cps
}

fn count_pending_decl(text: &str) -> usize {
    let mut n = 0;
    for ln in text.lines() {
        if !ln.starts_with("- ") {
            continue;
        }
        let mut rest = ln;
        while let Some(p) = rest.find("@@") {
            let after = &rest[p + 2..];
            let (seg, next) = match after.find("@@") {
                Some(q) => (&after[..q], Some(&after[q..])),
                None => (after, None),
            };
            if seg.starts_with("〔待补") || seg.starts_with("〔待重建") {
                n += 1;
            }
            match next {
                Some(r) => rest = r,
                None => break,
            }
        }
    }
    n
}

fn page_pending_value(h: &str) -> i64 {
    let re = rx(r"<strong>(\d+)</strong><small>〔待补／待重建〕</small>");
    re.captures(h)
        .and_then(|c| c[1].parse::<i64>().ok())
        .unwrap_or(0)
}

fn main_flow(ctx: &mut Ctx) -> i32 {
    let root = ctx.root.clone();
    println!("{}", "=".repeat(68));
    println!("05-卷册大纲/目录 页面资产层完整性门禁（第九件）");
    println!("{}", "=".repeat(68));

    // ---- A 装配源清单 ----
    let mut src_files: Vec<(String, String)> = SRC_FILES
        .iter()
        .map(|(l, p)| (l.to_string(), p.to_string()))
        .collect();
    let mf = root.join("src/js/manifest.txt");
    if mf.is_file() {
        let names: Vec<String> = read_text(&mf)
            .lines()
            .map(|s| s.trim().to_string())
            .filter(|s| !s.is_empty() && !s.starts_with('#'))
            .collect();
        src_files.push(("行为层".into(), "src/js/manifest.txt".into()));
        for nm in names {
            src_files.push(("行为层".into(), format!("src/js/{nm}")));
        }
    }
    let miss: Vec<String> = src_files
        .iter()
        .filter(|(_, p)| {
            let full = root.join(p);
            !(full.is_file() && fs::metadata(&full).map(|m| m.len() > 0).unwrap_or(false))
        })
        .map(|(l, p)| format!("{l} {p}"))
        .collect();
    let total = src_files.len();
    ctx.rec(
        &format!("A 装配源清单（{total} 个源文件存在且非空）"),
        miss.is_empty(),
        &if miss.is_empty() {
            format!("{total}/{total} 齐备")
        } else {
            format!("缺失/空：{}", miss.join("、"))
        },
    );

    // ---- 读取产物 ----
    let h = read_text(&root.join("index.html"));
    let css = read_text(&root.join("assets/doc.css"));

    // ---- B1 @font-face 形制 ----
    let n_face = css.matches("@font-face").count();
    let face_re = rx(r"(?s)@font-face\s*\{(.*?)\}");
    let face = face_re
        .captures(&css)
        .map(|c| c[1].to_string())
        .unwrap_or_default();
    let url_re = rx(r"url\(\s*data:font/woff2;base64,([A-Za-z0-9+/=]+)\s*\)");
    let m_url = url_re.captures(&face).map(|c| c[1].to_string());
    let has_family = face.contains(FONT_FAMILY);
    let b1_ok = n_face == 1 && m_url.is_some() && has_family;
    ctx.rec(
        "B1 @font-face 恰 1 片且为 data:font/woff2 内嵌",
        b1_ok,
        &format!(
            "face={n_face}，data URI={}，family={}",
            if m_url.is_some() { "有" } else { "无" },
            if has_family { "有" } else { "无" }
        ),
    );

    let mut emb_cmap: HashSet<u32> = HashSet::new();
    if b1_ok {
        let blob = base64_decode(m_url.as_deref().unwrap_or("")).unwrap_or_default();
        match woff2_cmap(&blob) {
            Ok(cps) => {
                let ok = !cps.is_empty();
                let detail = format!("woff2 {} 字节，cmap {} 字", blob.len(), cps.len());
                ctx.rec("B2 内嵌 woff2 可解析且 cmap 非空", ok, &detail);
                emb_cmap = cps;
            }
            Err(e) => {
                ctx.rec(
                    "B2 内嵌 woff2 可解析且 cmap 非空",
                    false,
                    &format!("woff2 解析失败：{e}"),
                );
            }
        }
    }

    // ---- B3 覆盖度 ----
    if !emb_cmap.is_empty() {
        let chars = extract_visible_chars(&h, &root);
        let src_path = root.join("data/font-source-cmap.txt");
        let mut src_cps: Option<HashSet<u32>> = None;
        if !src_path.exists() {
            ctx.rec(
                "B4 源字体覆盖清单存在",
                false,
                &format!(
                    "缺 {}，请运行 --refresh-source-cmap",
                    src_path.display().to_string().replace('\\', "/")
                ),
            );
        } else {
            let txt = read_text(&src_path);
            let set = parse_cmap_text(&txt);
            let rows = txt
                .lines()
                .filter(|ln| !ln.trim().is_empty() && !ln.starts_with('#'))
                .count();
            ctx.rec(
                "B4 源字体覆盖清单存在",
                !set.is_empty(),
                &format!("{} 码位（{} 区间行）", set.len(), rows),
            );
            src_cps = Some(set);
        }
        if let Some(src) = &src_cps {
            let missing: Vec<char> = chars
                .iter()
                .copied()
                .filter(|c| !emb_cmap.contains(&(*c as u32)))
                .collect();
            let regress: Vec<char> = missing
                .iter()
                .copied()
                .filter(|c| src.contains(&(*c as u32)))
                .collect();
            let fallback: Vec<char> = missing
                .iter()
                .copied()
                .filter(|c| !src.contains(&(*c as u32)))
                .collect();
            let detail = if regress.is_empty() {
                format!("页面 {} 字，缺 {} 全属源本无", chars.len(), missing.len())
            } else {
                format!(
                    "回归缺字 {}：{}",
                    regress.len(),
                    regress.iter().collect::<String>()
                )
            };
            ctx.rec(
                "B3 内嵌字体覆盖页面字符集（无回归缺字）",
                regress.is_empty(),
                &detail,
            );
            if !fallback.is_empty() {
                ctx.info(
                    "B3 源字体本无（系统 fallback，允许）",
                    &format!(
                        "{} 字：{}",
                        fallback.len(),
                        fallback.iter().collect::<String>()
                    ),
                );
            }
        }
        // B4 tgz 现场交叉核验按 ADR-0029 移出本门禁；tgz 不在场时保持原 INFO 语义。
        let tgz = ctx
            .root
            .parent()
            .and_then(|p| p.parent())
            .map(|p| p.join("script/_font_embed_20260905/lxgw-wenkai-screen-webfont-1.7.0.tgz"))
            .unwrap_or_default();
        if !tgz.exists() {
            ctx.info(
                "B4 字体源 tgz 不在场",
                "跳过交叉核验（基准清单受版本控制，不影响判据）",
            );
        } else {
            ctx.info(
                "B4 字体源 tgz 交叉核验已移出",
                "按 ADR-0029，核验归 font_subset_rebuild.py 维护模式",
            );
        }
    }

    // ---- C 品牌派生件形制 ----
    let svg = fs::read(root.join("assets/logo.svg"))
        .map(|b| String::from_utf8_lossy(&b).to_string())
        .unwrap_or_default();
    let mut c1_bad: Vec<String> = Vec::new();
    if !svg.contains("<svg") {
        c1_bad.push("非 SVG".into());
    }
    if svg.contains("<image") {
        c1_bad.push("含 <image> 内嵌光栅".into());
    }
    if svg.contains("base64") {
        c1_bad.push("含 base64 数据".into());
    }
    ctx.rec(
        "C1 logo.svg 为真矢量（无内嵌光栅）",
        c1_bad.is_empty(),
        &if c1_bad.is_empty() {
            format!("{} 字节", svg.len())
        } else {
            c1_bad.join("；")
        },
    );

    let ico = fs::read(root.join("assets/favicon.ico")).unwrap_or_default();
    let mut c2_bad: Vec<String> = Vec::new();
    let mut frames: Vec<i32> = Vec::new();
    if ico.len() < 6 {
        c2_bad.push("ICO 解析失败：数据不足".into());
    } else {
        let res = u16::from_le_bytes([ico[0], ico[1]]);
        let typ = u16::from_le_bytes([ico[2], ico[3]]);
        let n = u16::from_le_bytes([ico[4], ico[5]]) as usize;
        if res != 0 || typ != 1 {
            c2_bad.push(format!("ICO 头非法（reserved={res} type={typ}）"));
        }
        for i in 0..n {
            let o = 6 + i * 16;
            if o + 2 > ico.len() {
                c2_bad.push("ICO 解析失败：帧表越界".into());
                break;
            }
            let w = ico[o] as i32;
            frames.push(if w == 0 { 256 } else { w });
        }
    }
    let want: HashSet<i32> = [16, 32, 48].into_iter().collect();
    let got: HashSet<i32> = frames.iter().copied().collect();
    if got != want {
        let mut sf = frames.clone();
        sf.sort_unstable();
        c2_bad.push(format!("帧集合 {sf:?} ≠ 16/32/48"));
    }
    let detail = if c2_bad.is_empty() {
        let mut sf = frames.clone();
        sf.sort_unstable();
        format!("帧 {sf:?}，{} 字节", ico.len())
    } else {
        c2_bad.join("；")
    };
    ctx.rec(
        "C2 favicon.ico 含 16／32／48 三帧",
        c2_bad.is_empty(),
        &detail,
    );

    let touch = fs::read(root.join("assets/apple-touch-icon.png")).unwrap_or_default();
    let mut c2b_bad: Vec<String> = Vec::new();
    if touch.len() < 24 || &touch[..8] != b"\x89PNG\r\n\x1a\n" {
        c2b_bad.push("非 PNG 签名".into());
    } else {
        let tw = u32::from_be_bytes([touch[16], touch[17], touch[18], touch[19]]);
        let th = u32::from_be_bytes([touch[20], touch[21], touch[22], touch[23]]);
        if (tw, th) != (180, 180) {
            c2b_bad.push(format!("尺寸 {tw}x{th} ≠ 180x180"));
        }
    }
    ctx.rec(
        "C2b apple-touch-icon.png 为 180x180 PNG（2026-10-12 138 批 D2）",
        c2b_bad.is_empty(),
        &if c2b_bad.is_empty() {
            format!("{} 字节", touch.len())
        } else {
            c2b_bad.join("；")
        },
    );

    let m_logo = rx(r#"src="data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)""#)
        .captures(&h)
        .map(|c| c[1].to_string());
    let m_ico = rx(r#"href="data:image/x-icon;base64,([A-Za-z0-9+/=]+)""#)
        .captures(&h)
        .map(|c| c[1].to_string());
    let m_touch =
        rx(r#"rel="apple-touch-icon"[^>]*href="data:image/png;base64,([A-Za-z0-9+/=]+)""#)
            .captures(&h)
            .map(|c| c[1].to_string());
    let svg_bytes = fs::read(root.join("assets/logo.svg")).unwrap_or_default();
    let mut c3_bad: Vec<String> = Vec::new();
    match &m_logo {
        None => c3_bad.push("页面无内嵌 logo".into()),
        Some(b) => {
            if base64_decode(b).unwrap_or_default() != svg_bytes {
                c3_bad.push("logo 与 assets/logo.svg 不一致".into());
            }
        }
    }
    match &m_ico {
        None => c3_bad.push("页面无内嵌 favicon".into()),
        Some(b) => {
            if base64_decode(b).unwrap_or_default() != ico {
                c3_bad.push("favicon 与 assets/favicon.ico 不一致".into());
            }
        }
    }
    match &m_touch {
        None => c3_bad.push("页面无内嵌 apple-touch-icon".into()),
        Some(b) => {
            if base64_decode(b).unwrap_or_default() != touch {
                c3_bad.push("apple-touch-icon 与 assets/apple-touch-icon.png 不一致".into());
            }
        }
    }
    ctx.rec(
        "C3 页面内嵌品牌件与磁盘派生件逐字节一致",
        c3_bad.is_empty(),
        &if c3_bad.is_empty() {
            "logo ＋ favicon ＋ apple-touch-icon 均一致".to_string()
        } else {
            c3_bad.join("；")
        },
    );

    let m_ogi =
        rx(r#"<meta property="og:image" content="data:image/png;base64,([A-Za-z0-9+/=]+)">"#)
            .captures(&h)
            .map(|c| c[1].to_string());
    let m_ogw = rx(r#"<meta property="og:image:width" content="(\d+)">"#)
        .captures(&h)
        .map(|c| c[1].to_string());
    let m_ogh = rx(r#"<meta property="og:image:height" content="(\d+)">"#)
        .captures(&h)
        .map(|c| c[1].to_string());
    let mut c4_bad: Vec<String> = Vec::new();
    match &m_ogi {
        None => c4_bad.push("页面无 og:image data URI".into()),
        Some(b) => {
            if base64_decode(b).unwrap_or_default() != touch {
                c4_bad.push("og:image 与 assets/apple-touch-icon.png 不一致".into());
            }
        }
    }
    if m_ogw.as_deref() != Some("180") {
        c4_bad.push("og:image:width 非 180".into());
    }
    if m_ogh.as_deref() != Some("180") {
        c4_bad.push("og:image:height 非 180".into());
    }
    ctx.rec(
        "C4 og:image 与 apple-touch-icon 逐字节一致且尺寸元数据完整（2026-10-12 141 批）",
        c4_bad.is_empty(),
        &if c4_bad.is_empty() {
            format!("og:image ＝ apple-touch-icon（{} B），180x180", touch.len())
        } else {
            c4_bad.join("；")
        },
    );

    // ---- D 自包含性 ----
    let mut ext: Vec<String> = Vec::new();
    for (pat, name) in [
        (r#"src\s*=\s*["']https?://"#, "src= 外链"),
        (r#"href\s*=\s*["']https?://"#, "href= 外链"),
        (r#"url\(\s*["']?https?://"#, "url() 外链"),
        ("@import", "@import"),
    ] {
        let k = rx(pat).find_iter(&h).count();
        if k > 0 {
            ext.push(format!("{name} {k} 处"));
        }
    }
    ctx.rec(
        "D1 index.html 零外部资源依赖",
        ext.is_empty(),
        &if ext.is_empty() {
            "无 http(s) 外链、无 @import".to_string()
        } else {
            ext.join("；")
        },
    );

    let m_tag = rx(r#"<script\b[^>]*\bid="opt-data-blob"[^>]*>"#)
        .find(&h)
        .map(|m| (m.start(), m.end()));
    match m_tag {
        None => {
            ctx.rec(
                "D2 内嵌数据 blob 的 SRI 自校验一致",
                false,
                "未找到 id=opt-data-blob",
            );
        }
        Some((s, e)) => {
            let tag = &h[s..e];
            let mi = rx(r#"data-integrity="sha256-([A-Za-z0-9+/=]+)""#)
                .captures(tag)
                .map(|c| c[1].to_string());
            match mi {
                None => {
                    ctx.rec(
                        "D2 内嵌数据 blob 的 SRI 自校验一致",
                        false,
                        "数据块缺 data-integrity",
                    );
                }
                Some(declared) => {
                    let end = h[e..]
                        .find("</script>")
                        .map(|x| e + x)
                        .unwrap_or(h.len() - 1);
                    let payload: String =
                        h[e..end].chars().filter(|c| !c.is_whitespace()).collect();
                    let got = base64_encode(&Sha256::digest(payload.as_bytes()));
                    let ok = got == declared;
                    ctx.rec(
                        "D2 内嵌数据 blob 的 SRI 自校验一致",
                        ok,
                        &format!(
                            "blob {} 字节{}",
                            payload.len(),
                            if ok {
                                String::new()
                            } else {
                                format!("；声明 {declared} 实得 {got}")
                            }
                        ),
                    );
                }
            }
        }
    }

    // ---- E 测试夹具口径一致性 ----
    let m_v = rx(r"<strong>(\d+)</strong><small>主线")
        .captures(&h)
        .map(|c| c[1].to_string());
    let m_c = rx(r"<strong>(\d+)</strong><small>正章")
        .captures(&h)
        .map(|c| c[1].to_string());
    let m_s = rx(r"<strong>(\d+)</strong><small>节级落点")
        .captures(&h)
        .map(|c| c[1].to_string());
    if let (Some(v), Some(c), Some(s)) = (m_v, m_c, m_s) {
        let stat = format!("{v} 卷 {c} 章 {s} 节");
        let n_src = h.matches("class=\"src\"").count();
        let tests = root.join("tests");
        let mut suite_files: Vec<String> = fs::read_dir(&tests)
            .map(|rd| {
                rd.filter_map(|e| e.ok())
                    .filter_map(|e| e.file_name().to_str().map(|s| s.to_string()))
                    .filter(|f| {
                        f.ends_with(".mjs") && !f.starts_with('_') && !f.starts_with("probe")
                    })
                    .collect()
            })
            .unwrap_or_default();
        suite_files.sort();
        let mut bad_stat: Vec<String> = Vec::new();
        let mut bad_src: Vec<String> = Vec::new();
        let re_stat = rx(r"\d+ 卷 \d+ 章 \d+ 节");
        let re_note = rx(r"注\s*(\d+)");
        for fn_ in &suite_files {
            let txt = read_text(&tests.join(fn_));
            let mut seen = BTreeSet::new();
            for m in re_stat.find_iter(&txt) {
                if m.as_str() != stat {
                    seen.insert(m.as_str().to_string());
                }
            }
            for v in seen {
                bad_stat.push(format!("{fn_}：{v}"));
            }
            let mut nums = BTreeSet::new();
            for cm in re_note.captures_iter(&txt) {
                if let Ok(n) = cm[1].parse::<usize>() {
                    nums.insert(n);
                }
            }
            for n in nums {
                if n != n_src {
                    bad_src.push(format!("{fn_}：注 {n}（页面 {n_src}）"));
                }
            }
        }
        ctx.rec(
            "E1 套件口径串与页面 doc-metrics 一致",
            bad_stat.is_empty(),
            &if bad_stat.is_empty() {
                format!("{stat}（{} 个套件文件）", suite_files.len())
            } else {
                bad_stat.join("；")
            },
        );
        ctx.rec(
            "E2 套件溯源注计数与页面 .src 节数一致",
            bad_src.is_empty(),
            &if bad_src.is_empty() {
                format!("注 {n_src}")
            } else {
                bad_src.join("；")
            },
        );

        // E3 断言清单 ↔ record() 编号一一对应
        let vs = read_text(&tests.join("visual_regression.mjs"));
        let suite_t: BTreeSet<u32> = rx(r"record\(\s*'T(\d+)")
            .captures_iter(&vs)
            .filter_map(|c| c[1].parse::<u32>().ok())
            .collect();
        let rm = read_text(&tests.join("README.md"));
        let mut doc_t: BTreeSet<u32> = BTreeSet::new();
        let re_t = rx(r"T(\d+)");
        for ln in rm.lines() {
            if ln.starts_with("- T") {
                for c in re_t.captures_iter(ln) {
                    if let Ok(n) = c[1].parse::<u32>() {
                        doc_t.insert(n);
                    }
                }
            }
        }
        let only_suite: Vec<u32> = suite_t.difference(&doc_t).copied().collect();
        let only_doc: Vec<u32> = doc_t.difference(&suite_t).copied().collect();
        let e3_ok = only_suite.is_empty() && only_doc.is_empty();
        ctx.rec(
            "E3 断言清单 T 编号集与套件 record() 一致",
            e3_ok,
            &if e3_ok {
                format!(
                    "T1–T{} 共 {} 项，双向吻合",
                    suite_t.iter().next_back().copied().unwrap_or(0),
                    suite_t.len()
                )
            } else {
                format!("套件独有 T{only_suite:?}；清单独有 T{only_doc:?}")
            },
        );
    } else {
        ctx.rec(
            "E1/E2/E3 测试夹具口径一致性",
            false,
            "无法从 doc-metrics 解析口径三元组",
        );
    }

    // ---- E4 未决项交叉核验 ----
    match fs::read_to_string(root.join("data/outline.txt")) {
        Err(e) => {
            ctx.rec(
                "E4 未决项格与内容源结构性待补声明双向一致",
                false,
                &format!("内容源读取失败：{e}"),
            );
        }
        Ok(ol_text) => {
            let n_decl = count_pending_decl(&ol_text);
            let p_page = page_pending_value(&h);
            let page_s = if p_page != 0 {
                p_page.to_string()
            } else {
                "无（N_PENDING=0，整格隐藏）".to_string()
            };
            ctx.rec(
                "E4 未决项格与内容源结构性待补声明双向一致",
                n_decl as i64 == p_page,
                &format!("源声明 {n_decl} ／ 页面格 {page_s}"),
            );
        }
    }

    println!("{}", "-".repeat(68));
    if !ctx.fails.is_empty() {
        println!(
            "门禁结论：FAIL {} 项 —— {}",
            ctx.fails.len(),
            ctx.fails.join("；")
        );
        return 1;
    }
    println!(
        "门禁结论：页面资产层完整性 PASS（INFO {} 项）",
        ctx.infos.len()
    );
    0
}

fn cmd_selftest() -> i32 {
    let tmp = std::env::temp_dir().join(format!(
        "pageassets_selftest_{}_{}",
        std::process::id(),
        std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0)
    ));
    let decl_line = "- 1.1 测试节@@〔待补·待重建：正文期补齐〕";
    let quote_line = "- 1.1 测试节@@〔溯源：镜像旧标注“待补（B3 深化）”——引述不计〕";
    let cases: [(&str, Option<i64>, &str, bool); 4] = [
        (
            "T1 引述误报守护（页面 1 ／ 源引述）",
            Some(1),
            quote_line,
            true,
        ),
        ("T2 反向脱节（页面无 ／ 源声明）", None, decl_line, true),
        ("T3 合法对（页面 1 ／ 源声明 1）", Some(1), decl_line, false),
        ("T4 引述不计入（页面无 ／ 源引述）", None, quote_line, false),
    ];
    println!("第九件 --selftest：E4 判据非空（临时最小树四用例）");
    let mut ok_all = true;
    for (i, (name, val, line, exp_fail)) in cases.iter().enumerate() {
        let d = tmp.join(format!("case{i}"));
        let _ = fs::create_dir_all(d.join("data"));
        let idx = match val {
            None => "<div class=\"doc-metrics\"></div>".to_string(),
            Some(v) => format!(
                "<div class=\"doc-metric\"><span>未决项</span><strong>{v}</strong><small>{NOTE}</small></div>"
            ),
        };
        let _ = fs::write(d.join("index.html"), idx);
        let _ = fs::write(d.join("data/outline.txt"), format!("{line}\n"));
        let n_src = count_pending_decl(&read_text(&d.join("data/outline.txt")));
        let n_page = page_pending_value(&read_text(&d.join("index.html")));
        let got_fail = n_src as i64 != n_page;
        let ok = got_fail == *exp_fail;
        ok_all = ok_all && ok;
        println!(
            "  {} {name}（源 {n_src} ／ 页面 {n_page}；预期 {}，实得 {}）",
            if ok { "✅" } else { "❌" },
            if *exp_fail { "FAIL" } else { "PASS" },
            if got_fail { "FAIL" } else { "PASS" }
        );
    }
    let _ = fs::remove_dir_all(&tmp);
    if ok_all {
        println!("  ✅ E4 判据非空：四用例（双向×正反）全部命中");
        0
    } else {
        eprintln!("  ❌ E4 判据可能为空：存在未命中用例");
        1
    }
}

pub fn run(repo_root: &Path, args: &[String]) -> Result<ExitCode> {
    let mut root = repo_root.join("05-卷册大纲/目录");
    let mut selftest = false;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--root" => {
                if i + 1 < args.len() {
                    root = PathBuf::from(&args[i + 1]);
                    i += 2;
                    continue;
                }
            }
            "--selftest" => selftest = true,
            "--refresh-source-cmap" => {
                eprintln!(
                    "错误：--refresh-source-cmap 已按 ADR-0029 移交 font_subset_rebuild.py；\
                     请运行 `python font_subset_rebuild.py --refresh-source-cmap`"
                );
                return Ok(ExitCode::from(2));
            }
            _ => {}
        }
        i += 1;
    }
    if selftest {
        return Ok(ExitCode::from(cmd_selftest() as u8));
    }
    let mut ctx = Ctx {
        root,
        fails: Vec::new(),
        infos: Vec::new(),
    };
    Ok(ExitCode::from(main_flow(&mut ctx) as u8))
}
