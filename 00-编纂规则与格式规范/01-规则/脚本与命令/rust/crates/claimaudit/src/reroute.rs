//! T301 二级处置（ykla 2026-12-21 批准）：REJECTED 候选的跨卷可归性复算与 REROUTE 台账。
//!
//! 背景：v0 把 match_score=0.30 的兜底桶全数归入 V-071（`historical_claims_audit.duckdb`
//! 的 `slot_assignment` 中 V-071 是唯一非 0.9 归卷）。`judge` 按本组卷主题复判后，大量候选实为
//! 他卷题材（T=2、本组无子节可容纳）。若按 FR-004 直接 REJECTED→quarantine→硬删会销毁跨卷
//! 证据，故本器对全部 75 卷复算强特征词（**词边界匹配**，修正 `"2bsd" ⊂ "4.2bsd"` 一类
//! 子串伪命中）与子节标题术语：可归他卷者判 `REROUTE_VOLUME`（`slot_assignment` 改判
//! UNDECIDED，交合并者重分配）；仅确无任何卷可容纳者保留 REJECTED 并按 FR-004 入
//! quarantine 候选（硬删留 008-99 与 ykla 批准）。处置先例见 008-5 R3b0085。
//!
//! 只读源：claim 库／候选快照／主审计库（子节索引）；写本组输出库与 reroute 台账。
//! 写库门禁由调用方先跑 `dbtool audit guard-path --db <组库>`；本器只做计算与受控写。

use anyhow::{Context, Result};
use serde_json::Value;
use std::collections::BTreeMap;
use std::path::Path;

use crate::duck;
use crate::judge::{self, SubsecIndex};

/// reroute 运行参数（表名后缀约定同 `judge`：`w2g{N}` → `{base}_w2g{N}`）。
pub struct RerouteCfg {
    pub root: std::path::PathBuf,
    pub group: u32,
    pub wave2: bool,
    /// 本组输出库；缺省 `04-现代研究文献/historical_claims_audit_w2g{N}.duckdb`
    pub out_db: std::path::PathBuf,
    /// 目标库（读 target_set 子节索引）；缺省 `04-现代研究文献/historical_claims_audit.duckdb`
    pub audit_db: std::path::PathBuf,
    /// claim 库；缺省 `04-现代研究文献/historical_claims.duckdb`
    pub claim_db: std::path::PathBuf,
    /// 显式候选快照路径；缺省自动探测 `script/_claimaudit_snapshots/<suffix>.duckdb`
    pub snapshot: Option<std::path::PathBuf>,
    pub no_snapshot: bool,
    /// 组表后缀（缺省同 group）
    pub table_suffix: String,
    /// reroute 台账 TSV 输出路径（--apply 时写盘）
    pub ledger: Option<std::path::PathBuf>,
    /// 将 NO_MATCH（确无可容纳者）写入 quarantine 表（FR-004）
    pub quarantine: bool,
    /// 二轮：一并处置 NC/NE 中 T=4 仅由跨卷共用泛词支撑者（V71 兜底泄漏）
    pub include_shared_nc: bool,
    pub apply: bool,
}

/// 复算结果（逐条）。
struct Row {
    claim_id: String,
    orig_target_uid: String,
    orig_batch: String,
    origin: &'static str, // REJECTED | NC_NE
    class: &'static str,  // REROUTE | WEAK | NO_MATCH
    target_vol: u32,
    best_w: f64,
    subsec_uid: Option<String>,
    source_db: Option<String>,
}

/// 词边界强特征词匹配：ASCII 词按 token 精确／多词序列命中（消除子串伪命中）；
/// CJK 词按子串。`text_l` 须已小写。
fn best_kw_bounded(text_l: &str, vol: u32) -> f64 {
    let tokens = tokenize(text_l);
    let mut best = 0.0f64;
    for (v, kw, w) in judge::VOL_KW {
        if *v != vol || *w <= best {
            continue;
        }
        let hit = if kw.chars().any(|c| (c as u32) >= 0x80) {
            text_l.contains(kw) // CJK：无 token 化伪命中
        } else {
            kw_sequence_hit(&tokens, kw)
        };
        if hit {
            best = *w;
        }
    }
    best
}

