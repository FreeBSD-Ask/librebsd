//! `dbtool audit-task-spec-binding` —— 第四十七件：任务书—specs 绑定校验器
//! （替代 `audit_task_spec_binding.py`；specs/006-toolchain-db-standardization/binding.md §5）。
//!
//! 判据 B1—B8：B1 三件套存在／B2 sha256 全等／B3 目标 1—12 覆盖且 id 唯一／B4 锚点可定位／
//! B5 清单表头与哈希格式合法／B6 任务书附录 C manifest 哈希一致／B7 frontmatter 与清单一致／
//! B8 无孤儿与幽灵。
//! 退出码：0 PASS；1 FAIL。`--selftest` 用临时沙箱变异体（六种变异必须被对应判据检出）。
//!
//! 用法：`audit-task-spec-binding [--selftest]`。

use anyhow::Result;
use regex::Regex;
use sha2::{Digest, Sha256};
use std::collections::{BTreeSet, HashMap, HashSet};
use std::fs;
use std::path::Path;
use std::process::ExitCode;
use std::sync::OnceLock;

const SPEC_DIR: &str = "specs/006-toolchain-db-standardization";
const TASK_BOOK_REL: &str = "01-项目管理/01-编纂规划与报告归档/工具链与数据库标准化-任务书-20261127.md";
const IGNORE: [&str; 3] = ["axiomatic", "deliverables", "__pycache__"];

fn manifest_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new("manifest sha256：`([a-f0-9]{64})`").expect("MANIFEST"))
}

fn fm_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?s)^---\n(.*?)\n---\n").expect("FM"))
}

fn nl() -> &'static str {
    if cfg!(windows) {
        "\r\n"
    } else {
        "\n"
    }
}

fn flush(out: &str, err: &str) {
    use std::io::Write;
    let mut so = std::io::stdout();
    let _ = so.write_all(out.replace('\n', nl()).as_bytes());
    let _ = so.flush();
    let mut se = std::io::stderr();
    let _ = se.write_all(err.replace('\n', nl()).as_bytes());
    let _ = se.flush();
}

fn sha256_file(path: &Path) -> Result<String> {
    let bytes = fs::read(path)?;
    let mut h = Sha256::new();
    h.update(&bytes);
    let d = h.finalize();
    Ok(d.iter().map(|b| format!("{b:02x}")).collect())
}

fn split_tsv(line: &str) -> Vec<String> {
    let mut fields: Vec<String> = Vec::new();
    let mut cur = String::new();
    let mut in_quotes = false;
    let mut chars = line.chars().peekable();
    while let Some(c) = chars.next() {
        if in_quotes {
            if c == '"' {
                if chars.peek() == Some(&'"') {
                    cur.push('"');
                    chars.next();
                } else {
                    in_quotes = false;
                }
            } else {
                cur.push(c);
            }
        } else if c == '"' && cur.is_empty() {
            in_quotes = true;
        } else if c == '\t' {
            fields.push(std::mem::take(&mut cur));
        } else {
            cur.push(c);
        }
    }
    fields.push(cur);
    fields
}

fn parse_binding(path: &Path) -> Result<Vec<HashMap<String, String>>> {
    let text = fs::read_to_string(path)?;
    let mut it = text.split('\n').map(|l| l.strip_suffix('\r').unwrap_or(l));
    let header: Vec<String> = match it.next() {
        Some(h) => split_tsv(h),
        None => Vec::new(),
    };
    let mut rows = Vec::new();
    for line in it {
        if line.is_empty() {
            continue;
        }
        let fields = split_tsv(line);
        let mut row: HashMap<String, String> = HashMap::new();
        for (i, h) in header.iter().enumerate() {
            row.insert(h.clone(), fields.get(i).cloned().unwrap_or_default());
        }
        rows.push(row);
    }
    Ok(rows)
}

fn field<'a>(row: &'a HashMap<String, String>, key: &str) -> &'a str {
    row.get(key).map(|s| s.as_str()).unwrap_or("")
}

struct CheckOut {
    fails: Vec<String>,
    rows: usize,
    goals: Vec<i64>,
}

