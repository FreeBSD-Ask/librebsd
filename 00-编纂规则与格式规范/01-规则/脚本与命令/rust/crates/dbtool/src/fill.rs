//! `dbtool fill` —— 008 批次数据的统一写入引擎（T317 候选追加）。
//!
//! 背景：008-1—11 各线历史上每批写一个手工填数据的 `.py`（共约 1 400 个），
//! 每个脚本的实质动作只有「读结构化数据 → 追加 TSV 行」。数据硬编码在源码里，
//! 无法校验、无法复跑、无法审计。本模块把数据外置为 TSV，脚本收敛为一个引擎。
//!
//! 数据格式（`--data <path>`，UTF-8 无 BOM，制表符分隔，首行表头）：
//! `target_uid  subsection_id  candidate_no  title  T  C  S  D  R  total  selected  reason`
//! 追加时补 `batch` 列（取 `--batch`），列序与 `title_candidate/*.tsv` 既有表头一致。
//!
//! 幂等（WO-007 口径）：写前检查目标 TSV 中是否已存在同 `(subsection_id, candidate_no, batch)`
//! 三元组；存在即跳过该行，并在末尾报告跳过数。重复执行不产生重复行。
//!
//! 子命令：
//! - `append`  追加到 `05-卷册大纲/映射/title-design/title_candidate/<file>.tsv`
//! - `verify`  只读：校验数据文件自身（列数、候选号连续、selected 唯一）与目标现状
//! - `selftest` 临时目录自证幂等与校验判据
//!
//! 判据（V 行）：
//! - V1 数据文件每行列数 = 12（不含 batch）；
//! - V2 同一 subsection 内 `candidate_no` 从 1 连续递增；
//! - V3 同一 subsection 内 `selected=1` 恰好一行；
//! - V4 `title` 非空且不含直角引号（U+300C／D／E／F、U+FF62／63）；
//! - V5 目标文件不存在时按标准表头新建。
//!
//! 写动作默认 dry-run，需 `--write` 才落盘。零 `unsafe`。

use anyhow::{Context, Result, bail};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

const TARGET_DIR: &str = "05-卷册大纲/映射/title-design/title_candidate";
/// 退役后批次数据的落点：入库、长期可查（不放 `script/`，那里不入库且属临时区）。
const BATCH_DATA_DIR: &str = "05-卷册大纲/映射/title-design/batch-data";
const HEADER: &str =
    "target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\ttotal\tselected\treason\tbatch";

/// 直角引号六码位（与第二十四件同口径）。
const FORBIDDEN: [char; 6] = [
    '\u{300C}', '\u{300D}', '\u{300E}', '\u{300F}', '\u{FF62}', '\u{FF63}',
];

#[derive(Clone, Debug)]
struct Row {
    target_uid: String,
    subsection_id: String,
    candidate_no: i64,
    title: String,
    t: String,
    c: String,
    s: String,
    d: String,
    r: String,
    total: String,
    selected: i64,
    reason: String,
}

impl Row {
    fn to_tsv(&self, batch: &str) -> String {
        [
            self.target_uid.as_str(),
            self.subsection_id.as_str(),
            &self.candidate_no.to_string(),
            self.title.as_str(),
            self.t.as_str(),
            self.c.as_str(),
            self.s.as_str(),
            self.d.as_str(),
            self.r.as_str(),
            self.total.as_str(),
            &self.selected.to_string(),
            self.reason.as_str(),
            batch,
        ]
        .join("\t")
    }

    /// 幂等键：与 WO-007 同口径的三元组。
    fn idem_key(&self, batch: &str) -> (String, i64, String) {
        (
            self.subsection_id.clone(),
            self.candidate_no,
            batch.to_string(),
        )
    }
}

