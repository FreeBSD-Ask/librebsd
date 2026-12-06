//! `dbtool audit-engineering-practice` —— 第二十九件门禁：工程实践基线（替代 audit_engineering_practice.py）。
//!
//! 对象：ADR 必填字段与编号、技术债表、模板接线、规则登记与门禁接线、流程规则分册索引（E7/E7b）、
//! 意图确证接线（E8）、角色卡与技能模板（E11）、标准化文献先行阅读（E13）、缺口文件自反性声明（E14）。
//!
//! 判据：E1—E14（E7b 为总索引多重集校验）。用法：
//!   dbtool audit-engineering-practice          # 0 通过 / 1 不通过
//!   dbtool audit-engineering-practice --selftest  # 判据非空自检（正样本 + 26 项负向夹具）
//!   dbtool audit-engineering-practice --list      # 打印检查对象
//!
//! 依赖：regex、serde_json、chrono（均已在工作区依赖内）；无 unsafe。

use anyhow::Result;
use regex::Regex;
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet};
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

const ADR_FIELDS: [&str; 12] = [
    "形式",
    "矛盾",
    "正面",
    "负面",
    "承担者",
    "过去依据",
    "现在依据",
    "将来失效条件",
    "0 信任校验",
    "自由影响",
    "安全和解",
    "复审触发",
];
const DEBT_COLUMNS: [&str; 8] = [
    "ID",
    "描述",
    "来源",
    "影响",
    "承担者",
    "偿还条件",
    "复审日期或触发",
    "状态",
];
const DEBT_STATUS: [&str; 5] = ["未偿还", "偿还中", "已偿还", "条件失效", "已豁免"];
const BAD_OWNERS: [&str; 7] = ["", "待定", "后续补", "TBD", "无", "项目组", "以后"];
const INTENT_KEYS: [&str; 6] = [
    "用户原话",
    "目标",
    "非目标",
    "验收判据",
    "手段自由度",
    "未知",
];
const FLOW_INTENT_KEYS: [&str; 3] = ["全任务适用", "档 A", "档 B"];
const STD_KEYS: [&str; 5] = ["知难行易", "启发式阅读", "吃透", "落地", "失效条件"];

// 脚本名接线常量：退役前为 .py，退役时连同 cmd_readme／gate_registry 一并切至 .rs。
const SCRIPT_REF: &str = "audit_engineering_practice.rs";

struct Paths {
    rule_dir: PathBuf,
    rule: PathBuf,
    rule_readme: PathBuf,
    flow: PathBuf,
    flow_dir: PathBuf,
    cmd_readme: PathBuf,
    registry: PathBuf,
    agents: PathBuf,
    gov: PathBuf,
    adr_dir: PathBuf,
    index: PathBuf,
    debt: PathBuf,
    templates: PathBuf,
    doctrine: PathBuf,
    doctrine10: PathBuf,
    doctrine_readme: PathBuf,
    templ_i: PathBuf,
}

fn paths(root: &Path) -> Paths {
    let rule_dir = root.join("00-编纂规则与格式规范").join("01-规则");
    let gov = root.join("01-项目管理").join("02-工程决策与技术债");
    let t13 = root.join("13-软件工程");
    let tpl = root
        .join("00-编纂规则与格式规范")
        .join("02-操作手册")
        .join("14-工程实践模板");
    Paths {
        rule_dir: rule_dir.clone(),
        rule: rule_dir.join("工程实践规则.md"),
        rule_readme: rule_dir.join("README.md"),
        flow: rule_dir.join("流程规则.md"),
        flow_dir: rule_dir.join("流程规则"),
        cmd_readme: rule_dir.join("脚本与命令").join("README.md"),
        registry: rule_dir
            .join("脚本与命令")
            .join("rust")
            .join("crates")
            .join("dbtool")
            .join("src")
            .join("gate_registry.rs"),
        agents: root.join("AGENTS.md"),
        gov: gov.clone(),
        adr_dir: gov.join("ADR"),
        index: gov.join("index.md"),
        debt: gov.join("技术债登记.md"),
        templates: tpl.clone(),
        doctrine: t13.join("08-intent-first.md"),
        doctrine10: t13.join("10-standards-first.md"),
        doctrine_readme: t13.join("README.md"),
        templ_i: tpl.join("模板I-批次提交核对清单.md"),
    }
}

/// 读文本，OSError／不可读回退空串；UTF-8 无效字节以 U+FFFD 替换（等价 Python errors="replace"）。
fn read(path: &Path) -> String {
    match std::fs::read(path) {
        Ok(b) => String::from_utf8_lossy(&b).into_owned(),
        Err(_) => String::new(),
    }
}

fn has_field(text: &str, label: &str) -> bool {
    let pat = format!(
        "(?m)^\\s*(?:#{{1,6}}\\s*)?(?:[-*]\\s*)?(?:\\d+[.、]\\s*)?(?:\\*\\*)?{}(?:\\*\\*)?\\s*(?:[：:]|$)",
        regex::escape(label)
    );
    match Regex::new(&pat) {
        Ok(re) => re.is_match(text),
        Err(_) => false,
    }
}

/// ADR 编号匹配 `^ADR-(\d{4})-`。
fn adr_num(name: &str) -> Option<String> {
    let re = Regex::new(r"^ADR-(\d{4})-").unwrap();
    re.captures(name)
        .and_then(|c| c.get(1).map(|m| m.as_str().to_string()))
}

fn adr_files(adr_dir: &Path) -> Vec<PathBuf> {
    if !adr_dir.is_dir() {
        return vec![];
    }
    let mut v: Vec<PathBuf> = std::fs::read_dir(adr_dir)
        .into_iter()
        .flatten()
        .flatten()
        .map(|e| e.path())
        .filter(|p| {
            p.file_name()
                .and_then(|n| n.to_str())
                .map(|n| n.starts_with("ADR-") && n.ends_with(".md"))
                .unwrap_or(false)
        })
        .collect();
    v.sort();
    v
}

/// 技术债表解析：返回 (header, rows, error)。
fn parse_debt(text: &str) -> (Vec<String>, Vec<Vec<String>>, Option<String>) {
    let sep_re = Regex::new(r"^:?-+:?$").unwrap();
    let lines: Vec<&str> = text.lines().collect();
    let mut header_idx: Option<usize> = None;
    for (i, line) in lines.iter().enumerate() {
        let t = line.trim();
        if t.starts_with('|') && t.contains("ID") && t.contains("描述") && t.contains("承担者")
        {
            header_idx = Some(i);
            break;
        }
    }
    let hi = match header_idx {
        Some(i) => i,
        None => {
            return (
                vec![],
                vec![],
                Some("未找到技术债表头（需含 ID／描述／承担者）".to_string()),
            );
        }
    };
    let strip_cells = |s: &str| -> Vec<String> {
        s.trim()
            .trim_matches('|')
            .split('|')
            .map(|c| c.trim().to_string())
            .collect()
    };
    let header = strip_cells(lines[hi]);
    let mut rows: Vec<Vec<String>> = Vec::new();
    for line in lines.iter().skip(hi + 1) {
        if !line.trim().starts_with('|') {
            break;
        }
        let cells = strip_cells(line);
        if cells.iter().all(|c| sep_re.is_match(c)) {
            continue;
        }
        rows.push(cells);
    }
    (header, rows, None)
}

fn review_date(text: &str) -> Option<String> {
    let re = Regex::new(r"复审日期(?:\*\*)?\s*[：:]\s*(\d{4}-\d{2}-\d{2})").unwrap();
    re.captures(text)
        .and_then(|c| c.get(1).map(|m| m.as_str().to_string()))
}

fn flow_row_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"(?m)^\|\s*\[[^\]]*\]\(([^)]+)\)\s*\|\s*(.+?)\s*\|\s*$").unwrap())
}

fn flow_part_re() -> &'static Regex {
    static R: OnceLock<Regex> = OnceLock::new();
    R.get_or_init(|| Regex::new(r"^\d\d-.+\.md$").unwrap())
}

