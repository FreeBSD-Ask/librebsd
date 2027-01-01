//! `dbtool claim-link` —— `claim_evidence` 链接表的统一写入口与修库工具。
//!
//! 背景：008-1—11 各线历史上各自用「事务外取 max(id)+1」写入本表，留下三类长期
//! 缺陷：① `id` 为 NULL；② 两条不同 (`claim_id,evidence_id,role`) 拿到同一 `id`；
//! ③ claim／evidence 已落而链接未落（静默漏写）。本模块把三类缺陷的探测与修复
//! 收敛到一个 Rust 入口，并作为链接表的唯一写者，取代各线自带的 Python 写库脚本。
//!
//! 判据（与 `流程规则/07-数据库与数据层.md` 写库门禁一致）：
//! - 三元组 (`claim_id`, `evidence_id`, role) 必须唯一（19 号 PK 语义）；
//! - `id` 必须非 NULL 且全表唯一；
//! - 每条链两端必须存在（两侧均无孤儿）。
//!
//! 子命令：
//! - `audit`    只读：三类缺陷与孤儿计数（`--json` 输出机读）
//! - `fill-id`  写：按 `(created_at, rowid)` 时序为 NULL id 续编
//! - `dedup-id` 写：重复 id 中较早者留号，其余改号到表尾
//! - `add`      写：stdin TSV 补链，事务内取号，写后逐条回读断言
//! - `selftest` 临时库自证判据，不碰生产库
//!
//! 写动作默认 dry-run，需 `--write` 才落库；写前应已跑
//! `dbtool audit guard --db historical_claims` 并持水位锁。

use crate::duck;
use anyhow::{Context, Result, bail};
use std::collections::BTreeSet;
use std::io::Read;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

const DB_REL: &str = "04-现代研究文献/historical_claims.duckdb";
const TABLE: &str = "claim_evidence";

// ---------------------------------------------------------------- 取值辅助

fn scalar_i64(db: &Path, sql: &str) -> Result<i64> {
    let rows = duck::query_rows(db, sql)?;
    let first = match rows.first() {
        Some(v) => v,
        None => return Ok(0),
    };
    let obj = first.as_object().context("标量行非对象")?;
    let val = obj.values().next().context("标量行无列")?;
    match val {
        serde_json::Value::Null => Ok(0),
        serde_json::Value::Number(n) => Ok(n.as_i64().unwrap_or(0)),
        serde_json::Value::String(s) if s.trim().is_empty() => Ok(0),
        other => other
            .to_string()
            .trim()
            .parse::<i64>()
            .with_context(|| format!("标量非整数：{other}")),
    }
}

fn row_str(obj: &serde_json::Value, key: &str) -> String {
    match obj.get(key) {
        Some(serde_json::Value::String(s)) => s.clone(),
        Some(serde_json::Value::Null) | None => String::new(),
        Some(other) => other.to_string(),
    }
}

fn lit(s: &str) -> String {
    duck::quote_literal(s)
}

// ---------------------------------------------------------------- 缺陷探测

#[derive(Debug, Default, Clone, Copy)]
pub struct Defects {
    pub total: i64,
    pub null_id: i64,
    pub dup_id_groups: i64,
    pub dup_id_rows: i64,
    pub dup_triple: i64,
    pub orphan_claim: i64,
    pub orphan_evidence: i64,
}

impl Defects {
    #[must_use]
    pub fn clean(&self) -> bool {
        self.null_id == 0
            && self.dup_id_groups == 0
            && self.dup_triple == 0
            && self.orphan_claim == 0
            && self.orphan_evidence == 0
    }
}

fn scan_defects(db: &Path) -> Result<Defects> {
    let total = scalar_i64(db, &format!("SELECT count(*) AS n FROM {TABLE}"))?;
    let null_id = scalar_i64(
        db,
        &format!("SELECT count(*) AS n FROM {TABLE} WHERE id IS NULL"),
    )?;
    let dup_id_groups = scalar_i64(
        db,
        &format!(
            "SELECT count(*) AS n FROM (SELECT id FROM {TABLE} WHERE id IS NOT NULL \
             GROUP BY id HAVING count(*)>1)"
        ),
    )?;
    let dup_id_rows = scalar_i64(
        db,
        &format!(
            "SELECT count(*) AS n FROM {TABLE} WHERE id IN \
             (SELECT id FROM {TABLE} WHERE id IS NOT NULL GROUP BY id HAVING count(*)>1)"
        ),
    )?;
    let dup_triple = scalar_i64(
        db,
        &format!(
            "SELECT count(*) AS n FROM (SELECT claim_id,evidence_id,role FROM {TABLE} \
             GROUP BY 1,2,3 HAVING count(*)>1)"
        ),
    )?;
    let orphan_claim = scalar_i64(
        db,
        &format!(
            "SELECT count(*) AS n FROM {TABLE} ce LEFT JOIN claim c ON ce.claim_id=c.claim_id \
             WHERE c.claim_id IS NULL"
        ),
    )?;
    let orphan_evidence = scalar_i64(
        db,
        &format!(
            "SELECT count(*) AS n FROM {TABLE} ce \
             LEFT JOIN evidence e ON ce.evidence_id=e.evidence_id WHERE e.evidence_id IS NULL"
        ),
    )?;
    Ok(Defects {
        total,
        null_id,
        dup_id_groups,
        dup_id_rows,
        dup_triple,
        orphan_claim,
        orphan_evidence,
    })
}

