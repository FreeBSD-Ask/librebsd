//! `dbtool audit-task-lifecycle` —— 第三十二件门禁：任务强制审计、复核与轮替（替代 audit_task_lifecycle.py）。
//!
//! 对象：任务审计台账／任务复核台账／理论缺口登记三表，`.trae/specs/` 扫描面，13 号轮替槽。
//! 判据 L1—L12：台账表头、准入行、收口行、字段与起算日、枚举、ID 唯一、复核轮次与角色、复核引用、
//! 轮替阈值与指针、轮替件逐字（sha256）与无全文／无双源、规则与登记接线、理论适用性。
//!
//! 用法：`dbtool audit-task-lifecycle [--selftest|--list|--root <仓库根>]`。0 通过／1 不通过／2 台账或扫描面缺失。
//! 依赖：regex、sha2、chrono（均已在工作区依赖内）；无 unsafe。

use anyhow::Result;
use chrono::NaiveDate;
use regex::Regex;
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet};
use std::path::{Path, PathBuf};
use std::process::ExitCode;

const SCRIPT_REF: &str = "audit_task_lifecycle.rs";

fn effective() -> NaiveDate {
    NaiveDate::from_ymd_opt(2026, 10, 22).unwrap()
}
const AUDIT_COLS: [&str; 15] = [
    "任务 ID",
    "任务名",
    "类型",
    "风险级别",
    "承担者",
    "起算日",
    "准入结论",
    "准入证据",
    "复核轮次",
    "最新复核 ID",
    "理论适用性",
    "收口结论",
    "收口证据",
    "changelog",
    "复审触发",
];
const REVIEW_COLS: [&str; 11] = [
    "复核 ID",
    "任务 ID",
    "轮次",
    "角色",
    "时间",
    "输入版本",
    "判据",
    "结论",
    "发现项",
    "处置",
    "证据",
];
const TG_COLS: [&str; 10] = [
    "编号",
    "理论条款",
    "不满足处",
    "项目证据",
    "增补或修订建议",
    "落地载体",
    "优先级",
    "采纳状态",
    "失效条件",
    "复审触发",
];
const TYPES: [&str; 10] = [
    "纯文档",
    "缺陷修复",
    "需求／范围",
    "平台／依赖",
    "紧急修复",
    "内容编纂",
    "数据迁移",
    "外部采集",
    "AI 生成",
    "长线战役",
];
const RISKS: [&str; 2] = ["普通", "高风险"];
const ADMIT: [&str; 2] = ["PASS", "FAIL"];
const CLOSE: [&str; 4] = ["PASS", "FAIL", "未收口", "不适用"];
const REVIEW_VERDICT: [&str; 3] = ["PASS", "FAIL", "不适用"];
const ROLES: [&str; 4] = ["作者", "复核子代理", "独立复核", "ykla"];
const TG_STATUS: [&str; 4] = ["采纳", "部分采纳", "不采纳", "待定"];
const PLACEHOLDER: [&str; 7] = ["", "—", "-", "／", "/", "待复核", "复核中"];

fn role_alias(role: &str) -> Option<&'static str> {
    match role {
        "主理人" => Some("ykla"),
        "独立复核子代理" => Some("复核子代理"),
        _ => None,
    }
}

struct Paths {
    audit: PathBuf,
    review: PathBuf,
    tg: PathBuf,
    rule: PathBuf,
    flow: PathBuf,
    flow_dir: PathBuf,
    rotation_rule: PathBuf,
    rule_readme: PathBuf,
    cmd_readme: PathBuf,
    agents: PathBuf,
    registry: PathBuf,
    archive: PathBuf,
    archive_index: PathBuf,
    specs: PathBuf,
}

fn paths(root: &Path) -> Paths {
    let rule_dir = root.join("00-编纂规则与格式规范").join("01-规则");
    let gov = root.join("01-项目管理").join("02-工程决策与技术债");
    let archive = root
        .join("01-项目管理")
        .join("01-编纂规划与报告归档")
        .join("长线任务归档总登记表")
        .join("13-任务审计与复核轮替");
    Paths {
        audit: gov.join("任务审计台账.md"),
        review: gov.join("任务复核台账.md"),
        tg: gov.join("软件工程理论缺口与增补登记.md"),
        rule: rule_dir.join("工程实践规则.md"),
        flow: rule_dir.join("流程规则.md"),
        flow_dir: rule_dir.join("流程规则"),
        rotation_rule: rule_dir.join("任务轮替与归档规则.md"),
        rule_readme: rule_dir.join("README.md"),
        cmd_readme: rule_dir.join("脚本与命令").join("README.md"),
        agents: root.join("AGENTS.md"),
        registry: rule_dir
            .join("脚本与命令")
            .join("rust")
            .join("crates")
            .join("dbtool")
            .join("src")
            .join("gate_registry.rs"),
        archive: archive.clone(),
        archive_index: archive.join("index.md"),
        specs: root.join(".trae").join("specs"),
    }
}

fn read(path: &Path) -> String {
    match std::fs::read(path) {
        Ok(b) => String::from_utf8_lossy(&b).into_owned(),
        Err(_) => String::new(),
    }
}

fn flow_layer_text(p: &Paths) -> String {
    let mut parts = vec![read(&p.flow)];
    if p.flow_dir.is_dir() {
        let mut fs: Vec<PathBuf> = std::fs::read_dir(&p.flow_dir)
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
        fs.sort();
        for f in fs {
            parts.push(read(&f));
        }
    }
    parts.join("\n")
}

fn split_row(line: &str) -> Vec<String> {
    let mut s = line.trim();
    if let Some(rest) = s.strip_prefix('|') {
        s = rest;
    }
    if let Some(rest) = s.strip_suffix('|') {
        s = rest;
    }
    s.split('|').map(|c| c.trim().to_string()).collect()
}

#[derive(Clone)]
struct TblRow {
    cells: BTreeMap<String, String>,
    raw: String,
}
impl TblRow {
    fn get(&self, k: &str) -> String {
        self.cells.get(k).cloned().unwrap_or_default()
    }
}