/// 分册文件清单（NN≠00，匹配 `^\d\d-.+\.md$`），按文件名排序。
fn flow_part_files(flow_dir: &Path) -> Vec<PathBuf> {
    let mut out = vec![];
    if !flow_dir.is_dir() {
        return out;
    }
    let re = flow_part_re();
    let mut v: Vec<PathBuf> = std::fs::read_dir(flow_dir)
        .into_iter()
        .flatten()
        .flatten()
        .map(|e| e.path())
        .filter(|p| {
            p.file_name()
                .and_then(|n| n.to_str())
                .map(|n| re.is_match(n) && !n.starts_with("00-"))
                .unwrap_or(false)
        })
        .collect();
    v.sort();
    out.append(&mut v);
    out
}

/// 分册 H2 清单 {分册文件名: [H2, ...]}（保持文件内 H2 出现顺序）。
fn flow_h2_map(flow_dir: &Path) -> BTreeMap<String, Vec<String>> {
    let mut out = BTreeMap::new();
    let h2_re = Regex::new(r"(?m)^##\s+(.+?)\s*$").unwrap();
    for f in flow_part_files(flow_dir) {
        let name = f
            .file_name()
            .and_then(|n| n.to_str())
            .unwrap_or("")
            .to_string();
        let hs: Vec<String> = h2_re
            .captures_iter(&read(&f))
            .map(|c| {
                c.get(1)
                    .map(|m| m.as_str().trim().to_string())
                    .unwrap_or_default()
            })
            .collect();
        out.insert(name, hs);
    }
    out
}

fn h2_section(text: &str, needle: &str) -> String {
    let lines: Vec<&str> = text.lines().collect();
    let mut start: Option<usize> = None;
    for (i, line) in lines.iter().enumerate() {
        if is_h2_line(line) && line.contains(needle) {
            start = Some(i);
            break;
        }
    }
    let start = match start {
        Some(s) => s,
        None => return String::new(),
    };
    let mut end = lines.len();
    for j in (start + 1)..lines.len() {
        if is_h2_line(&lines[j]) {
            end = j;
            break;
        }
    }
    lines[start..end].join("\n")
}

/// 顶层 H2 判定：`^##\s`（第三字符为 `#` 不匹配）。
fn is_h2_line(line: &str) -> bool {
    let mut chars = line.chars();
    if chars.next() != Some('#') {
        return false;
    }
    if chars.next() != Some('#') {
        return false;
    }
    matches!(chars.next(), Some(c) if c.is_whitespace())
}

fn flow_index_check(text: &str, flow_dir: &Path) -> (bool, String) {
    const BEGIN: &str = "<!-- FLOW_INDEX_BEGIN -->";
    const END: &str = "<!-- FLOW_INDEX_END -->";
    if !text.contains(BEGIN) || !text.contains(END) {
        return (
            false,
            "缺 FLOW_INDEX_BEGIN／FLOW_INDEX_END 标记".to_string(),
        );
    }
    let block = text
        .split(BEGIN)
        .nth(1)
        .unwrap_or("")
        .split(END)
        .next()
        .unwrap_or("");
    let re = flow_row_re();
    let rows: Vec<(String, String)> = re
        .captures_iter(block)
        .map(|c| {
            (
                c.get(1)
                    .map(|m| m.as_str().trim().to_string())
                    .unwrap_or_default(),
                c.get(2)
                    .map(|m| m.as_str().trim().to_string())
                    .unwrap_or_default(),
            )
        })
        .collect();
    let h2map = flow_h2_map(flow_dir);
    if h2map.is_empty() {
        return (false, format!("未找到分册：{}", flow_dir.display()));
    }
    if rows.is_empty() {
        return (false, "索引块内无“分册链接 | 小节”表格行".to_string());
    }
    let mut covered: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
    let mut bad: Vec<String> = Vec::new();
    for (target, title) in &rows {
        let name = target.rsplit('/').next().unwrap_or(target).to_string();
        if !h2map.contains_key(&name) {
            bad.push(format!("{}（分册不存在）", target));
        } else if !h2map[&name].iter().any(|h| h == title) {
            bad.push(format!("{} 无 H2“{}”", name, title));
        } else {
            covered.entry(name).or_default().insert(title.clone());
        }
    }
    let missing: Vec<String> = h2map
        .iter()
        .filter(|(n, hs)| {
            hs.iter()
                .any(|h| !covered.get(*n).map_or(false, |s| s.contains(h)))
        })
        .map(|(n, hs)| format!("{}：{}", n, hs.join("、")))
        .collect();
    if !bad.is_empty() || !missing.is_empty() {
        let bad_s = if bad.is_empty() {
            String::new()
        } else {
            format!(
                "（{}）",
                bad[..3.min(bad.len())]
                    .iter()
                    .cloned()
                    .collect::<Vec<_>>()
                    .join("、")
            )
        };
        let miss_s = if missing.is_empty() {
            String::new()
        } else {
            format!(
                "（{}）",
                missing[..3.min(missing.len())]
                    .iter()
                    .cloned()
                    .collect::<Vec<_>>()
                    .join("、")
            )
        };
        return (
            false,
            format!(
                "错指 {} 条{}；未登记 {} 条{}",
                bad.len(),
                bad_s,
                missing.len(),
                miss_s
            ),
        );
    }
    (
        true,
        format!(
            "分册 {} 件／H2 {} 条与索引 {} 行一致",
            h2map.len(),
            h2map.values().map(|v| v.len()).sum::<usize>(),
            rows.len()
        ),
    )
}

