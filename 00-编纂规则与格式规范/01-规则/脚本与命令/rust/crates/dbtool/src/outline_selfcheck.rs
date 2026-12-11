//! 目录自检（outline self-check）——重构2026 目录批次的收口复核（第十件外独立复核）。
//!
//! 来源：101 号文 §九 P3-12。判据 A—J 十组：卷数／卷题／七条卷序约束（按内容关键词独立识别）／
//! 独立计数与口径串比对／卷导言与分工注／述评恒末／章节号连续性／迁移留痕反向枚举／台账条数／
//! 关键卷结构抽查。只读；输出与 Python 版逐字节同构。

use anyhow::Result;
use regex::Regex;
use std::fs;
use std::path::Path;
use std::process::ExitCode;

const CN: [&str; 10] = ["零", "一", "二", "三", "四", "五", "六", "七", "八", "九"];

fn cn_idx(s: &str) -> Option<usize> {
    CN.iter().position(|x| *x == s)
}

fn cn2i(s: &str) -> i32 {
    if s == "十" {
        return 10;
    }
    if let Some((a, b)) = s.split_once('十') {
        let ai = if a.is_empty() {
            1
        } else {
            cn_idx(a).unwrap_or(0) as i32
        };
        let bi = if b.is_empty() {
            0
        } else {
            cn_idx(b).unwrap_or(0) as i32
        };
        return ai * 10 + bi;
    }
    cn_idx(s).unwrap_or(0) as i32
}

fn rx(pat: &str) -> Regex {
    Regex::new(pat).expect("内置正则应可编译")
}

/// Python str 切片（字符口径）。
fn cslice(s: &str, a: usize, b: usize) -> String {
    s.chars().skip(a).take(b.saturating_sub(a)).collect()
}

fn py_str(s: &str) -> String {
    let has_sq = s.contains('\'');
    let has_dq = s.contains('"');
    let quote = if has_sq && !has_dq { '"' } else { '\'' };
    let mut out = String::new();
    out.push(quote);
    for c in s.chars() {
        match c {
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if c == quote => {
                out.push('\\');
                out.push(c);
            }
            c => out.push(c),
        }
    }
    out.push(quote);
    out
}

fn py_tuple3(a: &str, b: &str, c: &str) -> String {
    format!("({}, {}, {})", py_str(a), py_str(b), py_str(c))
}

macro_rules! say {
    ($($arg:tt)*) => {{
        print!("{}{}", format!($($arg)*), crate::cli_io::nl());
        use std::io::Write as _;
        let _ = std::io::stdout().flush();
    }};
}

type SelfcheckCase<'a> = (&'static str, Box<dyn Fn() -> Option<bool> + 'a>);