fn parse_table(
    path: &Path,
    required: &[&str],
    exact: Option<&[&str]>,
) -> (Vec<String>, Vec<TblRow>, Option<String>) {
    let text = read(path);
    let lines: Vec<&str> = text.lines().collect();
    let sep_re = Regex::new(r"^:?-+:?$").unwrap();
    for (idx, line) in lines.iter().enumerate() {
        if !line.trim().starts_with('|') {
            continue;
        }
        let cells = split_row(line);
        if required.iter().all(|c| cells.iter().any(|x| x == c)) {
            if let Some(ex) = exact {
                let eq =
                    cells.len() == ex.len() && cells.iter().zip(ex.iter()).all(|(a, b)| a == b);
                if !eq {
                    return (
                        vec![],
                        vec![],
                        Some(format!(
                            "表头不符：期望 {}；实际 {}",
                            ex.join("／"),
                            cells.join("／")
                        )),
                    );
                }
            }
            let mut rows: Vec<TblRow> = Vec::new();
            for line2 in lines.iter().skip(idx + 1) {
                if !line2.trim().starts_with('|') {
                    break;
                }
                let mut cells2 = split_row(line2);
                if !cells2.is_empty() && cells2.iter().all(|c| sep_re.is_match(c)) {
                    continue;
                }
                if cells2.len() < cells.len() {
                    cells2.resize(cells.len(), String::new());
                }
                let mut map = BTreeMap::new();
                for (k, v) in cells.iter().zip(cells2.iter()) {
                    map.insert(k.clone(), v.clone());
                }
                rows.push(TblRow {
                    cells: map,
                    raw: line2.trim().to_string(),
                });
            }
            return (cells, rows, None);
        }
    }
    (
        vec![],
        vec![],
        Some(format!("未找到含 {} 的表", required.join("／"))),
    )
}

fn quarter(d: NaiveDate) -> String {
    use chrono::Datelike;
    format!("{}-Q{}", d.year(), (d.month() - 1) / 3 + 1)
}

fn parse_date(value: &str) -> Option<NaiveDate> {
    NaiveDate::parse_from_str(value.trim(), "%Y-%m-%d").ok()
}

fn is_placeholder(value: &str) -> bool {
    PLACEHOLDER.contains(&value.trim())
}

fn slug_date(slug: &str) -> Option<NaiveDate> {
    let compact = Regex::new(r"(20\d{2})(\d{2})(\d{2})$").unwrap();
    if let Some(c) = compact.captures(slug) {
        let y = c.get(1).unwrap().as_str().parse::<i32>().ok();
        let m = c.get(2).unwrap().as_str().parse::<u32>().ok();
        let d = c.get(3).unwrap().as_str().parse::<u32>().ok();
        if let (Some(y), Some(m), Some(d)) = (y, m, d) {
            return NaiveDate::from_ymd_opt(y, m, d);
        }
    }
    let dashed = Regex::new(r"(20\d{2})-(\d{2})-(\d{2})$").unwrap();
    if let Some(c) = dashed.captures(slug) {
        let y = c.get(1).unwrap().as_str().parse::<i32>().ok();
        let m = c.get(2).unwrap().as_str().parse::<u32>().ok();
        let d = c.get(3).unwrap().as_str().parse::<u32>().ok();
        if let (Some(y), Some(m), Some(d)) = (y, m, d) {
            return NaiveDate::from_ymd_opt(y, m, d);
        }
    }
    None
}

fn is_exempt(slug: &str, spec: &Path) -> bool {
    if let Some(d) = slug_date(slug) {
        return d < effective();
    }
    match std::fs::metadata(spec).and_then(|m| m.created()) {
        Ok(t) => {
            let dt: chrono::DateTime<chrono::Local> = t.into();
            dt.date_naive() < effective()
        }
        Err(_) => true,
    }
}

fn spec_slugs(root: &Path) -> Vec<String> {
    let base = root.join(".trae").join("specs");
    if !base.is_dir() {
        return vec![];
    }
    let mut dirs: Vec<PathBuf> = std::fs::read_dir(&base)
        .into_iter()
        .flatten()
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.is_dir())
        .collect();
    dirs.sort();
    let mut out = vec![];
    for d in dirs {
        let name = d
            .file_name()
            .and_then(|n| n.to_str())
            .unwrap_or("")
            .to_string();
        let spec = d.join("spec.md");
        if !spec.is_file() {
            continue;
        }
        if is_exempt(&name, &spec) {
            continue;
        }
        out.push(name);
    }
    out
}

fn tasks_state(path: &Path) -> Option<(usize, usize)> {
    let text = read(path);
    let re = Regex::new(r"(?m)^\s*-\s*\[(x|X| )\]").unwrap();
    let boxes: Vec<String> = re
        .captures_iter(&text)
        .map(|c| c.get(1).map(|m| m.as_str().to_string()).unwrap_or_default())
        .collect();
    if boxes.is_empty() {
        return None;
    }
    let total = boxes.len();
    let done = boxes.iter().filter(|b| b.to_lowercase() == "x").count();
    Some((total, done))
}

fn has_checked_box(path: &Path) -> bool {
    matches!(tasks_state(path), Some((_, done)) if done > 0)
}

struct Check {
    rid: &'static str,
    name: &'static str,
    ok: bool,
    detail: String,
}