fn flow_index00_check(flow_dir: &Path) -> (bool, String) {
    const BEGIN: &str = "<!-- FLOW_INDEX_BEGIN -->";
    const END: &str = "<!-- FLOW_INDEX_END -->";
    let path = flow_dir.join("00-索引.md");
    if !path.exists() {
        return (
            false,
            format!(
                "缺 {}",
                path.file_name().and_then(|n| n.to_str()).unwrap_or("")
            ),
        );
    }
    let text = read(&path);
    if !text.contains(BEGIN) || !text.contains(END) {
        return (
            false,
            "缺 FLOW_INDEX_BEGIN／FLOW_INDEX_END 标记".to_string(),
        );
    }
    let head = text.split(BEGIN).next().unwrap_or("");
    let re = flow_row_re();
    let rows: Vec<(String, String)> = re
        .captures_iter(head)
        .map(|c| {
            (
                c.get(1)
                    .map(|m| m.as_str().trim().to_string())
                    .unwrap_or_default(),
                c.get(2)
                    .map(|m| m.as_str().trim().to_string())
                    .unwrap_or_default(),
            )
        })
        .collect();
    let h2map = flow_h2_map(flow_dir);
    if h2map.is_empty() {
        return (false, format!("未找到分册：{}", flow_dir.display()));
    }
    if rows.is_empty() {
        return (false, "总索引无“分册链接 | 原小节”表格行".to_string());
    }
    let mut bad: Vec<String> = Vec::new();
    let mut dup: Vec<String> = Vec::new();
    let mut covered: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
    for (target, cell) in &rows {
        let name = target.rsplit('/').next().unwrap_or(target).to_string();
        if covered.contains_key(&name) {
            dup.push(name);
            continue;
        }
        let titles: Vec<String> = cell
            .split("<br>")
            .map(|t| t.trim().to_string())
            .filter(|t| !t.is_empty())
            .collect();
        let mut cseen: BTreeSet<String> = BTreeSet::new();
        for t in titles {
            if cseen.contains(&t) {
                bad.push(format!("{} 行内重复“{}”", name, t));
            } else if !h2map.get(&name).map_or(false, |hs| hs.contains(&t)) {
                bad.push(format!("{} 无 H2“{}”", name, t));
            }
            cseen.insert(t);
        }
        covered.insert(name.clone(), cseen);
    }
    if !dup.is_empty() {
        let u: BTreeSet<String> = dup.iter().cloned().collect();
        bad.insert(
            0,
            format!(
                "重复路径行：{}",
                u.into_iter().collect::<Vec<_>>().join("、")
            ),
        );
    }
    let missing: Vec<String> = h2map
        .iter()
        .filter(|(n, hs)| {
            hs.iter()
                .any(|h| !covered.get(*n).map_or(false, |s| s.contains(h)))
        })
        .map(|(n, hs)| format!("{}：{}", n, hs.join("、")))
        .collect();
    let block = text
        .split(BEGIN)
        .nth(1)
        .unwrap_or("")
        .split(END)
        .next()
        .unwrap_or("");
    let bullet_re = Regex::new(r"(?m)^-\s+(.+?)\s*$").unwrap();
    let mut bullets: Vec<String> = Vec::new();
    for c in bullet_re.captures_iter(block) {
        let t = c
            .get(1)
            .map(|m| m.as_str().replace(END, "").trim().to_string())
            .unwrap_or_default();
        if !t.is_empty() {
            bullets.push(t);
        }
    }
    let mut hcount: BTreeMap<String, usize> = BTreeMap::new();
    for hs in h2map.values() {
        for h in hs {
            *hcount.entry(h.clone()).or_insert(0) += 1;
        }
    }
    let mut bcount: BTreeMap<String, usize> = BTreeMap::new();
    for b in &bullets {
        *bcount.entry(b.clone()).or_insert(0) += 1;
    }
    let bextra = counter_sub(&bcount, &hcount);
    let bmiss = counter_sub(&hcount, &bcount);
    let bextra_v = counter_elements(&bextra);
    let bmiss_v = counter_elements(&bmiss);
    if !bad.is_empty() || !missing.is_empty() || !bextra_v.is_empty() || !bmiss_v.is_empty() {
        let mut parts: Vec<String> = Vec::new();
        if !bad.is_empty() {
            parts.push(format!(
                "错指/重复 {} 条（{}）",
                bad.len(),
                bad[..3.min(bad.len())].join("、")
            ));
        }
        if !missing.is_empty() {
            parts.push(format!(
                "未登记 {} 条（{}）",
                missing.len(),
                missing[..3.min(missing.len())].join("、")
            ));
        }
        if !bextra_v.is_empty() {
            parts.push(format!(
                "bullet 块多出/重复 {} 条（{}）",
                bextra_v.len(),
                bextra_v[..3.min(bextra_v.len())].join("、")
            ));
        }
        if !bmiss_v.is_empty() {
            parts.push(format!(
                "bullet 块缺 {} 条（{}）",
                bmiss_v.len(),
                bmiss_v[..3.min(bmiss_v.len())].join("、")
            ));
        }
        return (false, parts.join("；"));
    }
    (
        true,
        format!(
            "分册 {} 件／H2 {} 条：总索引表 {} 行（每分册一行）与 bullet {} 条全部一致",
            h2map.len(),
            hcount.values().sum::<usize>(),
            rows.len(),
            bullets.len()
        ),
    )
}

/// Counter 差（仅保留正计数）。
fn counter_sub(
    a: &BTreeMap<String, usize>,
    b: &BTreeMap<String, usize>,
) -> BTreeMap<String, usize> {
    let mut out = BTreeMap::new();
    for (k, v) in a {
        let d = v.saturating_sub(*b.get(k).unwrap_or(&0));
        if d > 0 {
            out.insert(k.clone(), d);
        }
    }
    out
}

/// Counter.elements() 展开并排序（BTreeMap 按键有序，展开即有序）。
fn counter_elements(c: &BTreeMap<String, usize>) -> Vec<String> {
    let mut v = Vec::new();
    for (k, n) in c {
        for _ in 0..*n {
            v.push(k.clone());
        }
    }
    v
}

struct Check {
    code: String,
    name: String,
    ok: bool,
    detail: String,
}

