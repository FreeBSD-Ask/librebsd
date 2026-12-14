//! 第三十九件：小节标题一致性与证据完整性门禁（替代 audit_title_consistency.py）。
//!
//! 对象：`映射/title-design/V{NN}.tsv`、`映射/title-evidence/V{NN}.tsv`、
//! `title-design/approvals.tsv`、`approved/V{NN}.title.ok`、`exceptions/V{NN}.tsv`。
//! 判据 A（结构）—J（节题层）共 48 项；零态（无 V*.tsv）标 N/A 并 PASS；
//! 表头／列数违约 exit 2。`--json` 输出逐题命中三级粒度，`--json-out` 落盘同 JSON。

use anyhow::Result;
use regex::Regex;
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

const DESIGN_HDR: [&str; 10] = [
    "subsection_id",
    "vol",
    "chapter",
    "section",
    "title",
    "thesis",
    "order",
    "source_count",
    "sources",
    "status",
];
/// FR-030（008 T121 按卷惰性置空）：设计台账允许的尾部扩展列（对齐已退役 Python 版 DESIGN_HDR_EXT）。
const DESIGN_HDR_EXT: [&str; 2] = ["status_pre008", "title_version"];
const EVID_HDR: [&str; 8] = [
    "subsection_id",
    "query",
    "url",
    "source_type",
    "tier",
    "accessed",
    "quote",
    "conflict",
];
const APPR_HDR: [&str; 7] = [
    "kind",
    "vol",
    "title_count",
    "ledger_sha256",
    "approved_by",
    "approved_at",
    "note",
];
const EXC_HDR: [&str; 5] = ["subsection_id", "kind", "reason", "proposal", "status"];
const EXC_HDR_EXT: [&str; 2] = ["registered_date", "date_src"];

const STATUS_OK: [&str; 3] = ["draft", "final", "approved"];
const SRC_OK: [&str; 4] = ["史料", "联网", "目录", "规则"];
const TIER_OK: [&str; 3] = ["A", "B", "C"];
const CONFLICT_OK: [&str; 2] = ["none", "noted"];
const EXC_KIND: [&str; 6] = [
    "single_source",
    "cannot_name",
    "propose_section",
    "propose_chapter",
    "propose_volume",
    "corpus_gap",
];
const EXC_STATUS: [&str; 3] = ["open", "accepted", "rejected"];

const REL: &str = "05-卷册大纲/映射";
const DESIGN_REL: &str = "05-卷册大纲/映射/title-design";

const VERB_HEAD: [&str; 9] = [
    "讨论", "分析", "介绍", "说明", "论述", "研究", "探讨", "浅析", "初探",
];
const TRANSCRIBE: [&str; 15] = [
    "宣布", "指出", "表示", "认为", "建议", "询问", "承认", "强调", "透露", "提议", "反驳", "呼吁",
    "质疑", "回复", "答复",
];
const WORKER_JARGON: [&str; 6] = [
    "未判定",
    "待定",
    "杂项",
    "空模板件",
    "属英文原件",
    "属引文原件",
];
const BANNED_TITLE: [&str; 3] = ["谱系", "一刻哲学", "构造哲学"];
const BANNED_HIERARCHY: [&str; 8] = [
    "黄金时代",
    "飞跃",
    "正统",
    "主流",
    "支流",
    "成功",
    "失败",
    "成败",
];
const BANNED_INEVITABLE: [&str; 11] = [
    "历史必然",
    "必然趋势",
    "必然胜利",
    "必然失败",
    "必然成功",
    "必然产生",
    "必然结果",
    "必然结局",
    "必然取代",
    "必然规律",
    "必然命运",
];
const BANNED_LABOR: [&str; 3] = ["劳动", "雇佣", "资本"];
const TECH_FAIL_OP: [&str; 22] = [
    "构建", "装载", "校验", "编译", "检验", "安装", "升级", "引导", "启动", "挂载", "运行", "测试",
    "链接", "解析", "下载", "打包", "签名", "同步", "部署", "认证", "鉴权", "登录",
];
const TECH_FAIL_OBJ: [&str; 13] = [
    "日志", "诊断", "监测", "告警", "恢复", "处理", "分类", "定位", "追踪", "上报", "复现", "统计",
    "率",
];
const REVIEW_TERMS: [&str; 10] = [
    "叙事",
    "话语",
    "互构",
    "建构",
    "解构",
    "范式",
    "语境",
    "他者",
    "视域",
    "主体性",
];
const BANNED_AI: [&str; 8] = [
    "赋能",
    "抓手",
    "闭环",
    "颗粒度",
    "锚点",
    "景深",
    "温差",
    "样态",
];
const C8D_DE_RATIO_CAP: f64 = 0.60;
const C8E_BAND_RATIO_CAP: f64 = 0.80;
const RETITLE_REG: &str = "retitle-progress.tsv";
const RETITLE_HDR: [&str; 5] = ["vol", "status", "batch_tag", "updated", "note"];
const RETITLE_ENFORCE: [&str; 3] = ["drafted", "approved", "landed"];
const C8B_REG: &str = "小节尾簇注册.tsv";
const REVIEW_AI: [&str; 10] = [
    "图景", "维度", "对位", "坐标", "版图", "生态", "张力", "轨迹", "格局", "画像",
];
const D3_EXEMPT_BASIS: &str = "ykla 2026-11-02 改判（3A6-2 R04 固化）：V01–V50 字数相似不作要求";

fn cn_digit(c: char) -> Option<i32> {
    Some(match c {
        '一' => 1,
        '二' => 2,
        '三' => 3,
        '四' => 4,
        '五' => 5,
        '六' => 6,
        '七' => 7,
        '八' => 8,
        '九' => 9,
        _ => return None,
    })
}

/// 中文卷号转整数（一~九十九）。
fn cn_vol(s: &str) -> i32 {
    if s.contains('十') {
        let (a, b) = s.split_once('十').unwrap_or((s, ""));
        let hi = if a.is_empty() {
            1
        } else {
            a.chars().next().and_then(cn_digit).unwrap_or(1)
        };
        let lo = if b.is_empty() {
            0
        } else {
            b.chars().next().and_then(cn_digit).unwrap_or(0)
        };
        return hi * 10 + lo;
    }
    s.chars().next().and_then(cn_digit).unwrap_or(0)
}

fn d3_exempt_vols() -> &'static BTreeSet<String> {
    static S: OnceLock<BTreeSet<String>> = OnceLock::new();
    S.get_or_init(|| (1..=50).map(|n| format!("{n:02}")).collect())
}

fn bad_invisible_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| {
        Regex::new("[\u{200b}-\u{200f}\u{2060}-\u{206f}\u{feff}\u{00ad}\u{3000}\u{00a0}\u{202f}]")
            .unwrap()
    })
}
fn date_head_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| {
        Regex::new(r"^(\d{4}\s*年|\d{1,2}\s*月\s*\d{1,2}\s*日|年\s*\d{1,2}\s*月)").unwrap()
    })
}
fn version_only_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^[0-9][0-9A-Za-z._\-]*$").unwrap())
}
fn tech_fail_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| {
        let op = TECH_FAIL_OP
            .iter()
            .map(|w| regex::escape(w))
            .collect::<Vec<_>>()
            .join("|");
        let obj = TECH_FAIL_OBJ
            .iter()
            .map(|w| regex::escape(w))
            .collect::<Vec<_>>()
            .join("|");
        Regex::new(&format!(r"(?:{op})(?:期|的|之)?失败|失败(?:{obj})")).unwrap()
    })
}
fn pattern_tech_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"[A-Za-z]{2,}").unwrap())
}
fn standard_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"(IEEE\s*Std|POSIX|ISO/IEC|ANSI|RFC\s*\d+|USENIX)").unwrap())
}
fn year_in_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"\d{4}").unwrap())
}
fn bad_paren_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"\(\s*\d{4}|\d{4}\s*\)").unwrap())
}
fn bad_paren_fw_hyphen_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new("（[^（）]*\\d{4}\\s*-\\s*\\d{4}[^（）]*）").unwrap())
}
fn bad_paren_en_dash_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new("（[^（）]*\\d{4}\\s*–\\s*\\d{4}[^（）]*）").unwrap())
}
fn cross_ref_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new("（另见[^）]*）").unwrap())
}
fn id_title_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"V\d{2}\.\d+\.\d+\.\d+").unwrap())
}
fn id_section_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"V\d{2}\.\d+\.\d+").unwrap())
}
fn id_vol_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^V\d{2}").unwrap())
}
fn design_name_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^V(\d{2})\.tsv$").unwrap())
}
fn ok_name_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^V(\d{2})\.title\.ok$").unwrap())
}
fn vol6_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^V(\d{2})$").unwrap())
}
fn outline_vol_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^# 第([一二三四五六七八九十]+)卷").unwrap())
}
fn outline_sec_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^- (\d+)\.(\d+) (.+?)(?:@@|$)").unwrap())
}
fn ports_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"Ports(\s*树|\s*Collection|\s*系统|\s*集合)").unwrap())
}
fn cap_item_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^(.+)×(\d+)$").unwrap())
}

fn read_text(p: &Path) -> std::result::Result<String, String> {
    fs::read_to_string(p).map_err(|e| format!("读取 {} 失败：{}", p.display(), e))
}

/// Python `_rows`：BOM 剥离、空行过滤、表头 trim，正文不 trim。
type RowsT = Option<(Vec<String>, Vec<Vec<String>>)>;

fn rows_of(p: &Path) -> std::result::Result<RowsT, String> {
    let mut txt = read_text(p)?;
    if let Some(rest) = txt.strip_prefix('\u{feff}') {
        txt = rest.to_string();
    }
    let lines: Vec<&str> = txt.split('\n').filter(|l| !l.trim().is_empty()).collect();
    if lines.is_empty() {
        return Ok(None);
    }
    let hdr = lines[0].split('\t').map(|s| s.trim().to_string()).collect();
    let body = lines[1..]
        .iter()
        .map(|l| l.split('\t').map(|s| s.to_string()).collect())
        .collect();
    Ok(Some((hdr, body)))
}

// 2026-12-13 ykla 口径：每个英语单词算 1 字；空格、标点、数字不计；CJK 等表意字符每字 1。
fn title_len(t: &str) -> usize {
    fn flush(word: &mut String, n: &mut usize) {
        if !word.is_empty() {
            if word.chars().any(|c| c.is_ascii_alphabetic()) {
                *n += 1;
            }
            word.clear();
        }
    }
    let mut n = 0usize;
    let mut word = String::new();
    for c in t.chars() {
        if c.is_ascii_alphanumeric() || matches!(c, '.' | '-' | '_' | '/' | '+' | '&' | '#' | '@') {
            word.push(c);
        } else if c.is_whitespace() || c.is_ascii_punctuation() || is_cjk_punct(c) {
            flush(&mut word, &mut n);
        } else {
            flush(&mut word, &mut n);
            n += 1;
        }
    }
    flush(&mut word, &mut n);
    n
}

fn is_cjk_punct(c: char) -> bool {
    matches!(
        c,
        '，' | '。'
            | '、'
            | '；'
            | '：'
            | '！'
            | '？'
            | '（'
            | '）'
            | '【'
            | '】'
            | '「'
            | '」'
            | '『'
            | '』'
            | '“'
            | '”'
            | '‘'
            | '’'
            | '《'
            | '》'
            | '〈'
            | '〉'
            | '—'
            | '…'
            | '·'
            | '～'
            | '．'
    )
}

fn sha_file(p: &Path) -> std::result::Result<String, String> {
    let data = fs::read(p).map_err(|e| format!("读取 {} 失败：{}", p.display(), e))?;
    let mut h = Sha256::new();
    h.update(&data);
    Ok(crate::hashhex::hex(h.finalize().as_ref()))
}

fn id_parts(sid: &str) -> Option<Vec<&str>> {
    let p: Vec<&str> = sid.split('.').collect();
    if p.len() == 4 { Some(p) } else { None }
}

type Design = BTreeMap<String, (PathBuf, Vec<String>, Vec<Vec<String>>)>;
type Evid = BTreeMap<String, (PathBuf, Vec<String>, Vec<Vec<String>>)>;

fn load_design(dir: &Path) -> std::result::Result<Design, String> {
    let mut out = Design::new();
    if !dir.is_dir() {
        return Ok(out);
    }
    let mut names: Vec<String> = fs::read_dir(dir)
        .map_err(|e| format!("读取目录 {} 失败：{}", dir.display(), e))?
        .filter_map(|e| e.ok())
        .map(|e| e.file_name().to_string_lossy().to_string())
        .collect();
    names.sort();
    for name in names {
        let caps = match design_name_re().captures(&name) {
            Some(c) => c,
            None => continue,
        };
        let p = dir.join(&name);
        let (hdr, rows) = match rows_of(&p)? {
            Some(x) => x,
            None => continue,
        };
        if hdr.len() < DESIGN_HDR.len()
            || hdr
                .iter()
                .take(DESIGN_HDR.len())
                .map(|s| s.as_str())
                .collect::<Vec<_>>()
                != DESIGN_HDR
        {
            return Err(format!("{} 表头不合 schema：{}", name, py_list(&hdr)));
        }
        if hdr
            .iter()
            .skip(DESIGN_HDR.len())
            .any(|s| !DESIGN_HDR_EXT.contains(&s.as_str()))
        {
            return Err(format!("{} 表头含未知扩展列：{}", name, py_list(&hdr)));
        }
        out.insert(caps[1].to_string(), (p, hdr, rows));
    }
    Ok(out)
}

