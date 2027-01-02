//! `dbtool audit-silent-loss-guard` —— 第二十件：重构静默丢失守卫
//! （替代 `audit_silent_loss_guard.py`；只读）。
//!
//! 88 号文“三时点比对法”固化：T1 早期目录载体中的每一章，其章题（整题或核心词段）
//! 须在 T3 现行内容源残留，或在豁免登记表中有登记（合法改题／主题归并／待裁定），
//! 否则 FAIL。豁免表每条含去向 watch 键；watch 键在现行源消失＝豁免腐烂 FAIL。
//!
//! T1 默认载体＝仓内快照 `08-核查报告与多轮复核/重构2026/data/outline-t1-20261011.txt`
//! （2026-10-11 时点 67 卷 483 章）；`--early GIT:<commit>:<path>` 仍保留。
//! 退出码：0＝PASS；1＝FAIL／载体缺失。
#![expect(
    clippy::print_stdout,
    clippy::print_stderr,
    reason = "CLI 工具正常输出"
)]

use anyhow::{Context, Result, bail};
use regex::Regex;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};
use std::sync::OnceLock;

const UI_PANELS: [&str; 3] = ["跨卷关联图谱", "时间线视图", "结构修订史"];

/// 豁免登记表：(核心词, watch 键或 None, 理由, 登记出处)。
const EXEMPTS: &[(&str, Option<&str>, &str, &str)] = &[
    (
        "电子计算机时代的形成",
        Some("电子计算机"),
        "改题：现行卷一“电子计算机的诞生”",
        "C-12 批甄别",
    ),
    (
        "虚拟内存与地址空间",
        Some("虚拟内存"),
        "主题归并：现行“虚拟内存”12 处",
        "C-12 批甄别",
    ),
    (
        "贝克莱与伯克利市",
        Some("伯克利"),
        "改题：现行“伯克利”56 处（贝克莱译名归并）",
        "C-12 批甄别",
    ),
    (
        "分裂之后的共同遗产",
        Some("共同遗产"),
        "改题：现行“共同遗产”2 处",
        "C-12 批甄别",
    ),
    (
        "卷末史料与研究方法",
        Some("史料与方法"),
        "改题与终归：原“卷末史料与方法”章（卷40）经 157/155 批并入卷七十五各卷史料交代汇编（原 E-3 题面统一 T1.3，id=2320）",
        "C-12 批甄别·155 批复核",
    ),
    (
        "安全模型与系统加固",
        Some("安全模型"),
        "改题：现行“安全模型”11 处",
        "C-12 批甄别",
    ),
    (
        "技术专题史料总目",
        Some("史料总目"),
        "改题：现行“史料总目”1 处",
        "C-12 批甄别",
    ),
    (
        "代码审计方法论与默认安全原则",
        Some("代码审计"),
        "改题：现行“代码审计”9 处",
        "C-12 批甄别",
    ),
    (
        "可移植性与平台支持",
        Some("可移植性"),
        "改题：现行“可移植性”34 处",
        "C-12 批甄别",
    ),
    (
        "用户态与上游差异",
        Some("用户态"),
        "改题：现行“用户态”7 处",
        "C-12 批甄别",
    ),
    (
        "代码共享与上游关系",
        Some("代码共享"),
        "改题：现行“代码共享”4 处",
        "C-12 批甄别",
    ),
    (
        "分化轴的四象限",
        Some("分化轴"),
        "改题：现行“分化轴”17 处（四象限模型并入比较史章族）",
        "C-12 批甄别",
    ),
    (
        "工程哲学的横向对照",
        Some("横向比较"),
        "改题：横向对照系改“横向比较”49 处",
        "C-12 批甄别",
    ),
    (
        "符号与仪式的横向对照",
        Some("符号与仪式"),
        "改题：现行“符号与仪式”1 处（横向比较系）",
        "C-12 批甄别",
    ),
    (
        "共同体与治理文化的横向对照",
        Some("治理文化"),
        "改题：现行“治理文化”4 处（横向比较系）",
        "C-12 批甄别",
    ),
    (
        "价值与许可证观的横向对照",
        Some("横向比较"),
        "改题：横向比较系（主题入卷三十五价值观对照章族）",
        "C-12 批甄别",
    ),
    (
        "争议与神话的横向对照",
        Some("横向比较"),
        "改题：横向比较系（主题入卷三十五争议对照章族）",
        "C-12 批甄别",
    ),
    (
        "比较的方法论与判据",
        Some("历史前提"),
        "改题：现行卷三十四第 1 章“比较史的历史前提与共同基线”",
        "C-12 批甄别",
    ),
    (
        "自由的不对称与商业闭源：取而不回的结构与案例",
        Some("商业闭源"),
        "改题：现行“取而不回”1 处",
        "C-12 批甄别",
    ),
    (
        "合规认证作为形式主义的制度化",
        Some("形式主义"),
        "改题：现行“形式主义”1 处",
        "C-12 批甄别",
    ),
    (
        "许可证选择的代际差异",
        Some("版权治理"),
        "主题归并：现行卷三十九“BSD 项目的许可证政策与版权治理”等三章",
        "C-12 批甄别",
    ),
    (
        "利益分配分析的总结：自由分配是否对称",
        Some("利益分配"),
        "改题：现行“利益分配”1 处",
        "C-12 批甄别",
    ),
    (
        "许可证与治理的交叉：基金会的版权管理",
        Some("版权治理"),
        "题面归并：现行“许可证政策与版权治理”",
        "C-12 批甄别",
    ),
    (
        "低密度地区与跨区域细目",
        Some("低密度"),
        "改题：现行“低密度”2 处",
        "C-12 批甄别",
    ),
    (
        "镜像站生态：志愿者基础设施的物质史",
        Some("镜像站"),
        "改题：现行“镜像站”8 处",
        "C-12 批甄别",
    ),
    (
        "六十年分离聚合的分期总览",
        Some("分离聚合"),
        "归并：现行卷五十六“六十年分离聚合模型的历史解释”",
        "C-12 批甄别",
    ),
    (
        "分期划分的说明",
        Some("分离聚合"),
        "归并：同上（分期说明并入该章）",
        "C-12 批甄别",
    ),
    (
        "偶然性节点考：关键转折点的反事实标注",
        Some("反事实"),
        "改题：现行“反事实”2 处",
        "C-12 批甄别",
    ),
    (
        "基石与声名：丹尼斯·里奇与史蒂夫·乔布斯的对照",
        Some("乔布斯"),
        "改题：现行“乔布斯”1 处（声名分配章）",
        "C-12 批甄别",
    ),
    (
        "被记住者名录：人物志作为记忆装置",
        Some("人物志"),
        "改题：现行“人物志”1 处",
        "C-12 批甄别",
    ),
    (
        "记忆史方法论：记忆变形五类型与本书的自我限制",
        Some("记忆变形"),
        "改题：现行“记忆变形”1 处（记忆研究章）",
        "C-12 批甄别",
    ),
    (
        "小型机产业的兴衰与终局",
        Some("主机与小型机产业的格局与兴衰"),
        "改题：现行卷3 第2章",
        "P92 门禁同步",
    ),
    (
        "网络代码的作者与署名",
        Some("网络代码的作者群"),
        "改题：现行卷27 4.1",
        "P92 门禁同步",
    ),
    (
        "开源治理的制度化：从企业采纳到开源办公室",
        Some("开源治理的组织化"),
        "改题：现行卷31 第2章",
        "P92 门禁同步",
    ),
    (
        "安全机制的架构适配",
        Some("多架构内核安全机制一致性"),
        "归并：现行卷42 2.13",
        "P92 门禁同步",
    ),
    (
        "虚拟化与现代运行环境",
        Some("虚拟化与运行环境"),
        "改题：现行卷38 第10章",
        "P92 门禁同步",
    ),
    (
        "宽松许可证的类型与许可证兼容性",
        Some("许可证兼容"),
        "归并：现行卷56 5.8／5.10",
        "P92 门禁同步",
    ),
    (
        "合规数据与法律史方法",
        Some("自动化合规数据"),
        "归并：现行卷59 5.2",
        "P92 门禁同步",
    ),
    (
        "卷末史料与方法",
        Some("书目述评"),
        "改题＋外迁：28 号文书评挂靠改造后章级题名取消，述评改为编号小节挂靠宿主章，全文外迁 12-重构大纲书目述评/",
        "T1 重定基线批",
    ),
    (
        "习俗与仪式",
        Some("习俗"),
        "改题/归并：现行“传言、都市传说与习俗”三章（卷十一/卷二十九/卷六十三）与“符号与仪式”横向比较章承接",
        "T1 重定基线批",
    ),
    (
        "ui.search.title",
        None,
        "UI 面板模板串，非章题",
        "P92 门禁同步",
    ),
    ("ui.graph.h3", None, "UI 面板模板串，非章题", "P92 门禁同步"),
    ("ui.tl.h3", None, "UI 面板模板串，非章题", "P92 门禁同步"),
    ("ui.rv.h3", None, "UI 面板模板串，非章题", "P92 门禁同步"),
];