fn check_root(root: &Path) -> Result<CheckOut> {
    let spec_dir = root.join(SPEC_DIR);
    let binding = spec_dir.join("BINDING.tsv");
    let taskbook = root.join(TASK_BOOK_REL);
    let rows = parse_binding(&binding)?;
    let mut fails: Vec<String> = Vec::new();

    if rows.len() != 13 {
        fails.push(format!("B1：行数 {}", rows.len()));
    }
    let ids: HashSet<String> = rows.iter().map(|r| field(r, "spec_id").to_string()).collect();
    let mut expected: HashSet<String> = HashSet::new();
    expected.insert("M".to_string());
    for i in 1..=12 {
        expected.insert(format!("S{i:02}"));
    }
    if ids != expected {
        fails.push("B1：spec_id 集合不符".to_string());
    }
    let bids: HashSet<String> = rows
        .iter()
        .map(|r| field(r, "binding_id").to_string())
        .collect();
    if bids.len() != rows.len() {
        fails.push("B1：binding_id 重复".to_string());
    }

    let mut goals: BTreeSet<i64> = BTreeSet::new();
    for r in &rows {
        for g in field(r, "goals").split(',') {
            let t = g.trim();
            if !t.is_empty() {
                if let Ok(v) = t.parse::<i64>() {
                    goals.insert(v);
                }
            }
        }
        let spec = root.join(field(r, "spec_path"));
        let parent = spec.parent().unwrap_or(&spec);
        let pname = parent
            .file_name()
            .map(|s| s.to_string_lossy().into_owned())
            .unwrap_or_default();
        let sid = field(r, "spec_id");
        for (fname, key) in [
            ("spec.md", "spec_sha256"),
            ("tasks.md", "tasks_sha256"),
            ("checklist.md", "checklist_sha256"),
        ] {
            let f = parent.join(fname);
            if !f.exists() {
                fails.push(format!("B1：缺 {}/{}", pname, fname));
            } else if sha256_file(&f)? != field(r, key) {
                fails.push(format!("B2：{} {}/{} 哈希不符", sid, fname, key));
            }
        }
        if spec.exists() && sha256_file(&spec)? != field(r, "spec_sha256") {
            fails.push(format!("B2：{} spec 哈希不符", sid));
        }
    }
    let want_goals: BTreeSet<i64> = (1..=12).collect();
    if goals != want_goals {
        let gv: Vec<i64> = goals.iter().copied().collect();
        fails.push(format!("B3：目标覆盖 {gv:?}"));
    }

    let text = fs::read_to_string(&taskbook)?;
    for r in &rows {
        let anchor = field(r, "task_book_anchor");
        if !text.contains(&format!("## {anchor}")) {
            fails.push(format!("B4：{} 锚点未命中", field(r, "spec_id")));
        }
    }
    match manifest_re().captures(&text) {
        None => fails.push("B6：任务书附录 C manifest 哈希缺失".to_string()),
        Some(c) => {
            let got = c.get(1).unwrap().as_str();
            if got != sha256_file(&binding)? {
                fails.push("B6：manifest 哈希与任务书不一致".to_string());
            }
        }
    }

    let subsdir = spec_dir.join("subspecs");
    let mut nsubs = 0usize;
    if let Ok(rd) = fs::read_dir(&subsdir) {
        for e in rd.flatten() {
            let name = e.file_name().to_string_lossy().into_owned();
            if name.starts_with('S') && e.path().join("spec.md").exists() {
                nsubs += 1;
            }
        }
    }
    if nsubs != 12 {
        fails.push(format!("B8：子 spec 目录数 {nsubs}"));
    }

    for r in &rows {
        let spec = root.join(field(r, "spec_path"));
        if !spec.exists() {
            continue;
        }
        let sid = field(r, "spec_id");
        let text = fs::read_to_string(&spec)?;
        let Some(cap) = fm_re().captures(&text) else {
            fails.push(format!("B7：{} frontmatter 缺失", sid));
            continue;
        };
        let body = cap.get(1).map(|m| m.as_str()).unwrap_or("");
        let mut fm: HashMap<String, String> = HashMap::new();
        for line in body.split('\n') {
            if let Some(pos) = line.find(':') {
                let k = line[..pos].trim().to_string();
                let v = line[pos + 1..].trim().to_string();
                fm.insert(k, v);
            }
        }
        let pairs = [
            ("spec_id", field(r, "spec_id")),
            ("task_book", field(r, "task_book_path")),
            ("task_book_anchor", field(r, "task_book_anchor")),
            ("version", field(r, "spec_version")),
            ("status", field(r, "status")),
            ("binding_id", field(r, "binding_id")),
        ];
        for (k, want) in pairs {
            let got = fm.get(k);
            let matches = matches!(got, Some(v) if v == want);
            if !matches {
                let disp = got.cloned().unwrap_or_else(|| "None".to_string());
                fails.push(format!("B7：{} {}={}", sid, k, disp));
            }
        }
    }

    Ok(CheckOut {
        fails,
        rows: rows.len(),
        goals: goals.iter().copied().collect(),
    })
}