fn load_evid(dir: &Path) -> std::result::Result<Evid, String> {
    let mut out = Evid::new();
    if !dir.is_dir() {
        return Ok(out);
    }
    let mut names: Vec<String> = fs::read_dir(dir)
        .map_err(|e| format!("读取目录 {} 失败：{}", dir.display(), e))?
        .filter_map(|e| e.ok())
        .map(|e| e.file_name().to_string_lossy().to_string())
        .collect();
    names.sort();
    for name in names {
        let caps = match design_name_re().captures(&name) {
            Some(c) => c,
            None => continue,
        };
        let p = dir.join(&name);
        let (hdr, rows) = match rows_of(&p)? {
            Some(x) => x,
            None => continue,
        };
        if hdr.iter().map(|s| s.as_str()).collect::<Vec<_>>() != EVID_HDR {
            return Err(format!("{} 表头不合 schema：{}", name, py_list(&hdr)));
        }
        out.insert(caps[1].to_string(), (p, hdr, rows));
    }
    Ok(out)
}

#[derive(Clone)]
struct Row {
    sid: String,
    vol: String,
    chapter: String,
    section: String,
    title: String,
    thesis: String,
    order: String,
    source_count: String,
    sources: String,
    status: String,
    status_pre008: String,
    line: usize,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Tri {
    Pass,
    Exempt,
    Fail,
}

struct Check {
    code: String,
    name: String,
    ok: Tri,
    detail: String,
}

struct Ind {
    name: String,
    ok: Tri,
    detail: String,
    title_ids: BTreeSet<String>,
    section_ids: BTreeSet<String>,
    vol_ids: BTreeSet<String>,
    items: Vec<String>,
}

struct Ctx<'a> {
    rows: Vec<Check>,
    collect: Option<&'a mut BTreeMap<String, Ind>>,
}

impl Ctx<'_> {
    #[allow(clippy::too_many_arguments)]
    fn rec(
        &mut self,
        code: &str,
        name: &str,
        ok: Tri,
        detail: String,
        title_ids: Vec<String>,
        section_ids: Vec<String>,
        vol_ids: Vec<String>,
        items: Vec<String>,
    ) {
        self.rows.push(Check {
            code: code.to_string(),
            name: name.to_string(),
            ok,
            detail: detail.clone(),
        });
        if let Some(col) = self.collect.as_deref_mut() {
            col.insert(
                code.to_string(),
                Ind {
                    name: name.to_string(),
                    ok,
                    detail,
                    title_ids: title_ids.into_iter().collect(),
                    section_ids: section_ids.into_iter().collect(),
                    vol_ids: vol_ids.into_iter().collect(),
                    items,
                },
            );
        }
    }

    /// Python `f(code, name, bad, detail)`：按条目还原三级命中。
    fn f(&mut self, code: &str, name: &str, bad: Vec<String>, detail: String) {
        let (mut titles, mut sections, mut vols) =
            (BTreeSet::new(), BTreeSet::new(), BTreeSet::new());
        for item in &bad {
            let t: Vec<String> = id_title_re()
                .find_iter(item)
                .map(|m| m.as_str().to_string())
                .collect();
            if !t.is_empty() {
                titles.extend(t);
                continue;
            }
            let s = find_section_ids(item);
            if !s.is_empty() {
                sections.extend(s);
                continue;
            }
            if let Some(m) = id_vol_re().find(item) {
                vols.insert(m.as_str().to_string());
            }
        }
        let ok = if bad.is_empty() { Tri::Pass } else { Tri::Fail };
        self.rec(
            code,
            name,
            ok,
            detail,
            titles.into_iter().collect(),
            sections.into_iter().collect(),
            vols.into_iter().collect(),
            bad,
        );
    }

    /// Python `f(..., ids)` 显式题号模式。
    fn f_ids(
        &mut self,
        code: &str,
        name: &str,
        bad: Vec<String>,
        detail: String,
        ids: Vec<String>,
    ) {
        let ok = if bad.is_empty() { Tri::Pass } else { Tri::Fail };
        self.rec(code, name, ok, detail, ids, Vec::new(), Vec::new(), bad);
    }
}

/// 复刻 `re.findall(r"V\d{2}\.\d+\.\d+(?!\.\d)")`（regex crate 无环视）。
fn find_section_ids(text: &str) -> Vec<String> {
    let mut out = Vec::new();
    for m in id_section_re().find_iter(text) {
        let end = m.end();
        let rest = &text[end..];
        let mut chars = rest.chars();
        let is_bad = chars.next() == Some('.') && chars.next().is_some_and(|c| c.is_ascii_digit());
        if !is_bad {
            out.push(m.as_str().to_string());
        }
    }
    out
}

fn join_cn(items: &[String]) -> String {
    items.join("、")
}

/// Python `str(list[str])` 形态（Rust `{:?}` 用双引号，Python 用单引号）。
fn py_list(items: &[String]) -> String {
    format!(
        "[{}]",
        items
            .iter()
            .map(|s| format!("'{}'", s))
            .collect::<Vec<_>>()
            .join(", ")
    )
}

fn split_sources(s: &str) -> Vec<&str> {
    s.split([';', '；'])
        .filter(|x| !x.trim().is_empty())
        .collect()
}

fn pct1(x: f64) -> String {
    format!("{:.1}", x)
}

fn ok_str(t: Tri) -> &'static str {
    match t {
        Tri::Pass => "PASS",
        Tri::Exempt => "EXEMPT",
        Tri::Fail => "FAIL",
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let mut root_override: Option<PathBuf> = None;
    let mut json = false;
    let mut json_out: Option<PathBuf> = None;
    let mut selftest = false;
    let mut check = false;
    let mut baseline: Option<PathBuf> = None;
    let mut write_baseline: Option<PathBuf> = None;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--selftest" => selftest = true,
            "--json" => json = true,
            "--check" => check = true,
            "--baseline" => {
                i += 1;
                if i < args.len() {
                    baseline = Some(PathBuf::from(&args[i]));
                }
            }
            "--write-baseline" => {
                i += 1;
                if i < args.len() {
                    write_baseline = Some(PathBuf::from(&args[i]));
                }
            }
            "--root" => {
                i += 1;
                if i < args.len() {
                    root_override = Some(PathBuf::from(&args[i]));
                }
            }
            "--json-out" => {
                i += 1;
                if i < args.len() {
                    json_out = Some(PathBuf::from(&args[i]));
                }
            }
            _ => {}
        }
        i += 1;
    }
    if selftest {
        return Ok(ExitCode::from(selftest_impl() as u8));
    }
    let root = match root_override {
        Some(p) => abspath(&p),
        None => abspath(root),
    };
    let mut collect: BTreeMap<String, Ind> = BTreeMap::new();
    let mut rows = match run_gate(&root, Some(&mut collect)) {
        Ok(r) => r,
        Err(e) => {
            println!("✗ 输入违约（表头／列数不合 schema）：{e}");
            return Ok(ExitCode::from(2));
        }
    };
    if let Some(p) = &write_baseline {
        write_baseline_file(p, &collect)?;
    }
    if let Some(p) = &baseline {
        apply_baseline(&mut rows, &mut collect, p);
    }
    let fails = rows.iter().filter(|c| c.ok == Tri::Fail).count();
    if json || json_out.is_some() {
        let doc = json_doc(&root, &rows, &collect);
        let s = serde_json::to_string_pretty(&doc).unwrap_or_default();
        if let Some(p) = &json_out {
            fs::write(p, format!("{s}\n")).ok();
        }
        if json {
            println!("{s}");
            return Ok(ExitCode::from(if fails == 0 { 0 } else { 1 }));
        }
    }
    let mode = if check {
        "校验（--check）"
    } else {
        "校验（缺省）"
    };
    let fails = report(
        &rows,
        &format!(
            "小节标题一致性门禁（第三十九件）  {}  root={}",
            mode,
            root.display()
        ),
    );
    Ok(ExitCode::from(if fails == 0 { 0 } else { 1 }))
}

/// 基线可豁免项的稳定键：编号形态（`V…` 开头且无空白）。
/// 注册表问题（`V76 未注册`、`第 N 行…`）不返回键，永不被基线豁免。
fn baseline_key(item: &str) -> Option<String> {
    let k = item.split('（').next().unwrap_or(item).trim();
    if k.starts_with('V') && !k.chars().any(char::is_whitespace) {
        Some(k.to_string())
    } else {
        None
    }
}

/// 读基线 TSV：`判据<TAB>键`，`#` 注释。
fn load_baseline(path: &Path) -> BTreeMap<String, BTreeSet<String>> {
    let mut out: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
    let Ok(text) = fs::read_to_string(path) else {
        return out;
    };
    for line in text.lines() {
        let line = line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        if let Some((code, key)) = line.split_once('\t') {
            out.entry(code.trim().to_string())
                .or_default()
                .insert(key.trim().to_string());
        }
    }
    out
}

/// 写当前 B6／J1 存量基线（只收可豁免的编号形态项，排序去重）。
fn write_baseline_file(path: &Path, collect: &BTreeMap<String, Ind>) -> Result<()> {
    let mut lines: Vec<String> = Vec::new();
    for code in ["B6", "J1"] {
        if let Some(ind) = collect.get(code) {
            let mut keys: Vec<String> = ind.items.iter().filter_map(|i| baseline_key(i)).collect();
            keys.sort();
            keys.dedup();
            for k in keys {
                lines.push(format!("{code}\t{k}"));
            }
        }
    }
    if let Some(parent) = path.parent() {
        if !parent.as_os_str().is_empty() {
            fs::create_dir_all(parent)?;
        }
    }
    fs::write(
        path,
        format!(
            "# 标题长度存量基线（第三十九件 B6／J1）：每行 `判据<TAB>条目键`；条目清偿后应删除对应行，过期项打印 WARN。\n{}\n",
            lines.join("\n")
        ),
    )?;
    println!("[baseline] 已写 {} 条 → {}", lines.len(), path.display());
    Ok(())
}

/// 用基线豁免存量项：不在基线中的新问题仍判 FAIL；基线中已消失的项只 WARN（防腐烂但不阻断他线）。
fn apply_baseline(rows: &mut [Check], collect: &mut BTreeMap<String, Ind>, path: &Path) {
    let base = load_baseline(path);
    for code in ["B6", "J1"] {
        let (Some(ind), Some(reg)) = (collect.get_mut(code), base.get(code)) else {
            continue;
        };
        let old_items = ind.items.clone();
        let mut kept: Vec<String> = Vec::new();
        let mut exempt = 0usize;
        for it in &old_items {
            match baseline_key(it) {
                Some(k) if reg.contains(&k) => exempt += 1,
                _ => kept.push(it.clone()),
            }
        }
        for k in reg {
            if !old_items
                .iter()
                .any(|i| baseline_key(i).as_ref() == Some(k))
            {
                println!("WARN [baseline] {code} 基线项已不再命中，应删除：{k}");
            }
        }
        ind.ok = if kept.is_empty() {
            Tri::Pass
        } else {
            Tri::Fail
        };
        ind.items = kept.clone();
        ind.detail = format!(
            "{} {} 处（基线豁免 {exempt}）：{}",
            if code == "B6" { "越界" } else { "过短" },
            kept.len(),
            if kept.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&kept, 5))
            }
        );
        if let Some(row) = rows.iter_mut().find(|r| r.code == code) {
            row.ok = ind.ok;
            row.detail = ind.detail.clone();
        }
    }
}

fn abspath(p: &Path) -> PathBuf {
    if p.is_absolute() {
        return lexnorm(p.to_path_buf());
    }
    let cwd = std::env::current_dir().unwrap_or_else(|_| PathBuf::from("."));
    lexnorm(cwd.join(p))
}

/// 词法归一（去 `.`、折叠 `..`），等价 os.path.abspath 的 normpath。
fn lexnorm(p: PathBuf) -> PathBuf {
    let mut out = PathBuf::new();
    for c in p.components() {
        use std::path::Component::*;
        match c {
            CurDir => {}
            ParentDir => {
                out.pop();
            }
            other => out.push(other.as_os_str()),
        }
    }
    out
}

fn report(rows: &[Check], title: &str) -> usize {
    println!("{}", "=".repeat(78));
    println!("{title}");
    println!("{}", "=".repeat(78));
    let mut fails = 0usize;
    for c in rows {
        let mark = ok_str(c.ok);
        println!("  [{mark}] {}", c.code);
        println!("         {}", c.name);
        println!("         {}", c.detail);
        if c.ok == Tri::Fail {
            fails += 1;
        }
    }
    println!("{}", "-".repeat(78));
    println!("  合计 {} 项，FAIL {} 项", rows.len(), fails);
    fails
}

fn json_doc(root: &Path, rows: &[Check], collect: &BTreeMap<String, Ind>) -> serde_json::Value {
    let mut indicators = serde_json::Map::new();
    for (code, ind) in collect {
        let mut m = serde_json::Map::new();
        m.insert("name".into(), serde_json::Value::String(ind.name.clone()));
        m.insert(
            "ok".into(),
            match ind.ok {
                Tri::Pass => serde_json::Value::Bool(true),
                Tri::Fail => serde_json::Value::Bool(false),
                Tri::Exempt => serde_json::Value::String("EXEMPT".into()),
            },
        );
        m.insert(
            "detail".into(),
            serde_json::Value::String(ind.detail.clone()),
        );
        m.insert(
            "title_ids".into(),
            serde_json::Value::Array(
                ind.title_ids
                    .iter()
                    .map(|s| serde_json::Value::String(s.clone()))
                    .collect(),
            ),
        );
        m.insert(
            "section_ids".into(),
            serde_json::Value::Array(
                ind.section_ids
                    .iter()
                    .map(|s| serde_json::Value::String(s.clone()))
                    .collect(),
            ),
        );
        m.insert(
            "vol_ids".into(),
            serde_json::Value::Array(
                ind.vol_ids
                    .iter()
                    .map(|s| serde_json::Value::String(s.clone()))
                    .collect(),
            ),
        );
        m.insert(
            "items".into(),
            serde_json::Value::Array(
                ind.items
                    .iter()
                    .map(|s| serde_json::Value::String(s.clone()))
                    .collect(),
            ),
        );
        indicators.insert(code.clone(), serde_json::Value::Object(m));
    }
    let mut doc = serde_json::Map::new();
    doc.insert(
        "root".into(),
        serde_json::Value::String(root.display().to_string()),
    );
    doc.insert(
        "indicator_count".into(),
        serde_json::Value::Number(rows.len().into()),
    );
    doc.insert(
        "fail_count".into(),
        serde_json::Value::Number(rows.iter().filter(|c| c.ok == Tri::Fail).count().into()),
    );
    doc.insert("indicators".into(), serde_json::Value::Object(indicators));
    serde_json::Value::Object(doc)
}
fn head(v: &[String], n: usize) -> Vec<String> {
    v.iter().take(n).cloned().collect()
}

