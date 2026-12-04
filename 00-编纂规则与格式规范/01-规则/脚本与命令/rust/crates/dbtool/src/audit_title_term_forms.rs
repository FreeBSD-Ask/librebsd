//! `dbtool audit-title-term-forms` —— 第四十一件：题名术语形态门禁
//! （替代 `audit_title_term_forms.py`；只读）。
//!
//! 判据：扫描 `05-卷册大纲/映射/title-design/V*.tsv` 的题名（col5）＋论题（col6）两列：
//!   * R29（G-03）专名官方形白名单：斜杠官方名之全角变体（/ → ／）出现即机拦；
//!   * R35（G-10）人物名双层：教科书级人物拉丁姓氏机拦；疑似自译形与“拉丁串＋冒号”披露不拦；
//!   * R36（G-11）版次称名分流：Research Unix 版次阿拉伯序数、`-RELEASE` 拼写非全大写机拦，
//!     其余版次形态披露不拦。
//!
//! 退出码：0 一致／1 不一致／2 依赖缺失（台账目录为空）。
//! 用法：默认扫描／`--selftest`（判据非空＋夹具命中）。其余参数按 Python 原样忽略。

use anyhow::Result;
use regex::Regex;
use std::collections::BTreeSet;
use std::fs;
use std::path::Path;
use std::process::ExitCode;
use std::sync::OnceLock;

/// 复刻 Python `print` 的平台行尾（本源脚本未 `reconfigure(newline="\n")`）。
const NL: &str = if cfg!(windows) { "\r\n" } else { "\n" };

// —— R29：官方名白名单（半角为唯一合法形态）——
const OFFICIAL: [&str; 49] = [
    // 附表一·斜杠官方名 15 项（全角变体机拦面）
    "CP/M",
    "Net/1",
    "Net/2",
    "System/360",
    "VAX-11/750",
    "TCP/IP",
    "BSD/386",
    "BSD/OS",
    "GNU/Linux",
    "Power 6/32",
    "MI/MD",
    "AIEE/IRE",
    "Darwin/XNU",
    "BSD/Mach",
    "V6/PWB",
    // 表外斜杠保留 2 项
    "GNU/kFreeBSD",
    "macOS/Darwin",
    // 附表一·无斜杠官方名 28 项
    "IBM",
    "DEC",
    "Apple",
    "Sun",
    "System V",
    "System III",
    "Pascal",
    "Bourne shell",
    "OSF",
    "USL",
    "SVR4",
    "Motif",
    "Open Look",
    "UnixWare",
    "SunOS",
    "Solaris",
    "AIX",
    "HP-UX",
    "IRIX",
    "Ultrix",
    "Xenix",
    "SCO UNIX",
    "COSE",
    "UFS",
    "ZFS",
    "HAMMER",
    "LWKT",
    "NUMA",
    // §4.4 三官方形示例 4 项
    "4.1BSD",
    "2BSD",
    "SunOS 4.0",
    "FreeBSD 1.0",
];

// —— R35：§4.4 二 人物名双层 ——
const TEXTBOOK_LATIN: [(&str, &str); 12] = [
    ("Thompson", "汤普森"),
    ("Ritchie", "里奇"),
    ("Kernighan", "克尼汉"),
    ("McIlroy", "麦基尔罗伊"),
    ("Corbato", "科尔巴托"),
    ("Corbató", "科尔巴托"),
    ("Raymond", "雷蒙德"),
    ("McKusick", "麦库西克"),
    ("Torvalds", "托瓦兹"),
    ("Joy", "乔伊"),
    ("Cutler", "卡特勒"),
    ("Roberts", "罗伯茨"),
];