/// ASCII 分词：字母数字与 `. + - _` 视为词内字符（承 `extract_terms` 口径）。
fn tokenize(text_l: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut cur = String::new();
    for ch in text_l.chars() {
        if ch.is_ascii_alphanumeric() || ch == '.' || ch == '+' || ch == '-' || ch == '_' {
            cur.push(ch);
        } else {
            if !cur.is_empty() {
                out.push(std::mem::take(&mut cur));
            }
        }
    }
    if !cur.is_empty() {
        out.push(cur);
    }
    out
}

/// 多词（空格分隔）序列命中：全序列为 token 的连续子序列。
fn kw_sequence_hit(tokens: &[String], kw: &str) -> bool {
    let want: Vec<&str> = kw.split_whitespace().collect();
    if want.is_empty() {
        return false;
    }
    if want.len() == 1 {
        return tokens.iter().any(|t| t == want[0]);
    }
    tokens
        .windows(want.len())
        .any(|w| w.iter().zip(want.iter()).all(|(a, b)| a.as_str() == *b))
}

/// 全局判别性术语索引：term -> 出现的卷集合（跨 75 卷全局口径，非单卷内唯一）。
/// 判别性（只出现在 1 卷子节标题）的术语才作为 reroute 的主信号，避免“任一卷内唯一”
/// 造成的过宽判定（实测初版 94% 全判 REROUTE，2026-12-21 收紧）。
fn global_term_vols(idx: &SubsecIndex) -> BTreeMap<String, std::collections::BTreeSet<u32>> {
    let mut map: BTreeMap<String, std::collections::BTreeSet<u32>> = BTreeMap::new();
    for (vol, terms) in idx {
        for t in terms.keys() {
            map.entry(t.clone()).or_default().insert(*vol);
        }
    }
    map
}

/// 判别性子节命中：(vol, score, 最优子节 uid)。score 按 ASCII 词 2／CJK 二元组 1 计。
fn discriminative_hit(
    text: &str,
    idx: &SubsecIndex,
    term_vols: &BTreeMap<String, std::collections::BTreeSet<u32>>,
) -> Option<(u32, i32, Option<String>)> {
    let terms = judge::extract_terms(text);
    let mut per_vol: BTreeMap<u32, i32> = BTreeMap::new();
    let mut best_uid: BTreeMap<u32, Option<String>> = BTreeMap::new();
    for t in &terms {
        let Some(vols) = term_vols.get(t) else {
            continue;
        };
        if vols.len() != 1 {
            continue; // 非判别性：跨卷共用术语
        }
        let vol = *vols.iter().next()?;
        let w = if t.is_ascii() { 2 } else { 1 };
        *per_vol.entry(vol).or_default() += w;
        if let Some(uid_map) = idx.get(&vol).and_then(|m| m.get(t)) {
            if uid_map.len() == 1 {
                best_uid.insert(vol, uid_map.iter().next().cloned());
            }
        }
    }
    let (vol, score) = per_vol.iter().max_by_key(|(_, s)| **s)?;
    Some((*vol, *score, best_uid.get(vol).cloned().flatten()))
}

/// 卷→组（wave2）映射：读 `卷域划分-wave2-20组.tsv`。
fn vol_to_group(root: &Path) -> BTreeMap<u32, String> {
    let path = root
        .join("05-卷册大纲")
        .join("映射")
        .join("卷域划分-wave2-20组.tsv");
    let mut map = BTreeMap::new();
    let text = match std::fs::read_to_string(&path) {
        Ok(t) => t,
        Err(_) => return map,
    };
    for line in text.lines().skip(1) {
        let f: Vec<&str> = line.split('\t').collect();
        if f.len() < 2 {
            continue;
        }
        // group_no 形如 `008-18`；vol_no 为纯数字。
        let g = f[0].trim().strip_prefix("008-");
        if let (Some(g), Ok(vol)) = (g, f[1].trim().parse::<u32>()) {
            map.insert(vol, format!("008-{g}"));
        }
    }
    map
}

