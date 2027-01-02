//! `dbtool audit-renumber-guard` —— 第十七件门禁：改号同源守卫
//! （替代 `audit_renumber_guard.py`；只读，不写盘）。
//!
//! 对象：`05-卷册大纲/目录/data/outline.txt`（内容源级，改后立即回路，不等装配）。
//!
//! 两种模式（与 Python 版逐项一致）：
//!   A 静态（缺省）：逐卷核“章题号 ↔ 节号前缀”同源一致——`## 第 N 章` 之下的
//!     节行 `- N.M …` 须以同一 N 起首，出现他章号前缀即 FAIL（章号顺延而节号
//!     未随动，如 `## 第 6 章 …` 下仍为 `7.1`）。
//!   B 变更守卫 `--renamed "第38卷第10章→第38卷第11章"`（可多条）：取映射左侧
//!     的卷号与章号，扫内容源中“第X卷第Y章”（X 须等于目标卷）与“卷X第Y章”
//!     两类引用残留；匹配前后各 25 字内含历史层豁免词（历史层／自原／原卷／
//!     原第／旧第／冻结／待考／已废／演进／口径由）记豁免，非豁免残留即 FAIL。
//!   `--selftest`：八类夹具（改号／重排／改题／删除／干净件／引用残留／
//!     历史层豁免／卷号不匹配）自证判据非空。
//!
//! 输出与退出码对齐 Python：A／B 摘要与明细逐行同版式；任一命中 → stderr
//! `第十七件：FAIL` 且退出码 1，否则退出码 0。
//!
//! 已知边界（与 Python 不同处，均不影响现行内容源）：①卷号汉字无法解析时
//! Python 抛 ValueError，此处按“未知卷”处理（打印 `None`，不产生命中）；
//! ②`--renamed` 格式非法时 Python 走断言（退出码 1），此处按参数错误上抛
//! （入口统一退出码 2）；③本件无快照输入，Python 亦然。

use anyhow::{Result, bail};
use regex::Regex;
use std::fs;
use std::path::Path;
use std::process::ExitCode;
use std::sync::OnceLock;

/// 中文数字字符集（与 Python `CN` 同序）。
const CN: &str = "零一二三四五六七八九十百";

fn cn_index(ch: char) -> Option<i32> {
    CN.chars().position(|c| c == ch).map(|i| i as i32)
}

/// 单个汉字数字（多字符或非数字字符视为无法解析，等价 Python `CN.index` 抛错）。
fn single_cn(s: &str) -> Option<i32> {
    let mut it = s.chars();
    let c = it.next()?;
    if it.next().is_some() {
        return None;
    }
    cn_index(c)
}

/// 卷号汉字转整数（等价 Python `cn2int`）。
fn cn2int(s: &str) -> Option<i32> {
    if s == "百" {
        return Some(100);
    }
    if let Some(pos) = s.find('十') {
        let (left, right) = s.split_at(pos);
        let right = &right['十'.len_utf8()..];
        let right = right.split('十').next().unwrap_or("");
        let a = if left.is_empty() { 1 } else { single_cn(left)? };
        let b = if right.is_empty() {
            0
        } else {
            single_cn(right)?
        };
        return Some(a.saturating_mul(10).saturating_add(b));
    }
    single_cn(s)
}

fn vol_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(&format!("^# 第([{CN}]+)卷")).expect("静态卷题正则"))
}

fn ch_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^## 第\s*(\d+)\s*章").expect("静态章题正则"))
}

fn sec_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^- (\d+)\.(\d+) ").expect("静态节行正则"))
}

fn hist_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"(历史层|自原|原卷|原第|旧第|冻结|待考|已废|演进|口径由)")
            .expect("静态豁免词正则")
    })
}

fn vol_frag_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(&format!("^第([{CN}]+)卷")).expect("静态卷号片段正则"))
}

fn map_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^第([0-9]+)卷第([0-9]+)章").expect("静态映射正则"))
}

/// A 模式：卷内“章题号 ↔ 节号前缀”同源检查（等价 Python `check_static`）。
fn check_static(lines: &[&str]) -> Vec<(usize, String)> {
    let mut bad = Vec::new();
    let mut cur_vol: Option<i32> = None;
    let mut cur_ch: Option<u32> = None;
    for (idx, ln) in lines.iter().enumerate() {
        if let Some(c) = vol_re().captures(ln) {
            cur_vol = cn2int(&c[1]);
            cur_ch = None;
            continue;
        }
        if let Some(c) = ch_re().captures(ln) {
            cur_ch = c[1].parse::<u32>().ok();
            continue;
        }
        if let (Some(c), Some(ch)) = (sec_re().captures(ln), cur_ch) {
            let sec_ch = c[1].parse::<u32>().unwrap_or(u32::MAX);
            if sec_ch != ch {
                let vol = cur_vol.map_or_else(|| "None".to_string(), |v| v.to_string());
                bad.push((
                    idx.saturating_add(1),
                    format!(
                        "卷 {vol}：章题「第 {ch} 章」之下出现 {}.{} 节",
                        &c[1], &c[2]
                    ),
                ));
            }
        }
    }
    bad
}

