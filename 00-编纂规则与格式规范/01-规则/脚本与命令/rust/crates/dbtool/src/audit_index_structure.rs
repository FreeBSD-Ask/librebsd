//! 第七件：05-卷册大纲/目录结构自检门禁（替代 audit_index_structure.py）。
//!
//! 对 `05-卷册大纲/目录/index.html` 做 A／A2／B—R 组静态自检；0 异常 exit 0，有异常 exit 1。
//! `--path <file>` 指定文件（备份件交叉验证／第十二件负向自检夹具）。
//! 卷序索引表（SPINE／HORIZ／BIB_HAS／R_VOLS）为本件唯一源，重排卷序须同步维护。

use anyhow::Result;
use regex::Regex;
use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

// ── 卷序索引表（唯一源；重排卷序须同步）────────────────────────────────────
const SPINE: &[(i32, &str, i32)] = &[
    (12, "BSD 伊始", 1973),
    (13, "4.3BSD", 1981),
    (14, "CSRG 后期", 1983),
    (22, "法律危机", 1992),
    (27, "大分裂", 1992),
    (36, "FreeBSD 操作系统的历史", 1993),
    (40, "NetBSD 操作系统的历史", 1993),
    (44, "OpenBSD 操作系统的历史", 1995),
    (48, "DragonFly BSD 操作系统的历史", 2003),
];
const HORIZ: &[(i32, &str)] = &[
    (4, "UNIX 人物志"),
    (7, "UNIX 学术史"),
    (11, "DARPA"),
    (16, "GNU 与自由软件运动"),
    (17, "Minix 的世界"),
    (18, "独立操作系统的形成"),
    (19, "UNIX 战争"),
    (20, "商业 UNIX 市场与标准化"),
    (28, "分裂前的 BSD UNIX 人物志"),
    (30, "BSD UNIX 学术史"),
    (31, "BSD UNIX 技术专题史"),
    (32, "开源运动"),
    (33, "遮蔽与文化挪用"),
    (34, "来源、参照与判定"),
    (38, "FreeBSD 人物志"),
    (42, "NetBSD 人物"),
    (46, "OpenBSD 人物志"),
    (50, "DragonFly BSD 人物志"),
    (52, "技术发展史的横向比较"),
    (54, "BSD 社区与相关领域人物志"),
    (55, "当代 BSD 学术史"),
    (58, "macOS"),
    (59, "BSD 许可证与法律"),
    (60, "BSD 软件作品史"),
    (62, "BSD 合规"),
    (63, "BSD-Linux 关系史"),
    (64, "BSD 分支的治理制度"),
    (67, "会议网络"),
    (69, "BSD 的传播载体"),
    (70, "会者定离"),
];
const BIB_HAS: &[i32] = &[];
const R_VOLS: &[i32] = &[
    11, 12, 17, 28, 30, 31, 32, 33, 34, 35, 37, 38, 39, 41, 42, 43, 45, 46, 47, 49, 52, 53, 54, 55,
    56, 59, 60, 64,
];
const N_E_EXEMPT: &[(&str, &str)] = &[("18", "6")];
const O_EXEMPT: &[&str] = &[
    "第三方",
    "三权分立",
    "二进制",
    "四项自由",
    "条款 BSD",
    "双源",
    "非二分性",
    "进一步",
    "一方面",
    "另一方面",
    "一致性",
    "一律",
    "一体",
    "一定",
    "一起",
    "一览",
    "一并",
    "唯一",
    "同一",
    "一元",
    "三元",
    "二元",
    "一揽子",
    "一体化",
    "一书",
    "一脉",
    "一代",
    "两代",
    "下一代",
    "一分",
    "多数",
    "多方",
    "多元",
    "多种",
    "多项",
    "多维",
    "多层",
    "多个",
    "多重",
    "多次",
    "一处",
    "两处",
    "多处",
    "一线",
    "一次",
    "两步",
    "一步",
    "一部",
    "一面",
    "第一",
    "第二",
    "第三",
    "第四",
    "第五",
    "第六",
    "第七",
    "第八",
    "第九",
    "第十",
    "多处理",
    "多向",
    "多家",
    "多极",
    "多阶",
    "二型",
    "两轮",
    "六个月",
];
const MIG_OK: [&str; 4] = [
    "城市形成与大学迁入",
    "自第四卷第 3 章 3.7 迁入",
    "14.11 分工”分句失据",
    "注因两章同迁入本卷而消解",
];
const MIG_OK_EXTRA: [&str; 1] = ["基本系统迁入 Git 的年份"];
const DUP_OK: [&str; 9] = [
    "与同时期操作系统的比较",
    "同时期操作系统",
    "参照：美学史与软件美学研究",
    "证据层级：当事人叙述",
    "从物质证据到文化解释",
    "尚未解决的问题：缺失档案",
    "ASLR 与 KASLR",
    "BDFL",
    "本章书目述评",
];

fn rx(pat: &str) -> Regex {
    use std::sync::Mutex;
    static CACHE: OnceLock<Mutex<HashMap<String, Regex>>> = OnceLock::new();
    let cache = CACHE.get_or_init(|| Mutex::new(HashMap::new()));
    let mut g = cache.lock().unwrap();
    if let Some(r) = g.get(pat) {
        return r.clone();
    }
    let r = Regex::new(pat).unwrap();
    g.insert(pat.to_string(), r.clone());
    r
}

fn latin_run() -> Regex {
    rx(r"[A-Za-z0-9][A-Za-z0-9._/+-]*")
}
fn o_num() -> Regex {
    rx(
        r"([二三四五六七八九十两])\s*(大|个|项|类|种|条|款|点|层|重|阶|路|线|方|面|维|向|支|分|处|家|名)",
    )
}
fn o_col() -> Regex {
    rx(r"各\s*(分支|项目|BSD|操作系统)")
}
fn o_note_ref() -> Regex {
    rx(r"^[^。；：]{0,6}注")
}
fn oscmp() -> Regex {
    rx("操作系统比较|OS 比较|同时期操作系统|同时代操作系统|同期操作系统")
}
fn vre() -> Regex {
    rx(r"[0-9]+(\.[0-9]+)*x|[0-9]+BSD")
}
fn mig_re() -> Regex {
    rx(r"迁入|并入本章|自卷\s*[0-9一二三四五六七八九十百]+\s*旧")
}
fn tags_re() -> Regex {
    rx(r"<[^>]+>")
}

fn cn2int(s: &str) -> i32 {
    const CN: &str = "零一二三四五六七八九";
    let idx = |c: char| CN.chars().position(|x| x == c).unwrap_or(0) as i32;
    if s == "十" {
        return 10;
    }
    if let Some(rest) = s.strip_prefix('十') {
        return 10 + rest.chars().next().map(idx).unwrap_or(0);
    }
    if let Some((a, b)) = s.split_once('十') {
        let hi = a.chars().next().map(idx).unwrap_or(0);
        let lo = b.chars().next().map(idx).unwrap_or(0);
        return hi * 10 + lo;
    }
    s.chars().next().map(idx).unwrap_or(0)
}

fn title_len(s: &str) -> usize {
    latin_run().replace_all(s, "\u{0}").chars().count()
}

fn py_str(s: &str) -> String {
    let has_s = s.contains('\'');
    let has_d = s.contains('"');
    let quote = if has_s && !has_d { '"' } else { '\'' };
    let mut out = String::new();
    out.push(quote);
    for c in s.chars() {
        match c {
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            _ if c == quote => {
                out.push('\\');
                out.push(c);
            }
            _ => out.push(c),
        }
    }
    out.push(quote);
    out
}