fn run_checks(root: &Path) -> (Vec<Check>, Option<String>) {
    let p = paths(root);
    let mut rows: Vec<Check> = Vec::new();
    let adrs = adr_files(&p.adr_dir);

    // E1 ADR 必填字段
    if adrs.is_empty() {
        rows.push(Check {
            code: "E1".into(),
            name: "ADR 十二项必填字段".into(),
            ok: false,
            detail: format!("未找到 ADR 文件：{}", p.adr_dir.display()),
        });
    } else {
        let mut bad: Vec<String> = Vec::new();
        for adr in &adrs {
            let text = read(adr);
            let missing: Vec<&str> = ADR_FIELDS
                .iter()
                .filter(|f| !has_field(&text, f))
                .copied()
                .collect();
            if !missing.is_empty() {
                bad.push(format!(
                    "{} 缺 {}",
                    adr.file_name().and_then(|n| n.to_str()).unwrap_or(""),
                    missing.join("、")
                ));
            }
        }
        rows.push(Check {
            code: "E1".into(),
            name: "ADR 十二项必填字段".into(),
            ok: bad.is_empty(),
            detail: if bad.is_empty() {
                format!("ADR {} 件，字段齐全", adrs.len())
            } else {
                bad.join("；")
            },
        });
    }

    // E2 ADR 索引、编号、状态与日期
    let mut e2_bad: Vec<String> = Vec::new();
    let index_text = read(&p.index);
    let mut numbers: BTreeMap<String, Vec<String>> = BTreeMap::new();
    for adr in &adrs {
        let name = adr
            .file_name()
            .and_then(|n| n.to_str())
            .unwrap_or("")
            .to_string();
        match adr_num(&name) {
            None => e2_bad.push(format!("{} 编号不匹配 ADR-NNNN-", name)),
            Some(num) => {
                numbers.entry(num).or_default().push(name.clone());
                let text = read(adr);
                if !has_field(&text, "状态") {
                    e2_bad.push(format!("{} 缺状态", name));
                }
                if !has_field(&text, "日期") {
                    e2_bad.push(format!("{} 缺日期", name));
                }
                if !index_text.contains(&name)
                    && !index_text.contains(&adr.file_stem().and_then(|s| s.to_str()).unwrap_or(""))
                {
                    e2_bad.push(format!("{} 未入 index.md", name));
                }
            }
        }
    }
    for (num, names) in &numbers {
        if names.len() > 1 {
            e2_bad.push(format!("编号 {} 重复：{}", num, names.join("／")));
        }
    }
    rows.push(Check {
        code: "E2".into(),
        name: "ADR 索引、编号、状态与日期".into(),
        ok: e2_bad.is_empty(),
        detail: if e2_bad.is_empty() {
            format!("ADR {} 件，索引与编号一致", adrs.len())
        } else {
            e2_bad.join("；")
        },
    });

    // E3 技术债字段、承担者与状态
    let debt_text = read(&p.debt);
    let (header, debt_rows, err) = parse_debt(&debt_text);
    let mut e3_bad: Vec<String> = Vec::new();
    if let Some(e) = err {
        e3_bad.push(e);
    } else {
        if header != DEBT_COLUMNS {
            e3_bad.push(format!(
                "表头应为 {}，实为 {}",
                DEBT_COLUMNS.join(" | "),
                header.join(" | ")
            ));
        }
        if debt_rows.is_empty() {
            e3_bad.push("无技术债数据行".to_string());
        }
        for (i, cells) in debt_rows.iter().enumerate() {
            let i = i + 1;
            if cells.len() != DEBT_COLUMNS.len() {
                e3_bad.push(format!(
                    "第 {} 行列数 {}≠{}",
                    i,
                    cells.len(),
                    DEBT_COLUMNS.len()
                ));
                continue;
            }
            if cells.iter().any(|v| v.is_empty()) {
                e3_bad.push(format!("第 {} 行有空单元格", i));
            }
            if BAD_OWNERS.contains(&cells[4].as_str()) {
                e3_bad.push(format!("第 {} 行承担者无效：{}", i, cells[4]));
            }
            if !DEBT_STATUS.contains(&cells[7].as_str()) {
                e3_bad.push(format!("第 {} 行状态非法：{}", i, cells[7]));
            }
            if cells.join("").contains("后续补") {
                e3_bad.push(format!("第 {} 行含“后续补”", i));
            }
        }
    }
    rows.push(Check {
        code: "E3".into(),
        name: "技术债字段、承担者与状态".into(),
        ok: e3_bad.is_empty(),
        detail: if e3_bad.is_empty() {
            format!("技术债 {} 行", debt_rows.len())
        } else {
            e3_bad.join("；")
        },
    });

    // E4 模板接线
    let rule_text = read(&p.rule);
    let tpl_readme = read(&p.templates.join("00-模板说明.md"));
    let mut e4_bad: Vec<String> = Vec::new();
    let tpl_desc = p.templates.join("00-模板说明.md");
    if !tpl_desc.exists() {
        e4_bad.push("缺 00-模板说明.md".to_string());
    }
    if p.templates.is_dir() {
        let mut tpls: Vec<PathBuf> = std::fs::read_dir(&p.templates)
            .into_iter()
            .flatten()
            .flatten()
            .map(|e| e.path())
            .filter(|f| {
                f.file_name()
                    .and_then(|n| n.to_str())
                    .map(|n| n.starts_with("模板") && n.ends_with(".md"))
                    .unwrap_or(false)
            })
            .collect();
        tpls.sort();
        for tpl in tpls {
            let n = tpl.file_name().and_then(|n| n.to_str()).unwrap_or("");
            if !rule_text.contains(n) && !tpl_readme.contains(n) {
                e4_bad.push(format!("{} 未被规则或模板说明引用", n));
            }
        }
    }
    let tpl_re = Regex::new(r"模板[A-Z]-[^\s`）]+\.md").unwrap();
    for name in tpl_re
        .find_iter(&rule_text)
        .map(|m| m.as_str().to_string())
        .collect::<Vec<_>>()
    {
        if !p.templates.join(&name).exists() {
            e4_bad.push(format!("规则引用的模板不存在：{}", name));
        }
    }
    rows.push(Check {
        code: "E4".into(),
        name: "模板存在且被引用".into(),
        ok: e4_bad.is_empty(),
        detail: if e4_bad.is_empty() {
            "模板接线一致".to_string()
        } else {
            e4_bad.join("；")
        },
    });

    // E5 规则登记与门禁接线
    let mut e5_bad: Vec<String> = Vec::new();
    if !p.rule.exists() {
        e5_bad.push("缺 工程实践规则.md".to_string());
    }
    if !read(&p.rule_readme).contains("工程实践规则.md") {
        e5_bad.push("01-规则/README.md 未登记 工程实践规则.md".to_string());
    }
    if !read(&p.agents).contains("工程实践规则.md") {
        e5_bad.push("AGENTS.md 未登记 工程实践规则.md".to_string());
    }
    if !read(&p.flow).contains("工程实践生命周期与阶段门禁") {
        e5_bad.push("流程规则.md 缺 G0–G5 节".to_string());
    }
    if !read(&p.cmd_readme).contains(SCRIPT_REF) {
        e5_bad.push(format!("脚本与命令/README.md 未登记 {}", SCRIPT_REF));
    }
    if !read(&p.registry).contains(SCRIPT_REF) {
        e5_bad.push(format!("gate_registry.rs 未登记 {}", SCRIPT_REF));
    }
    rows.push(Check {
        code: "E5".into(),
        name: "规则登记与门禁接线".into(),
        ok: e5_bad.is_empty(),
        detail: if e5_bad.is_empty() {
            "接线一致".to_string()
        } else {
            e5_bad.join("；")
        },
    });

    // E6 复审日期（过期仅 WARN）
    let rule_date = review_date(&rule_text);
    let mut adr_dates: Vec<String> = Vec::new();
    for adr in &adrs {
        if let Some(d) = review_date(&read(adr)) {
            adr_dates.push(d);
        }
    }
    let mut e6_bad: Vec<String> = Vec::new();
    if rule_date.is_none() {
        e6_bad.push("工程实践规则.md 缺 复审日期：YYYY-MM-DD".to_string());
    }
    if !adrs.is_empty() && adr_dates.is_empty() {
        e6_bad.push("ADR 均缺 复审日期：YYYY-MM-DD".to_string());
    }
    rows.push(Check {
        code: "E6".into(),
        name: "复审日期存在".into(),
        ok: e6_bad.is_empty(),
        detail: if e6_bad.is_empty() {
            format!(
                "规则 {}；ADR {} 件有复审日期",
                rule_date.as_deref().unwrap_or("未填"),
                adr_dates.len()
            )
        } else {
            e6_bad.join("；")
        },
    });

    // E7 流程规则二级索引与 H2 标题一致
    let (e7_ok, e7_detail) = flow_index_check(&read(&p.flow), &p.flow_dir);
    rows.push(Check {
        code: "E7".into(),
        name: "流程规则二级索引与 H2 标题一致".into(),
        ok: e7_ok,
        detail: e7_detail,
    });

    // E7b 流程规则总索引
    let (e7b_ok, e7b_detail) = flow_index00_check(&p.flow_dir);
    rows.push(Check {
        code: "E7b".into(),
        name: "流程规则总索引（00-索引.md）分册表去重与 H2 一致".into(),
        ok: e7b_ok,
        detail: e7b_detail,
    });

    // E8 意图确证接线
    let mut e8_bad: Vec<String> = Vec::new();
    if !p.doctrine.exists() {
        e8_bad.push("缺 13-软件工程/08-intent-first.md".to_string());
    } else {
        let doctrine_text = read(&p.doctrine);
        let mut lack: Vec<&str> = Vec::new();
        for k in INTENT_KEYS {
            if k == "目标" {
                if !has_intent_goal(&doctrine_text) {
                    lack.push(k);
                }
            } else if !doctrine_text.contains(k) {
                lack.push(k);
            }
        }
        if !lack.is_empty() {
            e8_bad.push(format!(
                "08-intent-first.md 缺字段关键词：{}",
                lack.join("、")
            ));
        }
    }
    let dr_text = read(&p.doctrine_readme);
    let dr_lines: Vec<&str> = dr_text.lines().collect();
    if !dr_lines
        .iter()
        .any(|line| line.trim().starts_with('|') && line.contains("08-intent-first.md"))
    {
        e8_bad.push("13-软件工程/README.md 未在表格行登记 08-intent-first.md".to_string());
    }
    let parts = flow_part_texts(&p.flow_dir);
    let mut sec_ok = false;
    for (_name, text) in &parts {
        let sec = h2_section(text, "意图确证");
        if !sec.is_empty() && FLOW_INTENT_KEYS.iter().all(|k| sec.contains(k)) {
            sec_ok = true;
            break;
        }
    }
    if !sec_ok {
        e8_bad.push(format!(
            "流程规则/ 分册无顶层 H2 含“意图确证”且该节正文含 {}",
            FLOW_INTENT_KEYS.join("、")
        ));
    }
    let g0_re = Regex::new(r"^\|\s*G0\s*\|").unwrap();
    let g0_ok = parts.iter().any(|(_n, text)| {
        text.lines()
            .any(|line| g0_re.is_match(line) && line.contains("意图"))
    });
    if !g0_ok {
        e8_bad.push("流程规则/ 分册无“| G0 |”开头且含“意图”的表格行".to_string());
    }
    if !rule_text.contains("意图确证") || !rule_text.contains("08-intent-first.md") {
        e8_bad.push("工程实践规则.md 缺“意图确证”或 08-intent-first.md 引用".to_string());
    }
    let agents_text = read(&p.agents);
    let agents_ok = agents_text.lines().any(|line| {
        line.contains("意图确证") && (line.contains("所有任务") || line.contains("任何任务"))
    });
    if !agents_ok {
        e8_bad.push("AGENTS.md 无同一行含“意图确证”与“所有任务／任何任务”".to_string());
    }
    if !p.templ_i.exists() || !read(&p.templ_i).contains("意图确证") {
        e8_bad.push("模板I-批次提交核对清单.md 缺失或未含“意图确证”".to_string());
    }
    rows.push(Check {
        code: "E8".into(),
        name: "意图确证接线".into(),
        ok: e8_bad.is_empty(),
        detail: if e8_bad.is_empty() {
            "理论件／全局节／G0／AGENTS／模板 I 接线一致".to_string()
        } else {
            e8_bad.join("；")
        },
    });

    // E11 角色卡与技能模板接线
    let mut e11_bad: Vec<String> = Vec::new();
    let tdir = p
        .doctrine
        .parent()
        .unwrap_or(Path::new(""))
        .join("templates");
    let agent_fields: [&str; 5] = ["职责", "输入", "输出", "禁止", "交接"];
    let skill_fields: [&str; 5] = ["触发", "步骤", "产物", "判据", "失效"];
    let agents_cards = [
        ("title-designer", agent_fields),
        ("block-triage", agent_fields),
        ("gate-reviewer", agent_fields),
        ("volume-merger", agent_fields),
    ];
    let skills = [
        ("four-source-title", skill_fields),
        ("gate-runner", skill_fields),
        ("milestone-tag", skill_fields),
        ("volume-parallel", skill_fields),
    ];
    let adir = tdir.join("agents");
    let sdir = tdir.join("skills");
    for (name, fields) in agents_cards {
        let f = adir.join(format!("{}.md", name));
        if !f.exists() {
            e11_bad.push(format!(
                "角色卡缺失：{}",
                f.file_name().and_then(|n| n.to_str()).unwrap_or("")
            ));
            continue;
        }
        let txt = read(&f);
        let miss: Vec<&str> = fields
            .iter()
            .filter(|x| !txt.contains(&format!("## {}", x)))
            .copied()
            .collect();
        if !miss.is_empty() {
            e11_bad.push(format!("角色卡 {} 缺字段 {}", name, miss.join("、")));
        }
    }
    for (name, fields) in skills {
        let f = sdir.join(format!("{}.md", name));
        if !f.exists() {
            e11_bad.push(format!(
                "技能缺失：{}",
                f.file_name().and_then(|n| n.to_str()).unwrap_or("")
            ));
            continue;
        }
        let txt = read(&f);
        let miss: Vec<&str> = fields
            .iter()
            .filter(|x| !txt.contains(&format!("## {}", x)))
            .copied()
            .collect();
        if !miss.is_empty() {
            e11_bad.push(format!("技能 {} 缺字段 {}", name, miss.join("、")));
        }
    }
    let pj = tdir.join("qoder-plugin").join("plugin.json");
    if !pj.exists() {
        e11_bad.push("plugin.json 缺失".to_string());
    } else {
        match serde_json::from_str::<Value>(&read(&pj)) {
            Ok(data) => {
                for (kind, n) in [("agents", 4usize), ("skills", 4usize)] {
                    let lst = data.get(kind).and_then(|v| v.as_array());
                    let cnt = lst.map(|l| l.len()).unwrap_or(0);
                    if cnt != n {
                        e11_bad.push(format!("plugin.json {} 应 {} 条，实 {}", kind, n, cnt));
                    }
                    if let Some(items) = lst {
                        for it in items {
                            let fv = it.get("file").and_then(|v| v.as_str());
                            let qdir = tdir.join("qoder-plugin");
                            let ref_path = qdir.join(fv.unwrap_or(""));
                            if !ref_path.exists() {
                                e11_bad.push(format!(
                                    "plugin.json {} 引用不可达：{}",
                                    kind,
                                    fv.unwrap_or("None")
                                ));
                            }
                        }
                    }
                }
            }
            Err(e) => e11_bad.push(format!("plugin.json 解析失败：{}", e)),
        }
    }
    let readme13 = read(
        &p.doctrine
            .parent()
            .unwrap_or(Path::new(""))
            .join("README.md"),
    );
    if !readme13.contains("templates/agents") || !readme13.contains("templates/skills") {
        e11_bad
            .push("13-软件工程/README.md 未登记 templates/agents 与 templates/skills".to_string());
    }
    rows.push(Check {
        code: "E11".into(),
        name: "角色卡与技能模板接线".into(),
        ok: e11_bad.is_empty(),
        detail: if e11_bad.is_empty() {
            "角色卡 4／技能 4／plugin.json 引用可达／README 登记一致".to_string()
        } else {
            e11_bad.join("；")
        },
    });

    // E13 标准化文献先行阅读接线
    let mut e13_bad: Vec<String> = Vec::new();
    if !p.doctrine10.exists() {
        e13_bad.push("缺 13-软件工程/10-standards-first.md".to_string());
    } else {
        let d10 = read(&p.doctrine10);
        let lack: Vec<&str> = STD_KEYS
            .iter()
            .filter(|k| !d10.contains(*k))
            .copied()
            .collect();
        if !lack.is_empty() {
            e13_bad.push(format!(
                "10-standards-first.md 缺关键词：{}",
                lack.join("、")
            ));
        }
    }
    let dr13_text = read(&p.doctrine_readme);
    let dr13: Vec<&str> = dr13_text.lines().collect();
    if !dr13
        .iter()
        .any(|line| line.trim().starts_with('|') && line.contains("10-standards-first.md"))
    {
        e13_bad.push("13-软件工程/README.md 未在表格行登记 10-standards-first.md".to_string());
    }
    if !rule_text.contains("0.8 标准化文献先行阅读") || !rule_text.contains("10-standards-first.md")
    {
        e13_bad.push("工程实践规则.md 缺 §0.8 节或 10-standards-first.md 引用".to_string());
    }
    let agents13_ok = read(&p.agents)
        .lines()
        .any(|line| line.contains("标准化文献") && line.contains("工程实践规则.md"));
    if !agents13_ok {
        e13_bad.push("AGENTS.md 无同一行含“标准化文献”与“工程实践规则.md”".to_string());
    }
    if !p.templ_i.exists() || !read(&p.templ_i).contains("标准化文献") {
        e13_bad.push("模板I-批次提交核对清单.md 缺失或未含“标准化文献”项".to_string());
    }
    rows.push(Check {
        code: "E13".into(),
        name: "标准化文献先行阅读接线".into(),
        ok: e13_bad.is_empty(),
        detail: if e13_bad.is_empty() {
            "理论件／README 登记／§0.8／AGENTS 行／模板 I 接线一致".to_string()
        } else {
            e13_bad.join("；")
        },
    });

    // E14 缺口文件自反性声明
    let mut e14_bad: Vec<String> = Vec::new();
    let fixed_gap = [
        "08-核查报告与多轮复核/08-历史争议图谱/index.md",
        "08-核查报告与多轮复核/09-比较史研究/index.md",
        "08-核查报告与多轮复核/10-同行评议/index.md",
        "08-核查报告与多轮复核/11-可复现性实验/index.md",
    ];
    let mut gap_files: Vec<(PathBuf, String)> = Vec::new();
    for rel in fixed_gap {
        let f = root.join(rel);
        if !f.exists() {
            e14_bad.push(format!("缺缺口文件：{}", rel));
        } else {
            gap_files.push((f, rel.to_string()));
        }
    }
    let hist_dir = root.join("00-编纂规则与格式规范").join("04-史学方法论");
    let mut hist: Vec<PathBuf> = std::fs::read_dir(&hist_dir)
        .into_iter()
        .flatten()
        .flatten()
        .map(|e| e.path())
        .filter(|f| {
            f.file_name()
                .and_then(|n| n.to_str())
                .map(|n| n.ends_with(".md"))
                .unwrap_or(false)
        })
        .collect();
    hist.sort();
    for f in hist {
        let n = f
            .file_name()
            .and_then(|n| n.to_str())
            .unwrap_or("")
            .to_string();
        gap_files.push((f, format!("00-编纂规则与格式规范/04-史学方法论/{}", n)));
    }
    let cross_dir = root.join("10-交叉索引");
    let mut subdirs: Vec<PathBuf> = std::fs::read_dir(&cross_dir)
        .into_iter()
        .flatten()
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.is_dir())
        .collect();
    subdirs.sort();
    for sd in subdirs {
        let idx = sd.join("index.md");
        if idx.is_file() {
            let n = sd
                .file_name()
                .and_then(|n| n.to_str())
                .unwrap_or("")
                .to_string();
            gap_files.push((idx, format!("10-交叉索引/{}/index.md", n)));
        }
    }
    if gap_files.is_empty() {
        e14_bad.push("缺口文件集合为空（判据空转）".to_string());
    }
    for (f, rel) in &gap_files {
        if !read(f).contains("自反") {
            e14_bad.push(format!("缺自反性声明：{}", rel));
        }
    }
    rows.push(Check {
        code: "E14".into(),
        name: "缺口文件自反性声明".into(),
        ok: e14_bad.is_empty(),
        detail: if e14_bad.is_empty() {
            format!("缺口文件 {} 件均含自反性声明", gap_files.len())
        } else {
            e14_bad[..6.min(e14_bad.len())].join("；")
        },
    });

    (rows, rule_date)
}