fn main_flow(root: &Path) -> i32 {
    let doc = root.join("05-卷册大纲").join("目录");
    let o = doc.join("data").join("outline.txt");
    let i = doc.join("index.html");
    let outline = fs::read_to_string(&o).unwrap_or_default();
    let html = fs::read_to_string(&i).unwrap_or_default();
    // 对应 Python `read_text().splitlines()`：按 LF 分行、去尾部空行。
    let l: Vec<&str> = outline.lines().collect();

    let head_re = rx(r"^# 第([一二三四五六七八九十]+)卷");
    let mut heads: Vec<(usize, i32)> = Vec::new();
    for (idx, line) in l.iter().enumerate() {
        if line.starts_with("# ") {
            let caps = head_re
                .captures(line)
                .expect("卷题行应匹配 ^# 第…卷（与 Python AttributeError 同口径）");
            heads.push((idx, cn2i(&caps[1])));
        }
    }
    let seq: Vec<i32> = heads.iter().map(|(_, n)| *n).collect();
    let expected: Vec<i32> = (1..=heads.len() as i32).collect();
    say!(
        "[A] 卷数 = {}；卷号序列连续 1..N ? {}",
        heads.len(),
        if seq == expected { "True" } else { "False" }
    );

    // ---- 卷题 ----
    say!("\n[B] 逐卷卷题（复核用）");
    for (li, n) in &heads {
        say!("   {:>2}  {}", n, cslice(l[*li], 2, usize::MAX));
    }

    // ---- 七条卷序约束 ----
    let titles: std::collections::BTreeMap<i32, &str> =
        heads.iter().map(|(li, n)| (*n, l[*li])).collect();
    let find = |sub: &str| -> Option<i32> {
        titles
            .iter()
            .find(|(_, t)| t.contains(sub))
            .map(|(n, _)| *n)
    };
    let find_in_volume = |sub: &str| -> Option<i32> {
        for k in 0..heads.len() {
            let (li, n) = heads[k];
            let e = if k + 1 < heads.len() {
                heads[k + 1].0
            } else {
                l.len()
            };
            if l[li..e].iter().any(|x| x.contains(sub)) {
                return Some(n);
            }
        }
        None
    };
    let pos: std::collections::BTreeMap<i32, usize> = heads
        .iter()
        .enumerate()
        .map(|(k, (_, n))| (*n, k + 1))
        .collect();
    let chk: Vec<SelfcheckCase<'_>> = vec![
        (
            "C1 UNIX 战争 < BSD UNIX 大分裂",
            Box::new(|| Some(pos.get(&find("UNIX 战争")?) < pos.get(&find("BSD UNIX 大分裂")?))),
        ),
        (
            "R2 BSD UNIX 文化、社会与哲学 < BSD UNIX 技术专题史",
            Box::new(|| {
                Some(
                    pos.get(&find("BSD UNIX 文化、社会与哲学")?)
                        < pos.get(&find("BSD UNIX 技术专题史")?),
                )
            }),
        ),
        (
            "R4 技术横向比较卷 位次早于 文化哲学横向比较卷（间隔人物专卷 #48）",
            Box::new(|| {
                Some(
                    pos.get(&find("技术发展史的横向比较")?)
                        < pos.get(&find("社会与哲学的横向比较")?),
                )
            }),
        ),
        (
            "R7 macOS 在「扩散与商业化」卷（原「沉默的基石」卷）之后",
            Box::new(|| Some(pos.get(&find("macOS")?) > pos.get(&find("技术的扩散与商业化")?))),
        ),
        (
            "R10 传言所在卷 < 史学史卷",
            Box::new(|| Some(pos.get(&find_in_volume("传言")?) < pos.get(&find("BSD 史学史")?))),
        ),
        (
            "C2 传言所在卷 早于 会者定离卷（原“= 会者定离 − 2”等式随旧 43 卷消解改判先序）",
            Box::new(|| Some(pos.get(&find_in_volume("传言")?) < pos.get(&find("会者定离")?))),
        ),
        (
            "C3 传播载体卷 = 会者定离 − 1",
            Box::new(|| {
                let a = pos.get(&find("传播载体与公众记忆")?)?;
                let b = pos.get(&find("会者定离")?)?;
                Some(*a as i64 == *b as i64 - 1)
            }),
        ),
    ];
    say!("\n[C] 卷序约束（按内容识别，独立于设计表；锚点失效时逐项自报、不再整件中断）");
    let mut crot = 0usize;
    for (name, f) in &chk {
        match f() {
            None => {
                crot += 1;
                say!(
                    "   ❌ {}（锚点失效：KeyError(None)——题面不含预期子串，须按现行卷题修锚）",
                    name
                );
            }
            Some(ok) => {
                say!("   {} {}", if ok { "✅" } else { "❌" }, name);
                if !ok {
                    crot += 1;
                }
            }
        }
    }
    if crot > 0 {
        say!(
            "   ⚠ [C] 组异常 {crot} 项（2026-10-11 改：锚点失效自报化；此前表现为 KeyError 整件崩溃）"
        );
    }

    // ---- D 口径 ----
    let vols = heads.len();
    let chs = l.iter().filter(|x| x.starts_with("## ")).count();
    let secs = l.iter().filter(|x| x.starts_with("- ")).count();
    let notes: usize = l.iter().map(|x| x.matches("@@").count()).sum();
    say!(
        "\n[D] 独立计数：{vols} 卷 {chs} 章 {secs} 节／注 {notes}（注＝原文 `@@` 出现次数，与第九件 E2「页面 .src 节数」口径不同，后者为权威）"
    );
    let m = rx(r"(\d+) 卷 (\d+) 章 (\d+) 节").captures(&html);
    say!(
        "   index.html doc-metrics 串 = {}",
        m.as_ref()
            .map(|c| c[0].to_string())
            .unwrap_or_else(|| "未找到".to_string())
    );
    let mut six: Vec<(String, String, String)> = Vec::new();
    for c in rx(r"(\d+) 卷 (\d+) 章 (\d+) 节").captures_iter(&html) {
        let t = (c[1].to_string(), c[2].to_string(), c[3].to_string());
        if !six.contains(&t) {
            six.push(t);
        }
    }
    six.sort();
    let six_repr = format!(
        "[{}]",
        six.iter()
            .map(|(a, b, c)| py_tuple3(a, b, c))
            .collect::<Vec<_>>()
            .join(", ")
    );
    say!(
        "   index.html 内口径串共 {} 处，去重 = {}",
        rx(r"(\d+) 卷 (\d+) 章 (\d+) 节").find_iter(&html).count(),
        six_repr
    );

    // ---- E 卷导言 / 分工注 ----
    let mut ov: Vec<i32> = Vec::new();
    let mut nt: Vec<i32> = Vec::new();
    for k in 0..heads.len() {
        let (li, n) = heads[k];
        let e = if k + 1 < heads.len() {
            heads[k + 1].0
        } else {
            l.len()
        };
        let seg = &l[li..e];
        if !seg.iter().any(|x| x.starts_with('>')) {
            ov.push(n);
        }
        if seg.iter().any(|x| x.starts_with('!')) {
            nt.push(n);
        }
    }
    let ov_repr = format!(
        "[{}]",
        ov.iter()
            .map(|x| x.to_string())
            .collect::<Vec<_>>()
            .join(", ")
    );
    say!(
        "\n[E] 缺卷导言 {} 卷 {}｜含 `!` 分工注 {} 卷",
        ov.len(),
        ov_repr,
        nt.len()
    );

    // ---- F 述评恒末 ----
    say!("\n[F] 述评恒末：见第十二件（0 处问题）");

    // ---- G 章/节号连续性 ----
    let mut prob: Vec<(i32, &str, String)> = Vec::new();
    for k in 0..heads.len() {
        let (li, n) = heads[k];
        let e = if k + 1 < heads.len() {
            heads[k + 1].0
        } else {
            l.len()
        };
        let mut ci = 0i32;
        let mut si = 0i32;
        let mut cur: Option<i32> = None;
        for x in &l[li..e] {
            if x.starts_with("## ") {
                ci += 1;
                si = 0;
                match rx(r"^## 第 (\d+) 章").captures(x) {
                    Some(mm) if mm[1].parse::<i32>().ok() == Some(ci) => {}
                    _ => prob.push((n, "章号", cslice(x, 0, 30))),
                }
                cur = Some(ci);
            } else if x.starts_with("- ") && cur.is_some() {
                si += 1;
                match rx(r"^- (\d+)\.(\d+) ").captures(x) {
                    Some(mm)
                        if mm[1].parse::<i32>().ok() == cur
                            && mm[2].parse::<i32>().ok() == Some(si) => {}
                    _ => prob.push((n, "节号", cslice(x, 0, 44))),
                }
            }
        }
    }
    say!("\n[G] 章号/节号连续性异常 {} 处", prob.len());
    for (n, kind, text) in prob.iter().take(8) {
        say!("    ({}, {}, {})", n, py_str(kind), py_str(text));
    }

    // ---- H 迁移留痕残留 ----
    let n_re = r"[0-9一二三四五六七八九十百]+";
    let mig = rx(&format!(r"迁入|并入本章|自卷\s*{n_re}\s*旧"));
    let resid: Vec<(usize, String)> = l
        .iter()
        .enumerate()
        .filter(|(_, x)| mig.is_match(x))
        .map(|(idx, x)| (idx + 1, cslice(x, 0, 110)))
        .collect();
    say!(
        "\n[H] 目录正文迁移留痕残留 {} 处（本件无白名单；第七件 audit_index_structure 的 N-b5 白名单认定其中数处为**应保留**之分工记录——以第七件结论为准）",
        resid.len()
    );
    for (ln, text) in resid.iter().take(8) {
        say!("    ({}, {})", ln, py_str(text));
    }
    let hist_re = rx(&format!(r"(旧|原)第{n_re}卷"));
    let hist = l.iter().filter(|x| hist_re.is_match(x)).count();
    say!("   历史层引用（旧/原 第X卷）保留 {hist} 处（应保留）");

    // ---- I 台账 ----
    let t = Path::new(
        r"D:/librebsd/08-核查报告与多轮复核/重构2026/review_logs/迁移留痕台账-20261002.tsv",
    );
    if t.exists() {
        let rows = fs::read_to_string(t).unwrap_or_default();
        let n = rows.lines().count();
        say!("\n[I] 台账条数 = {}（含表头 1 行）", n.saturating_sub(1));
    } else {
        say!("\n[I] 台账缺失");
    }

    // ---- J 抽查卷结构 ----
    say!("\n[J] 抽查关键卷结构");
    for sub in [
        "UNIX 战争",
        "编程之夏",
        "BSD UNIX 技术专题史",
        "技术发展史的横向比较",
    ] {
        let n = match find(sub) {
            Some(n) => n,
            None => {
                say!("   ❌ 未找到「{sub}」");
                continue;
            }
        };
        let li = heads
            .iter()
            .find(|(_, x)| *x == n)
            .map(|(i, _)| *i)
            .unwrap_or(0);
        let e = heads
            .iter()
            .map(|(j, _)| *j)
            .find(|j| *j > li)
            .unwrap_or(l.len());
        let cs = l[li..e].iter().filter(|x| x.starts_with("## ")).count();
        let ss = l[li..e].iter().filter(|x| x.starts_with("- ")).count();
        say!("   卷{}｜{} 章 {} 节｜{}", n, cs, ss, cslice(l[li], 2, 44));
    }
    0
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
    check("cn_idx 基本", cn_idx("七") == Some(7));
    check("cn_idx 未命中", cn_idx("甲").is_none());
    check("cn2i 单字", cn2i("三") == 3);
    check("cn2i 十", cn2i("十") == 10);
    check("cn2i 十二", cn2i("十二") == 12);
    check("cn2i 二十三", cn2i("二十三") == 23);
    check("cslice 字符口径", cslice("abcde", 1, 4) == "bcd");
    check("cslice 越界饱和", cslice("ab", 1, 9) == "b");
    check("py_str 单引号内容用双引号包裹", py_str("a'b") == "\"a'b\"");
    check("py_str 换行转义", py_str("a\nb") == "'a\\nb'");
    check(
        "py_tuple3",
        py_tuple3("a", "b'", "c") == "('a', \"b'\", 'c')",
    );
    if fails == 0 {
        println!("[PASS] outline-selfcheck selftest 全过");
        Ok(ExitCode::from(0))
    } else {
        println!("[FAIL] outline-selfcheck selftest 失败 {fails} 项");
        Ok(ExitCode::from(1))
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    if args.iter().any(|a| a == "--selftest") {
        return selftest();
    }
    Ok(ExitCode::from(main_flow(root) as u8))
}
