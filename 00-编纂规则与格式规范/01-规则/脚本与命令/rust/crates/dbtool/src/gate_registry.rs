//! `dbtool audit-gate-registry` —— 第十六件：门禁体系元门禁
//! （替代 `audit_gate_registry.py`；只读）。
//!
//! R1 登记脚本全部存在；R2 登记 `.py` 可编译；R3 脚本目录 `audit_*.py` 全部已登记；
//! R4 每个固定脚本被规则／索引文档引用；R5 标记 `in_tests_readme` 者出现在
//! `tests/README.md`；R6 无自检且未挂 TD-030 债务即 FAIL；R7 仅报告；
//! R8 每件有合法 G0—G5 阶段、无悬空键、无非法值。
//!
//! 退出码：0＝FAIL 0；1＝有 FAIL；2＝依赖路径缺失。
//! `--list` 打印登记表；`--selftest` 造 R1／R3／R8 缺陷三类，须同时命中。
//!
//! 已知差异：R2 以 `python -m py_compile`（`PYTHONPYCACHEPREFIX` 指向临时目录）
//! 作语法检查（剩余 Python 脚本的过渡依赖）；失败时错误首行格式与 Python
//! `PyCompileError` 不同，仅在失败披露时可见。

use anyhow::Result;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};
use std::sync::atomic::{AtomicUsize, Ordering};

const CMD_REL: &str = "00-编纂规则与格式规范/01-规则/脚本与命令";
const TESTS_REL: &str = "05-卷册大纲/目录/tests";
const ALL_STAGES: [&str; 6] = ["G0", "G1", "G2", "G3", "G4", "G5"];

#[allow(dead_code)]
struct Entry {
    no: &'static str,
    script: &'static str,
    kind: &'static str,
    object: &'static str,
    trigger: &'static str,
    selftest: Option<&'static str>,
    in_tests_readme: bool,
}