/// "目标" 不被 "非目标" 满足：存在 "目标" 且其前一字符不是 "非"。
fn has_intent_goal(text: &str) -> bool {
    let chars: Vec<char> = text.chars().collect();
    let mut i = 0;
    while i + 1 < chars.len() {
        if chars[i] == '目' && chars[i + 1] == '标' {
            let preceded_by_fei = i >= 1 && chars[i - 1] == '非';
            if !preceded_by_fei {
                return true;
            }
        }
        i += 1;
    }
    false
}

fn flow_part_texts(flow_dir: &Path) -> Vec<(String, String)> {
    let mut out = Vec::new();
    for f in flow_part_files(flow_dir) {
        let name = f
            .file_name()
            .and_then(|n| n.to_str())
            .unwrap_or("")
            .to_string();
        out.push((name, read(&f)));
    }
    out
}

fn report(rows: &[Check], title: &str) -> usize {
    let bar = "=".repeat(72);
    println!("{}", bar);
    println!("{}", title);
    println!("{}", bar);
    let mut fails = 0;
    for c in rows {
        let status = if c.ok { "PASS" } else { "FAIL" };
        println!("  [{}] {:<4} {}", status, c.code, c.name);
        println!("           {}", c.detail);
        if !c.ok {
            fails += 1;
        }
    }
    println!("{}", "-".repeat(72));
    println!("  合计 {} 项，FAIL {} 项", rows.len(), fails);
    fails
}