// §4.4 二“无术语表译名者保留拉丁（禁自译）”名单人物之疑似中文自译形：一律披露不拦。
const NOLATIN_ZH: [(&str, &str); 11] = [
    ("杜恩·亚当斯", "Duane Adams"),
    ("亚当斯", "Duane Adams"),
    ("卡尔·史密斯", "Carl Smith"),
    ("史密斯", "Carl Smith"),
    ("格威茨", "Gurwitz"),
    ("布拉德纳", "Bradner"),
    ("诺尔达", "Noorda"),
    ("乔利茨", "Jolitz"),
    ("卡雷尔斯", "Karels"),
    ("吉布斯", "Gibbs"),
    ("狄龙", "Matt Dillon"),
];

const COLON_EXTRA: &[&str] = &[
    "freebsd",
    "openbsd",
    "netbsd",
    "dragonfly",
    "pcbsd",
    "midnightbsd",
    "xv6",
    "posix",
    "rfc",
    "iso",
    "ansi",
    "ieee",
    "acm",
    "usenix",
    "osi",
    "ietf",
    "fsf",
    "arpanet",
    "milnet",
    "csnet",
    "bitnet",
    "uucp",
    "usenet",
    "tcp",
    "udp",
    "ftp",
    "http",
    "nfs",
    "ntp",
    "dns",
    "smtp",
    "att",
    "intel",
    "amd",
    "microsoft",
    "csrg",
    "btl",
    "sitecom",
    "unisig",
    "arxiv",
    "nginx",
    "apache",
    "ddb",
    "gdb",
    "awk",
    "csh",
    "ksh",
    "tcsh",
    "bash",
    "sed",
    "make",
    "yacc",
    "lex",
    "troff",
    "nroff",
    "ditroff",
    "diff",
    "patch",
    "tar",
    "cpio",
    "dump",
    "restore",
    "fsck",
    "cvs",
    "rcs",
    "sccs",
    "inetd",
    "sendmail",
    "sunhme",
    "fixes",
    "student",
    "patches",
    "group",
    "errata",
    "release",
    "stable",
    "current",
    "releng",
    "ports",
    "packages",
    "man",
    "cam",
    "isa",
    "pci",
    "scsi",
    "eisa",
    "vga",
    "edition",
    "version",
    "first",
    "second",
    "third",
    "fourth",
    "fifth",
    "sixth",
    "seventh",
    "eighth",
    "ninth",
    "tenth",
];

fn colon_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"([A-Za-z]{3,})\s*[：:]").expect("COLON"))
}

fn arabic_ed_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"第\s*\d+\s*版").expect("ARABIC_ED"))
}

fn ru_ctx_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?i)research\s+unix").expect("RU_CTX"))
}

fn rel_any_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"\d+(?:\.\d+)*-[Rr][Ee][Ll][Ee][Aa][Ss][Ee]\b").expect("REL_ANY"))
}

fn rel_bare_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?i)FreeBSD\s+\d+(?:\.\d+)+").expect("REL_BARE"))
}

fn latin_ord_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(
            r"(?i)(?:First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|\d+(?:st|nd|rd|th))\s+(?:Edition|Version)\b",
        )
        .expect("LATIN_ORD")
    })
}

fn dq_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"“[^”]*”").expect("DQ"))
}

fn sq_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"‘[^’]*’").expect("SQ"))
}

fn fullname_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\s$").expect("FULLNAME"))
}

fn split_token_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"[^A-Za-z]+").expect("SPLIT"))
}

struct Hit {
    kind: &'static str,
    judge: &'static str,
    note: String,
}

/// 斜杠官方名 → 全角变体（保序）。
fn build_variants() -> Vec<(&'static str, String)> {
    OFFICIAL
        .iter()
        .filter(|n| n.contains('/'))
        .map(|n| (*n, n.replace('/', "／")))
        .collect()
}

fn colon_exclude() -> &'static BTreeSet<String> {
    static SET: OnceLock<BTreeSet<String>> = OnceLock::new();
    SET.get_or_init(|| {
        let mut s: BTreeSet<String> = COLON_EXTRA.iter().map(|x| (*x).to_string()).collect();
        for n in OFFICIAL {
            for t in split_token_re().split(n) {
                if t.chars().count() >= 3 {
                    s.insert(t.to_lowercase());
                }
            }
        }
        s
    })
}

