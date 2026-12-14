//! 结构判据负向自检（第十二件；替代 tests/tri_structure_negtest.py）。
//!
//! 构造约二十二种缺陷副本（K／L／M／C／N-a2…N-i／O／P／Q／Q2／R／S），以
//! `audit-index-structure --path` 实跑确认对应判据能判 FAIL；N-f 为软限（须 WARN 不阻断），
//! O 专名正控与节题软示另行断言。夹具副本写 `script/_vol_adjust_20260927/negfix/`（保留不清理）。
//! 判据「存在」不等于判据「有效」：无负向自检则判据恒 PASS 无法察觉。
//! 夹具一律 LF 写出（CRLF 会先被 A 组拦下，掩盖判据是否有效）。

use anyhow::Result;
use regex::Regex;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};

macro_rules! say {
    ($($arg:tt)*) => {{
        print!("{}{}", format!($($arg)*), crate::cli_io::nl());
        use std::io::Write as _;
        let _ = std::io::stdout().flush();
    }};
}

fn rx(pat: &str) -> Regex {
    Regex::new(pat).expect("内置正则应可编译")
}

fn write_lf(p: &Path, text: &str) {
    if let Some(d) = p.parent() {
        let _ = fs::create_dir_all(d);
    }
    fs::write(p, text).expect("夹具写入失败");
}

/// `<ul` 配对收尾（text[open_idx..] 以 `<ul` 开头）。
fn match_ul(text: &str, open_idx: usize) -> usize {
    let mut depth = 0i32;
    let mut i = open_idx;
    loop {
        let no = text[i..].find("<ul").map(|x| x + i);
        let nc = text[i..].find("</ul>").map(|x| x + i);
        let nc = match nc {
            Some(x) => x,
            None => panic!("夹具：未找到配对 </ul>"),
        };
        match no {
            Some(no) if no < nc => {
                depth += 1;
                i = text[no..]
                    .find('>')
                    .map(|x| x + no + 1)
                    .unwrap_or(text.len());
            }
            _ => {
                depth -= 1;
                i = nc + 5;
                if depth == 0 {
                    return i;
                }
            }
        }
    }
}

/// 取 `<li` 起点的整节（配对 `</li>`），返回 (片段, 结束位)。
fn extract_li(text: &str, start: usize) -> (String, usize) {
    let mut depth = 0i32;
    let mut i = start;
    loop {
        let no = text[i..].find("<li").map(|x| x + i);
        let nc = text[i..].find("</li>").map(|x| x + i);
        let nc = match nc {
            Some(x) => x,
            None => panic!("夹具：未找到配对 </li>"),
        };
        match no {
            Some(no) if no < nc => {
                depth += 1;
                i = text[no..]
                    .find('>')
                    .map(|x| x + no + 1)
                    .unwrap_or(text.len());
            }
            _ => {
                depth -= 1;
                i = nc + 5;
                if depth == 0 {
                    return (text[start..i].to_string(), i);
                }
            }
        }
    }
}

struct Harness {
    h: String,
    doc0: usize,
    out: PathBuf,
}

impl Harness {
    /// 把只作用于文档区的改写函数应用到整页文本。
    fn doc_apply(&self, mutate: impl Fn(&str) -> String, note: &str) -> String {
        let d = &self.h[self.doc0..];
        let d2 = mutate(d);
        assert!(d2 != d, "夹具：文档区未发生改写（{note}）");
        format!("{}{}", &self.h[..self.doc0], d2)
    }

    /// 跑门禁，返回（是否被拦下，该组行）。
    fn run(&self, path: &Path, tag: &str, want_group: &str) -> (bool, String) {
        let outp = Command::new(std::env::current_exe().expect("current_exe"))
            .arg("audit-index-structure")
            .arg("--path")
            .arg(path)
            .output()
            .expect("dbtool 子进程");
        let out = format!(
            "{}{}",
            String::from_utf8_lossy(&outp.stdout),
            String::from_utf8_lossy(&outp.stderr)
        );
        let lines: Vec<&str> = out.split('\n').collect();
        let want = format!("{want_group} ");
        let line = lines
            .iter()
            .find(|l| l.contains('❌') && l.contains(&want))
            .or_else(|| lines.iter().find(|l| l.starts_with(&want)))
            .copied();
        let verdict = lines.iter().find(|l| l.starts_with("总判定")).copied();
        let code = outp.status.code().unwrap_or(-1);
        say!(
            "[{tag}] exit={code} | {}",
            line.unwrap_or(&format!("(无 {want_group} 行)"))
        );
        say!("        {}", verdict.unwrap_or("(无总判定行)"));
        (code != 0, line.unwrap_or("").to_string())
    }

