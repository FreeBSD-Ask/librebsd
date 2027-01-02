//! `provenance_history` 审计表完整性门禁（原 `audit_provenance_dupes.py`，2026-12-02 Rust 化）。
//!
//! 判据（只读；对象 `historical_claims.provenance_history`）：
//!   D1 FAIL  真重复：同 `source_id/event_type/at/detail` 多行（唯一真缺陷形态）
//!   D2a INFO 裁定日前空 id（存量债务，显式登记、不回填）
//!   D2b FAIL 裁定日起空 id（违反统一约定）
//!   D3 WARN  `source_id` 空值（无法回溯）
//!   D4 INFO  三元组重复但 detail 分歧（同批不同 claim 的正当形态）
//!   D5 WARN/FAIL id 序列冲突（裁定前 WARN／裁定日起 FAIL）
//!
//! 口径要点：`"at"` 混杂 `YYYY-MM-DD HH:MM:SS` 与 ISO `T` 形态，字符串比较会因分隔符
//! 码位错序，故日期比较一律 `SUBSTR("at",1,10)`；裁定日默认 2026-10-17。
//! 退出码：0 干净／1 任一 FAIL／2 依赖或表缺失。
#![expect(clippy::print_stdout, reason = "CLI 工具正常输出")]

use anyhow::Result;
use serde_json::Value;
use std::path::{Path, PathBuf};

use crate::duck::query_json;

const TABLE: &str = "provenance_history";
const COLS: [&str; 6] = ["id", "source_id", "seq", "event_type", "detail", "at"];
const DEFAULT_CUTOFF: &str = "2026-10-17";
const AT: &str = "\"at\"";
const DAY: &str = "SUBSTR(\"at\", 1, 10)";

fn q1(db: &Path, sql: &str) -> Result<i64> {
    let v = query_json(db, sql)?;
    let row = v
        .as_array()
        .and_then(|a| a.first())
        .cloned()
        .unwrap_or(Value::Null);
    let val = match &row {
        Value::Object(map) => map.values().next().cloned(),
        other => Some(other.clone()),
    };
    Ok(match val {
        Some(Value::Number(n)) => n.as_i64().unwrap_or(0),
        Some(Value::String(s)) => s.parse().unwrap_or(0),
        _ => 0,
    })
}

/// 一行结果：按列名取值（duckdb -json `输出对象；serde_json` 的 Map 按字母序存键，
/// 不能用位置索引，否则列序错乱）。
struct Row {
    map: std::collections::BTreeMap<String, Value>,
}

impl Row {
    fn s(&self, key: &str) -> String {
        match self.map.get(key) {
            Some(Value::String(s)) => s.clone(),
            Some(Value::Null) | None => String::new(),
            Some(other) => other.to_string(),
        }
    }
    fn i(&self, key: &str) -> i64 {
        match self.map.get(key) {
            Some(Value::Number(n)) => n.as_i64().unwrap_or(0),
            Some(Value::Null) | None => 0,
            Some(Value::String(s)) => s.parse().unwrap_or(0),
            _ => 0,
        }
    }
}

fn q_rows(db: &Path, sql: &str) -> Result<Vec<Row>> {
    let v = query_json(db, sql)?;
    let mut out = Vec::new();
    for row in v.as_array().cloned().unwrap_or_default() {
        if let Value::Object(map) = row {
            out.push(Row {
                map: map.into_iter().collect(),
            });
        }
    }
    Ok(out)
}

fn schema_missing(db: &Path) -> Result<Vec<String>> {
    let rows = q_rows(
        db,
        &format!("SELECT column_name FROM information_schema.columns WHERE table_name = '{TABLE}'"),
    )?;
    let have: Vec<String> = rows.iter().map(|r| r.s("column_name")).collect();
    Ok(COLS
        .iter()
        .filter(|c| !have.iter().any(|h| h == *c))
        .map(ToString::to_string)
        .collect())
}

#[derive(Default)]
struct Metrics {
    total: i64,
    d1_groups: i64,
    d1_rows: i64,
    d1_max: i64,
    t3: i64,
    dv: i64,
    legacy: i64,
    post: i64,
    null_source: i64,
    d5_groups: i64,
    d5_rows: i64,
    d5_post: i64,
}

