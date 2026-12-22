//! claimaudit — 008 证据基座：目标集抽取、落位判定、哈希对账、双库互指、
//! 旧→新归一、六维评分与报表。全部子命令缺省 dry-run，`--apply` 显式写盘；
//! 写库仍经 `dbtool` 门禁与水位锁（本 crate 只做计算）。
//!
//! 自有代码零 unsafe（workspace `unsafe_code = "forbid"`）。

use anyhow::{Context, Result, bail};
use clap::{Parser, Subcommand};
use std::path::{Path, PathBuf};
use std::process::ExitCode;

mod duck;
mod judge;
mod reconcile;
mod reroute;

#[derive(Parser)]
#[command(
    name = "claimaudit",
    version,
    about = "008 证据基座：目标集抽取、落位判定、对账、互指、归一、评分与报表（dry-run 默认）"
)]
struct Cli {
    /// 仓库根；缺省由当前目录向上查找 AGENTS.md
    #[arg(long, global = true)]
    root: Option<PathBuf>,
    /// 显式写盘；缺省为 dry-run
    #[arg(long, global = true)]
    apply: bool,
    #[command(subcommand)]
    cmd: Commands,
}

#[derive(Subcommand)]
enum Commands {
    /// 抽目标集（T102）：解析大纲四级，产出 target_set 行
    Targets {
        /// 输出 CSV 路径（--apply 时写盘）
        #[arg(long = "out")]
        out: Option<PathBuf>,
    },
    /// 落位判定（T301：六维五态精判）→ 写本组输出库 slot_assignment_{gN|w2gN}
    Judge {
        /// 卷域组号（缺省旧 domain_group 2—11；--wave2 时为 Wave 2 的 1—20）
        #[arg(long, default_value_t = 2)]
        group: u32,
        /// Wave 2 模式：按 `卷域划分-wave2-20组.tsv` 的 `group_no=008-{N}` 取卷，缺省输出库/表后缀用 w2g
        #[arg(long = "wave2")]
        wave2: bool,
        /// 批次标签
        #[arg(long)]
        batch: Option<String>,
        /// 单批上限（建议 ≤2000）
        #[arg(long, default_value_t = 2000)]
        limit: usize,
        /// 本组输出库；缺省 04-现代研究文献/historical_claims_audit_g{N}.duckdb
        #[arg(long = "out-db")]
        out_db: Option<PathBuf>,
        /// 目标库（读 target_set）；缺省独立库
        #[arg(long = "audit-db")]
        audit_db: Option<PathBuf>,
        /// claim 库；缺省 historical_claims.duckdb
        #[arg(long = "claim-db")]
        claim_db: Option<PathBuf>,
        /// 抽样打印条数（逐条六维与五态，供口径复核）
        #[arg(long, default_value_t = 0)]
        sample: usize,
        /// 组表后缀（缺省同 group；任务组号与 domain_group 号不同时显式指定）
        #[arg(long = "table-suffix")]
        table_suffix: Option<String>,
        /// 候选快照库路径；缺省自动探测 script/_claimaudit_snapshots/<表后缀>.duckdb
        #[arg(long)]
        snapshot: Option<PathBuf>,
        /// 禁用候选快照，强制实时归卷 SQL
        #[arg(long = "no-snapshot")]
        no_snapshot: bool,
    },
    /// 构建候选快照（T301 加速）：一次归卷落快照，后续 judge 批次免重复 LIKE 全库扫描
    Snapshot {
        /// 卷域组号（缺省旧 domain_group 2—11；--wave2 时为 Wave 2 的 1—20）
        #[arg(long, default_value_t = 2)]
        group: u32,
        /// Wave 2 模式：按 `卷域划分-wave2-20组.tsv` 的 `group_no=008-{N}` 取卷
        #[arg(long = "wave2")]
        wave2: bool,
        /// 快照输出路径；缺省 script/_claimaudit_snapshots/<表后缀>.duckdb
        #[arg(long = "out")]
        out: Option<PathBuf>,
        /// 目标库（读 slot_assignment 与 target_set）；缺省独立库
        #[arg(long = "audit-db")]
        audit_db: Option<PathBuf>,
        /// claim 库；缺省 historical_claims.duckdb
        #[arg(long = "claim-db")]
        claim_db: Option<PathBuf>,
        /// 组表后缀（缺省 w2g{N} 或 group）
        #[arg(long = "table-suffix")]
        table_suffix: Option<String>,
    },
    /// REJECTED 跨卷可归性复算（T301 二级处置）：REROUTE 台账 + 改判/入 quarantine
    Reroute {
        /// 卷域组号（缺省旧 2—11；--wave2 时为 Wave 2 的 1—20）
        #[arg(long, default_value_t = 2)]
        group: u32,
        /// Wave 2 模式
        #[arg(long = "wave2")]
        wave2: bool,
        /// 本组输出库；缺省 04-现代研究文献/historical_claims_audit_w2g{N}.duckdb
        #[arg(long = "out-db")]
        out_db: Option<PathBuf>,
        /// 目标库（读 target_set 子节索引）；缺省 04-现代研究文献/historical_claims_audit.duckdb
        #[arg(long = "audit-db")]
        audit_db: Option<PathBuf>,
        /// claim 库；缺省 historical_claims.duckdb
        #[arg(long = "claim-db")]
        claim_db: Option<PathBuf>,
        /// 候选快照库路径；缺省自动探测
        #[arg(long)]
        snapshot: Option<PathBuf>,
        /// 禁用候选快照，强制实时归卷 SQL
        #[arg(long = "no-snapshot")]
        no_snapshot: bool,
        /// 组表后缀（缺省 w2g{N} 或 group）
        #[arg(long = "table-suffix")]
        table_suffix: Option<String>,
        /// reroute 台账 TSV 输出路径（--apply 时写盘）
        #[arg(long)]
        ledger: Option<PathBuf>,
        /// 将 NO_MATCH（确无可容纳者）写入 quarantine 表（FR-004）
        #[arg(long)]
        quarantine: bool,
        /// 二轮：一并处置 NC/NE 中 T=4 仅由跨卷共用泛词支撑者（V71 兜底泄漏）
        #[arg(long = "include-shared-nc")]
        include_shared_nc: bool,
    },
    /// 原始库哈希对账（T303）→ 写 source_reconciliation_{gN|w2gN}
    Reconcile {
        /// 卷域组号（缺省旧 2—11；--wave2 时为 Wave 2 的 1—20）
        #[arg(long, default_value_t = 2)]
        group: u32,
        /// Wave 2 模式：缺省输出库/表后缀用 w2g
        #[arg(long = "wave2")]
        wave2: bool,
        #[arg(long)]
        batch: Option<String>,
        /// 本组输出库；缺省 04-现代研究文献/historical_claims_audit_g{N}.duckdb
        #[arg(long = "out-db")]
        out_db: Option<PathBuf>,
        /// 目标库；缺省独立库
        #[arg(long = "audit-db")]
        audit_db: Option<PathBuf>,
        /// claim 库；缺省 historical_claims.duckdb
        #[arg(long = "claim-db")]
        claim_db: Option<PathBuf>,
        /// 组表后缀（缺省同 group；任务组号与 domain_group 号不同时显式指定）
        #[arg(long = "table-suffix")]
        table_suffix: Option<String>,
    },
    /// 双库互指（T320）
    Link {
        #[arg(long)]
        batch: Option<String>,
    },
    /// 旧 24 卷→75 卷映射与 outline_path 归一（T304/T126）
    Normalize,
    /// 六维评分汇总与五态阈值判定（T108/T104）
    Rubric,
    /// 台账与报表
    Report,
    /// 身份层与可追溯链接校验（FR-022 audit_target_identity）
    Verify {
        /// 目标库路径；缺省 04-现代研究文献/historical_claims_audit.duckdb
        #[arg(long)]
        db: Option<PathBuf>,
    },
    /// 卷域划分（T115a/T115b）：按卷负载 LPT 分 N 组（卷为不可分单元）
    Partition {
        #[arg(long, default_value_t = 10)]
        groups: usize,
        /// 负载指标：subsec（T115a，按小节数）或 claim（T115b，读独立库 claim 数）
        #[arg(long, default_value = "subsec")]
        metric: String,
        /// 目标库（metric=claim 时读 slot_assignment）；缺省独立库
        #[arg(long)]
        db: Option<PathBuf>,
        /// 输出 TSV 路径（--apply 时写盘）
        #[arg(long = "out")]
        out: Option<PathBuf>,
    },
}