// ---------------------------------------------------------------- 子命令

fn cmd_audit(db: &Path, json: bool) -> Result<u8> {
    let d = scan_defects(db)?;
    if json {
        println!(
            "{{\"table\":\"{TABLE}\",\"total\":{},\"null_id\":{},\"dup_id_groups\":{},\
             \"dup_id_rows\":{},\"dup_triple\":{},\"orphan_claim\":{},\"orphan_evidence\":{},\
             \"clean\":{}}}",
            d.total,
            d.null_id,
            d.dup_id_groups,
            d.dup_id_rows,
            d.dup_triple,
            d.orphan_claim,
            d.orphan_evidence,
            d.clean()
        );
    } else {
        println!("== dbtool claim-link audit ==");
        println!("  表={TABLE}  总行数={}", d.total);
        println!("  NULL id 行={}", d.null_id);
        println!("  重复 id：{} 组 / {} 行", d.dup_id_groups, d.dup_id_rows);
        println!("  重复三元组={}", d.dup_triple);
        println!("  孤儿 claim={}", d.orphan_claim);
        println!("  孤儿 evidence={}", d.orphan_evidence);
        println!("  裁决: {}", if d.clean() { "PASS" } else { "FAIL" });
    }
    Ok(u8::from(!d.clean()))
}

fn cmd_fill_id(db: &Path, write: bool) -> Result<u8> {
    let null_cnt = scalar_i64(
        db,
        &format!("SELECT count(*) AS n FROM {TABLE} WHERE id IS NULL"),
    )?;
    if null_cnt == 0 {
        println!("[info] 无 NULL id，跳过");
        return Ok(0);
    }
    let max_id = scalar_i64(db, &format!("SELECT coalesce(max(id),0) AS n FROM {TABLE}"))?;
    println!(
        "[plan] {null_cnt} 行 NULL id → 续编 {}..{}",
        max_id + 1,
        max_id + null_cnt
    );
    if !write {
        println!("[dry-run] 未写库；加 --write 落库");
        return Ok(0);
    }
    let sql = format!(
        "BEGIN TRANSACTION;\n\
         CREATE OR REPLACE TEMP TABLE _fill AS\n\
         SELECT rowid AS rid,\n\
                {max_id} + row_number() OVER (ORDER BY created_at NULLS LAST, rowid) AS new_id\n\
         FROM {TABLE} WHERE id IS NULL;\n\
         UPDATE {TABLE} SET id = (SELECT new_id FROM _fill f WHERE f.rid = {TABLE}.rowid)\n\
         WHERE id IS NULL;\n\
         COMMIT;\n"
    );
    duck::run_sql_db(db, &sql)?;
    let left = scalar_i64(
        db,
        &format!("SELECT count(*) AS n FROM {TABLE} WHERE id IS NULL"),
    )?;
    if left != 0 {
        bail!("续编后仍有 {left} 行 NULL id");
    }
    println!("[ok] 已续编 {null_cnt} 行，残留 NULL id=0");
    Ok(0)
}