fn metrics(db: &Path, cutoff: &str) -> Result<Metrics> {
    let mut m = Metrics {
        total: q1(db, &format!("SELECT COUNT(*) FROM {TABLE}"))?,
        ..Default::default()
    };

    // D1 一条查询取组数／行数／最大组
    let d1 = q_rows(
        db,
        &format!(
            "SELECT COUNT(*) AS g, COALESCE(SUM(c),0) AS r, COALESCE(MAX(c),0) AS mx FROM (SELECT COUNT(*) c FROM {TABLE} GROUP BY source_id, event_type, {AT}, detail HAVING COUNT(*)>1)"
        ),
    )?;
    if let Some(r) = d1.first() {
        m.d1_groups = r.i("g");
        m.d1_rows = r.i("r");
        m.d1_max = r.i("mx");
    }

    let d4 = q_rows(
        db,
        &format!(
            "SELECT (SELECT COUNT(*) FROM (SELECT COUNT(*) c FROM {TABLE} GROUP BY source_id, event_type, {AT} HAVING COUNT(*)>1)) AS t3, (SELECT COUNT(*) FROM (SELECT COUNT(*) c FROM {TABLE} GROUP BY source_id, event_type, {AT} HAVING COUNT(*)>1 AND COUNT(DISTINCT detail)>1)) AS dv"
        ),
    )?;
    if let Some(r) = d4.first() {
        m.t3 = r.i("t3");
        m.dv = r.i("dv");
    }

    let nulls = q_rows(
        db,
        &format!(
            "SELECT event_type, SUM(CASE WHEN id IS NULL THEN 1 ELSE 0 END) AS nid, COUNT(*) AS tot, MAX({DAY}) AS mx_at, SUM(CASE WHEN id IS NULL AND {DAY} >= '{cutoff}' THEN 1 ELSE 0 END) AS npost FROM {TABLE} GROUP BY event_type ORDER BY 3 DESC, event_type"
        ),
    )?;
    for r in &nulls {
        let nid = r.i("nid");
        let npost = r.i("npost");
        m.legacy += nid - npost;
        m.post += npost;
    }

    m.null_source = q1(
        db,
        &format!(
            "SELECT COALESCE(SUM(CASE WHEN source_id IS NULL THEN 1 ELSE 0 END),0) FROM {TABLE}"
        ),
    )?;

    let sub = format!(
        "SELECT id, COUNT(*) c, MIN({DAY}) mn, MAX({DAY}) mx FROM {TABLE} WHERE id IS NOT NULL GROUP BY id HAVING COUNT(*)>1"
    );
    let d5 = q_rows(
        db,
        &format!("SELECT COUNT(*) AS g, COALESCE(SUM(c),0) AS r FROM ({sub})"),
    )?;
    if let Some(r) = d5.first() {
        m.d5_groups = r.i("g");
        m.d5_rows = r.i("r");
    }
    let detail = q_rows(
        db,
        &format!(
            "(SELECT id, c, mn, mx, CASE WHEN mx >= '{cutoff}' THEN 1 ELSE 0 END AS post FROM ({sub}) ORDER BY c DESC, id LIMIT 20)"
        ),
    )?;
    m.d5_post = detail.iter().filter(|r| r.i("post") == 1).count() as i64;
    Ok(m)
}