fn main() -> ExitCode {
    let cli = Cli::parse();
    match run(cli) {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("[claimaudit] {e:#}");
            ExitCode::FAILURE
        }
    }
}

fn run(cli: Cli) -> Result<()> {
    let root = resolve_root(cli.root)?;
    let mode = if cli.apply { "apply" } else { "dry-run" };
    eprintln!("[claimaudit] root={} mode={mode}", root.display());
    match cli.cmd {
        Commands::Targets { out } => cmd_targets(&root, out.as_deref(), cli.apply),
        Commands::Judge {
            group,
            wave2,
            batch,
            limit,
            out_db,
            audit_db,
            claim_db,
            sample,
            table_suffix,
            snapshot,
            no_snapshot,
        } => {
            let audit = audit_db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
                root.join("04-现代研究文献")
                    .join("historical_claims_audit.duckdb")
            });
            let claim = claim_db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
                root.join("04-现代研究文献")
                    .join("historical_claims.duckdb")
            });
            let out = out_db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
                root.join("04-现代研究文献").join(if wave2 {
                    format!("historical_claims_audit_w2g{group}.duckdb")
                } else {
                    format!("historical_claims_audit_g{group}.duckdb")
                })
            });
            let batch = batch.unwrap_or_else(|| {
                if wave2 {
                    format!("w2g{group}-b001")
                } else {
                    format!("008-{group}-b001")
                }
            });
            let default_suffix = if wave2 {
                format!("w2g{group}")
            } else {
                group.to_string()
            };
            let cfg = judge::JudgeCfg {
                root: root.clone(),
                group,
                wave2,
                batch,
                limit,
                out_db: out,
                audit_db: audit,
                claim_db: claim,
                apply: cli.apply,
                sample,
                table_suffix: table_suffix.unwrap_or(default_suffix),
                snapshot,
                no_snapshot,
            };
            judge::run(&cfg)
        }
        Commands::Snapshot {
            group,
            wave2,
            out,
            audit_db,
            claim_db,
            table_suffix,
        } => {
            let audit = audit_db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
                root.join("04-现代研究文献")
                    .join("historical_claims_audit.duckdb")
            });
            let claim = claim_db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
                root.join("04-现代研究文献")
                    .join("historical_claims.duckdb")
            });
            let suffix = table_suffix.unwrap_or_else(|| {
                if wave2 {
                    format!("w2g{group}")
                } else {
                    group.to_string()
                }
            });
            let out = out
                .map(|p| p.to_path_buf())
                .unwrap_or_else(|| judge::default_snapshot_path(&root, &suffix));
            let cfg = judge::SnapshotCfg {
                root: root.clone(),
                group,
                wave2,
                out,
                audit_db: audit,
                claim_db: claim,
                apply: cli.apply,
            };
            judge::build_snapshot(&cfg)
        }
        Commands::Reroute {
            group,
            wave2,
            out_db,
            audit_db,
            claim_db,
            snapshot,
            no_snapshot,
            table_suffix,
            ledger,
            quarantine,
            include_shared_nc,
        } => {
            let audit = audit_db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
                root.join("04-现代研究文献")
                    .join("historical_claims_audit.duckdb")
            });
            let claim = claim_db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
                root.join("04-现代研究文献")
                    .join("historical_claims.duckdb")
            });
            let out = out_db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
                root.join("04-现代研究文献").join(if wave2 {
                    format!("historical_claims_audit_w2g{group}.duckdb")
                } else {
                    format!("historical_claims_audit_g{group}.duckdb")
                })
            });
            let default_suffix = if wave2 {
                format!("w2g{group}")
            } else {
                group.to_string()
            };
            let ledger_default = ledger.clone().or_else(|| {
                Some(
                    root.join("specs/008-claim-doubt-evidence-base")
                        .join("wave2")
                        .join(format!("008-{group}-reroute-ledger.tsv")),
                )
            });
            let cfg = reroute::RerouteCfg {
                root: root.clone(),
                group,
                wave2,
                out_db: out,
                audit_db: audit,
                claim_db: claim,
                snapshot,
                no_snapshot,
                table_suffix: table_suffix.unwrap_or(default_suffix),
                ledger: ledger_default,
                quarantine,
                include_shared_nc,
                apply: cli.apply,
            };
            reroute::run(&cfg)
        }
        Commands::Reconcile {
            group,
            wave2,
            batch,
            out_db,
            audit_db,
            claim_db,
            table_suffix,
        } => {
            let audit = audit_db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
                root.join("04-现代研究文献")
                    .join("historical_claims_audit.duckdb")
            });
            let claim = claim_db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
                root.join("04-现代研究文献")
                    .join("historical_claims.duckdb")
            });
            let out = out_db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
                root.join("04-现代研究文献").join(if wave2 {
                    format!("historical_claims_audit_w2g{group}.duckdb")
                } else {
                    format!("historical_claims_audit_g{group}.duckdb")
                })
            });
            let batch = batch.unwrap_or_else(|| {
                if wave2 {
                    format!("w2g{group}-recon-b001")
                } else {
                    format!("008-{group}-recon-b001")
                }
            });
            let _ = audit; // reconcile 只读 claim 库与组库
            let default_suffix = if wave2 {
                format!("w2g{group}")
            } else {
                group.to_string()
            };
            let cfg = reconcile::ReconCfg {
                group,
                batch,
                claim_db: claim,
                out_db: out,
                apply: cli.apply,
                table_suffix: table_suffix.unwrap_or(default_suffix),
            };
            reconcile::run(&cfg)
        }
        Commands::Link { batch } => cmd_stub("link", batch.as_deref(), cli.apply),
        Commands::Normalize => cmd_stub("normalize", None, cli.apply),
        Commands::Rubric => cmd_stub("rubric", None, cli.apply),
        Commands::Report => cmd_stub("report", None, cli.apply),
        Commands::Verify { db } => cmd_verify(&root, db.as_deref()),
        Commands::Partition {
            groups,
            metric,
            db,
            out,
        } => cmd_partition(
            &root,
            groups,
            &metric,
            db.as_deref(),
            out.as_deref(),
            cli.apply,
        ),
    }
}