fn cmd_dedup_id(db: &Path, write: bool) -> Result<u8> {
    let dup_groups = scalar_i64(
        db,
        &format!(
            "SELECT count(*) AS n FROM (SELECT id FROM {TABLE} WHERE id IS NOT NULL \
             GROUP BY id HAVING count(*)>1)"
        ),
    )?;
    if dup_groups == 0 {
        println!("[info] 无重复 id，跳过");
        return Ok(0);
    }
    let dup_rows = scalar_i64(
        db,
        &format!(
            "SELECT count(*) AS n FROM {TABLE} WHERE id IN \
             (SELECT id FROM {TABLE} WHERE id IS NOT NULL GROUP BY id HAVING count(*)>1)"
        ),
    )?;
    let need_renumber = dup_rows - dup_groups;
    let max_id = scalar_i64(db, &format!("SELECT coalesce(max(id),0) AS n FROM {TABLE}"))?;
    println!(
        "[plan] {dup_groups} 组重复 / {dup_rows} 行；每组留 1 行，{need_renumber} 行改号到 {}..",
        max_id + 1
    );
    if !write {
        println!("[dry-run] 未写库；加 --write 落库");
        return Ok(0);
    }
    let sql = format!(
        "BEGIN TRANSACTION;\n\
         CREATE OR REPLACE TEMP TABLE _rn AS\n\
         SELECT rowid AS rid,\n\
                {max_id} + row_number() OVER (ORDER BY id, created_at NULLS LAST, rowid) AS new_id\n\
         FROM (\n\
           SELECT id, created_at, rowid,\n\
                  row_number() OVER (PARTITION BY id ORDER BY created_at NULLS LAST, rowid) AS rn\n\
           FROM {TABLE} WHERE id IS NOT NULL\n\
         ) t WHERE rn > 1;\n\
         UPDATE {TABLE} SET id = (SELECT new_id FROM _rn r WHERE r.rid = {TABLE}.rowid)\n\
         WHERE rowid IN (SELECT rid FROM _rn);\n\
         COMMIT;\n"
    );
    duck::run_sql_db(db, &sql)?;
    let left = scalar_i64(
        db,
        &format!(
            "SELECT count(*) AS n FROM (SELECT id FROM {TABLE} WHERE id IS NOT NULL \
             GROUP BY id HAVING count(*)>1)"
        ),
    )?;
    if left != 0 {
        bail!("消解后仍有 {left} 组重复 id");
    }
    println!("[ok] 已改号 {need_renumber} 行，残留重复组=0");
    Ok(0)
}

/// 一条待补链接。
struct Link {
    claim_id: String,
    evidence_id: String,
    role: String,
}

fn cmd_add(db: &Path, write: bool) -> Result<u8> {
    let mut buf = String::new();
    std::io::stdin()
        .read_to_string(&mut buf)
        .context("读取 stdin 失败")?;
    let mut links: Vec<Link> = Vec::new();
    let mut seen: BTreeSet<(String, String, String)> = BTreeSet::new();
    for (i, raw) in buf.lines().enumerate() {
        let line = raw.trim_end_matches('\r');
        if line.trim().is_empty() || line.starts_with('#') {
            continue;
        }
        let f: Vec<&str> = line.split('\t').collect();
        if f.len() < 3 {
            bail!("第 {} 行字段不足 3：{line}", i + 1);
        }
        let l = Link {
            claim_id: f[0].trim().to_string(),
            evidence_id: f[1].trim().to_string(),
            role: f[2].trim().to_string(),
        };
        if l.claim_id.is_empty() || l.evidence_id.is_empty() || l.role.is_empty() {
            bail!("第 {} 行有空字段：{line}", i + 1);
        }
        if !seen.insert((l.claim_id.clone(), l.evidence_id.clone(), l.role.clone())) {
            bail!("第 {} 行三元组在输入内重复：{line}", i + 1);
        }
        links.push(l);
    }
    if links.is_empty() {
        bail!("stdin 无有效链接行");
    }
    println!("[plan] 待补 {} 条链接", links.len());

    let mut problems: Vec<String> = Vec::new();
    for l in &links {
        let exists = scalar_i64(
            db,
            &format!(
                "SELECT count(*) AS n FROM {TABLE} WHERE claim_id={} AND evidence_id={} AND role={}",
                lit(&l.claim_id),
                lit(&l.evidence_id),
                lit(&l.role)
            ),
        )?;
        if exists > 0 {
            problems.push(format!(
                "{}|{}|{} 已存在",
                l.claim_id, l.evidence_id, l.role
            ));
        }
        let c = scalar_i64(
            db,
            &format!(
                "SELECT count(*) AS n FROM claim WHERE claim_id={}",
                lit(&l.claim_id)
            ),
        )?;
        if c == 0 {
            problems.push(format!("claim 不存在：{}", l.claim_id));
        }
        let e = scalar_i64(
            db,
            &format!(
                "SELECT count(*) AS n FROM evidence WHERE evidence_id={}",
                lit(&l.evidence_id)
            ),
        )?;
        if e == 0 {
            problems.push(format!("evidence 不存在：{}", l.evidence_id));
        }
    }
    if !problems.is_empty() {
        for p in &problems {
            eprintln!("[FAIL] {p}");
        }
        bail!("前置校验未通过（{} 项）", problems.len());
    }

    if !write {
        println!("[dry-run] 未写库；加 --write 落库");
        return Ok(0);
    }

    // 取号与插入同一条语句：`max(id)` 在事务内求值，杜绝「事务外读 max → 并发撞号」。
    // 这是本模块存在的首要理由（历史 31 组重复 id 全由此竞态造成）。
    let mut values = String::new();
    for (k, l) in links.iter().enumerate() {
        if k > 0 {
            values.push_str(",\n");
        }
        values.push_str(&format!(
            "({}, {}, {})",
            lit(&l.claim_id),
            lit(&l.evidence_id),
            lit(&l.role)
        ));
    }
    let sql = format!(
        "BEGIN TRANSACTION;\n\
         INSERT INTO {TABLE} (id, claim_id, evidence_id, role, created_at)\n\
         SELECT base.n + row_number() OVER (), v.claim_id, v.evidence_id, v.role, now()\n\
         FROM (VALUES\n{values}\n         ) AS v(claim_id, evidence_id, role)\n\
         CROSS JOIN (SELECT coalesce(max(id),0) AS n FROM {TABLE}) AS base;\n\
         COMMIT;\n"
    );
    duck::run_sql_db(db, &sql)?;

    // 回读断言：逐条确认三元组已落库且 id 非空唯一
    let mut bad = 0usize;
    for l in &links {
        let rows = duck::query_rows(
            db,
            &format!(
                "SELECT id FROM {TABLE} WHERE claim_id={} AND evidence_id={} AND role={}",
                lit(&l.claim_id),
                lit(&l.evidence_id),
                lit(&l.role)
            ),
        )?;
        let ok = rows.len() == 1 && !row_str(&rows[0], "id").is_empty();
        if !ok {
            eprintln!(
                "[FAIL] 回读不符：{}|{}|{} 实得 {} 行",
                l.claim_id,
                l.evidence_id,
                l.role,
                rows.len()
            );
            bad += 1;
        }
    }
    if bad > 0 {
        bail!("{bad} 条回读断言失败");
    }

    // 全表不变式：id 唯一且非空（PK 之外的独立断言，防同批并发写入破坏）
    let d = scan_defects(db)?;
    if d.null_id != 0 || d.dup_id_groups != 0 {
        bail!(
            "写入后不变式被破坏：NULL id={}，重复 id 组={}",
            d.null_id,
            d.dup_id_groups
        );
    }
    println!(
        "[ok] 已写入 {} 条，回读断言全通过，全表 id 唯一非空",
        links.len()
    );
    Ok(0)
}