fn run_checks(root: &Path) -> Vec<Check> {
    let p = paths(root);
    let mut rows: Vec<Check> = Vec::new();

    // L1 台账存在与表头
    let missing: Vec<String> = [&p.audit, &p.review, &p.tg]
        .iter()
        .filter(|x| !x.is_file())
        .map(|x| x.display().to_string())
        .collect();
    if !missing.is_empty() {
        rows.push(Check {
            rid: "L1",
            name: "台账存在与表头",
            ok: false,
            detail: format!("缺失：{}", missing.join("、")),
        });
        return rows;
    }
    let (_audit_header, audit_rows, audit_err) =
        parse_table(&p.audit, &["任务 ID"], Some(&AUDIT_COLS));
    let (_review_header, review_rows, review_err) =
        parse_table(&p.review, &["复核 ID"], Some(&REVIEW_COLS));
    let (_tg_header, tg_rows, tg_err) = parse_table(&p.tg, &["编号", "采纳状态"], Some(&TG_COLS));
    let errs: Vec<String> = [audit_err, review_err, tg_err]
        .into_iter()
        .flatten()
        .collect();
    rows.push(Check {
        rid: "L1",
        name: "台账存在与表头",
        ok: errs.is_empty(),
        detail: if errs.is_empty() {
            "三表表头齐全".to_string()
        } else {
            errs.join("；")
        },
    });
    if !errs.is_empty() {
        return rows;
    }

    let audit: Vec<TblRow> = audit_rows
        .iter()
        .filter(|r| !is_placeholder(&r.get("任务 ID")))
        .cloned()
        .collect();
    let review: Vec<TblRow> = review_rows
        .iter()
        .filter(|r| !is_placeholder(&r.get("复核 ID")))
        .map(|r| {
            let mut rr = r.clone();
            let role = rr.get("角色").trim().to_string();
            if let Some(alias) = role_alias(&role) {
                rr.cells.insert("角色".to_string(), alias.to_string());
            }
            rr
        })
        .collect();
    let tg: Vec<TblRow> = tg_rows
        .iter()
        .filter(|r| !is_placeholder(&r.get("编号")))
        .cloned()
        .collect();

    // L2 已启动的新任务有准入行
    let audit_ids: BTreeSet<String> = audit
        .iter()
        .map(|r| r.get("任务 ID").trim().to_string())
        .collect();
    let review_task_ids: BTreeSet<String> = review
        .iter()
        .map(|r| r.get("任务 ID").trim().to_string())
        .collect();
    let specs = spec_slugs(root);
    let started: Vec<String> = specs
        .iter()
        .filter(|s| {
            has_checked_box(&p.specs.join(s).join("tasks.md"))
                || audit_ids.contains(*s)
                || review_task_ids.contains(*s)
        })
        .cloned()
        .collect();
    let skipped: Vec<String> = specs
        .iter()
        .filter(|s| !started.contains(s))
        .cloned()
        .collect();
    let missing_intake: Vec<String> = started
        .iter()
        .filter(|s| !audit_ids.contains(*s))
        .cloned()
        .collect();
    let mut skip_note = String::new();
    if !skipped.is_empty() {
        let shown = skipped[..10.min(skipped.len())].join("、");
        let trunc = if skipped.len() > 10 {
            format!("…（截断，共 {} 个）", skipped.len())
        } else {
            String::new()
        };
        skip_note = format!("；未启动 {} 个计入 SKIP：{}{}", skipped.len(), shown, trunc);
    }
    let head = if !missing_intake.is_empty() {
        format!("缺准入行：{}", missing_intake.join("、"))
    } else {
        format!(
            "扫描 {} 个生效后 spec，已启动 {} 个均有准入行",
            specs.len(),
            started.len()
        )
    };
    rows.push(Check {
        rid: "L2",
        name: "生效后新任务有准入行",
        ok: missing_intake.is_empty(),
        detail: format!("{}{}", head, skip_note),
    });

    // L3 已收口任务有收口行
    let mut close_bad: Vec<String> = Vec::new();
    for slug in &specs {
        let state = tasks_state(&p.specs.join(slug).join("tasks.md"));
        let (total, done) = match state {
            Some(v) => v,
            None => continue,
        };
        if total == 0 || done < total {
            continue;
        }
        let row = audit.iter().find(|r| r.get("任务 ID").trim() == slug);
        let row = match row {
            Some(r) => r,
            None => {
                close_bad.push(format!("{} 无审计行", slug));
                continue;
            }
        };
        if row.get("收口结论").trim() != "PASS" {
            close_bad.push(format!("{} 收口结论={}", slug, row.get("收口结论")));
        } else if is_placeholder(&row.get("收口证据")) || is_placeholder(&row.get("changelog"))
        {
            close_bad.push(format!("{} 缺收口证据或 changelog", slug));
        }
    }
    rows.push(Check {
        rid: "L3",
        name: "已收口任务有收口行",
        ok: close_bad.is_empty(),
        detail: if close_bad.is_empty() {
            "已勾选任务均有 PASS 收口行".to_string()
        } else {
            close_bad.join("；")
        },
    });

    // L4 字段齐全、起算日不早于生效日
    let required = [
        "任务 ID",
        "任务名",
        "类型",
        "风险级别",
        "承担者",
        "起算日",
        "准入结论",
        "准入证据",
        "复核轮次",
        "最新复核 ID",
        "理论适用性",
        "收口结论",
        "复审触发",
    ];
    let mut field_bad: Vec<String> = Vec::new();
    for r in &audit {
        let tid = r.get("任务 ID");
        let open_row = !["PASS", "不适用"].contains(&r.get("收口结论").trim());
        let need: Vec<&str> = required
            .iter()
            .copied()
            .filter(|k| !(*k == "最新复核 ID" && open_row))
            .collect();
        let miss: Vec<&str> = need
            .iter()
            .copied()
            .filter(|k| is_placeholder(&r.get(k)))
            .collect();
        if !miss.is_empty() {
            field_bad.push(format!("{} 缺 {}", tid, miss.join("、")));
            continue;
        }
        match parse_date(&r.get("起算日")) {
            None => field_bad.push(format!("{} 起算日不可解析", tid)),
            Some(d) => {
                if d < effective() {
                    field_bad.push(format!("{} 起算日 {} 早于生效日", tid, d));
                }
            }
        }
        match r.get("复核轮次").parse::<i32>() {
            Ok(n) => {
                if n <= 0 {
                    field_bad.push(format!("{} 复核轮次非正", tid));
                }
            }
            Err(_) => field_bad.push(format!("{} 复核轮次非整数", tid)),
        }
        if ["PASS", "不适用"].contains(&r.get("收口结论").trim()) {
            let ev = r.get("收口证据");
            if is_placeholder(&ev) || is_placeholder(&r.get("changelog")) {
                field_bad.push(format!("{} 收口 PASS 但缺收口证据或 changelog", tid));
            } else {
                for token in ["已知限制=", "轮替=", "归档="] {
                    if !ev.contains(token) {
                        field_bad.push(format!("{} 收口证据缺 {}", tid, token));
                    }
                }
                if !["git=", "备份=", "prebak="].iter().any(|t| ev.contains(t)) {
                    field_bad.push(format!(
                        "{} 收口证据缺 git=／备份=（历史 prebak= 仍认）",
                        tid
                    ));
                }
            }
        }
    }
    rows.push(Check {
        rid: "L4",
        name: "字段齐全、起算日合规",
        ok: field_bad.is_empty(),
        detail: if field_bad.is_empty() {
            format!("{} 行字段齐全", audit.len())
        } else {
            field_bad.join("；")
        },
    });

    // L5 枚举合法
    let mut enum_bad: Vec<String> = Vec::new();
    for r in &audit {
        let tid = r.get("任务 ID");
        if !TYPES.contains(&r.get("类型").as_str()) {
            enum_bad.push(format!("{} 类型={}", tid, r.get("类型")));
        }
        if !RISKS.contains(&r.get("风险级别").as_str()) {
            enum_bad.push(format!("{} 风险级别={}", tid, r.get("风险级别")));
        }
        if !ADMIT.contains(&r.get("准入结论").as_str()) {
            enum_bad.push(format!("{} 准入结论={}", tid, r.get("准入结论")));
        }
        if !CLOSE.contains(&r.get("收口结论").as_str()) {
            enum_bad.push(format!("{} 收口结论={}", tid, r.get("收口结论")));
        }
    }
    for r in &review {
        if !REVIEW_VERDICT.contains(&r.get("结论").as_str()) {
            enum_bad.push(format!("{} 复核结论={}", r.get("复核 ID"), r.get("结论")));
        }
        if !ROLES.contains(&r.get("角色").as_str()) {
            enum_bad.push(format!("{} 角色={}", r.get("复核 ID"), r.get("角色")));
        }
    }
    rows.push(Check {
        rid: "L5",
        name: "枚举合法",
        ok: enum_bad.is_empty(),
        detail: if enum_bad.is_empty() {
            "枚举全部合法".to_string()
        } else {
            enum_bad.join("；")
        },
    });

    // L6 任务 ID 唯一
    let mut seen: BTreeSet<String> = BTreeSet::new();
    let mut dup: Vec<String> = Vec::new();
    for r in &audit {
        let tid = r.get("任务 ID");
        if seen.contains(&tid) {
            dup.push(tid.clone());
        }
        seen.insert(tid);
    }
    rows.push(Check {
        rid: "L6",
        name: "任务 ID 唯一",
        ok: dup.is_empty(),
        detail: if dup.is_empty() {
            "无重复".to_string()
        } else {
            let u: BTreeSet<String> = dup.iter().cloned().collect();
            format!("重复：{}", u.into_iter().collect::<Vec<_>>().join("、"))
        },
    });

    // L7 复核轮次与角色合规
    let mut review_by_task: BTreeMap<String, Vec<TblRow>> = BTreeMap::new();
    for r in &review {
        review_by_task
            .entry(r.get("任务 ID"))
            .or_default()
            .push(r.clone());
    }
    let mut role_bad: Vec<String> = Vec::new();
    let mut role_warn: Vec<String> = Vec::new();
    for r in &audit {
        let tid = r.get("任务 ID");
        let rs = review_by_task.get(&tid).cloned().unwrap_or_default();
        let declared: Option<i32> = r.get("复核轮次").parse::<i32>().ok();
        let risk = r.get("风险级别");
        let need = if risk == "高风险" { 3 } else { 2 };
        let settled = ["PASS", "不适用"].contains(&r.get("收口结论").trim());
        let mut gated: Vec<String> = Vec::new();
        if let Some(d) = declared {
            if d < need {
                role_bad.push(format!("{} 声明 {} 轮、{} 至少 {} 轮", tid, d, risk, need));
            }
            if (rs.len() as i32) < d {
                gated.push(format!("{} 声明 {} 轮、实有 {} 轮", tid, d, rs.len()));
            }
        }
        if (rs.len() as i32) < need {
            gated.push(format!(
                "{} {} 实有 {} 轮、至少 {} 轮",
                tid,
                risk,
                rs.len(),
                need
            ));
        }
        if rs.iter().any(|x| x.get("角色") == "作者") {
            role_bad.push(format!("{} 存在作者自批", tid));
        }
        if risk == "高风险" && !rs.iter().any(|x| x.get("角色") == "ykla") {
            gated.push(format!("{} 高风险缺 ykla 签收", tid));
        }
        let mut nums: Vec<i32> = Vec::new();
        for x in &rs {
            match x.get("轮次").parse::<i32>() {
                Ok(n) => nums.push(n),
                Err(_) => role_bad.push(format!("{} 轮次非整数", tid)),
            }
        }
        let nset: BTreeSet<i32> = nums.iter().copied().collect();
        if nset.len() != nums.len() {
            role_bad.push(format!("{} 轮次编号重复 {:?}", tid, nums));
        } else if !nums.is_empty() {
            let mut sorted = nums.clone();
            sorted.sort();
            let expected: Vec<i32> = (1..=(nums.len() as i32)).collect();
            if sorted != expected {
                gated.push(format!("{} 轮次不连续 {:?}", tid, nums));
            }
        }
        if settled {
            role_bad.extend(gated);
        } else {
            role_warn.extend(gated);
        }
    }
    let detail = if !role_bad.is_empty() {
        let mut d = role_bad.join("；");
        if !role_warn.is_empty() {
            d.push_str("｜WARN 在途未足（不判 FAIL）：");
            d.push_str(&role_warn.join("；"));
        }
        d
    } else if !role_warn.is_empty() {
        format!("WARN 在途未足（不判 FAIL）：{}", role_warn.join("；"))
    } else {
        "轮次与角色合规".to_string()
    };
    rows.push(Check {
        rid: "L7",
        name: "复核轮次与角色合规",
        ok: role_bad.is_empty(),
        detail,
    });

    // L8 复核记录字段与引用一致
    let mut ref_bad: Vec<String> = Vec::new();
    let review_ids: BTreeSet<String> = review
        .iter()
        .map(|r| r.get("复核 ID").trim().to_string())
        .collect();
    for r in &audit {
        let tid = r.get("任务 ID");
        let latest = r.get("最新复核 ID").trim().to_string();
        if !is_placeholder(&latest) && !review_ids.contains(&latest) {
            ref_bad.push(format!("{} 最新复核 ID 悬空：{}", tid, latest));
        }
    }
    for r in &review {
        let rid = r.get("复核 ID");
        if !audit_ids.contains(r.get("任务 ID").trim()) {
            ref_bad.push(format!("{} 指向未知任务 {}", rid, r.get("任务 ID")));
        }
        let miss: Vec<&str> = ["输入版本", "判据", "结论", "证据"]
            .iter()
            .copied()
            .filter(|k| is_placeholder(&r.get(k)))
            .collect();
        if !miss.is_empty() {
            ref_bad.push(format!("{} 缺 {}", rid, miss.join("、")));
        }
    }
    rows.push(Check {
        rid: "L8",
        name: "复核记录字段与引用一致",
        ok: ref_bad.is_empty(),
        detail: if ref_bad.is_empty() {
            "引用与字段一致".to_string()
        } else {
            ref_bad.join("；")
        },
    });

    // L9 轮替阈值与指针
    let audit_bytes = std::fs::metadata(&p.audit).map(|m| m.len()).unwrap_or(0);
    let review_bytes = std::fs::metadata(&p.review).map(|m| m.len()).unwrap_or(0);
    let (_rot_header, rot_rows, _rot_err) =
        parse_table(&p.audit, &["轮替日期", "归档指针", "源行哈希"], None);
    let rotation: Vec<TblRow> = rot_rows
        .iter()
        .filter(|r| !is_placeholder(&r.get("轮替日期")))
        .cloned()
        .collect();
    let over = audit.len() > 100 || audit_bytes > 200 * 1024 || review_bytes > 200 * 1024;
    let mut rot_bad: Vec<String> = Vec::new();
    if over {
        if rotation.is_empty() {
            rot_bad.push("已超阈值但无轮替记录".to_string());
        } else {
            for r in &rotation {
                let ptr = r.get("归档指针");
                if is_placeholder(&ptr) {
                    rot_bad.push("轮替行缺归档指针".to_string());
                } else if !root.join(&ptr).exists() {
                    rot_bad.push(format!("归档指针不存在：{}", ptr));
                }
            }
        }
    }
    let mut quarter_warn = String::new();
    if rot_bad.is_empty() {
        let current_q = quarter(chrono::Local::now().date_naive());
        let closed: Vec<&TblRow> = audit
            .iter()
            .filter(|r| ["PASS", "不适用"].contains(&r.get("收口结论").as_str()))
            .collect();
        let covered: BTreeSet<String> = rotation
            .iter()
            .map(|r| r.get("覆盖季度").trim().to_string())
            .collect();
        let old_closed: Vec<String> = closed
            .iter()
            .filter(|r| match parse_date(&r.get("起算日")) {
                Some(d) => quarter(d) < current_q && !covered.contains(&quarter(d)),
                None => false,
            })
            .map(|r| r.get("任务 ID"))
            .collect();
        if !old_closed.is_empty() {
            quarter_warn = format!("WARN 跨季度未轮替：{}", old_closed.join("、"));
        }
    }
    let l9_detail = if !rot_bad.is_empty() {
        rot_bad.join("；")
    } else if !quarter_warn.is_empty() {
        quarter_warn
    } else if over {
        "已超阈值，轮替指针有效".to_string()
    } else {
        format!(
            "未超阈值（行 {}／字节 {}／{}）",
            audit.len(),
            audit_bytes,
            review_bytes
        )
    };
    rows.push(Check {
        rid: "L9",
        name: "轮替阈值与指针",
        ok: rot_bad.is_empty(),
        detail: l9_detail,
    });

    // L10 轮替件逐字、主表无全文、未收口任务未迁出
    let mut rot_bad2: Vec<String> = Vec::new();
    let mut archived_ids: BTreeSet<String> = BTreeSet::new();
    if !rotation.is_empty() {
        for r in &rotation {
            let ptr = r.get("归档指针");
            if is_placeholder(&ptr) {
                continue;
            }
            let target = root.join(&ptr);
            if !target.exists() {
                continue;
            }
            let fpath = if target.is_dir() {
                target.join("任务审计台账.md")
            } else {
                target
            };
            let (_h, arows, err) = parse_table(&fpath, &["任务 ID"], Some(&AUDIT_COLS));
            if let Some(e) = err {
                rot_bad2.push(format!("{} 无法解析：{}", ptr, e));
                continue;
            }
            for a in &arows {
                let tid = a.get("任务 ID").trim().to_string();
                if is_placeholder(&tid) {
                    continue;
                }
                archived_ids.insert(tid.clone());
                if !["PASS", "不适用"].contains(&a.get("收口结论").as_str()) {
                    rot_bad2.push(format!("{} 收录未收口任务 {}", ptr, tid));
                }
                let expected = r.get("源行哈希").trim().to_string();
                let raw = a.raw.clone();
                if is_placeholder(&expected) {
                    rot_bad2.push(format!("{} 轮替行缺源行哈希", ptr));
                } else if sha256_hex16(&raw) != expected {
                    rot_bad2.push(format!("{} 归档行哈希不符：{}", ptr, tid));
                }
            }
        }
        let both: Vec<String> = archived_ids.intersection(&audit_ids).cloned().collect();
        if !both.is_empty() {
            rot_bad2.push(format!("主表与轮替件双源：{}", both.join("、")));
        }
    }
    let l10_detail = if !rot_bad2.is_empty() {
        rot_bad2.join("；")
    } else if !rotation.is_empty() {
        format!("轮替件 {} 个任务，无双源", archived_ids.len())
    } else {
        "无轮替件".to_string()
    };
    rows.push(Check {
        rid: "L10",
        name: "轮替件完整、无双源",
        ok: rot_bad2.is_empty(),
        detail: l10_detail,
    });

    // L11 规则与登记接线
    let checks: [(&str, &PathBuf, &str); 9] = [
        ("工程实践规则", &p.rule, "任务强制审计、复核与轮替"),
        ("流程规则-准入", &p.flow, "任务准入审计"),
        ("流程规则-收口", &p.flow, "任务收口审计"),
        ("流程规则-复核", &p.flow, "独立复核"),
        ("任务轮替规则", &p.rotation_rule, "任务审计与复核台账轮替"),
        ("规则 README", &p.rule_readme, SCRIPT_REF),
        ("脚本 README", &p.cmd_readme, SCRIPT_REF),
        ("AGENTS", &p.agents, SCRIPT_REF),
        ("门禁登记表", &p.registry, SCRIPT_REF),
    ];
    let flow_text = flow_layer_text(&p);
    let mut wire_bad: Vec<String> = Vec::new();
    for (name, path, needle) in checks.iter() {
        let hay = if *path == &p.flow {
            &flow_text
        } else {
            &read(path)
        };
        if !hay.contains(needle) {
            wire_bad.push(name.to_string());
        }
    }
    if !p.archive_index.is_file() {
        wire_bad.push("13 号轮替槽 index.md".to_string());
    }
    rows.push(Check {
        rid: "L11",
        name: "规则与登记接线",
        ok: wire_bad.is_empty(),
        detail: if wire_bad.is_empty() {
            "接线齐全".to_string()
        } else {
            format!("缺：{}", wire_bad.join("、"))
        },
    });

    // L12 理论适用性
    let tg_ids: BTreeMap<String, TblRow> = tg
        .iter()
        .map(|r| (r.get("编号").trim().to_string(), r.clone()))
        .collect();
    let mut tg_bad: Vec<String> = Vec::new();
    let tg_re = Regex::new(r"TG-\d{3}").unwrap();
    for r in &audit {
        let tid = r.get("任务 ID");
        let theory = r.get("理论适用性").trim().to_string();
        if is_placeholder(&theory) {
            tg_bad.push(format!("{} 理论适用性为空", tid));
            continue;
        }
        let refs: Vec<String> = tg_re
            .find_iter(&theory)
            .map(|m| m.as_str().to_string())
            .collect();
        if refs.is_empty() && theory != "适用" {
            tg_bad.push(format!("{} 理论适用性既非“适用”也无 TG 编号", tid));
        }
        for r2 in &refs {
            if !tg_ids.contains_key(r2) {
                tg_bad.push(format!("{} 引用悬空 {}", tid, r2));
            } else if !TG_STATUS.contains(&tg_ids[r2].get("采纳状态").as_str()) {
                tg_bad.push(format!(
                    "{} 的 {} 采纳状态非法：{}",
                    tid,
                    r2,
                    tg_ids[r2].get("采纳状态")
                ));
            }
        }
    }
    rows.push(Check {
        rid: "L12",
        name: "理论适用性",
        ok: tg_bad.is_empty(),
        detail: if tg_bad.is_empty() {
            "理论适用性合规".to_string()
        } else {
            tg_bad.join("；")
        },
    });

    rows
}