/// 候选集与文本：优先快照，回退 claim 库。`origin_verdict` 携带原始判据供台账标注。
/// 首轮只取 REJECTED/OUT_OF_SCOPE；`include_shared_nc` 时并入 NC/NE（二轮共用泛词泄漏）。
fn load_rejected(
    cfg: &RerouteCfg,
) -> Result<Vec<(String, String, String, String, String, String)>> {
    // (claim_id, target_uid, batch, judged_at, claim_text, origin_verdict)
    let slot_table = judge::tbl("slot_assignment", &cfg.table_suffix);
    let verdict_filter = if cfg.include_shared_nc {
        "(verdict='REJECTED' AND reason_code='OUT_OF_SCOPE') \
         OR verdict IN ('NEEDS_COMPLETION','NEEDS_EVIDENCE')"
    } else {
        "verdict='REJECTED' AND reason_code='OUT_OF_SCOPE'"
    };
    let mut sql = format!(
        "ATTACH {claim} AS hc (READ_ONLY);\nATTACH {out} AS gd (READ_ONLY);\n\
         CREATE TEMP TABLE rej AS\n\
         SELECT claim_id, target_uid, batch, judged_at, verdict AS origin FROM gd.{slot_table}\n\
         WHERE {vf};\n",
        claim = duck::quote_literal(&cfg.claim_db.to_string_lossy()),
        out = duck::quote_literal(&cfg.out_db.to_string_lossy()),
        slot_table = slot_table,
        vf = verdict_filter,
    );
    let snap = cfg.snapshot.clone().or_else(|| {
        if cfg.no_snapshot {
            None
        } else {
            let p = judge::default_snapshot_path(&cfg.root, &cfg.table_suffix);
            if p.is_file() { Some(p) } else { None }
        }
    });
    match &snap {
        Some(p) => {
            sql.push_str(&format!(
                "ATTACH {snap} AS sn (READ_ONLY);\n\
                 CREATE TEMP TABLE txt AS\n\
                 SELECT r.claim_id, r.target_uid, r.batch, r.judged_at, r.origin, coalesce(c.claim_text,'') AS claim_text\n\
                 FROM rej r LEFT JOIN sn.candidates c USING(claim_id) WHERE c.claim_id IS NOT NULL;\n\
                 DETACH sn;\n",
                snap = duck::quote_literal(&p.to_string_lossy())
            ));
        }
        None => {
            sql.push_str(
                "CREATE TEMP TABLE txt AS\n\
                 SELECT r.claim_id, r.target_uid, r.batch, r.judged_at, r.origin, coalesce(c.claim_text,'') AS claim_text\n\
                 FROM rej r LEFT JOIN hc.claim c USING(claim_id) WHERE c.claim_id IS NOT NULL;\n",
            );
        }
    };
    sql.push_str(
        "SELECT claim_id, target_uid, batch, judged_at, claim_text, origin FROM txt ORDER BY claim_id;\n\
         DETACH gd;\n",
    );
    let rows = duck::query_rows_memory_script(&sql)?;
    let mut out = Vec::with_capacity(rows.len());
    for r in &rows {
        let g = |k: &str| r.get(k).and_then(Value::as_str).unwrap_or("").to_string();
        out.push((
            g("claim_id"),
            g("target_uid"),
            g("batch"),
            g("judged_at"),
            g("claim_text"),
            g("origin"),
        ));
    }
    Ok(out)
}

/// 代表性 source_db（每 claim 取最小），供台账标注归属来源库。
fn load_source_db(cfg: &RerouteCfg) -> Result<BTreeMap<String, String>> {
    let slot_table = judge::tbl("slot_assignment", &cfg.table_suffix);
    let extra = if cfg.include_shared_nc {
        " OR verdict IN ('NEEDS_COMPLETION','NEEDS_EVIDENCE')"
    } else {
        ""
    };
    let sql = format!(
        "ATTACH {claim} AS hc (READ_ONLY);\nATTACH {out} AS gd (READ_ONLY);\n\
         CREATE TEMP TABLE rej AS\n\
         SELECT claim_id FROM gd.{slot_table}\n\
         WHERE verdict='REJECTED' AND reason_code='OUT_OF_SCOPE'{extra};\n\
         CREATE TEMP TABLE sd AS\n\
         SELECT c.claim_id, min(coalesce(rs.source_db,'')) AS source_db\n\
         FROM rej c\n\
         JOIN hc.claim_evidence ce ON ce.claim_id=c.claim_id\n\
         JOIN hc.evidence e ON e.evidence_id=ce.evidence_id\n\
         LEFT JOIN hc.raw_source rs ON rs.source_id=e.source_id\n\
         GROUP BY c.claim_id;\n\
         SELECT claim_id, source_db FROM sd ORDER BY claim_id;\n\
         DETACH gd;\n",
        claim = duck::quote_literal(&cfg.claim_db.to_string_lossy()),
        out = duck::quote_literal(&cfg.out_db.to_string_lossy()),
        slot_table = slot_table,
    );
    let rows = duck::query_rows_memory_script(&sql)?;
    let mut map = BTreeMap::new();
    for r in &rows {
        if let (Some(id), Some(db)) = (
            r.get("claim_id").and_then(Value::as_str),
            r.get("source_db").and_then(Value::as_str),
        ) {
            map.insert(id.to_string(), db.to_string());
        }
    }
    Ok(map)
}