/// 解析仓库根：显式参数优先；否则由当前目录向上查找 AGENTS.md。
fn resolve_root(explicit: Option<PathBuf>) -> Result<PathBuf> {
    if let Some(p) = explicit {
        return Ok(p);
    }
    let cwd = std::env::current_dir().context("无法获取当前目录")?;
    for dir in cwd.ancestors() {
        if dir.join("AGENTS.md").is_file() {
            return Ok(dir.to_path_buf());
        }
    }
    bail!("未找到 AGENTS.md；请用 --root 指定仓库根");
}

/// T102 目标集抽取 + T103 主题标签：读 `05-卷册大纲/映射/targets.tsv` 的四级注册表，
/// 过滤 `status=active`，派生 `target_id` 显示码、逻辑 `path` 与卷级继承的 `topic_tag`。
/// `--apply` 写 CSV（供 duckdb COPY 导入独立库）；缺省 dry-run。
fn cmd_targets(root: &Path, out: Option<&Path>, apply: bool) -> Result<()> {
    let tsv = root.join("05-卷册大纲").join("映射").join("targets.tsv");
    let text =
        std::fs::read_to_string(&tsv).with_context(|| format!("读不到 {}", tsv.display()))?;
    let extracted_at = chrono::Local::now().format("%Y-%m-%dT%H:%M:%S").to_string();
    let ver = "target_set_v0_20261206";

    let mut records: Vec<[String; 10]> = Vec::new();
    let mut counts = std::collections::BTreeMap::<String, u64>::new();
    let mut topic_counts = std::collections::BTreeMap::<String, u64>::new();

    for line in text.lines().skip(1) {
        if line.trim().is_empty() {
            continue;
        }
        let f: Vec<&str> = line.split('\t').collect();
        if f.len() < 9 {
            bail!("targets.tsv 字段不足（<9）：{line}");
        }
        let (uid, level, parent, vol, ch, sec, title, status) =
            (f[0], f[1], f[2], f[3], f[4], f[5], f[6], f[8]);
        if status != "active" {
            continue;
        }
        let vol_no: u32 = vol.parse().with_context(|| format!("卷号非法：{line}"))?;
        let target_id = match level {
            "vol" => format!("{vol_no}"),
            "ch" => format!("{vol_no}.{ch}"),
            "sec" | "subsec" => format!("{vol_no}.{sec}"),
            other => bail!("未知层级 {other}：{line}"),
        };
        let topic = topic_tag(vol_no);
        let path = format!("/{}", target_id.replace('.', "/"));
        *counts.entry(level.to_string()).or_default() += 1;
        *topic_counts.entry(topic.to_string()).or_default() += 1;
        records.push([
            uid.to_string(),
            target_id,
            level.to_string(),
            parent.to_string(),
            title.to_string(),
            path,
            topic.to_string(),
            status.to_string(),
            ver.to_string(),
            extracted_at.clone(),
        ]);
    }

    eprintln!("[claimaudit] targets：active 记录 {} 条", records.len());
    for (k, v) in &counts {
        eprintln!("  level {k}: {v}");
    }
    for (k, v) in &topic_counts {
        eprintln!("  topic {k}: {v}");
    }

    if !apply {
        eprintln!("[claimaudit] dry-run；加 --apply 写 CSV");
        return Ok(());
    }

    let dest = out.map(|p| p.to_path_buf()).unwrap_or_else(|| {
        root.join("05-卷册大纲")
            .join("映射")
            .join("target_set_v0.csv")
    });
    let mut csv = String::from(
        "target_uid,target_id,level,parent_uid,title,path,topic_tag,status,target_set_ver,extracted_at\n",
    );
    for r in &records {
        let fields: Vec<String> = r.iter().map(|s| csv_field(s)).collect();
        csv.push_str(&fields.join(","));
        csv.push('\n');
    }
    std::fs::write(&dest, csv).with_context(|| format!("写 {} 失败", dest.display()))?;
    eprintln!(
        "[claimaudit] 写出 {} 行 -> {}",
        records.len(),
        dest.display()
    );
    Ok(())
}