fn cmd_selftest() -> Result<u8> {
    let tmp =
        std::env::temp_dir().join(format!("dbtool_claim_link_selftest_{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&tmp);
    std::fs::create_dir_all(&tmp)?;
    let db = tmp.join("t.duckdb");

    let setup = format!(
        "CREATE TABLE claim(claim_id VARCHAR);\n\
         INSERT INTO claim VALUES ('C1'),('C2'),('C3');\n\
         CREATE TABLE evidence(evidence_id VARCHAR);\n\
         INSERT INTO evidence VALUES ('E1'),('E2'),('E3');\n\
         CREATE TABLE {TABLE}(id BIGINT, claim_id VARCHAR, evidence_id VARCHAR,\
         role VARCHAR, created_at TIMESTAMP);\n\
         INSERT INTO {TABLE} VALUES\n\
         (1,'C1','E1','supporting',TIMESTAMP '2026-01-01 00:00:00'),\n\
         (1,'C2','E2','supporting',TIMESTAMP '2026-01-02 00:00:00'),\n\
         (NULL,'C3','E3','supporting',TIMESTAMP '2026-01-03 00:00:00');\n"
    );
    duck::run_sql_db(&db, &setup)?;

    let mut fail = 0u32;
    macro_rules! check {
        ($name:expr, $cond:expr) => {
            if $cond {
                println!("  PASS  {}", $name);
            } else {
                println!("  FAIL  {}", $name);
                fail += 1;
            }
        };
    }

    println!("== claim-link selftest ==");
    let d = scan_defects(&db)?;
    check!("识别 1 行 NULL id", d.null_id == 1);
    check!("识别 1 组重复 id", d.dup_id_groups == 1);
    check!("识别 2 行落在重复 id 上", d.dup_id_rows == 2);
    check!("无重复三元组", d.dup_triple == 0);
    check!(
        "空库外无孤儿",
        d.orphan_claim == 0 && d.orphan_evidence == 0
    );

    let fix_null = format!(
        "BEGIN;\n\
         CREATE OR REPLACE TEMP TABLE _f AS\n\
         SELECT rowid AS rid, 1 + row_number() OVER (ORDER BY created_at NULLS LAST, rowid) AS nid\n\
         FROM {TABLE} WHERE id IS NULL;\n\
         UPDATE {TABLE} SET id=(SELECT nid FROM _f f WHERE f.rid={TABLE}.rowid) WHERE id IS NULL;\n\
         COMMIT;\n"
    );
    duck::run_sql_db(&db, &fix_null)?;
    check!("NULL id 续编后清零", scan_defects(&db)?.null_id == 0);

    let fix_dup = format!(
        "BEGIN;\n\
         CREATE OR REPLACE TEMP TABLE _r AS\n\
         SELECT rowid AS rid,\n\
                3 + row_number() OVER (ORDER BY id, created_at NULLS LAST, rowid) AS nid\n\
         FROM (SELECT id, created_at, rowid,\n\
                      row_number() OVER (PARTITION BY id ORDER BY created_at NULLS LAST, rowid) AS rn\n\
               FROM {TABLE} WHERE id IS NOT NULL) t WHERE rn > 1;\n\
         UPDATE {TABLE} SET id=(SELECT nid FROM _r r WHERE r.rid={TABLE}.rowid)\n\
         WHERE rowid IN (SELECT rid FROM _r);\n\
         COMMIT;\n"
    );
    duck::run_sql_db(&db, &fix_dup)?;
    let d2 = scan_defects(&db)?;
    check!("重复 id 消解后为 0 组", d2.dup_id_groups == 0);
    check!("全表 id 唯一且非空", d2.dup_id_rows == 0 && d2.null_id == 0);

    duck::run_sql_db(
        &db,
        &format!("INSERT INTO {TABLE} VALUES (99,'CX','E1','supporting',NULL);"),
    )?;
    check!("孤儿 claim 可探测", scan_defects(&db)?.orphan_claim == 1);

    // 唯一性判据：制造重复三元组应被探测到
    duck::run_sql_db(
        &db,
        &format!("INSERT INTO {TABLE} VALUES (100,'C1','E1','supporting',NULL);"),
    )?;
    check!("重复三元组可探测", scan_defects(&db)?.dup_triple == 1);

    let _ = std::fs::remove_dir_all(&tmp);
    if fail == 0 {
        println!("裁决: PASS");
        Ok(0)
    } else {
        println!("裁决: FAIL（{fail} 项）");
        Ok(1)
    }
}

// ---------------------------------------------------------------- 入口

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let mut sub = "audit".to_string();
    let mut db: Option<PathBuf> = None;
    let mut write = false;
    let mut json = false;

    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "audit" | "fill-id" | "dedup-id" | "add" | "selftest" => {
                sub = args[i].clone();
            }
            "--db" => {
                i += 1;
                let v = args.get(i).context("--db 缺参数")?;
                let p = PathBuf::from(v);
                db = Some(if p.is_absolute() { p } else { root.join(p) });
            }
            "--write" => write = true,
            "--json" => json = true,
            "-h" | "--help" => {
                println!(
                    "dbtool claim-link <audit|fill-id|dedup-id|add|selftest> \
                     [--db <路径>] [--write] [--json]\n\
                     \n  audit     只读：NULL id／重复 id／重复三元组／孤儿计数\n\
                     fill-id   写：按 (created_at,rowid) 时序为 NULL id 续编\n\
                     dedup-id  写：重复 id 早者留号，晚者改号到表尾\n\
                     add       写：stdin TSV 补链（claim_id\tevidence_id\trole），\
                     事务内取号＋回读断言\n\
                     selftest  临时库自证判据"
                );
                return Ok(ExitCode::SUCCESS);
            }
            other => bail!("未知参数：{other}"),
        }
        i += 1;
    }

    let code = if sub == "selftest" {
        cmd_selftest()?
    } else {
        let db = db.unwrap_or_else(|| root.join(DB_REL));
        if !db.is_file() {
            bail!("库文件不存在：{}", db.display());
        }
        match sub.as_str() {
            "audit" => cmd_audit(&db, json)?,
            "fill-id" => cmd_fill_id(&db, write)?,
            "dedup-id" => cmd_dedup_id(&db, write)?,
            "add" => cmd_add(&db, write)?,
            other => bail!("未知子命令：{other}"),
        }
    };
    Ok(if code == 0 {
        ExitCode::SUCCESS
    } else {
        ExitCode::FAILURE
    })
}

/// 供 `audit-link-coverage` 门禁复用：只读扫描，返回缺陷计数（不打印）。
pub fn defects_of(db: &Path) -> Result<Defects> {
    scan_defects(db)
}