fn sha256_hex16(s: &str) -> String {
    let mut h = Sha256::new();
    h.update(s.as_bytes());
    let digest = h.finalize();
    digest
        .iter()
        .take(8)
        .map(|b| format!("{:02x}", b))
        .collect()
}

fn report(rows: &[Check], title: &str) -> i32 {
    let fails = rows.iter().filter(|r| !r.ok).count();
    println!("== {} ==", title);
    for r in rows {
        println!(
            "{} {:<28} {}",
            r.rid,
            r.name,
            if r.ok { "PASS" } else { "FAIL" }
        );
        if !r.detail.is_empty() {
            println!("   {}", r.detail);
        }
    }
    println!("-- 合计：{} 项，FAIL {} --", rows.len(), fails);
    if fails == 0 { 0 } else { 1 }
}

fn write(path: &Path, text: &str) {
    if let Some(parent) = path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let _ = std::fs::write(path, text);
}

#[derive(Clone)]
struct FixtureArgs {
    intake: bool,
    close: bool,
    field: bool,
    enum_: bool,
    duplicate: bool,
    author: bool,
    rounds: i32,
    declared: Option<i32>,
    risk: &'static str,
    dangling_review: bool,
    rotation_double: bool,
    rotation_open: bool,
    bad_hash: bool,
    dangling_tg: bool,
    draft: bool,
    review_skip: bool,
    open_tasks: bool,
}
impl Default for FixtureArgs {
    fn default() -> Self {
        FixtureArgs {
            intake: true,
            close: true,
            field: true,
            enum_: true,
            duplicate: false,
            author: false,
            rounds: 3,
            declared: None,
            risk: "高风险",
            dangling_review: false,
            rotation_double: false,
            rotation_open: false,
            bad_hash: false,
            dangling_tg: false,
            draft: false,
            review_skip: false,
            open_tasks: false,
        }
    }
}