pub fn run(cfg: &RerouteCfg) -> Result<()> {
    let vols_all = all_vols(&cfg.audit_db)?;
    eprintln!(
        "[reroute] group={} 卷域={:?} mode={}",
        cfg.group,
        judge::load_group_vols(&cfg.root, cfg.group, cfg.wave2)
            .map(|(v, _)| v)
            .unwrap_or_default(),
        if cfg.apply { "apply" } else { "dry-run" }
    );
    eprintln!("[reroute] 目标集子节索引覆盖 {} 卷", vols_all.len());

    let subsecs = judge::load_subsecs(&cfg.audit_db, &vols_all)?;
    let idx = judge::build_subsec_index(&subsecs);
    let term_vols = global_term_vols(&idx);
    let v2g = vol_to_group(&cfg.root);

    let rows = load_rejected(cfg)?;
    eprintln!(
        "[reroute] 候选 {len} 条（REJECTED 桶；include_shared_nc={on}）",
        len = rows.len(),
        on = cfg.include_shared_nc
    );
    let src = load_source_db(cfg)?;

    let mut out: Vec<Row> = Vec::with_capacity(rows.len());
    let mut dist: BTreeMap<&str, u64> = BTreeMap::new();
    let mut reroute_tgt: BTreeMap<u32, u64> = BTreeMap::new();
    let mut ncne_kept = 0u64;
    let mut ncne_proc = 0u64;
    for (claim_id, tgt_uid, batch, _judged_at, text, origin) in &rows {
        let text_l = text.to_lowercase();
        let tgt_vol = tgt_uid
            .strip_prefix("V-")
            .and_then(|s| s.parse::<u32>().ok())
            .unwrap_or(0);
        // 1) 全卷词边界最强特征词（专名 ≥0.80 为强信号）
        let mut best_w = 0.0f64;
        let mut best_vol = 0u32;
        for &v in &vols_all {
            let w = best_kw_bounded(&text_l, v);
            if w > best_w {
                best_w = w;
                best_vol = v;
            }
        }
        // 2) 全局判别性术语命中的子节（只出现在单一卷子节标题的术语）
        let disc = discriminative_hit(text, &idx, &term_vols);
        // 二轮：NC/NE 仅处置本卷无强词（≥0.80）且无判别性子节术语者（共用泛词泄漏）
        if origin != "REJECTED" {
            let own_kw = best_kw_bounded(&text_l, tgt_vol);
            let own_disc = matches!(&disc, Some((v, s, _)) if *v == tgt_vol && *s >= 2);
            if own_kw >= 0.80 || own_disc {
                ncne_kept += 1;
                continue; // 本卷支撑成立，保持原 NC/NE
            }
            ncne_proc += 1;
        }
        let (class, target_vol, subsec_uid) = if best_w >= 0.80 {
            ("REROUTE", best_vol, None)
        } else if let Some((dvol, dscore, uid)) = &disc {
            if *dscore >= 2 {
                ("REROUTE", *dvol, uid.clone())
            } else if best_w >= 0.45 {
                ("WEAK", *dvol, uid.clone())
            } else {
                ("WEAK", *dvol, uid.clone())
            }
        } else if best_w >= 0.45 {
            ("WEAK", best_vol, None)
        } else {
            ("NO_MATCH", 0, None)
        };
        *dist.entry(class).or_default() += 1;
        if class == "REROUTE" {
            *reroute_tgt.entry(target_vol).or_default() += 1;
        }
        let origin_flag = if origin == "REJECTED" {
            "REJECTED"
        } else {
            "NC_NE"
        };
        out.push(Row {
            claim_id: claim_id.clone(),
            orig_target_uid: tgt_uid.clone(),
            orig_batch: batch.clone(),
            origin: origin_flag,
            class,
            target_vol,
            best_w,
            subsec_uid,
            source_db: src.get(claim_id).cloned(),
        });
    }
    eprintln!(
        "[reroute] NC/NE 本卷支撑成立保持原判：{ncne_kept}；NC/NE 进入 reroute 复算：{ncne_proc}"
    );
    for (c, n) in &dist {
        eprintln!("[reroute] {c}: {n}");
    }
    for (v, n) in reroute_tgt.iter().take(15) {
        let grp = v2g.get(v).map(String::as_str).unwrap_or("—");
        eprintln!("[reroute] REROUTE -> V-{v:03}（{grp}）：{n}");
    }

    write_ledger(cfg, &out, &v2g)?;
    if !cfg.apply {
        eprintln!(
            "[reroute] dry-run；台账已写；加 --apply 写 slot 改判与 quarantine（--quarantine）"
        );
        return Ok(());
    }

    // 1) REROUTE／WEAK 改判 UNDECIDED／REROUTE_VOLUME（交合并者重分配，不归档）
    let reassign: Vec<&str> = out
        .iter()
        .filter(|r| r.class == "REROUTE" || r.class == "WEAK")
        .map(|r| r.claim_id.as_str())
        .collect();
    if !reassign.is_empty() {
        let slot_table = judge::tbl("slot_assignment", &cfg.table_suffix);
        let now = chrono::Local::now().format("%Y-%m-%d %H:%M:%S").to_string();
        let ids: Vec<String> = reassign.iter().map(|c| duck::quote_literal(c)).collect();
        // 分块 IN（避免超长语句）
        for chunk in ids.chunks(500) {
            let sql = format!(
                "UPDATE {slot_table} SET verdict='UNDECIDED', reason_code='REROUTE_VOLUME', \
                 adjudicator={adj}, judged_at={now} WHERE claim_id IN ({list});",
                slot_table = slot_table,
                adj = duck::quote_literal(&format!("reroute-w2g{}-20261222", cfg.group)),
                now = duck::quote_literal(&now),
                list = chunk.join(","),
            );
            duck::run_sql_db(&cfg.out_db, &sql)?;
        }
        eprintln!(
            "[reroute] 改判 UNDECIDED/REROUTE_VOLUME {} 条 -> {}",
            reassign.len(),
            cfg.out_db.display()
        );
    }

    // 1b) 二轮 NC/NE 且 NO_MATCH：本卷支撑不成立且全库无可容纳者 → 与 REJECTED 桶同口径改判
    let ncne_reject: Vec<&str> = out
        .iter()
        .filter(|r| r.origin == "NC_NE" && r.class == "NO_MATCH")
        .map(|r| r.claim_id.as_str())
        .collect();
    if !ncne_reject.is_empty() {
        let slot_table = judge::tbl("slot_assignment", &cfg.table_suffix);
        let now = chrono::Local::now().format("%Y-%m-%d %H:%M:%S").to_string();
        let ids: Vec<String> = ncne_reject
            .iter()
            .map(|c| duck::quote_literal(c))
            .collect();
        for chunk in ids.chunks(500) {
            let sql = format!(
                "UPDATE {slot_table} SET verdict='REJECTED', reason_code='OUT_OF_SCOPE', \
                 adjudicator={adj}, judged_at={now} WHERE claim_id IN ({list});",
                slot_table = slot_table,
                adj = duck::quote_literal(&format!("reroute-w2g{}-20261222", cfg.group)),
                now = duck::quote_literal(&now),
                list = chunk.join(","),
            );
            duck::run_sql_db(&cfg.out_db, &sql)?;
        }
        eprintln!(
            "[reroute] NC/NE 改判 REJECTED/OUT_OF_SCOPE {} 条 -> {}",
            ncne_reject.len(),
            cfg.out_db.display()
        );
    }

    // 2) NO_MATCH 入 quarantine（FR-004；硬删留 008-99 与 ykla 批准）
    if cfg.quarantine {
        let no_match: Vec<&Row> = out.iter().filter(|r| r.class == "NO_MATCH").collect();
        if !no_match.is_empty() {
            let now = chrono::Local::now().format("%Y-%m-%d %H:%M:%S").to_string();
            let values: Vec<String> = no_match
                .iter()
                .map(|r| {
                    let snap = serde_json::json!({
                        "claim_id": r.claim_id,
                        "orig_target_uid": r.orig_target_uid,
                        "orig_batch": r.orig_batch,
                        "class": "NO_MATCH",
                        "best_w": r.best_w,
                    })
                    .to_string();
                    format!(
                        "({cid},{snap},{rs},{rc},{batch},{bref},{at})",
                        cid = duck::quote_literal(&r.claim_id),
                        snap = duck::quote_literal(&snap),
                        rs = duck::quote_literal("v0 兜底归卷后全 75 卷无关键词与子节可容纳"),
                        rc = duck::quote_literal("OUT_OF_SCOPE"),
                        batch = duck::quote_literal(&format!("reroute-w2g{}-20261222", cfg.group)),
                        bref = duck::quote_literal(&format!("reroute/{}", cfg.out_db.display())),
                        at = duck::quote_literal(&now),
                    )
                })
                .collect();
            let qt = judge::tbl("quarantine_claim_008", &cfg.table_suffix);
            for chunk in values.chunks(500) {
                let sql = format!(
                    "INSERT OR IGNORE INTO {qt} \
                     (claim_id,row_snapshot,reason,reason_code,batch,backup_ref,quarantined_at) \
                     VALUES {v};",
                    qt = qt,
                    v = chunk.join(","),
                );
                duck::run_sql_db(&cfg.out_db, &sql)?;
            }
            eprintln!(
                "[reroute] quarantine 候选 {n} 条（NO_MATCH，硬删待 008-99＋ykla 批准）",
                n = no_match.len()
            );
        }
    }

    Ok(())
}