fn stop_prefix_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^第\s*\d+\s*章\s*").expect("stop prefix"))
}

fn early_h3_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"<h3[^>]*>([^<]{4,120})</h3>").expect("h3 regex"))
}

fn outline_ch_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"(?m)^##\s*第\s*\d+\s*章\s*(.+?)\s*$").expect("outline chapter regex")
    })
}

fn split_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"[：:，,、（）()\[\]／/·—\s]+").expect("core word split regex"))
}

fn strip_prefix(s: &str) -> String {
    stop_prefix_re().replace(s, "").to_string()
}

fn extract_chapter_titles_early(html: &str) -> Vec<String> {
    let mut titles = Vec::new();
    for c in early_h3_re().captures_iter(html) {
        let raw = c.get(1).map_or("", |m| m.as_str());
        let t = raw.replace("&amp;", "&").trim().to_string();
        if UI_PANELS.iter().any(|p| t.contains(p)) {
            continue;
        }
        titles.push(strip_prefix(&t));
    }
    titles
}

fn core_words(title: &str) -> Vec<String> {
    let t = strip_prefix(title);
    split_re()
        .split(&t)
        .filter(|s| s.chars().count() >= 2)
        .map(ToString::to_string)
        .collect()
}

fn extract_chapter_titles_outline(text: &str) -> Vec<String> {
    let mut titles = Vec::new();
    for c in outline_ch_re().captures_iter(text) {
        let m = c.get(1).map_or("", |x| x.as_str()).trim();
        if !m.is_empty() {
            titles.push(strip_prefix(m));
        }
    }
    titles
}