fn py_list(items: &[String]) -> String {
    format!(
        "[{}]",
        items
            .iter()
            .map(|s| py_str(s))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

fn py_list_int(items: &[i32]) -> String {
    format!(
        "[{}]",
        items
            .iter()
            .map(|x| x.to_string())
            .collect::<Vec<_>>()
            .join(", ")
    )
}

/// (int, str) 列表。
fn py_list_is(items: &[(i32, String)]) -> String {
    format!(
        "[{}]",
        items
            .iter()
            .map(|(a, b)| format!("({}, {})", a, py_str(b)))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

/// (int, str, str) 列表。
fn py_list_iss(items: &[(i32, String, String)]) -> String {
    format!(
        "[{}]",
        items
            .iter()
            .map(|(a, b, c)| format!("({}, {}, {})", a, py_str(b), py_str(c)))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

/// (int, int) 列表。
fn py_list_ii(items: &[(i32, i32)]) -> String {
    format!(
        "[{}]",
        items
            .iter()
            .map(|(a, b)| format!("({}, {})", a, b))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

/// 复刻 `<ul` 配对收尾（对应 Python `_match_ul_end`，text[open_pos:] 以 `<ul` 开头）。
fn match_ul_end(text: &str, open_pos: usize) -> usize {
    let mut depth = 0i32;
    let mut i = open_pos;
    loop {
        let no = text[i..].find("<ul").map(|x| x + i).unwrap_or(usize::MAX);
        let nc = text[i..].find("</ul>").map(|x| x + i);
        let nc = match nc {
            Some(x) => x,
            None => return text.len(),
        };
        if no != usize::MAX && no < nc {
            depth += 1;
            i = text[no..]
                .find('>')
                .map(|x| x + no + 1)
                .unwrap_or(text.len());
        } else {
            depth -= 1;
            i = nc + 5;
            if depth == 0 {
                return i;
            }
        }
    }
}

/// 掩码 `<script>`／`<style>` 块（对应 `re.sub(r"<(script|style)[^>]*>.*?</\1>", ...)`）。
/// `fill` 决定替换文本：空格按原长度、单个空格、或按原块换行数。

#[derive(Clone, Copy)]
enum MaskMode {
    Spaces,
    SingleSpace,
    Newlines,
}

/// 掩码 HTML 注释（Q 组，换行数占位）。
fn mask_comments(text: &str) -> String {
    let re = rx("(?s)<!--.*?-->");
    re.replace_all(text, |c: &regex::Captures| {
        "\n".repeat(c[0].matches('\n').count())
    })
    .to_string()
}

fn strip_tags(s: &str) -> String {
    tags_re().replace_all(s, "").to_string()
}

/// O 组判据：题文命中「计数概括式或集合名词」返回命中形制。
fn o_flag(s: &str) -> Option<String> {
    let total = s.chars().count();
    let check = |m_start: usize, m_end: usize, tok0: String| -> Option<String> {
        let sc = s[..m_start].chars().count();
        let ec = s[..m_end].chars().count();
        let ctx_start = sc.saturating_sub(10);
        let ctx_end = (ec + 18).min(total);
        let ctx: String = s
            .chars()
            .skip(ctx_start)
            .take(ctx_end - ctx_start)
            .collect();
        if O_EXEMPT.iter().any(|e| ctx.contains(e)) {
            return None;
        }
        let before: String = s.chars().take(sc).collect();
        let after: String = s.chars().skip(ec).collect();
        let pre = before
            .split([
                ' ', '\u{3000}', '（', '）', '(', ')', '，', '。', '；', '：', '、',
            ])
            .next_back()
            .unwrap_or("");
        let post = after
            .split([
                ' ', '\u{3000}', '（', '）', '(', ')', '，', '。', '；', '：', '、',
            ])
            .next()
            .unwrap_or("");
        let tok = format!("{pre}{tok0}{post}");
        if tok.contains('/')
            && (tok.contains(".md") || tok.contains("05-卷册大纲") || tok.starts_with("05-"))
        {
            return None;
        }
        if o_note_ref().is_match(&after) {
            return None;
        }
        Some(tok0)
    };
    for m in o_num().find_iter(s) {
        if let Some(x) = check(m.start(), m.end(), m.as_str().to_string()) {
            return Some(x);
        }
    }
    for m in o_col().find_iter(s) {
        if let Some(x) = check(m.start(), m.end(), m.as_str().to_string()) {
            return Some(x);
        }
    }
    None
}

fn py_bool(b: bool) -> &'static str {
    if b { "True" } else { "False" }
}

fn py_sss3(a: &str, b: &str, c: &str) -> String {
    format!("({}, {}, {})", py_str(a), py_str(b), py_str(c))
}

/// 按字符区间切片（对应 Python str[start:end]）。卷偏移是字符数——见 vols 构造处
/// `h.chars().count()` 的 END 哨兵；勿改成字节切片，否则卷段错位（2026-12-21 审计 A1 实测）。
fn slice(s: &str, a: usize, b: usize) -> String {
    s.chars().skip(a).take(b - a).collect()
}

/// 按字节区间切片。regex match 的 start()／end() 是字节偏移，此类调用点须用本函数。
fn slice_bytes(s: &str, a: usize, b: usize) -> &str {
    if a >= b || a >= s.len() {
        return "";
    }
    let mut a = a;
    let mut b = b.min(s.len());
    while a < s.len() && !s.is_char_boundary(a) {
        a += 1;
    }
    while b > a && !s.is_char_boundary(b) {
        b -= 1;
    }
    &s[a..b]
}

/// 复刻章节体正则（含 lookahead）：配对 sections 的 `</ul>` 后须随 `<h3` 或 `</section>`。
fn find_chapters(seg: &str) -> Vec<(String, String, String)> {
    let re = rx(r#"(?s)<h3 class="chapter" id="([^"]+)">(.*?)</h3>\s*<ul class="sections">"#);
    let close_re = rx(r"</ul>");
    let mut out = Vec::new();
    for m in re.captures_iter(seg) {
        let open = m.get(0).unwrap().end();
        let rest = &seg[open..];
        let mut chosen: Option<usize> = None;
        for c in close_re.find_iter(rest) {
            if rest[c.end()..].trim_start().starts_with("<h3")
                || rest[c.end()..].trim_start().starts_with("</section>")
            {
                chosen = Some(c.end());
                break;
            }
        }
        if let Some(end) = chosen {
            out.push((m[1].to_string(), m[2].to_string(), rest[..end].to_string()));
        }
    }
    out
}

fn strip_span_src(s: &str) -> String {
    rx(r#"(?s)<span class="src">.*?</span>"#)
        .replace_all(s, "")
        .to_string()
}

fn de_sentinel(s: &str) -> String {
    rx(r"\x00SUB\d+\x00").replace_all(s, "").to_string()
}

fn stash_subsections(raw_ul: &str) -> (String, Vec<String>) {
    let re = rx(r#"(?s)<ul class="subsections">(.*?)</ul>"#);
    let mut blocks: Vec<String> = Vec::new();
    let flat = re.replace_all(raw_ul, |c: &regex::Captures| {
        blocks.push(c[1].to_string());
        format!("\u{0}SUB{}\u{0}", blocks.len() - 1)
    });
    (flat.to_string(), blocks)
}

fn mask_script_style_len(text: &str, mode: MaskMode) -> String {
    let open = rx(r"(?i)<(script|style)([^>]*)>");
    let mut out = String::new();
    let mut pos = 0usize;
    while let Some(m) = open.find_at(text, pos) {
        let tag = if text[m.start()..]
            .to_ascii_lowercase()
            .starts_with("<script")
        {
            "</script>"
        } else {
            "</style>"
        };
        let close = match text[m.end()..].to_ascii_lowercase().find(tag) {
            Some(x) => m.end() + x + tag.len(),
            None => break,
        };
        out.push_str(&text[pos..m.start()]);
        let block = &text[m.start()..close];
        match mode {
            MaskMode::Spaces => out.push_str(&" ".repeat(block.chars().count())),
            MaskMode::SingleSpace => out.push(' '),
            MaskMode::Newlines => out.push_str(&"\n".repeat(block.matches('\n').count())),
        }
        pos = close;
    }
    out.push_str(&text[pos..]);
    out
}

enum ChBad {
    Nums(Vec<i32>),
    Text(String),
}

fn selftest() -> Result<ExitCode> {
    let mut fails = 0usize;
    let mut check = |name: &str, cond: bool| {
        if cond {
            println!("  [PASS] {name}");
        } else {
            fails += 1;
            println!("  [FAIL] {name}");
        }
    };
    check("cn2int 单字", cn2int("三") == 3);
    check("cn2int 十", cn2int("十") == 10);
    check("cn2int 十二", cn2int("十二") == 12);
    check("cn2int 二十三", cn2int("二十三") == 23);
    check("title_len 纯拉丁词按 1 计", title_len("UNIX") == 1);
    check("title_len 中文逐字", title_len("中文") == 2);
    check("py_str 单引号内容用双引号包裹", py_str("a'b") == "\"a'b\"");
    check("py_str 换行转义", py_str("a\nb") == "'a\\nb'");
    if fails == 0 {
        println!("[PASS] audit-index-structure selftest 全过");
        Ok(ExitCode::from(0))
    } else {
        println!("[FAIL] audit-index-structure selftest 失败 {fails} 项");
        Ok(ExitCode::from(1))
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    if args.iter().any(|a| a == "--selftest") {
        return selftest();
    }
    let mut path: Option<PathBuf> = None;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--path" => {
                i += 1;
                if i < args.len() {
                    path = Some(PathBuf::from(&args[i]));
                }
            }
            "--root" => {
                i += 1;
            }
            _ => {}
        }
        i += 1;
    }
    let p = path.unwrap_or_else(|| root.join("05-卷册大纲/目录/index.html"));
    let raw = fs::read(&p).map_err(|e| anyhow::anyhow!("读取 {} 失败：{}", p.display(), e))?;
    let mut bad: Vec<String> = Vec::new();
    if raw.starts_with(&[0xEF, 0xBB, 0xBF]) {
        bad.push("含 UTF-8 BOM".into());
    }
    if raw.windows(2).any(|w| w == b"\r\n") {
        bad.push("含 CRLF".into());
    }
    let h = String::from_utf8_lossy(&raw).to_string();
    if h.contains('\u{FFFD}') {
        bad.push("含替换字符 U+FFFD".into());
    }
    let n_corner = h.matches('\u{300C}').count()
        + h.matches('\u{300D}').count()
        + h.matches('\u{300E}').count()
        + h.matches('\u{300F}').count();
    if n_corner > 0 {
        bad.push(format!("含直角/白角引号 {} 处", n_corner));
    }
    println!(
        "A 编码: {}",
        if bad.is_empty() {
            "PASS".into()
        } else {
            format!("FAIL {}", bad.join("; "))
        }
    );

    // A2
    let mut sp_bad: Vec<String> = Vec::new();
    let n_u3000 = h.matches('\u{3000}').count();
    if n_u3000 > 0 {
        sp_bad.push(format!(
            "含全角空格 U+3000 {} 处（禁用；卷题应用 2 个半角空格）",
            n_u3000
        ));
    }
    let h2_static: Vec<String> = rx("(?s)<h2>(.*?)</h2>")
        .captures_iter(&h)
        .map(|c| c[1].to_string())
        .filter(|t| !t.contains('\'') && !t.contains('+'))
        .collect();
    let bad_vt_re = rx(r"^第[一二三四五六七八九十]+卷  \S");
    let bad_vt_items: Vec<String> = h2_static
        .iter()
        .filter(|t| !bad_vt_re.is_match(t))
        .take(3)
        .map(|t| t.chars().take(18).collect())
        .collect();
    if !bad_vt_items.is_empty() {
        sp_bad.push(format!(
            "卷题形制异常 {} 处（应「第N卷」＋2 个半角空格＋题名）：{}",
            bad_vt_items.len(),
            py_list(&bad_vt_items)
        ));
    }
    let lsp = r#"<span lang="[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*">"#;
    let n_ch_ok = rx(&format!(
        r#"<h3 class="chapter" id="vol-\d+-ch-\d+">第 \d+ 章 (?:[^<]|{lsp})"#
    ))
    .find_iter(&h)
    .count();
    let n_ch_all = h.matches("<h3 class=\"chapter\" id=\"vol-").count();
    if n_ch_ok != n_ch_all {
        sp_bad.push(format!(
            "章题形制异常 {} 处（应「第 N 章」＋1 个半角空格＋题名）",
            n_ch_all - n_ch_ok
        ));
    }
    let n_dbl =
        h.matches("</span>  ").count() + rx(&format!(r"章  (?:[^<]|{lsp})")).find_iter(&h).count();
    if n_dbl > 0 {
        sp_bad.push(format!(
            "序号或章题后连空两格 {} 处（应有且只有 1 个半角空格）",
            n_dbl
        ));
    }
    println!(
        "A2 空格形制: {} （卷题 {} 处／章题 {} 处／U+3000 {} 处）",
        if sp_bad.is_empty() {
            "PASS".into()
        } else {
            format!("FAIL {}", sp_bad.join("; "))
        },
        h2_static.len(),
        n_ch_all,
        n_u3000
    );

    // 卷块（字符索引）
    let vol_re =
        rx(r#"(?s)<section class="doc-block" id="(vol-\d+)" role="doc-part">\s*<h2>(.*?)</h2>"#);
    let mut vols: Vec<(String, String, usize)> = vol_re
        .captures_iter(&h)
        .map(|c| {
            (
                c[1].to_string(),
                strip_tags(&c[2]).trim().to_string(),
                h[..c.get(0).unwrap().start()].chars().count(),
            )
        })
        .collect();
    vols.push(("END".into(), "".into(), h.chars().count()));
    let vno: Vec<i32> = vols[..vols.len() - 1]
        .iter()
        .map(|v| v.0.split('-').nth(1).unwrap().parse().unwrap())
        .collect();
    let ok_b = vno.len() == BTreeSet::from_iter(vno.iter().copied()).len()
        && (0..vno.len().saturating_sub(1)).all(|i| vno[i] < vno[i + 1]);
    let mut vtitle_bad: Vec<String> = Vec::new();
    let vt_re = rx(r"^第([一二三四五六七八九十]+)卷[　\s]*(.*)$");
    for (i, (_vid, t, _)) in vols[..vols.len() - 1].iter().enumerate() {
        let ok = vt_re
            .captures(t)
            .map(|m| cn2int(&m[1]) == vno[i])
            .unwrap_or(false);
        if !ok {
            vtitle_bad.push(t.clone());
        }
    }
    println!(
        "B 卷: 锚点 {} 个，1..{} 连续唯一 ? {} | 卷题序数不符 {}",
        vno.len(),
        vno.len(),
        py_bool(ok_b),
        vtitle_bad.len()
    );
    for t in &vtitle_bad {
        println!("   ❌ {}", t);
    }

    // ── C/D/E ───────────────────────────────────────────────────────────
    let mut ch_total = 0usize;
    let mut sub_total = 0usize;
    let mut sub_src_total = 0usize;
    let mut ch_bad: Vec<(String, ChBad)> = Vec::new();
    let mut sec_bad: Vec<(String, String)> = Vec::new();
    let mut bib_bad: Vec<(String, String)> = Vec::new();
    let mut dup_ch: Vec<(String, String, String)> = Vec::new();
    let mut bib_none: Vec<(String, String)> = Vec::new();
    let mut appx_bad: Vec<(String, String)> = Vec::new();
    let mut os_bad: Vec<(String, String, String)> = Vec::new();
    let mut os_n = 0usize;
    let mut tri_bad: Vec<(String, String)> = Vec::new();
    let mut seen_ch: HashMap<String, String> = HashMap::new();
    let mut sec_total = 0usize;
    let mut src_total = 0usize;
    let ch_re = rx(r"ch-(\d+)$");
    let li_re = rx(r"(?s)<li[^>]*>(.*?)</li>");
    let sm_re = rx(r#"(?s)<span class="sec-num">([\d.]+)</span>(.*)$"#);

    for (i, (vid, _vt, st)) in vols[..vols.len() - 1].iter().enumerate() {
        let seg = mask_script_style_len(&slice(&h, *st, vols[i + 1].2), MaskMode::Spaces);
        let chs = find_chapters(&seg);
        if chs.is_empty() {
            tri_bad.push((vid.clone(), "无章之卷".into()));
        }
        let mut seen_in_vol: HashMap<String, String> = HashMap::new();
        let _seg_flat = rx(r#"(?s)<ul class="subsections">.*?</ul>"#)
            .replace_all(&seg, |c: &regex::Captures| " ".repeat(c[0].chars().count()))
            .to_string();
        let seg_li = li_re.find_iter(&_seg_flat).count();
        let mut _ch_li = 0usize;
        let nums: Vec<i32> = chs
            .iter()
            .map(|(cid, _, _)| ch_re.captures(cid).unwrap()[1].parse().unwrap())
            .collect();
        if nums != (1..=chs.len() as i32).collect::<Vec<_>>() {
            ch_bad.push((vid.clone(), ChBad::Nums(nums.clone())));
        }
        for (cid, ct, raw_ul) in &chs {
            ch_total += 1;
            let cn_: i32 = nums[chs.iter().position(|(c, _, _)| c == cid).unwrap_or(0)];
            let t = strip_tags(ct).trim().to_string();
            let chap_re = rx(r"^第\s*(\d+)\s*章\s*(.*)$");
            let m = chap_re.captures(&t);
            if m.is_none() || m.as_ref().unwrap()[1].parse::<i32>().unwrap() != cn_ {
                ch_bad.push((cid.clone(), ChBad::Text(t.clone())));
            }
            let t2 = m
                .as_ref()
                .map(|x| x[2].trim().to_string())
                .unwrap_or_else(|| t.clone());
            if seen_in_vol.contains_key(&t2) {
                dup_ch.push((t2.clone(), seen_in_vol[&t2].clone(), cid.clone()));
            }
            seen_in_vol.insert(t2.clone(), cid.clone());
            seen_ch.insert(t.clone(), cid.clone());
            if rx(r"^附录").is_match(&rx(r"^第\s*\d+\s*章\s*").replace_all(&t, "")) {
                appx_bad.push((cid.clone(), t.clone()));
            }
            let (flat, sub_blocks) = stash_subsections(raw_ul);
            let lis: Vec<String> = li_re
                .captures_iter(&flat)
                .map(|c| c[1].to_string())
                .collect();
            _ch_li += lis.len();
            if lis.is_empty() {
                tri_bad.push((cid.clone(), "无节之章".into()));
            }
            let mut snums: Vec<String> = Vec::new();
            let mut titles: Vec<String> = Vec::new();
            for li in &lis {
                sec_total += 1;
                let sm = sm_re.captures(li);
                if sm.is_none() {
                    sec_bad.push((cid.clone(), de_sentinel(li).chars().take(60).collect()));
                    titles.push(String::new());
                    continue;
                }
                let sm = sm.unwrap();
                snums.push(sm[1].to_string());
                let rest = de_sentinel(&strip_span_src(&sm[2]));
                titles.push(strip_tags(&rest).trim().to_string());
                if strip_tags(&rest).trim().is_empty() {
                    sec_bad.push((cid.clone(), format!("空节题 {}", &sm[1])));
                }
                if li.contains("class=\"src\"") {
                    src_total += 1;
                }
                let msub = rx(r"\x00SUB(\d+)\x00").captures(li);
                if let Some(msub) = msub {
                    let sub_html = &sub_blocks[msub[1].parse::<usize>().unwrap()];
                    let slis: Vec<String> = li_re
                        .captures_iter(sub_html)
                        .map(|c| c[1].to_string())
                        .collect();
                    let mut subnums = Vec::new();
                    for sli in &slis {
                        sub_total += 1;
                        let sm2 = sm_re.captures(sli);
                        if sm2.is_none() {
                            sec_bad.push((
                                cid.clone(),
                                format!(
                                    "小节缺编号 {}",
                                    de_sentinel(sli).chars().take(50).collect::<String>()
                                ),
                            ));
                            continue;
                        }
                        let sm2 = sm2.unwrap();
                        subnums.push(sm2[1].to_string());
                        if strip_tags(&strip_span_src(&sm2[2])).trim().is_empty() {
                            sec_bad.push((cid.clone(), format!("空小节题 {}", &sm2[1])));
                        }
                        if sli.contains("class=\"src\"") {
                            sub_src_total += 1;
                        }
                    }
                    let want_s: Vec<String> = (1..=slis.len())
                        .map(|k| format!("{}.{}", &sm[1], k))
                        .collect();
                    if subnums != want_s {
                        sec_bad.push((
                            cid.clone(),
                            format!("小节 {} != {}", py_list(&subnums), py_list(&want_s)),
                        ));
                    }
                    for sn in &subnums {
                        if !sn.starts_with(&format!("{}.", &sm[1])) {
                            sec_bad.push((cid.clone(), format!("小节 {} 不归属节 {}", sn, &sm[1])));
                        }
                    }
                }
            }
            let want: Vec<String> = (1..=lis.len()).map(|k| format!("{}.{}", cn_, k)).collect();
            if snums != want {
                sec_bad.push((
                    cid.clone(),
                    format!("{} != {}", py_list(&snums), py_list(&want)),
                ));
            }
            for (k, tt) in titles.iter().enumerate() {
                if oscmp().is_match(tt) {
                    os_n += 1;
                    let nk = if k + 1 < titles.len() {
                        Some(titles[k + 1].clone())
                    } else {
                        None
                    };
                    if nk.is_none() || nk.as_ref().unwrap().contains("本章书目述评") {
                        continue;
                    }
                    os_bad.push((
                        cid.clone(),
                        tt.chars().take(36).collect(),
                        nk.as_ref().unwrap().chars().take(26).collect(),
                    ));
                }
            }
            let txts: Vec<String> = lis.iter().map(|x| de_sentinel(&strip_tags(x))).collect();
            let last = txts
                .last()
                .map(|x| x.trim().to_string())
                .unwrap_or_default();
            let has_bib = txts.iter().any(|x| x.contains("本章书目述评"));
            if has_bib && !last.contains("本章书目述评") {
                bib_bad.push((cid.clone(), last.chars().take(40).collect()));
            } else if !lis.is_empty() && !has_bib && !t.contains("卷末书目述评") {
                let lt = de_sentinel(&strip_span_src(&lis[lis.len() - 1]));
                bib_none.push((
                    cid.clone(),
                    strip_tags(&lt).trim().chars().take(40).collect(),
                ));
            }
        }
        if seg_li != _ch_li {
            tri_bad.push((vid.clone(), format!("章外孤立节行 {} 条", seg_li - _ch_li)));
        }
    }

    let n_ch_nums = ch_bad
        .iter()
        .filter(|(_, x)| matches!(x, ChBad::Nums(_)))
        .count();
    let n_ch_text = ch_bad
        .iter()
        .filter(|(_, x)| matches!(x, ChBad::Text(_)))
        .count();
    println!(
        "C 章: 共 {} 章 | 卷内章号异常 {} 卷 | 章题/锚点异常 {} | 卷内重题 {}",
        ch_total,
        n_ch_nums,
        n_ch_text,
        dup_ch.len()
    );
    for (cid, x) in &ch_bad {
        match x {
            ChBad::Nums(v) => println!("   ❌ {}, {}", py_str(cid), py_list_int(v)),
            ChBad::Text(t) => println!("   ❌ {}, {}", py_str(cid), py_str(t)),
        }
    }
    for (t2, prev, cid) in &dup_ch {
        println!("   ❌ 重题 {}", py_sss3(t2, prev, cid));
    }
    println!(
        "D 节: 共 {} 节（含 src 注 {}）| 小节 {} 条（含 src 注 {}）| 异常 {}",
        sec_total,
        src_total,
        sub_total,
        sub_src_total,
        sec_bad.len()
    );
    for (cid, x) in &sec_bad {
        println!("   ❌ D {}, {}", py_str(cid), py_str(x));
    }
    println!("E 述评恒末（若有述评须居末）: 异常 {}", bib_bad.len());
    for (cid, last) in &bib_bad {
        println!("   ❌ {}, {}", py_str(cid), py_str(last));
    }
    println!(
        "   参考：无「本章书目述评」节的正章 {} 个（合 27 号文「有则设、无则不设」，不计异常）",
        bib_none.len()
    );
    for (cid, x) in bib_none.iter().take(6) {
        println!("     · {} {}", cid, x);
    }

    // ── F 口径 ──────────────────────────────────────────────────────────
    let meas = (
        vno.len() as i64,
        ch_total as i64,
        sec_total as i64,
        sub_total as i64,
    );
    let dm = rx(r"<span>总卷数</span><strong>(\d+)</strong>")
        .captures(&h)
        .map(|m| m[1].parse::<i64>().unwrap())
        .unwrap_or(-1);
    let dmc = rx(r"<span>总章数</span><strong>(\d+)</strong>")
        .captures(&h)
        .map(|m| m[1].parse::<i64>().unwrap())
        .unwrap_or(-1);
    let dms = rx(r"<span>总节数</span><strong>(\d+)</strong>")
        .captures(&h)
        .map(|m| m[1].parse::<i64>().unwrap())
        .unwrap_or(-1);
    let dmsub = rx(r"<span>总小节数</span><strong>(\d+)</strong>")
        .captures(&h)
        .map(|m| m[1].parse::<i64>().unwrap())
        .unwrap_or(-1);
    let og = rx(r#"og:description" content="(\d+) 卷 (\d+) 章 (\d+) 节 (\d+) 小节"#)
        .captures(&h)
        .unwrap();
    let md = rx(r#"name="description" content="[^"]*?(\d+) 卷 (\d+) 章 (\d+) 节 (\d+) 小节"#)
        .captures(&h)
        .unwrap();
    let ft = rx(r"现行大纲目录 · (\d+) 卷 (\d+) 章 (\d+) 节 (\d+) 小节")
        .captures(&h)
        .unwrap();
    let jsonld = rx(r#"(?s)<script type="application/ld\+json"[^>]*>(.*?)</script>"#)
        .captures(&h)
        .unwrap();
    let v: serde_json::Value = serde_json::from_str(jsonld[1].trim()).unwrap();
    let mut jap: HashMap<String, i64> = HashMap::new();
    if let Some(arr) = v["additionalProperty"].as_array() {
        for pr in arr {
            if let (Some(name), Some(val)) = (pr["name"].as_str(), pr["value"].as_i64()) {
                jap.insert(name.to_string(), val);
            }
        }
    }
    let got = [
        ("doc-metrics".to_string(), (dm, dmc, dms, dmsub)),
        (
            "og".to_string(),
            (
                og[1].parse().unwrap(),
                og[2].parse().unwrap(),
                og[3].parse().unwrap(),
                og[4].parse().unwrap(),
            ),
        ),
        (
            "meta".to_string(),
            (
                md[1].parse().unwrap(),
                md[2].parse().unwrap(),
                md[3].parse().unwrap(),
                md[4].parse().unwrap(),
            ),
        ),
        (
            "footer".to_string(),
            (
                ft[1].parse().unwrap(),
                ft[2].parse().unwrap(),
                ft[3].parse().unwrap(),
                ft[4].parse().unwrap(),
            ),
        ),
        (
            "JSON-LD".to_string(),
            (jap["卷数"], jap["章数"], jap["节数"], jap["小节数"]),
        ),
        ("实测".to_string(), meas),
    ];
    let ok_f = got.iter().all(|(_, t)| *t == meas);
    let got_str = format!(
        "{{'doc-metrics': {}, 'og': {}, 'meta': {}, 'footer': {}, 'JSON-LD': {}, '实测': {}}}",
        format_tuple4(got[0].1),
        format_tuple4(got[1].1),
        format_tuple4(got[2].1),
        format_tuple4(got[3].1),
        format_tuple4(got[4].1),
        format_tuple4(got[5].1)
    );
    println!(
        "F 口径六处: {} {}",
        if ok_f { "PASS" } else { "FAIL" },
        got_str
    );

    // ── G 标签平衡 ──────────────────────────────────────────────────────
    let mut imbal: Vec<(String, (i64, i64))> = Vec::new();
    for t in ["section", "ul", "li", "span", "h3", "div", "h2", "p"] {
        let open = rx(&format!(r"<{}[\s>]", t)).find_iter(&h).count() as i64;
        let close = h.matches(&format!("</{}>", t)).count() as i64;
        if open != close {
            imbal.push((t.to_string(), (open, close)));
        }
    }
    println!("G 标签平衡: {}", py_dict_imbalance(&imbal));

    // ── H 锚点 ──────────────────────────────────────────────────────────
    let ids: Vec<String> = rx(r#"\sid="([^"]+)""#)
        .captures_iter(&h)
        .map(|c| c[1].to_string())
        .collect();
    let mut id_counts: HashMap<String, usize> = HashMap::new();
    for x in &ids {
        *id_counts.entry(x.clone()).or_insert(0) += 1;
    }
    let dupids: Vec<String> = ids
        .iter()
        .filter(|x| id_counts[*x] > 1)
        .cloned()
        .collect::<BTreeSet<_>>()
        .into_iter()
        .collect();
    let hrefs: HashSet<String> = rx(r##"href="#([^"]+)"##)
        .captures_iter(&h)
        .map(|c| c[1].to_string())
        .collect();
    let static_hrefs: Vec<String> = hrefs
        .iter()
        .filter(|x| !x.contains('\'') && !x.contains('+'))
        .cloned()
        .collect::<BTreeSet<_>>()
        .into_iter()
        .collect();
    let idset: HashSet<&str> = ids.iter().map(|s| s.as_str()).collect();
    let miss: Vec<String> = static_hrefs
        .iter()
        .filter(|x| !idset.contains(x.as_str()))
        .cloned()
        .collect::<BTreeSet<_>>()
        .into_iter()
        .collect();
    println!(
        "H 锚点: 共 {} 个，重复 {} {} | 静态站内链接 {} 条，悬空 {} {}",
        ids.len(),
        dupids.len(),
        py_list(&dupids),
        static_hrefs.len(),
        miss.len(),
        py_list(&miss)
    );

    // ── I 小字 ──────────────────────────────────────────────────────────
    let small: Vec<String> = rx(r"(?s)<small>(.*?)</small>")
        .captures_iter(&h)
        .map(|c| c[1].to_string())
        .collect();
    println!("I doc-metrics 小字: {}", py_list(&small));
    let n_bibch = seen_ch
        .values()
        .filter(|v| v.contains("卷末书目述评"))
        .count();
    println!(
        "   卷末书目述评章 {} 个；正章 {} 个；vol-note 分工注 {} 个",
        n_bibch,
        ch_total - n_bibch,
        h.matches(r#"class="vol-note""#).count()
    );

    // ── K/L/M ───────────────────────────────────────────────────────────
    let no_ch_vol = tri_bad.iter().filter(|(_, x)| x == "无章之卷").count();
    let no_sec_ch = tri_bad.iter().filter(|(_, x)| x == "无节之章").count();
    let orphan = tri_bad.iter().filter(|(_, x)| x.contains("孤立")).count();
    println!(
        "K 三级结构（卷→章→节）: 无章之卷 {} | 无节之章 {} | 章外孤立节行 {}",
        no_ch_vol, no_sec_ch, orphan
    );
    for (vid, x) in tri_bad.iter().take(10) {
        println!("   ❌ {}, {}", vid, x);
    }
    println!(
        "L 不设附录（章题不得以「附录」起首）: 命中 {} 处",
        appx_bad.len()
    );
    for (cid, t) in appx_bad.iter().take(10) {
        println!("   ❌ {}, {}", cid, t);
    }
    println!(
        "M OS 比较节位次（须居述评前一位或章末）: 命中 {} 处，违规 {} 处",
        os_n,
        os_bad.len()
    );
    for (cid, t, nk) in os_bad.iter().take(10) {
        println!("   ❌ {}", py_sss3(cid, t, nk));
    }

    // ── J 类映射 ────────────────────────────────────────────────────────
    let base = p.parent().unwrap_or(Path::new("."));
    let mut css_all = String::new();
    for f in ["assets/doc.css", "assets/modern.css"] {
        let cp = base.join(f);
        if cp.exists() {
            css_all.push_str(&fs::read_to_string(cp).unwrap_or_default());
            css_all.push('\n');
        }
    }
    let masked = mask_script_style_len(&h, MaskMode::Spaces);
    let mut static_cls: BTreeSet<String> = BTreeSet::new();
    for m in rx(r#"class="([^"]+)""#).captures_iter(&masked) {
        for c in m[1].split_whitespace() {
            static_cls.insert(c.to_string());
        }
    }
    #[allow(clippy::needless_late_init)]
    let j_undef: bool;
    if css_all.trim().is_empty() {
        println!("J 内容层 class ↔ 格式层: INFO 副本模式——同目录无 assets/，本组跳过（不改判定）");
        j_undef = false;
    } else {
        let undef: Vec<String> = static_cls
            .iter()
            .filter(|c| !css_has_class(&css_all, c))
            .cloned()
            .collect();
        println!(
            "J 内容层 class ↔ 格式层: {} 个 class，未定义 {} {}",
            static_cls.len(),
            undef.len(),
            py_list(&undef.iter().take(8).cloned().collect::<Vec<_>>())
        );
        j_undef = !undef.is_empty();
    }

    // ── N/O/P/Q/R ───────────────────────────────────────────────────────
    let n_res = run_n_o_p_q_r(&h, &vols);

    let all_bad = !bad.is_empty()
        || !sp_bad.is_empty()
        || !ok_b
        || !vtitle_bad.is_empty()
        || !ch_bad.is_empty()
        || !dup_ch.is_empty()
        || !sec_bad.is_empty()
        || !bib_bad.is_empty()
        || !ok_f
        || !dupids.is_empty()
        || !miss.is_empty()
        || j_undef
        || !tri_bad.is_empty()
        || !appx_bad.is_empty()
        || !os_bad.is_empty()
        || !n_res.n_bad.is_empty()
        || !n_res.n_e_bad.is_empty()
        || !n_res.n_g_bad.is_empty()
        || !n_res.n_h_bad.is_empty()
        || !n_res.n_i_bad.is_empty()
        || !n_res.o_bad.is_empty()
        || !n_res.p_bad.is_empty()
        || !n_res.q_bad.is_empty()
        || !n_res.q2_bad.is_empty()
        || !n_res.r_bad.is_empty();
    println!("\n总判定: {}", if all_bad { "FAIL" } else { "PASS" });
    Ok(ExitCode::from(if all_bad { 1 } else { 0 }))
}

fn format_tuple4(t: (i64, i64, i64, i64)) -> String {
    format!("({}, {}, {}, {})", t.0, t.1, t.2, t.3)
}

fn py_dict_imbalance(imbal: &[(String, (i64, i64))]) -> String {
    if imbal.is_empty() {
        return "全部平衡".to_string();
    }
    let items: Vec<String> = imbal
        .iter()
        .map(|(k, v)| format!("{}: ({}, {})", py_str(k), v.0, v.1))
        .collect();
    format!("{{{}}}", items.join(", "))
}

fn css_has_class(css: &str, cls: &str) -> bool {
    let re = rx(&format!(r"\.{}", regex::escape(cls)));
    for m in re.find_iter(css) {
        let rest = &css[m.end()..];
        let ok = rest
            .chars()
            .next()
            .map(|c| !(c.is_alphanumeric() || c == '_' || c == '-'))
            .unwrap_or(true);
        if ok {
            return true;
        }
    }
    false
}

struct NRes {
    p_bad: Vec<String>,
    q_bad: Vec<String>,
    q2_bad: Vec<String>,
    r_bad: Vec<String>,
    n_bad: Vec<String>,
    n_e_bad: Vec<String>,
    n_g_bad: Vec<String>,
    n_h_bad: Vec<String>,
    n_i_bad: Vec<String>,
    o_bad: Vec<String>,
}

fn check_vol_tables(nvol: i32) -> Vec<(String, Vec<i32>)> {
    let mut bad = Vec::new();
    for (nm, vns) in [
        (
            "SPINE".to_string(),
            SPINE.iter().map(|x| x.0).collect::<Vec<_>>(),
        ),
        (
            "HORIZ".to_string(),
            HORIZ.iter().map(|x| x.0).collect::<Vec<_>>(),
        ),
        ("BIB".to_string(), BIB_HAS.to_vec()),
    ] {
        let out: Vec<i32> = vns
            .into_iter()
            .filter(|v| *v < 1 || *v > nvol - 1)
            .collect();
        if !out.is_empty() {
            bad.push((nm, out));
        }
    }
    bad
}

fn run_n_o_p_q_r(h: &str, vols: &[(String, String, usize)]) -> NRes {
    let mut n_bad: Vec<String> = Vec::new();
    let mut n_info: Vec<String> = Vec::new();
    let mut o_bad: Vec<String> = Vec::new();
    let mut o_warn: Vec<String> = Vec::new();
    let mut n_e_bad: Vec<String> = Vec::new();
    let mut n_f_warn: Vec<String> = Vec::new();
    let mut n_g_bad: Vec<String> = Vec::new();
    let mut n_h_bad: Vec<String> = Vec::new();
    let mut n_i_bad: Vec<String> = Vec::new();
    let mut vmap: BTreeMap<i32, String> = BTreeMap::new();
    let mut vidx: BTreeMap<i32, usize> = BTreeMap::new();
    for (k, (vid, t, _)) in vols[..vols.len() - 1].iter().enumerate() {
        if let Ok(n_) = vid.split('-').nth(1).unwrap().parse::<i32>() {
            vmap.insert(n_, t.clone());
            vidx.insert(n_, k);
        }
    }
    let seg_of = |vn: i32| -> String {
        let k = vidx[&vn];
        slice(h, vols[k].2, vols[k + 1].2)
    };
    let plain = |vn: i32| -> String {
        let t = &vmap[&vn];
        rx(r"^第[一二三四五六七八九十]+卷\s\s*")
            .replace(t, "")
            .trim()
            .to_string()
    };
    let yr = |t: &str| -> Option<i32> {
        rx(r"（(1[89][0-9][0-9]|20[0-4][0-9])")
            .captures(t)
            .map(|m| m[1].parse::<i32>().unwrap())
    };

    let nvol = vno_max(vols);
    let vt = check_vol_tables(nvol + 1);
    if !vt.is_empty() {
        n_bad.push(format!(
            "卷序索引表越界（卷序变更后须同步 SPINE／HORIZ／BIB_HAS）：{}",
            py_vol_tables(&vt)
        ));
    }
    n_info.push(format!(
        "卷序索引表越界 0 处（SPINE {}／HORIZ {}／BIB {}）",
        SPINE.len(),
        HORIZ.len(),
        BIB_HAS.len()
    ));

    // N-a1
    let mut spine_y: Vec<(i32, i32)> = Vec::new();
    for &(vn, key, _y0) in SPINE {
        let t = plain(vn);
        if !t.contains(key) {
            n_bad.push(format!(
                "N-a1 卷 {} 卷题不含关键词「{}」（判据键错位，须同步维护 SPINE）：{}",
                vn,
                key,
                t.chars().take(26).collect::<String>()
            ));
            continue;
        }
        if let Some(y) = yr(&t) {
            spine_y.push((vn, y));
        } else {
            n_bad.push(format!(
                "N-a1 卷 {} 编年主干卷题缺年代区间：{}",
                vn,
                t.chars().take(26).collect::<String>()
            ));
        }
    }
    let ys: Vec<i32> = spine_y.iter().map(|x| x.1).collect();
    if ys != sorted(&ys) {
        n_bad.push(format!("N-a1 编年主干起点非递增：{}", py_list_ii(&spine_y)));
    }
    n_info.push(format!(
        "N-a1 编年主干 {} 卷，起点递增 ? {}",
        spine_y.len(),
        py_bool(ys == sorted(&ys))
    ));

    // N-a2
    let post: Vec<i32> = (0..vols.len() - 1)
        .filter(|&i| vols[i].1.contains("史学史") || vols[i].1.contains("方法论"))
        .map(|i| i as i32 + 1)
        .collect();
    let summ: Vec<i32> = (0..vols.len() - 1)
        .filter(|&i| vols[i].1.contains("会者定离") || vols[i].1.contains("分离聚合"))
        .map(|i| i as i32 + 1)
        .collect();
    let ok_a2 = !(!post.is_empty()
        && !summ.is_empty()
        && *post.iter().min().unwrap() < *summ.iter().max().unwrap());
    if !ok_a2 {
        n_bad.push(format!(
            "N-a2 后设层（卷 {}）先于综合总结层（卷 {}）",
            py_list_int(&post),
            py_list_int(&summ)
        ));
    }
    n_info.push(format!(
        "N-a2 综合总结 {} ／ 后设 {} ｜ 后设居后 ? {}",
        py_list_int(&summ),
        py_list_int(&post),
        py_bool(ok_a2)
    ));

    // N-a3
    let mut miss_note: Vec<i32> = Vec::new();
    for &(vn, key) in HORIZ {
        let t = plain(vn);
        if !t.contains(key) {
            n_bad.push(format!(
                "N-a3 卷 {} 卷题不含关键词「{}」（判据键错位）：{}",
                vn,
                key,
                t.chars().take(26).collect::<String>()
            ));
        } else if !seg_of(vn).contains("<p class=\"vol-note\">") {
            miss_note.push(vn);
        }
    }
    if !miss_note.is_empty() {
        n_bad.push(format!(
            "N-a3 横向／专题卷缺分工注：{}",
            miss_note
                .iter()
                .map(|x| x.to_string())
                .collect::<Vec<_>>()
                .join(", ")
        ));
    }
    n_info.push(format!(
        "N-a3 横向卷 {} 卷，缺注 {}",
        HORIZ.len(),
        miss_note.len()
    ));

    // N-b1
    let no_ov: Vec<i32> = vidx
        .keys()
        .copied()
        .filter(|vn| !seg_of(*vn).contains("<p class=\"vol-overview\">"))
        .collect();
    if !no_ov.is_empty() {
        n_bad.push(format!(
            "N-b1 缺卷导言 {} 卷：{}",
            no_ov.len(),
            no_ov
                .iter()
                .map(|x| x.to_string())
                .collect::<Vec<_>>()
                .join(", ")
        ));
    }
    n_info.push(format!("N-b1 卷导言缺失 {} 卷", no_ov.len()));

    // N-b2
    let mut bib: BTreeMap<i32, String> = BTreeMap::new();
    for &vn in BIB_HAS.iter() {
        bib.insert(vn, "有".into());
    }
    for &vn in vidx.keys() {
        bib.entry(vn).or_insert_with(|| {
            "E1：编年卷或专题卷，述评以章末「本章书目述评」节承载，或由所属专卷承担".into()
        });
    }
    let mut has_bib: Vec<i32> = Vec::new();
    for &vn in vidx.keys() {
        for c in rx(r#"(?s)<h3 class="chapter"[^>]*>(.*?)</h3>"#).captures_iter(&seg_of(vn)) {
            if c[1].contains("卷末书目述评") {
                has_bib.push(vn);
                break;
            }
        }
    }
    has_bib.sort();
    has_bib.dedup();
    if bib.keys().cloned().collect::<BTreeSet<_>>() != vidx.keys().cloned().collect::<BTreeSet<_>>()
    {
        n_bad.push(format!(
            "N-b2 述评登记表未覆盖全部卷：缺 {}",
            py_list_int(
                &vidx
                    .keys()
                    .filter(|k| !bib.contains_key(k))
                    .copied()
                    .collect::<Vec<i32>>()
            )
        ));
    }
    let bib_yes: Vec<i32> = bib
        .iter()
        .filter(|(_, v)| *v == "有")
        .map(|(k, _)| *k)
        .collect();
    if has_bib != bib_yes {
        n_bad.push(format!(
            "N-b2 述评章实况与登记表不符：实有 {} ／ 登记 {}",
            py_list_int(&has_bib),
            py_list_int(&bib_yes)
        ));
    }
    n_info.push(format!(
        "N-b2 述评登记 {} 卷（实设 {} 卷）",
        bib.len(),
        has_bib.len()
    ));

    // N-b3
    let mut no_year: Vec<(i32, String)> = Vec::new();
    for vn in [8, 9, 12, 16, 25, 34, 39, 43, 47] {
        if !vidx.contains_key(&vn) {
            continue;
        }
        for c in rx(r#"(?s)<h3 class="chapter"[^>]*>(.*?)</h3>"#).captures_iter(&seg_of(vn)) {
            let ct = strip_tags(&c[1]).trim().to_string();
            if ct.contains("述评") {
                continue;
            }
            if vre().is_match(&ct) && yr(&ct).is_none() {
                no_year.push((vn, ct.chars().take(24).collect()));
            }
        }
    }
    if !no_year.is_empty() {
        n_bad.push(format!(
            "N-b3 版本编年章题缺年份 {} 处：{}",
            no_year.len(),
            py_list_is(&no_year)
        ));
    }
    n_info.push(format!("N-b3 编年卷版本章题缺年份 {} 处", no_year.len()));

    // N-b4
    let mut b4_bad: Vec<(i32, String, String)> = Vec::new();
    for vi in vmap.keys() {
        let vt = strip_tags(&plain(*vi));
        let rm = rx(r"（(1[89][0-9][0-9])[–\-—](20[0-4][0-9])").captures(&vt);
        let Some(rm) = rm else { continue };
        let lo: i32 = rm[1].parse().unwrap();
        let hi: i32 = rm[2].parse().unwrap();
        for t in rx(r#"(?s)<h3 class="chapter"[^>]*>(.*?)</h3>"#).captures_iter(&seg_of(*vi)) {
            let ct = strip_tags(&t[1]);
            if let Some(cm) = rx(r"（(1[89][0-9][0-9])[–\-—](20[0-4][0-9])").captures(&ct) {
                let clo: i32 = cm[1].parse().unwrap();
                let chi: i32 = cm[2].parse().unwrap();
                if clo < lo || chi > hi {
                    b4_bad.push((*vi, format!("{}–{}", lo, hi), ct.chars().take(30).collect()));
                }
            }
        }
    }
    if !b4_bad.is_empty() {
        n_bad.push(format!(
            "N-b4 章题年代区间越出卷题时段 {} 处：{}",
            b4_bad.len(),
            py_list_iss(&b4_bad)
        ));
    }
    n_info.push(format!("N-b4 章题越出卷题时段 {} 处", b4_bad.len()));

    // N-b5
    let mut b5: Vec<(i32, String)> = Vec::new();
    for vi in vidx.keys() {
        let clean = rx(r"<(script|style)[^>]*>.*?</>")
            .replace_all(&seg_of(*vi), " ")
            .to_string();
        let clean = rx(r"<script|<style")
            .split(&clean)
            .next()
            .unwrap_or("")
            .to_string();
        for t in rx(r"(?s)<li[^>]*>(.*?)</li>").captures_iter(&clean) {
            let txt = strip_tags(&t[1]);
            if mig_re().is_match(&txt)
                && !MIG_OK
                    .iter()
                    .chain(MIG_OK_EXTRA.iter())
                    .any(|k| txt.contains(k))
            {
                b5.push((*vi, txt.chars().take(40).collect()));
            }
        }
    }
    if !b5.is_empty() {
        n_bad.push(format!(
            "N-b5 目录正文残留迁移留痕 {} 处：{}",
            b5.len(),
            py_list_is(&b5)
        ));
    }
    n_info.push(format!("N-b5 迁移留痕残留 {} 处", b5.len()));

    // N-c
    let lt: Vec<(usize, usize)> = (0..vols.len() - 1)
        .map(|i| {
            (
                i + 1,
                title_len(
                    rx(r"^第[一二三四五六七八九十]+卷\s\s*")
                        .replace_all(&vols[i].1, "")
                        .trim(),
                ),
            )
        })
        .collect();
    let over_t: Vec<(i32, i32)> = lt
        .iter()
        .copied()
        .filter(|(_, x)| *x > 36)
        .map(|(a, b)| (a as i32, b as i32))
        .collect();
    if !over_t.is_empty() {
        n_bad.push(format!(
            "N-c 卷名超 36 字 {} 卷：{}",
            over_t.len(),
            py_list_ii(&over_t)
        ));
    }
    n_info.push(format!(
        "N-c 卷名最长 {} 字（限 36；英语单词算 1 字）",
        lt.iter().map(|x| x.1).max().unwrap_or(0)
    ));

    // N-d
    let body = mask_script_style_len(h, MaskMode::SingleSpace);
    let mut titles_n: Vec<String> = Vec::new();
    for m in rx(r"(?s)<h2>(.*?)</h2>").captures_iter(&body) {
        titles_n.push(m[1].to_string());
    }
    for m in rx(r#"(?s)<h3 class="chapter"[^>]*>(.*?)</h3>"#).captures_iter(&body) {
        titles_n.push(m[1].to_string());
    }
    for m in rx(r"(?s)<li[^>]*>.*?</li>").find_iter(&body) {
        titles_n.push(m.as_str().to_string());
    }
    let mut bad_dash: Vec<String> = Vec::new();
    for t in &titles_n {
        let s = strip_tags(t);
        for m in rx(r"(?:BSD|GNU|UNIX|Linux|OpenBSD|NetBSD|FreeBSD)[–—](?:UNIX|Linux|GNU|BSD)")
            .find_iter(&s)
        {
            let ci = s[..m.start()].chars().count();
            bad_dash.push(
                s.chars()
                    .skip(ci.saturating_sub(8))
                    .take(m.end() - m.start() + 16)
                    .collect(),
            );
        }
    }
    if !bad_dash.is_empty() {
        n_bad.push(format!(
            "N-d 题文复合词用 en dash 旧形 {} 处：{}",
            bad_dash.len(),
            py_list(&bad_dash.iter().take(4).cloned().collect::<Vec<String>>())
        ));
    }
    n_info.push(format!("N-d 题文复合词 en dash 旧形 {} 处", bad_dash.len()));

    // N-e…N-i 与 O
    let mut sec_titles: Vec<(String, Vec<String>)> = Vec::new();
    let n_e_re = rx(r"（(\d{4})[–—]");
    let yr_sec = rx(r"(1[5-9][0-9][0-9]|20[0-4][0-9])");
    let sec_li_re = rx(
        r#"(?s)<li id="vol-\d+-ch-\d+-sec-(\d+)-(\d+)">(.*?)(?:<ul class="subsections">|</li>)"#,
    );
    for &vi in vidx.keys() {
        let seg = seg_of(vi);
        let vt = plain(vi);
        if let Some(_ot) = o_flag(&vt) {
            o_bad.push(format!(
                "O 卷题计数概括式／集合名词：卷{}「{}」（命中「{}」）",
                vi,
                vt.chars().take(40).collect::<String>(),
                _ot
            ));
        }
        let h3_re = rx(r#"(?s)<h3 class="chapter"[^>]*>(.*?)</h3>"#);
        let ul_re = rx(r#"<ul class="sections">"#);
        let mut chapters: Vec<(String, String)> = Vec::new();
        for hm in h3_re.captures_iter(&seg) {
            let u = match ul_re.find_at(&seg, hm.get(0).unwrap().end()) {
                Some(x) => x.start(),
                None => continue,
            };
            let end = match_ul_end(&seg, u);
            chapters.push((
                hm[1].to_string(),
                seg[u + ul_re.as_str().len()..end].to_string(),
            ));
        }
        for (cm, cbody) in &chapters {
            let ct = strip_tags(cm).trim().to_string();
            let cmno = rx(r"^第 (\d+) 章").captures(&ct);
            let (cno, _cm) = match cmno {
                Some(m) => (m[1].parse::<i32>().unwrap(), m),
                None => continue,
            };
            let mut secs: Vec<(String, String)> = Vec::new();
            for li in sec_li_re.captures_iter(cbody) {
                let num = format!("{}.{}", &li[1], &li[2]);
                let body_li = &li[3];
                let mm2 =
                    rx(r#"(?s)<span class="sec-num">([^<]+)</span>\s*(.*)"#).captures(body_li);
                let title_html = mm2.as_ref().map(|m| m[2].to_string()).unwrap_or_default();
                let mut title = de_sentinel(&strip_span_src(&title_html));
                title = strip_tags(&title).trim().to_string();
                title = rx(r"〔[^〕]*〕")
                    .replace_all(&title, "")
                    .to_string()
                    .trim()
                    .to_string();
                secs.push((num.clone(), title.clone()));
                if title.chars().count() >= 12 {
                    if let Some(e) = sec_titles.iter_mut().find(|x| x.0 == title) {
                        e.1.push(format!("卷{}.第{}章", vi, cno));
                    } else {
                        sec_titles.push((title, vec![format!("卷{}.第{}章", vi, cno)]));
                    }
                }
            }
            let _ct_body = rx(r"^第 \d+ 章\s*").replace_all(&ct, "").to_string();
            if let Some(_ot) = o_flag(&_ct_body) {
                o_bad.push(format!(
                    "O 章题计数概括式／集合名词：卷{} 第{}章「{}」（命中「{}」）",
                    vi,
                    cno,
                    _ct_body.chars().take(40).collect::<String>(),
                    _ot
                ));
            }
            for (_num, _title) in &secs {
                if _num.matches('.').count() != 1 {
                    continue;
                }
                if let Some(_ot) = o_flag(_title) {
                    o_warn.push(format!(
                        "O WARN（软·节题）卷{} 第{}章 {}「{}」（命中「{}」）",
                        vi,
                        cno,
                        _num,
                        _title.chars().take(36).collect::<String>(),
                        _ot
                    ));
                }
            }
            for _nm in rx(r#"(?s)<span class="src">(.*?)</span>"#).captures_iter(cbody) {
                let nt = strip_tags(&_nm[1]).trim().to_string();
                if let Some(_ot) = o_flag(&nt) {
                    o_warn.push(format!(
                        "O WARN（软·注文）卷{} 第{}章「{}…」（命中「{}」）",
                        vi,
                        cno,
                        nt.chars().take(32).collect::<String>(),
                        _ot
                    ));
                }
            }
            let yr: Vec<i32> = secs
                .iter()
                .filter_map(|(_, t)| yr_sec.captures(t).map(|m| m[1].parse::<i32>().unwrap()))
                .collect();
            let _vs = vi.to_string();
            let _cs = cno.to_string();
            let exempt = N_E_EXEMPT.contains(&(_vs.as_str(), _cs.as_str()));
            if !exempt && n_e_re.is_match(&ct) && yr.len() >= 4 {
                for k in 1..yr.len() {
                    if yr[k] < yr[k - 1] - 1 {
                        n_e_bad.push(format!(
                            "N-e 年序回落：卷{} 第{}章 第{}个含年份节年序回落（{}→{}）",
                            vi,
                            cno,
                            k + 1,
                            yr[k - 1],
                            yr[k]
                        ));
                    }
                }
            }
            let mut is_cmp = ct.contains("同时期操作系统");
            let is_aes = ct.contains("参照：美学史");
            for (_n, t) in &secs {
                if t.contains("与同时期操作系统的比较") {
                    is_cmp = true;
                }
            }
            for (k, (num, t)) in secs.iter().enumerate() {
                let w = title_len(t);
                if !(is_cmp || is_aes || t.contains("参照：美学史")) {
                    if w > 60 {
                        n_f_warn.push(format!(
                            "N-f WARN（软限·逾 60）卷{} 第{}章 {}（{} 字）",
                            vi, cno, num, w
                        ));
                    } else if w > 50 {
                        n_f_warn.push(format!(
                            "N-f WARN（软限·逾 50）卷{} 第{}章 {}（{} 字）",
                            vi, cno, num, w
                        ));
                    }
                }
                if t == "本章书目述评" && k != secs.len() - 1 {
                    n_g_bad.push(format!(
                        "N-g 述评非末位：卷{} 第{}章 {} 非末位（第 {}/{} 位）",
                        vi,
                        cno,
                        num,
                        k + 1,
                        secs.len()
                    ));
                }
            }
            if secs.len() < 4 || secs.len() > 14 {
                if rx(r"述评|方法|史料|总评|登记|总目").is_match(&ct) {
                    continue;
                }
                if secs.len() > 18 {
                    n_h_bad.push(format!(
                        "N-h 节数超载：卷{} 第{}章 {} 节（FAIL）",
                        vi,
                        cno,
                        secs.len()
                    ));
                } else {
                    n_info.push(format!(
                        "N-h WARN 卷{} 第{}章 {} 节（WARN）",
                        vi,
                        cno,
                        secs.len()
                    ));
                }
            }
        }
    }
    let mut sec_sorted: Vec<(String, Vec<String>)> = sec_titles.into_iter().collect();
    sec_sorted.sort_by_key(|x| std::cmp::Reverse(x.1.len()));
    for (title, locs) in sec_sorted {
        if locs.len() < 2 {
            continue;
        }
        let chapters_hit: BTreeSet<&str> = locs.iter().map(|s| s.as_str()).collect();
        if DUP_OK.iter().any(|p| title.contains(p)) {
            continue;
        }
        if chapters_hit.len() >= 3 || (chapters_hit.len() >= 2 && locs.len() >= 3) {
            n_i_bad.push(format!(
                "N-i 同题节未登记 {} 处：{} ← {}",
                locs.len(),
                title.chars().take(40).collect::<String>(),
                locs[..locs.len().min(6)].join("、")
            ));
        } else if locs.len() == 2 && chapters_hit.len() == 2 {
            n_info.push(format!(
                "N-i 跨章同题（登记建议）：{} ← {}",
                title.chars().take(36).collect::<String>(),
                locs.join("、")
            ));
        }
    }
    for _x in &o_warn {
        println!("   ⚠ {}", _x);
    }
    for _x in &o_bad {
        println!("   ❌ {}", _x);
    }
    for _x in &n_f_warn {
        println!("   ⚠ {}", _x);
    }
    for _x in n_e_bad
        .iter()
        .chain(n_g_bad.iter())
        .chain(n_h_bad.iter().take(6))
        .chain(n_i_bad.iter().take(6))
    {
        println!("   ❌ {}", _x);
    }
    n_info.push(format!(
        "O 标题计数概括式／集合名词：卷／章题命中 {}（FAIL）｜节题与注文软示 {}（WARN）",
        o_bad.len(),
        o_warn.len()
    ));
    n_info.push(format!(
        "N-e 年序回落 {}｜N-f 软限提示 {}（不判 FAIL）｜N-g 述评非末位 {}｜N-h 离群 {}｜N-i 未登记同题 {}",
        n_e_bad.len(),
        n_f_warn.len(),
        n_g_bad.len(),
        n_h_bad.len(),
        n_i_bad.len()
    ));
    for _x in &n_info {
        println!("{}", _x);
    }
    let all_sub: Vec<&String> = n_bad
        .iter()
        .chain(n_e_bad.iter())
        .chain(n_g_bad.iter())
        .chain(n_h_bad.iter())
        .chain(n_i_bad.iter())
        .collect();
    for _x in all_sub.iter().take(14) {
        println!("   ❌ {}", _x);
    }

    // P
    let mut p_bad: Vec<String> = Vec::new();
    for (i, _l) in h.split('\n').enumerate() {
        let o = _l.matches('〔').count();
        let c = _l.matches('〕').count();
        if o != c {
            p_bad.push(format!(
                "P 注文括注不配对 第 {} 行（〔{}／〕{}）—— {}",
                i + 1,
                o,
                c,
                _l.trim().chars().take(80).collect::<String>()
            ));
        }
    }
    println!(
        "P 注文括注配对: {}",
        if p_bad.is_empty() {
            format!("PASS（〔＝〕＝{}）", h.matches("〔").count())
        } else {
            format!("FAIL {} 行", p_bad.len())
        }
    );
    for _x in p_bad.iter().take(10) {
        println!("   ❌ {}", _x);
    }

    // Q
    let mut vis = mask_script_style_len(h, MaskMode::Newlines);
    vis = mask_comments(&vis);
    let mut q_bad: Vec<String> = Vec::new();
    let mut q2_bad: Vec<String> = Vec::new();
    for (i, _l) in vis.split('\n').enumerate() {
        if _l.contains("**")
            || _l.contains("@@")
            || _l.contains('\u{27E6}')
            || _l.contains('\u{27E7}')
        {
            let _tag = if _l.contains("**") {
                "加粗 **"
            } else if _l.contains("@@") {
                "定界符 @@"
            } else {
                "语言标记 ⟦⟧"
            };
            q_bad.push(format!(
                "Q 可见标记泄漏（{}）第 {} 行 —— {}",
                _tag,
                i + 1,
                _l.trim().chars().take(80).collect::<String>()
            ));
        }
        if _l.contains("谱系") {
            q2_bad.push(format!(
                "Q2 谱系残留第 {} 行 —— {}",
                i + 1,
                _l.trim().chars().take(80).collect::<String>()
            ));
        }
    }
    println!(
        "Q 正文可见标记泄漏: {}",
        if q_bad.is_empty() {
            "PASS（**＝0／@@＝0／⟦⟧＝0）".to_string()
        } else {
            format!("FAIL {} 行", q_bad.len())
        }
    );
    for _x in q_bad.iter().take(10) {
        println!("   ❌ {}", _x);
    }
    println!(
        "Q2 『谱系』禁用: {}",
        if q2_bad.is_empty() {
            "PASS（谱系＝0）".to_string()
        } else {
            format!("FAIL {} 行", q2_bad.len())
        }
    );
    for _x in q2_bad.iter().take(10) {
        println!("   ❌ {}", _x);
    }

    // R
    let mut r_bad: Vec<String> = Vec::new();
    let sec_re = rx(r#"(?s)<section class="doc-block" id="vol-(\d+)""#);
    let mut ms: Vec<usize> = sec_re.find_iter(h).map(|m| m.start()).collect();
    ms.push(h.len());
    for w in ms.windows(2) {
        // w 来自 sec_re.find_iter 的字节偏移，必须按字节切（2026-12-21 审计 A1）。
        let blk = slice_bytes(h, w[0], w[1]);
        let v = match sec_re.captures(blk) {
            Some(m) => m[1].parse::<i32>().unwrap(),
            None => continue,
        };
        if R_VOLS.contains(&v) && !blk.contains("〔主体声明〕") {
            r_bad.push(format!("R 卷头缺〔主体声明〕：卷 {}", v));
        }
    }
    println!(
        "R 卷头主体声明: {}",
        if r_bad.is_empty() {
            format!("PASS（{} 卷齐备）", R_VOLS.len())
        } else {
            format!("FAIL {} 卷", r_bad.len())
        }
    );
    for _x in r_bad.iter().take(10) {
        println!("   ❌ {}", _x);
    }

    NRes {
        p_bad,
        q_bad,
        q2_bad,
        r_bad,
        n_bad,
        n_e_bad,
        n_g_bad,
        n_h_bad,
        n_i_bad,
        o_bad,
    }
}

fn sorted(v: &[i32]) -> Vec<i32> {
    let mut x = v.to_vec();
    x.sort();
    x
}

fn py_vol_tables(vt: &[(String, Vec<i32>)]) -> String {
    format!(
        "[{}]",
        vt.iter()
            .map(|(nm, out)| format!("({}, {})", py_str(nm), py_list_int(out)))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

fn vno_max(vols: &[(String, String, usize)]) -> i32 {
    vols[..vols.len() - 1]
        .iter()
        .filter_map(|v| v.0.split('-').nth(1).and_then(|x| x.parse::<i32>().ok()))
        .max()
        .unwrap_or(0)
}

#[cfg(test)]
mod tests {
    use super::{slice, slice_bytes};

    /// 卷段偏移是字符数（vols END 哨兵为 chars().count()），字符切片语义不得改。
    #[test]
    fn slice_is_char_based_for_volume_offsets() {
        let s = "中a文b";
        assert_eq!(slice(s, 0, 2), "中a");
        assert_eq!(slice(s, 2, 4), "文b");
    }

    /// A1 回归：R 判据的偏移来自正则 match（字节），CJK 文本下不得按字符错位。
    #[test]
    fn slice_bytes_takes_regex_byte_offsets_on_cjk() {
        let s = "中a文b";
        assert_eq!(slice_bytes(s, 0, 3), "中");
        assert_eq!(slice_bytes(s, 3, 4), "a");
        assert_eq!(slice_bytes(s, 4, 7), "文");
        assert_eq!(slice_bytes(s, 7, 8), "b");
    }

    #[test]
    fn slice_bytes_clamps_and_handles_empty_ranges() {
        assert_eq!(slice_bytes("abc", 2, 2), "");
        assert_eq!(slice_bytes("abc", 3, 99), "");
        assert_eq!(slice_bytes("abc", 1, 99), "bc");
        // 非字符边界起点被推到下一合法边界，不 panic。
        assert_eq!(slice_bytes("中a", 1, 4), "a");
    }
}