/// T103 主题标签：按卷域主题分类（LINUX_ANCHOR：18／33／34／35／63；COMPARE：52／53／65；余为 BSD）。
fn topic_tag(vol: u32) -> &'static str {
    match vol {
        18 | 33 | 34 | 35 | 63 => "LINUX_ANCHOR",
        52 | 53 | 65 => "COMPARE",
        _ => "BSD",
    }
}

/// CSV 字段转义（含逗号／双引号／换行时加引号，内部双引号加倍）。
fn csv_field(s: &str) -> String {
    if s.contains(',') || s.contains('"') || s.contains('\n') {
        format!("\"{}\"", s.replace('"', "\"\""))
    } else {
        s.to_string()
    }
}

/// T113 身份层校验（FR-022 `audit_target_identity`）：uid 唯一／行集一一对应／
/// 路径无冲突／别名与可追溯链接无悬空。只读，不写库。
fn cmd_verify(root: &Path, db: Option<&Path>) -> Result<()> {
    let db_path = db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
        root.join("04-现代研究文献")
            .join("historical_claims_audit.duckdb")
    });
    let sql = r#"
SELECT
 (SELECT count(*) FROM target_set) AS ts_n,
 (SELECT count(*) FROM target_identity) AS ti_n,
 (SELECT count(*) FROM (SELECT target_uid FROM target_set EXCEPT SELECT target_uid FROM target_identity)) AS ts_minus_ti,
 (SELECT count(*) FROM (SELECT target_uid FROM target_identity EXCEPT SELECT target_uid FROM target_set)) AS ti_minus_ts,
 (SELECT count(*) FROM (SELECT path FROM target_set GROUP BY path HAVING count(*) > 1)) AS ts_dup_path,
 (SELECT count(*) FROM (SELECT path FROM target_identity GROUP BY path HAVING count(*) > 1)) AS ti_dup_path,
 (SELECT count(*) FROM target_alias a WHERE a.target_uid NOT IN (SELECT target_uid FROM target_identity)) AS alias_dangling,
 (SELECT count(*) FROM target_alias a WHERE a.old_path IN (SELECT path FROM target_set)) AS alias_path_conflict,
 (SELECT count(*) FROM fill_link f WHERE f.target_uid NOT IN (SELECT target_uid FROM target_identity)) AS fill_dangling,
 (SELECT count(*) FROM (SELECT target_uid, block_no FROM fill_link GROUP BY target_uid, block_no HAVING count(*) > 1)) AS fill_dup_block
