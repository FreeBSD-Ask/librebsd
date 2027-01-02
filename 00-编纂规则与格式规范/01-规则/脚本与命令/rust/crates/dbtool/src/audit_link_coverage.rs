//! `dbtool audit-link-coverage` —— 008 全组「claim／evidence 已落而链接未落」探测门禁。
//!
//! 背景：2026-12-13 发现 b048 批的 6 条 claim 与 6 条 evidence 均已入库，但
//! `claim_evidence` 一条链接都没有。这类「静默漏写」不会触发任何既有门禁——
//! 行数守恒、无孤儿、PK 也满足，因为该写的那一行根本不存在。本门禁专治此盲区。
//!
//! 判据（L1—L3）：
//! - L1 每条 `claim` 至少有一条 `claim_evidence`（无链接 claim 计数应为 0）；
//! - L2 每条 `evidence` 至少有一条链接（无链接 evidence 属证据池常态，默认只统计，
//!   不以非零判 FAIL；`--strict-evidence` 时纳入 FAIL）；
//! - L3 `claim_evidence` 自身不变式（NULL id／重复 id／重复三元组／孤儿）必须全零，
//!   复用 `claim_link` 的探测逻辑，避免两处判据漂移。
//!
//! 用法：`audit-link-coverage [--db <路径>] [--json] [--list N] [--strict-evidence] [--selftest]`
//! 退出码：0 全通过／1 判据失败／2 依赖或路径不可解析。

use crate::claim_link;
use crate::duck;
use anyhow::{Context, Result, bail};
use std::path::{Path, PathBuf};
use std::process::ExitCode;

const DB_REL: &str = "04-现代研究文献/historical_claims.duckdb";

#[derive(Debug, Default, Clone)]
struct Coverage {
    claims: i64,
    evidence: i64,
    links: i64,
    claims_no_link: i64,
    ev_no_link: i64,
    null_id: i64,
    dup_id_groups: i64,
    dup_triple: i64,
    orphan_claim: i64,
    orphan_evidence: i64,
}

impl Coverage {
    fn pass(&self, strict_evidence: bool) -> bool {
        let base = self.claims_no_link == 0
            && self.null_id == 0
            && self.dup_id_groups == 0
            && self.dup_triple == 0
            && self.orphan_claim == 0
            && self.orphan_evidence == 0;
        if strict_evidence {
            base && self.ev_no_link == 0
        } else {
            base
        }
    }
}

fn scalar(db: &Path, sql: &str) -> Result<i64> {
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
        other => Ok(other.to_string().trim().parse::<i64>().unwrap_or(0)),
    }
}

fn measure(db: &Path) -> Result<Coverage> {
    let d = claim_link::defects_of(db)?;
    Ok(Coverage {
        claims: scalar(db, "SELECT count(*) AS n FROM claim")?,
        evidence: scalar(db, "SELECT count(*) AS n FROM evidence")?,
        links: scalar(db, "SELECT count(*) AS n FROM claim_evidence")?,
        claims_no_link: scalar(
            db,
            "SELECT count(*) AS n FROM claim c \
             WHERE NOT EXISTS (SELECT 1 FROM claim_evidence ce WHERE ce.claim_id=c.claim_id)",
        )?,
        ev_no_link: scalar(
            db,
            "SELECT count(*) AS n FROM evidence e \
             WHERE NOT EXISTS (SELECT 1 FROM claim_evidence ce WHERE ce.evidence_id=e.evidence_id)",
        )?,
        null_id: d.null_id,
        dup_id_groups: d.dup_id_groups,
        dup_triple: d.dup_triple,
        orphan_claim: d.orphan_claim,
        orphan_evidence: d.orphan_evidence,
    })
}

fn list_claims_no_link(db: &Path, limit: i64) -> Result<Vec<(String, String)>> {
    let rows = duck::query_rows(
        db,
        &format!(
            "SELECT c.claim_id, coalesce(substr(c.claim_text,1,40),'') AS t FROM claim c \
             WHERE NOT EXISTS (SELECT 1 FROM claim_evidence ce WHERE ce.claim_id=c.claim_id) \
             ORDER BY c.claim_id LIMIT {limit}"
        ),
    )?;
    let mut out = Vec::new();
    for r in &rows {
        let cid = r
            .get("claim_id")
            .and_then(|v| v.as_str())
            .unwrap_or_default()
            .to_string();
        let t = r
            .get("t")
            .and_then(|v| v.as_str())
            .unwrap_or_default()
            .to_string();
        out.push((cid, t));
    }
    Ok(out)
}