    /// 正则替换并落夹具文件（断言命中数）。
    fn negative(&self, pat: &str, repl: &str, name: &str, count: usize) -> PathBuf {
        let re = rx(pat);
        let n = re.find_iter(&self.h).take(count).count();
        assert_eq!(n, count, "{name}：源文本未匹配（n={n}）");
        let new = re.replacen(&self.h, count, repl);
        let p = self.out.join(format!("_neg_{name}.html"));
        write_lf(&p, &new);
        p
    }

    fn raw(&self, path: &Path) -> (i32, String) {
        let outp = Command::new(std::env::current_exe().expect("current_exe"))
            .arg("audit-index-structure")
            .arg("--path")
            .arg(path)
            .output()
            .expect("dbtool 子进程");
        (
            outp.status.code().unwrap_or(-1),
            format!(
                "{}{}",
                String::from_utf8_lossy(&outp.stdout),
                String::from_utf8_lossy(&outp.stderr)
            ),
        )
    }
}

fn main_flow(root: &Path) -> i32 {
    let base = root.join("05-卷册大纲").join("目录");
    let src = base.join("index.html");
    let out = PathBuf::from(r"d:\librebsd\script\_vol_adjust_20260927\negfix");
    let _ = fs::create_dir_all(&out);

    let h0 = fs::read_to_string(&src).unwrap_or_default();
    // 剥静态目录（<noscript>），夹具以正文为真源。
    let h = rx(r"(?s)<noscript>.*?</noscript>")
        .replace_all(&h0, "")
        .to_string();
    // 所有章题／节题夹具一律锚定文档区（TOC 侧栏同带 sec-num 会先命中）。
    let doc0 = h
        .find("<section class=\"doc-block\"")
        .expect("index.html 应有 doc-block");
    let hx = Harness {
        h: h.clone(),
        doc0,
        out: out.clone(),
    };

    // ── K 组 ──
    let m2 = rx(
        r#"(?s)(<section class="doc-block" id="vol-2".*?)(<section class="doc-block" id="vol-3")"#,
    )
    .captures(&h)
    .expect("K 夹具无法定位卷 2 块");
    let vol2 = m2.get(1).unwrap().as_str().to_string();
    let (v2s, v2e) = {
        let g = m2.get(1).unwrap();
        (g.start(), g.end())
    };
    let p1 = out.join("_neg_k_nochapter.html");
    write_lf(
        &p1,
        &format!(
            "{}{}{}",
            &h[..v2s],
            rx(r#"(?s)<h3 class="chapter".*?</ul>"#).replace_all(&vol2, ""),
            &h[v2e..]
        ),
    );

    let h3 = vol2
        .find("<h3 class=\"chapter\" id=\"vol-2-ch-1\"")
        .expect("K 无节夹具");
    let ul_open = vol2[h3..]
        .find("<ul class=\"sections\">")
        .map(|x| x + h3)
        .expect("K 无节夹具 ul");
    let ul_end = match_ul(&vol2, ul_open);
    let vol2_nosec = format!(
        "{}<ul class=\"sections\"></ul>{}",
        &vol2[..ul_open],
        &vol2[ul_end..]
    );
    let p2 = out.join("_neg_k_nosection.html");
    write_lf(&p2, &format!("{}{}{}", &h[..v2s], vol2_nosec, &h[v2e..]));

    let p3 = out.join("_neg_k_strayli.html");
    write_lf(
        &p3,
        &format!(
            "{}<ul class=\"sections\"><li>孤立节</li></ul>{}",
            &h[..v2e],
            &h[v2e..]
        ),
    );

    // ── L 组：章题以「附录」起首 ──
    let p4 = hx.negative(
        r#"(<h3 class="chapter" id="vol-1-ch-1">第 1 章 )"#,
        "${1}附录 A ",
        "l_appendix",
        1,
    );

    // ── M 组：比较节后接非述评节 ──
    let m_os = rx(
        r#"<li id="vol-\d+-ch-\d+-sec-[\d-]+"[^>]*>(?:<a[^>]*>)?<span class="sec-num">([\d.]+)</span>[^<]*(?:操作系统比较|OS 比较|同时期操作系统|同时代操作系统|同期操作系统)"#,
    )
    .captures(&h)
    .expect("M 组：源文本未找到章级 OS 比较节");
    let li_start = m_os.get(0).unwrap().start();
    let mut depth = 0i32;
    let mut i = li_start;
    let li_end = loop {
        let no = h[i..].find("<li").map(|x| x + i);
        let nc = h[i..].find("</li>").map(|x| x + i);
        let nc = nc.expect("夹具：未找到配对 </li>");
        match no {
            Some(no) if no < nc => {
                depth += 1;
                i = h[no..].find('>').map(|x| x + no + 1).unwrap_or(h.len());
            }
            _ => {
                depth -= 1;
                i = nc + 5;
                if depth == 0 {
                    break i;
                }
            }
        }
    };
    let p5 = out.join("_neg_m_osorder.html");
    write_lf(
        &p5,
        &format!(
            "{}<li><span class=\"sec-num\">{}</span> 负向自检插入节</li>{}",
            &h[..li_end],
            &m_os[1],
            &h[li_end..]
        ),
    );

    // ── C 组：卷内重题（动态取得卷 3 第 1／2 章题面）──
    let ch_re = |n: u32| {
        rx(&format!(
            r#"<h3 class="chapter" id="vol-3-ch-{n}">第 {n} 章 (.+?)</h3>"#
        ))
    };
    let ch1 = ch_re(1)
        .captures(&h)
        .expect("C 卷内重题夹具无法定位卷 3 第 1 章题");
    let ch2 = ch_re(2)
        .captures(&h)
        .expect("C 卷内重题夹具无法定位卷 3 第 2 章题");
    let p_cdup = out.join("_neg_c_dup_in_vol.html");
    write_lf(
        &p_cdup,
        &h.replacen(
            ch2.get(0).unwrap().as_str(),
            &format!(
                "<h3 class=\"chapter\" id=\"vol-3-ch-2\">第 2 章 {}</h3>",
                &ch1[1]
            ),
            1,
        ),
    );

    say!("＝ 结构判据负向自检（K×3／L×1／M×1／C×1）＝");
    let mut cases: Vec<(PathBuf, &str, &str)> = vec![
        (p1, "K 无章之卷", "K"),
        (p2, "K 无节之章", "K"),
        (p3, "K 章外孤立节行", "K"),
        (p4, "L 章题附录起首", "L"),
        (p5, "M 比较节位次", "M"),
        (p_cdup, "C 卷内重题", "C"),
    ];

    // ── N 组（结构裁决）──
    // N-a2 层序反转：综合总结层（会者定离）与后设层（史学史）卷题互换。
    let m41 = rx(r"<h2>(第[一二三四五六七八九十]+卷\s\s*[^<]*会者定离[^<]*)</h2>")
        .captures(&h)
        .expect("N-a2 夹具无法定位综合总结卷题");
    let m42 = rx(r"<h2>(第[一二三四五六七八九十]+卷\s\s*[^<]*史学史[^<]*)</h2>")
        .captures(&h)
        .expect("N-a2 夹具无法定位后设层卷题");
    let h6 = h
        .replace(&m41[1], "@@T41@@")
        .replace(&m42[1], &m41[1])
        .replace("@@T41@@", &m42[1]);
    let p6 = out.join("n_a2_reverse.html");
    write_lf(&p6, &h6);

    // N-b1 缺卷导言：删去任一卷的 vol-overview 段。
    let m7 = rx(r#"(?s)<p class="vol-overview">.*?</p>\s*"#)
        .find(&h)
        .expect("N-b1 夹具无法定位卷导言");
    let p7 = out.join("n_b1_no_overview.html");
    write_lf(&p7, &format!("{}{}", &h[..m7.start()], &h[m7.end()..]));

    // N-c 超长卷名。
    let old3 = rx(r"<h2>(第[一二三四五六七八九十]+卷)\s\s*UNIX 技术专题史[^<]*</h2>")
        .captures(&h)
        .expect("N-c 夹具无法定位 UNIX 技术专题史卷题");
    let p8 = out.join("n_c_long_title.html");
    write_lf(
        &p8,
        &h.replacen(
            old3.get(0).unwrap().as_str(),
            &format!(
                "<h2>{}  UNIX 技术专题史：内核、进程、文件系统、网络栈、存储、软件工程与工程文化的横向综览（1971—1989）</h2>",
                &old3[1]
            ),
            1,
        ),
    );

    // N-d 复合词连接号旧形（en dash）：文档区首个 <li> 中的复合词。
    let inject_nd = |d: &str| -> String {
        for li in rx(r"(?s)<li[^>]*>.*?</li>").find_iter(d) {
            let lt = li.as_str();
            if let Some(cm) = rx(r"BSD[-–—](?:UNIX|Linux)").find(lt) {
                if let Some(dash) = rx(r"[-–—]").find(&lt[cm.start()..cm.end()]) {
                    let s = li.start() + cm.start();
                    let e = li.start() + cm.start() + dash.end();
                    return format!("{}BSD–{}", &d[..s], &d[e..]);
                }
            }
        }
        d.to_string()
    };
    let p9 = out.join("n_d_compound_endash.html");
    write_lf(&p9, &hx.doc_apply(inject_nd, "N-d"));

    cases.extend([
        (p6.clone(), "N-a2 层序反转", "N-a2"),
        (p7.clone(), "N-b1 缺卷导言", "N-b1"),
        (p8.clone(), "N-c 卷名超长", "N-c"),
        (p9.clone(), "N-d 复合词 en dash 旧形", "N-d"),
    ]);

    // N-e 年序回落：动态选「章题带年代区间且章内 ≥4 个含年份节」的章。
    let inject_ne = |d: &str| -> String {
        const NE_EXEMPT: [(&str, &str); 1] = [("18", "6")];
        let chs: Vec<(usize, String, String, String)> =
            rx(r#"(?s)<h3 class="chapter" id="vol-(\d+)-ch-(\d+)"[^>]*>(.*?)</h3>"#)
                .captures_iter(d)
                .map(|mm| {
                    (
                        mm.get(0).unwrap().start(),
                        mm[3].to_string(),
                        mm[1].to_string(),
                        mm[2].to_string(),
                    )
                })
                .collect();
        let yr1 = rx(r"(1[5-9]\d{2}|20[0-4]\d)");
        let tags = rx(r"<[^>]+>");
        for i in 0..chs.len() {
            let (pos, ct_raw, vno, cno) = &chs[i];
            if NE_EXEMPT.iter().any(|(v, c)| v == vno && c == cno) {
                continue;
            }
            let ct = tags.replace_all(ct_raw, "").to_string();
            if !rx(r"（\d{4}[–—]").is_match(&ct) {
                continue;
            }
            let end = if i + 1 < chs.len() {
                chs[i + 1].0
            } else {
                d[*pos..]
                    .find("</section>")
                    .map(|x| x + pos)
                    .unwrap_or(d.len())
            };
            let seg = &d[*pos..end];
            // 组 1 为 `[^<\n]*`（无标签），年份偏移在原文即准。
            let years: Vec<(usize, String)> =
                rx(r#"<span class="sec-num">[0-9.]+</span>\s*([^<\n]*)"#)
                    .captures_iter(seg)
                    .filter_map(|m| {
                        let g1 = m.get(1).unwrap();
                        yr1.find(g1.as_str())
                            .map(|y| (g1.start() + y.start(), y.as_str().to_string()))
                    })
                    .collect();
            if years.len() < 4 {
                continue;
            }
            let first: i64 = years[0].1.parse().unwrap_or(0);
            let (ypos, _ylast) = &years[years.len() - 1];
            let new = (first - 5).to_string();
            let tgt = pos + ypos;
            return format!("{}{}{}", &d[..tgt], new, &d[tgt + 4..]);
        }
        d.to_string()
    };
    let p10 = out.join("n_e_year_regress.html");
    write_lf(&p10, &hx.doc_apply(inject_ne, "N-e"));

    // N-f 节题长度（软限）：拉长 1.2 节题。
    let old_12 = "进程模型：fork、exec 与 wait";
    let new_12 = "进程模型：fork、exec 与 wait 的完整机制考据及其在从 PDP-11 汇编实现到 C 语言重写过程中的演化差异与实现路径之详细分析，并与后续各版本逐条对照与复核记录";
    let p11 = out.join("n_f_long_sec.html");
    write_lf(&p11, &h.replace(old_12, new_12));

    // N-g 述评节非末位（条件判据：源无述评节即 SKIP）。
    let m_g = rx(r#"<span class="sec-num">[0-9.]+</span>\s*本章书目述评"#).find(&h);
    let p12 = out.join("n_g_biblio_not_last.html");
    let ng_active = m_g.is_some();
    if let Some(mg) = m_g {
        let ins = "<li><span class=\"sec-num\">1.8</span> 负向自检插入节</li>";
        let biblio_end = h[mg.start()..]
            .find("</li>")
            .map(|x| x + mg.start() + 5)
            .unwrap();
        write_lf(
            &p12,
            &format!("{}{}{}", &h[..biblio_end], ins, &h[biblio_end..]),
        );
    } else {
        say!(
            "[N-g] SKIP：源文本无「本章书目述评」节（述评体例已整体迁出、全书改全正章制）——判据成空转，夹具条件化跳过；述评体例回归即自动恢复自证"
        );
    }

    // N-h 章内节数超载：向卷 3 ch1 复制节 >18。
    let m_h = rx(r#"(?s)(<h3 class="chapter" id="vol-3-ch-1".*?</ul>)"#)
        .captures(&h)
        .expect("N-h 夹具无法定位卷 3 ch1");
    let ch1_block = m_h[1].to_string();
    let extra: Vec<&str> = rx(r"(?s)<li[^>]*>.*?</li>")
        .find_iter(&ch1_block)
        .map(|x| x.as_str())
        .collect();
    let adds = format!("{}{}", extra.concat(), extra.concat());
    let cut = m_h.get(1).unwrap().end() - "</ul>".len();
    let p13 = out.join("n_h_too_many_secs.html");
    write_lf(
        &p13,
        &format!(
            "{}{}</ul>{}",
            &h[..cut],
            adds,
            &h[m_h.get(1).unwrap().end()..]
        ),
    );

    // N-i 未登记同题：3 个不同卷的节题改为同一新题。
    let ni_title = "跨章节系统测试基线的重复题面";
    let ni_anchors = [
        "NeXT 的创立与操作系统战略",
        "BSD UNIX 进入计算机工业",
        "伯克利软件研究与美国版权制度",
    ];
    let mut d14 = h[doc0..].to_string();
    for a in ni_anchors {
        let pat = format!(
            r#"(<span class="sec-num">[0-9.]+</span>\s*){}(\s*(?:</li>|<ul class="subsections">))"#,
            regex::escape(a)
        );
        let mm = rx(&pat)
            .captures(&d14)
            .unwrap_or_else(|| panic!("N-i 夹具无法定位目标节：{a}"));
        let pre = mm.get(1).unwrap().end();
        let g2 = mm.get(2).unwrap().start();
        d14 = format!("{}{}{}", &d14[..pre], ni_title, &d14[g2..]);
    }
    let p14 = out.join("n_i_unregistered_dup.html");
    write_lf(&p14, &format!("{}{}", &h[..doc0], d14));

    // ── O 组 ──
    let m_o1 =
        rx(r#"(<h3 class="chapter" id="vol-[0-9]+-ch-[0-9]+">第 [0-9]+ 章 )UNIX 软件工程(</h3>)"#)
            .captures(&h)
            .expect("O1 夹具无法定位「UNIX 软件工程」章题");
    let p_o1 = out.join("o_numerals_chapter.html");
    write_lf(
        &p_o1,
        &format!(
            "{}{}软件工程：四大 BSD 的工程过程{}{}",
            &h[..m_o1.get(1).unwrap().start()],
            &m_o1[1],
            &m_o1[2],
            &h[m_o1.get(2).unwrap().end()..]
        ),
    );

    let m_o2 = rx(r#"(<span class="sec-num">2\.1</span>\s)([^<]+)"#)
        .captures(&h[doc0..])
        .expect("O2 正控夹具无法定位 2.1 节题（文档区装配形态再变，须复核本夹具锚）");
    let p_o2 = out.join("o_exempt_clause.html");
    write_lf(
        &p_o2,
        &format!(
            "{}{}四条款 BSD 许可证的条款对照{}",
            &h[..doc0],
            &h[doc0..][..m_o2.get(2).unwrap().start()],
            &h[doc0..][m_o2.get(2).unwrap().end()..]
        ),
    );

    let m_o3 = rx(r#"(<span class="sec-num">1\.2</span>\s)([^<]+)"#)
        .captures(&h[doc0..])
        .expect("O3 夹具无法定位 1.2 节题（文档区装配形态再变，须复核本夹具锚）");
    let p_o3 = out.join("o_soft_section.html");
    write_lf(
        &p_o3,
        &format!(
            "{}{}三种路线的对照{}",
            &h[..doc0],
            &h[doc0..][..m_o3.get(2).unwrap().start()],
            &h[doc0..][m_o3.get(2).unwrap().end()..]
        ),
    );

    let m_o4 = rx(r#"(<h3 class="chapter" id="vol-[0-9]+-ch-[0-9]+">第 [0-9]+ 章 )BSD 安全工程史的方法与史料(</h3>)"#)
        .captures(&h)
        .expect("O4 夹具无法定位「BSD 安全工程史的方法与史料」章题");
    let p_o4 = out.join("o_collective_chapter.html");
    write_lf(
        &p_o4,
        &format!(
            "{}{}各分支安全工程路线的历史比较{}{}",
            &h[..m_o4.get(1).unwrap().start()],
            &m_o4[1],
            &m_o4[2],
            &h[m_o4.get(2).unwrap().end()..]
        ),
    );

    // ── P 组：注文括注不配对 ──
    let p_paren = hx.negative(r"(〔[^〕]{6,60})〕</span>", "$1</span>", "p_paren", 1);

    // ── Q 组：可见标记泄漏 ──
    let p_qbold = hx.negative(
        r"(〔溯源：[^〕]{6,60})〕</span>",
        "$1**〕</span>",
        "q_bold",
        1,
    );
    let m_qc = rx(r#"(<h3 class="chapter" id="vol-1-ch-1">[^<]*)(</h3>)"#)
        .captures(&h)
        .expect("Q 夹具无法定位卷 1 ch1 章题");
    let (qc_s, qc_e, qc1, qc2) = {
        let g1 = m_qc.get(1).unwrap();
        let g2 = m_qc.get(2).unwrap();
        (
            g1.start(),
            g2.end(),
            g1.as_str().to_string(),
            g2.as_str().to_string(),
        )
    };
    let p_qch = out.join("_neg_q_chapter_at.html");
    write_lf(
        &p_qch,
        &format!(
            "{}{}@@〔分工·迁移：负向自检·章题注透传〕{}{}",
            &h[..qc_s],
            qc1,
            qc2,
            &h[qc_e..]
        ),
    );
    let p_qlang = out.join("_neg_q_lang_mark.html");
    write_lf(
        &p_qlang,
        &format!(
            "{}{}\u{27e6}en:test\u{27e7}{}{}",
            &h[..qc_s],
            qc1,
            qc2,
            &h[qc_e..]
        ),
    );
    let p_q2 = out.join("_neg_q2_puxi.html");
    write_lf(
        &p_q2,
        &format!("{}{}谱系{}{}", &h[..qc_s], qc1, qc2, &h[qc_e..]),
    );

    // ── R 组：卷头主体声明缺失（删全部标记）──
    let h_r = rx(r#"(<p class="vol-note">[^<]*?)〔主体声明〕"#).replace_all(&h, "$1");
    assert!(h_r != h, "R 夹具未能删除〔主体声明〕");
    let p_r = out.join("_neg_r_voldecl.html");
    write_lf(&p_r, &h_r);

    // ── S 组：小节四缺陷 ──
    let s_start = h
        .find("<li id=\"vol-2-ch-1-sec-1-1\">")
        .expect("S 夹具无法定位卷 2 ch1 1.1 节");
    let (s_li_full, s_end) = extract_li(&h, s_start);
    let s_head = &h[..s_start];
    let s_tail = &h[s_end..];
    let s_li = rx(r#"(?s)<ul class="subsections">.*?</ul>"#)
        .replace_all(&s_li_full, "")
        .to_string();
    let s_cut = s_li.rfind("</li>").expect("S 夹具无 </li>");
    let s_open = &s_li[..s_cut];
    let s_close = "</li>";

    let p_s1 = out.join("_neg_s_sub_gap.html");
    write_lf(
        &p_s1,
        &format!(
            "{}{}<ul class=\"subsections\"><li id=\"vol-2-ch-1-sec-1-1-sub-1\"><span class=\"sec-num\">1.1.1</span> 小节甲</li><li id=\"vol-2-ch-1-sec-1-1-sub-3\"><span class=\"sec-num\">1.1.3</span> 小节丙</li></ul>{}{}",
            s_head, s_open, s_close, s_tail
        ),
    );
    let p_s2 = out.join("_neg_s_sub_orphan.html");
    write_lf(
        &p_s2,
        &format!(
            "{}{}<ul class=\"subsections\"><li id=\"vol-2-ch-1-sec-1-1-sub-1\"><span class=\"sec-num\">1.2.1</span> 小节甲</li></ul>{}{}",
            s_head, s_open, s_close, s_tail
        ),
    );
    let p_s3 = out.join("_neg_s_sub_empty.html");
    write_lf(
        &p_s3,
        &format!(
            "{}{}<ul class=\"subsections\"><li id=\"vol-2-ch-1-sec-1-1-sub-1\"><span class=\"sec-num\">1.1.1</span> </li></ul>{}{}",
            s_head, s_open, s_close, s_tail
        ),
    );
    let m_ft = rx(r"现行大纲目录 · \d+ 卷 \d+ 章 \d+ 节 (\d+) 小节")
        .captures(&h)
        .expect("S-4 夹具无法定位 footer 四级口径串");
    let p_s4 = out.join("_neg_s_quad_drift.html");
    write_lf(
        &p_s4,
        &format!(
            "{}{}{}",
            &h[..m_ft.get(1).unwrap().start()],
            m_ft[1].parse::<i64>().unwrap_or(0) + 5,
            &h[m_ft.get(1).unwrap().end()..]
        ),
    );

    cases.push((p10, "N-e 年序回落", "N-e"));
    if ng_active {
        cases.push((p12, "N-g 述评非末位", "N-g"));
    }
    cases.extend([
        (p13, "N-h 节数超载", "N-h"),
        (p14, "N-i 未登记同题", "N-i"),
        (p_o1, "O 章题计数式", "O"),
        (p_o4, "O 章题集合名词", "O"),
        (p_paren, "P 括注不配对", "P"),
        (p_qbold, "Q 加粗泄漏", "Q"),
        (p_qch, "Q 章题注透传", "Q"),
        (p_qlang, "Q 语言标记泄漏", "Q"),
        (p_q2, "Q2 谱系残留", "Q2"),
        (p_r, "R 卷头主体声明缺失", "R"),
        (p_s1, "S 小节跳号", "D"),
        (p_s2, "S 小节归属", "D"),
        (p_s3, "S 小节空题", "D"),
        (p_s4, "S 口径漂移", "F"),
    ]);

    let results: Vec<(bool, String)> = cases
        .iter()
        .map(|(p, tag, grp)| hx.run(p, tag, grp))
        .collect();

    // N-f 软限：须 WARN、不得 FAIL、不得阻断。
    let (nf_code, o_nf) = hx.raw(&p11);
    let nf_warn: Vec<&str> = o_nf
        .split('\n')
        .filter(|l| l.contains("N-f") && l.contains("WARN"))
        .collect();
    let nf_fail: Vec<&str> = o_nf
        .split('\n')
        .filter(|l| l.contains('❌') && l.contains("N-f"))
        .collect();
    let nf_soft_ok = nf_code == 0 && !nf_warn.is_empty() && nf_fail.is_empty();

    // O 组软硬断言：专名正控不 FAIL 不 WARN；节题软示只 WARN 且 exit 0。
    let (rc_o2, out_o2) = hx.raw(&p_o2);
    let o2_ok =
        rc_o2 == 0 && out_o2.matches("❌ O ").count() == 0 && !out_o2.contains("四条款 BSD");
    say!(
        "[O 专名正控] exit={} | FAIL 明细 {} ／WARN 明细 {}（断言只看注入题面「四条款 BSD」是否被示警）",
        rc_o2,
        out_o2.matches("❌ O ").count(),
        out_o2.matches("⚠ O ").count()
    );
    let (rc_o3, out_o3) = hx.raw(&p_o3);
    let o3_ok = rc_o3 == 0 && out_o3.contains("三种路线") && out_o3.matches("❌ O ").count() == 0;
    say!(
        "[O 节题软示] exit={} | FAIL 明细 {} ／WARN 明细 {}（断言看注入题面「三种路线」须命中 WARN）",
        rc_o3,
        out_o3.matches("❌ O ").count(),
        out_o3.matches("⚠ O ").count()
    );
    say!(
        "[N-f 软限] exit={} | WARN {} 条／FAIL 明细 {} 条 | {}",
        nf_code,
        nf_warn.len(),
        nf_fail.len(),
        nf_warn
            .first()
            .map(|s| s.trim().to_string())
            .unwrap_or_else(|| "(无 N-f WARN 行)".to_string())
    );

    let ok = results.iter().all(|(hit, _)| *hit) && nf_soft_ok && o2_ok && o3_ok;
    let targets: std::collections::HashMap<&str, &str> = [
        ("K 无章之卷", "无章之卷 1"),
        ("K 无节之章", "无节之章 1"),
        ("K 章外孤立节行", "孤立节行 1"),
        ("L 章题附录起首", "命中 1 处"),
        ("M 比较节位次", "违规 1 处"),
        ("C 卷内重题", "卷内重题 1"),
        ("N-a2 层序反转", "N-a2 后设层"),
        ("N-b1 缺卷导言", "N-b1 缺卷导言"),
        ("N-c 卷名超长", "N-c 卷名超 36 字"),
        ("N-d 复合词 en dash 旧形", "N-d 题文复合词用 en dash 旧形"),
        ("N-e 年序回落", "N-e 年序回落"),
        ("N-g 述评非末位", "N-g"),
        ("N-h 节数超载", "N-h"),
        ("O 章题计数式", "O 章题计数概括式"),
        ("O 章题集合名词", "O 章题计数概括式"),
        ("P 括注不配对", "P 注文括注不配对"),
        ("Q 加粗泄漏", "Q 可见标记泄漏"),
        ("Q 章题注透传", "Q 可见标记泄漏"),
        ("Q 语言标记泄漏", "Q 可见标记泄漏"),
        ("Q2 谱系残留", "Q2 谱系残留"),
        ("R 卷头主体声明缺失", "R 卷头缺〔主体声明〕"),
        ("S 小节跳号", "小节 ['1.1.1', '1.1.3']"),
        ("S 小节归属", "小节 ['1.2.1'] != ['1.1.1']"),
        ("S 小节空题", "空小节题 1.1.1"),
        ("S 口径漂移", "F 口径六处: FAIL"),
    ]
    .into_iter()
    .collect();
    let precise = cases
        .iter()
        .zip(results.iter())
        .all(|((_, tag, _), (_, line))| match targets.get(tag) {
            Some(want) => line.contains(want),
            None => true,
        });

    say!("");
    say!(
        "负向自检结论：{}",
        if ok && precise {
            "PASS（二十二种缺陷被对应判据拦下＋N-f／O 两组软限只示 WARN 不阻断）"
        } else {
            "FAIL（有缺陷未被拦下或非本组判据命中）"
        }
    );
    if ok && precise { 0 } else { 1 }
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
    let nested_ul = "<ul><li>a</li><ul><li>b</li></ul></ul>tail";
    check("match_ul 嵌套配对", match_ul(nested_ul, 0) == 38);
    let flat_ul = "<ul><li>x</li></ul>rest";
    check("match_ul 单层", match_ul(flat_ul, 0) == 19);
    let nested_li = "<li>a<li>b</li>c</li>tail";
    let (frag, end) = extract_li(nested_li, 0);
    check(
        "extract_li 嵌套配对",
        frag == "<li>a<li>b</li>c</li>" && end == 21,
    );
    let (f2, e2) = extract_li("<li>x</li>z", 0);
    check("extract_li 单层", f2 == "<li>x</li>" && e2 == 10);
    if fails == 0 {
        println!("[PASS] tri-structure-negtest selftest 全过");
        Ok(ExitCode::from(0))
    } else {
        println!("[FAIL] tri-structure-negtest selftest 失败 {fails} 项");
        Ok(ExitCode::from(1))
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    if args.iter().any(|a| a == "--selftest") {
        return selftest();
    }
    Ok(ExitCode::from(main_flow(root) as u8))
}