fn is_textbook_latin(tok: &str) -> bool {
    TEXTBOOK_LATIN.iter().any(|(n, _)| *n == tok)
}

fn quote_spans(text: &str) -> Vec<(usize, usize)> {
    let mut spans: Vec<(usize, usize)> = dq_re()
        .find_iter(text)
        .map(|m| (m.start(), m.end()))
        .collect();
    spans.extend(sq_re().find_iter(text).map(|m| (m.start(), m.end())));
    spans
}

fn strip_quotes(text: &str) -> String {
    let a = dq_re().replace_all(text, "");
    sq_re().replace_all(&a, "").into_owned()
}

fn in_quote(spans: &[(usize, usize)], pos: usize) -> bool {
    spans.iter().any(|&(s, e)| s <= pos && pos < e)
}

fn ascii_alpha(c: char) -> bool {
    c.is_ascii_alphabetic()
}

/// Python `(?<![A-Za-z])name(?![A-Za-z])` 的 search：返回首个合法匹配的字节起点。
fn find_bounded(text: &str, name: &str) -> Option<usize> {
    let mut start = 0usize;
    while start <= text.len() {
        let rel = text[start..].find(name)?;
        let pos = start + rel;
        let before_ok = text[..pos]
            .chars()
            .next_back()
            .map(|c| !ascii_alpha(c))
            .unwrap_or(true);
        let end = pos + name.len();
        let after_ok = text[end..]
            .chars()
            .next()
            .map(|c| !ascii_alpha(c))
            .unwrap_or(true);
        if before_ok && after_ok {
            return Some(pos);
        }
        let step = text[pos..]
            .chars()
            .next()
            .map(|c| c.len_utf8())
            .unwrap_or(1);
        start = pos + step;
    }
    None
}

/// Python `RE_REL_BARE.search` 的负向前瞻 `(?!\s*-RELEASE)` 等价实现。
fn rel_bare_search(text: &str) -> bool {
    for m in rel_bare_re().find_iter(text) {
        let rest = &text[m.end()..];
        let t = rest.trim_start();
        let pat = b"-RELEASE";
        let is_release =
            t.len() >= pat.len() && t.as_bytes()[..pat.len()].eq_ignore_ascii_case(pat);
        if !is_release {
            return true;
        }
    }
    false
}

fn join_sorted_set(items: impl IntoIterator<Item = String>) -> String {
    let set: BTreeSet<String> = items.into_iter().collect();
    set.into_iter().collect::<Vec<_>>().join("、")
}