/// B 模式：改号映射的引用残留检查（等价 Python `check_renamed`）。
fn check_renamed(lines: &[&str], mappings: &[(i32, i32)]) -> Result<Vec<(usize, String, String)>> {
    let mut bad = Vec::new();
    for &(vol, ch) in mappings {
        let p1 = Regex::new(&format!("第[{CN}]+卷第\\s*{ch}\\s*章"))?;
        let p2 = Regex::new(&format!("卷\\s*{vol}\\s*第\\s*{ch}\\s*章"))?;
        for (idx, ln) in lines.iter().enumerate() {
            let chars: Vec<char> = ln.chars().collect();
            for (pat, is_p1) in [(&p1, true), (&p2, false)] {
                for m in pat.find_iter(ln) {
                    let frag = m.as_str();
                    let other_vol = is_p1
                        && vol_frag_re()
                            .captures(frag)
                            .is_some_and(|vm| cn2int(&vm[1]) != Some(vol));
                    if other_vol {
                        continue;
                    }
                    let char_start = ln[..m.start()].chars().count();
                    let char_end = char_start.saturating_add(frag.chars().count());
                    let lo = char_start.saturating_sub(25);
                    let hi = (char_end.saturating_add(25)).min(chars.len());
                    let st: String = chars[lo..hi].iter().collect();
                    if hist_re().is_match(&st) {
                        continue;
                    }
                    let head: String = chars[..90.min(chars.len())].iter().collect();
                    bad.push((idx.saturating_add(1), frag.to_string(), head));
                }
            }
        }
    }
    Ok(bad)
}

fn parse_mapping(spec: &str) -> Result<(i32, i32)> {
    let caps = map_re()
        .captures(spec)
        .ok_or_else(|| anyhow::anyhow!("映射格式：{spec}"))?;
    Ok((caps[1].parse()?, caps[2].parse()?))
}

fn fmt_maps(maps: &[(i32, i32)]) -> String {
    let inner = maps
        .iter()
        .map(|(v, c)| format!("({v}, {c})"))
        .collect::<Vec<_>>()
        .join(", ");
    format!("[{inner}]")
}

struct Args {
    renamed: Vec<String>,
    selftest: bool,
}

fn parse(argv: &[String]) -> Result<Args> {
    let mut args = Args {
        renamed: Vec::new(),
        selftest: false,
    };
    let mut it = argv.iter();
    while let Some(a) = it.next() {
        match a.as_str() {
            "--renamed" => {
                let v = it
                    .next()
                    .ok_or_else(|| anyhow::anyhow!("--renamed 需要参数"))?;
                args.renamed.push(v.clone());
            }
            "--selftest" => args.selftest = true,
            other => bail!("未知参数：{other}"),
        }
    }
    Ok(args)
}

pub fn run(repo: &Path, argv: &[String]) -> Result<ExitCode> {
    let args = parse(argv)?;
    if args.selftest {
        return selftest();
    }

    let src = repo
        .join("05-卷册大纲")
        .join("目录")
        .join("data")
        .join("outline.txt");
    let raw = fs::read_to_string(&src)?;
    // Python `io.open` 默认通用换行：CRLF／CR 均归一为 LF。
    let normalized = raw.replace("\r\n", "\n").replace('\r', "\n");
    let lines: Vec<&str> = normalized.split('\n').collect();

    let bad_a = check_static(&lines);
    println!(
        "第十七件·改号同源守卫 ｜ A 静态：章节错位 {} 处",
        bad_a.len()
    );
    for (i, msg) in &bad_a {
        println!("  ❌ L{i} {msg}");
    }

    let mut bad_b = Vec::new();
    if !args.renamed.is_empty() {
        let mut maps = Vec::new();
        for spec in &args.renamed {
            maps.push(parse_mapping(spec)?);
        }
        bad_b = check_renamed(&lines, &maps)?;
        println!(
            "第十七件·改号同源守卫 ｜ B 映射 {}：引用残留 {} 处",
            fmt_maps(&maps),
            bad_b.len()
        );
        for (i, frag, ln) in &bad_b {
            println!("  ❌ L{i} {frag} | {ln}");
        }
    }

    if !bad_a.is_empty() || !bad_b.is_empty() {
        eprintln!("第十七件：FAIL");
        return Ok(ExitCode::from(1));
    }
    println!(
        "第十七件：PASS（A 静态 0；B {}）",
        if args.renamed.is_empty() {
            "未启用"
        } else {
            "0 残留"
        }
    );
    Ok(ExitCode::SUCCESS)
}

fn ensure(cond: bool, detail: impl FnOnce() -> String) -> Result<()> {
    if cond {
        Ok(())
    } else {
        bail!("selftest 夹具命中不符：{}", detail())
    }
}

