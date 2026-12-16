//! `dbtool audit-js-blockscope` —— 第二十三件门禁：行为源块作用域逃逸
//! （替代 `audit_js_blockscope.py`；只读）。
//!
//! 判据（FAIL）：`function` 具名声明出现于普通块（if／for／while／switch／try 等
//! 非函数体大括号）之内，且该名在块外存在词法引用——严格模式运行时必 ReferenceError。
//!
//! 实现与 Python 版逐项一致：
//!   * mini-lexer 四态（注释／单双引号串／模板字面量含 `${}` 插值／正则字面量）
//!     产出等长净文本（串与注释内容置换空格、模板 `${}` 内代码保留）；
//!   * 括号栈分类（函数体 vs 普通块；lookback 240 字符判 `function …(` 与 `=>`）；
//!   * 豁免两形态：同名多声明（平行作用域遮蔽）、名现于任一形参表；
//!   * 引用检索排除 `.` 属性访问与对象键 `NAME:`。
//!
//! 扫描对象：`05-卷册大纲/目录/src/js/manifest.txt` 清单件；清单缺位回退
//! `assets/doc.js`；`assets/theme-preset.js` 恒扫。
//!
//! 退出码：0＝零违规；1＝有违规（列明细）或清单件缺失；2＝自身异常。

use anyhow::{Context, Result, bail};
use regex::Regex;
use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::OnceLock;

fn fn_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"\bfunction\s+([A-Za-z_$][\w$]*)\s*\(").expect("FN_RE"))
}

fn name_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"\b([A-Za-z_$][\w$]*)\b").expect("NAME_RE"))
}

fn fn_open_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"\bfunction\s+([A-Za-z_$][\w$]*)\s*\([^{}]*\)\s*$").expect("FN_OPEN_RE")
    })
}

fn arrow_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"=>\s*$").expect("ARROW_RE"))
}

fn word_tail_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"([A-Za-z_$][\w$]*)$").expect("WORD_TAIL_RE"))
}

/// 保留换行与长度、内容置换空格。
fn blank(out: &mut [char], src: &[char], from: usize, to: usize) {
    let to = to.min(src.len());
    for k in from..to {
        if src[k] != '\n' {
            out[k] = ' ';
        }
    }
}

/// 判定 `src[i] == '/'` 是否正则字面量起点（依前一有效字符上下文）。
fn regex_prev_ok(src: &[char], out: &[char], i: usize) -> bool {
    let mut k = i as isize - 1;
    while k >= 0 && out[k as usize] == ' ' && src[k as usize] != '\n' {
        k -= 1;
    }
    if k < 0 {
        return true;
    }
    let prev = src[k as usize];
    if "(,=:[!&|?+-*%{};~^<>".contains(prev) {
        return true;
    }
    if prev.is_alphanumeric() || prev == '_' || prev == '$' || prev == ')' {
        let start = (k as usize).saturating_sub(12);
        let tail: String = src[start..=k as usize].iter().collect();
        if let Some(m) = word_tail_re().captures(&tail) {
            let w = m.get(1).map(|x| x.as_str()).unwrap_or("");
            if [
                "return",
                "typeof",
                "case",
                "in",
                "of",
                "delete",
                "void",
                "new",
                "instanceof",
                "do",
                "else",
            ]
            .contains(&w)
            {
                return true;
            }
        }
    }
    false
}

