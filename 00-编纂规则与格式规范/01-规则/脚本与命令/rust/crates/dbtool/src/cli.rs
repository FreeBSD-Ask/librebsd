use anyhow::Result;
use clap::{Parser, Subcommand};
use std::fs;
use std::path::PathBuf;
use std::process::ExitCode;

use crate::audit::{self, What};
use crate::{
    anchor_pair_order, anchor_pairs, anchors, apply_fixes, assemble_index, audit_a11y,
    audit_data_integrity, audit_engineering_practice, audit_folder_db_integrity,
    audit_index_structure, audit_keyword_index, audit_link_coverage, audit_mail2d_batch,
    audit_markdown_lint, audit_memory, audit_oaa_batch, audit_outline_landing, audit_page_assets,
    audit_rust_unsafe, audit_server_contract, audit_supplement_chain, audit_task_lifecycle,
    audit_title_consistency, audit_title_term_forms, backup, backup_audit, backup_outline,
    build_theme_index, build_zola, cache, claim_link, cleanup, contract, db_report, db_tools,
    disk_terminology, duck, embed, evidence_labels, export_catalog, fill, fill_fulltext,
    fixture_check, gate_registry, gc, guard_source_chars, ingest_all, js_blockscope, lock,
    longline_status, mail2d_build_read_ledger, md_bold_spacing, md_quote_glyphs, merge_subsections,
    migrate, mirror_ingest, note_xref, oaa_register, oaa_remap_claims, oaa_verify, outline_dup,
    outline_registry, outline_selfcheck, outline_writer, page_budget, page_version_bump, paths,
    person_bio, premerge_keyguard, proofread_forms, provenance, raw, registry, renumber_guard,
    rotate_guard_state, rule_dup, rule_modality, run_gate_matrix, scan_invisible,
    sequence_continuity, serve_index, sidecar_backup, silent_loss_guard, spec_pairing,
    subsection_design, sync_baseline, sync_chapter_keywords, sync_outline_mirror, tag_ledger,
    task_spec_binding, temp_residue, tool_registry, tri_structure_negtest, tuhs_wiki_crawl,
    verify_tuhs_wiki, verify_tuhs_wiki_sql, wal_clean, xref_audit,
};

#[derive(Parser)]
#[command(
    name = "dbtool",
    version,
    about = "数据库登记、契约、审计、备份与迁移的唯一入口（Rust/CLI）"
)]
struct Cli {
    /// 仓库根；默认向上查找 AGENTS.md
    #[arg(long, global = true)]
    root: Option<PathBuf>,
    #[command(subcommand)]
    cmd: Cmd,
}