fn fixture(root: &Path, a: &FixtureArgs) {
    let p = paths(root);
    write(&p.rule, "任务强制审计、复核与轮替\n");
    write(&p.flow, "任务准入审计\n任务收口审计\n独立复核\n");
    write(&p.rotation_rule, "任务审计与复核台账轮替\n");
    write(&p.rule_readme, &format!("{}\n", SCRIPT_REF));
    write(&p.cmd_readme, &format!("{}\n", SCRIPT_REF));
    write(&p.agents, &format!("{}\n", SCRIPT_REF));
    write(&p.registry, &format!("{}\n", SCRIPT_REF));
    write(&p.archive_index, "# 13\n");

    let tid = "fixture-task-20261022";
    let theory = if a.dangling_tg { "TG-999" } else { "TG-001" };
    let close_v = if a.close { "PASS" } else { "未收口" };
    let declared_n = a.declared.unwrap_or(a.rounds);
    let latest_id = if a.rounds > 0 { "RV-1" } else { "—" };
    let evidence = if a.close {
        "git=fixture；已知限制=无；轮替=未触发；归档=fixture"
    } else {
        "—"
    };
    let changelog = if a.close { "id=1" } else { "—" };
    let name = if !a.field { "" } else { "夹具任务" };
    let type_v = if !a.enum_ {
        "杂项"
    } else {
        "需求／范围"
    };

    let mut audit_rows: Vec<String> = Vec::new();
    if a.intake {
        audit_rows.push(format!(
            "| {} | {} | {} | {} | 主代理 | 2026-10-22 | PASS | spec.md | {} | {} | {} | {} | {} | {} | 2027-01-22 |",
            tid, name, type_v, a.risk, declared_n, latest_id, theory, close_v, evidence, changelog
        ));
    }
    if a.duplicate {
        audit_rows.push(format!(
            "| {} | 重复 | 需求／范围 | 普通 | 复核子代理 | 2026-10-22 | PASS | spec.md | 2 | RV-2 | 适用 | 未收口 | — | — | 2027-01-22 |",
            tid
        ));
    }
    let header = format!(
        "| {} |\n| {} |\n",
        AUDIT_COLS.join(" | "),
        vec!["---"; AUDIT_COLS.len()].join(" | ")
    );
    let body = audit_rows.join("\n");
    write(
        &p.audit,
        &format!(
            "# 任务审计台账\n\n{}{}\n## 轮替记录\n\n| 轮替日期 | 覆盖季度 | 迁出任务数 | 归档指针 | 源行哈希 | changelog |\n| --- | --- | --- | --- | --- | --- |\n| — | — | — | — | — | — |\n",
            header,
            if body.is_empty() {
                String::new()
            } else {
                format!("{}\n", body)
            }
        ),
    );

    let mut review_rows: Vec<String> = Vec::new();
    for i in 1..=a.rounds {
        let role = if a.author && i == 1 { "作者" } else { "ykla" };
        let rid = if i == 1 {
            "RV-1".to_string()
        } else {
            format!("RV-{}", i)
        };
        review_rows.push(format!(
            "| {} | {} | {} | {} | 2026-10-22 | v{} | 判据 | PASS | 无 | 无 | 证据 |",
            rid, tid, i, role, i
        ));
    }
    if a.dangling_review {
        review_rows = review_rows
            .iter()
            .map(|r| r.replace("RV-1", "RV-X"))
            .collect();
    }
    if a.review_skip {
        review_rows = vec![];
    }
    let rheader = format!(
        "| {} |\n| {} |\n",
        REVIEW_COLS.join(" | "),
        vec!["---"; REVIEW_COLS.len()].join(" | ")
    );
    write(
        &p.review,
        &format!("# 任务复核台账\n\n{}{}\n", rheader, review_rows.join("\n")),
    );

    let theader = format!(
        "| {} |\n| {} |\n",
        TG_COLS.join(" | "),
        vec!["---"; TG_COLS.len()].join(" | ")
    );
    write(
        &p.tg,
        &format!(
            "# TG\n\n{}| TG-001 | G0–G5 | 缺口 | 证据 | 建议 | 规则 | P0 | 采纳 | 失效 | 2027-01-22 |\n",
            theader
        ),
    );

    let spec_dir = if a.draft {
        p.specs.join("fixture-draft-20261022")
    } else {
        p.specs.join(tid)
    };
    write(&spec_dir.join("spec.md"), "# fixture\n");
    let tasks_body = if a.draft {
        "- [ ] Task 1\n"
    } else if a.open_tasks {
        "- [x] Task 1\n- [ ] Task 2\n"
    } else {
        "- [x] Task 1\n"
    };
    write(&spec_dir.join("tasks.md"), tasks_body);

    if a.rotation_double || a.rotation_open {
        let arch_dir = p.archive.join("2026-Q4");
        write(&arch_dir.join("index.md"), "# archive\n");
        let close_v2 = if a.rotation_open { "未收口" } else { "PASS" };
        let arch_row = format!(
            "| {} | 归档 | 需求／范围 | 高风险 | 主代理 | 2026-10-22 | PASS | spec | 3 | RV-1 | 适用 | {} | git=fixture；已知限制=无；轮替=未触发；归档=fixture | id=1 | 2027-01-22 |",
            tid, close_v2
        );
        let row_hash = if a.bad_hash {
            "0000000000000000".to_string()
        } else {
            sha256_hex16(&arch_row)
        };
        write(
            &arch_dir.join("任务审计台账.md"),
            &format!("# 归档\n\n{}{}\n", header, arch_row),
        );
        let _ = std::fs::write(
            &p.audit,
            read(&p.audit).replace(
                "| — | — | — | — | — | — |",
                &format!(
                    "| 2026-10-22 | 2026-Q4 | 1 | 01-项目管理/01-编纂规划与报告归档/长线任务归档总登记表/13-任务审计与复核轮替/2026-Q4 | {} | id=2 |",
                    row_hash
                ),
            ),
        );
    }
}