pub fn run(
    root: &Path,
    db_arg: Option<&str>,
    cutoff_arg: Option<&str>,
    selftest: bool,
) -> Result<u8> {
    if selftest {
        return selftest_run();
    }
    let db: PathBuf = match db_arg {
        Some(p) => PathBuf::from(p),
        None => root
            .join("04-现代研究文献")
            .join("historical_claims.duckdb"),
    };
    let cutoff = cutoff_arg.unwrap_or(DEFAULT_CUTOFF);
    if !db.is_file() {
        println!("[exit 2] 库不存在：{}", db.display());
        return Ok(2);
    }
    let miss = schema_missing(&db)?;
    if !miss.is_empty() {
        println!("[exit 2] {TABLE} 缺列：{}", miss.join(", "));
        return Ok(2);
    }
    let m = metrics(&db, cutoff)?;

    println!(
        "对象面：{}（{} 行，只读连接，裁定日 {}）",
        db.display(),
        m.total,
        cutoff
    );
    println!();
    let mut fails: Vec<String> = Vec::new();

    println!(
        "D1 真重复（同 source_id/event_type/at/detail 多行）：{} —— {} 组、{} 行、最大组 {} 行",
        if m.d1_groups == 0 { "PASS" } else { "FAIL" },
        m.d1_groups,
        m.d1_rows,
        m.d1_max
    );
    if m.d1_groups > 0 {
        let rows = q_rows(
            &db,
            &format!(
                "SELECT source_id, event_type, {AT}, detail, COUNT(*) c FROM {TABLE} GROUP BY source_id, event_type, {AT}, detail HAVING COUNT(*)>1 ORDER BY c DESC LIMIT 15"
            ),
        )?;
        println!("   明细：");
        for r in rows {
            let detail: String = r.s("detail").chars().take(60).collect();
            println!(
                "    ('{}', '{}', '{}') x{}  detail={}",
                r.s("source_id"),
                r.s("event_type"),
                r.s("at"),
                r.i("c"),
                detail
            );
        }
        fails.push(format!("D1 命中真重复 {} 组", m.d1_groups));
    }

    println!(
        "D4 三元组重复组 {}，其中 detail 分歧 {} 组、同内容 {} 组（分歧＝同批不同 claim 的正当形态，不计缺陷）",
        m.t3,
        m.dv,
        m.t3 - m.dv
    );

    let pct = if m.total > 0 {
        100.0 * m.legacy as f64 / m.total as f64
    } else {
        0.0
    };
    println!(
        "D2a 裁定前空 id（存量债务，显式登记、不回填）：INFO —— {} / {} 行（{pct:.2}%）",
        m.legacy, m.total
    );
    println!("   按写手（event_type）：");
    let nulls = q_rows(
        &db,
        &format!(
            "SELECT event_type, SUM(CASE WHEN id IS NULL THEN 1 ELSE 0 END) AS nid, COUNT(*) AS tot, MAX({DAY}) AS mx_at, SUM(CASE WHEN id IS NULL AND {DAY} >= '{cutoff}' THEN 1 ELSE 0 END) AS npost FROM {TABLE} GROUP BY event_type ORDER BY 3 DESC, event_type"
        ),
    )?;
    for r in &nulls {
        let (nid, tot, mx_at) = (r.i("nid"), r.i("tot"), r.s("mx_at"));
        if nid == 0 {
            println!("    {:<24} {}/{:<6} 全填", r.s("event_type"), nid, tot);
        } else {
            let mark = if nid == tot {
                "全空".to_string()
            } else {
                format!("部分空 {nid}/{tot}")
            };
            println!(
                "    {:<24} {}/{:<6} {}  最晚写入 {}",
                r.s("event_type"),
                nid,
                tot,
                mark,
                mx_at
            );
        }
    }

    println!(
        "D2b 裁定日起空 id（违反统一约定）：{} —— {} 行",
        if m.post == 0 { "PASS" } else { "FAIL" },
        m.post
    );
    if m.post > 0 {
        println!("   明细：");
        for r in &nulls {
            if r.i("npost") > 0 {
                println!(
                    "    {:<24} {} 行（该写手最晚写入 {}）",
                    r.s("event_type"),
                    r.i("npost"),
                    r.s("mx_at")
                );
            }
        }
        fails.push(format!("D2b 裁定日起空 id {} 行", m.post));
    }

    let pct2 = if m.total > 0 {
        100.0 * m.null_source as f64 / m.total as f64
    } else {
        0.0
    };
    println!(
        "D3 source_id 空值：{} —— {} 行（{pct2:.2}%）无法回溯到源",
        if m.null_source > 0 { "WARN" } else { "PASS" },
        m.null_source
    );
    if m.null_source > 0 {
        for r in q_rows(
            &db,
            &format!(
                "SELECT event_type, COUNT(*) AS count FROM {TABLE} WHERE source_id IS NULL GROUP BY event_type ORDER BY 2 DESC"
            ),
        )? {
            println!("    {:<24} {}", r.s("event_type"), r.i("count"));
        }
    }

    if m.d5_post > 0 {
        println!(
            "D5 id 序列冲突：FAIL —— 共 {} 组 {} 行，其中裁定后 {} 组",
            m.d5_groups, m.d5_rows, m.d5_post
        );
        fails.push(format!("D5 裁定日后 id 冲突 {} 组", m.d5_post));
    } else if m.d5_groups > 0 {
        println!(
            "D5 id 序列冲突：WARN —— {} 组 {} 行（均在裁定日前，存量形态）",
            m.d5_groups, m.d5_rows
        );
    } else {
        println!("D5 id 序列冲突：PASS —— 0 组");
    }
    if m.d5_groups > 0 {
        let sub = format!(
            "SELECT id, COUNT(*) c, MIN({DAY}) mn, MAX({DAY}) mx FROM {TABLE} WHERE id IS NOT NULL GROUP BY id HAVING COUNT(*)>1"
        );
        let detail = q_rows(
            &db,
            &format!(
                "(SELECT id, c, mn, mx, CASE WHEN mx >= '{cutoff}' THEN 1 ELSE 0 END AS post FROM ({sub}) ORDER BY c DESC, id LIMIT 20)"
            ),
        )?;
        for r in detail {
            println!(
                "    id={:<8} x{:<4} {} .. {}{}",
                r.s("id"),
                r.i("c"),
                r.s("mn"),
                r.s("mx"),
                if r.i("post") == 1 {
                    "（裁定后）"
                } else {
                    ""
                }
            );
        }
    }

    println!();
    if !fails.is_empty() {
        for f in &fails {
            println!("  ✗ {f}");
        }
        println!("FAIL：exit 1。D2a／D3／D5（裁定前）为存量形态，仅登记不阻断。");
        return Ok(1);
    }
    println!(
        "PASS：D1 无真重复、D2b 无越界空 id、D5 无越界冲突（exit 0）。D2a／D3／D5（裁定前）为存量形态，仅登记不阻断。"
    );
    Ok(0)
}