fn write(path: &Path, content: &str) {
    let _ = std::fs::write(path, content);
}

fn write_fixture(root: &Path) {
    let p = paths(root);
    let _ = std::fs::create_dir_all(&p.rule_dir);
    let _ = std::fs::create_dir_all(p.cmd_readme.parent().unwrap_or(Path::new(".")));
    let _ = std::fs::create_dir_all(&p.adr_dir);
    let _ = std::fs::create_dir_all(&p.templates);
    let _ = std::fs::create_dir_all(p.registry.parent().unwrap_or(Path::new(".")));
    let adr_body = ADR_FIELDS
        .iter()
        .map(|f| format!("- {}：x", f))
        .collect::<Vec<_>>()
        .join("\n");
    write(
        &p.adr_dir.join("ADR-0001-test.md"),
        &format!(
            "# ADR-0001：测试\n\n- **状态**：已接受\n- **日期**：2026-10-22\n- **复审日期**：2027-01-22\n\n{}\n",
            adr_body
        ),
    );
    write(&p.index, "# 索引\n\n| ADR-0001-test.md | x |\n");
    write(
        &p.debt,
        "# 技术债\n\n| ID | 描述 | 来源 | 影响 | 承担者 | 偿还条件 | 复审日期或触发 | 状态 |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n| TD-001 | x | audit | x | 主代理 | x | 2027-01-22 | 未偿还 |\n",
    );
    for name in [
        "模板G-架构决策记录.md",
        "模板H-技术债登记.md",
        "模板J-工程实践复审.md",
    ] {
        write(&p.templates.join(name), &format!("# {}\n", name));
    }
    write(
        &p.templ_i,
        "# 模板I\n- [ ] 意图确证单已写\n- [ ] 标准化文献清单已锁定并完成四问抽取\n",
    );
    write(
        &p.templates.join("00-模板说明.md"),
        "# 说明\n\n模板G-架构决策记录.md 模板H-技术债登记.md 模板I-批次提交核对清单.md 模板J-工程实践复审.md\n",
    );
    write(
        &p.rule,
        "# 工程实践规则\n\n- **复审日期**：2027-01-22\n\n模板G-架构决策记录.md 模板H-技术债登记.md 模板I-批次提交核对清单.md 模板J-工程实践复审.md\n意图确证 见 08-intent-first.md\n\n## 0.8 标准化文献先行阅读\n\n判据见 10-standards-first.md\n",
    );
    write(&p.rule_readme, "工程实践规则.md\n");
    let _ = std::fs::create_dir_all(p.doctrine.parent().unwrap_or(Path::new(".")));
    write(
        &p.doctrine,
        "# 知难行易：意图确证先于手段\n\n档 A：用户原话、目标、非目标、验收判据、手段自由度、未知\n",
    );
    write(
        &p.doctrine10,
        "# 10 标准先行：开工前标准化文献启发式阅读\n\n知难行易第二体现：开工前分级检索标准化文献，启发式阅读后吃透并落地；失效条件见下。\n",
    );
    write(
        &p.doctrine_readme,
        "# 13-软件工程\n\n| 文件 | 内文 | 必读 |\n| ---- | ---- | ---- |\n| `08-intent-first.md` | x | 是 |\n| `10-standards-first.md` | x | 是 |\n\ntemplates/agents 与 templates/skills：角色卡与技能模板见 templates/qoder-plugin/README.md。\n",
    );
    write(
        &p.agents,
        "工程实践规则.md\n任何任务开工前先写意图确证（所有任务）\n工程类批次开工前的标准化文献启发式阅读（工程实践规则.md §0.8）\n",
    );
    let _ = std::fs::create_dir_all(&p.flow_dir);
    write(
        &p.flow_dir.join("01-测试分册.md"),
        "# 测试分册\n\n## 工程实践生命周期与阶段门禁（G0–G5）\n\n## 意图确证（知难行易；全任务适用；2026-10-29 立）\n\n全任务适用（不限工程类批次）；档 A：全量六字段；档 B：轻量三要素。\n\n| 阶段 | 名称 | 活动 | 退出判据 |\n| ---- | ---- | ---- | ---- |\n| G0 | 立项与范围 | 写意图确证 | 意图确证单已写 |\n",
    );
    write(
        &p.flow,
        "# 流程规则（转发索引存根）\n\n<!-- FLOW_INDEX_BEGIN -->\n\n| 分册 | 原小节 |\n| ---- | ------ |\n| [流程规则/01-测试分册.md](流程规则/01-测试分册.md) | 工程实践生命周期与阶段门禁（G0–G5） |\n| [流程规则/01-测试分册.md](流程规则/01-测试分册.md) | 意图确证（知难行易；全任务适用；2026-10-29 立） |\n\n<!-- FLOW_INDEX_END -->\n",
    );
    write(
        &p.flow_dir.join("00-索引.md"),
        "# 流程规则·总索引\n\n| 分册 | 原小节 |\n| ---- | ------ |\n| [01-测试分册.md](01-测试分册.md) | 工程实践生命周期与阶段门禁（G0–G5）<br>意图确证（知难行易；全任务适用；2026-10-29 立） |\n\n<!-- FLOW_INDEX_BEGIN -->\n\n- 工程实践生命周期与阶段门禁（G0–G5）\n- 意图确证（知难行易；全任务适用；2026-10-29 立）<!-- FLOW_INDEX_END -->\n",
    );
    write(&p.cmd_readme, &format!("{}\n", SCRIPT_REF));
    write(&p.registry, &format!("{}\n", SCRIPT_REF));
    let t13 = p
        .doctrine
        .parent()
        .unwrap_or(Path::new("."))
        .join("templates");
    for d in ["agents", "skills", "qoder-plugin"] {
        let _ = std::fs::create_dir_all(t13.join(d));
    }
    for n in [
        "title-designer",
        "block-triage",
        "gate-reviewer",
        "volume-merger",
    ] {
        write(
            &t13.join("agents").join(format!("{}.md", n)),
            &format!("# {n}\n\n## 职责\nx\n## 输入\nx\n## 输出\nx\n## 禁止\nx\n## 交接\nx\n"),
        );
    }
    for n in [
        "four-source-title",
        "gate-runner",
        "milestone-tag",
        "volume-parallel",
    ] {
        write(
            &t13.join("skills").join(format!("{}.md", n)),
            &format!("# {n}\n\n## 触发\nx\n## 步骤\nx\n## 产物\nx\n## 判据\nx\n## 失效\nx\n"),
        );
    }
    write(
        &t13.join("qoder-plugin").join("plugin.json"),
        "{\"agents\":[{\"file\":\"../agents/title-designer.md\"},{\"file\":\"../agents/block-triage.md\"},{\"file\":\"../agents/gate-reviewer.md\"},{\"file\":\"../agents/volume-merger.md\"}],\"skills\":[{\"file\":\"../skills/four-source-title.md\"},{\"file\":\"../skills/gate-runner.md\"},{\"file\":\"../skills/milestone-tag.md\"},{\"file\":\"../skills/volume-parallel.md\"}]}",
    );
    for rel in [
        "08-核查报告与多轮复核/08-历史争议图谱",
        "08-核查报告与多轮复核/09-比较史研究",
        "08-核查报告与多轮复核/10-同行评议",
        "08-核查报告与多轮复核/11-可复现性实验",
    ] {
        let d = root.join(rel);
        let _ = std::fs::create_dir_all(&d);
        write(
            &d.join("index.md"),
            "# 夹具\n\n本件含自反性声明（夹具）。\n",
        );
    }
    let hist = root.join("00-编纂规则与格式规范").join("04-史学方法论");
    let _ = std::fs::create_dir_all(&hist);
    write(
        &hist.join("index.md"),
        "# 史学方法论（夹具）\n\n自反性声明：夹具件。\n",
    );
}