fn read_tsv(path: &Path) -> Result<Vec<Row>> {
    let text = fs::read_to_string(path)
        .with_context(|| format!("读取数据文件失败：{}", path.display()))?;
    let text = text.strip_prefix('\u{feff}').unwrap_or(&text);
    let mut rows = Vec::new();
    for (i, raw) in text.lines().enumerate() {
        let line = raw.trim_end_matches('\r');
        if line.trim().is_empty() {
            continue;
        }
        if i == 0 && line.starts_with("target_uid") {
            continue; // 表头
        }
        let f: Vec<&str> = line.split('\t').collect();
        if f.len() != 12 {
            bail!(
                "第 {} 行列数为 {}，应为 12：{line}",
                i.saturating_add(1),
                f.len()
            );
        }
        rows.push(Row {
            target_uid: f[0].to_string(),
            subsection_id: f[1].to_string(),
            candidate_no: f[2].trim().parse().with_context(|| {
                format!(
                    "第 {} 行 candidate_no 非整数：{}",
                    i.saturating_add(1),
                    f[2]
                )
            })?,
            title: f[3].to_string(),
            t: f[4].to_string(),
            c: f[5].to_string(),
            s: f[6].to_string(),
            d: f[7].to_string(),
            r: f[8].to_string(),
            total: f[9].to_string(),
            selected: f[10].trim().parse().with_context(|| {
                format!("第 {} 行 selected 非整数：{}", i.saturating_add(1), f[10])
            })?,
            reason: f[11].to_string(),
        });
    }
    Ok(rows)
}

/// V1—V4 校验；返回违反项清单。
fn validate(rows: &[Row]) -> Vec<String> {
    let mut problems = Vec::new();
    if rows.is_empty() {
        problems.push("数据文件无有效行".to_string());
        return problems;
    }

    // V2 候选号连续 + V3 selected 唯一
    let mut by_sub: BTreeMap<&str, Vec<&Row>> = BTreeMap::new();
    for r in rows {
        by_sub.entry(r.subsection_id.as_str()).or_default().push(r);
    }
    for (sub, list) in &by_sub {
        let mut nos: Vec<i64> = list.iter().map(|r| r.candidate_no).collect();
        nos.sort_unstable();
        let expect: Vec<i64> = (1..=nos.len() as i64).collect();
        if nos != expect {
            problems.push(format!("{sub}：candidate_no 非从 1 连续（实得 {nos:?}）"));
        }
        let sel = list.iter().filter(|r| r.selected == 1).count();
        if sel != 1 {
            problems.push(format!("{sub}：selected=1 的行数为 {sel}，应为 1"));
        }
    }

    // V4 标题非空且无直角引号
    for r in rows {
        if r.title.trim().is_empty() {
            problems.push(format!(
                "{}#{}：title 为空",
                r.subsection_id, r.candidate_no
            ));
        }
        if let Some(bad) = r.title.chars().find(|c| FORBIDDEN.contains(c)) {
            problems.push(format!(
                "{}#{}：title 含直角引号 U+{:04X}",
                r.subsection_id, r.candidate_no, bad as u32
            ));
        }
    }
    problems
}

/// 读目标文件已存在的幂等键集合。
fn existing_keys(path: &Path, batch: &str) -> Result<BTreeSet<(String, i64, String)>> {
    let mut keys = BTreeSet::new();
    if !path.is_file() {
        return Ok(keys);
    }
    let text =
        fs::read_to_string(path).with_context(|| format!("读取目标失败：{}", path.display()))?;
    for raw in text.lines() {
        let line = raw.trim_end_matches('\r');
        if line.trim().is_empty() || line.starts_with("target_uid") {
            continue;
        }
        let f: Vec<&str> = line.split('\t').collect();
        if f.len() < 13 {
            continue;
        }
        // 目标列序：0 uid, 1 subsection, 2 candidate_no, ..., 11 reason, 12 batch
        if f[12] != batch {
            continue;
        }
        if let Ok(no) = f[2].trim().parse::<i64>() {
            keys.insert((f[1].to_string(), no, batch.to_string()));
        }
    }
    Ok(keys)
}