fn selftest() -> Result<ExitCode> {
    // 一：改号——章题 6 与节前缀 7 错位。
    let l1 = ["# 第一卷 测试", "## 第 6 章 甲", "- 7.1 错位节"];
    let b1 = check_static(&l1);
    ensure(b1.len() == 1 && b1[0].0 == 3, || format!("改号 {b1:?}"))?;

    // 二：重排——第 5 章接在 6.1 节之后，节前缀未随章号。
    let l2 = [
        "# 第一卷 测试",
        "## 第 6 章 甲",
        "- 6.1 节甲",
        "## 第 5 章 乙",
        "- 6.2 节乙",
    ];
    let b2 = check_static(&l2);
    ensure(b2.len() == 1 && b2[0].0 == 5, || format!("重排 {b2:?}"))?;

    // 三：改题——仅换章题名，节号一致，应 PASS。
    let l3 = ["# 第一卷 测试", "## 第 6 章 改后题名", "- 6.1 节"];
    ensure(check_static(&l3).is_empty(), || "改题应 PASS".into())?;

    // 四：删除——章题行删掉而节行遗留，归到上一章即错位。
    let l4 = ["# 第一卷 测试", "## 第 5 章 甲", "- 5.1 节", "- 6.1 遗节"];
    let b4 = check_static(&l4);
    ensure(b4.len() == 1 && b4[0].0 == 4, || format!("删除 {b4:?}"))?;

    // 五：干净件——汉字卷号（七十五）与章／节同源。
    let l5 = [
        "# 第七十五卷 测试",
        "## 第 3 章 甲",
        "- 3.1 节",
        "## 第 4 章 乙",
        "- 4.1 节",
    ];
    ensure(check_static(&l5).is_empty(), || "干净件应 PASS".into())?;

    // 六／七／八：引用残留、历史层豁免、卷号不匹配。
    let r6 = [
        "- x @@〔分工·迁移：与第三十八卷第 10 章分工：本体见彼章〕",
        "- y @@〔分工·迁移：原第三十八卷第 10 章之内容分归各处〕",
    ];
    let b6 = check_renamed(&r6, &[(38, 10)])?;
    ensure(b6.len() == 1 && b6[0].0 == 1, || format!("引用残留 {b6:?}"))?;
    ensure(check_renamed(&r6[1..], &[(38, 10)])?.is_empty(), || {
        "历史层豁免应 PASS".into()
    })?;
    ensure(
        check_renamed(&["- 见第三十九卷第 10 章分工"], &[(38, 10)])?.is_empty(),
        || "卷号不匹配应 PASS".into(),
    )?;

    println!(
        "第十七件 --selftest：PASS（改号／重排／改题／删除／干净件／引用残留／历史层豁免／卷号不匹配 八类夹具）"
    );
    Ok(ExitCode::SUCCESS)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cn_numerals_match_python() {
        assert_eq!(cn2int("一"), Some(1));
        assert_eq!(cn2int("十"), Some(10));
        assert_eq!(cn2int("二十"), Some(20));
        assert_eq!(cn2int("七十五"), Some(75));
        assert_eq!(cn2int("百"), Some(100));
        assert_eq!(cn2int("一百"), None);
    }

    #[test]
    fn renumbered_section_detected() {
        let lines = ["# 第一卷 测试", "## 第 6 章 甲", "- 7.1 错位节"];
        let bad = check_static(&lines);
        assert_eq!(bad.len(), 1);
        assert_eq!(bad[0].0, 3);
    }

    #[test]
    fn reorder_detected() {
        let lines = [
            "# 第一卷 测试",
            "## 第 6 章 甲",
            "- 6.1 a",
            "## 第 5 章 乙",
            "- 6.2 b",
        ];
        let bad = check_static(&lines);
        assert_eq!(bad.len(), 1);
        assert_eq!(bad[0].0, 5);
    }

    #[test]
    fn title_change_and_clean_pass() {
        assert!(check_static(&["# 第一卷 测试", "## 第 6 章 改后题名", "- 6.1 节"]).is_empty());
        assert!(check_static(&["# 第七十五卷 测试", "## 第 4 章 乙", "- 4.1 节"]).is_empty());
    }

    #[test]
    fn deleted_chapter_heading_detected() {
        let lines = ["# 第一卷 测试", "## 第 5 章 甲", "- 5.1 节", "- 6.1 遗节"];
        let bad = check_static(&lines);
        assert_eq!(bad.len(), 1);
        assert_eq!(bad[0].0, 4);
    }

    #[test]
    fn renamed_reference_detected_with_history_exemption() {
        let lines = [
            "- x @@〔分工·迁移：与第三十八卷第 10 章分工：本体见彼章〕",
            "- y @@〔分工·迁移：原第三十八卷第 10 章之内容分归各处〕",
        ];
        let bad = check_renamed(&lines, &[(38, 10)]).unwrap();
        assert_eq!(bad.len(), 1);
        assert_eq!(bad[0].0, 1);
        assert_eq!(bad[0].1, "第三十八卷第 10 章");
    }

    #[test]
    fn other_volume_reference_not_flagged() {
        assert!(
            check_renamed(&["- 见第三十九卷第 10 章分工"], &[(38, 10)])
                .unwrap()
                .is_empty()
        );
    }

    #[test]
    fn mapping_parser_takes_left_side() {
        assert_eq!(
            parse_mapping("第38卷第10章→第38卷第11章").unwrap(),
            (38, 10)
        );
        assert!(parse_mapping("第38卷10章").is_err());
    }
}