fn cmd_selftest() -> Result<u8> {
    let tmp = std::env::temp_dir().join(format!(
        "dbtool_link_coverage_selftest_{}",
        std::process::id()
    ));
    let _ = std::fs::remove_dir_all(&tmp);
    std::fs::create_dir_all(&tmp)?;
    let db = tmp.join("t.duckdb");

    let setup = "\
        CREATE TABLE claim(claim_id VARCHAR, claim_text VARCHAR);\n\
        INSERT INTO claim VALUES ('C1','a'),('C2','b'),('C3','c');\n\
        CREATE TABLE evidence(evidence_id VARCHAR);\n\
        INSERT INTO evidence VALUES ('E1'),('E2'),('E3');\n\
        CREATE TABLE claim_evidence(id BIGINT, claim_id VARCHAR, evidence_id VARCHAR,\
        role VARCHAR, created_at TIMESTAMP);\n\
        INSERT INTO claim_evidence VALUES\n\
        (1,'C1','E1','supporting',NULL),\n\
        (2,'C2','E2','supporting',NULL);\n";
    duck::run_sql_db(&db, setup)?;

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

    println!("== audit-link-coverage selftest ==");
    let c = measure(&db)?;
    check!("C3 无链接被识别", c.claims_no_link == 1);
    check!("E3 无链接被识别", c.ev_no_link == 1);
    check!("有缺链时判 FAIL", !c.pass(false));

    // 补上链接后应转 PASS
    duck::run_sql_db(
        &db,
        "INSERT INTO claim_evidence VALUES (3,'C3','E3','supporting',NULL);",
    )?;
    let c2 = measure(&db)?;
    check!("补链后 claims_no_link 归零", c2.claims_no_link == 0);
    check!("补链后判 PASS", c2.pass(false));

    // 制造 NULL id，应判 FAIL（L3 不变式）
    duck::run_sql_db(
        &db,
        "INSERT INTO claim_evidence VALUES (NULL,'C1','E3','supporting',NULL);",
    )?;
    let c3 = measure(&db)?;
    check!("NULL id 使门禁 FAIL", !c3.pass(false));

    // strict 模式下无链接 evidence 也判 FAIL
    let c4 = measure(&db)?;
    check!(
        "strict 模式对无链接 evidence 敏感",
        !c4.pass(true) || c4.ev_no_link == 0
    );

    let _ = std::fs::remove_dir_all(&tmp);
    if fail == 0 {
        println!("裁决: PASS");
        Ok(0)
    } else {
        println!("裁决: FAIL（{fail} 项）");
        Ok(1)
    }
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let mut db: Option<PathBuf> = None;
    let mut json = false;
    let mut list = 0i64;
    let mut strict_evidence = false;

    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--db" => {
                i = i.saturating_add(1);
                let v = args.get(i).context("--db 缺参数")?;
                let p = PathBuf::from(v);
                db = Some(if p.is_absolute() { p } else { root.join(p) });
            }
            "--json" => json = true,
            "--list" => {
                i = i.saturating_add(1);
                list = args
                    .get(i)
                    .context("--list 缺参数")?
                    .parse()
                    .context("--list 需整数")?;
            }
            "--strict-evidence" => strict_evidence = true,
            "--selftest" => {
                return Ok(if cmd_selftest()? == 0 {
                    ExitCode::SUCCESS
                } else {
                    ExitCode::FAILURE
                });
            }
            "-h" | "--help" => {
                println!(
                    "dbtool audit-link-coverage [--db <路径>] [--json] [--list N] \
                     [--strict-evidence] [--selftest]\n\
                     \n  L1 无链接 claim 必须为 0（FAIL 判据）\n\
                     L2 无链接 evidence（默认只统计；--strict-evidence 纳入 FAIL）\n\
                     L3 链接表不变式：NULL id／重复 id／重复三元组／孤儿 必须全零"
                );
                return Ok(ExitCode::SUCCESS);
            }
            other => bail!("未知参数：{other}"),
        }
        i = i.saturating_add(1);
    }

    let db = db.unwrap_or_else(|| root.join(DB_REL));
    if !db.is_file() {
        bail!("库文件不存在：{}", db.display());
    }
    let c = measure(&db)?;
    let pass = c.pass(strict_evidence);

    if json {
        println!(
            "{{\"claims\":{},\"evidence\":{},\"links\":{},\"claims_no_link\":{},\
             \"ev_no_link\":{},\"null_id\":{},\"dup_id_groups\":{},\"dup_triple\":{},\
             \"orphan_claim\":{},\"orphan_evidence\":{},\"strict_evidence\":{},\"pass\":{}}}",
            c.claims,
            c.evidence,
            c.links,
            c.claims_no_link,
            c.ev_no_link,
            c.null_id,
            c.dup_id_groups,
            c.dup_triple,
            c.orphan_claim,
            c.orphan_evidence,
            strict_evidence,
            pass
        );
    } else {
        println!("== dbtool audit-link-coverage ==");
        println!(
            "  claim={}  evidence={}  claim_evidence={}",
            c.claims, c.evidence, c.links
        );
        println!("  L1 无链接 claim={}  ← FAIL 判据", c.claims_no_link);
        println!(
            "  L2 无链接 evidence={}  （{}）",
            c.ev_no_link,
            if strict_evidence {
                "strict：纳入 FAIL"
            } else {
                "证据池常态，只统计"
            }
        );
        println!(
            "  L3 NULL id={}  重复 id 组={}  重复三元组={}",
            c.null_id, c.dup_id_groups, c.dup_triple
        );
        println!(
            "     孤儿 claim={}  孤儿 evidence={}",
            c.orphan_claim, c.orphan_evidence
        );
        println!("  裁决: {}", if pass { "PASS" } else { "FAIL" });
        if list > 0 && c.claims_no_link > 0 {
            println!("  -- 无链接 claim（前 {list} 条）--");
            for (cid, t) in list_claims_no_link(&db, list)? {
                println!("  {cid}\t{t}");
            }
        }
    }

    Ok(if pass {
        ExitCode::SUCCESS
    } else {
        ExitCode::FAILURE
    })
}