/// 词法扫描：注释／字符串／模板字面量文本／正则字面量 → 空格；`${}` 内代码保留。
fn clean_source(src: &[char]) -> Vec<char> {
    let mut out = src.to_vec();
    let n = src.len();
    let mut i = 0usize;
    while i < n {
        let ch = src[i];
        if ch == '/' && i + 1 < n && src[i + 1] == '/' {
            let mut j = i;
            while j < n && src[j] != '\n' {
                j += 1;
            }
            blank(&mut out, src, i, j);
            i = j;
            continue;
        }
        if ch == '/' && i + 1 < n && src[i + 1] == '*' {
            let mut j = n;
            let mut x = i + 2;
            while x + 1 < n {
                if src[x] == '*' && src[x + 1] == '/' {
                    j = x + 2;
                    break;
                }
                x += 1;
            }
            blank(&mut out, src, i, j);
            i = j;
            continue;
        }
        if ch == '\'' || ch == '"' {
            let mut j = i + 1;
            while j < n {
                if src[j] == '\\' {
                    j += 2;
                    continue;
                }
                if src[j] == ch {
                    j += 1;
                    break;
                }
                j += 1;
            }
            blank(&mut out, src, i, j);
            i = j;
            continue;
        }
        if ch == '`' {
            let mut j = i + 1;
            let mut interp = false;
            while j < n {
                if src[j] == '\\' {
                    j += 2;
                    continue;
                }
                if src[j] == '`' {
                    j += 1;
                    break;
                }
                if src[j] == '$' && j + 1 < n && src[j + 1] == '{' {
                    blank(&mut out, src, i, j + 1);
                    let mut k = j + 2;
                    let mut depth = 1usize;
                    while k < n && depth > 0 {
                        let c2 = src[k];
                        if c2 == '\'' || c2 == '"' {
                            let q = c2;
                            let mut e = k + 1;
                            while e < n {
                                if src[e] == '\\' {
                                    e += 2;
                                    continue;
                                }
                                if src[e] == q {
                                    e += 1;
                                    break;
                                }
                                e += 1;
                            }
                            blank(&mut out, src, k, e);
                            k = e;
                            continue;
                        }
                        if c2 == '/' && k + 1 < n && src[k + 1] == '/' {
                            let mut e = k;
                            while e < n && src[e] != '\n' {
                                e += 1;
                            }
                            blank(&mut out, src, k, e);
                            k = e;
                            continue;
                        }
                        if c2 == '/' && k + 1 < n && src[k + 1] == '*' {
                            let mut e = n;
                            let mut x = k + 2;
                            while x + 1 < n {
                                if src[x] == '*' && src[x + 1] == '/' {
                                    e = x + 2;
                                    break;
                                }
                                x += 1;
                            }
                            blank(&mut out, src, k, e);
                            k = e;
                            continue;
                        }
                        if c2 == '`' {
                            let mut e = k + 1;
                            while e < n {
                                if src[e] == '\\' {
                                    e += 2;
                                    continue;
                                }
                                if src[e] == '`' {
                                    e += 1;
                                    break;
                                }
                                e += 1;
                            }
                            blank(&mut out, src, k, e);
                            k = e;
                            continue;
                        }
                        if c2 == '{' {
                            depth += 1;
                        } else if c2 == '}' {
                            depth -= 1;
                            if depth == 0 {
                                break;
                            }
                        }
                        k += 1;
                    }
                    if k < n {
                        out[k] = ' ';
                    }
                    i = k + 1;
                    // Python 在 `${}` 收尾紧邻闭引号时 `i = j` 回卷（切片为空）；
                    // 此处保持同义，确保闭引号最终被词法消费。
                    if i < n && src[i] == '`' {
                        i = j;
                    }
                    interp = true;
                    break;
                }
                j += 1;
            }
            if interp {
                continue;
            }
            blank(&mut out, src, i, j);
            i = j;
            continue;
        }
        if ch == '/' && regex_prev_ok(src, &out, i) {
            let mut j = i + 1;
            let mut in_cls = false;
            while j < n {
                let c2 = src[j];
                if c2 == '\\' {
                    j += 2;
                    continue;
                }
                if c2 == '[' {
                    in_cls = true;
                } else if c2 == ']' {
                    in_cls = false;
                } else if c2 == '/' && !in_cls {
                    j += 1;
                    while j < n && src[j].is_alphabetic() {
                        j += 1;
                    }
                    break;
                }
                j += 1;
            }
            blank(&mut out, src, i, j);
            i = j;
            continue;
        }
        i += 1;
    }
    out
}

#[derive(Clone, Copy)]
struct Ent {
    /// true＝函数体（`function` 或箭头函数）；false＝普通块。
    is_fn: bool,
    start: usize,
}

fn brace_is_fn(clean: &[char], i: usize) -> bool {
    let look: String = clean[i.saturating_sub(240)..i].iter().collect();
    fn_open_re().is_match(&look) || arrow_re().is_match(&look)
}

#[derive(Debug, PartialEq, Eq)]
struct Violation {
    name: String,
    kind: String,
    file: String,
}