/// 判据非空自检：临时库建夹具，按 D1—D5 逐项断言（含反向用例）。
fn selftest_run() -> Result<u8> {
    let dir = std::env::temp_dir().join(format!(
        "pv_selftest_{}_{}",
        std::process::id(),
        std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map_or(0, |d| d.as_nanos())
    ));
    std::fs::create_dir_all(&dir)?;
    let db = dir.join("t.duckdb");
    let sql = format!(
        "CREATE TABLE {TABLE} (id BIGINT, source_id VARCHAR, seq BIGINT, event_type VARCHAR, detail VARCHAR, \"at\" VARCHAR);\n\
         INSERT INTO {TABLE} VALUES\n\
         (1,'SRC-x.messages.1',1,'batch_a','claim.CL-1.claim_text: 甲','2026-09-20 10:00:00'),\n\
         (2,'SRC-x.messages.1',1,'batch_a','claim.CL-1.claim_text: 甲','2026-09-20 10:00:00'),\n\
         (3,'SRC-y.messages.2',1,'batch_b','claim.CL-9.claim_text: 乙','2026-09-20 11:00:00'),\n\
         (4,'SRC-y.messages.2',1,'batch_b','claim.CL-10.claim_text: 丙','2026-09-20 11:00:00'),\n\
         (NULL,'SRC-z.messages.3',1,'claim_backfill','claim.CL-20.claim_text: 丁','2026-09-24 01:28:11'),\n\
         (NULL,NULL,1,'batch_c','claim.CL-21.claim_text: 戊','2026-09-24 02:00:00'),\n\
         (NULL,'SRC-w.messages.4',1,'f4_new','claim.CL-22.claim_text: 己','2026-10-20T09:00:00+08'),\n\
         (7,'SRC-m.messages.5',1,'batch_m','claim.CL-30.claim_text: 庚','2026-09-25 08:00:00'),\n\
         (7,'SRC-n.messages.6',1,'batch_m','claim.CL-31.claim_text: 辛','2026-09-25 09:00:00'),\n\
         (8,'SRC-ok.messages.7',1,'batch_ok','claim.CL-50.claim_text: 壬','2026-10-20T10:00:00+08');"
    );
    crate::duck::run_sql_db(&db, &sql)?;
    let m = metrics(&db, DEFAULT_CUTOFF)?;
    let mut fails: Vec<String> = Vec::new();
    if !schema_missing(&db)?.is_empty() {
        fails.push("夹具缺列".into());
    }
    if !(m.d1_groups == 1 && m.d1_rows == 2 && m.d1_max == 2) {
        fails.push(format!(
            "D1 应报 1 组 2 行，实得 {} 组 {} 行（最大组 {}）",
            m.d1_groups, m.d1_rows, m.d1_max
        ));
    }
    if !(m.t3 == 2 && m.dv == 1) {
        fails.push(format!(
            "D4 夹具应 2 组三元组重复、其中 1 组 detail 分歧，实得 {}/{}",
            m.t3, m.dv
        ));
    }
    if m.legacy != 2 {
        fails.push(format!("D2a 应报 2 行裁定前存量空 id，实得 {}", m.legacy));
    }
    if m.post != 1 {
        fails.push(format!(
            "D2b 应报 1 行裁定后空 id（应 FAIL），实得 {}",
            m.post
        ));
    }
    if m.null_source != 1 {
        fails.push(format!("D3 应报 1 行 source_id 空，实得 {}", m.null_source));
    }
    if !(m.d5_groups == 1 && m.d5_rows == 2) {
        fails.push(format!(
            "D5 应报 1 组冲突共 2 行，实得 {} 组 {} 行",
            m.d5_groups, m.d5_rows
        ));
    }
    if m.d5_post != 0 {
        fails.push(format!("D5 裁定后冲突应为 0，实得 {}", m.d5_post));
    }
    let _ = std::fs::remove_dir_all(&dir);
    if !fails.is_empty() {
        for f in &fails {
            println!("  ✗ {f}");
        }
        println!("自检 FAIL：{} 项不通过", fails.len());
        return Ok(1);
    }
    println!("自检 PASS：D1 真重复 1/1、D2a 存量 2 行、D2b 裁定后 1 行（应 FAIL）、D3 1 行");
    println!("           D4 正当三元组未误报、D5 冲突 1 组且单行 id 未误报");
    Ok(0)
}