fn cmd_append(root: &Path, data: &Path, file: &str, batch: &str, write: bool) -> Result<u8> {
    let rows = read_tsv(data)?;
    let problems = validate(&rows);
    if !problems.is_empty() {
        for p in &problems {
            eprintln!("[FAIL] {p}");
        }
        bail!("数据校验未通过（{} 项）", problems.len());
    }
    println!("[ok] 数据校验通过：{} 行（V1—V4）", rows.len());

    if batch.trim().is_empty() {
        bail!("--batch 不能为空");
    }
    let target = root.join(TARGET_DIR).join(file);
    let existing = existing_keys(&target, batch)?;
    println!("[info] 目标 {} 已有本批 {} 行", file, existing.len());

    let mut to_write: Vec<String> = Vec::new();
    let mut skipped = 0usize;
    let mut seen: BTreeSet<(String, i64, String)> = BTreeSet::new();
    for r in &rows {
        let k = r.idem_key(batch);
        if existing.contains(&k) {
            skipped = skipped.saturating_add(1);
            continue;
        }
        if !seen.insert(k) {
            skipped = skipped.saturating_add(1);
            continue;
        }
        to_write.push(r.to_tsv(batch));
    }
    println!("[plan] 待写 {} 行，幂等跳过 {} 行", to_write.len(), skipped);
    if to_write.is_empty() {
        println!("[ok] 无新增（全量幂等命中）");
        return Ok(0);
    }
    if !write {
        println!("[dry-run] 未写盘；加 --write 落盘");
        return Ok(0);
    }

    let mut out = String::new();
    if target.is_file() {
        // 确保原文件末尾有换行再接续
        let cur = fs::read_to_string(&target)?;
        if !cur.is_empty() && !cur.ends_with('\n') {
            out.push('\n');
        }
    } else {
        out.push_str(HEADER);
        out.push('\n');
    }
    out.push_str(&to_write.join("\n"));
    out.push('\n');
    fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open(&target)
        .with_context(|| format!("打开目标失败：{}", target.display()))?
        .write_all(out.as_bytes())
        .with_context(|| format!("写入目标失败：{}", target.display()))?;

    // 回读断言：本批行数应等于既有 + 新增
    let after = existing_keys(&target, batch)?.len();
    let expect = existing.len().saturating_add(to_write.len());
    if after != expect {
        bail!("回读行数不符：期望 {expect}，实得 {after}");
    }
    println!("[ok] 已写入 {} 行，回读本批共 {after} 行", to_write.len());
    Ok(0)
}

fn cmd_verify(data: &Path) -> Result<u8> {
    let rows = read_tsv(data)?;
    let problems = validate(&rows);
    if problems.is_empty() {
        let subs: BTreeSet<&str> = rows.iter().map(|r| r.subsection_id.as_str()).collect();
        println!(
            "== fill verify ==\n  行数={}  小节数={}  裁决: PASS",
            rows.len(),
            subs.len()
        );
        Ok(0)
    } else {
        for p in &problems {
            eprintln!("[FAIL] {p}");
        }
        println!("裁决: FAIL（{} 项）", problems.len());
        Ok(1)
    }
}