/// reroute 台账（dry-run 亦写：为报告件，不触库）。
fn write_ledger(cfg: &RerouteCfg, out: &[Row], v2g: &BTreeMap<u32, String>) -> Result<()> {
    let Some(ledger) = &cfg.ledger else {
        return Ok(());
    };
    if let Some(parent) = ledger.parent() {
        std::fs::create_dir_all(parent)
            .with_context(|| format!("建台账目录失败：{}", parent.display()))?;
    }
    let mut csv = String::from(
        "claim_id\torig_target_uid\torig_batch\torigin\tclass\ttarget_vol\tsuggested_group\tbest_w\tsubsec_uid\tsource_db\n",
    );
    for r in out {
        csv.push_str(&format!(
            "{cid}\t{tgt}\t{batch}\t{origin}\t{class}\t{tv}\t{grp}\t{w:.2}\t{sub}\t{sdb}\n",
            cid = r.claim_id,
            tgt = r.orig_target_uid,
            batch = r.orig_batch,
            origin = r.origin,
            class = r.class,
            tv = if r.target_vol == 0 {
                "-".into()
            } else {
                format!("V-{:03}", r.target_vol)
            },
            grp = if r.target_vol == 0 {
                "—".into()
            } else {
                v2g.get(&r.target_vol)
                    .cloned()
                    .unwrap_or_else(|| "—".into())
            },
            w = r.best_w,
            sub = r.subsec_uid.clone().unwrap_or_else(|| "-".into()),
            sdb = r.source_db.clone().unwrap_or_else(|| "-".into()),
        ));
    }
    std::fs::write(ledger, csv).with_context(|| format!("写 {} 失败", ledger.display()))?;
    eprintln!("[reroute] 台账 -> {}（{} 行）", ledger.display(), out.len());
    Ok(())
}

/// 目标集覆盖的全部卷号（用于跨卷复算）。
fn all_vols(audit_db: &Path) -> Result<Vec<u32>> {
    let sql = "SELECT DISTINCT CAST(split_part(path,'/',2) AS INTEGER) AS v FROM target_set \
               WHERE level IN ('vol','ch','sec','subsec') AND status='active' ORDER BY v;";
    let rows = duck::query_rows(audit_db, sql)?;
    let mut vols = Vec::new();
    for r in &rows {
        if let Some(v) = r.get("v").and_then(Value::as_i64) {
            vols.push(v as u32);
        }
    }
    Ok(vols)
}