/// 返回违规列表与豁免计数。
fn scan(clean: &[char], fname: &str) -> (Vec<Violation>, usize) {
    let n = clean.len();
    let s: String = clean.iter().collect();

    // 第一遍：括号栈分类（仅为第二遍以偏移重放服务；end 不参与判据）。
    // 第二遍：逐 `function` 声明重放栈，找最近普通块并算块范围。
    let mut candidates: Vec<(String, usize, (usize, usize))> = Vec::new();
    for caps in fn_re().captures_iter(&s) {
        let m0 = caps.get(0).expect("whole match");
        let pos = s[..m0.start()].chars().count();
        let name = caps
            .get(1)
            .map(|m| m.as_str().to_string())
            .unwrap_or_default();
        let mut st: Vec<Ent> = Vec::new();
        for j in 0..pos {
            if clean[j] == '{' {
                st.push(Ent {
                    is_fn: brace_is_fn(clean, j),
                    start: j,
                });
            } else if clean[j] == '}' {
                st.pop();
            }
        }
        // Python 的 reversed(st) 循环在首个元素即 break：等价于“栈顶是普通块才取”。
        let block_start = st.last().filter(|ent| !ent.is_fn).map(|ent| ent.start);
        if let Some(bs) = block_start {
            let mut depth = 0i64;
            let mut k = bs;
            while k < n {
                if clean[k] == '{' {
                    depth += 1;
                } else if clean[k] == '}' {
                    depth -= 1;
                    if depth == 0 {
                        break;
                    }
                }
                k += 1;
            }
            candidates.push((name, pos, (bs, k + 1)));
        }
    }

    let mut decl_counts: HashMap<String, usize> = HashMap::new();
    for caps in fn_re().captures_iter(&s) {
        if let Some(m) = caps.get(1) {
            *decl_counts.entry(m.as_str().to_string()).or_insert(0) += 1;
        }
    }

    let mut violations = Vec::new();
    let mut exempt = 0usize;
    for (name, _decl_pos, span) in candidates {
        if decl_counts.get(&name).copied().unwrap_or(0) >= 2 {
            exempt += 1;
            continue;
        }
        let param_pat = format!(r"\bfunction\s*\([^)]*\b{}\b[^)]*\)", regex::escape(&name));
        let param_re = Regex::new(&param_pat).expect("param regex");
        if param_re.is_match(&s) {
            exempt += 1;
            continue;
        }
        for caps in name_re().captures_iter(&s) {
            let m = caps.get(0).expect("whole match");
            let nm = caps.get(1).map(|x| x.as_str()).unwrap_or("");
            if nm != name {
                continue;
            }
            let p = s[..m.start()].chars().count();
            if p >= span.0 && p < span.1 {
                continue;
            }
            if p > 0 && clean[p - 1] == '.' {
                continue;
            }
            let rest: String = s[m.end()..].chars().take(2).collect();
            if rest.starts_with(':') {
                let prev_is_name = p > 0 && {
                    let pc = clean[p - 1];
                    pc.is_alphabetic() || pc == '_' || pc == '$'
                };
                if !prev_is_name {
                    continue;
                }
            }
            violations.push(Violation {
                name: name.clone(),
                kind: "block-escape".to_string(),
                file: fname.to_string(),
            });
            break;
        }
    }
    (violations, exempt)
}

fn gather_sources(root: &Path) -> Vec<(String, PathBuf)> {
    let base = root.join("05-卷册大纲").join("目录");
    let src_js = base.join("src/js");
    let manifest = src_js.join("manifest.txt");
    let mut files: Vec<(String, PathBuf)> = Vec::new();
    if manifest.is_file() {
        if let Ok(text) = fs::read_to_string(&manifest) {
            for ln in text.lines() {
                let ln = ln.trim();
                if ln.is_empty() || ln.starts_with('#') {
                    continue;
                }
                files.push((format!("src/js/{ln}"), src_js.join(ln)));
            }
        }
    } else {
        files.push(("assets/doc.js".to_string(), base.join("assets/doc.js")));
    }
    files.push((
        "assets/theme-preset.js".to_string(),
        base.join("assets/theme-preset.js"),
    ));
    files
}

pub(crate) fn selftest() -> ExitCode {
    let v = |src: &str| {
        let chars: Vec<char> = src.chars().collect();
        scan(&clean_source(&chars), "tag").0
    };
    let ok_a = v("function outer(){ if (x) { function inner(){} inner(); } }").is_empty();
    let bad = v("if (x) { function inner(){} }\n  inner();");
    let ok_b = bad.len() == 1 && bad[0].name == "inner" && bad[0].kind == "block-escape";
    let prop = v("if (x) { function inner(){} }\n  obj.inner();").is_empty();
    let ok_d = v(
        "if (x) { function resolve(){} }\nvar p = new Promise(function (resolve) { resolve(); });",
    )
    .is_empty();
    let ok_e = v("if (x) { function go(){} go(); }\n(function () { function go(){} go(); })();")
        .is_empty();
    let b = |x: bool| if x { "True" } else { "False" };
    println!(
        "selftest: 块内自用未报={}／块外引用命中={}／属性访问豁免={}／形参同名豁免={}／平行同名豁免={}",
        b(ok_a),
        b(ok_b),
        b(prop),
        b(ok_d),
        b(ok_e)
    );
    ExitCode::from(if ok_a && ok_b && prop && ok_d && ok_e {
        0
    } else {
        1
    })
}