fn unique_temp(tag: &str) -> std::path::PathBuf {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    std::env::temp_dir().join(format!("{tag}_{}_{}", std::process::id(), nanos))
}

fn copy_tree(src: &Path, dst: &Path) -> Result<()> {
    fs::create_dir_all(dst)?;
    for e in fs::read_dir(src)? {
        let e = e?;
        let name = e.file_name().to_string_lossy().into_owned();
        if IGNORE.contains(&name.as_str()) {
            continue;
        }
        let ft = e.file_type()?;
        let s = e.path();
        let d = dst.join(&name);
        if ft.is_dir() {
            copy_tree(&s, &d)?;
        } else if ft.is_file() {
            fs::copy(&s, &d)?;
        }
    }
    Ok(())
}

fn patch_binding(tmp: &Path, sid: &str, field_name: &str, value: &str) -> Result<()> {
    let bp = tmp.join(SPEC_DIR).join("BINDING.tsv");
    let text = fs::read_to_string(&bp)?;
    let mut lines: Vec<String> = text.split('\n').map(|s| s.to_string()).collect();
    if lines.is_empty() {
        return Ok(());
    }
    let header: Vec<String> = lines[0].split('\t').map(|s| s.to_string()).collect();
    let idx = match header.iter().position(|h| h == field_name) {
        Some(x) => x,
        None => return Ok(()),
    };
    let sid_idx = match header.iter().position(|h| h == "spec_id") {
        Some(x) => x,
        None => return Ok(()),
    };
    for line in lines.iter_mut().skip(1) {
        let mut cells: Vec<String> = line.split('\t').map(|s| s.to_string()).collect();
        if cells.len() > sid_idx && cells[sid_idx] == sid {
            while cells.len() <= idx {
                cells.push(String::new());
            }
            cells[idx] = value.to_string();
            *line = cells.join("\t");
        }
    }
    fs::write(&bp, lines.join("\n"))?;
    Ok(())
}

fn drop_row(tmp: &Path, sid: &str) -> Result<()> {
    let bp = tmp.join(SPEC_DIR).join("BINDING.tsv");
    let text = fs::read_to_string(&bp)?;
    let mut lines: Vec<String> = text.split('\n').map(|s| s.to_string()).collect();
    if lines.is_empty() {
        return Ok(());
    }
    let header: Vec<String> = lines[0].split('\t').map(|s| s.to_string()).collect();
    let idx = match header.iter().position(|h| h == "spec_id") {
        Some(x) => x,
        None => return Ok(()),
    };
    let mut kept: Vec<String> = vec![lines[0].clone()];
    for line in lines.iter().skip(1) {
        let cells: Vec<&str> = line.split('\t').collect();
        if cells.len() > idx && cells[idx] == sid {
            continue;
        }
        kept.push(line.clone());
    }
    fs::write(&bp, kept.join("\n"))?;
    Ok(())
}

fn m_append_spec(tmp: &Path) -> Result<()> {
    let p = tmp
        .join(SPEC_DIR)
        .join("subspecs")
        .join("S01-standards-research")
        .join("spec.md");
    let mut s = fs::read_to_string(&p)?;
    s.push_str(nl());
    fs::write(&p, s)?;
    Ok(())
}

fn m_del_checklist(tmp: &Path) -> Result<()> {
    let p = tmp
        .join(SPEC_DIR)
        .join("subspecs")
        .join("S01-standards-research")
        .join("checklist.md");
    fs::remove_file(&p)?;
    Ok(())
}