"#;
    let rows = duck::query_rows(&db_path, sql)?;
    let r = rows.first().context("verify 查询无结果")?;
    let g = |k: &str| r.get(k).and_then(|v| v.as_u64()).unwrap_or(0);

    let ts_n = g("ts_n");
    let ti_n = g("ti_n");
    let checks = [
        ("target_set==target_identity", ts_n == ti_n),
        ("ts_minus_ti==0", g("ts_minus_ti") == 0),
        ("ti_minus_ts==0", g("ti_minus_ts") == 0),
        ("ts_dup_path==0", g("ts_dup_path") == 0),
        ("ti_dup_path==0", g("ti_dup_path") == 0),
        ("alias_dangling==0", g("alias_dangling") == 0),
        ("alias_path_conflict==0", g("alias_path_conflict") == 0),
        ("fill_dangling==0", g("fill_dangling") == 0),
        ("fill_dup_block==0", g("fill_dup_block") == 0),
    ];
    let mut fail = 0;
    for (name, ok) in checks {
        eprintln!("[verify] {:<28} {}", name, if ok { "PASS" } else { "FAIL" });
        if !ok {
            fail += 1;
        }
    }
    eprintln!("[verify] target_set={ts_n} target_identity={ti_n}");
    if fail == 0 {
        eprintln!("[verify] 裁决: PASS");
        Ok(())
    } else {
        bail!("身份层校验 FAIL（{fail} 项）");
    }
}