fn in_list(list: &[&str], v: &str) -> bool {
    list.contains(&v)
}

fn accessed_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^\d{4}-\d{2}-\d{2}$").unwrap())
}

fn run_gate(
    root: &Path,
    collect: Option<&mut BTreeMap<String, Ind>>,
) -> std::result::Result<Vec<Check>, String> {
    let design_dir = root.join(DESIGN_REL);
    let evid_dir = root.join(REL).join("title-evidence");
    let appr = design_dir.join("approvals.tsv");
    let okdir = design_dir.join("approved");
    let excdir = design_dir.join("exceptions");

    let design = load_design(&design_dir)?;
    let evid = load_evid(&evid_dir)?;

    let mut ctx = Ctx {
        rows: Vec::new(),
        collect,
    };

    if design.is_empty() {
        ctx.rec(
            "A1",
            "零态：无标题台账（立线未开工，合法状态）",
            Tri::Pass,
            "N/A".into(),
            vec![],
            vec![],
            vec![],
            vec![],
        );
        return Ok(ctx.rows);
    }

    // 汇总
    let mut all_rows: Vec<Row> = Vec::new();
    for (vol, (p, hdr, body)) in &design {
        let sp_idx = hdr.iter().position(|h| h == "status_pre008");
        for (idx, c) in body.iter().enumerate() {
            let ln = idx + 2;
            if c.len() != hdr.len() || c.len() < DESIGN_HDR.len() {
                return Err(format!(
                    "{} 第 {} 行列数 {} ≠ {}",
                    p.display(),
                    ln,
                    c.len(),
                    hdr.len()
                ));
            }
            let status_pre008 = sp_idx.and_then(|i| c.get(i)).cloned().unwrap_or_default();
            all_rows.push(Row {
                sid: c[0].clone(),
                vol: c[1].clone(),
                chapter: c[2].clone(),
                section: c[3].clone(),
                title: c[4].clone(),
                thesis: c[5].clone(),
                order: c[6].clone(),
                source_count: c[7].clone(),
                sources: c[8].clone(),
                status: c[9].clone(),
                status_pre008,
                line: ln,
            });
            let _ = vol;
        }
    }

    // ---------------- A 台账结构
    let mut bad1: Vec<String> = Vec::new();
    let mut seen: HashMap<String, usize> = HashMap::new();
    for r in &all_rows {
        if let Some(prev) = seen.get(&r.sid) {
            bad1.push(format!("{}（{} 与第 {} 行重）", r.sid, r.vol, prev));
        } else {
            seen.insert(r.sid.clone(), r.line);
        }
    }
    ctx.f(
        "A1",
        "A1 subsection_id 全卷唯一",
        bad1.clone(),
        format!(
            "重复 {} 处：{}",
            bad1.len(),
            if bad1.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad1, 5))
            }
        ),
    );

    let mut bad2: Vec<String> = Vec::new();
    for r in &all_rows {
        let parts = match id_parts(&r.sid) {
            Some(p) => p,
            None => {
                bad2.push(format!("{}（段数≠4）", r.sid));
                continue;
            }
        };
        let vol_want = if r.vol.chars().all(|c| c.is_ascii_digit()) && !r.vol.is_empty() {
            match r.vol.parse::<i64>() {
                Ok(n) => format!("V{:02}", n),
                Err(_) => r.vol.clone(),
            }
        } else {
            r.vol.clone()
        };
        let want = (
            vol_want,
            r.chapter.trim().to_string(),
            r.section.trim().to_string(),
        );
        if (parts[0], parts[1], parts[2]) != (want.0.as_str(), want.1.as_str(), want.2.as_str()) {
            bad2.push(format!("{}（id 与 vol/chapter/section 不对位）", r.sid));
        }
    }
    ctx.f(
        "A2",
        "A2 id 层级与 vol/chapter/section 对位",
        bad2.clone(),
        format!(
            "不符 {} 处：{}",
            bad2.len(),
            if bad2.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad2, 5))
            }
        ),
    );

    let mut by_sec: BTreeMap<(String, String, String), Vec<usize>> = BTreeMap::new();
    for (i, r) in all_rows.iter().enumerate() {
        by_sec
            .entry((r.vol.clone(), r.chapter.clone(), r.section.clone()))
            .or_default()
            .push(i);
    }
    let mut bad3: Vec<String> = Vec::new();
    for (k, idxs) in &by_sec {
        let mut orders: Vec<i64> = idxs
            .iter()
            .filter_map(|&i| {
                let o = &all_rows[i].order;
                if !o.is_empty() && o.chars().all(|c| c.is_ascii_digit()) {
                    o.parse::<i64>().ok()
                } else {
                    None
                }
            })
            .collect();
        orders.sort();
        let want: Vec<i64> = (1..=idxs.len() as i64).collect();
        if orders != want {
            bad3.push(format!("V{}.{}.{}", k.0, k.1, k.2));
        }
    }
    ctx.f(
        "A3",
        "A3 节内 order 连续 1..n",
        bad3.clone(),
        format!(
            "异常节 {} 个：{}",
            bad3.len(),
            if bad3.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad3, 5))
            }
        ),
    );

    let bad4: Vec<String> = all_rows
        .iter()
        .filter(|r| {
            if in_list(&STATUS_OK, &r.status) {
                return false;
            }
            // FR-030／T121：status 置空须以 status_pre008 留原值，二者并存才放行。
            !(r.status.trim().is_empty() && !r.status_pre008.trim().is_empty())
        })
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "A4",
        "A4 status 枚举合法（含 T121 置空例外）",
        bad4.clone(),
        format!(
            "非法 {} 处：{}",
            bad4.len(),
            if bad4.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad4, 5))
            }
        ),
    );

    // ---------------- B 形态 T1–T7
    let mut bad_t1: Vec<String> = Vec::new();
    for r in &all_rows {
        let t = r.title.trim();
        if t.is_empty() {
            bad_t1.push(format!("{}（空题）", r.sid));
            continue;
        }
        if let Some(v) = VERB_HEAD.iter().find(|v| t.starts_with(**v)) {
            let next = t[v.len()..].chars().next();
            if !matches!(next, Some('之' | '的' | '者' | '前' | '后' | '中' | '间')) {
                bad_t1.push(format!("{}（动词起首）", r.sid));
            }
        }
        let ends_bad = t.ends_with('吗')
            || t.ends_with('呢')
            || t.ends_with('吧')
            || t.ends_with('?')
            || t.ends_with('!')
            || t.ends_with('！')
            || t.ends_with('。');
        if !t.ends_with('？') && (ends_bad || t.contains("如何")) {
            bad_t1.push(format!("{}（非名词短语收尾）", r.sid));
        }
    }
    ctx.f(
        "B1",
        "B1 论题名词短语（机器下限）",
        bad_t1.clone(),
        format!(
            "不符 {} 处：{}",
            bad_t1.len(),
            if bad_t1.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_t1, 5))
            }
        ),
    );

    let bad_t2: Vec<String> = all_rows
        .iter()
        .filter(|r| date_head_re().is_match(r.title.trim()))
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "B2",
        "B2 禁日期起头",
        bad_t2.clone(),
        format!(
            "命中 {} 处：{}",
            bad_t2.len(),
            if bad_t2.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_t2, 5))
            }
        ),
    );

    let bad_t3: Vec<String> = all_rows
        .iter()
        .filter(|r| TRANSCRIBE.iter().any(|v| r.title.contains(v)))
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "B3",
        "B3 禁转述动词作主干（长名单下限）",
        bad_t3.clone(),
        format!(
            "命中 {} 处：{}",
            bad_t3.len(),
            if bad_t3.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_t3, 5))
            }
        ),
    );

    let bad_t4: Vec<String> = all_rows
        .iter()
        .filter(|r| version_only_re().is_match(r.title.trim()))
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "B4",
        "B4 禁纯版本号与行号独立成题",
        bad_t4.clone(),
        format!(
            "命中 {} 处：{}",
            bad_t4.len(),
            if bad_t4.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_t4, 5))
            }
        ),
    );

    let bad_t5: Vec<String> = all_rows
        .iter()
        .filter(|r| WORKER_JARGON.iter().any(|w| r.title.contains(w)))
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "B5",
        "B5 禁工序状态词",
        bad_t5.clone(),
        format!(
            "命中 {} 处：{}",
            bad_t5.len(),
            if bad_t5.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_t5, 5))
            }
        ),
    );

    let bad_t6: Vec<String> = all_rows
        .iter()
        .filter(|r| !(6..=40).contains(&title_len(&r.title)))
        .map(|r| format!("{}（{} 字）", r.sid, title_len(&r.title)))
        .collect();
    ctx.f(
        "B6",
        "B6 长度 6—40 字（去空格）",
        bad_t6.clone(),
        format!(
            "越界 {} 处：{}",
            bad_t6.len(),
            if bad_t6.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_t6, 5))
            }
        ),
    );

    let bad_t7: Vec<String> = all_rows
        .iter()
        .filter(|r| {
            bad_paren_re().is_match(&r.title)
                || bad_paren_fw_hyphen_re().is_match(&r.title)
                || bad_paren_en_dash_re().is_match(&r.title)
        })
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "B7",
        "B7 年代括注须全角括号与 U+2014（全角括号内禁 ASCII 连字符与 U+2013 年份区间）",
        bad_t7.clone(),
        format!(
            "命中 {} 处：{}",
            bad_t7.len(),
            if bad_t7.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_t7, 5))
            }
        ),
    );

    // ---------------- C 字符
    let c1_re = {
        static R: OnceLock<(Regex, Regex)> = OnceLock::new();
        R.get_or_init(|| {
            (
                Regex::new(r"[A-Za-z0-9][\u{4e00}-\u{9fff}]").unwrap(),
                Regex::new(r"[\u{4e00}-\u{9fff}][A-Za-z0-9]").unwrap(),
            )
        })
    };
    let bad_c1: Vec<String> = all_rows
        .iter()
        .filter(|r| c1_re.0.is_match(&r.title) || c1_re.1.is_match(&r.title))
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "C1",
        "C1 中英／中数之间各一个半角空格",
        bad_c1.clone(),
        format!(
            "紧邻 {} 处：{}",
            bad_c1.len(),
            if bad_c1.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_c1, 5))
            }
        ),
    );

    let bad_c2: Vec<String> = all_rows
        .iter()
        .filter(|r| r.title.chars().any(|ch| "「」『』\"'".contains(ch)))
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "C2",
        "C2 弯引号；禁直角引号与 ASCII 直引号",
        bad_c2.clone(),
        format!(
            "命中 {} 处：{}",
            bad_c2.len(),
            if bad_c2.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_c2, 5))
            }
        ),
    );

    let bad_c3: Vec<String> = all_rows
        .iter()
        .filter(|r| r.title.chars().any(|ch| ",;:!?".contains(ch)))
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "C3",
        "C3 句读全角；禁 ASCII 逗号分号冒号叹问",
        bad_c3.clone(),
        format!(
            "命中 {} 处：{}",
            bad_c3.len(),
            if bad_c3.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_c3, 5))
            }
        ),
    );

    let bad_c5: Vec<String> = all_rows
        .iter()
        .filter(|r| {
            let t = &r.title;
            t.contains("  ") || t.as_str() != t.trim() || bad_invisible_re().is_match(t)
        })
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "C5",
        "C5 禁双空格／首尾空格／不可见字符",
        bad_c5.clone(),
        format!(
            "不符 {} 处：{}",
            bad_c5.len(),
            if bad_c5.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_c5, 5))
            }
        ),
    );

    let mut bad_c6: Vec<String> = Vec::new();
    for r in &all_rows {
        let t = &r.title;
        if t.contains("端口") && !t.contains("网络端口") && !t.contains("网络") {
            bad_c6.push(format!("{}（端口误译）", r.sid));
        }
        if t.contains("Ports") && !ports_re().is_match(t) {
            bad_c6.push(format!("{}（Ports 须为专名形态）", r.sid));
        }
    }
    ctx.f(
        "C6",
        "C6 术语（Port 单数／禁端口误译／Ports 专名）",
        bad_c6.clone(),
        format!(
            "命中 {} 处：{}",
            bad_c6.len(),
            if bad_c6.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_c6, 5))
            }
        ),
    );

    let mut bad_c7: Vec<String> = Vec::new();
    for r in &all_rows {
        let mut hits: Vec<String> = BANNED_TITLE
            .iter()
            .filter(|w| r.title.contains(**w))
            .map(|w| w.to_string())
            .collect();
        let t_chk = tech_fail_re().replace_all(&r.title, "·").to_string();
        hits.extend(
            BANNED_HIERARCHY
                .iter()
                .filter(|w| t_chk.contains(**w))
                .map(|w| w.to_string()),
        );
        hits.extend(
            BANNED_INEVITABLE
                .iter()
                .filter(|w| r.title.contains(**w))
                .map(|w| w.to_string()),
        );
        hits.extend(
            BANNED_LABOR
                .iter()
                .filter(|w| r.title.contains(**w))
                .map(|w| w.to_string()),
        );
        if !hits.is_empty() {
            bad_c7.push(format!("{}（{}）", r.sid, join_cn(&hits)));
        }
    }
    ctx.f(
        "C7",
        "C7 禁词（Q2 谱系；释读规则读者面禁名；进步叙事与等级修辞 R31；劳动禁词 R32）",
        bad_c7.clone(),
        format!(
            "命中 {} 处：{}",
            bad_c7.len(),
            if bad_c7.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_c7, 5))
            }
        ),
    );
    let mut info_c7: Vec<String> = Vec::new();
    let mut info_c7_ids: Vec<String> = Vec::new();
    for r in &all_rows {
        let words: Vec<String> = REVIEW_TERMS
            .iter()
            .filter(|w| r.title.contains(**w))
            .map(|w| w.to_string())
            .collect();
        if !words.is_empty() {
            info_c7.push(format!("{}（{}）", r.sid, join_cn(&words)));
            info_c7_ids.push(r.sid.clone());
        }
    }
    ctx.rec(
        "C7i",
        "C7i 理论腔词披露（人工复核项，不拦退出码）",
        Tri::Pass,
        format!(
            "命中 {} 处：{}",
            info_c7.len(),
            if info_c7.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&info_c7, 6))
            }
        ),
        info_c7_ids,
        vec![],
        vec![],
        info_c7,
    );

    // C8a
    let mut bad_c8a: Vec<String> = Vec::new();
    for r in &all_rows {
        let hits: Vec<String> = BANNED_AI
            .iter()
            .filter(|w| r.title.contains(**w))
            .map(|w| w.to_string())
            .collect();
        if !hits.is_empty() {
            bad_c8a.push(format!("{}（{}）", r.sid, join_cn(&hits)));
        }
    }
    ctx.f(
        "C8a",
        "C8a 禁 AI 高频空转词",
        bad_c8a.clone(),
        format!(
            "命中 {} 处：{}",
            bad_c8a.len(),
            if bad_c8a.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_c8a, 5))
            }
        ),
    );

    // C8b 逐卷注册
    let mut c8b_reg: BTreeMap<String, (String, BTreeMap<String, usize>)> = BTreeMap::new();
    let mut c8b_reg_err: Vec<String> = Vec::new();
    let c8b_regp = design_dir.join(C8B_REG);
    if c8b_regp.is_file() {
        let txt = read_text(&c8b_regp)?;
        let mut hdr_seen = false;
        for (i, line) in txt.split('\n').enumerate() {
            if line.trim().is_empty() {
                continue;
            }
            let ln = i + 1;
            let parts: Vec<&str> = line.split('\t').collect();
            if !hdr_seen {
                hdr_seen = true;
                if parts.iter().take(3).copied().collect::<Vec<_>>()
                    != ["vol", "mode", "exceptions"]
                {
                    c8b_reg_err.push("表头不合 schema（第 1 行）".into());
                }
                continue;
            }
            if parts.len() < 3 {
                c8b_reg_err.push(format!("第 {} 行列数 {}<3", ln, parts.len()));
                continue;
            }
            let vv = match vol6_re().captures(parts[0].trim()) {
                Some(c) => c[1].to_string(),
                None => {
                    c8b_reg_err.push(format!("第 {} 行卷号非法：{}", ln, parts[0]));
                    continue;
                }
            };
            let mode = parts[1].trim();
            if mode != "cap" && mode != "exempt" {
                c8b_reg_err.push(format!(
                    "第 {} 行 mode 非法（须 cap／exempt）：{}",
                    ln, mode
                ));
                continue;
            }
            let mut caps: BTreeMap<String, usize> = BTreeMap::new();
            let mut okc = true;
            for it in parts[2]
                .split('；')
                .map(|x| x.trim())
                .filter(|x| !x.is_empty())
            {
                match cap_item_re().captures(it) {
                    Some(mt) => {
                        caps.insert(mt[1].to_string(), mt[2].parse::<usize>().unwrap_or(0));
                    }
                    None => {
                        c8b_reg_err.push(format!("第 {} 行尾簇格式非法：{}", ln, it));
                        okc = false;
                        break;
                    }
                }
            }
            if okc {
                c8b_reg.insert(vv, (mode.to_string(), caps));
            }
        }
    }
    let mut bad_c8b: Vec<String> = Vec::new();
    let mut bad_c8b_ids: Vec<String> = Vec::new();
    let mut info_c8b: Vec<String> = Vec::new();
    let mut tail_groups: BTreeMap<(String, String), Vec<String>> = BTreeMap::new();
    for r in &all_rows {
        let t: String = r.title.chars().filter(|c| !c.is_whitespace()).collect();
        if title_len(&t) >= 2 {
            let tail: String = t
                .chars()
                .rev()
                .take(2)
                .collect::<Vec<char>>()
                .into_iter()
                .rev()
                .collect();
            tail_groups
                .entry((r.vol.clone(), tail))
                .or_default()
                .push(r.sid.clone());
        }
    }
    let mut c8b_reg_hits = 0usize;
    for ((vol, tail), ids) in &tail_groups {
        let mut limit = 3usize;
        if let Some((mode, caps)) = c8b_reg.get(vol) {
            if mode == "exempt" {
                if let Some(c) = caps.get(tail) {
                    limit = *c;
                    c8b_reg_hits += 1;
                }
            }
        }
        if ids.len() > limit {
            bad_c8b.push(format!(
                "V{} 尾“{}”×{}（上限 {}；{}…）",
                vol,
                tail,
                ids.len(),
                limit,
                join_cn(&head(ids, 4))
            ));
            bad_c8b_ids.extend(ids.iter().cloned());
        } else if ids.len() > 3 {
            info_c8b.push(format!(
                "V{} 尾“{}”×{}（注册上限 {}）",
                vol,
                tail,
                ids.len(),
                limit
            ));
        }
    }
    let mut bad_c8b_all = bad_c8b.clone();
    bad_c8b_all.extend(c8b_reg_err.iter().cloned());
    let mut c8b_detail = format!(
        "超限簇 {} 处：{}",
        bad_c8b.len(),
        if bad_c8b.is_empty() {
            "无".to_string()
        } else {
            join_cn(&head(&bad_c8b, 5))
        }
    );
    if !info_c8b.is_empty() {
        c8b_detail += &format!(
            "；注册放行 {} 簇（{}）",
            c8b_reg_hits,
            join_cn(&head(&info_c8b, 5))
        );
    }
    if !c8b_reg_err.is_empty() {
        c8b_detail += &format!(
            "；注册表问题 {} 处（{}）",
            c8b_reg_err.len(),
            c8b_reg_err
                .iter()
                .take(3)
                .cloned()
                .collect::<Vec<_>>()
                .join("；")
        );
    }
    ctx.f_ids(
        "C8b",
        "C8b 风格一致：同卷同结尾二字簇 ≤3（逐卷注册，2026-11-19 立）",
        bad_c8b_all,
        c8b_detail,
        bad_c8b_ids,
    );

    let bad_c8c: Vec<String> = all_rows
        .iter()
        .filter(|r| r.title.matches('的').count() > 2)
        .map(|r| format!("{}（的×{}）", r.sid, r.title.matches('的').count()))
        .collect();
    ctx.f(
        "C8c",
        "C8c 单题“的”字 ≤2（去 AI 味）",
        bad_c8c.clone(),
        format!(
            "超限 {} 处：{}",
            bad_c8c.len(),
            if bad_c8c.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_c8c, 5))
            }
        ),
    );

    // C8d／C8e（注册表驱动）
    let mut rreg: BTreeMap<String, String> = BTreeMap::new();
    let rreg_path = design_dir.join(RETITLE_REG);
    if rreg_path.is_file() {
        if let Some((rhdr, rbody)) = rows_of(&rreg_path)? {
            if rhdr.iter().map(|s| s.as_str()).collect::<Vec<_>>() != RETITLE_HDR {
                return Err(format!(
                    "retitle-progress.tsv 表头不合 schema：{}",
                    py_list(&rhdr)
                ));
            }
            for c in rbody {
                if c.len() >= 2 && !c[0].trim().is_empty() {
                    rreg.insert(c[0].trim().to_string(), c[1].trim().to_string());
                }
            }
        }
    }
    let mut vol_group: BTreeMap<String, Vec<usize>> = BTreeMap::new();
    for (i, r) in all_rows.iter().enumerate() {
        vol_group.entry(r.vol.clone()).or_default().push(i);
    }
    let enforce = |vol: &str| -> bool {
        rreg.get(vol)
            .map(|s| RETITLE_ENFORCE.contains(&s.as_str()))
            .unwrap_or(false)
    };

    let mut bad_c8d: Vec<String> = Vec::new();
    let mut info_c8d: Vec<String> = Vec::new();
    for (vol, idxs) in &vol_group {
        let de = idxs
            .iter()
            .filter(|&&i| all_rows[i].title.contains('的'))
            .count();
        let ratio = de as f64 / idxs.len() as f64;
        let item = format!(
            "V{}（的题 {}/{}＝{}%）",
            vol,
            de,
            idxs.len(),
            pct1(ratio * 100.0)
        );
        if ratio > C8D_DE_RATIO_CAP {
            if enforce(vol) {
                bad_c8d.push(item);
            } else {
                info_c8d.push(item);
            }
        }
    }
    if !bad_c8d.is_empty() {
        ctx.f(
            "C8d",
            "C8d 去公式化：同卷含「的」题占比 ≤60%（重拟卷硬拦）",
            bad_c8d.clone(),
            format!("超限卷 {}：{}", bad_c8d.len(), join_cn(&head(&bad_c8d, 6))),
        );
    } else {
        ctx.rec(
            "C8d",
            "C8d 去公式化：同卷含「的」题占比 ≤60%",
            Tri::Pass,
            format!(
                "达标或仅待重拟卷披露 {}：{}",
                info_c8d.len(),
                if info_c8d.is_empty() {
                    "无".to_string()
                } else {
                    join_cn(&head(&info_c8d, 6))
                }
            ),
            vec![],
            vec![],
            vec![],
            info_c8d,
        );
    }

    let mut bad_c8e: Vec<String> = Vec::new();
    let mut info_c8e: Vec<String> = Vec::new();
    for (vol, idxs) in &vol_group {
        let band = idxs
            .iter()
            .filter(|&&i| (8..=12).contains(&title_len(&all_rows[i].title)))
            .count();
        let ratio = band as f64 / idxs.len() as f64;
        let item = format!(
            "V{}（8—12 字题 {}/{}＝{}%）",
            vol,
            band,
            idxs.len(),
            pct1(ratio * 100.0)
        );
        if ratio > C8E_BAND_RATIO_CAP {
            if enforce(vol) {
                bad_c8e.push(item);
            } else {
                info_c8e.push(item);
            }
        }
    }
    if !bad_c8e.is_empty() {
        ctx.f(
            "C8e",
            "C8e 去公式化：同卷 8—12 字题占比 ≤80%（重拟卷硬拦；2026-12-13 ykla 调高）",
            bad_c8e.clone(),
            format!("超限卷 {}：{}", bad_c8e.len(), join_cn(&head(&bad_c8e, 6))),
        );
    } else {
        ctx.rec(
            "C8e",
            "C8e 去公式化：同卷 8—12 字题占比 ≤80%",
            Tri::Pass,
            format!(
                "达标或仅待重拟卷披露 {}：{}",
                info_c8e.len(),
                if info_c8e.is_empty() {
                    "无".to_string()
                } else {
                    join_cn(&head(&info_c8e, 6))
                }
            ),
            vec![],
            vec![],
            vec![],
            info_c8e,
        );
    }

    let mut info_c8: Vec<String> = Vec::new();
    let mut info_c8_ids: Vec<String> = Vec::new();
    for r in &all_rows {
        let words: Vec<String> = REVIEW_AI
            .iter()
            .filter(|w| r.title.contains(**w))
            .map(|w| w.to_string())
            .collect();
        if !words.is_empty() {
            info_c8.push(format!("{}（{}）", r.sid, join_cn(&words)));
            info_c8_ids.push(r.sid.clone());
        }
    }
    ctx.rec(
        "C8i",
        "C8i AI 腔词披露（人工复核项，不拦退出码）",
        Tri::Pass,
        format!(
            "命中 {} 处：{}",
            info_c8.len(),
            if info_c8.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&info_c8, 6))
            }
        ),
        info_c8_ids,
        vec![],
        vec![],
        info_c8,
    );

    let bad_c9: Vec<String> = all_rows
        .iter()
        .filter(|r| {
            r.title.contains('\\')
                || r.title
                    .chars()
                    .any(|ch| (ch as u32) < 32 || ch as u32 == 127)
        })
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "C9",
        "C9 禁反斜杠与控制字符（路径字符由落盘器全角化）",
        bad_c9.clone(),
        format!(
            "命中 {} 处：{}",
            bad_c9.len(),
            if bad_c9.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_c9, 5))
            }
        ),
    );

    // ---------------- D 语义下限
    let bad_d1: Vec<String> = all_rows
        .iter()
        .filter(|r| r.thesis.trim().chars().count() < 8)
        .map(|r| format!("{}（thesis 空或过短）", r.sid))
        .collect();
    ctx.f(
        "D1",
        "D1 S1 题旨非空（thesis ≥8 字）",
        bad_d1.clone(),
        format!(
            "不符 {} 处：{}",
            bad_d1.len(),
            if bad_d1.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_d1, 5))
            }
        ),
    );

    ctx.f(
        "D2",
        "D2 S2 上下位一致（依赖 A2 层级对位）",
        bad2.clone(),
        "同 A2".into(),
    );

    let mut bad_d3: Vec<String> = Vec::new();
    let mut exempt_d3: Vec<String> = Vec::new();
    for (k, idxs) in &by_sec {
        let lens: Vec<usize> = idxs
            .iter()
            .map(|&i| title_len(&all_rows[i].title))
            .collect();
        if !lens.is_empty() {
            let mx = *lens.iter().max().unwrap();
            let mn = *lens.iter().min().unwrap();
            if mx - mn > 14 {
                let item = format!("V{}.{}.{}（极差 {}）", k.0, k.1, k.2, mx - mn);
                if d3_exempt_vols().contains(k.0.trim()) {
                    exempt_d3.push(item);
                } else {
                    bad_d3.push(item);
                }
            }
        }
    }
    let d3_name = "D3 S3 同节平行：字数极差 ≤14（V01–V50 卷段豁免）";
    let bad_d3_sec: Vec<String> = bad_d3
        .iter()
        .flat_map(|it| find_section_ids(it))
        .collect::<BTreeSet<_>>()
        .into_iter()
        .collect();
    let exempt_d3_sec: Vec<String> = exempt_d3
        .iter()
        .flat_map(|it| find_section_ids(it))
        .collect::<BTreeSet<_>>()
        .into_iter()
        .collect();
    if !bad_d3.is_empty() {
        let mut d3_detail = format!(
            "越界节 {} 个：{}",
            bad_d3.len(),
            if bad_d3.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_d3, 3))
            }
        );
        if !exempt_d3.is_empty() {
            d3_detail += &format!(
                "；另 V01–V50 豁免 {} 节（{}）",
                exempt_d3.len(),
                D3_EXEMPT_BASIS
            );
        }
        ctx.rec(
            "D3",
            d3_name,
            Tri::Fail,
            d3_detail,
            vec![],
            bad_d3_sec,
            vec![],
            bad_d3,
        );
    } else if !exempt_d3.is_empty() {
        ctx.rec(
            "D3",
            d3_name,
            Tri::Exempt,
            format!(
                "豁免节 {} 个：{}｜依据：{}",
                exempt_d3.len(),
                if exempt_d3.is_empty() {
                    "无".to_string()
                } else {
                    join_cn(&head(&exempt_d3, 3))
                },
                D3_EXEMPT_BASIS
            ),
            vec![],
            exempt_d3_sec,
            vec![],
            exempt_d3,
        );
    } else {
        ctx.rec(
            "D3",
            d3_name,
            Tri::Pass,
            "越界节 0 个：无".into(),
            vec![],
            vec![],
            vec![],
            vec![],
        );
    }

    // 例外台账
    let mut exc_rows: Vec<Vec<String>> = Vec::new();
    if excdir.is_dir() {
        let mut names: Vec<String> = fs::read_dir(&excdir)
            .map_err(|e| format!("读取目录 {} 失败：{}", excdir.display(), e))?
            .filter_map(|e| e.ok())
            .map(|e| e.file_name().to_string_lossy().to_string())
            .collect();
        names.sort();
        for name in names {
            if !name.ends_with(".tsv") {
                continue;
            }
            let (hdr, body) = match rows_of(&excdir.join(&name))? {
                Some(x) => x,
                None => continue,
            };
            if hdr.len() < EXC_HDR.len()
                || hdr[..EXC_HDR.len()]
                    .iter()
                    .map(|s| s.as_str())
                    .collect::<Vec<_>>()
                    != EXC_HDR
            {
                return Err(format!("{} 表头不合 schema", name));
            }
            let unknown: Vec<String> = hdr[EXC_HDR.len()..]
                .iter()
                .filter(|h| !in_list(&EXC_HDR_EXT, h))
                .cloned()
                .collect();
            if !unknown.is_empty() {
                return Err(format!("{} 表头含未知扩展列：{}", name, py_list(&unknown)));
            }
            exc_rows.extend(body);
        }
    }
    let n_exc = exc_rows.len();
    let bad_d4: Vec<String> = exc_rows
        .iter()
        .filter(|c| c.len() >= EXC_HDR.len() && c[1] == "single_source" && seen.contains_key(&c[0]))
        .map(|c| c[0].clone())
        .collect();
    ctx.f(
        "D4",
        "D4 S4 单源题进例外后不得成题",
        bad_d4.clone(),
        format!(
            "违例 {} 条：{}（例外台账共 {} 条）",
            bad_d4.len(),
            if bad_d4.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_d4, 5))
            },
            n_exc
        ),
    );

    // ---------------- E 证据
    let mut ev_by_id: BTreeMap<String, Vec<HashMap<String, String>>> = BTreeMap::new();
    let mut bad_e0: Vec<String> = Vec::new();
    for (p, _hdr, body) in evid.values() {
        for c in body {
            if c.len() != EVID_HDR.len() {
                return Err(format!("{} 证据行列数违约", p.display()));
            }
            let mut d: HashMap<String, String> = HashMap::new();
            for (k, v) in EVID_HDR.iter().zip(c.iter()) {
                d.insert(k.to_string(), v.clone());
            }
            let sid = d["subsection_id"].clone();
            ev_by_id.entry(sid.clone()).or_default().push(d.clone());
            if !in_list(&TIER_OK, &d["tier"]) {
                bad_e0.push(format!("{}（tier={}）", sid, d["tier"]));
            }
            if !in_list(&SRC_OK, &d["source_type"]) {
                bad_e0.push(format!("{}（source_type={}）", sid, d["source_type"]));
            }
            if !in_list(&CONFLICT_OK, &d["conflict"]) {
                bad_e0.push(format!("{}（conflict={}）", sid, d["conflict"]));
            }
            if !accessed_re().is_match(&d["accessed"]) {
                bad_e0.push(format!("{}（accessed={}）", sid, d["accessed"]));
            }
        }
    }
    ctx.f(
        "E1",
        "E1 证据行字段枚举与日期格式",
        bad_e0.clone(),
        format!(
            "不符 {} 处：{}",
            bad_e0.len(),
            if bad_e0.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_e0, 5))
            }
        ),
    );

    let no_ev: Vec<String> = all_rows
        .iter()
        .filter(|r| !ev_by_id.contains_key(&r.sid))
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "E2",
        "E2 每条标题至少一行证据",
        no_ev.clone(),
        format!(
            "缺证 {} 条：{}",
            no_ev.len(),
            if no_ev.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&no_ev, 5))
            }
        ),
    );

    let orphan: Vec<String> = ev_by_id
        .keys()
        .filter(|k| !seen.contains_key(*k))
        .cloned()
        .collect();
    ctx.f(
        "E3",
        "E3 证据 id 必须落在台账内",
        orphan.clone(),
        format!(
            "悬空 {} 条：{}",
            orphan.len(),
            if orphan.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&orphan, 5))
            }
        ),
    );

    // ---------------- F 四源覆盖
    let mut bad_f1: Vec<String> = Vec::new();
    for r in &all_rows {
        let srcs = split_sources(&r.sources);
        let n = r.source_count.trim();
        if n.is_empty() || !n.chars().all(|c| c.is_ascii_digit()) {
            bad_f1.push(format!("{}（source_count 非整数）", r.sid));
            continue;
        }
        let setn = srcs.iter().cloned().collect::<BTreeSet<_>>().len();
        if n.parse::<usize>().unwrap_or(0) != setn {
            bad_f1.push(format!("{}（count={}，集合={}）", r.sid, n, setn));
        }
        if srcs.iter().any(|s| !in_list(&SRC_OK, s.trim())) {
            bad_f1.push(format!("{}（源名非法）", r.sid));
        }
    }
    ctx.f(
        "F1",
        "F1 source_count 与 sources 集合一致",
        bad_f1.clone(),
        format!(
            "不符 {} 处：{}",
            bad_f1.len(),
            if bad_f1.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_f1, 5))
            }
        ),
    );

    let bad_f2: Vec<String> = all_rows
        .iter()
        .filter(|r| {
            let t = &r.title;
            let proper = pattern_tech_re().is_match(t)
                || standard_re().is_match(t)
                || year_in_re().is_match(t);
            proper && split_sources(&r.sources).len() < 3
        })
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "F2",
        "F2 专名／标准号／年代题 ≥3 源",
        bad_f2.clone(),
        format!(
            "不足 {} 条：{}",
            bad_f2.len(),
            if bad_f2.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_f2, 5))
            }
        ),
    );

    let bad_f3: Vec<String> = all_rows
        .iter()
        .filter(|r| split_sources(&r.sources).len() < 2)
        .map(|r| r.sid.clone())
        .collect();
    ctx.f(
        "F3",
        "F3 单源题为 0",
        bad_f3.clone(),
        format!(
            "单源 {} 条：{}",
            bad_f3.len(),
            if bad_f3.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_f3, 5))
            }
        ),
    );

    // ---------------- G 重复题
    let mut bad_g1: Vec<String> = Vec::new();
    for (k, idxs) in &by_sec {
        let ts: Vec<String> = idxs.iter().map(|&i| all_rows[i].title.clone()).collect();
        let mut dup: Vec<String> = ts
            .iter()
            .filter(|t| ts.iter().filter(|x| x == t).count() > 1)
            .cloned()
            .collect::<BTreeSet<_>>()
            .into_iter()
            .collect();
        dup.sort();
        if !dup.is_empty() {
            bad_g1.push(format!(
                "V{}.{}.{}：{}",
                k.0,
                k.1,
                k.2,
                dup.iter().take(2).cloned().collect::<Vec<_>>().join("／")
            ));
        }
    }
    ctx.f(
        "G1",
        "G1 同节内题名不重复",
        bad_g1.clone(),
        format!(
            "重复 {} 节：{}",
            bad_g1.len(),
            if bad_g1.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_g1, 3))
            }
        ),
    );

    // G2 同卷内（保序）
    let mut bad_g2: Vec<String> = Vec::new();
    let mut bad_g2_ids: Vec<String> = Vec::new();
    for (vol, (_p, _hdr, body)) in &design {
        let mut order: Vec<String> = Vec::new();
        let mut groups: HashMap<String, Vec<bool>> = HashMap::new();
        let mut groups_ids: HashMap<String, Vec<String>> = HashMap::new();
        for c in body {
            let title = &c[4];
            let cross = cross_ref_re().is_match(title);
            let base = cross_ref_re().replace_all(title, "").trim().to_string();
            if !groups.contains_key(&base) {
                order.push(base.clone());
            }
            groups.entry(base.clone()).or_default().push(cross);
            groups_ids.entry(base).or_default().push(c[0].clone());
        }
        for base in order {
            let flags = &groups[&base];
            let n_cross = flags.iter().filter(|&&x| x).count();
            let n_bare = flags.len() - n_cross;
            if n_bare > 1 || n_cross > 1 || (n_cross > 0 && n_bare == 0) {
                let b26: String = base.chars().take(26).collect();
                bad_g2.push(format!(
                    "V{}：{}（主 {}／从 {}）",
                    vol, b26, n_bare, n_cross
                ));
                bad_g2_ids.extend(groups_ids[&base].iter().cloned());
            }
        }
    }
    ctx.f_ids(
        "G2",
        "G2 同卷内题名不重复（每基名主 1 从 ≤1）",
        bad_g2.clone(),
        format!(
            "重复 {} 卷：{}",
            bad_g2.len(),
            if bad_g2.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_g2, 3))
            }
        ),
        bad_g2_ids,
    );

    // ---------------- H 批准一致
    let mut appr_rows: Vec<HashMap<String, String>> = Vec::new();
    if appr.exists() {
        if let Some((hdr, body)) = rows_of(&appr)? {
            if hdr.iter().map(|s| s.as_str()).collect::<Vec<_>>() != APPR_HDR {
                return Err("approvals.tsv 表头不合 schema".into());
            }
            for c in body {
                let mut m = HashMap::new();
                for (k, v) in APPR_HDR.iter().zip(c.iter()) {
                    m.insert(k.to_string(), v.clone());
                }
                appr_rows.push(m);
            }
        }
    }

    let mut bad_h1: Vec<String> = Vec::new();
    let mut bad_h2: Vec<String> = Vec::new();
    let mut bad_h3: Vec<String> = Vec::new();
    let mut bad_h3_ids: Vec<String> = Vec::new();
    if okdir.is_dir() {
        let mut names: Vec<String> = fs::read_dir(&okdir)
            .map_err(|e| format!("读取目录 {} 失败：{}", okdir.display(), e))?
            .filter_map(|e| e.ok())
            .map(|e| e.file_name().to_string_lossy().to_string())
            .collect();
        names.sort();
        for name in names {
            let caps = match ok_name_re().captures(&name) {
                Some(c) => c,
                None => continue,
            };
            let vol = caps[1].to_string();
            let mut kv: HashMap<String, String> = HashMap::new();
            for ln in read_text(&okdir.join(&name))?.split('\n') {
                if let Some((k, v)) = ln.split_once('=') {
                    kv.insert(k.trim().to_string(), v.trim().to_string());
                }
            }
            if !design.contains_key(&vol) {
                bad_h1.push(format!("V{}（无台账却存在 title.ok）", vol));
                continue;
            }
            let cur = sha_file(&design[&vol].0)?;
            let marked = kv.get("ledger_sha256").cloned().unwrap_or_default();
            if marked != cur {
                let m12 = if marked.is_empty() {
                    "空".to_string()
                } else {
                    marked.chars().take(12).collect()
                };
                let c12: String = cur.chars().take(12).collect();
                bad_h1.push(format!("V{}（hash 不符：标记 {} ≠ 实 {}）", vol, m12, c12));
            }
            let has_appr = appr_rows.iter().any(|a| {
                a.get("kind").map(|s| s == "title").unwrap_or(false)
                    && a.get("vol")
                        .map(|s| s == &format!("V{}", vol))
                        .unwrap_or(false)
            });
            if !has_appr {
                bad_h2.push(format!("V{}", vol));
            }
            let drafts: Vec<&Row> = all_rows
                .iter()
                .filter(|r| r.vol == vol && r.status == "draft")
                .collect();
            if !drafts.is_empty() {
                bad_h3.push(format!("V{}（{} 条仍为 draft）", vol, drafts.len()));
                bad_h3_ids.extend(drafts.iter().map(|r| r.sid.clone()));
            }
        }
    }
    ctx.f(
        "H1",
        "H1 title.ok 的 ledger_sha256 与台账一致",
        bad_h1.clone(),
        format!(
            "不符 {} 处：{}",
            bad_h1.len(),
            if bad_h1.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_h1, 3))
            }
        ),
    );
    ctx.f(
        "H2",
        "H2 每份 title.ok 有 approvals 行",
        bad_h2.clone(),
        format!(
            "缺行 {} 处：{}",
            bad_h2.len(),
            if bad_h2.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_h2, 3))
            }
        ),
    );
    ctx.f_ids(
        "H3",
        "H3 已批卷无 draft 残留",
        bad_h3.clone(),
        format!(
            "残留 {} 卷：{}",
            bad_h3.len(),
            if bad_h3.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_h3, 3))
            }
        ),
        bad_h3_ids,
    );

    // ---------------- I 例外
    let bad_i1: Vec<String> = exc_rows
        .iter()
        .filter(|c| c.len() >= EXC_HDR.len() && !seen.contains_key(&c[0]))
        .map(|c| c[0].clone())
        .collect();
    let bad_i2: Vec<String> = exc_rows
        .iter()
        .filter(|c| {
            c.len() >= EXC_HDR.len() && (!in_list(&EXC_KIND, &c[1]) || !in_list(&EXC_STATUS, &c[4]))
        })
        .map(|c| c[0].clone())
        .collect();
    ctx.f(
        "I1",
        "I1 例外 id 落在台账内",
        bad_i1.clone(),
        format!(
            "悬空 {} 条：{}",
            bad_i1.len(),
            if bad_i1.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_i1, 5))
            }
        ),
    );
    ctx.f(
        "I2",
        "I2 例外 kind／status 枚举",
        bad_i2.clone(),
        format!(
            "非法 {} 条：{}",
            bad_i2.len(),
            if bad_i2.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_i2, 5))
            }
        ),
    );

    // ---------------- J 节题层
    let outp = root
        .join("05-卷册大纲")
        .join("目录")
        .join("data")
        .join("outline.txt");
    if !outp.exists() {
        ctx.rec(
            "J0",
            "J0 节题层判定面（P7-4）",
            Tri::Pass,
            "跳过：outline.txt 不在位（夹具或子集环境）".into(),
            vec![],
            vec![],
            vec![],
            vec![],
        );
        return Ok(ctx.rows);
    }
    let mut j_all: BTreeMap<i32, Vec<(String, String)>> = BTreeMap::new();
    let mut v_no: i32 = 0;
    for s in read_text(&outp)?.split('\n') {
        if let Some(mh) = outline_vol_re().captures(s) {
            v_no = cn_vol(&mh[1]);
            continue;
        }
        if let Some(m) = outline_sec_re().captures(s) {
            if (1..=76).contains(&v_no) {
                j_all
                    .entry(v_no)
                    .or_default()
                    .push((format!("{}.{}", &m[1], &m[2]), m[3].trim().to_string()));
            }
        }
    }
    let mut led_all: BTreeMap<(i32, String), usize> = BTreeMap::new();
    for r in &all_rows {
        let v: i32 = r
            .vol
            .parse()
            .map_err(|_| format!("invalid literal for int() with base 10: '{}'", r.vol))?;
        let k = (v, format!("{}.{}", r.chapter, r.section));
        *led_all.entry(k).or_insert(0) += 1;
    }
    let mut bad_j3: Vec<String> = Vec::new();
    for (v, items) in &j_all {
        for (sn, t) in items {
            let hits: Vec<String> = BANNED_AI
                .iter()
                .filter(|w| t.contains(**w))
                .map(|w| w.to_string())
                .collect();
            if !hits.is_empty() {
                bad_j3.push(format!("V{} {}（{}）", v, sn, join_cn(&hits)));
            }
        }
    }
    ctx.f(
        "J3",
        "J3 节题禁 AI 高频空转词（全 76 卷）",
        bad_j3.clone(),
        format!(
            "命中 {} 处：{}",
            bad_j3.len(),
            if bad_j3.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_j3, 5))
            }
        ),
    );
    let mut info_j3: Vec<String> = Vec::new();
    for (v, items) in &j_all {
        for (sn, t) in items {
            let hits: Vec<String> = REVIEW_AI
                .iter()
                .filter(|w| t.contains(**w))
                .map(|w| w.to_string())
                .collect();
            if !hits.is_empty() {
                info_j3.push(format!("V{} {}（{}）", v, sn, join_cn(&hits)));
            }
        }
    }
    ctx.rec(
        "J3i",
        "J3i 节题 AI 腔词披露（人工复核项，不拦退出码）",
        Tri::Pass,
        format!(
            "命中 {} 处：{}",
            info_j3.len(),
            if info_j3.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&info_j3, 6))
            }
        ),
        vec![],
        vec![],
        vec![],
        info_j3,
    );
    let mut bad_j4: Vec<String> = Vec::new();
    for (v, items) in &j_all {
        let out_keys: BTreeSet<String> = items.iter().map(|(sn, _)| sn.clone()).collect();
        let led_keys: BTreeSet<String> = led_all
            .keys()
            .filter(|k| k.0 == *v)
            .map(|k| k.1.clone())
            .collect();
        for sn in &out_keys {
            if !led_keys.contains(sn) {
                bad_j4.push(format!("V{} {}（台账无族）", v, sn));
            }
        }
        for sn in &led_keys {
            if !out_keys.contains(sn) {
                bad_j4.push(format!("V{} {}（outline 无节）", v, sn));
            }
        }
    }
    ctx.f(
        "J4",
        "J4 节题与台账族双向对位（全 76 卷；夹具未收录卷跳过）",
        bad_j4.clone(),
        format!(
            "失衡 {} 处：{}",
            bad_j4.len(),
            if bad_j4.is_empty() {
                "无".to_string()
            } else {
                join_cn(&head(&bad_j4, 5))
            }
        ),
    );

    let regp = root
        .join("05-卷册大纲")
        .join("映射")
        .join("title-design")
        .join("节题帽注册.tsv");
    struct JReg {
        j1: String,
        wl: BTreeSet<String>,
        j2: String,
        cap: BTreeMap<String, usize>,
    }
    let mut reg: BTreeMap<i32, JReg> = BTreeMap::new();
    let mut reg_err: Vec<String> = Vec::new();
    if !regp.exists() {
        reg_err.push(format!("注册表缺失：{}", regp.display()));
    } else {
        for (i, line) in read_text(&regp)?.split('\n').enumerate() {
            if line.trim().is_empty() {
                continue;
            }
            let ln = i + 1;
            let parts: Vec<&str> = line.split('\t').collect();
            if ln == 1 {
                if parts.len() != 8 || parts[0].trim() != "vol" {
                    reg_err.push("表头不合 schema（第 1 行）".into());
                }
                continue;
            }
            if parts.len() != 8 {
                reg_err.push(format!("第 {} 行列数 {}≠8", ln, parts.len()));
                continue;
            }
            let vv = match vol6_re().captures(parts[0].trim()) {
                Some(c) => c[1].parse::<i32>().unwrap_or(0),
                None => {
                    reg_err.push(format!("第 {} 行卷号非法：{}", ln, parts[0]));
                    continue;
                }
            };
            if reg.contains_key(&vv) {
                reg_err.push(format!("第 {} 行卷号重复：V{:02}", ln, vv));
                continue;
            }
            if (parts[1].trim() != "cap" && parts[1].trim() != "exempt")
                || (parts[3].trim() != "cap" && parts[3].trim() != "exempt")
            {
                reg_err.push(format!("第 {} 行模式非法（须 cap／exempt）", ln));
                continue;
            }
            let mut cap: BTreeMap<String, usize> = BTreeMap::new();
            let mut okc = true;
            for it in parts[4]
                .split('；')
                .map(|x| x.trim())
                .filter(|x| !x.is_empty())
            {
                match cap_item_re().captures(it) {
                    Some(mt) => {
                        cap.insert(mt[1].to_string(), mt[2].parse::<usize>().unwrap_or(0));
                    }
                    None => {
                        reg_err.push(format!("第 {} 行尾簇格式非法：{}", ln, it));
                        okc = false;
                        break;
                    }
                }
            }
            if !okc {
                continue;
            }
            reg.insert(
                vv,
                JReg {
                    j1: parts[1].trim().to_string(),
                    wl: parts[2]
                        .split('；')
                        .map(|x| x.trim().to_string())
                        .filter(|x| !x.is_empty())
                        .collect(),
                    j2: parts[3].trim().to_string(),
                    cap,
                },
            );
        }
    }
    let mut bad_reg = reg_err.clone();
    for vv in j_all.keys() {
        if !reg.contains_key(vv) {
            bad_reg.push(format!("V{} 未注册", vv));
        }
    }

    let mut bad_j1: Vec<String> = Vec::new();
    for (vv, items) in &j_all {
        let r = match reg.get(vv) {
            Some(r) => r,
            None => continue,
        };
        for (sn, t) in items {
            let norm: String = t.chars().filter(|c| !c.is_whitespace()).collect();
            if title_len(&norm) >= 8 {
                continue;
            }
            if r.j1 == "exempt" && r.wl.contains(t) {
                continue;
            }
            let suffix = if r.j1 == "cap" { "" } else { " 未注册" };
            bad_j1.push(format!("V{:02}-{}（{}{}）", vv, sn, t, suffix));
        }
    }
    let mut j1_detail = format!("过短 {} 处", bad_j1.len());
    if !bad_reg.is_empty() {
        j1_detail += &format!(
            "；注册表问题 {} 处（{}）",
            bad_reg.len(),
            bad_reg
                .iter()
                .take(3)
                .cloned()
                .collect::<Vec<_>>()
                .join("；")
        );
    }
    j1_detail += &format!(
        "：{}",
        if bad_j1.is_empty() {
            "无".to_string()
        } else {
            join_cn(&head(&bad_j1, 5))
        }
    );
    let mut bad_j1_all = bad_j1.clone();
    bad_j1_all.extend(bad_reg.iter().cloned());
    ctx.f(
        "J1",
        "J1 节题长度下限 ≥8（逐卷注册：cap／exempt 白名单）",
        bad_j1_all,
        j1_detail,
    );

    let mut bad_j2: Vec<String> = Vec::new();
    for (vv, items) in &j_all {
        let r = match reg.get(vv) {
            Some(r) => r,
            None => continue,
        };
        let mut tails: BTreeMap<String, Vec<String>> = BTreeMap::new();
        for (sn, t) in items {
            let tt: String = t.chars().filter(|c| !c.is_whitespace()).collect();
            if tt.chars().count() >= 2 {
                let tail: String = tt
                    .chars()
                    .rev()
                    .take(2)
                    .collect::<Vec<char>>()
                    .into_iter()
                    .rev()
                    .collect();
                tails.entry(tail).or_default().push(sn.clone());
            }
        }
        for (tail, ids) in &tails {
            let limit = if r.j2 == "exempt" {
                r.cap.get(tail).copied().unwrap_or(4)
            } else {
                4
            };
            if ids.len() > limit {
                bad_j2.push(format!(
                    "V{} 尾“{}”×{}（帽 {}；{}…）",
                    vv,
                    tail,
                    ids.len(),
                    limit,
                    join_cn(&head(ids, 4))
                ));
            }
        }
    }
    ctx.f(
        "J2",
        "J2 节题同尾簇（逐卷注册：默认 ≤4，exempt 按注册计数）",
        bad_j2.clone(),
        format!(
            "超限 {} 处：{}",
            bad_j2.len(),
            if bad_j2.is_empty() {
                "无".to_string()
            } else {
                bad_j2
                    .iter()
                    .take(3)
                    .cloned()
                    .collect::<Vec<_>>()
                    .join("；")
            }
        ),
    );

    Ok(ctx.rows)
}