#[derive(Subcommand)]
enum Cmd {
    /// 打印 DuckDB CLI 版本并与基线比对
    Version {
        /// 版本不一致时退出码 2（CI 用）
        #[arg(long)]
        strict: bool,
    },
    /// 扫描全库生成 db_registry.tsv
    Registry {
        /// 写盘；缺省 dry-run
        #[arg(long)]
        write: bool,
    },
    /// 运行门禁
    Audit {
        #[arg(value_enum)]
        what: What,
        /// 只查一个库
        #[arg(long)]
        db: Option<String>,
        /// JSON 输出
        #[arg(long)]
        json: bool,
    },
    /// 第十九件门禁：目录注锚点（mat／CL-RM／CL-N）解析审计（只读）
    Anchors {
        /// 内容源；缺省 05-卷册大纲/目录/data/outline.txt
        #[arg(long)]
        outline: Option<String>,
        /// 目标库；缺省 04-现代研究文献/historical_claims.duckdb
        #[arg(long)]
        db: Option<String>,
    },
    /// 第六件门禁：大纲注入块“证据等级”标注审计（只读）
    EvidenceLabels {
        /// 附错标明细（前 40 条）
        #[arg(long)]
        verbose: bool,
    },
    /// 第十五件门禁：人物库语义完整性（person_bio_research 四判据；只读）
    PersonBio,
    /// 全库审计报告（17 功能＋11 代码库＋4 邮件合并；只读）
    DbReport {
        /// 跳过 DuckDB 版本探测
        #[arg(long)]
        skip_version_check: bool,
    },
    /// provenance_history 审计表完整性门禁（D1—D5；只读）
    Provenance {
        /// 被体检的库；缺省 04-现代研究文献/historical_claims.duckdb
        #[arg(long)]
        db: Option<String>,
        /// 统一约定的裁定日（默认 2026-10-17）
        #[arg(long)]
        cutoff: Option<String>,
        /// 判据非空自检（临时库夹具，不触碰活库）
        #[arg(long)]
        selftest: bool,
    },
    /// 生成逐库 schema 契约
    Contract {
        #[arg(long)]
        db: Option<String>,
        #[arg(long)]
        all: bool,
        #[arg(long)]
        write: bool,
    },
    /// 备份（28 库范围；密槽＋日槽；EXPORT→tar→gz＋三段校验）
    Backup {
        /// 全量备份（跳过 historical_claims，由其专项任务独担）
        #[arg(long)]
        all: bool,
        /// 单库备份
        #[arg(long)]
        db: Option<String>,
        /// 仅轮换清理
        #[arg(long)]
        prune_only: bool,
        /// 查看各库备份现状
        #[arg(long)]
        list: bool,
    },
    /// 05-卷册大纲 目录备份（密槽＋日槽）
    BackupOutline {
        #[arg(long)]
        backup: bool,
        #[arg(long)]
        prune_only: bool,
        #[arg(long)]
        list: bool,
    },
    /// 备份健康诊断（读 backup_log.jsonl，报归档失败／陈旧／缺失；有问题 exit 1）
    BackupAudit {
        /// 陈旧阈值（小时）：最新记录早于该值判 stale
        #[arg(long, default_value_t = 12)]
        stale_hours: i64,
        /// 失败计数窗口（小时）
        #[arg(long, default_value_t = 24)]
        window_hours: i64,
        /// 机器可读输出
        #[arg(long)]
        json: bool,
    },
    /// 逻辑导出导入重建（默认 dry-run）
    Migrate {
        #[arg(long)]
        db: String,
        /// v2（逻辑导出导入重建）
        #[arg(long, default_value = "v2")]
        direction: String,
        /// 等价核对通过后替换源库
        #[arg(long)]
        apply: bool,
    },
    /// 跨会话水位锁（转发 dbtool-lock：probe/acquire/release/abort/show/selftest）
    Lock {
        #[arg(trailing_var_arg = true, allow_hyphen_values = true)]
        args: Vec<String>,
    },
    /// 原始层可变与原文本地化（raw_source 定位器、双哈希、历史）
    Raw {
        #[command(subcommand)]
        cmd: raw::Cmd,
    },
    /// 构建缓存自检与清理（target 预算；Cargo 全局 registry 只报告）
    Cache {
        #[command(subcommand)]
        cmd: cache::Cmd,
    },
    /// 可再生垃圾分类扫描与清理（缺省 dry-run；白名单正向删除）
    Gc {
        /// 执行删除；缺省只列计划
        #[arg(long)]
        apply: bool,
    },
    /// 主存储层逐表行数校验（替代 sqlite2duckdb.py --verify；归档态比 manifest）
    VerifyDb {
        /// 只查一个库
        #[arg(long)]
        db: Option<String>,
        /// 状态清单（替代 --list）
        #[arg(long)]
        list: bool,
    },
    /// 主存储层优化：CHECKPOINT＋ART 索引＋ANALYZE＋manifest（替代 --optimize）
    Optimize {
        /// 只优化一个库
        #[arg(long)]
        db: Option<String>,
    },
    /// 重复与错误文档清理（替代 cleanup_duplicates_and_errors.py）
    Cleanup {
        /// 执行删除（不可逆）；缺省仅识别生成清单
        #[arg(long)]
        execute: bool,
        /// 仅打印抽样复核条目
        #[arg(long)]
        sample_only: bool,
        /// 判据非空自检（临时库夹具，9 项）
        #[arg(long)]
        selftest: bool,
        /// 目标库；缺省 04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb
        #[arg(long)]
        db: Option<String>,
    },
    /// 补齐 references_fulltext 的 fulltext（替代 _fill_fulltext_final.py）
    FillFulltext {
        /// 只判定，不写库
        #[arg(long)]
        dry_run: bool,
        /// 本批最多处理件数，0＝不限
        #[arg(long, default_value_t = 0)]
        limit: usize,
        /// 目标 DuckDB 路径；缺省主库（验收请指向临时副本）
        #[arg(long)]
        db: Option<String>,
        /// 单件 PDF 提取超时秒数
        #[arg(long, default_value_t = 30)]
        timeout: u64,
        /// 库内相对 file_path 的解析根；缺省仓库根
        #[arg(long)]
        resolve_root: Option<String>,
    },
    /// 清理孤立的 WAL/SHM 残留文件（替代 clean_wal.py；默认 dry-run）
    WalClean {
        /// 落盘删除；缺省只报告
        #[arg(long)]
        apply: bool,
    },
    /// claim_evidence 链接表统一写入口与修库（audit／fill-id／dedup-id／add／selftest）
    ClaimLink {
        /// 子命令与其参数（原样透传：--db／--write／--json）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 008 全组遗漏探测门禁：claim／evidence 已落而链接未落（L1—L3）
    AuditLinkCoverage {
        /// 子命令与其参数（原样透传：--db／--json／--list／--strict-evidence／--selftest）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 008 批次数据统一写入引擎（T317 候选追加；数据外置 TSV）
    Fill {
        /// 子命令与其参数（原样透传：--data／--file／--batch／--write）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 目录页数据层派生器（替代 export_catalog_data.py；persons／refs 段唯一写者）
    ExportCatalog {
        /// 只比对 persons／refs 段，不写盘
        #[arg(long)]
        check: bool,
    },
    /// 全量入库：03-文献下载 下未入库文件（替代 _full_ingest_all.py）
    IngestAll {
        /// 只扫描判重，不写库
        #[arg(long)]
        dry_run: bool,
        /// 本批最多入库件数，0＝不限
        #[arg(long, default_value_t = 0)]
        limit: usize,
        /// 目标 DuckDB 路径；缺省主库（验收请指向临时副本）
        #[arg(long)]
        db: Option<String>,
        /// 下载根目录；缺省 04-现代研究文献/03-文献下载（沙箱用）
        #[arg(long)]
        base_dir: Option<String>,
        /// 库内相对路径解析根；缺省仓库根（沙箱场景）
        #[arg(long)]
        resolve_root: Option<String>,
    },
    /// 第十三件门禁：测试夹具新鲜度（替代 audit_fixture_freshness.py 默认面）
    FixtureCheck {
        /// 夹具目录；缺省 05-卷册大纲/目录/tests
        #[arg(long)]
        tests_dir: Option<String>,
        /// 内容源；缺省 05-卷册大纲/目录/data/outline.txt
        #[arg(long)]
        outline: Option<String>,
        /// 判据非空自检（临时夹具，新鲜件 PASS／陈旧件 FAIL）
        #[arg(long)]
        selftest: bool,
    },
    /// 第四十三件门禁：DOC_MINE 补证链（替代 audit_supplement_chain.py）
    AuditSupplementChain {
        /// 执行判据
        #[arg(long)]
        check: bool,
        /// 判据非空自检（12 例夹具）
        #[arg(long)]
        selftest: bool,
        /// 限定卷（如 V37）
        #[arg(long)]
        vol: Option<String>,
        /// JSON 输出
        #[arg(long)]
        json: bool,
    },
    /// 第三十一件门禁：mail2d 批次收口对账（替代 audit_mail2d_batch.py）
    AuditMail2dBatch {
        /// 批次标签
        #[arg(long)]
        tag: Option<String>,
        /// spec JSON
        #[arg(long)]
        spec: Option<String>,
        /// 候选表
        #[arg(long)]
        candidates: Option<String>,
        /// mount_narr.tsv
        #[arg(long)]
        narr: Option<String>,
        /// claim_map JSON
        #[arg(long = "claim-map")]
        claim_map: Option<String>,
        /// historical_claims.duckdb
        #[arg(long)]
        db: Option<String>,
        /// 源消息库
        #[arg(long)]
        srcdb: Option<String>,
        /// 抽样口径
        #[arg(long)]
        sampled: bool,
        /// 叙述长度下限
        #[arg(long = "narr-min")]
        narr_min: Option<usize>,
        /// 叙述长度上限
        #[arg(long = "narr-max")]
        narr_max: Option<usize>,
        /// 关闭叙述语义判据
        #[arg(long = "no-narr-semantics")]
        no_narr_semantics: bool,
        /// 拒绝 pilot 合成件
        #[arg(long = "reject-synthetic")]
        reject_synthetic: bool,
        /// 宿主 .md（可重复）
        #[arg(long = "outline-host", action = clap::ArgAction::Append)]
        outline_hosts: Vec<String>,
        /// 判据非空自检
        #[arg(long)]
        selftest: bool,
    },
    /// 第二十四件门禁：全库 Markdown 直角引号清零（替代 audit_md_quote_glyphs.py）
    MdQuoteGlyphs {
        /// 判据非空自检（临时夹具）
        #[arg(long)]
        selftest: bool,
        /// JSON 摘要输出
        #[arg(long)]
        json: bool,
    },
    /// 第二十八件门禁：Markdown 加粗定界符外侧空格（替代 audit_md_bold_spacing.py；只读）
    MdBoldSpacing {
        /// 限定子树；缺省 05-卷册大纲
        #[arg(long = "scan-root")]
        scan_root: Option<String>,
        /// 扫全库（豁免 04-现代研究文献/03-文献下载/）
        #[arg(long)]
        all: bool,
        /// JSON 摘要输出
        #[arg(long)]
        json: bool,
        /// 判据非空自检（临时夹具）
        #[arg(long)]
        selftest: bool,
    },
    /// 不可见字符扫描：Zs／Cf／填充符／U+FFFD（替代 scan_md_invisible.py；只读）
    ScanInvisible {
        /// 判据非空自检（临时夹具）
        #[arg(long)]
        selftest: bool,
    },
    /// 第十七件门禁：内容源改号同源守卫（A 静态＋B 引用残留；替代 audit_renumber_guard.py；只读）
    AuditRenumberGuard {
        /// 改号映射“第N卷第M章→第N卷第K章”（可重复）
        #[arg(long = "renamed", action = clap::ArgAction::Append)]
        renamed: Vec<String>,
        /// 判据非空自检（八类夹具）
        #[arg(long)]
        selftest: bool,
    },
    /// 第十四件门禁：目录注文引用四判据（引号节名／章号节号／自指卷号／ref 著录；只读）
    AuditNoteXref {
        /// 只打印 P3／P5 人工复核清单（恒 exit 0）
        #[arg(long)]
        list: bool,
        /// 判据非空自检
        #[arg(long)]
        selftest: bool,
    },
    /// 第三十四件门禁：BEGIN/END 章内配对（替代 audit_anchor_pair_order.py；只读，--csv 除外）
    AuditAnchorPairOrder {
        /// 扫描根；缺省 05-卷册大纲
        #[arg(long = "scan-root")]
        scan_root: Option<String>,
        /// P1／P2／P4 命中即 exit 1
        #[arg(long)]
        check: bool,
        /// 异常明细 CSV 落盘路径
        #[arg(long)]
        csv: Option<String>,
        /// 判据非空自检（10 项）
        #[arg(long)]
        selftest: bool,
    },
    /// 第三十三件门禁：成对锚配平（替代 audit_anchor_pairs.py；只读，--json／--csv 除外）
    AuditAnchorPairs {
        /// 扫描根；缺省 05-卷册大纲
        #[arg(long = "scan-root")]
        scan_root: Option<String>,
        /// T4／G1／G2 命中即 exit 1
        #[arg(long)]
        check: bool,
        /// 明细 JSON 落盘路径
        #[arg(long)]
        json: Option<String>,
        /// 文件级 INFO 清单 CSV 落盘路径
        #[arg(long)]
        csv: Option<String>,
        /// 判据非空自检（16 例）
        #[arg(long)]
        selftest: bool,
    },
    /// 第三十八件门禁：小节设计台账一致性（替代 audit_subsection_design.py；只读）
    AuditSubsectionDesign {
        /// 大纲树根；缺省 <仓库根>/05-卷册大纲
        #[arg(long = "scan-root")]
        scan_root: Option<String>,
        /// 映射层目录；缺省 <root>/映射
        #[arg(long = "map")]
        map: Option<String>,
        /// 只读检查（默认行为，兼容项）
        #[arg(long)]
        check: bool,
        /// 合成夹具自检（含四类负向注入）
        #[arg(long)]
        selftest: bool,
    },
    /// 第五件门禁：目录页交叉引用悬空审计（替代 xref_audit.py；只读）
    XrefAudit {
        /// index.html 路径；缺省 05-卷册大纲/目录/index.html
        #[arg(long)]
        file: Option<String>,
        /// 冻结基准语境豁免双向自检
        #[arg(long)]
        selftest: bool,
    },
    /// 第二件门禁：05-卷册大纲/目录口径同步（替代 sync_refactor2026_baseline.py；--sync 除外只读）
    SyncBaseline {
        /// 检测漂移（默认）
        #[arg(long)]
        check: bool,
        /// 仅重写标记块内基准行与 BEGIN 日期戳
        #[arg(long)]
        sync: bool,
        /// 打印权威基准
        #[arg(long)]
        list: bool,
        /// 判据非空自检
        #[arg(long)]
        selftest: bool,
        /// 列出全部豁免命中
        #[arg(long)]
        verbose: bool,
    },
    /// 第十六件门禁：门禁体系元门禁（替代 audit_gate_registry.py；只读）
    AuditGateRegistry {
        /// 打印登记表
        #[arg(long)]
        list: bool,
        /// 造 R1／R3／R8 缺陷自检
        #[arg(long)]
        selftest: bool,
    },
    /// 第四十九件门禁：建议书—specs 四件套配对与三位编号（替代 audit_spec_pairing.py；只读）
    AuditSpecPairing {
        /// 默认校验动作（兼容项）
        #[arg(long)]
        check: bool,
        /// 列出编号与四件套状态
        #[arg(long)]
        list: bool,
        /// 另指仓库根；缺省仓库根
        #[arg(long = "scan-root")]
        scan_root: Option<String>,
        /// 正负夹具自检
        #[arg(long)]
        selftest: bool,
    },
    /// 第四十八件门禁：S09 全局工具表校验（替代 audit_tool_registry.py；只读）
    AuditToolRegistry {
        /// 默认校验动作（兼容项）
        #[arg(long)]
        check: bool,
        /// 另指仓库根；缺省仓库根
        #[arg(long = "scan-root")]
        scan_root: Option<String>,
        /// 沙箱自检七项
        #[arg(long)]
        selftest: bool,
    },
    /// 第四十六件门禁：里程碑标签台账（替代 audit_tag_ledger.py；--dump／--selftest 除外只读）
    AuditTagLedger {
        /// 判据（默认动作；与缺省等价）
        #[arg(long)]
        check: bool,
        /// 由 git 生成／补齐台账（只增不改；幂等）
        #[arg(long)]
        dump: bool,
        /// 台账摘要
        #[arg(long)]
        list: bool,
        /// 判据非空自检（临时 git 仓库夹具）
        #[arg(long)]
        selftest: bool,
    },
    /// 第四十二件门禁：规则语料单一落点与去重（替代 audit_rule_dup.py；只读）
    AuditRuleDup {
        /// 打印检查对象
        #[arg(long)]
        list: bool,
        /// 另指仓库根；缺省仓库根
        #[arg(long = "scan-root")]
        scan_root: Option<String>,
        /// 判据非空自检（正样本＋四类负向＋白名单正例）
        #[arg(long)]
        selftest: bool,
    },
    /// 第四十四件门禁：文档校对形式（替代 audit_proofread_forms.py；只读）
    AuditProofreadForms {
        /// 另指根；缺省仓库根
        #[arg(long = "scan-root")]
        scan_root: Option<String>,
        /// 附 P6 明细
        #[arg(long)]
        all: bool,
        /// JSON 输出
        #[arg(long)]
        json: bool,
        /// 判据非空自检
        #[arg(long)]
        selftest: bool,
    },
    /// 第四十五件门禁：条文用语（能愿动词）停用词（替代 audit_rule_modality.py；只读）
    AuditRuleModality {
        /// 全量巡检（只报不判）
        #[arg(long)]
        all: bool,
        /// 只查相对 rev（默认 HEAD）的新增行
        #[arg(long, num_args = 0..=1, default_missing_value = "HEAD")]
        diff: Option<String>,
        /// 判据非空自检
        #[arg(long)]
        selftest: bool,
    },
    /// 第三十五件门禁：大纲重复锚与重复块（替代 audit_outline_dup.py；只读，--csv 除外）
    AuditOutlineDup {
        /// 扫描根；缺省 05-卷册大纲
        #[arg(long = "scan-root")]
        scan_root: Option<String>,
        /// 明细 CSV 输出路径
        #[arg(long)]
        csv: Option<String>,
        /// 判据非空自检（七例）
        #[arg(long)]
        selftest: bool,
    },
    /// 第二十件门禁：重构静默丢失守卫（替代 audit_silent_loss_guard.py；只读）
    AuditSilentLossGuard {
        /// T1 早期载体；缺省仓内快照 outline-t1-20261011.txt；支持 GIT:<commit>:<path>
        #[arg(long)]
        early: Option<String>,
        /// T3 现行内容源；缺省 05-卷册大纲/目录/data/outline.txt
        #[arg(long)]
        outline: Option<String>,
        /// 跑内置自检夹具（正负例）
        #[arg(long)]
        selftest: bool,
    },
    /// 第三件门禁：目录页节号／章号连续性＋述评恒末（替代 audit_sequence_continuity.py；只读）
    AuditSequenceContinuity {
        /// index.html 路径；缺省 05-卷册大纲/目录/index.html
        #[arg(long)]
        file: Option<String>,
        /// 跑内置自检夹具（正负例）
        #[arg(long)]
        selftest: bool,
    },
    /// 目录页服务器（生产入口；替代 serve_refactor2026.py；--root／--port／--bind／--pidfile／--no-pidfile／--selftest）
    ServeIndex {
        /// docroot（本地参数遮蔽全局 --root，保持原脚本 CLI 语义）；缺省 05-卷册大纲/目录
        #[arg(long)]
        root: Option<PathBuf>,
        /// 监听端口
        #[arg(long, default_value_t = 8090)]
        port: u16,
        /// 监听地址；局域网用 0.0.0.0，本机用 127.0.0.1
        #[arg(long, default_value = "0.0.0.0")]
        bind: String,
        /// PID 文件路径；缺省 %LOCALAPPDATA%\senseindex\serve_refactor2026_<port>.pid
        #[arg(long, default_value = "")]
        pidfile: String,
        /// 不写 PID 文件
        #[arg(long)]
        no_pidfile: bool,
        /// 跑内置自检夹具
        #[arg(long)]
        selftest: bool,
    },
    /// 第十八件门禁：页面版本号递增兜底（替代 audit_page_version_bump.py；只读）
    AuditPageVersionBump {
        /// 判据非空自检
        #[arg(long)]
        selftest: bool,
    },
    /// 目录页资源预算门禁（ADR-0003 §13；行为层／CSS／整页 raw／gzip；--selftest 正负夹具）
    AuditPageBudget {
        /// 判据非空自检
        #[arg(long)]
        selftest: bool,
    },
    /// 磁盘层门禁·术语件＋换行件（替代 audit_disk_terminology.py；只读）
    AuditDiskTerminology {
        /// 打印口径与豁免
        #[arg(long)]
        list: bool,
        /// 判据非空自检（临时夹具）
        #[arg(long)]
        selftest: bool,
        /// 把在效面「基础系统」逐件替换为「基本系统」（写前清单、写后回读断言）
        #[arg(long)]
        fix: bool,
        /// 对象目录；缺省 05-卷册大纲
        #[arg(long = "scan-root")]
        scan_root: Option<String>,
    },
    /// 第二十五件门禁：大纲根级派生件入库白名单（替代 audit_mirror_ingest.py；只读）
    AuditMirrorIngest {
        /// 打印根级三件的四项状态
        #[arg(long)]
        list: bool,
        /// 默认模式：四项判据校验
        #[arg(long)]
        check: bool,
        /// 判据非空自检（script/ 下夹具）
        #[arg(long)]
        selftest: bool,
    },
    /// 第二十三件门禁：行为源块作用域逃逸（替代 audit_js_blockscope.py；只读）
    AuditJsBlockscope {
        /// 判据非空自检（正反夹具）
        #[arg(long)]
        selftest: bool,
    },
    /// 第三十六件门禁：旁路备份副本残留扫描（替代 audit_sidecar_backup.py；只读，--dump 除外）
    AuditSidecarBackup {
        /// 限定扫描根；缺省仓库根
        #[arg(long = "scan-root")]
        scan_root: Option<String>,
        /// 判据非空自检（临时夹具）
        #[arg(long)]
        selftest: bool,
        /// 机器可读输出
        #[arg(long)]
        json: bool,
        /// 只打印计数
        #[arg(long)]
        quiet: bool,
        /// 违规清单最多打印条数
        #[arg(long, default_value_t = 30)]
        limit: usize,
        /// 把逐件台账（含 sha256）写入指定 TSV 路径
        #[arg(long)]
        dump: Option<String>,
    },
    /// 第四十件门禁：临时残留（替代 audit_temp_residue.py；只读）
    AuditTempResidue {
        /// 扫描范围（缺省按脚本默认）
        #[arg(long)]
        scope: Option<String>,
        /// 明细最多打印条数
        #[arg(long)]
        limit: Option<String>,
        /// 只输出 JSON
        #[arg(long)]
        json: bool,
        /// 合成夹具自检
        #[arg(long)]
        selftest: bool,
    },
    /// 第四十一件门禁：标题术语形态（替代 audit_title_term_forms.py；只读）
    AuditTitleTermForms {
        /// 合成夹具自检
        #[arg(long)]
        selftest: bool,
    },
    /// 合并前键集守卫：fragments 键集与大纲键集一致方可行 merge --write（替代 premerge_keyguard.py；只读）
    PremergeKeyguard {
        /// 大纲树根；缺省 <仓库根>/05-卷册大纲（原脚本 `--root`，避全局 --root 改名）
        #[arg(long = "scan-root")]
        scan_root: Option<String>,
        /// 只核该卷（V75 或 75）
        #[arg(long)]
        vol: Option<String>,
    },
    /// 第十件门禁：Markdown lint 汇总（替代 audit_markdown_lint.py；只读，外部 markdownlint-cli2）
    AuditMarkdownLint {
        /// 只打印闸面清单
        #[arg(long)]
        list: bool,
        /// 全审计面统计（仅可见性，恒 exit 0）
        #[arg(long)]
        all: bool,
        /// 允许非钉定版本
        #[arg(long = "allow-version")]
        allow_version: bool,
        /// 判据非空自检
        #[arg(long)]
        selftest: bool,
    },
    /// 记忆库轮替机检（ADR-0033；替代临时 bash 机检件；只读）
    ///
    /// 不传 --dir 时默认 <用户主目录>/.zcode/cli/memories/projects/*/memory 下自动探测。
    AuditMemory {
        /// 记忆库目录（缺省自动探测；含 MEMORY.md 与各卡 .md）
        #[arg(long)]
        dir: Option<String>,
        /// 归档层目录（缺省自动探测同级 memory-archived-*）
        #[arg(long)]
        archive: Option<String>,
        /// 热卡小时数
        #[arg(long = "hot-hours")]
        hot_hours: Option<u64>,
        /// description 超长阈值（字符）
        #[arg(long = "max-desc")]
        max_desc: Option<usize>,
        /// 列出记忆库内的卡文件
        #[arg(long)]
        list: bool,
        /// 机器可读输出
        #[arg(long)]
        json: bool,
        /// 正负夹具自检
        #[arg(long)]
        selftest: bool,
    },
    /// 第五十件门禁：Rust unsafe 红线（替代 audit_rust_unsafe.py；只读）
    AuditRustUnsafe {
        /// 默认行为（显式指定亦兼容）
        #[arg(long)]
        check: bool,
        /// 列出扫描的 .rs
        #[arg(long)]
        list: bool,
        /// 机器可读输出
        #[arg(long)]
        json: bool,
        /// 正负夹具自检
        #[arg(long)]
        selftest: bool,
    },
    /// 第四十七件门禁：任务清单与规格绑定（替代 audit_task_spec_binding.py；只读）
    AuditTaskSpecBinding {
        /// 判据非空自检
        #[arg(long)]
        selftest: bool,
    },
    /// guard 状态轮换：pre／post／list／health／restore／prune／selftest（替代 rotate_guard_state.py）
    RotateGuardState {
        /// 子命令与其参数（原样透传，与 argparse 同名同义）
        #[arg(allow_hyphen_values = true, num_args = 1..)]
        args: Vec<String>,
    },
    /// 第二十二件门禁：目录页无障碍（替代 audit_a11y.py；需 bun/axe/playwright，缺失 exit 2）
    AuditA11y {
        /// 子命令与其参数（原样透传：--selftest／--help 等）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 门禁批量执行器（工具类非门禁；替代 run_gate_matrix.py）
    RunGateMatrix {
        /// 子命令与其参数（原样透传：--force／--out／--list／--selftest／组名）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 目录页 DATA 装配／漂移检测（簇A；替代 embed.py；--check 仅检测，无参装配）
    Embed {
        /// 子命令与其参数（原样透传：--check／--help）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 目录页装配器（簇A第八件；替代 assemble_index.py；无参装配写盘，--check 漂移检测）
    AssembleIndex {
        /// 子命令与其参数（原样透传：--check／--help）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 大纲主题词索引生成器（簇B；替代 build_theme_index.py；--check/--deep/--write/--list）
    BuildThemeIndex {
        /// 子命令与其参数（原样透传：--check／--deep／--write／--list／--help）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 把卷册大纲转换为 Zola 站点内容（替代 05-卷册大纲/目录/zola/build.ts；--out／--theme／--base-url／--site-config／--limit-vol）
    BuildZola {
        /// 参数（原样透传：--out <目录>／--theme <主题目录>／--base-url <URL>／--site-config <站点配置 JSON>／--limit-vol N）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 主题词索引门禁（簇B；替代 audit_keyword_index.py；--check/--list/--selftest）
    AuditKeywordIndex {
        /// 子命令与其参数（原样透传：--check／--list／--selftest／--help）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 邮件素材审计 fix 判定原地应用（簇B；替代 apply_fixes.py；--dry-run/--selftest）
    ApplyFixes {
        /// 宿主相对路径与开关（原样透传：--dry-run／--selftest／--help／host...）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 大纲目录镜像全量再生与双射校验（簇B；替代 sync_outline_mirror.py；--check/--write/--list/--selftest）
    SyncOutlineMirror {
        /// 子命令与其参数（原样透传：--check／--write／--list／--selftest／--verbose／--root／--out）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 目录页 DATA 数据完整性审计（DATA 门禁；替代 audit_data_integrity.py；[index.html 路径]）
    AuditDataIntegrity {
        /// 参数（原样透传：[index.html 路径]）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 工程实践基线门禁（第二十九件；替代 audit_engineering_practice.py；--selftest／--list／--root）
    AuditEngineeringPractice {
        /// 参数（原样透传：--selftest／--list／--root <路径>）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 任务强制审计、复核与轮替门禁（第三十二件；替代 audit_task_lifecycle.py；--selftest／--list／--root）
    AuditTaskLifecycle {
        /// 参数（原样透传：--selftest／--list／--root <路径>）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 目录页结构静态自检门禁（第七件；替代 audit_index_structure.py；--path <文件>／--root）
    AuditIndexStructure {
        /// 参数（原样透传：--path <index.html>／--root）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 页面资产层完整性门禁（第九件；替代 audit_page_assets.py；--root <树根>／--selftest）
    AuditPageAssets {
        /// 参数（原样透传：--root <树根>／--selftest）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// outline.txt 第四级小节行合并器（ADR-0020 唯一写者；替代 merge_subsections.py；--check／--write／--vols／--strict／--selftest）
    MergeSubsections {
        /// 参数（原样透传：--root <大纲根>／--check／--write／--vols／--strict／--selftest）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 目录自检收口复核（A—J 十组；替代 tests/outline_selfcheck.py）
    OutlineSelfcheck {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 结构判据负向自检（第十二件；替代 tests/tri_structure_negtest.py）
    TriStructureNegtest {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 文件夹级数据库完整性复核（替代 audit_folder_db_integrity.py；--db／--all／--dry-run）
    AuditFolderDbIntegrity {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 目标注册表与漂移机制（替代 outline_registry.py；--write／--check／--sync／--selftest／--outline／--targets／--drift-dir）
    OutlineRegistry {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 大纲 claims 清单回映检查器（替代 oaa_remap_claims.py；--claims／--group／--root／--check／--write／--apply／--stamp／--report／--selftest）
    OaaRemapClaims {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// OAA 批次收口对账门禁（第三十件；替代 audit_oaa_batch.py；S1–S7／--reconcile-ledger／--selftest）
    AuditOaaBatch {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 入纲写入器（ADR-0010 执行件；替代 outline_writer.py；--write／--check-only／--selftest 等）
    OutlineWriter {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// TUHS Wiki 独立 SQL 复核器（替代 verify_tuhs_wiki_sql.py；--db／--root／--round／--offline／--selftest）
    VerifyTuhsWikiSql {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// TUHS Wiki 史料库 V1–V12 验证器（替代 verify_tuhs_wiki.py；--db／--root／--round／--sample／--skip-network／--selftest）
    VerifyTuhsWiki {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 章节关键词库同步器（替代 sync_chapter_keywords.py；--check／--write／--list／--selftest）
    SyncChapterKeywords {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 判定 JSONL 批量登记进 processed.jsonl（替代 oaa_register.py；<judgement.jsonl>... [--ledger 台账名] [--dry-run] [--selftest]）
    OaaRegister {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 大纲邮件素材审计·后验门禁（替代 oaa_verify.py；G1–G6／--selftest）
    OaaVerify {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// mail2d 已读区间台账生成器（替代 mail2d_build_read_ledger.py；--append／--ledger／--catalog／--maildir／--selftest）
    BuildReadLedger {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// TUHS Wiki 抓取器（替代 tuhs_wiki_crawl.py；完整抓取面移植中，当前 --selftest）
    TuhsWikiCrawl {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 目录页服务器契约门禁（第十一件；替代 audit_server_contract.py；--port／--base／--selftest／--keep／--record）
    #[command(disable_help_flag = true)]
    AuditServerContract {
        /// 参数（原样透传）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 小节标题一致性与证据完整性门禁（第三十九件；替代 audit_title_consistency.py；--root／--json／--json-out／--selftest）
    AuditTitleConsistency {
        /// 参数（原样透传：--root <仓库根>／--json／--json-out <路径>／--selftest／--check）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 大纲落地一致性门禁 L1–L19（第三十七件；替代 audit_outline_landing.py；--root／--map／--json／--selftest）
    AuditOutlineLanding {
        /// 大纲根（默认 <仓库根>/05-卷册大纲；本地参数遮蔽全局 --root，保持原脚本 CLI 语义）
        #[arg(long)]
        root: Option<PathBuf>,
        /// 参数（原样透传：--map <映射层>／--json／--selftest／--check）
        #[arg(allow_hyphen_values = true, num_args = 0..)]
        args: Vec<String>,
    },
    /// 源字符守卫：BOM／直角引号／全角空格／TAB／U+FFFD（替代 guard_source_chars.py；默认只读）
    GuardSourceChars {
        /// 把直角引号归一为中文弯引号（唯一写操作）
        #[arg(long)]
        fix: bool,
        /// 跑内置自检夹具（正负例）
        #[arg(long)]
        selftest: bool,
    },
    /// 长线任务总表：派生／校验／刷新登记表机读块（替代 _longline_status.py）
    LonglineStatus {
        /// 追加各线自带只读状态命令
        #[arg(long)]
        deep: bool,
        /// 同结构 JSON 输出
        #[arg(long)]
        json: bool,
        /// 打印可粘贴进登记表的机读块
        #[arg(long = "emit-block")]
        emit_block: bool,
        /// 仅刷新登记表内机读块（唯一写操作）
        #[arg(long = "write-block")]
        write_block: bool,
        /// 与登记表内嵌块比对，exit 1=不一致
        #[arg(long)]
        check: bool,
        /// 全项目总进度（分档口径）
        #[arg(long)]
        progress: bool,
        /// 机读块生成时间允许的最大天数
        #[arg(long = "max-age-days", default_value_t = 7)]
        max_age_days: i64,
    },
}

pub(crate) fn baseline_version(root: &std::path::Path) -> Result<String> {
    let text = fs::read_to_string(paths::baseline_path(root))?;
    text.lines()
        .find_map(|l| l.trim().strip_prefix("版本锁定：duckdb=="))
        .map(|s| s.trim().to_string())
        .ok_or_else(|| anyhow::anyhow!("基线文件缺“版本锁定：duckdb==<版本>”行"))
}

fn run(cli: Cli) -> Result<ExitCode> {
    let root = paths::find_root(cli.root)?;
    match cli.cmd {
        Cmd::Version { strict } => {
            let expected = baseline_version(&root)?;
            let actual = duck::cli_version()?;
            if actual == expected {
                println!("duckdb CLI {}（基线 {}）", actual, expected);
                Ok(ExitCode::SUCCESS)
            } else if strict {
                eprintln!("[FAIL] DuckDB CLI {} ≠ 基线 {}", actual, expected);
                Ok(ExitCode::from(2))
            } else {
                println!(
                    "[WARN] DuckDB CLI {} ≠ 基线 {}（--strict 时退出码 2）",
                    actual, expected
                );
                Ok(ExitCode::SUCCESS)
            }
        }
        Cmd::Registry { write } => {
            registry::run(&root, write)?;
            Ok(ExitCode::SUCCESS)
        }
        Cmd::Audit { what, db, json } => {
            // 写库门禁沿用“启动即校验版本”规则：不一致退出码 2，拒绝出 PASS。
            if matches!(
                what,
                What::Guard
                    | What::GuardWrite
                    | What::GuardReset
                    | What::GuardAll
                    | What::GuardPath
            ) {
                let expected = baseline_version(&root)?;
                let actual = duck::cli_version()?;
                if actual != expected {
                    eprintln!(
                        "[FAIL] DuckDB CLI {actual} ≠ 基线 {expected}；写库门禁拒绝运行（退出码 2）"
                    );
                    return Ok(ExitCode::from(2));
                }
            }
            let code = audit::run(&root, what, db.as_deref(), json)?;
            Ok(ExitCode::from(code as u8))
        }
        Cmd::Anchors { outline, db } => {
            let code = anchors::run(&root, outline.as_deref(), db.as_deref())?;
            Ok(ExitCode::from(code as u8))
        }
        Cmd::EvidenceLabels { verbose } => {
            let code = evidence_labels::run(&root, verbose)?;
            Ok(ExitCode::from(code as u8))
        }
        Cmd::PersonBio => {
            let code = person_bio::run(&root)?;
            Ok(ExitCode::from(code as u8))
        }
        Cmd::DbReport { skip_version_check } => {
            let code = db_report::run(&root, skip_version_check)?;
            Ok(ExitCode::from(code as u8))
        }
        Cmd::Provenance {
            db,
            cutoff,
            selftest,
        } => {
            let code = provenance::run(&root, db.as_deref(), cutoff.as_deref(), selftest)?;
            Ok(ExitCode::from(code as u8))
        }
        Cmd::Contract { db, all, write } => {
            contract::run(&root, db.as_deref(), all, write)?;
            Ok(ExitCode::SUCCESS)
        }
        Cmd::Backup {
            all,
            db,
            prune_only,
            list,
        } => {
            backup::run(
                &root,
                backup::BackupArgs {
                    all,
                    db,
                    prune_only,
                    list,
                },
            )?;
            Ok(ExitCode::SUCCESS)
        }
        Cmd::BackupOutline {
            backup,
            prune_only,
            list,
        } => {
            backup_outline::run(
                &root,
                backup_outline::OutlineArgs {
                    backup,
                    prune_only,
                    list,
                },
            )?;
            Ok(ExitCode::SUCCESS)
        }
        Cmd::BackupAudit {
            stale_hours,
            window_hours,
            json,
        } => backup_audit::run(
            &root,
            backup_audit::AuditArgs {
                stale_hours,
                window_hours,
                json,
            },
        ),
        Cmd::Migrate {
            db,
            direction,
            apply,
        } => {
            migrate::run(&root, &db, &direction, apply)?;
            Ok(ExitCode::SUCCESS)
        }
        Cmd::Lock { args } => {
            let code = lock::run(&args)?;
            Ok(ExitCode::from(code as u8))
        }
        Cmd::Raw { cmd } => {
            raw::run(&root, cmd)?;
            Ok(ExitCode::SUCCESS)
        }
        Cmd::Cache { cmd } => {
            let code = cache::run(&root, cmd)?;
            Ok(ExitCode::from(code as u8))
        }
        Cmd::Gc { apply } => {
            let code = gc::run(&root, apply)?;
            Ok(ExitCode::from(code as u8))
        }
        Cmd::VerifyDb { db, list } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(d) = db {
                a.push("--db".to_string());
                a.push(d);
            }
            if list {
                a.push("--list".to_string());
            }
            db_tools::verify(&root, &a)
        }
        Cmd::Optimize { db } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(d) = db {
                a.push("--db".to_string());
                a.push(d);
            }
            db_tools::optimize(&root, &a)
        }
        Cmd::Cleanup {
            execute,
            sample_only,
            selftest,
            db,
        } => {
            let mut a: Vec<String> = Vec::new();
            if execute {
                a.push("--execute".to_string());
            }
            if sample_only {
                a.push("--sample-only".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            if let Some(d) = db {
                a.push("--db".to_string());
                a.push(d);
            }
            cleanup::run(&root, &a)
        }
        Cmd::FillFulltext {
            dry_run,
            limit,
            db,
            timeout,
            resolve_root,
        } => {
            let mut a: Vec<String> = Vec::new();
            if dry_run {
                a.push("--dry-run".to_string());
            }
            a.push("--limit".to_string());
            a.push(limit.to_string());
            a.push("--timeout".to_string());
            a.push(timeout.to_string());
            if let Some(d) = db {
                a.push("--db".to_string());
                a.push(d);
            }
            if let Some(r) = resolve_root {
                a.push("--resolve-root".to_string());
                a.push(r);
            }
            fill_fulltext::run(&root, &a)
        }
        Cmd::WalClean { apply } => {
            let mut a = vec!["--root".to_string(), root.display().to_string()];
            if apply {
                a.push("--apply".to_string());
            }
            wal_clean::run(&a)
        }
        Cmd::ClaimLink { args } => claim_link::run(&root, &args),
        Cmd::AuditLinkCoverage { args } => audit_link_coverage::run(&root, &args),
        Cmd::Fill { args } => fill::run(&root, &args),
        Cmd::ExportCatalog { check } => export_catalog::run(&root, check),
        Cmd::IngestAll {
            dry_run,
            limit,
            db,
            base_dir,
            resolve_root,
        } => {
            let mut a: Vec<String> = Vec::new();
            if dry_run {
                a.push("--dry-run".to_string());
            }
            a.push("--limit".to_string());
            a.push(limit.to_string());
            if let Some(d) = db {
                a.push("--db".to_string());
                a.push(d);
            }
            if let Some(b) = base_dir {
                a.push("--base-dir".to_string());
                a.push(b);
            }
            if let Some(r) = resolve_root {
                a.push("--resolve-root".to_string());
                a.push(r);
            }
            ingest_all::run(&root, &a)
        }
        Cmd::FixtureCheck {
            tests_dir,
            outline,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(t) = tests_dir {
                a.push("--tests-dir".to_string());
                a.push(t);
            }
            if let Some(o) = outline {
                a.push("--outline".to_string());
                a.push(o);
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            fixture_check::run(&root, &a)
        }
        Cmd::AuditSupplementChain {
            check,
            selftest,
            vol,
            json,
        } => {
            let mut a: Vec<String> = Vec::new();
            if check {
                a.push("--check".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            if let Some(v) = vol {
                a.push("--vol".to_string());
                a.push(v);
            }
            if json {
                a.push("--json".to_string());
            }
            audit_supplement_chain::run(&root, &a)
        }
        Cmd::AuditMail2dBatch {
            tag,
            spec,
            candidates,
            narr,
            claim_map,
            db,
            srcdb,
            sampled,
            narr_min,
            narr_max,
            no_narr_semantics,
            reject_synthetic,
            outline_hosts,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            let push_opt = |a: &mut Vec<String>, flag: &str, v: &Option<String>| {
                if let Some(v) = v {
                    a.push(flag.to_string());
                    a.push(v.clone());
                }
            };
            push_opt(&mut a, "--tag", &tag);
            push_opt(&mut a, "--spec", &spec);
            push_opt(&mut a, "--candidates", &candidates);
            push_opt(&mut a, "--narr", &narr);
            push_opt(&mut a, "--claim-map", &claim_map);
            push_opt(&mut a, "--db", &db);
            push_opt(&mut a, "--srcdb", &srcdb);
            if sampled {
                a.push("--sampled".to_string());
            }
            if let Some(n) = narr_min {
                a.push("--narr-min".to_string());
                a.push(n.to_string());
            }
            if let Some(n) = narr_max {
                a.push("--narr-max".to_string());
                a.push(n.to_string());
            }
            if no_narr_semantics {
                a.push("--no-narr-semantics".to_string());
            }
            if reject_synthetic {
                a.push("--reject-synthetic".to_string());
            }
            for h in &outline_hosts {
                a.push("--outline-host".to_string());
                a.push(h.clone());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            audit_mail2d_batch::run(&root, &a)
        }
        Cmd::MdQuoteGlyphs { selftest, json } => {
            let mut a: Vec<String> = Vec::new();
            if selftest {
                a.push("--selftest".to_string());
            }
            if json {
                a.push("--json".to_string());
            }
            md_quote_glyphs::run(&root, &a)
        }
        Cmd::MdBoldSpacing {
            scan_root,
            all,
            json,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(r) = scan_root {
                a.push("--root".to_string());
                a.push(r);
            }
            if all {
                a.push("--all".to_string());
            }
            if json {
                a.push("--json".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            md_bold_spacing::run(&root, &a)
        }
        Cmd::ScanInvisible { selftest } => {
            let mut a: Vec<String> = Vec::new();
            if selftest {
                a.push("--selftest".to_string());
            }
            scan_invisible::run(&root, &a)
        }
        Cmd::AuditRenumberGuard { renamed, selftest } => {
            let mut a: Vec<String> = Vec::new();
            for spec in &renamed {
                a.push("--renamed".to_string());
                a.push(spec.clone());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            renumber_guard::run(&root, &a)
        }
        Cmd::AuditNoteXref { list, selftest } => {
            let mut a: Vec<String> = Vec::new();
            if list {
                a.push("--list".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            note_xref::run(&root, &a)
        }
        Cmd::AuditAnchorPairOrder {
            scan_root,
            check,
            csv,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(r) = scan_root {
                a.push("--root".to_string());
                a.push(r);
            }
            if check {
                a.push("--check".to_string());
            }
            if let Some(c) = csv {
                a.push("--csv".to_string());
                a.push(c);
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            let default_root = root.join("05-卷册大纲");
            anchor_pair_order::run(&root, &a, &default_root)
        }
        Cmd::AuditSubsectionDesign {
            scan_root,
            map,
            check,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(r) = scan_root {
                a.push("--scan-root".to_string());
                a.push(r);
            }
            if let Some(m) = map {
                a.push("--map".to_string());
                a.push(m);
            }
            if check {
                a.push("--check".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            subsection_design::run(&root, &a)
        }
        Cmd::AuditAnchorPairs {
            scan_root,
            check,
            json,
            csv,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(r) = scan_root {
                a.push("--root".to_string());
                a.push(r);
            }
            if check {
                a.push("--check".to_string());
            }
            if let Some(j) = json {
                a.push("--json".to_string());
                a.push(j);
            }
            if let Some(c) = csv {
                a.push("--csv".to_string());
                a.push(c);
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            let default_root = root.join("05-卷册大纲");
            anchor_pairs::run(&root, &a, &default_root)
        }
        Cmd::XrefAudit { file, selftest } => xref_audit::run(&root, file.as_deref(), selftest),
        Cmd::SyncBaseline {
            check,
            sync,
            list,
            selftest,
            verbose,
        } => {
            let mut a: Vec<String> = Vec::new();
            if check {
                a.push("--check".to_string());
            }
            if sync {
                a.push("--sync".to_string());
            }
            if list {
                a.push("--list".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            if verbose {
                a.push("--verbose".to_string());
            }
            sync_baseline::run(&root, &a)
        }
        Cmd::AuditTagLedger {
            check,
            dump,
            list,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if check {
                a.push("--check".to_string());
            }
            if dump {
                a.push("--dump".to_string());
            }
            if list {
                a.push("--list".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            tag_ledger::run(&root, &a)
        }
        Cmd::AuditGateRegistry { list, selftest } => {
            let mut a: Vec<String> = Vec::new();
            if list {
                a.push("--list".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            gate_registry::run_cli(&root, &a)
        }
        Cmd::AuditSpecPairing {
            check,
            list,
            scan_root,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if check {
                a.push("--check".to_string());
            }
            if list {
                a.push("--list".to_string());
            }
            if let Some(r) = scan_root {
                a.push("--root".to_string());
                a.push(r);
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            spec_pairing::run(&root, &a)
        }
        Cmd::AuditToolRegistry {
            check,
            scan_root,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if check {
                a.push("--check".to_string());
            }
            if let Some(r) = scan_root {
                a.push("--root".to_string());
                a.push(r);
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            tool_registry::run_cli(&root, &a)
        }
        Cmd::AuditRuleDup {
            list,
            scan_root,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if list {
                a.push("--list".to_string());
            }
            if let Some(r) = scan_root {
                a.push("--root".to_string());
                a.push(r);
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            rule_dup::run(&root, &a)
        }
        Cmd::AuditProofreadForms {
            scan_root,
            all,
            json,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(r) = scan_root {
                a.push("--root".to_string());
                a.push(r);
            }
            if all {
                a.push("--all".to_string());
            }
            if json {
                a.push("--json".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            proofread_forms::run(&root, &a)
        }
        Cmd::AuditRuleModality {
            all,
            diff,
            selftest,
        } => rule_modality::run(&root, all, diff.as_deref(), selftest),
        Cmd::AuditOutlineDup {
            scan_root,
            csv,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(r) = scan_root {
                a.push("--root".to_string());
                a.push(r);
            }
            if let Some(c) = csv {
                a.push("--csv".to_string());
                a.push(c);
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            outline_dup::run(&root, &a)
        }
        Cmd::AuditSilentLossGuard {
            early,
            outline,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(e) = early {
                a.push("--early".to_string());
                a.push(e);
            }
            if let Some(o) = outline {
                a.push("--outline".to_string());
                a.push(o);
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            silent_loss_guard::run(&root, &a)
        }
        Cmd::AuditSequenceContinuity { file, selftest } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(f) = file {
                a.push("--file".to_string());
                a.push(f);
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            sequence_continuity::run(&root, &a)
        }
        Cmd::AuditPageVersionBump { selftest } => {
            let mut a: Vec<String> = Vec::new();
            if selftest {
                a.push("--selftest".to_string());
            }
            page_version_bump::run(&root, &a)
        }
        Cmd::AuditPageBudget { selftest } => {
            let mut a: Vec<String> = Vec::new();
            if selftest {
                a.push("--selftest".to_string());
            }
            page_budget::run_cli(&root, &a)
        }
        Cmd::AuditDiskTerminology {
            list,
            selftest,
            fix,
            scan_root,
        } => {
            let mut a: Vec<String> = Vec::new();
            if list {
                a.push("--list".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            if fix {
                a.push("--fix".to_string());
            }
            if let Some(r) = scan_root {
                a.push("--root".to_string());
                a.push(r);
            }
            disk_terminology::run_cli(&root, &a)
        }
        Cmd::AuditMirrorIngest {
            list,
            check,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if list {
                a.push("--list".to_string());
            }
            if check {
                a.push("--check".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            mirror_ingest::run(&root, &a)
        }
        Cmd::AuditJsBlockscope { selftest } => {
            let mut a: Vec<String> = Vec::new();
            if selftest {
                a.push("--selftest".to_string());
            }
            js_blockscope::run(&root, &a)
        }
        Cmd::AuditSidecarBackup {
            scan_root,
            selftest,
            json,
            quiet,
            limit,
            dump,
        } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(r) = scan_root {
                a.push("--root".to_string());
                a.push(r);
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            if json {
                a.push("--json".to_string());
            }
            if quiet {
                a.push("--quiet".to_string());
            }
            a.push("--limit".to_string());
            a.push(limit.to_string());
            if let Some(d) = dump {
                a.push("--dump".to_string());
                a.push(d);
            }
            sidecar_backup::run(&root, &a)
        }
        Cmd::AuditTempResidue {
            scope,
            limit,
            json,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(v) = scope {
                a.push("--scope".to_string());
                a.push(v);
            }
            if let Some(v) = limit {
                a.push("--limit".to_string());
                a.push(v);
            }
            if json {
                a.push("--json".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            temp_residue::run(&root, &a)
        }
        Cmd::AuditTitleTermForms { selftest } => {
            let mut a: Vec<String> = Vec::new();
            if selftest {
                a.push("--selftest".to_string());
            }
            audit_title_term_forms::run(&root, &a)
        }
        Cmd::PremergeKeyguard { scan_root, vol } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(r) = scan_root {
                a.push("--root".to_string());
                a.push(r);
            }
            if let Some(v) = vol {
                a.push("--vol".to_string());
                a.push(v);
            }
            premerge_keyguard::run(&root, &a)
        }
        Cmd::AuditMarkdownLint {
            list,
            all,
            allow_version,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if list {
                a.push("--list".to_string());
            }
            if all {
                a.push("--all".to_string());
            }
            if allow_version {
                a.push("--allow-version".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            audit_markdown_lint::run(&root, &a)
        }
        Cmd::AuditMemory {
            dir,
            archive,
            hot_hours,
            max_desc,
            list,
            json,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if let Some(v) = dir {
                a.push("--dir".to_string());
                a.push(v);
            }
            if let Some(v) = archive {
                a.push("--archive".to_string());
                a.push(v);
            }
            if let Some(v) = hot_hours {
                a.push("--hot-hours".to_string());
                a.push(v.to_string());
            }
            if let Some(v) = max_desc {
                a.push("--max-desc".to_string());
                a.push(v.to_string());
            }
            if list {
                a.push("--list".to_string());
            }
            if json {
                a.push("--json".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            audit_memory::run(&root, &a)
        }
        Cmd::AuditRustUnsafe {
            check,
            list,
            json,
            selftest,
        } => {
            let mut a: Vec<String> = Vec::new();
            if check {
                a.push("--check".to_string());
            }
            if list {
                a.push("--list".to_string());
            }
            if json {
                a.push("--json".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            audit_rust_unsafe::run(&root, &a)
        }
        Cmd::AuditTaskSpecBinding { selftest } => {
            let mut a: Vec<String> = Vec::new();
            if selftest {
                a.push("--selftest".to_string());
            }
            task_spec_binding::run(&root, &a)
        }
        Cmd::RotateGuardState { args } => rotate_guard_state::run(&root, &args),
        Cmd::AuditA11y { args } => audit_a11y::run(&root, &args),
        Cmd::RunGateMatrix { args } => run_gate_matrix::run(&root, &args),
        Cmd::Embed { args } => embed::run(&root, &args),
        Cmd::AssembleIndex { args } => assemble_index::run(&root, &args),
        Cmd::BuildThemeIndex { args } => build_theme_index::run(&root, &args),
        Cmd::BuildZola { args } => build_zola::run(&root, &args).map(ExitCode::from),
        Cmd::AuditKeywordIndex { args } => audit_keyword_index::run(&root, &args),
        Cmd::ApplyFixes { args } => apply_fixes::run(&root, &args),
        Cmd::SyncOutlineMirror { args } => sync_outline_mirror::run(&root, &args),
        Cmd::AuditDataIntegrity { args } => audit_data_integrity::run(&root, &args),
        Cmd::AuditEngineeringPractice { args } => audit_engineering_practice::run(&root, &args),
        Cmd::AuditTaskLifecycle { args } => audit_task_lifecycle::run(&root, &args),
        Cmd::AuditTitleConsistency { args } => audit_title_consistency::run(&root, &args),
        Cmd::AuditIndexStructure { args } => audit_index_structure::run(&root, &args),
        Cmd::AuditPageAssets { args } => audit_page_assets::run(&root, &args),
        Cmd::AuditServerContract { args } => audit_server_contract::run(&root, &args),
        Cmd::ServeIndex {
            root: sroot,
            port,
            bind,
            pidfile,
            no_pidfile,
            selftest,
        } => serve_index::run(&serve_index::Args {
            root: sroot,
            port,
            bind,
            pidfile,
            no_pidfile,
            selftest,
        })
        .map(ExitCode::from),
        Cmd::MergeSubsections { args } => merge_subsections::run(&root, &args),
        Cmd::OutlineSelfcheck { args } => outline_selfcheck::run(&root, &args),
        Cmd::TriStructureNegtest { args } => tri_structure_negtest::run(&root, &args),
        Cmd::SyncChapterKeywords { args } => sync_chapter_keywords::run(&root, &args),
        Cmd::TuhsWikiCrawl { args } => tuhs_wiki_crawl::run(&root, &args),
        Cmd::VerifyTuhsWikiSql { args } => verify_tuhs_wiki_sql::run(&root, &args),
        Cmd::VerifyTuhsWiki { args } => verify_tuhs_wiki::run(&root, &args),
        Cmd::OutlineRegistry { args } => outline_registry::run(&root, &args),
        Cmd::OaaRemapClaims { args } => oaa_remap_claims::run(&root, &args),
        Cmd::OaaRegister { args } => oaa_register::run(&root, &args),
        Cmd::OaaVerify { args } => oaa_verify::run(&root, &args),
        Cmd::BuildReadLedger { args } => mail2d_build_read_ledger::run(&root, &args),
        Cmd::OutlineWriter { args } => outline_writer::run(&root, &args),
        Cmd::AuditFolderDbIntegrity { args } => audit_folder_db_integrity::run(&root, &args),
        Cmd::AuditOaaBatch { args } => audit_oaa_batch::run(&root, &args),
        Cmd::AuditOutlineLanding { root: oroot, args } => {
            let mut passthrough = args;
            if let Some(p) = oroot {
                passthrough.insert(0, p.to_string_lossy().to_string());
                passthrough.insert(0, "--root".to_string());
            }
            audit_outline_landing::run(&root, &passthrough)
        }
        Cmd::GuardSourceChars { fix, selftest } => {
            let mut a: Vec<String> = Vec::new();
            if fix {
                a.push("--fix".to_string());
            }
            if selftest {
                a.push("--selftest".to_string());
            }
            guard_source_chars::run(&root, &a)
        }
        Cmd::LonglineStatus {
            deep,
            json,
            emit_block,
            write_block,
            check,
            progress,
            max_age_days,
        } => longline_status::run(
            &root,
            longline_status::Args {
                deep,
                json,
                emit_block,
                write_block,
                check,
                progress,
                max_age_days,
            },
        ),
    }
}

pub fn entry() -> ExitCode {
    // debug 构建主线程栈（Windows 默认 1MB，`RUST_MIN_STACK` 不改主线程）在 clap 大 `Cli`
    // 解析树等路径上会溢出——release 优化虽可容纳，但 debug 运行／`cargo run`／真机调试一律
    // 不可用。将 parse+run 置于放大栈（512MB）的工作线程，debug/release 均稳健；clap 的
    // `--help`／解析错误经 `process::exit` 直接终止进程，不受线程边界影响。
    // `audit-outline-landing` 的 `--root` 语义是大纲根（默认 `<仓库根>/05-卷册大纲`），
    // 与全局 `--root`（仓库根）同名，全局参数会先被 clap 吃掉。此处先从 argv 剥离该子命令
    // 之后的 `--root`／`--root=`，解析后回填本地参数，保持原脚本 CLI 语义。
    let mut argv: Vec<std::ffi::OsString> = std::env::args_os().collect();
    let mut outline_root: Option<std::path::PathBuf> = None;
    if let Some(pos) = argv.iter().position(|a| {
        a == "audit-outline-landing"
            || a == "audit-title-consistency"
            || a == "audit-page-assets"
            || a == "merge-subsections"
            || a == "oaa-remap-claims"
            || a == "outline-writer"
    }) {
        let mut i = pos + 1;
        while i < argv.len() {
            let arg = argv[i].to_string_lossy().to_string();
            if arg == "--root" && i + 1 < argv.len() {
                outline_root = Some(std::path::PathBuf::from(argv.remove(i + 1)));
                argv.remove(i);
                continue;
            }
            if let Some(v) = arg.strip_prefix("--root=") {
                outline_root = Some(std::path::PathBuf::from(v));
                argv.remove(i);
                continue;
            }
            i += 1;
        }
    }
    let handle = std::thread::Builder::new()
        .stack_size(512 * 1024 * 1024)
        .spawn(move || {
            let mut cli = Cli::parse_from(argv);
            if let Cmd::AuditOutlineLanding { root, .. } = &mut cli.cmd {
                if root.is_none() {
                    *root = outline_root.clone();
                }
            }
            if let Cmd::AuditTitleConsistency { args } = &mut cli.cmd {
                if let Some(ref p) = outline_root {
                    args.insert(0, p.to_string_lossy().to_string());
                    args.insert(0, "--root".to_string());
                }
            }
            if let Cmd::AuditPageAssets { args } = &mut cli.cmd {
                if let Some(ref p) = outline_root {
                    args.insert(0, p.to_string_lossy().to_string());
                    args.insert(0, "--root".to_string());
                }
            }
            if let Cmd::MergeSubsections { args } = &mut cli.cmd {
                if let Some(ref p) = outline_root {
                    args.insert(0, p.to_string_lossy().to_string());
                    args.insert(0, "--root".to_string());
                }
            }
            if let Cmd::OaaRemapClaims { args } = &mut cli.cmd {
                if let Some(ref p) = outline_root {
                    args.insert(0, p.to_string_lossy().to_string());
                    args.insert(0, "--root".to_string());
                }
            }
            if let Cmd::OutlineWriter { args } = &mut cli.cmd {
                if let Some(ref p) = outline_root {
                    args.insert(0, p.to_string_lossy().to_string());
                    args.insert(0, "--root".to_string());
                }
            }
            run(cli)
        })
        .expect("spawn dbtool worker thread");
    match handle.join() {
        Ok(Ok(code)) => code,
        Ok(Err(e)) => {
            eprintln!("[FAIL] {e:#}");
            ExitCode::from(2)
        }
        Err(_) => {
            eprintln!("[FAIL] worker thread panicked");
            ExitCode::from(2)
        }
    }
}