/// T115a/T115b 卷域划分：按卷负载指标 LPT（Longest Processing Time）分 N 组。
/// metric=subsec（T115a，按小节数）；metric=claim（T115b，读独立库 v0 归卷 claim 数）。
/// 卷为不可分单元，同卷章不跨组。`--apply` 写 TSV；缺省 dry-run 打印各组负载。
fn cmd_partition(
    root: &Path,
    groups: usize,
    metric: &str,
    db: Option<&Path>,
    out: Option<&Path>,
    apply: bool,
) -> Result<()> {
    if metric != "subsec" && metric != "claim" {
        bail!("partition metric 仅支持 subsec（T115a）或 claim（T115b）：{metric}");
    }
    let tsv = root.join("05-卷册大纲").join("映射").join("targets.tsv");
    let text =
        std::fs::read_to_string(&tsv).with_context(|| format!("读不到 {}", tsv.display()))?;
    let mut vol_title = std::collections::BTreeMap::<u32, String>::new();
    let mut vol_sub = std::collections::BTreeMap::<u32, u64>::new();
    for line in text.lines().skip(1) {
        if line.trim().is_empty() {
            continue;
        }
        let f: Vec<&str> = line.split('\t').collect();
        if f.len() < 9 {
            bail!("targets.tsv 字段不足：{line}");
        }
        let vol_no: u32 = f[3].parse().context("卷号非法")?;
        if f[1] == "vol" && f[8] == "active" {
            vol_title.insert(vol_no, f[6].to_string());
        } else if f[1] == "subsec" && f[8] == "active" {
            *vol_sub.entry(vol_no).or_default() += 1;
        }
    }

    // 从独立库 slot_assignment 取各卷 v0 归卷 claim 数（输出记录；LPT 负载按 metric 选）
    let mut vol_claim = std::collections::BTreeMap::<u32, u64>::new();
    let undecided: u64 = {
        let db_path = db.map(|p| p.to_path_buf()).unwrap_or_else(|| {
            root.join("04-现代研究文献")
                .join("historical_claims_audit.duckdb")
        });
        let rows = duck::query_rows(
            &db_path,
            "SELECT target_uid, count(*) AS c FROM slot_assignment \
             WHERE verdict='NEEDS_COMPLETION' GROUP BY target_uid",
        )?;
        for r in &rows {
            let uid = r.get("target_uid").and_then(|v| v.as_str()).unwrap_or("");
            let c = r.get("c").and_then(|v| v.as_u64()).unwrap_or(0);
            if let Some(num) = uid.strip_prefix("V-") {
                if let Ok(vol) = num.parse::<u32>() {
                    vol_claim.insert(vol, c);
                }
            }
        }
        let u = duck::query_rows(
            &db_path,
            "SELECT count(*) AS c FROM slot_assignment WHERE verdict='UNDECIDED'",
        )?;
        u.first()
            .and_then(|r| r.get("c"))
            .and_then(|v| v.as_u64())
            .unwrap_or(0)
    };

    let load_map: &std::collections::BTreeMap<u32, u64> = if metric == "claim" {
        &vol_claim
    } else {
        &vol_sub
    };

    // 以负载降序 LPT 分配到当前负载最小的组（卷为不可分单元）
    let mut vols: Vec<(u32, u64)> = vol_title
        .keys()
        .map(|v| (*v, load_map.get(v).copied().unwrap_or(0)))
        .collect();
    vols.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    let mut loads = vec![0u64; groups];
    let mut assign = std::collections::BTreeMap::<u32, usize>::new();
    for (v, s) in vols {
        let g = loads.iter().enumerate().min_by_key(|(_, l)| **l).unwrap().0;
        assign.insert(v, g + 1);
        loads[g] += s;
    }

    eprintln!(
        "[claimaudit] partition：metric={metric} groups={groups} vol={}",
        assign.len()
    );
    if metric == "claim" {
        let avg = undecided / (groups as u64).max(1);
        eprintln!("  v0 UNDECIDED 候选池 {undecided}（均分 {groups} 组，各约 {avg}）");
    }
    for (idx, &load) in loads.iter().enumerate() {
        let n = assign.values().filter(|&&x| x == idx + 1).count();
        eprintln!("  domain_group {:>2}：卷 {n:>2}，负载 {load}", idx + 1);
    }
    let max = *loads.iter().max().unwrap_or(&0);
    let min = *loads.iter().min().unwrap_or(&0);
    eprintln!("  负载极差 {}（max {max} / min {min}）", max - min);

    if !apply {
        eprintln!("[claimaudit] dry-run；加 --apply 写 TSV");
        return Ok(());
    }

    let dest = out
        .map(|p| p.to_path_buf())
        .unwrap_or_else(|| root.join("05-卷册大纲").join("映射").join("卷域划分.tsv"));
    let mut csv = String::from("vol_no,vol_title,subsec_count,claim_count,domain_group\n");
    for (v, title) in &vol_title {
        let s = vol_sub.get(v).copied().unwrap_or(0);
        let c = vol_claim.get(v).copied().unwrap_or(0);
        let g = assign.get(v).copied().unwrap_or(0);
        csv.push_str(&format!("{v},{},{s},{c},{g}\n", csv_field(title)));
    }
    std::fs::write(&dest, csv).with_context(|| format!("写 {} 失败", dest.display()))?;
    eprintln!(
        "[claimaudit] 写出 {} 卷域 -> {}",
        assign.len(),
        dest.display()
    );
    Ok(())
}

/// 其余子命令骨架：参数留痕，逻辑于对应任务实现。
fn cmd_stub(name: &str, batch: Option<&str>, apply: bool) -> Result<()> {
    match batch {
        Some(b) => eprintln!("[claimaudit] {name}：batch={b} apply={apply}（骨架，逻辑待实现）"),
        None => eprintln!("[claimaudit] {name}：apply={apply}（骨架，逻辑待实现）"),
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::duck::quote_literal;
    use super::resolve_root;

    #[test]
    fn quote_literal_doubles_quotes() {
        assert_eq!(quote_literal("O'Brien"), "'O''Brien'");
    }

    #[test]
    fn topic_tag_anchors() {
        assert_eq!(super::topic_tag(18), "LINUX_ANCHOR");
        assert_eq!(super::topic_tag(63), "LINUX_ANCHOR");
        assert_eq!(super::topic_tag(52), "COMPARE");
        assert_eq!(super::topic_tag(1), "BSD");
    }

    #[test]
    fn resolve_root_explicit() {
        let p = std::path::PathBuf::from(".");
        assert!(resolve_root(Some(p)).is_ok());
    }
}