const REGISTRY: &[Entry] = &[
    Entry {
        no: "第一件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_data_integrity.rs",
        kind: "门禁",
        object: "目录页 DATA 段",
        trigger: "改 DATA 段后",
        selftest: Some("--selftest"),
        in_tests_readme: true,
    },
    Entry {
        no: "第二件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/sync_baseline.rs",
        kind: "门禁",
        object: "口径声明（05-卷册大纲/目录/*.md + AGENTS.md + 规则目录）",
        trigger: "目录页结构或计数变动后",
        selftest: Some("--check"),
        in_tests_readme: false,
    },
    Entry {
        no: "第三件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/sequence_continuity.rs",
        kind: "门禁",
        object: "节号／章号连续性 + 述评恒末",
        trigger: "结构变动后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第四件",
        script: "05-卷册大纲/目录/tests/visual_regression.mjs",
        kind: "浏览器套件",
        object: "目录页视觉几何与功能（21 项）",
        trigger: "改装配源后",
        selftest: Some("--selftest"),
        in_tests_readme: true,
    },
    Entry {
        no: "第五件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/xref_audit.rs",
        kind: "门禁",
        object: "分工注交叉引用悬空",
        trigger: "结构重编号后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第六件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/evidence_labels.rs",
        kind: "门禁（2026-12-02 Rust 化，原 audit_evidence_level_labels.py 退役）",
        object: "dbtool evidence-labels：大纲注入块证据等级 vs claim.evidence_level 真值",
        trigger: "向 05-卷册大纲 写回带等级块后",
        selftest: Some("cargo test"),
        in_tests_readme: false,
    },
    Entry {
        no: "第七件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_index_structure.rs",
        kind: "门禁",
        object: "目录页结构静态自检 A/A2/B–O",
        trigger: "目录页结构变动后",
        selftest: Some("--selftest"),
        in_tests_readme: true,
    },
    Entry {
        no: "第八件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/assemble_index.rs",
        kind: "装配器/门禁（Rust；2026-12-05 簇A Rust 化，原 assemble_index.py 退役）",
        object: "四层装配漂移（逐字节）",
        trigger: "改任一装配源后",
        selftest: Some("--check"),
        in_tests_readme: true,
    },
    Entry {
        no: "第九件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_page_assets.rs",
        kind: "门禁",
        object: "页面资产层（字体子集／品牌件／自包含／夹具）",
        trigger: "改装配源或字体子集后",
        selftest: Some("--selftest"),
        in_tests_readme: true,
    },
    Entry {
        no: "第十件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_markdown_lint.rs",
        kind: "门禁（文档格式类，独立计数）",
        object: "活动 .md 文件格式",
        trigger: "改闸面内 .md 后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第十一件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_server_contract.rs",
        kind: "门禁（服务器，独立计数）",
        object: "运行中的目录页服务器（8 项 HTTP 契约）",
        trigger: "改服务器脚本后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第十二件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/tri_structure_negtest.rs",
        kind: "负向自检",
        object: "第七件结构判据的有效性（九种缺陷副本）",
        trigger: "改第七件判据后",
        selftest: Some("--selftest"),
        in_tests_readme: true,
    },
    Entry {
        no: "第十三件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/fixture_check.rs",
        kind: "门禁（夹具新鲜度；2026-12-03 Rust 化，原 audit_fixture_freshness.py 默认面退役；H 线随 Task 8.2 归档）",
        object: "dbtool fixture-check：tests/*.mjs 写死值 vs 内容源派生值",
        trigger: "改内容源或夹具后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第十四件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/note_xref.rs",
        kind: "门禁（分工注四判据；2026-12-03 Rust 化，原 audit_note_xref.py 退役）",
        object: "dbtool audit-note-xref：卷/章/节题与分工注交叉引用的存在性（P1 引号节名＋P2 章号节号＋P4 ref 著录判 FAIL；P3 自指卷号列复核清单）",
        trigger: "改 outline.txt 分工注或卷/章/节号后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第十五件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/person_bio.rs",
        kind: "门禁（人物库语义完整性，独立计数；2026-12-02 Rust 化，原 audit_person_bio_integrity.py 退役）",
        object: "dbtool person-bio：cross_indexes.person_bio_research 全表四判据（sources/doubt_flags 合法 JSON、check_date、priority；存量 outline-legacy 行豁免记 INFO）",
        trigger: "人物库任何写入后（120 批 ★4 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第十七件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/renumber_guard.rs",
        kind: "门禁（改号同源守卫，独立计数；2026-12-03 Rust 化，原 audit_renumber_guard.py 退役）",
        object: "dbtool audit-renumber-guard：outline.txt 章节同源（静态）＋改号映射引用残留（--renamed）",
        trigger: "改章号/卷号或批量改号后（丁-1；87 号文 R-3 工程化）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第十八件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/page_version_bump.rs",
        kind: "门禁（版本号刷新兜底，独立计数）",
        object: "HEAD vs 工作区 index.html——口径/注数变化而版本号未刷新即 FAIL（正则兼容 X.Y.Z 旧形与 UTC+8 时间戳新形）",
        trigger: "每批收口（涉页面变更）后（2026-10-07 立，堵 116c 后执行缺口）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/page_budget.rs",
        kind: "门禁（目录页资源预算，ADR-0003 §13）",
        object: "index.html 行为层／CSS 扣字体 gzip 绝对档＋整页 raw／gzip 每小节归一档与硬顶",
        trigger: "改装配源／模板／行为层后（每批收口）；离线可跑",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第十九件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/anchors.rs",
        kind: "门禁（锚解析审计，独立计数；2026-12-02 Rust 化，原 audit_anchor_resolution.py 退役）",
        object: "dbtool anchors：outline.txt 三键位锚（mat N→SRC-mat:N／CL-RM→EV-RM／CL-N→claim_id）解析率≥95%；悬空逐条登记",
        trigger: "目录注新增 mat／CL 锚后（104 §2.1 ／ C-12·★56，2026-10-09 立；104“不可解析”结论已订正为查询格式错配）",
        selftest: Some("cargo test"),
        in_tests_readme: false,
    },
    Entry {
        no: "第二十件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/silent_loss_guard.rs",
        kind: "门禁（重构静默丢失守卫，独立计数）",
        object: "T1（2026-09-19 index.html.prebak）↔T3（现行 outline）三时点比对：曾为章、现行零承接且未豁免即 FAIL；豁免 35 条带去向北键防腐烂",
        trigger: "任一批次改 outline 章结构后（88 号文三时点比对法固化，C-12 批 T1.3 残余，2026-10-09 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "磁盘层·术语件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/disk_terminology.rs",
        kind: "门禁（磁盘层，独立计数）",
        object: "05-卷册大纲/ 在效面：T1 精确词“基础系统”命中=0；T2 .md（含 .md.<后缀>）含 CRLF/孤立 CR 的文件=0（按字节判，git 面因 autocrlf 隐形）",
        trigger: "任一批次改动 05-卷册大纲 后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第十六件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/gate_registry.rs",
        kind: "门禁（元门禁，独立计数）",
        object: "门禁体系自身：登记表 ↔ 磁盘 ↔ 规则文档三方一致",
        trigger: "新增/删除门禁脚本后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第二十一件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/outline_selfcheck.rs",
        kind: "自检（目录收口复核）",
        object: "目录结构独立复核（A–J：卷序 7 锚／口径四源／章节号／迁移留痕；锚点失效逐项自报不中断）",
        trigger: "目录批次收口后（另：改卷题后抽查；只读、秒级）",
        selftest: Some("--selftest"),
        in_tests_readme: true,
    },
    Entry {
        no: "第二十二件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_a11y.rs",
        kind: "门禁（浏览器；2026-12-04 Rust 化，原 audit_a11y.py 退役）",
        object: "目录页无障碍：axe 四组合扫描（critical/serious=0；moderate 记 INFO）＋exportMenu 键盘契约＋forced-colors/contrast/reduced-motion 三媒体分支非空转",
        trigger: "改装配源或模板后（常备，随批实跑）",
        selftest: Some("--selftest"),
        in_tests_readme: true,
    },
    Entry {
        no: "第二十三件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/js_blockscope.rs",
        kind: "门禁",
        object: "行为源块作用域逃逸：function 具名声明于普通块内且块外存在引用（严格模式 ReferenceError 风险；豁免＝同名多声明遮蔽／形参绑定）",
        trigger: "改 src/js 行为源或 doc.js 后（常备，随批实跑；wave5 H2 升格）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第二十四件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/md_quote_glyphs.rs",
        kind: "门禁（2026-12-03 Rust 化，原 audit_md_quote_glyphs.py 退役）",
        object: "全库 Markdown 直角引号清零（U+300C／U+300D／U+300E／U+300F／U+FF62／U+FF63 出现即 FAIL；弯引号净差仅 INFO 披露——批前既有失衡属 OCR 档案逐字保真面，另案）",
        trigger: "新增或改动任何 .md 后（常备，随批实跑；2026-10-17 全库转写批立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第二十五件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/mirror_ingest.rs",
        kind: "门禁（Git 入库白名单）",
        object: "05-卷册大纲/ 根级三件派生权威件（SUMMARY.md／chapter_keywords.json／theme_index.json）的跟踪与忽略状态：E1 存在／E2 `git ls-files --error-unmatch` 已跟踪／E3 `git check-ignore -v --no-index` 命中模式非否定式（`*.json` 全局忽略下的白名单豁免）／E4 不在 `git status --porcelain --ignored` 的 `!!` 清单（2026-10-21 镜像废除后改指根级）",
        trigger: "根级三件再生或提交前",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第二十六件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/sync_outline_mirror.rs",
        kind: "同步器/门禁",
        object: "大纲根级三件（SUMMARY 双射；主题索引委派 build_theme_index.rs，含 theme-index/4 与 theme-reverse/2）",
        trigger: "大纲结构变动后（批 8 / 后续重编号）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第二十七件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_keyword_index.rs",
        kind: "门禁",
        object: "主题词索引 A–G 七组：schema／覆盖双射／词质（3—6、元节 1—3、禁用词、中文、补位、单主题占比、零使用）／侧面／对齐码／反查一致／尺寸",
        trigger: "主题索引再生或大纲结构／题面变动后（常备，随批实跑；2026-10-21 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第二十八件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/md_bold_spacing.rs",
        kind: "门禁（2026-12-03 Rust 化，原 audit_md_bold_spacing.py 退役）",
        object: "dbtool md-bold-spacing：05-卷册大纲/ 树内 .md 加粗定界符外侧空格（T1 左边界／T2 右边界；段首行尾例外、P*/S* 标点豁免；畸形星号同修复器口径豁免）",
        trigger: "新增或改动 05-卷册大纲/ 树内 .md 后（常备，随批实跑；2026-10-21 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第二十九件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_engineering_practice.rs",
        kind: "门禁（工程实践基线，独立计数）",
        object: "ADR 必填字段／ADR 索引与编号／技术债字段／模板接线／规则登记／复审日期／意图确证接线",
        trigger: "新增或修改 ADR、技术债、工程实践规则或模板后；工程类批次收口（2026-10-22 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第三十件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_oaa_batch.rs",
        kind: "门禁（OAA 批次收口对账，独立计数）",
        object: "OAA 批次三面对账：分片↔判读（同名件／行数／key 集合／JSON 合法性与重复 key）↔ledger（key 总量与重复）",
        trigger: "每批 OAA 收口前（2026-10-22 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第三十一件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_mail2d_batch.rs",
        kind: "门禁（批次收口对账，独立计数）",
        object: "dbtool audit-mail2d-batch：mail2d 批次 spec↔候选↔叙述↔claim_map↔库／宿主 对账",
        trigger: "每批 mail2d 收口前",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第三十二件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_task_lifecycle.rs",
        kind: "门禁（任务强制审计、复核与轮替，独立计数）",
        object: "任务审计台账／复核台账／TG 缺口登记：L1 表头、L2 准入、L3 收口、L4 字段、L5 枚举、L6 唯一、L7 复核轮次与角色、L8 复核引用、L9 轮替阈值、L10 轮替双源、L11 接线、L12 理论适用性",
        trigger: "新任务开工前、任务收口前、每季度轮替检查（2026-10-22 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第三十三件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/anchor_pairs.rs",
        kind: "门禁（成对锚配平，独立计数）",
        object: "05-卷册大纲/ 树内 .md 注释锚多行感知配平：数据驱动家族模式 block（G1 全树 open==close）／begin_end（G2 全树 BEGIN==END，单标记豁免）／single（只判单标记）；T4 未闭合注释；文件级仅 INFO，ROW_MINE／DEEP_ANALYSIS 单锚豁免",
        trigger: "任一批次改动 05-卷册大纲 内容后；清理批次前后差分（2026-10-22 立，ADR-0011／TD-022）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第三十四件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/anchor_pair_order.rs",
        kind: "门禁（BEGIN/END 章内配对，独立计数）",
        object: "05-卷册大纲/ 树内 BEGIN/END 成对锚按**章**配对：排序键＝目录名／文件名节号数值序（禁相对路径字典序，`.10` 不得排在 `.9` 前）；形态覆盖 `FAM:BEGIN`／`FAM:END` 与中文 `FAM:开始`／`FAM:结束`；P1 孤儿 END／P2 未配 BEGIN／P4 未闭合注释；跨章配对拆记为一孤一未配；block 家族（含 close）交由第三十三件判平；ROW_MINE／DEEP_ANALYSIS 不参与",
        trigger: "任一批次改动 05-卷册大纲 的 BEGIN/END 标记后；大纲清理批次收口（2026-10-22 立，TD-022 裁定 6 复核）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第三十五件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/outline_dup.rs",
        kind: "门禁（大纲重复锚与重复块，独立计数）",
        object: "05-卷册大纲/ 树内 .md 重复结构：A 同一文件内同一 `ROW_MINE` 锚 ≥2 副本 FAIL（`DEEP_ANALYSIS` 单标记无唯一 ID 不参与）；B 同一文件同一小节内同锚且整块（锚行＋说明行＋正文，去尾部空行）逐字相同 FAIL；B2 同小节同锚但块内容不同仅 INFO（交人工）；C 跨文件同名锚仅 INFO 计数（各节独立引用同一史料属既有体例，P2／P3 已裁定不作删除）。判据源自 TD-023 去重线（920／247／32 三批处置后全树归零），2026-10-22 固化为常驻门禁以拦生成器等距批量追加复发",
        trigger: "任一批次改动 05-卷册大纲 内容后；入纲写入后；去重批次收口（2026-10-22 立，TD-023 收尾）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第三十六件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/sidecar_backup.rs",
        kind: "门禁（2026-12-03 Rust 化，原 audit_sidecar_backup.py 退役；旁路备份残留扫描，独立计数）",
        object: "全库旁路备份副本残留：命中族与 .gitignore 封禁段、git_commit_gate B5 同口径（.prebak*／.preback*／.pre／.pre-*／.pre_*／.bak*／-bak*／_bak*／.orig*／.rej／结尾 ~，及 prebak*／_bak* 备份目录下全部内容）；豁免仅 script/_bak/20261017/（AGENTS.md 记载的重写前全史备份镜像）与 12-数据库备份/ 内正式归档体（.tar.gz／.tgz／.parquet／.sql／.jsonl／.gz）；非正式命名的写前快照不豁免",
        trigger: "每批收口必跑（不涉改动亦跑）；旁路备份清扫批次收口（2026-10-23 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第三十七件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_outline_landing.rs",
        kind: "门禁（大纲落地一致性 L1–L19，独立计数）",
        object: "目录真值／映射台账／磁盘落点／派生件四者自洽：L1 落点层级守恒（2026-11-06 四级：卷/章/节/小节，ADR-0020）／L2 已确认映射落地／L3 落点无多余 .md／L4 H1 与路径一致／L5 旧三段号未决／L6 落点无重复内容／L7 SUMMARY 链接齐全／L8 主题索引口径／L9 落点编码／L10 无散件／L11 布局零漂移／L12 TARGET_LOST 挂账／L13 路径合规／L14 活动复合键唯一／L15 REMAP 挂账与后继／L16 旧二段号未决／L17 节占位互斥／L18 落点文件名 UTF-8 字节 ≤255／L19 小节三向双射（ADR-0020）；L2/L3/L5/L6/L7/L11/L12/L13/L15/L16 依赖 mapping.tsv 与 layout.tsv，缺失时标 SKIP 不计 FAIL；mapping 缺 status 列等表头违约 exit 2",
        trigger: "05-卷册大纲/ 内容落地、映射台账写入、targets.tsv／layout.tsv 再生、节级增删改号、迁移施工与收口批；Task 11 开工前与每卷迁移收口必跑（2026-10-23 立，TD-027 偿还）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第三十八件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/subsection_design.rs",
        kind: "门禁（小节设计台账一致性，独立计数）",
        object: "第四级小节设计链（ADR-0020，2026-11-06 Task 5.4a 立）：D1 `目录/data/outline.txt` 小节行 ↔ `映射/design/V{NN}.tsv` 台账双射（键＝卷,M,N,P；有行无账＝设计级、有账无行＝游离，均 FAIL）／D2 设计台账 ↔ 树内 `M.N.P-*.md` 双射（每小节必须有 .md，含空骨架；无设计级豁免）／L 有台账且树有落盘的卷须有 `approved/V{NN}.land.ok`（kind=landing）；零态（无小节行且无台账）各判据零工作集 PASS；design 台账表头缺必备列 exit 2。判据分工：题名形态／四源／证据／title.ok hash／例外归第三十九件；outline↔.md↔SUMMARY 三向归第三十七件 L19",
        trigger: "design 台账任何写入后；卷批冻结设计卡（Task 6.5／8.6）与落盘批准前后；outline 四级行合并后必跑（Task 5 起常备）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第三十九件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_title_consistency.rs",
        kind: "门禁（小节标题一致性与证据完整性，独立计数）",
        object: "`映射/title-design` 与 `title-evidence` 台账：A 台账结构（id 唯一／层级对位／order 连续／status 枚举）／B 形态 T1–T7（名词短语下限、禁日期起头、禁转述动词、禁纯版本号、禁工序词、长度 8—40、年代括注）／C 字符 C1–C6（中英空格、直角引号、ASCII 句读、控制字符、空白与不可见字符、Port 术语）／D 语义下限（thesis 非空、层级一致、同节字数极差 ≤14、例外登记）／E 证据齐（字段枚举、每标题有证、id 不悬空）／F 四源覆盖（计数一致、≥2 源、专名／标准号／年代题 ≥3 源、单源题为 0）／G 重复题（同节、同卷）／H 批准一致（title.ok hash、approvals 行、已批卷无 draft）／I 例外（id 在册、枚举）；零态（无 V*.tsv）标 N/A 并 PASS；表头违约 exit 2",
        trigger: "标题台账任何写入后；每卷标题批呈审前；全量标题线推进期（2026-10-29 立，Task 3A.3）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第四十件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/temp_residue.rs",
        kind: "门禁（临时文件残留；执行器 cleanup_temp.py 同件配套，2026-11-28 补实现偿还 TD 缺件）",
        object: "备份后缀族（.bak/.prebak/.orig/.rej/~ 等）／__pycache__/.pyc／错名目录（…/零宽/[MASKED]/[path]/前导._/尾部~）／任务临时目录（_audit_tmp/_tmp_*）／根目录物理条目与 root-manifest.tsv 双向核对（未登记或必需项缺失 FAIL，可选运行态缺失不报错；2026-12-21 010 批）／scope=all 时 script/ 总量不超 script-quota.txt 的 total_mb；scope=repo 扫 Git 跟踪树＋根清单，scope=all 含 script/_tmp/review_logs 与配额；零残留 PASS，检出即 FAIL 并指向 cleanup_temp --plan→ykla 审→--apply→--verify",
        trigger: "每批收口（常备，scope=repo）；script/ 本地清理批前后（scope=all）；根目录或 script 配额变更后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第四十一件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_title_term_forms.rs",
        kind: "门禁（题名术语形态，独立计数）",
        object: "`映射/title-design/*.tsv` 题名列＋论题列对照《小节建制与题名规则》§4.4 形态附表：官方名内部斜杠半角白名单（17 项：CP/M、Net/1、Net/2、System/360、VAX-11/750、TCP/IP、BSD/386、BSD/OS、GNU/Linux、GNU/kFreeBSD、Power 6/32、MI/MD、AIEE/IRE、Darwin/XNU、BSD/Mach、V6/PWB、macOS/Darwin）全库比对，全角变体出现即 FAIL；并列列举全角合法不拦；白名单外拉丁专名披露不拦；判据非空（白名单空 exit 2）",
        trigger: "标题台账任何写入后；每卷标题批收口前；术语形态相关规则修订后（2026-11-03 立，title3a 战役产出，ykla 令“执行最佳建议不计成本”）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第四十二件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/rule_dup.rs",
        kind: "门禁（规则语料单一落点与去重，独立计数）",
        object: "规则语料（`01-规则/**`＋`AGENTS.md`＋`13-软件工程/*.md`）：R1 幻影相对 .md 链接（剥围栏与行内代码后目标必须存在；2026-10-27 目录化错级链接为直接成因）／R2 跨文件长行复制（规范化 ≥60 字符非表格行同文 ≥2 文件；白名单：分册体例页眉）／R3 同文件同表重复数据行（各表首行与分隔行豁免）／R4 同文件同父节重复标题。判据全部来自 2026-11-06 全量扫描实测缺陷（4 处错级链接、08/09 看板行复制、00-索引.md 65 行 11 键——末者已由第二十九件 E7b 管辖，本件不重复）；零态 PASS；范围目录缺失 exit 2",
        trigger: "规则语料（01-规则/**、AGENTS.md、13-软件工程/*.md）任何写入后；常备（2026-11-06 立，ykla“全量复核＋建立去重机制”令）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第四十三件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_supplement_chain.rs",
        kind: "门禁（补证链 D1–D6，独立计数）",
        object: "dbtool audit-supplement-chain：Task 8 联网补证全链：D1 例外台账 status 四态、resolution_kind 五值且 supplemented 行按 doc_mine／row_mine／structure 分轨（doc_mine 须在 `映射/design/supplement/V{NN}.tsv` 有记录且 ref_id／claim_id 非空；row_mine／structure 须 resolution_ref 非空）／D2 `DOC_MINE` 块恰好 5 行、抬头↔`raw_source.source_type` 按表相符、等级↔纪律串一致、CID 在 `claim` 存在且 `status='supported'`、等级等于库内 `evidence_level` 真值、禁邮件抬头／D3 `banned_source=0`、`provenance_url` 非空、`namespace='ref:<REF_ID>'` 且 ref 在 `references`／D4 四键（`sha256`／`isbn_doi`／`source_url`／标题＋第一作者＋年份）不与既有重合或已在 `reference_duplicates` 登记／D5 小节 ROW_MINE＋DOC_MINE 合计 ≤12 块且 ≤16,797 B／D6 树内 YAML status 与例外台账双向一致（skeleton↔open／claimed、filled↔supplemented、closed/unresolvable↔unresolvable；closed 须 resolution_reason／closed_at／closed_ref）。零态（无补证台账、无 DOC_MINE 块）合法性 PASS",
        trigger: "任何 DOC_MINE 块写入、补证台账写入或例外台账状态变更后（2026-11-10 立，ykla 令“Task 8 允许且必须联网补证，先入 claim 库再入大纲，不得与既有全文数据库重合”）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "Git 暂存门禁",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/git_commit_gate.py",
        kind: "门禁",
        object: "Git 暂存区与提交说明：G1 新增路径命中 .gitignore（含 -f 强加）／G2 单个 >5 MB blob（5,242,880 字节）／B2 根目录新条目不在白名单／B3 备份删除／B4 文档含 U+3000／B5 旁路备份副本（无放行；状态 D 不拦＝整改删除通道）／H3 直角引号六码位／H1 提交说明质量（无放行）；批准标记 APPROVED-IGNORED:／APPROVED-BIGFILE:／APPROVED-BY-OWNER: 放行（B5 与 H1 无放行）",
        trigger: "每次 git commit：pre-commit 薄壳自动改正（F1 直角引号弯化／F2 不可见字符全口径／F3 CRLF→LF·BOM，仅文档类）；commit-msg 薄壳阻断核对（G1/G2/B2/B3/B4/B5/H3/H1 + 批准标记）；hook 不入库，重建后须重装，见流程规则“Git 暂存规则”",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/embed.rs",
        kind: "门禁（Rust；2026-12-05 簇A Rust 化，原 embed.py 退役）",
        object: "catalog 与内嵌数据块一致性",
        trigger: "改 catalog 或数据块后",
        selftest: Some("--check"),
        in_tests_readme: true,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/guard_source_chars.rs",
        kind: "写盘前守卫",
        object: "装配源字符（直角引号／U+3000／TAB／BOM）",
        trigger: "写装配源前",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/db_report.rs",
        kind: "全库审计报告（2026-12-02 Rust 化，原 audit_databases.py 退役）",
        object: "dbtool db-report：17 功能库 + 11 代码仓库库 + 4 邮件合并库的表数／行数／存储版本／体积，附 06 号文设计表集比对",
        trigger: "全库巡检；迁移后体检",
        selftest: Some("cargo test"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_folder_db_integrity.rs",
        kind: "门禁（数据库类）",
        object: "文件夹级数据库与磁盘文件清单一致性",
        trigger: "改文件夹库后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/provenance.rs",
        kind: "门禁（数据库类，独立计数；2026-12-02 Rust 化，原 audit_provenance_dupes.py 退役）",
        object: "historical_claims.provenance_history 审计表：D1 真重复（同 source_id/event_type/at/detail 多行）FAIL；D2a 裁定前空 id 仅登记 INFO、D2b 裁定日起空 id（违反统一约定）FAIL；D3 source_id 空值率 WARN；D4 三元组重复中 detail 分歧者记 INFO（正当形态，非缺陷）；D5 id 序列冲突（同号多行）裁定后 FAIL／裁定前 WARN。只读连接，不写活库",
        trigger: "provenance_history 任何写入后（2026-10-16 立：三元组判据经实测推翻——601 组重复全部 detail 分歧、真重复 0，故只判真重复；若按三元组判会把 1,690 条正当审计行全误报。同日 ykla 裁定 id 统一约定＝前向收紧不回填：实测 id 为真实全局单调序号（按 at 升序回落 0/1618）、空 id 行仍持续产生（f4_b24_dbfix 23 行为全表最新），故 8,936 行存量显式登记为债务、裁定日 2026-10-17 起新写入缺 id 即 FAIL）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/rotate_guard_state.rs",
        kind: "写库排他门禁（独立计数）",
        object: "claimdb_guard 快照多槽轮换：单槽 12-数据库备份/claimdb_guard_state.json 被每次非 FAIL 运行就地覆盖 ⇒ 污染态（2026-10-13 广播事故）被记成基线、S2/S4 从此对假水位比对。健康判定只读快照自带指标（不碰库）：fact_max_pct>0.25 或 upd_max_pct>0.50 ⇒ poisoned（＝S1/S3 FAIL 阈值），>0.05 或 distinct/rows<0.90 ⇒ suspect；实测健康 0.994/0.00017 vs 污染 0.025/0.975，差两个数量级。restore --best 取**最近的健康槽**（不是“最近槽”）、--dry-run 只报不换、prune 健康槽至少留 1",
        trigger: "register／claimdb_guard 前后（2026-10-17 立；BASE 走 D:/UNC 双候选＋--base，不可解析 exit 2 不静默空转）",
        selftest: Some("selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/font_subset_rebuild.py",
        kind: "重建器（字体子集）",
        object: "内嵌字体子集／源字体覆盖",
        trigger: "大纲增字、改字体源或重建字体后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/serve_index.rs",
        kind: "服务器（Rust 子命令）",
        object: "服务器白名单／压缩／缓存／安全头",
        trigger: "服务器改动或启动前",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/oaa_remap_claims.rs",
        kind: "F 线认领清单回映器（检查＋写模式）",
        object: "`claims_F*.txt`（1,097 条）在目录化后字面存在率 0.00%——按“卷号＋章题＋节题去数字前缀”唯一回映现行树；`--check` 只读统计；`--write [--apply]` 就地改写（prebak、歧义/未匹配拒写、写后逐行在盘断言、幂等二跑 0 改动）；`--selftest` 判据非空",
        trigger: "F 线开批前（认领清单新鲜度：存在率／唯一回映率须 100%）；大纲结构变动后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/build_theme_index.rs",
        kind: "生成器/门禁",
        object: "chapter_keywords.json／theme_index.json",
        trigger: "大纲结构变动后",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/outline_writer.rs",
        kind: "入纲写入器（唯一实现）",
        object: "mail2d／OAA 入纲宿主写入（块追加面）：宿主＝小节 .md（claim_map hosts／outline_map 权威，不猜文件名；multi 由 narr 宿主列消歧）、块级锚点幂等（ROW_MINE: lib.messages.pk；扫描面默认宿主所在章节目录）、路径 commonpath 断言（写点 allow-root／读点 input-root 分层＋启动打印生效路径）、临时件→fsync→os.replace＋全或无回滚、写后断言增量＝计划数；--check-only 供 F／OAA 线核查认领清单可解析率。F 线块内整行替换仍属 apply_fixes.rs（TD-016／TD-017）",
        trigger: "每批 mail2d／OAA 入纲（2026-10-22 立，替代 _outline_<tag>.py 批内一次性脚本，ADR-0010；生产切换为准阶段二）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/merge_subsections.rs",
        kind: "四级行合并器（outline.txt 小节行唯一写者，ADR-0020）",
        object: "把 `映射/design/fragments/V{NN}.tsv` 按卷序合并进 `目录/data/outline.txt`：复合键 V/C/S/P 卷章状态机定位（裸节号跨卷重复 74 次干执行实证）、放行条件＝`title.ok` 且 `ledger_sha256` 与当前台账文件字节 sha256 一致（与第三十九件 H1 同算法；台账变动即拒绝）、幂等（fragment 为真值：同键更新／缺键插入／fragment 外删除）、--check 默认 dry-run／--write 落盘（UTF-8 无 BOM、LF）／--strict 拒绝卷 exit 1；fragment 表头契约缺列 exit 2",
        trigger: "卷批标题批准后（合并标题与空骨架行）；Task 8 每卷批；outline.txt 四级行任何写入只许走本器（2026-11-06 立，Task 5.4b）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/outline_registry.rs",
        kind: "目标注册表与漂移机制（执行器）",
        object: "由 `05-卷册大纲/目录/data/outline.txt` 派生稳定节点 ID（V-001／C-0001／S-000001）并生成 `05-卷册大纲/映射/targets.tsv`；漂移算法（同父同题→同层同题→模糊改题≥0.86→新增，未匹配旧节点退役）落 `05-卷册大纲/映射/drift/drift-report.tsv`；`--write` 生成（默认 dry-run）／`--check` 只读检测／`--sync [--write]` 同步／`--selftest` 六类场景自证",
        trigger: "大纲结构变动后（改号／重排／改题／增删）；Task 3 生产版（2026-10-23 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/verify_tuhs_wiki.rs",
        kind: "验证器（语料完整性，独立计数）",
        object: "03-原始史料库/16-TUHS-Wiki史料/tuhs_wiki.duckdb 的 V1–V12 完整性与保真判据",
        trigger: "TUHS Wiki 抓取或重抓后、交付前",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第四十五件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/rule_modality.rs",
        kind: "门禁",
        object: "条文用语（能愿动词）停用词：必须／不得／严禁／务必／禁止 作为要求型用语",
        trigger: "改规则语料后（只判相对 HEAD 的新增行；2026-11-15 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第四十七件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/task_spec_binding.rs",
        kind: "门禁（任务书—specs 绑定校验）",
        object: "specs/006-toolchain-db-standardization/BINDING.tsv（13 行）↔ 三件套 sha256 ↔ 任务书锚点与附录 C manifest 哈希 ↔ frontmatter 一致性（B1—B8）；specs/006 包或任务书改动后必跑",
        trigger: "specs/006 包或任务书改动后；每批收口",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第四十六件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/tag_ledger.rs",
        kind: "门禁（台账类，独立计数）",
        object: "里程碑 tag ↔ 台账（T1 双向覆盖／T2 sha 可解析／T3 未被移动／T4 新增须 annotated／T5 命名形态；台账＝01-项目管理/02-工程决策与技术债/里程碑标签台账.tsv）",
        trigger: "打 tag、移动或删除 tag、改台账后（2026-11-17 立，G-01 偿还）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第四十四件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/proofread_forms.rs",
        kind: "门禁",
        object: "文档校对形式（单位空格／千分空／连接号／、以及／省略号＋等／同形括号）",
        trigger: "改规则、模板、号文或新增读者可见文档后（2026-11-14 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "—",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/verify_tuhs_wiki_sql.rs",
        kind: "验证器（独立 SQL 复核，独立计数）",
        object: "同一语料库的 V1–V5／V10／V12 独立 SQL 复算（不复用主验证器判据代码）",
        trigger: "主验证器通过后，交叉复核轮",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第四十八件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/tool_registry.rs",
        kind: "门禁（工具表，独立计数）",
        object: "S09 全局工具表：B1 表头 schema／B2 必填／B3 生命周期枚举／B4 路径存在／B5 tracked 与 git ls-files 一致／B6 stable 三判据／B7 id 与 path 唯一／B8 孤儿未入表／B9 one-shot 清单禁 tracked＋TTL 统计／B10 dashboard 计数一致／B11 两 TSV 直角引号 0",
        trigger: "工具总表重生成后、新增或删除固定脚本后、每批收口（2026-11-28 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第四十九件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/spec_pairing.rs",
        kind: "门禁（建议书—spec 配对，独立计数）",
        object: "specs/ 三位编号连续（N1）、四件套齐备（N2）、建议书同号配对（N3）、frontmatter 必填（N4）、specs/README.md 索引双向覆盖（N5）、无游离目录（N6）、建议书／任务书反向配对（N7）；001—006 历史豁免",
        trigger: "新增或修改建议书／specs 包后、每批收口（2026-11-29 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第五十件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_rust_unsafe.rs",
        kind: "门禁（Rust 编程约束，独立计数）",
        object: "U1 自有 .rs 的 unsafe 关键字／U2 allow(unsafe_code)／U3 Cargo.toml 未设 unsafe_code = \"forbid\"（workspace 或成员继承）；注释／字符串／字符／raw string 不计；临时区 script/ 不在自有 crate 判据面；当前无 ADR-015 汇编例外",
        trigger: "新增或修改 Rust 源码、Rust 工具链、CodeQL Rust 后（2026-11-30 立）",
        selftest: Some("--selftest"),
        in_tests_readme: false,
    },
    Entry {
        no: "第五十一件",
        script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/db-gates/src/schema_contract.rs",
        kind: "门禁（Rust DB 六道＋写库哨兵，独立计数）",
        object: "dbtool audit naming／types／metadata／schema-contract／vocab／orphans：标识符、类型、注释、契约（表／列／约束）、词表、孤儿；guard／guard-write／guard-all／guard-reset／guard-path：S1—S4＋G1—G2 写库哨兵；schema_contract.rs 为共用模型与契约判据的代表文件",
        trigger: "核心库结构、契约、词表或逻辑外键变更后；批量写库前；每批 DB 收口（2026-11-30 立）",
        selftest: Some("cargo test"),
        in_tests_readme: false,
    },
];

const SELFTEST_DEBT: [&str; 0] = [];

const STAGE_MAP: &[(&str, &str)] = &[
    ("audit_data_integrity.rs", "G4"),
    ("proofread_forms.rs", "G3,G4"),
    ("rule_modality.rs", "G4"),
    ("tag_ledger.rs", "G5"),
    ("sync_baseline.rs", "G5"),
    ("sequence_continuity.rs", "G4"),
    ("visual_regression.mjs", "G4"),
    ("xref_audit.rs", "G4"),
    ("evidence_labels.rs", "G3"),
    ("audit_index_structure.rs", "G4"),
    ("assemble_index.rs", "G3,G4"),
    ("outline_writer.rs", "G3,G4"),
    ("merge_subsections.rs", "G3,G4"),
    ("outline_registry.rs", "G3"),
    ("oaa_remap_claims.rs", "G3"),
    ("audit_page_assets.rs", "G4"),
    ("audit_markdown_lint.rs", "G3"),
    ("audit_server_contract.rs", "G4"),
    ("tri_structure_negtest.rs", "G3"),
    ("fixture_check.rs", "G3"),
    ("note_xref.rs", "G3"),
    ("person_bio.rs", "G4"),
    ("renumber_guard.rs", "G3"),
    ("page_version_bump.rs", "G5"),
    ("page_budget.rs", "G4"),
    ("anchors.rs", "G3"),
    ("silent_loss_guard.rs", "G3"),
    ("disk_terminology.rs", "G3"),
    ("gate_registry.rs", "G5"),
    ("outline_selfcheck.rs", "G4"),
    ("audit_a11y.rs", "G4"),
    ("js_blockscope.rs", "G3"),
    ("md_quote_glyphs.rs", "G3"),
    ("mirror_ingest.rs", "G5"),
    ("sync_outline_mirror.rs", "G3"),
    ("audit_keyword_index.rs", "G4"),
    ("md_bold_spacing.rs", "G3"),
    ("audit_engineering_practice.rs", "G2,G5"),
    ("audit_task_lifecycle.rs", "G1,G4,G5"),
    ("anchor_pairs.rs", "G3"),
    ("anchor_pair_order.rs", "G3,G4"),
    ("outline_dup.rs", "G3,G4"),
    ("sidecar_backup.rs", "G3,G4"),
    ("audit_outline_landing.rs", "G3,G4"),
    ("subsection_design.rs", "G3,G4"),
    ("audit_title_consistency.rs", "G3,G4"),
    ("temp_residue.rs", "G3,G4"),
    ("task_spec_binding.rs", "G3,G4"),
    ("audit_title_term_forms.rs", "G3,G4"),
    ("rule_dup.rs", "G3,G4"),
    ("audit_supplement_chain.rs", "G3,G4"),
    ("audit_mail2d_batch.rs", "G5"),
    ("audit_oaa_batch.rs", "G5"),
    ("git_commit_gate.py", "G5"),
    ("embed.rs", "G3,G4"),
    ("guard_source_chars.rs", "G3"),
    ("db_report.rs", "G3"),
    ("audit_folder_db_integrity.rs", "G4"),
    ("provenance.rs", "G4"),
    ("rotate_guard_state.rs", "G3"),
    ("font_subset_rebuild.py", "G3"),
    ("serve_index.rs", "G4"),
    ("build_theme_index.rs", "G3"),
    ("verify_tuhs_wiki.rs", "G4"),
    ("verify_tuhs_wiki_sql.rs", "G4"),
    ("tool_registry.rs", "G5"),
    ("spec_pairing.rs", "G1,G5"),
    ("audit_rust_unsafe.rs", "G3,G4"),
    ("schema_contract.rs", "G3,G4"),
];

fn read_text(p: &Path) -> String {
    fs::read_to_string(p).unwrap_or_default()
}

fn py_compile_check(path: &Path) -> Option<String> {
    static SEQ: AtomicUsize = AtomicUsize::new(0);
    let n = SEQ.fetch_add(1, Ordering::SeqCst);
    let cache = std::env::temp_dir().join(format!("_grc_cache_{}_{}", std::process::id(), n));
    let _ = fs::create_dir_all(&cache);
    let out = Command::new("python")
        .arg("-m")
        .arg("py_compile")
        .arg(path)
        .env("PYTHONPYCACHEPREFIX", &cache)
        .output()
        .ok()?;
    let _ = fs::remove_dir_all(&cache);
    if out.status.success() {
        return None;
    }
    let stderr = String::from_utf8_lossy(&out.stderr);
    let last = stderr
        .lines()
        .rev()
        .find(|l| !l.trim().is_empty())
        .unwrap_or("");
    let name = path
        .file_name()
        .map(|x| x.to_string_lossy().into_owned())
        .unwrap_or_default();
    Some(format!(
        "{}：{}",
        name,
        last.trim().chars().take(80).collect::<String>()
    ))
}

struct Row {
    code: &'static str,
    name: &'static str,
    ok: bool,
    detail: String,
}

fn basename(script: &str) -> String {
    Path::new(script)
        .file_name()
        .map(|x| x.to_string_lossy().into_owned())
        .unwrap_or_default()
}

fn stage_of(name: &str) -> Option<&'static str> {
    STAGE_MAP.iter().find(|(k, _)| *k == name).map(|(_, v)| *v)
}

fn run_checks(
    root: &Path,
    cmd_dir: &Path,
    tests_dir: &Path,
    registry: &[Entry],
    check_extra: bool,
) -> Vec<Row> {
    let mut rows = Vec::new();

    let missing: Vec<&str> = registry
        .iter()
        .filter(|e| !root.join(e.script).exists())
        .map(|e| e.script)
        .collect();
    rows.push(Row {
        code: "R1",
        name: "登记脚本全部存在",
        ok: missing.is_empty(),
        detail: format!(
            "登记 {} 件；缺失 {}",
            registry.len(),
            if missing.is_empty() {
                "无".to_string()
            } else {
                missing.join(", ")
            }
        ),
    });

    let mut bad: Vec<String> = Vec::new();
    for e in registry {
        let p = root.join(e.script);
        if p.extension().map(|x| x != "py").unwrap_or(true) || !p.exists() {
            continue;
        }
        if let Some(msg) = py_compile_check(&p) {
            bad.push(msg);
        }
    }
    rows.push(Row {
        code: "R2",
        name: "登记脚本可编译（.py）",
        ok: bad.is_empty(),
        detail: format!(
            "不通过 {} 件{}",
            bad.len(),
            if bad.is_empty() {
                String::new()
            } else {
                format!("：{}", bad.join("；"))
            }
        ),
    });

    let mut on_disk: Vec<String> = Vec::new();
    if let Ok(rd) = fs::read_dir(cmd_dir) {
        for ent in rd.flatten() {
            let name = ent.file_name().to_string_lossy().into_owned();
            if name.starts_with("audit_") && name.ends_with(".py") {
                on_disk.push(name);
            }
        }
    }
    on_disk.sort();
    let registered: Vec<String> = registry.iter().map(|e| basename(e.script)).collect();
    let unreg: Vec<String> = on_disk
        .iter()
        .filter(|n| !registered.iter().any(|r| r == *n))
        .cloned()
        .collect();
    let both = on_disk
        .iter()
        .filter(|n| registered.iter().any(|r| r == *n))
        .count();
    rows.push(Row {
        code: "R3",
        name: "脚本与命令/audit_*.py 全部已登记",
        ok: unreg.is_empty(),
        detail: format!(
            "磁盘 {} 件、登记 {} 件；未登记 {}",
            on_disk.len(),
            both,
            if unreg.is_empty() {
                "无".to_string()
            } else {
                unreg.join(", ")
            }
        ),
    });

    let rule_docs = [
        root.join("00-编纂规则与格式规范/01-规则/流程规则.md"),
        root.join("AGENTS.md"),
        cmd_dir.join("README.md"),
        tests_dir.join("README.md"),
    ];
    let docs: String = rule_docs
        .iter()
        .filter(|p| p.exists())
        .map(|p| read_text(p))
        .collect();
    let noref: Vec<String> = registry
        .iter()
        .map(|e| basename(e.script))
        .filter(|n| !docs.contains(n))
        .collect();
    rows.push(Row {
        code: "R4",
        name: "每个**固定**脚本至少被一处规则／索引文档引用",
        ok: noref.is_empty(),
        detail: format!(
            "无引用 {}",
            if noref.is_empty() {
                "无".to_string()
            } else {
                noref.join(", ")
            }
        ),
    });

    let tr = read_text(&tests_dir.join("README.md"));
    let tbad: Vec<String> = registry
        .iter()
        .filter(|e| e.in_tests_readme)
        .map(|e| basename(e.script))
        .filter(|n| !tr.contains(n))
        .collect();
    rows.push(Row {
        code: "R5",
        name: "标记 in_tests_readme 者出现在 tests/README.md",
        ok: tbad.is_empty(),
        detail: format!(
            "未出现 {}",
            if tbad.is_empty() {
                "无".to_string()
            } else {
                tbad.join(", ")
            }
        ),
    });

    let mut no_st: Vec<String> = Vec::new();
    let mut debt = 0usize;
    for e in registry {
        if e.selftest.is_some() {
            continue;
        }
        let name = basename(e.script);
        if SELFTEST_DEBT.iter().any(|d| *d == name) {
            debt += 1;
        } else {
            no_st.push(format!("{} {}", e.no, name));
        }
    }
    rows.push(Row {
        code: "R6",
        name: "无判据非空自检且未登记债务的登记件",
        ok: no_st.is_empty(),
        detail: format!(
            "未登记 {} 件：{}；已挂 TD-030 {} 件",
            no_st.len(),
            if no_st.is_empty() {
                "无".to_string()
            } else {
                no_st.join("、")
            },
            debt
        ),
    });

    let readme = read_text(&cmd_dir.join("README.md"));
    let mut loose: Vec<String> = Vec::new();
    if let Ok(rd) = fs::read_dir(cmd_dir) {
        for ent in rd.flatten() {
            let name = ent.file_name().to_string_lossy().into_owned();
            if !name.ends_with(".py") {
                continue;
            }
            if !registered.iter().any(|r| r == &name) && !readme.contains(&name) {
                loose.push(name);
            }
        }
    }
    loose.sort();
    rows.push(Row {
        code: "R7",
        name: "（仅报告）规则目录内既未入登记表、也未入 README 索引的 .py",
        ok: true,
        detail: format!(
            "共 {} 件：{}",
            loose.len(),
            if loose.is_empty() {
                "无".to_string()
            } else {
                loose.join("、")
            }
        ),
    });

    let reg_names: Vec<String> = registry.iter().map(|e| basename(e.script)).collect();
    let mut missing_stage: Vec<String> = reg_names
        .iter()
        .filter(|n| stage_of(n).is_none())
        .cloned()
        .collect();
    missing_stage.sort();
    let mut extra_stage: Vec<String> = if check_extra {
        STAGE_MAP
            .iter()
            .map(|(k, _)| (*k).to_string())
            .filter(|k| !reg_names.iter().any(|n| n == k))
            .collect()
    } else {
        Vec::new()
    };
    extra_stage.sort();
    let mut bad_stage: Vec<String> = STAGE_MAP
        .iter()
        .filter(|(k, _)| reg_names.iter().any(|n| n == *k))
        .filter(|(_, v)| !v.split(',').all(|s| ALL_STAGES.contains(&s)))
        .map(|(k, v)| format!("{k}={v}"))
        .collect();
    bad_stage.sort();
    let mut coverage: Vec<String> = Vec::new();
    for st in ALL_STAGES {
        let count = reg_names
            .iter()
            .filter(|n| {
                stage_of(n)
                    .map(|v| v.split(',').any(|s| s == st))
                    .unwrap_or(false)
            })
            .count();
        coverage.push(format!("{st}:{count}"));
    }
    rows.push(Row {
        code: "R8",
        name: "每个登记件有合法 G0–G5 阶段归属",
        ok: missing_stage.is_empty() && extra_stage.is_empty() && bad_stage.is_empty(),
        detail: format!(
            "缺阶段 {}；悬空键 {}；非法值 {}；覆盖 {}",
            if missing_stage.is_empty() {
                "无".to_string()
            } else {
                missing_stage.join(", ")
            },
            if extra_stage.is_empty() {
                "无".to_string()
            } else {
                extra_stage.join(", ")
            },
            if bad_stage.is_empty() {
                "无".to_string()
            } else {
                bad_stage.join(", ")
            },
            coverage.join("／")
        ),
    });

    rows
}

fn report(rows: &[Row], title: &str) -> usize {
    println!("{}", "=".repeat(72));
    println!("{title}");
    println!("{}", "=".repeat(72));
    let mut fails = 0;
    for r in rows {
        println!(
            "  [{}] {:<4} {}",
            if r.ok { "PASS" } else { "FAIL" },
            r.code,
            r.name
        );
        println!("           {}", r.detail);
        if !r.ok {
            fails += 1;
        }
    }
    println!("{}", "-".repeat(72));
    println!("  合计 {} 项，FAIL {} 项", rows.len(), fails);
    fails
}

fn temp_dir(tag: &str) -> PathBuf {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    std::env::temp_dir().join(format!("{tag}_{}_{}", std::process::id(), nanos))
}

fn selftest(root: &Path) -> Result<u8> {
    let tmp = temp_dir("gatereg");
    let _ = fs::remove_dir_all(&tmp);
    let cmd = tmp.join("cmd");
    fs::create_dir_all(&cmd)?;
    fs::write(cmd.join("audit_unregistered.py"), "x = 1\n")?;
    let reg = [
        Entry {
            no: "T1",
            script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/audit_server_contract.rs",
            kind: "t",
            object: "t",
            trigger: "t",
            selftest: None,
            in_tests_readme: false,
        },
        Entry {
            no: "T2",
            script: "___missing___/audit_absent.py",
            kind: "t",
            object: "t",
            trigger: "t",
            selftest: None,
            in_tests_readme: false,
        },
    ];
    let rows = run_checks(root, &cmd, &tmp, &reg, false);
    let fails = report(
        &rows,
        "判据非空自检：登记缺失 + 磁盘漏登记 + 缺阶段（预期 R1/R3/R8 FAIL）",
    );
    let _ = fs::remove_dir_all(&tmp);
    let got: Vec<&str> = rows.iter().filter(|r| !r.ok).map(|r| r.code).collect();
    if ["R1", "R3", "R8"].iter().all(|c| got.contains(c)) && fails > 0 {
        println!("  ✅ 判据非空：R1（文件缺失）、R3（漏登记）与 R8（缺阶段）均命中");
        Ok(0)
    } else {
        let mut sorted = got.clone();
        sorted.sort();
        eprintln!(
            "  ❌ 判据可能为空：未同时命中 R1/R3/R8（实际 {}）",
            if sorted.is_empty() {
                "空".to_string()
            } else {
                format!("{sorted:?}")
            }
        );
        Ok(1)
    }
}

pub fn run_cli(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let mut list = false;
    let mut selftest_flag = false;
    for a in argv {
        match a.as_str() {
            "--list" => list = true,
            "--selftest" => selftest_flag = true,
            other => anyhow::bail!("未知参数：{other}"),
        }
    }
    if selftest_flag {
        return Ok(ExitCode::from(selftest(root)?));
    }
    if list {
        println!(
            "{:<8} {:<42} {:<10} {:<14} 对象面",
            "编号", "脚本", "阶段", "类别"
        );
        for e in REGISTRY {
            let name = basename(e.script);
            println!(
                "{:<8} {:<42} {:<10} {:<14} {}",
                e.no,
                name,
                stage_of(&name).unwrap_or("?"),
                e.kind,
                e.object
            );
        }
        println!(
            "\n合计 {} 件（其中 {} 件未提供判据非空自检）",
            REGISTRY.len(),
            REGISTRY.iter().filter(|e| e.selftest.is_none()).count()
        );
        return Ok(ExitCode::from(0));
    }
    let cmd = root.join(CMD_REL);
    let tests = root.join(TESTS_REL);
    for (p, what) in [
        (&cmd, "脚本与命令目录"),
        (&tests.join("README.md"), "tests/README.md"),
    ] {
        if !p.exists() {
            eprintln!("依赖缺失：{}（{}）", p.display(), what);
            return Ok(ExitCode::from(2));
        }
    }
    let rows = run_checks(root, &cmd, &tests, REGISTRY, true);
    Ok(ExitCode::from(
        if report(&rows, "门禁体系元门禁（第十六件）") > 0 {
            1
        } else {
            0
        },
    ))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tables_registered() {
        assert!(REGISTRY.len() >= 60);
        assert_eq!(SELFTEST_DEBT.len(), 0);
        assert!(STAGE_MAP.len() >= REGISTRY.len());
    }
}