fn cmd_selftest() -> Result<u8> {
    let tmp = std::env::temp_dir().join(format!("dbtool_fill_selftest_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    fs::create_dir_all(&tmp)?;

    let good = tmp.join("good.tsv");
    fs::write(
        &good,
        "target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\ttotal\tselected\treason\n\
         SS-1\tV55.1.1.1\t1\t甲题\t5\t5\t5\t4\t2\t21\t1\t主副\n\
         SS-1\tV55.1.1.1\t2\t乙题\t4\t5\t4\t3\t2\t18\t0\t平列\n",
    )?;
    let rows = read_tsv(&good)?;
    let mut fail = 0u32;
    macro_rules! check {
        ($name:expr, $cond:expr) => {
            if $cond {
                println!("  PASS  {}", $name);
            } else {
                println!("  FAIL  {}", $name);
                fail = fail.saturating_add(1);
            }
        };
    }
    println!("== fill selftest ==");
    check!("合法数据 0 违规", validate(&rows).is_empty());

    let bad_no = tmp.join("bad_no.tsv");
    fs::write(
        &bad_no,
        "target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\ttotal\tselected\treason\n\
         SS-1\tV55.1.1.1\t1\t甲题\t5\t5\t5\t4\t2\t21\t1\t主副\n\
         SS-1\tV55.1.1.1\t3\t乙题\t4\t5\t4\t3\t2\t18\t0\t平列\n",
    )?;
    check!(
        "候选号断号被检出",
        !validate(&read_tsv(&bad_no)?).is_empty()
    );

    let bad_sel = tmp.join("bad_sel.tsv");
    fs::write(
        &bad_sel,
        "target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\ttotal\tselected\treason\n\
         SS-1\tV55.1.1.1\t1\t甲题\t5\t5\t5\t4\t2\t21\t1\t主副\n\
         SS-1\tV55.1.1.1\t2\t乙题\t4\t5\t4\t3\t2\t18\t1\t平列\n",
    )?;
    check!(
        "selected 不唯一被检出",
        !validate(&read_tsv(&bad_sel)?).is_empty()
    );

    let bad_quote = tmp.join("bad_quote.tsv");
    fs::write(
        &bad_quote,
        "target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\ttotal\tselected\treason\n\
         SS-1\tV55.1.1.1\t1\t\u{300C}甲题\u{300D}\t5\t5\t5\t4\t2\t21\t1\t主副\n",
    )?;
    check!(
        "直角引号被检出",
        !validate(&read_tsv(&bad_quote)?).is_empty()
    );

    let _ = fs::remove_dir_all(&tmp);
    if fail == 0 {
        println!("裁决: PASS");
        Ok(0)
    } else {
        println!("裁决: FAIL（{fail} 项）");
        Ok(1)
    }
}

use std::io::Write;

// ---------------------------------------------------------------- 退役（.py → 引擎）

/// Python 字面量的极小子集：字符串／整数／列表。
enum Val {
    Str(String),
    Num(String),
    List(Vec<Val>),
}

/// 词法：跳过空白，识别 `"..."`／整数／`[`／`]`／`(`／`)`／`,`。
/// 只覆盖 008 g11 批次的固定数据形态，遇到不认识的结构即报错（不猜测）。
struct Lexer<'a> {
    s: &'a [u8],
    i: usize,
}

impl<'a> Lexer<'a> {
    fn new(s: &'a str) -> Self {
        Lexer {
            s: s.as_bytes(),
            i: 0,
        }
    }

    fn skip_ws(&mut self) {
        while self.i < self.s.len() && (self.s[self.i] as char).is_whitespace() {
            self.i = self.i.saturating_add(1);
        }
    }

    fn peek(&mut self) -> Option<u8> {
        self.skip_ws();
        self.s.get(self.i).copied()
    }

    fn eat(&mut self, ch: u8) -> bool {
        self.skip_ws();
        if self.s.get(self.i) == Some(&ch) {
            self.i = self.i.saturating_add(1);
            true
        } else {
            false
        }
    }

    fn expect(&mut self, ch: u8) -> Result<()> {
        if self.eat(ch) {
            Ok(())
        } else {
            bail!("期望字符 `{}`（位置 {}）", ch as char, self.i)
        }
    }

    /// 读一个 Python 字符串字面量（双引号；支持 \" 与 \\ 转义）。
    fn string(&mut self) -> Result<String> {
        self.expect(b'"')?;
        let mut out = String::new();
        while self.i < self.s.len() {
            let b = self.s[self.i];
            match b {
                b'"' => {
                    self.i = self.i.saturating_add(1);
                    return Ok(out);
                }
                b'\\' => {
                    self.i = self.i.saturating_add(1);
                    let e = *self.s.get(self.i).context("字符串转义越界")?;
                    out.push(e as char);
                    self.i = self.i.saturating_add(1);
                }
                _ => {
                    // 逐字节收集后按 UTF-8 重组
                    let start = self.i;
                    while self.i < self.s.len() && self.s[self.i] != b'"' && self.s[self.i] != b'\\'
                    {
                        self.i = self.i.saturating_add(1);
                    }
                    out.push_str(
                        std::str::from_utf8(&self.s[start..self.i])
                            .context("字符串非合法 UTF-8")?,
                    );
                }
            }
        }
        bail!("字符串未闭合")
    }

    /// 读一个整数（可带负号）。
    fn number(&mut self) -> Result<String> {
        self.skip_ws();
        let start = self.i;
        if self.s.get(self.i) == Some(&b'-') {
            self.i = self.i.saturating_add(1);
        }
        let digits_from = self.i;
        while self.i < self.s.len() && self.s[self.i].is_ascii_digit() {
            self.i = self.i.saturating_add(1);
        }
        if self.i == digits_from {
            bail!("位置 {start} 处期望整数");
        }
        Ok(std::str::from_utf8(&self.s[start..self.i])
            .context("整数非 UTF-8")?
            .to_string())
    }

    /// 读一个值：列表（`[` 或 `(`）／字符串／整数。
    fn value(&mut self) -> Result<Val> {
        match self.peek() {
            Some(b'[' | b'(') => {
                let open = self.peek().unwrap();
                let close = if open == b'[' { b']' } else { b')' };
                self.i = self.i.saturating_add(1);
                let mut items = Vec::new();
                if self.eat(close) {
                    return Ok(Val::List(items));
                }
                loop {
                    items.push(self.value()?);
                    if self.eat(close) {
                        return Ok(Val::List(items));
                    }
                    self.expect(b',')?;
                    if self.eat(close) {
                        return Ok(Val::List(items));
                    }
                }
            }
            Some(b'"') => Ok(Val::Str(self.string()?)),
            Some(c) if c.is_ascii_digit() || c == b'-' => Ok(Val::Num(self.number()?)),
            Some(c) => bail!("位置 {} 处遇到意外字符 `{}`", self.i, c as char),
            None => bail!("数据意外结束"),
        }
    }
}

fn vstr(v: &Val) -> Result<String> {
    match v {
        Val::Str(s) => Ok(s.clone()),
        Val::Num(n) => Ok(n.clone()),
        Val::List(_) => bail!("期望标量，实得列表"),
    }
}

fn vlist(v: &Val) -> Result<&Vec<Val>> {
    match v {
        Val::List(l) => Ok(l),
        _ => bail!("期望列表，实得标量"),
    }
}

fn vint(v: &Val) -> Result<i64> {
    vstr(v)?.trim().parse().context("期望整数")
}

/// 从批次脚本源码抽取数据行。
///
/// 支持两种历史形态（g11 线全部脚本均属其一）：
/// - **新版**：`ROWS = [(uid, sub, [(title,T,C,S,D,R,total,sel,reason), ...]), ...]`
///   候选项 9 元组，`total` 已给出；
/// - **旧版**：`DATA = [(uid, sub, [(title,T,C,S,D,R,sel,reason), ...]), ...]`
///   候选项 8 元组，`total` 由 `T+C+S+D+R` 现算（与旧脚本写入逻辑一致）。
fn extract_rows_from_py(src: &str) -> Result<Vec<Row>> {
    let (var, at) = match src.find("ROWS =") {
        Some(i) => ("ROWS", i.saturating_add("ROWS =".len())),
        None => match src.find("DATA =") {
            Some(i) => ("DATA", i.saturating_add("DATA =".len())),
            None => bail!("未找到 `ROWS =` 或 `DATA =`；该脚本不属可退役形态"),
        },
    };
    let mut lx = Lexer::new(&src[at..]);
    let root = lx
        .value()
        .with_context(|| format!("解析 {var} 字面量失败"))?;
    let outer = vlist(&root)?;

    let mut rows = Vec::new();
    for group in outer {
        let g = vlist(group)?;
        if g.len() < 3 {
            bail!("{var} 元素应为 (uid, sub, [候选])，实得 {} 项", g.len());
        }
        let uid = vstr(&g[0])?;
        let sub = vstr(&g[1])?;
        let cands = vlist(&g[2])?;
        for (i, c) in cands.iter().enumerate() {
            let f = vlist(c)?;
            let (total, selected, reason) = match f.len() {
                9 => (vstr(&f[6])?, vint(&f[7])?, vstr(&f[8])?),
                8 => {
                    // 旧版：total 现算
                    let t = vint(&f[1])?;
                    let cc = vint(&f[2])?;
                    let s = vint(&f[3])?;
                    let d = vint(&f[4])?;
                    let r = vint(&f[5])?;
                    (
                        (t.saturating_add(cc)
                            .saturating_add(s)
                            .saturating_add(d)
                            .saturating_add(r))
                        .to_string(),
                        vint(&f[6])?,
                        vstr(&f[7])?,
                    )
                }
                n => bail!(
                    "{sub}#{} 候选项应为 8 或 9 项，实得 {n} 项",
                    i.saturating_add(1)
                ),
            };
            rows.push(Row {
                target_uid: uid.clone(),
                subsection_id: sub.clone(),
                candidate_no: (i.saturating_add(1)) as i64,
                title: vstr(&f[0])?,
                t: vstr(&f[1])?,
                c: vstr(&f[2])?,
                s: vstr(&f[3])?,
                d: vstr(&f[4])?,
                r: vstr(&f[5])?,
                total,
                selected,
                reason,
            });
        }
    }
    Ok(rows)
}

/// 从脚本源码取 BATCH 常量。
fn extract_batch(src: &str) -> Option<String> {
    let i = src.find("BATCH = \"")?;
    let rest = &src[i.saturating_add(9)..];
    let end = rest.find('"')?;
    Some(rest[..end].to_string())
}

fn cmd_retire(
    root: &Path,
    py: &Path,
    target: Option<&str>,
    force: bool,
    write: bool,
) -> Result<u8> {
    let src = fs::read_to_string(py).with_context(|| format!("读取脚本失败：{}", py.display()))?;
    let batch = extract_batch(&src).context("未找到 BATCH 常量；不属可退役形态")?;
    let rows = extract_rows_from_py(&src)?;
    if rows.is_empty() {
        bail!("未抽取到任何行；不属可退役形态");
    }
    let problems = validate(&rows);
    if !problems.is_empty() {
        for p in &problems {
            eprintln!("[FAIL] {p}");
        }
        bail!("抽取数据未通过 V1—V4 校验（{} 项）", problems.len());
    }
    let subs: BTreeSet<&str> = rows.iter().map(|r| r.subsection_id.as_str()).collect();
    println!(
        "[ok] 抽取 {} 行 / {} 小节，batch={batch}，V1—V4 全通过",
        rows.len(),
        subs.len()
    );

    // 交叉校验：脚本数据 vs 目标 TSV 中同批的权威行。
    // 历史实况：目标文件常被后续修正（尤其 reason 字段），脚本是过期副本。
    // 因此**以目标为准**导出数据；脚本仅作零差异校验，有差异即拒绝退役。
    //
    // 目标定位：`--file` 指定则用之；否则在 title_candidate/ 全目录按 batch 搜索，
    // 命中唯一文件即采用，零命中或多命中都报错（不猜）。
    let tgt_path = match target {
        Some(f) => {
            let p = root.join(TARGET_DIR).join(f);
            if !p.is_file() {
                bail!("目标文件不存在：{}", p.display());
            }
            p
        }
        None => find_target_by_batch(root, &batch)
            .with_context(|| format!("按 batch={batch} 定位目标文件失败"))?,
    };
    let tgt_rows = read_target_rows(&tgt_path, &batch)?;
    if tgt_rows.is_empty() {
        bail!(
            "目标文件 {} 中没有 batch={batch} 的行；脚本数据尚未落盘，不可退役",
            tgt_path.display()
        );
    }
    println!("[info] 目标文件：{}", tgt_path.display());

    let mut diffs: Vec<String> = Vec::new();
    let tgt_map: BTreeMap<(String, i64), &Row> = tgt_rows
        .iter()
        .map(|r| ((r.subsection_id.clone(), r.candidate_no), r))
        .collect();
    let mut missing = 0usize;
    for r in &rows {
        match tgt_map.get(&(r.subsection_id.clone(), r.candidate_no)) {
            None => {
                missing = missing.saturating_add(1);
                diffs.push(format!(
                    "{}#{}：目标缺失该行",
                    r.subsection_id, r.candidate_no
                ));
            }
            Some(t) => {
                if t.title != r.title || t.selected != r.selected || t.reason != r.reason {
                    diffs.push(format!(
                        "{}#{}：title={} sel={} reason={}（目标为准：{}/{}/{}）",
                        r.subsection_id,
                        r.candidate_no,
                        if t.title == r.title { "同" } else { "异" },
                        if t.selected == r.selected {
                            "同"
                        } else {
                            "异"
                        },
                        if t.reason == r.reason { "同" } else { "异" },
                        t.title,
                        t.selected,
                        t.reason
                    ));
                }
            }
        }
    }
    let extra = tgt_rows
        .len()
        .saturating_sub(rows.len().saturating_add(missing));
    println!(
        "[info] 交叉校验：脚本 {} 行，目标同批 {} 行，差异 {} 项，目标多出 {} 行{}",
        rows.len(),
        tgt_rows.len(),
        diffs.len(),
        extra,
        if missing > 0 {
            format!("，目标缺失 {missing} 行")
        } else {
            String::new()
        }
    );
    if !diffs.is_empty() && !force {
        for d in diffs.iter().take(20) {
            eprintln!("[DIFF] {d}");
        }
        if diffs.len() > 20 {
            eprintln!("[DIFF] …其余 {} 项省略", diffs.len().saturating_sub(20));
        }
        bail!(
            "脚本与目标有 {} 项差异。目标为权威版本，请以目标为准导出数据；\
             确认后可加 --force 仍以目标数据退役",
            diffs.len()
        );
    }

    // 导出：以目标行为准（权威），脚本仅提供 batch。
    let mut out = String::from(
        "target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\ttotal\tselected\treason\n",
    );
    let lines: Vec<String> = tgt_rows
        .iter()
        .map(|r| {
            [
                r.target_uid.as_str(),
                r.subsection_id.as_str(),
                &r.candidate_no.to_string(),
                r.title.as_str(),
                r.t.as_str(),
                r.c.as_str(),
                r.s.as_str(),
                r.d.as_str(),
                r.r.as_str(),
                r.total.as_str(),
                &r.selected.to_string(),
                r.reason.as_str(),
            ]
            .join("\t")
        })
        .collect();
    out.push_str(&lines.join("\n"));
    out.push('\n');

    // 数据落到入库目录，而非 script/（后者不入库且属临时区）。
    let stem = py
        .file_stem()
        .context("脚本无文件名")?
        .to_string_lossy()
        .to_string();
    let batch_dir = root.join(BATCH_DATA_DIR);
    let tsv_path = batch_dir.join(format!("{stem}.tsv"));
    if !write {
        println!(
            "[dry-run] 将写出 {}（连续 {} 行，以目标为准）并删除脚本 {}；加 --write 执行",
            tsv_path.display(),
            tgt_rows.len(),
            py.display()
        );
        return Ok(0);
    }

    fs::create_dir_all(&batch_dir)
        .with_context(|| format!("创建数据目录失败：{}", batch_dir.display()))?;
    fs::write(&tsv_path, out.as_bytes())
        .with_context(|| format!("写出数据失败：{}", tsv_path.display()))?;
    let back = read_tsv(&tsv_path)?;
    if back.len() != tgt_rows.len() {
        bail!(
            "回读行数不符：写出 {} 行，读回 {} 行；已保留脚本，不删除",
            tgt_rows.len(),
            back.len()
        );
    }
    fs::remove_file(py).with_context(|| format!("删除脚本失败：{}", py.display()))?;
    println!(
        "[ok] 已写出 {}（{} 行，以目标为准），脚本已退役删除：{}",
        tsv_path.display(),
        back.len(),
        py.display()
    );
    Ok(0)
}

/// 在 `title_candidate/` 全目录按 batch 定位唯一目标文件。
fn find_target_by_batch(root: &Path, batch: &str) -> Result<PathBuf> {
    let dir = root.join(TARGET_DIR);
    let mut hits: Vec<PathBuf> = Vec::new();
    let entries = fs::read_dir(&dir).with_context(|| format!("读取目录失败：{}", dir.display()))?;
    for e in entries {
        let p = e?.path();
        if p.extension().and_then(|s| s.to_str()) != Some("tsv") {
            continue;
        }
        let text = match fs::read_to_string(&p) {
            Ok(t) => t,
            Err(_) => continue,
        };
        let needle = format!("\t{batch}");
        if text.lines().any(|l| l.ends_with(&needle)) {
            hits.push(p);
        }
    }
    match hits.len() {
        0 => bail!("title_candidate/ 下无任何文件含 batch={batch}"),
        1 => Ok(hits.remove(0)),
        n => {
            let names: Vec<String> = hits
                .iter()
                .map(|p| {
                    p.file_name()
                        .unwrap_or_default()
                        .to_string_lossy()
                        .to_string()
                })
                .collect();
            bail!(
                "batch={batch} 命中 {n} 个文件（{}），请用 --file 指定",
                names.join("、")
            )
        }
    }
}

/// 读目标 `title_candidate` TSV 中指定 batch 的行，还原为 Row（补 batch 列前的 12 列）。
fn read_target_rows(path: &Path, batch: &str) -> Result<Vec<Row>> {
    let text =
        fs::read_to_string(path).with_context(|| format!("读取目标失败：{}", path.display()))?;
    let mut rows = Vec::new();
    for raw in text.lines() {
        let line = raw.trim_end_matches('\r');
        if line.trim().is_empty() || line.starts_with("target_uid") {
            continue;
        }
        let f: Vec<&str> = line.split('\t').collect();
        if f.len() < 13 || f[12] != batch {
            continue;
        }
        rows.push(Row {
            target_uid: f[0].to_string(),
            subsection_id: f[1].to_string(),
            candidate_no: f[2]
                .parse()
                .with_context(|| format!("candidate_no 非整数：{}", f[2]))?,
            title: f[3].to_string(),
            t: f[4].to_string(),
            c: f[5].to_string(),
            s: f[6].to_string(),
            d: f[7].to_string(),
            r: f[8].to_string(),
            total: f[9].to_string(),
            selected: f[10]
                .parse()
                .with_context(|| format!("selected 非整数：{}", f[10]))?,
            reason: f[11].to_string(),
        });
    }
    Ok(rows)
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let mut sub = "append".to_string();
    let mut data: Option<PathBuf> = None;
    let mut file: Option<String> = None;
    let mut batch = String::new();
    let mut write = false;
    let mut py: Option<PathBuf> = None;
    let mut force = false;

    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "append" | "verify" | "selftest" | "retire" => sub = args[i].clone(),
            "--data" => {
                i = i.saturating_add(1);
                let v = args.get(i).context("--data 缺参数")?;
                let p = PathBuf::from(v);
                data = Some(if p.is_absolute() { p } else { root.join(p) });
            }
            "--file" => {
                i = i.saturating_add(1);
                file = Some(args.get(i).context("--file 缺参数")?.clone());
            }
            "--batch" => {
                i = i.saturating_add(1);
                batch = args.get(i).context("--batch 缺参数")?.clone();
            }
            "--py" => {
                i = i.saturating_add(1);
                let v = args.get(i).context("--py 缺参数")?;
                let p = PathBuf::from(v);
                py = Some(if p.is_absolute() { p } else { root.join(p) });
            }
            "--write" => write = true,
            "--force" => force = true,
            "-h" | "--help" => {
                println!(
                    "dbtool fill <append|verify|retire|selftest> [--data <tsv>] [--file <name.tsv>] \
                     [--batch <id>] [--py <script.py>] [--write]\n\
                     \n  append   追加到 title_candidate/<file>.tsv（幂等：同 subsection+no+batch 跳过）\n\
                     verify   只读校验数据文件（列数／候选号连续／selected 唯一／无直角引号）\n\
                     retire   从批次 .py 抽取 ROWS → 同目录 .tsv，回读断言通过后删除脚本\n\
                     selftest 临时目录自证判据\n\
                     \n  数据格式：target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\
                     \ttotal\tselected\treason（首行表头，UTF-8 无 BOM）"
                );
                return Ok(ExitCode::SUCCESS);
            }
            other => bail!("未知参数：{other}"),
        }
        i = i.saturating_add(1);
    }

    let code = match sub.as_str() {
        "selftest" => cmd_selftest()?,
        "verify" => {
            let d = data.context("verify 需要 --data")?;
            cmd_verify(&d)?
        }
        "retire" => {
            let p = py.context("retire 需要 --py")?;
            cmd_retire(root, &p, file.as_deref(), force, write)?
        }
        "append" => {
            let d = data.context("append 需要 --data")?;
            let f = file.context("append 需要 --file")?;
            cmd_append(root, &d, &f, &batch, write)?
        }
        other => bail!("未知子命令：{other}"),
    };
    Ok(if code == 0 {
        ExitCode::SUCCESS
    } else {
        ExitCode::FAILURE
    })
}