fn failed_codes(root: &Path) -> BTreeSet<&'static str> {
    run_checks(root)
        .into_iter()
        .filter(|c| !c.ok)
        .map(|c| c.rid)
        .collect()
}

fn selftest() -> i32 {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let tmp = std::env::temp_dir().join(format!("atl_selftest_{}_{}", std::process::id(), nanos));
    let _ = std::fs::create_dir_all(&tmp);
    let root = tmp.as_path();
    println!("== dbtool audit-task-lifecycle --selftest ==");
    let cases: Vec<(&str, FixtureArgs, Option<&str>)> = vec![
        ("positive", FixtureArgs::default(), None),
        (
            "missing-intake",
            FixtureArgs {
                intake: false,
                ..Default::default()
            },
            Some("L2"),
        ),
        (
            "started-without-intake",
            FixtureArgs {
                intake: false,
                review_skip: true,
                ..Default::default()
            },
            Some("L2"),
        ),
        (
            "unstarted-without-intake",
            FixtureArgs {
                draft: true,
                ..Default::default()
            },
            None,
        ),
        (
            "missing-close",
            FixtureArgs {
                close: false,
                ..Default::default()
            },
            Some("L3"),
        ),
        (
            "missing-field",
            FixtureArgs {
                field: false,
                ..Default::default()
            },
            Some("L4"),
        ),
        (
            "bad-enum",
            FixtureArgs {
                enum_: false,
                ..Default::default()
            },
            Some("L5"),
        ),
        (
            "duplicate-id",
            FixtureArgs {
                duplicate: true,
                ..Default::default()
            },
            Some("L6"),
        ),
        (
            "author-self-review",
            FixtureArgs {
                author: true,
                ..Default::default()
            },
            Some("L7"),
        ),
        (
            "insufficient-rounds",
            FixtureArgs {
                rounds: 2,
                ..Default::default()
            },
            Some("L7"),
        ),
        (
            "ordinary-insufficient-rounds",
            FixtureArgs {
                risk: "普通",
                rounds: 1,
                ..Default::default()
            },
            Some("L7"),
        ),
        (
            "in-flight-zero-review-warn",
            FixtureArgs {
                close: false,
                rounds: 0,
                declared: Some(3),
                open_tasks: true,
                ..Default::default()
            },
            Some("!L7"),
        ),
        (
            "closed-highrisk-two-rounds",
            FixtureArgs {
                close: true,
                rounds: 2,
                declared: Some(3),
                ..Default::default()
            },
            Some("L7"),
        ),
        (
            "closed-highrisk-three-rounds",
            FixtureArgs {
                close: true,
                rounds: 3,
                declared: Some(3),
                ..Default::default()
            },
            None,
        ),
        (
            "dangling-review",
            FixtureArgs {
                dangling_review: true,
                ..Default::default()
            },
            Some("L8"),
        ),
        (
            "rotation-double",
            FixtureArgs {
                rotation_double: true,
                ..Default::default()
            },
            Some("L10"),
        ),
        (
            "rotation-open",
            FixtureArgs {
                rotation_open: true,
                ..Default::default()
            },
            Some("L10"),
        ),
        (
            "rotation-hash-mismatch",
            FixtureArgs {
                rotation_double: true,
                bad_hash: true,
                ..Default::default()
            },
            Some("L10"),
        ),
        (
            "dangling-tg",
            FixtureArgs {
                dangling_tg: true,
                ..Default::default()
            },
            Some("L12"),
        ),
    ];
    let mut ok_all = true;
    for (name, args, expect) in &cases {
        let _ = std::fs::remove_dir_all(root);
        let _ = std::fs::create_dir_all(root);
        fixture(root, args);
        let fails = failed_codes(root);
        let (passed, note) = match expect {
            None => (fails.is_empty(), String::new()),
            Some(e) if e.starts_with('!') => {
                let code = &e[1..];
                let ok = !fails.contains(code);
                let note = if ok && !fails.is_empty() {
                    format!(
                        "（{} 未判 FAIL；同夹具另有 {}，非本判据口径）",
                        code,
                        fails.iter().cloned().collect::<Vec<_>>().join("、")
                    )
                } else {
                    String::new()
                };
                (ok, note)
            }
            Some(e) => (fails.contains(e), String::new()),
        };
        let tail = if passed {
            note
        } else {
            format!(
                "（期望 {}，实际 {:?}）",
                expect.unwrap_or("无 FAIL"),
                fails.iter().cloned().collect::<Vec<_>>()
            )
        };
        println!(
            "{:<30} {}{}",
            name,
            if passed { "PASS" } else { "FAIL" },
            tail
        );
        ok_all = ok_all && passed;
    }
    let _ = std::fs::remove_dir_all(root);
    println!(
        "-- 自检：{}/{} --",
        cases.len() - if ok_all { 0 } else { 1 },
        cases.len()
    );
    if ok_all { 0 } else { 1 }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let mut root = root.to_path_buf();
    let mut selftest_flag = false;
    let mut list = false;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--selftest" => selftest_flag = true,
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

    if selftest_flag {
        return Ok(ExitCode::from(selftest() as u8));
    }

    let p = paths(&root);
    if list {
        println!("仓库根：{}", root.display());
        for (k, v) in [
            ("audit", &p.audit),
            ("review", &p.review),
            ("tg", &p.tg),
            ("archive", &p.archive),
            ("specs", &p.specs),
        ] {
            println!("{:<8} {}", k, v.display());
        }
        println!("审计表头：{}", AUDIT_COLS.join(" | "));
        println!("复核表头：{}", REVIEW_COLS.join(" | "));
        return Ok(ExitCode::SUCCESS);
    }

    if !p.audit.is_file() || !p.review.is_file() || !p.tg.is_file() {
        println!("台账缺失：任务审计台账／任务复核台账／理论缺口登记三件必须存在");
        return Ok(ExitCode::from(2));
    }
    if !p.specs.is_dir() {
        println!("扫描面缺失：{}", p.specs.display());
        return Ok(ExitCode::from(2));
    }

    let rows = run_checks(&root);
    Ok(ExitCode::from(
        report(&rows, "任务强制审计、复核与轮替门禁（第三十二件）") as u8,
    ))
}