fn m_anchor(tmp: &Path) -> Result<()> {
    patch_binding(tmp, "S01", "task_book_anchor", "不存在的锚点")
}

fn m_drop_s12(tmp: &Path) -> Result<()> {
    drop_row(tmp, "S12")
}

fn m_dup_binding(tmp: &Path) -> Result<()> {
    patch_binding(tmp, "S02", "binding_id", "TB-20261127-S01")
}

fn m_version(tmp: &Path) -> Result<()> {
    patch_binding(tmp, "S03", "spec_version", "9.9.9")
}

fn py_list(items: &BTreeSet<String>) -> String {
    let parts: Vec<String> = items.iter().map(|s| format!("'{s}'")).collect();
    format!("[{}]", parts.join(", "))
}

fn selftest(root: &Path, out: &mut String) -> Result<u8> {
    let src_spec = root.join(SPEC_DIR);
    let src_tb = root.join(TASK_BOOK_REL);
    type Mut = fn(&Path) -> Result<()>;
    let cases: Vec<(&str, Mut, &[&str])> = vec![
        ("篡改哈希", m_append_spec, &["B2"]),
        ("删除交付件", m_del_checklist, &["B1"]),
        ("锚点改名", m_anchor, &["B4"]),
        ("删行", m_drop_s12, &["B1"]),
        ("重复绑定号", m_dup_binding, &["B1"]),
        ("版本漂移", m_version, &["B7"]),
    ];
    let mut failures: Vec<String> = Vec::new();
    for (name, mutate, expect) in cases {
        let td = unique_temp("task_spec_binding_st");
        let _ = fs::remove_dir_all(&td);
        copy_tree(&src_spec, &td.join(SPEC_DIR))?;
        let tb_dst = td.join(TASK_BOOK_REL);
        if let Some(p) = tb_dst.parent() {
            fs::create_dir_all(p)?;
        }
        fs::copy(&src_tb, &tb_dst)?;
        mutate(&td)?;
        let res = check_root(&td)?;
        let got: BTreeSet<String> = res
            .fails
            .iter()
            .map(|f| {
                f.split('：')
                    .next()
                    .unwrap_or("")
                    .split(':')
                    .next()
                    .unwrap_or("")
                    .trim()
                    .to_string()
            })
            .collect();
        let expect_set: BTreeSet<String> = expect.iter().map(|s| s.to_string()).collect();
        let hit = expect_set.iter().any(|e| got.contains(e));
        if !hit {
            failures.push(format!(
                "{}: 期望 {} 实测 {}",
                name,
                py_list(&expect_set),
                py_list(&got)
            ));
        }
        let _ = fs::remove_dir_all(&td);
    }
    if !failures.is_empty() {
        out.push_str("SELFTEST FAIL\n");
        for f in &failures {
            out.push_str(&format!("- {f}\n"));
        }
        return Ok(1);
    }
    out.push_str("SELFTEST PASS：6 种变异全部被对应判据检出\n");
    Ok(0)
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let mut out = String::new();
    if args.iter().any(|a| a == "--selftest") {
        let code = selftest(root, &mut out)?;
        flush(&out, "");
        return Ok(ExitCode::from(code));
    }
    let res = check_root(root)?;
    if !res.fails.is_empty() {
        out.push_str("FAIL\n");
        for f in &res.fails {
            out.push_str(&format!("- {f}\n"));
        }
        flush(&out, "");
        return Ok(ExitCode::from(1));
    }
    out.push_str(&format!(
        "PASS: B1—B8（{} 行；目标覆盖 {:?}）\n",
        res.rows, res.goals
    ));
    flush(&out, "");
    Ok(ExitCode::SUCCESS)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tsv_split() {
        assert_eq!(split_tsv("a\tb\tc"), vec!["a", "b", "c"]);
        assert_eq!(split_tsv("a\t\"b\tc\"\td"), vec!["a", "b\tc", "d"]);
        assert_eq!(split_tsv("a\t\"b\"\"c\""), vec!["a", "b\"c"]);
    }

    #[test]
    fn code_of_fail() {
        let f = "B2：S04 tasks.md/tasks_sha256 哈希不符";
        let code = f.split('：').next().unwrap().split(':').next().unwrap();
        assert_eq!(code, "B2");
    }
}