fn failed_codes(root: &Path) -> Vec<String> {
    let (rows, _) = run_checks(root);
    let mut v: Vec<String> = rows.into_iter().filter(|r| !r.ok).map(|r| r.code).collect();
    v.sort();
    v.dedup();
    v
}

fn run_selftest() -> i32 {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let tmp = std::env::temp_dir().join(format!("engprac_{}_{}", std::process::id(), nanos));
    let _ = std::fs::create_dir_all(&tmp);
    let mut failures: Vec<String> = Vec::new();

    write_fixture(&tmp);
    let got = failed_codes(&tmp);
    if !got.is_empty() {
        failures.push(format!("正样本应 0 FAIL，实际 {:?}", got));
    }

    let cases: Vec<(&str, Box<dyn FnOnce(&Path)>)> = vec![
        (
            "E1",
            Box::new(|r: &Path| {
                write(
                    &r.join("01-项目管理/02-工程决策与技术债/ADR/ADR-0001-test.md"),
                    "# ADR\n- **状态**：已接受\n- **日期**：2026-10-22\n",
                )
            }),
        ),
        (
            "E2",
            Box::new(|r: &Path| {
                write(
                    &r.join("01-项目管理/02-工程决策与技术债/index.md"),
                    "# 索引\n\n无\n",
                )
            }),
        ),
        (
            "E3",
            Box::new(|r: &Path| {
                write(
                    &r.join("01-项目管理/02-工程决策与技术债/技术债登记.md"),
                    "# 技术债\n\n| ID | 描述 | 来源 | 影响 | 承担者 | 偿还条件 | 复审日期或触发 | 状态 |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n| TD-001 | x | x | x |  | x | x | 未偿还 |\n",
                )
            }),
        ),
        (
            "E4",
            Box::new(|r: &Path| {
                let _ = std::fs::remove_file(r.join(
                    "00-编纂规则与格式规范/02-操作手册/14-工程实践模板/模板G-架构决策记录.md",
                ));
            }),
        ),
        (
            "E5",
            Box::new(|r: &Path| write(&r.join("00-编纂规则与格式规范/01-规则/README.md"), "无\n")),
        ),
        (
            "E6",
            Box::new(|r: &Path| {
                write(
                    &r.join("00-编纂规则与格式规范/01-规则/工程实践规则.md"),
                    "# 工程实践规则\n\n模板G-架构决策记录.md\n",
                )
            }),
        ),
        (
            "E7",
            Box::new(|r: &Path| {
                write(
                    &r.join("00-编纂规则与格式规范/01-规则/流程规则.md"),
                    "# 流程规则（转发索引存根）\n\n<!-- FLOW_INDEX_BEGIN -->\n\n| 分册 | 原小节 |\n| ---- | ------ |\n| [流程规则/01-测试分册.md](流程规则/01-测试分册.md) | 别的标题 |\n\n<!-- FLOW_INDEX_END -->\n",
                )
            }),
        ),
        (
            "E7",
            Box::new(|r: &Path| {
                write(
                    &r.join("00-编纂规则与格式规范/01-规则/流程规则/01-测试分册.md"),
                    "# 测试分册\n\n## 工程实践生命周期与阶段门禁（G0–G5）\n\n## 新增未登记小节\n",
                )
            }),
        ),
        (
            "E7b",
            Box::new(|r: &Path| {
                write(
                    &r.join("00-编纂规则与格式规范/01-规则/流程规则/00-索引.md"),
                    "# 流程规则·总索引\n\n| 分册 | 原小节 |\n| ---- | ------ |\n| [01-测试分册.md](01-测试分册.md) | 工程实践生命周期与阶段门禁（G0–G5）<br>意图确证（知难行易；全任务适用；2026-10-29 立） |\n| [01-测试分册.md](01-测试分册.md) | 意图确证（知难行易；全任务适用；2026-10-29 立） |\n\n<!-- FLOW_INDEX_BEGIN -->\n\n- 工程实践生命周期与阶段门禁（G0–G5）\n- 意图确证（知难行易；全任务适用；2026-10-29 立）<!-- FLOW_INDEX_END -->\n",
                )
            }),
        ),
        (
            "E7b",
            Box::new(|r: &Path| {
                write(
                    &r.join("00-编纂规则与格式规范/01-规则/流程规则/00-索引.md"),
                    "# 流程规则·总索引\n\n| 分册 | 原小节 |\n| ---- | ------ |\n| [01-测试分册.md](01-测试分册.md) | 别的标题<br>意图确证（知难行易；全任务适用；2026-10-29 立） |\n\n<!-- FLOW_INDEX_BEGIN -->\n\n- 工程实践生命周期与阶段门禁（G0–G5）\n- 意图确证（知难行易；全任务适用；2026-10-29 立）<!-- FLOW_INDEX_END -->\n",
                )
            }),
        ),
        (
            "E7b",
            Box::new(|r: &Path| {
                write(
                    &r.join("00-编纂规则与格式规范/01-规则/流程规则/00-索引.md"),
                    "# 流程规则·总索引\n\n| 分册 | 原小节 |\n| ---- | ------ |\n| [01-测试分册.md](01-测试分册.md) | 意图确证（知难行易；全任务适用；2026-10-29 立） |\n\n<!-- FLOW_INDEX_BEGIN -->\n\n- 工程实践生命周期与阶段门禁（G0–G5）\n- 意图确证（知难行易；全任务适用；2026-10-29 立）<!-- FLOW_INDEX_END -->\n",
                )
            }),
        ),
        (
            "E7b",
            Box::new(|r: &Path| {
                write(
                    &r.join("00-编纂规则与格式规范/01-规则/流程规则/00-索引.md"),
                    "# 流程规则·总索引\n\n| 分册 | 原小节 |\n| ---- | ------ |\n| [01-测试分册.md](01-测试分册.md) | 工程实践生命周期与阶段门禁（G0–G5）<br>意图确证（知难行易；全任务适用；2026-10-29 立） |\n\n<!-- FLOW_INDEX_BEGIN -->\n\n- 工程实践生命周期与阶段门禁（G0–G5）<!-- FLOW_INDEX_END -->\n",
                )
            }),
        ),
        (
            "E7b",
            Box::new(|r: &Path| {
                write(
                    &r.join("00-编纂规则与格式规范/01-规则/流程规则/00-索引.md"),
                    "# 流程规则·总索引\n\n| 分册 | 原小节 |\n| ---- | ------ |\n| [01-测试分册.md](01-测试分册.md) | 工程实践生命周期与阶段门禁（G0–G5）<br>意图确证（知难行易；全任务适用；2026-10-29 立） |\n\n<!-- FLOW_INDEX_BEGIN -->\n\n- 工程实践生命周期与阶段门禁（G0–G5）\n- 工程实践生命周期与阶段门禁（G0–G5）\n- 意图确证（知难行易；全任务适用；2026-10-29 立）<!-- FLOW_INDEX_END -->\n",
                )
            }),
        ),
        (
            "E8",
            Box::new(|r: &Path| {
                let _ = std::fs::remove_file(r.join("13-软件工程/08-intent-first.md"));
            }),
        ),
        (
            "E11",
            Box::new(|r: &Path| {
                let _ =
                    std::fs::remove_file(r.join("13-软件工程/templates/agents/block-triage.md"));
            }),
        ),
        (
            "E8",
            Box::new(|r: &Path| {
                write(
                    &r.join("00-编纂规则与格式规范/01-规则/流程规则/01-测试分册.md"),
                    "# 测试分册\n\n## 工程实践生命周期与阶段门禁（G0–G5）\n\n## 意图确证（知难行易；全任务适用；2026-10-29 立）\n\n全任务适用（不限工程类批次）；档 A：全量六字段。\n\n| 阶段 | 名称 | 活动 | 退出判据 |\n| ---- | ---- | ---- | ---- |\n| G0 | 立项与范围 | 写意图确证 | 意图确证单已写 |\n",
                )
            }),
        ),
        (
            "E8",
            Box::new(|r: &Path| {
                write(
                    &r.join("00-编纂规则与格式规范/01-规则/流程规则/01-测试分册.md"),
                    "# 测试分册\n\n## 工程实践生命周期与阶段门禁（G0–G5）\n\n## 意图确证（知难行易；全任务适用；2026-10-29 立）\n\n全任务适用（不限工程类批次）；档 A：全量六字段；档 B：轻量三要素。\n\n| 阶段 | 名称 | 活动 | 退出判据 |\n| ---- | ---- | ---- | ---- |\n| G0 | 立项与范围 | 定范围 | 范围有书面结论 |\n",
                )
            }),
        ),
        (
            "E8",
            Box::new(|r: &Path| {
                write(&r.join("00-编纂规则与格式规范/02-操作手册/14-工程实践模板/模板I-批次提交核对清单.md"), "# 模板I\n")
            }),
        ),
        (
            "E8",
            Box::new(|r: &Path| {
                write(
                    &r.join("13-软件工程/08-intent-first.md"),
                    "# 知难行易：意图确证先于手段\n\n档 A：用户原话、非目标、验收判据、手段自由度、未知\n",
                )
            }),
        ),
        (
            "E8",
            Box::new(|r: &Path| {
                write(
                    &r.join("13-软件工程/README.md"),
                    "# 13-软件工程\n\n08-intent-first.md\n",
                )
            }),
        ),
        (
            "E13",
            Box::new(|r: &Path| {
                let _ = std::fs::remove_file(r.join("13-软件工程/10-standards-first.md"));
            }),
        ),
        (
            "E13",
            Box::new(|r: &Path| {
                write(
                    &r.join("00-编纂规则与格式规范/01-规则/工程实践规则.md"),
                    "# 工程实践规则\n\n- **复审日期**：2027-01-22\n\n模板G-架构决策记录.md 模板H-技术债登记.md 模板I-批次提交核对清单.md 模板J-工程实践复审.md\n意图确证 见 08-intent-first.md\n",
                )
            }),
        ),
        (
            "E13",
            Box::new(|r: &Path| {
                write(
                    &r.join("AGENTS.md"),
                    "工程实践规则.md\n任何任务开工前先写意图确证（所有任务）\n",
                )
            }),
        ),
        (
            "E13",
            Box::new(|r: &Path| {
                write(&r.join("00-编纂规则与格式规范/02-操作手册/14-工程实践模板/模板I-批次提交核对清单.md"), "# 模板I\n- [ ] 意图确证单已写\n")
            }),
        ),
        (
            "E13",
            Box::new(|r: &Path| {
                write(
                    &r.join("13-软件工程/README.md"),
                    "# 13-软件工程\n\n| 文件 | 内文 | 必读 |\n| ---- | ---- | ---- |\n| `08-intent-first.md` | x | 是 |\n\ntemplates/agents 与 templates/skills：角色卡与技能模板见 templates/qoder-plugin/README.md。\n",
                )
            }),
        ),
        (
            "E14",
            Box::new(|r: &Path| {
                write(
                    &r.join("00-编纂规则与格式规范/04-史学方法论/index.md"),
                    "# 史学方法论\n\n外部方法论参照清单。\n",
                )
            }),
        ),
    ];

    let n_cases = cases.len();
    for (code, mutate) in cases {
        write_fixture(&tmp);
        mutate(&tmp);
        let got = failed_codes(&tmp);
        if !got.iter().any(|c| c == code) {
            failures.push(format!("{} 负向夹具未被命中（实际 {:?}）", code, got));
        }
    }

    let _ = std::fs::remove_dir_all(&tmp);

    if !failures.is_empty() {
        println!("  ❌ 判据非空自检失败：");
        for f in &failures {
            println!("     - {}", f);
        }
        return 1;
    }
    println!(
        "  ✅ 判据非空自检通过：正样本 0 FAIL；E1–E8/E7b/E11/E13 {} 项负向夹具均命中",
        n_cases
    );
    0
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let mut root = root.to_path_buf();
    let mut selftest = false;
    let mut list = false;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--selftest" => selftest = true,
            "--list" => list = true,
            "--root" => {
                i += 1;
                if i < args.len() {
                    root =
                        std::fs::canonicalize(&args[i]).unwrap_or_else(|_| PathBuf::from(&args[i]));
                }
            }
            _ => {}
        }
        i += 1;
    }

    if selftest {
        return Ok(ExitCode::from(run_selftest() as u8));
    }
    if list {
        let p = paths(&root);
        println!("对象：");
        for (k, v) in [
            ("rule", &p.rule),
            ("rule_readme", &p.rule_readme),
            ("flow", &p.flow),
            ("flow_dir", &p.flow_dir),
            ("agents", &p.agents),
            ("gov", &p.gov),
            ("adr_dir", &p.adr_dir),
            ("index", &p.index),
            ("debt", &p.debt),
            ("templates", &p.templates),
            ("cmd_readme", &p.cmd_readme),
            ("registry", &p.registry),
            ("doctrine", &p.doctrine),
            ("doctrine10", &p.doctrine10),
            ("doctrine_readme", &p.doctrine_readme),
            ("templ_i", &p.templ_i),
        ] {
            println!("  {:<10} {}", k, v.display());
        }
        return Ok(ExitCode::SUCCESS);
    }

    let (rows, rule_date) = run_checks(&root);
    let fails = report(&rows, "工程实践基线门禁（第二十九件）");
    if let Some(rd) = rule_date {
        if let Ok(d) = chrono::NaiveDate::parse_from_str(&rd, "%Y-%m-%d") {
            let today = chrono::Local::now().date_naive();
            if (today - d).num_days() > 0 {
                println!(
                    "  [WARN] E6 复审日期已过：{}（不判 FAIL，但应在下批前复审）",
                    rd
                );
            }
        } else {
            println!("  [WARN] E6 复审日期格式无法解析：{}", rd);
        }
    }
    Ok(ExitCode::from(if fails == 0 { 0 } else { 1 }))
}