// ---------------- selftest（复刻 Python cmd_selftest：62 例） ----------------

fn w(p: &Path, s: &str) {
    fs::write(p, s.as_bytes()).unwrap();
}

fn newroot() -> (PathBuf, PathBuf, PathBuf, PathBuf) {
    use std::sync::atomic::{AtomicUsize, Ordering};
    static C: AtomicUsize = AtomicUsize::new(0);
    let n = C.fetch_add(1, Ordering::SeqCst);
    let tmp = std::env::temp_dir().join(format!("atc_{}_{}", std::process::id(), n));
    let base = tmp.join("05-卷册大纲").join("映射");
    let dd = base.join("title-design");
    let ed = base.join("title-evidence");
    let od = dd.join("approved");
    for d in [&dd, &ed, &od, &dd.join("exceptions")] {
        fs::create_dir_all(d).unwrap();
    }
    (tmp, dd, ed, od)
}

fn tab(items: &[&str]) -> String {
    items.join("\t")
}

struct BuildArgs<'a> {
    vol: &'a str,
    titles: &'a [&'a str],
    sources: &'a str,
    orders: Option<&'a [i64]>,
    ok_mode: Option<&'a str>,
    thesis: &'a str,
    status: &'a str,
    secs: Option<&'a [i64]>,
    id_secs: Option<&'a [i64]>,
}