fn run_scan(root: &Path) -> Result<ExitCode> {
    let mut bad_total = 0usize;
    for (rel, path) in gather_sources(root) {
        if !path.is_file() {
            println!("FAIL {rel} 缺失");
            bad_total += 1;
            continue;
        }
        let src =
            fs::read_to_string(&path).with_context(|| format!("读取失败：{}", path.display()))?;
        let chars: Vec<char> = src.chars().collect();
        let (v, exempt) = scan(&clean_source(&chars), &rel);
        if v.is_empty() {
            println!("PASS {rel}（块作用域零逃逸；豁免 {exempt} 形态）");
        } else {
            for x in &v {
                println!(
                    "FAIL {}：function {} 声明于普通块内且块外存在引用（严格模式 ReferenceError 风险）",
                    x.file, x.name
                );
            }
            bad_total += v.len();
        }
    }
    println!(
        "第二十三件结论：{}",
        if bad_total == 0 {
            "PASS（行为源块作用域零逃逸）".to_string()
        } else {
            format!("FAIL {bad_total} 项")
        }
    );
    Ok(ExitCode::from(if bad_total == 0 { 0 } else { 1 }))
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut selftest_flag = false;
    for a in argv {
        match a.as_str() {
            "--selftest" => selftest_flag = true,
            other => bail!("未知参数：{other}"),
        }
    }
    if selftest_flag {
        return Ok(selftest());
    }
    run_scan(root)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn v(src: &str) -> Vec<Violation> {
        let chars: Vec<char> = src.chars().collect();
        scan(&clean_source(&chars), "t").0
    }

    #[test]
    fn block_escape_detected() {
        assert!(v("function outer(){ if (x) { function inner(){} inner(); } }").is_empty());
        let bad = v("if (x) { function inner(){} }\n  inner();");
        assert_eq!(bad.len(), 1);
        assert_eq!(bad[0].name, "inner");
    }

    #[test]
    fn exemptions_hold() {
        assert!(v("if (x) { function inner(){} }\n  obj.inner();").is_empty());
        assert!(v("if (x) { function resolve(){} }\nvar p = new Promise(function (resolve) { resolve(); });").is_empty());
        assert!(
            v("if (x) { function go(){} go(); }\n(function () { function go(){} go(); })();")
                .is_empty()
        );
    }

    #[test]
    fn tricky_cases_match_python() {
        let cases: [(&str, &str, usize, usize); 12] = [
            (
                "arrow_body",
                "const f = (x) => { function inner(){} inner(); };",
                0,
                0,
            ),
            (
                "class_method",
                "class A { m(){ if(x){ function inner(){} } inner(); } }",
                1,
                0,
            ),
            (
                "switch_block",
                "switch(x){ case 1: { function inner(){} } } inner();",
                1,
                0,
            ),
            (
                "regex_brace",
                "const r = /[{}]/g; if (x) { function inner(){} } inner();",
                1,
                0,
            ),
            (
                "comment_fn",
                "// function inner(){}\nif (x) { /* function inner(){} */ }",
                0,
                0,
            ),
            (
                "template_fn",
                "const s = `a ${function inner(){ return 1; }} b`; inner();",
                0,
                0,
            ),
            (
                "template_plain",
                "const s = `a { function inner(){} } b`; inner();",
                0,
                0,
            ),
            (
                "object_key",
                "if (x) { function inner(){} }\nvar o = { inner: 1 };",
                0,
                0,
            ),
            (
                "prop_chain",
                "if (x) { function inner(){} }\no.inner = 1;",
                0,
                0,
            ),
            (
                "param_exempt",
                "if (x) { function resolve(){} }\nnew Promise(function (resolve) { resolve(); });",
                0,
                1,
            ),
            (
                "dup_decl",
                "if (x) { function go(){} go(); }\n(function(){ function go(){} go(); })();",
                0,
                2,
            ),
            (
                "nested_fn",
                "function outer(){ if (x) { function inner(){} } inner(); }",
                1,
                0,
            ),
        ];
        for (tag, src, want_len, want_exempt) in cases {
            let chars: Vec<char> = src.chars().collect();
            let (v, exempt) = scan(&clean_source(&chars), tag);
            assert_eq!(v.len(), want_len, "case {tag} violations");
            assert_eq!(exempt, want_exempt, "case {tag} exempt");
        }
    }

    #[test]
    fn lexer_keeps_interpolation_code() {
        let src: Vec<char> = "const s = `a ${function inner(){}} b`;\ninner();"
            .chars()
            .collect();
        let clean: String = clean_source(&src).iter().collect();
        assert!(clean.contains("function inner(){}"));
    }
}