fn check_cell(text: &str, variants: &[(&'static str, String)]) -> Vec<Hit> {
    let mut hits = Vec::new();
    let spans = quote_spans(text);

    // R29：官方名全角变体（不剔引号）
    for (name, var) in variants {
        if text.contains(var.as_str()) {
            hits.push(Hit {
                kind: "block",
                judge: "R29",
                note: format!("官方名全角变体，应作半角官方形{name}"),
            });
        }
    }

    // R35 机拦：教科书级人物拉丁姓氏（每中译一面一格一行）
    let mut seen_zh: BTreeSet<&str> = BTreeSet::new();
    for (name, zh) in TEXTBOOK_LATIN {
        let Some(pos) = find_bounded(text, name) else {
            continue;
        };
        if !seen_zh.insert(zh) {
            continue;
        }
        let mut note = format!("教科书级人物拉丁形，§4.4 二应作既定中译{zh}");
        if in_quote(&spans, pos) {
            note.push_str("；命中位于弯引号引文内，逐字保真红线适用，人工判改法");
        }
        let prefix = &text[..pos];
        if !prefix.trim().is_empty() && fullname_re().is_match(prefix) {
            note.push_str("；全名形（姓氏应作中译，名段改法人工判）");
        }
        hits.push(Hit {
            kind: "block",
            judge: "R35",
            note,
        });
    }

    // R35 披露一：无译名名单人物疑似自译形
    let mut seen_en: BTreeSet<&str> = BTreeSet::new();
    for (zh, en) in NOLATIN_ZH {
        if text.contains(zh) && seen_en.insert(en) {
            hits.push(Hit {
                kind: "disc",
                judge: "R35披露",
                note: format!(
                    "披露：疑似 §4.4 二无译名保留拉丁名单人物（{en}）之自译形{zh}，译名以术语表核，人工判"
                ),
            });
        }
    }

    // R35 披露二：“拉丁串＋冒号”待判形（剔引号后）
    let stripped = strip_quotes(text);
    let mut seen_tok: BTreeSet<String> = BTreeSet::new();
    for m in colon_re().captures_iter(&stripped) {
        let tok = m.get(1).unwrap().as_str();
        if !tok
            .chars()
            .next()
            .map(|c| c.is_ascii_uppercase())
            .unwrap_or(false)
        {
            continue;
        }
        if colon_exclude().contains(&tok.to_lowercase())
            || is_textbook_latin(tok)
            || seen_tok.contains(tok)
        {
            continue;
        }
        seen_tok.insert(tok.to_string());
        hits.push(Hit {
            kind: "disc",
            judge: "R35披露",
            note: format!("披露：拉丁串{tok}后接冒号待判形（疑似人名双层或未收录专名），人工判"),
        });
    }

    // R36 机拦一：Research Unix 版次之阿拉伯序数
    let ar_hits: Vec<String> = arabic_ed_re()
        .find_iter(text)
        .map(|m| m.as_str().to_string())
        .collect();
    if !ar_hits.is_empty() && ru_ctx_re().is_match(text) {
        hits.push(Hit {
            kind: "block",
            judge: "R36",
            note: format!(
                "Research Unix 版次应作汉字序数（§4.4 三），阿拉伯序数版次检出 {}",
                join_sorted_set(ar_hits.clone())
            ),
        });
    }

    // R36 机拦二：-RELEASE 拼写非全大写
    let bad_rel: Vec<String> = rel_any_re()
        .find_iter(&stripped)
        .map(|m| m.as_str().to_string())
        .filter(|s| !s.ends_with("RELEASE"))
        .collect();
    if !bad_rel.is_empty() {
        hits.push(Hit {
            kind: "block",
            judge: "R36",
            note: format!(
                "-RELEASE 应全大写官方形（§4.4 三产品版本号官方形），拼写检出 {}",
                join_sorted_set(bad_rel)
            ),
        });
    }

    // R36 披露一：阿拉伯序数版次（无 Research Unix 上下文者全量披露）
    if !ar_hits.is_empty() && !ru_ctx_re().is_match(text) {
        hits.push(Hit {
            kind: "disc",
            judge: "R36披露",
            note: format!(
                "披露：阿拉伯序数版次形检出 {}，分流待人工判（Research Unix 版次应作汉字序数；规范／书籍版次不属此判）",
                join_sorted_set(ar_hits)
            ),
        });
    }

    // R36 披露二：-RELEASE 与裸版本号两态并存
    if rel_any_re().is_match(&stripped) && rel_bare_search(&stripped) {
        hits.push(Hit {
            kind: "disc",
            judge: "R36披露",
            note: "披露：同面 -RELEASE 与裸版本号两态并存，分流待人工判".to_string(),
        });
    }

    // R36 披露三：拉丁序数版次形（剔引号后）
    if latin_ord_re().is_match(&stripped) {
        hits.push(Hit {
            kind: "disc",
            judge: "R36披露",
            note: "披露：拉丁序数版次形（如 First Edition／2nd Edition）待人工判；逐字引文已剔，元语言题不触及"
                .to_string(),
        });
    }

    hits
}

struct Row {
    hit_id: String,
    col_kind: &'static str,
    kind: &'static str,
    judge: &'static str,
    note: String,
}

fn split_lines(text: &str) -> Vec<&str> {
    // Python `str.splitlines()` 在 LF／CRLF 实况下等价：按 \n 切、去尾部 \r。
    text.split('\n')
        .map(|ln| ln.strip_suffix('\r').unwrap_or(ln))
        .collect()
}

fn scan(root: &Path) -> std::io::Result<Vec<Row>> {
    let td = root.join("05-卷册大纲").join("映射").join("title-design");
    let variants = build_variants();
    let mut files: Vec<String> = Vec::new();
    if let Ok(rd) = fs::read_dir(&td) {
        for e in rd.flatten() {
            let name = e.file_name().to_string_lossy().into_owned();
            if name.starts_with('V') && name.ends_with(".tsv") && e.path().is_file() {
                files.push(name);
            }
        }
    }
    files.sort();
    let mut rows = Vec::new();
    for fn_name in &files {
        let text = fs::read_to_string(td.join(fn_name))?;
        for ln in split_lines(&text) {
            let f: Vec<&str> = ln.split('\t').collect();
            if f.len() < 6 || f[0] == "subsection_id" {
                continue;
            }
            for (col, colname) in [(4usize, "题名"), (5usize, "论题")] {
                let cell = f[col];
                if cell.trim().is_empty() {
                    continue;
                }
                for h in check_cell(cell, &variants) {
                    rows.push(Row {
                        hit_id: f[0].to_string(),
                        col_kind: colname,
                        kind: h.kind,
                        judge: h.judge,
                        note: h.note,
                    });
                }
            }
        }
    }
    Ok(rows)
}

fn selftest() -> u8 {
    let v = build_variants();
    let mut ok = true;
    ok &= OFFICIAL.len() == 49;
    ok &= v.len() == 17;
    ok &= v.iter().any(|(n, var)| *n == "CP/M" && var == "CP／M");
    for noslash in ["IBM", "UFS", "System V", "SCO UNIX", "4.1BSD", "SunOS"] {
        ok &= !v.iter().any(|(n, _)| *n == noslash);
    }
    ok &= check_cell("CP／M 的微机路径", &v)
        .iter()
        .any(|h| h.judge == "R29");
    ok &= check_cell("McKusick 兼具创始参与者与史书作者双重身份", &v)
        .iter()
        .any(|h| h.kind == "block");
    ok &= check_cell("Raymond 文本在 1998 年 2 月改词", &v)
        .iter()
        .any(|h| h.kind == "block");
    ok &= check_cell("McKusick：麦库西克双层样例", &v)
        .iter()
        .any(|h| h.kind == "block");
    for legal in [
        "博斯蒂克与 Bradner 的通信",
        "Matt Dillon 与 Karels 的口述",
        "汤普森与里奇的第六版风格",
        "Salus 文与 Gurwitz 章",
        "Justin Gibbs 主导 CAM 的架构与实现",
    ] {
        ok &= !check_cell(legal, &v).iter().any(|h| h.kind == "block");
    }
    let d = check_cell("乔利茨撤回认可后的分道", &v);
    ok &= !d.iter().any(|h| h.kind == "block") && d.iter().any(|h| h.judge == "R35披露");
    ok &= check_cell("Sitecom：公司的渠道题样例", &v).is_empty();
    ok &= check_cell("ddb：调试器的回归样例", &v).is_empty();
    ok &= check_cell("活动页逐项列 developer expenses for: 活动名与日期", &v).is_empty();
    ok &= check_cell("arXiv:1910.05798 与 arXiv:1907.x 在案", &v).is_empty();
    ok &= check_cell("Research Unix 第6版的套件面世", &v)
        .iter()
        .any(|h| h.kind == "block");
    ok &= check_cell("FreeBSD 5.3-Release 光盘面世", &v)
        .iter()
        .any(|h| h.kind == "block");
    for legal in [
        "第六版手册的修订记",
        "FreeBSD 9.0-RELEASE 与 nginx 同装",
        "4.1BSD 磁带交付",
        "Edition 与 Version 的用法",
        "SunOS 4.0 的发行",
    ] {
        ok &= !check_cell(legal, &v).iter().any(|h| h.kind == "block");
    }
    let d = check_cell("简化网络时间协议第 4 版与第 3 版两套规范", &v);
    ok &= !d.iter().any(|h| h.kind == "block") && d.iter().any(|h| h.judge == "R36披露");
    let d = check_cell("FreeBSD 9.0-RELEASE 与 FreeBSD 9.1 并行维护", &v);
    ok &= !d.iter().any(|h| h.kind == "block") && d.iter().any(|h| h.judge == "R36披露");
    ok &= check_cell("检出为 First Edition Unix 修复", &v)
        .iter()
        .any(|h| h.judge == "R36披露");
    ok &= check_cell(
        "零售书目侧逐字“Absolute FreeBSD, 2nd Edition… November 2007”",
        &v,
    )
    .is_empty();
    ok &= check_cell("逐字“FreeBSD 5.3-Release notes”在案", &v).is_empty();

    if ok {
        print!(
            "[selftest] 夹具命中 ✓ 白名单 49 项非空 ✓ R35/R36 新判据夹具（违例必中、合法不误报）✓{NL}"
        );
        0
    } else {
        eprint!("[selftest] FAIL 夹具校验未通过{NL}");
        1
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    if args.iter().any(|a| a == "--selftest") {
        return Ok(ExitCode::from(selftest()));
    }
    let rows = match scan(root) {
        Ok(r) => r,
        Err(e) => {
            print!("[EXIT2] 依赖缺失：{e}{NL}");
            return Ok(ExitCode::from(2));
        }
    };
    let td = root.join("05-卷册大纲").join("映射").join("title-design");
    let has_files = fs::read_dir(&td)
        .map(|rd| {
            rd.flatten().any(|e| {
                let n = e.file_name().to_string_lossy().into_owned();
                n.starts_with('V') && n.ends_with(".tsv") && e.path().is_file()
            })
        })
        .unwrap_or(false);
    if !has_files {
        print!("[EXIT2] 依赖缺失：判据非空纪律：台账目录为空{NL}");
        return Ok(ExitCode::from(2));
    }

    let blocks: Vec<&Row> = rows.iter().filter(|r| r.kind == "block").collect();
    let discs: Vec<&Row> = rows.iter().filter(|r| r.kind == "disc").collect();
    if !blocks.is_empty() {
        let mut by_judge: std::collections::BTreeMap<&str, usize> =
            std::collections::BTreeMap::new();
        for r in &blocks {
            *by_judge.entry(r.judge).or_insert(0) += 1;
        }
        let stat = by_judge
            .iter()
            .map(|(k, v)| format!("{k} {v} 处"))
            .collect::<Vec<_>>()
            .join("＋");
        print!(
            "[FAIL] 题名术语形态违例 {} 处（{stat}）：{NL}",
            blocks.len()
        );
        for r in blocks.iter().take(10) {
            print!("  {} {} {} {}{NL}", r.hit_id, r.col_kind, r.judge, r.note);
        }
    } else {
        print!(
            "[PASS] 官方名形态一致＋R35/R36 新判据零机拦（白名单 {} 项，全库题名＋论题扫描）{NL}",
            OFFICIAL.len()
        );
    }
    if !discs.is_empty() {
        print!("[披露] 拿不准形态 {} 处（不拦，人工判）：{NL}", discs.len());
        for r in &discs {
            print!("  {} {} {} {}{NL}", r.hit_id, r.col_kind, r.judge, r.note);
        }
    }
    Ok(ExitCode::from(if blocks.is_empty() { 0 } else { 1 }))
}