fn rel_display(root: &Path, p: &Path) -> String {
    let rel = p.strip_prefix(root).unwrap_or(p);
    rel.components()
        .map(|c| c.as_os_str().to_string_lossy().into_owned())
        .collect::<Vec<_>>()
        .join(std::path::MAIN_SEPARATOR_STR)
}

fn load_early(root: &Path, spec: &str) -> Result<String> {
    if let Some(rest) = spec.strip_prefix("GIT:") {
        let Some((commit, path)) = rest.split_once(':') else {
            bail!("--early GIT:<commit>:<path> 形制错误");
        };
        let out = Command::new(exe_resolve::resolve("git"))
            .args(["show", &format!("{commit}:{path}")])
            .current_dir(root)
            .output()
            .context("git show 启动失败")?;
        if !out.status.success() {
            bail!(
                "git show 失败：{}",
                String::from_utf8_lossy(&out.stderr)
                    .chars()
                    .take(300)
                    .collect::<String>()
            );
        }
        return Ok(String::from_utf8_lossy(&out.stdout).into_owned());
    }
    let p = PathBuf::from(spec);
    let p = if p.is_absolute() { p } else { root.join(p) };
    if !p.is_file() {
        bail!(
            "T1 载体缺失：{spec}（旁路副本已按 2026-10-23 封禁令清除，请用 --early GIT:<commit>:<path> 指向 Git 历史）"
        );
    }
    fs::read_to_string(&p).with_context(|| format!("读取失败：{}", p.display()))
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
    let early = r"<h3>第 3 章 进程管理</h3><h3>跨卷关联图谱</h3><h3>第 4 章 A&amp;B</h3>";
    check(
        "早期 h3 提取＋UI 面板过滤＋去章前缀",
        extract_chapter_titles_early(early) == vec!["进程管理".to_string(), "A&B".to_string()],
    );
    let out = "## 第 1 章 概述\n## 第 2 章 内核\n## 非章行\n";
    check(
        "现行源章标题提取",
        extract_chapter_titles_outline(out) == vec!["概述".to_string(), "内核".to_string()],
    );
    check("去章前缀", strip_prefix("第 12 章 x") == "x");
    check(
        "核心词切分（≥2 字）",
        core_words("第 1 章 进程管理：调度") == vec!["进程管理".to_string(), "调度".to_string()],
    );
    if fails == 0 {
        println!("[PASS] silent-loss-guard selftest 全过");
        Ok(ExitCode::from(0))
    } else {
        println!("[FAIL] silent-loss-guard selftest 失败 {fails} 项");
        Ok(ExitCode::from(1))
    }
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut early = root
        .join("08-核查报告与多轮复核/重构2026/data/outline-t1-20261011.txt")
        .to_string_lossy()
        .into_owned();
    let mut outline_path = root
        .join("05-卷册大纲/目录/data/outline.txt")
        .to_string_lossy()
        .into_owned();
    let mut i = 0;
    while i < argv.len() {
        match argv[i].as_str() {
            "--selftest" => return selftest(),
            "--early" => {
                i += 1;
                early = argv.get(i).context("--early 缺参数值")?.clone();
            }
            "--outline" => {
                i += 1;
                outline_path = argv.get(i).context("--outline 缺参数值")?.clone();
            }
            other => bail!("未知参数：{other}"),
        }
        i += 1;
    }

    let early_text = match load_early(root, &early) {
        Ok(t) => t,
        Err(e) => {
            eprintln!("{e}");
            return Ok(ExitCode::from(1));
        }
    };
    let op = PathBuf::from(&outline_path);
    let op = if op.is_absolute() { op } else { root.join(op) };
    let outline = fs::read_to_string(&op).with_context(|| format!("读取失败：{}", op.display()))?;

    let titles = if early_text.contains("<h3") {
        extract_chapter_titles_early(&early_text)
    } else {
        extract_chapter_titles_outline(&early_text)
    };

    println!("{}", "=".repeat(72));
    println!("第二十件：重构静默丢失守卫（88 号文三时点比对法固化）");
    let early_display = {
        let pb = PathBuf::from(&early);
        let abs = if pb.is_absolute() {
            pb.clone()
        } else {
            root.join(&pb)
        };
        if abs.is_file() {
            rel_display(root, &abs)
        } else {
            early.clone()
        }
    };
    println!("  T1 早期载体：{early_display}（章 {}）", titles.len());
    println!(
        "  T3 现行内容源：{}",
        op.file_name()
            .map_or_default(|s| s.to_string_lossy().into_owned())
    );
    println!("{}", "-".repeat(72));

    // 豁免防腐烂：watch 键须仍在现行。
    for (kw, watch, _reason, src) in EXEMPTS {
        if let Some(w) = watch
            && !outline.contains(w)
        {
            println!(
                "  [FAIL] 豁免腐烂：核心词“{kw}”的去向键“{w}”已在现行内容源消失——请复核该豁免（{src}）"
            );
            return Ok(ExitCode::from(1));
        }
    }

    let mut suspect: Vec<String> = Vec::new();
    let mut exempted_ok: Vec<(String, String)> = Vec::new();
    for t in &titles {
        let words = core_words(t);
        if outline.contains(t.as_str()) || words.iter().any(|w| outline.contains(w.as_str())) {
            continue;
        }
        if let Some((kw, _, _, _)) = EXEMPTS.iter().find(|(kw, _, _, _)| t.contains(*kw)) {
            exempted_ok.push((t.clone(), (*kw).to_string()));
        } else {
            suspect.push(t.clone());
        }
    }

    println!(
        "  三时点比对：早期 {} 章 → 疑零承接 {} 章；豁免在案 {} 章（豁免表 {} 条，防腐烂校验通过）",
        titles.len(),
        suspect.len(),
        exempted_ok.len(),
        EXEMPTS.len()
    );
    for t in &suspect {
        println!("    [未豁免疑丢失]“{t}”");
    }
    if !suspect.is_empty() {
        println!(
            "第二十件：FAIL——{} 章曾为章、现行零承接且未豁免（须登记或回写）",
            suspect.len()
        );
        return Ok(ExitCode::from(1));
    }
    println!("第二十件：PASS——无未豁免的静默丢失章（88 三时点比对法固化判据）");
    Ok(ExitCode::from(0))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn title_and_core_word_rules() {
        assert_eq!(strip_prefix("第 3 章 甲：乙"), "甲：乙");
        assert!(core_words("第 3 章 甲：乙、丙").is_empty());
        assert_eq!(
            core_words("第 3 章 甲乙：乙丙、丙丁"),
            vec!["甲乙", "乙丙", "丙丁"]
        );
        let t =
            extract_chapter_titles_early("<h3>第 1 章 甲题</h3><h3>跨卷关联图谱</h3><h3>短</h3>");
        assert_eq!(t, vec!["甲题"]);
        let o = extract_chapter_titles_outline("## 第 1 章 甲题\n## 第 2 章 乙题\n");
        assert_eq!(o, vec!["甲题", "乙题"]);
    }

    #[test]
    fn exempt_table_has_watches() {
        assert!(EXEMPTS.len() > 20);
        assert!(
            EXEMPTS
                .iter()
                .any(|(kw, _, _, _)| *kw == "电子计算机时代的形成")
        );
    }
}