impl<'a> BuildArgs<'a> {
    fn new(vol: &'a str, titles: &'a [&'a str], sources: &'a str) -> Self {
        BuildArgs {
            vol,
            titles,
            sources,
            orders: None,
            ok_mode: None,
            thesis: "本小节论证一个可命名的论题",
            status: "final",
            secs: None,
            id_secs: None,
        }
    }
}

fn build(a: BuildArgs<'_>) -> PathBuf {
    let (tmp, dd, ed, od) = newroot();
    let n = a.titles.len();
    let secs: Vec<i64> = a.secs.map(|v| v.to_vec()).unwrap_or_else(|| vec![1; n]);
    let id_secs: Vec<i64> = a
        .id_secs
        .map(|v| v.to_vec())
        .unwrap_or_else(|| secs.clone());
    let mut lines: Vec<String> = vec![tab(&DESIGN_HDR)];
    for (i, t) in a.titles.iter().enumerate() {
        let o = a.orders.map(|v| v[i]).unwrap_or((i + 1) as i64);
        let n_src = a
            .sources
            .split(';')
            .filter(|x| !x.trim().is_empty())
            .count();
        let sid = format!("V{}.1.{}.{}", a.vol, id_secs[i], i + 1);
        lines.push(tab(&[
            &sid,
            a.vol,
            "1",
            &secs[i].to_string(),
            t,
            a.thesis,
            &o.to_string(),
            &n_src.to_string(),
            a.sources,
            a.status,
        ]));
    }
    let ledger = dd.join(format!("V{}.tsv", a.vol));
    w(&ledger, &(lines.join("\n") + "\n"));

    let mut ev: Vec<String> = vec![tab(&EVID_HDR)];
    for (i, idsec) in id_secs.iter().enumerate().take(n) {
        let sid = format!("V{}.1.{}.{}", a.vol, idsec, i + 1);
        ev.push(tab(&[
            &sid,
            "q",
            "https://example.org",
            "史料",
            "A",
            "2026-10-29",
            "引文",
            "none",
        ]));
    }
    w(&ed.join(format!("V{}.tsv", a.vol)), &(ev.join("\n") + "\n"));

    let appr = dd.join("approvals.tsv");
    let okp = od.join(format!("V{}.title.ok", a.vol));
    match a.ok_mode {
        Some("good") | Some("noappr") => {
            let mut body = tab(&APPR_HDR) + "\n";
            if a.ok_mode == Some("good") {
                body += &(tab(&[
                    "title",
                    &format!("V{}", a.vol),
                    &n.to_string(),
                    &sha_file(&ledger).unwrap(),
                    "ykla",
                    "2026-10-29",
                    "首轮",
                ]) + "\n");
            }
            w(&appr, &body);
            w(
                &okp,
                &format!(
                    "kind=title\nvol=V{}\ntitle_count={}\nledger_sha256={}\napproved_by=ykla\napproved_at=2026-10-29\n",
                    a.vol,
                    n,
                    sha_file(&ledger).unwrap()
                ),
            );
        }
        Some("badhash") => {
            w(&appr, &(tab(&APPR_HDR) + "\n"));
            w(
                &okp,
                &format!(
                    "kind=title\nvol=V{}\ntitle_count={}\nledger_sha256={}\napproved_by=ykla\napproved_at=2026-10-29\n",
                    a.vol,
                    n,
                    "0".repeat(64)
                ),
            );
        }
        _ => {
            w(&appr, &(tab(&APPR_HDR) + "\n"));
        }
    }
    tmp
}

fn got(rows: &[Check], code: &str) -> bool {
    rows.iter().any(|c| c.code == code && c.ok == Tri::Fail)
}

fn n_fail(rows: &[Check]) -> usize {
    rows.iter().filter(|c| c.ok == Tri::Fail).count()
}

fn run_ok(root: &Path) -> Vec<Check> {
    run_gate(root, None).unwrap()
}

fn expect(
    cases: &mut Vec<(String, bool, String)>,
    label: &str,
    code: &str,
    titles: &[&str],
    sources: &str,
) {
    let t2 = build(BuildArgs::new("02", titles, sources));
    let rows = run_ok(&t2);
    let hit = got(&rows, code);
    cases.push((label.to_string(), hit, format!("期望命中 {code}")));
}

fn rreg(troot: &Path, rows: &[&[&str]]) {
    let rd = troot.join("05-卷册大纲/映射/title-design");
    let mut s = tab(&RETITLE_HDR) + "\n";
    for r in rows {
        s += &(tab(r) + "\n");
    }
    w(&rd.join(RETITLE_REG), &s);
}

fn write_jreg(troot: &Path, row: &str) {
    let rd = troot.join("05-卷册大纲/映射/title-design");
    fs::create_dir_all(&rd).unwrap();
    w(
        &rd.join("节题帽注册.tsv"),
        &("vol\tJ1_mode\tJ1_exceptions\tJ2_mode\tJ2_exceptions\tbasis\tdecided_by\tdecided_date\n"
            .to_string()
            + row
            + "\n"),
    );
}

fn write_c8b_reg(troot: &Path, row: &str) {
    let rd = troot.join("05-卷册大纲/映射/title-design");
    fs::create_dir_all(&rd).unwrap();
    w(
        &rd.join("小节尾簇注册.tsv"),
        &("vol\tmode\texceptions\tbasis\tdecided_by\tdecided_date\n".to_string() + row + "\n"),
    );
}

fn write_outline(troot: &Path, body: &str) {
    let od = troot.join("05-卷册大纲/目录/data");
    fs::create_dir_all(&od).unwrap();
    w(&od.join("outline.txt"), body);
}

fn selftest_impl() -> i32 {
    let good = [
        "自动计算的观念源流",
        "差分机与通用计算的分离",
        "形式化纲领的边界",
    ];
    let mut cases: Vec<(String, bool, String)> = Vec::new();

    // 正例
    let t = build(BuildArgs {
        vol: "01",
        titles: &good,
        sources: "史料;联网;目录;规则",
        orders: None,
        ok_mode: Some("good"),
        thesis: "本小节论证一个可命名的论题",
        status: "final",
        secs: None,
        id_secs: None,
    });
    let rows = run_ok(&t);
    let nf = n_fail(&rows);
    cases.push((
        "正例（全合规，期望零 FAIL）".into(),
        nf == 0,
        format!("FAIL={nf}"),
    ));

    // 反例组
    expect(
        &mut cases,
        "反例 B2 日期起头",
        "B2",
        &["1975 年 UNIX 的分裂", good[1], good[2]],
        "史料;联网",
    );
    expect(
        &mut cases,
        "反例 B3 转述动词",
        "B3",
        &["宣布 X 的合并", good[1], good[2]],
        "史料;联网",
    );
    expect(
        &mut cases,
        "反例 B4 纯版本号",
        "B4",
        &["2.6.19-rc2", good[1], good[2]],
        "史料;联网",
    );
    expect(
        &mut cases,
        "反例 B5 工序词",
        "B5",
        &["待定的技术路线", good[1], good[2]],
        "史料;联网",
    );
    expect(
        &mut cases,
        "反例 B6 超 40 字",
        "B6",
        &[
            "这是一条被刻意写得非常非常长的小节标题用于验证四十字硬上限是否真的会被门禁拦下并报错",
            good[1],
            good[2],
        ],
        "史料;联网",
    );
    expect(
        &mut cases,
        "反例 C2 ASCII 直引号",
        "C2",
        &["\"自由\"的两种含义", good[1], good[2]],
        "史料;联网",
    );
    expect(
        &mut cases,
        "反例 C7 谱系禁词",
        "C7",
        &["Unix 谱系的分岔", good[1], good[2]],
        "史料;联网",
    );
    expect(
        &mut cases,
        "反例 C8a AI 空转词",
        "C8a",
        &["系统架构的赋能设计", good[1], good[2]],
        "史料;联网",
    );
    expect(
        &mut cases,
        "反例 C8b 同尾簇超限",
        "C8b",
        &[
            "管道机制的引入过程",
            "文件系统的形成过程",
            "命令解释的演化过程",
            "编程风格的定型过程",
        ],
        "史料;联网",
    );
    expect(
        &mut cases,
        "反例 C8c 三重“的”",
        "C8c",
        &["系统的状态的管理的统一", good[1], good[2]],
        "史料;联网",
    );
    expect(
        &mut cases,
        "反例 F2 专名题仅 2 源",
        "F2",
        &["TCP/IP 的移植", "内核接口的约定", "许可安排的演变"],
        "史料;联网",
    );
    expect(&mut cases, "反例 F3 单源题", "F3", &good, "史料");
    expect(
        &mut cases,
        "反例 G1 同节重复",
        "G1",
        &[good[0], good[0], good[2]],
        "史料;联网",
    );

    // H1
    let t = build(BuildArgs {
        ok_mode: Some("badhash"),
        ..BuildArgs::new("02", &good, "史料;联网")
    });
    let r2 = run_ok(&t);
    cases.push((
        "反例 H1 title.ok hash 不符".into(),
        got(&r2, "H1"),
        "期望命中 H1".into(),
    ));

    // A2
    let t = build(BuildArgs {
        id_secs: Some(&[2, 1, 1]),
        ..BuildArgs::new("02", &good, "史料;联网")
    });
    let r2 = run_ok(&t);
    cases.push((
        "反例 A2 id 与 section 不对位".into(),
        got(&r2, "A2"),
        "期望命中 A2".into(),
    ));

    // A3
    let t = build(BuildArgs {
        orders: Some(&[1, 3, 4]),
        ..BuildArgs::new("02", &good, "史料;联网")
    });
    let r2 = run_ok(&t);
    cases.push((
        "反例 A3 order 有洞".into(),
        got(&r2, "A3"),
        "期望命中 A3".into(),
    ));

    // D1
    let t = build(BuildArgs {
        thesis: "",
        ..BuildArgs::new("02", &good, "史料;联网")
    });
    let r2 = run_ok(&t);
    cases.push((
        "反例 D1 thesis 为空".into(),
        got(&r2, "D1"),
        "期望命中 D1".into(),
    ));

    // G2
    let t = build(BuildArgs {
        secs: Some(&[1, 1, 2]),
        ..BuildArgs::new("02", &[good[0], good[1], good[0]], "史料;联网")
    });
    let r2 = run_ok(&t);
    cases.push((
        "反例 G2 同卷跨节重名".into(),
        got(&r2, "G2"),
        "期望命中 G2".into(),
    ));

    // H2
    let t = build(BuildArgs {
        ok_mode: Some("noappr"),
        ..BuildArgs::new("02", &good, "史料;联网")
    });
    let r2 = run_ok(&t);
    cases.push((
        "反例 H2 有 title.ok 无 approvals 行".into(),
        got(&r2, "H2"),
        "期望命中 H2".into(),
    ));

    // H3
    let t = build(BuildArgs {
        ok_mode: Some("good"),
        status: "draft",
        ..BuildArgs::new("02", &good, "史料;联网")
    });
    let r2 = run_ok(&t);
    cases.push((
        "反例 H3 已批卷残留 draft".into(),
        got(&r2, "H3"),
        "期望命中 H3".into(),
    ));

    // ---- 2026-11-04 增补
    let long_t = "从早期分时系统到个人工作站的终端设备演进过程及其影响";
    let src3 = "史料;联网;目录";

    let t2 = build(BuildArgs::new(
        "22",
        &["1975 年 UNIX 的分裂", long_t, good[2]],
        src3,
    ));
    let r2 = run_ok(&t2);
    let d3rows: Vec<&Check> = r2.iter().filter(|c| c.code == "D3").collect();
    let ok_d3 = d3rows.len() == 1
        && d3rows[0].ok == Tri::Exempt
        && d3rows[0].detail.contains("2026-11-02")
        && got(&r2, "B2");
    cases.push((
        "D3 豁免命中（V22 极差超限标 EXEMPT，B2 照判不外溢）".into(),
        ok_d3,
        "期望 D3=EXEMPT 且 B2 FAIL".into(),
    ));

    let t2 = build(BuildArgs::new("62", &[long_t, good[1], good[2]], src3));
    let r2 = run_ok(&t2);
    cases.push((
        "D3 豁免不命中（V62 极差超限照判 FAIL）".into(),
        got(&r2, "D3"),
        "期望命中 D3".into(),
    ));

    let t2 = build(BuildArgs::new(
        "02",
        &["路径里的 \\ 与转义", good[1], good[2]],
        src3,
    ));
    let r2 = run_ok(&t2);
    let ok_c9 = got(&r2, "C9") && r2.iter().all(|c| c.code != "C4");
    cases.push((
        "反例 C9 反斜杠（原 C4 重编，C4 码不再存在）".into(),
        ok_c9,
        "期望命中 C9 且无 C4".into(),
    ));

    for (label, tt) in [
        ("黄金时代", "UNIX 的黄金时代"),
        ("飞跃", "性能的飞跃与代价"),
        ("正统", "UNIX 的正统之争"),
        ("主流＋支流", "主流与支流的分野"),
        ("成败", "版本迁移的成败得失"),
        ("历史必然（词组）", "开放标准的历史必然"),
        ("必然趋势（词组）", "标准化推进的必然趋势"),
        ("劳动", "劳动与贡献的区分"),
        ("雇佣", "雇佣关系的项目史"),
        ("资本", "资本与贡献的区分"),
    ] {
        expect(
            &mut cases,
            &format!("反例 C7 {label}"),
            "C7",
            &[tt, good[1], good[2]],
            src3,
        );
    }

    let t = build(BuildArgs::new(
        "03",
        &["偶然性与必然性：早期分时的两条路线", good[1], good[2]],
        src3,
    ));
    let rows = run_ok(&t);
    let nf = n_fail(&rows);
    cases.push((
        "C7 正例：偶然性与必然性（辩证合法，零 FAIL）".into(),
        nf == 0,
        format!("FAIL={nf}"),
    ));

    for (label, tt) in [
        ("构建失败", "构建失败的分类表"),
        ("装载失败", "装载失败的处置规程"),
        ("构建的失败（带“的”）", "Port 构建的失败"),
        ("校验失败", "校验失败的处理法"),
        ("失败监测（技术对象在后）", "tinderbox 的失败监测"),
    ] {
        let t = build(BuildArgs::new("07", &[tt, good[1], good[2]], src3));
        let rows = run_ok(&t);
        let nf = n_fail(&rows);
        cases.push((
            format!("C7 正例：技术义「{label}」零 FAIL"),
            nf == 0,
            format!("FAIL={nf}"),
        ));
    }
    expect(
        &mut cases,
        "反例 C7 评价义失败（非技术语境仍拦）",
        "C7",
        &["失败项目的归档与记述", good[1], good[2]],
        src3,
    );

    expect(
        &mut cases,
        "反例 B7 全角括号内 ASCII 连字符",
        "B7",
        &["网络栈的重构（1980-2026）", good[1], good[2]],
        src3,
    );
    expect(
        &mut cases,
        "反例 B7 全角括号内 U+2013",
        "B7",
        &["网络栈的重构（1980\u{2013}2026）", good[1], good[2]],
        src3,
    );

    let t = build(BuildArgs::new(
        "04",
        &["网络栈的重构（1980—2026）", good[1], good[2]],
        src3,
    ));
    let rows = run_ok(&t);
    let nf = n_fail(&rows);
    cases.push((
        "B7 正例：U+2014 正形（零 FAIL）".into(),
        nf == 0,
        format!("FAIL={nf}"),
    ));

    // collect 逐题命中
    let t2 = build(BuildArgs::new(
        "05",
        &["Unix 谱系的分岔", good[1], good[2]],
        src3,
    ));
    let mut col: BTreeMap<String, Ind> = BTreeMap::new();
    run_gate(&t2, Some(&mut col)).unwrap();
    let ok_json = col
        .get("C7")
        .map(|i| {
            i.ok == Tri::Fail
                && i.title_ids.iter().cloned().collect::<Vec<_>>() == vec!["V05.1.1.1".to_string()]
        })
        .unwrap_or(false);
    cases.push((
        "collect 逐题命中（C7 title_ids 精确到题）".into(),
        ok_json,
        "期望 V05.1.1.1".into(),
    ));

    // 例外台账扩展两列兼容
    let t3 = build(BuildArgs::new("06", &good, src3));
    let exdir = t3.join("05-卷册大纲/映射/title-design/exceptions");
    fs::create_dir_all(&exdir).unwrap();
    let mut exc_hdr = EXC_HDR.to_vec();
    exc_hdr.extend(EXC_HDR_EXT.iter().copied());
    w(
        &exdir.join("V06.tsv"),
        &(tab(&exc_hdr)
            + "\n"
            + &tab(&[
                "V06.1.1.1",
                "corpus_gap",
                "无史料",
                "改题",
                "open",
                "2026-10-29",
                "git",
            ])
            + "\n"),
    );
    let mut empty: BTreeMap<String, Ind> = BTreeMap::new();
    let ok_exc = match run_gate(&t3, Some(&mut empty)) {
        Ok(r3) => {
            r3.iter()
                .any(|c| c.code == "I2" && c.detail.starts_with("非法 0"))
                && r3
                    .iter()
                    .any(|c| c.code == "D4" && c.detail.contains("例外台账共 1 条"))
        }
        Err(_) => false,
    };
    cases.push((
        "例外台账扩展两列兼容（registered_date／date_src 不判 schema 违约）".into(),
        ok_exc,
        "期望 I2 非法 0 且例外行数计入 1".into(),
    ));

    // ---- 2026-11-19 增补：C8d／C8e 注册表三态
    let de_titles = [
        "创始者名单的早期在场",
        "移植进展的硬件依赖",
        "分叉前夜的补丁分歧",
        "早期记录的邮件基座",
        "承接卷的年代界标",
        "许可文本的传抄网络",
        "会议演示的现场反应",
        "用户名册的登记缺口",
        "合同文本的交付边界",
        "报告封面的编号序列",
        "许可协定与授权实践",
    ];
    let t2 = build(BuildArgs::new("61", &de_titles, src3));
    rreg(&t2, &[&["61", "drafted", "", "2026-11-19", ""]]);
    let r2 = run_ok(&t2);
    cases.push((
        "C8d 重拟卷硬拦（V61 drafted 的题 90.9%）".into(),
        got(&r2, "C8d"),
        "期望命中 C8d".into(),
    ));

    let band_titles = [
        "提交者名录与权责",
        "邮件基座与拼接复原",
        "补丁质量与合入门槛",
        "硬件捐赠与移植节奏",
        "许可文本与传抄网络",
        "演示现场与用户反应",
        "名册登记与缺口披露",
        "交付边界与合同文本",
        "编号序列与封面版式",
        "年表界标与承接范围",
        long_t,
    ];
    let t2 = build(BuildArgs::new("62", &band_titles, src3));
    rreg(&t2, &[&["62", "drafted", "", "2026-11-19", ""]]);
    let r2 = run_ok(&t2);
    let ok_c8e = got(&r2, "C8e") && r2.iter().all(|c| c.code != "C8d" || c.ok != Tri::Fail);
    cases.push((
        "C8e 重拟卷硬拦（V62 drafted 8—12 字题 90.9%，C8d 不误报）".into(),
        ok_c8e,
        "期望命中 C8e 且 C8d 达标".into(),
    ));

    let t2 = build(BuildArgs::new("62", &band_titles, src3));
    let r2 = run_ok(&t2);
    let ok_pen = r2
        .iter()
        .all(|c| !(c.code == "C8d" || c.code == "C8e") || c.ok != Tri::Fail);
    cases.push((
        "C8d／C8e pending 只披露（V62 未登记不拦）".into(),
        ok_pen,
        "期望两判据均不 FAIL".into(),
    ));

    let ok_titles = [
        "许可文本的传抄网络",
        "提交者名录与权责",
        "从早期分时系统到个人工作站",
        "邮件基座与拼接复原",
        "补丁质量与合入门槛的争论经过",
    ];
    let t2 = build(BuildArgs::new("63", &ok_titles, src3));
    rreg(&t2, &[&["V63", "drafted", "", "2026-11-19", ""]]);
    let rows = run_ok(&t2);
    let nf = n_fail(&rows);
    cases.push((
        "C8d／C8e 达标卷（V63 drafted，的 40%／带外 40%，零 FAIL）".into(),
        nf == 0,
        format!("FAIL={nf}"),
    ));

    // ---- J 组
    let j_titles = [
        "编程之夏的创立动机与首届组织",
        "津贴制度与付费开源的起点记述",
        "选拔机制的多口径对照",
        "批评诸线的对勘与辩护",
    ];
    let t_j = build(BuildArgs {
        secs: Some(&[1, 2, 3, 4]),
        ..BuildArgs::new("68", &j_titles, src3)
    });
    write_outline(
        &t_j,
        "# 第六十八卷 编程之夏（2005—2026）\n\
         - 1.1 编程之夏的创立动机与首届组织\n\
         - 1.2 津贴制度与付费开源的起点记述\n\
         - 1.3 选拔机制的多口径对照\n\
         - 1.4 批评诸线的对勘与辩护\n\
         - 1.5 短题\n\
         - 1.6 赋能闭环的设计\n\
         - 1.7 管道机制的形成过程\n\
         - 1.8 文件系统的形成过程\n\
         - 1.9 命令解释的形成过程\n\
         - 1.10 编程风格的形成过程\n\
         - 1.11 网络栈的形成过程\n\
         - 1.12 孤儿节的样式\n",
    );
    write_jreg(&t_j, "V68\tcap\t\tcap\t\t夹具：硬帽\t夹具\t2026-11-05");
    let rj = run_ok(&t_j);
    let jok = |code: &str, want: Tri| -> bool {
        rj.iter().any(|c| c.code == code) && rj.iter().all(|c| c.code != code || c.ok == want)
    };
    cases.push((
        "J1 节题长度下限命中（1.5 过短）".into(),
        jok("J1", Tri::Fail)
            && rj
                .iter()
                .any(|c| c.code == "J1" && c.detail.contains("1.5")),
        "期望 FAIL 且涉 1.5".into(),
    ));
    cases.push((
        "J2 节题同尾簇超限（过程×5）".into(),
        jok("J2", Tri::Fail) && rj.iter().any(|c| c.code == "J2" && c.detail.contains("×5")),
        "期望 FAIL 且计 ×5".into(),
    ));
    cases.push((
        "J3 节题禁 AI 词命中（1.6 赋能／闭环）".into(),
        jok("J3", Tri::Fail)
            && rj
                .iter()
                .any(|c| c.code == "J3" && c.detail.contains("赋能")),
        "期望 FAIL 且点名赋能".into(),
    ));
    cases.push((
        "J4 孤立节（1.5—1.11 台账无族）".into(),
        jok("J4", Tri::Fail)
            && rj
                .iter()
                .any(|c| c.code == "J4" && c.detail.contains("台账无族")),
        "期望 FAIL 且台账无族".into(),
    ));

    let t_j2 = build(BuildArgs {
        secs: Some(&[1, 2, 3, 4]),
        ..BuildArgs::new("68", &j_titles, src3)
    });
    write_outline(
        &t_j2,
        "# 第六十八卷 编程之夏（2005—2026）\n\
         - 1.1 编程之夏的创立动机与首届组织\n\
         - 1.2 津贴制度与付费开源的起点记述\n\
         - 1.3 选拔机制的多口径对照\n\
         - 1.4 批评诸线的对勘与辩护\n",
    );
    write_jreg(&t_j2, "V68\tcap\t\tcap\t\t夹具：硬帽\t夹具\t2026-11-05");
    let rj2 = run_ok(&t_j2);
    let bad_j: Vec<&str> = rj2
        .iter()
        .filter(|c| c.code.starts_with('J') && c.ok != Tri::Pass)
        .map(|c| c.code.as_str())
        .collect();
    cases.push((
        "J 组干净正形（对位四行零 FAIL）".into(),
        bad_j.is_empty(),
        if bad_j.is_empty() {
            "J1–J4 全过".into()
        } else {
            format!("未过：{}", bad_j.join("、"))
        },
    ));

    let t_j3 = build(BuildArgs {
        secs: Some(&[1, 2, 3, 4]),
        ..BuildArgs::new("68", &j_titles, src3)
    });
    write_outline(
        &t_j3,
        "# 第六十八卷 编程之夏（2005—2026）\n\
         - 1.1 编程之夏的创立动机与首届组织\n\
         - 1.2 短题甲\n\
         - 1.3 短题乙\n\
         - 1.4 短题丙\n\
         - 1.5 管道机制的形成过程\n\
         - 1.6 文件系统的形成过程\n\
         - 1.7 命令解释的形成过程\n\
         - 1.8 编程风格的形成过程\n\
         - 1.9 网络栈的形成过程\n\
         - 1.10 内核接口的形成过程\n",
    );
    write_jreg(
        &t_j3,
        "V68\texempt\t短题甲；短题乙\texempt\t过程×5\t夹具：豁免注册\t夹具\t2026-11-05",
    );
    let rj3 = run_ok(&t_j3);
    let j1det: Vec<&str> = rj3
        .iter()
        .filter(|c| c.code == "J1")
        .map(|c| c.detail.as_str())
        .collect();
    let j2det: Vec<&str> = rj3
        .iter()
        .filter(|c| c.code == "J2")
        .map(|c| c.detail.as_str())
        .collect();
    cases.push((
        "J1 注册豁免：已注册短题放行、未注册短题拦截（仅 1.4）".into(),
        got(&rj3, "J1")
            && j1det
                .iter()
                .any(|d| d.contains("1.4") && !d.contains("1.2")),
        "期望 FAIL 且仅点名 1.4".into(),
    ));
    cases.push((
        "J2 注册豁免：注册 ×5 封顶、超注册 ×6 拦截".into(),
        got(&rj3, "J2") && j2det.iter().any(|d| d.contains("×6")),
        "期望 FAIL 且计 ×6".into(),
    ));

    // ---- 2026-11-19 三判据
    let t_q = build(BuildArgs::new(
        "11",
        &[
            "同源代码如何扩散？",
            "补丁积压的临界状态",
            "协调人接手的时序",
        ],
        "史料;联网",
    ));
    let r_q = run_ok(&t_q);
    cases.push((
        "B1 问句收尾放行（全角问号收尾不判非名词短语，2026-11-19 令）".into(),
        !got(&r_q, "B1"),
        "期望 B1 零 FAIL".into(),
    ));

    let t_b7 = build(BuildArgs::new(
        "12",
        &["档案只记发言者", "补丁积压的临界状态", "协调人接手的时序"],
        "史料;联网",
    ));
    let r_b7 = run_ok(&t_b7);
    cases.push((
        "B6 下限 6 字放行（七字短题不判越界）".into(),
        !got(&r_b7, "B6"),
        "期望 B6 零 FAIL".into(),
    ));
    let len_sample = "4.3BSD-Reno 作为 4.4BSD 中场测试发行的定位";
    cases.push((
        "长度口径：英文单词算 1、空格标点数字不计（2026-12-13 令）".into(),
        title_len(len_sample) == 13,
        format!("got {}", title_len(len_sample)),
    ));
    let t_b5 = build(BuildArgs::new(
        "13",
        &["档案只记发", "补丁积压的临界状态", "协调人接手的时序"],
        "史料;联网",
    ));
    let r_b5 = run_ok(&t_b5);
    cases.push((
        "B6 五字题照拦".into(),
        got(&r_b5, "B6"),
        "期望命中 B6".into(),
    ));

    let c8b_tails = [
        "发行带断代的归属边界",
        "源码比对的同源边界",
        "归档范围的取舍边界",
        "争议并陈的叙述边界",
    ];
    let t_c8 = build(BuildArgs::new("14", &c8b_tails, "史料;联网"));
    write_c8b_reg(
        &t_c8,
        "V14\texempt\t边界×4\t夹具：注册放行\t夹具\t2026-11-19",
    );
    let r_c8 = run_ok(&t_c8);
    cases.push((
        "C8b 逐卷注册放行（注册边界×4 不拦，2026-11-19 令）".into(),
        !got(&r_c8, "C8b"),
        "期望 C8b 零 FAIL".into(),
    ));
    let t_c8b = build(BuildArgs::new("14", &c8b_tails, "史料;联网"));
    write_c8b_reg(
        &t_c8b,
        "V14\texempt\t边界×3\t夹具：注册顶破上限\t夹具\t2026-11-19",
    );
    let r_c8b = run_ok(&t_c8b);
    cases.push((
        "C8b 顶破注册上限照拦（注册 3／实测 4）".into(),
        got(&r_c8b, "C8b"),
        "期望命中 C8b".into(),
    ));

    let bad: Vec<&(String, bool, String)> = cases.iter().filter(|c| !c.1).collect();
    for (label, ok, detail) in &cases {
        println!(
            "  [{}] {}（{}）",
            if *ok { "PASS" } else { "FAIL" },
            label,
            detail
        );
    }
    println!("{}", "-".repeat(78));
    println!("  selftest：{} 例，未达预期 {} 例", cases.len(), bad.len());
    if bad.is_empty() { 0 } else { 1 }
}
