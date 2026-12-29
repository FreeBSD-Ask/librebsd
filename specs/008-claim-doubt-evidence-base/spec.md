---
spec_id: "008"
title: claim 库与释疑库证据基座重建（建议书 008 执行规格）
recommendation: 01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md
task_book: 01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md
version: 1.9.0
status: approved
owner: ykla
created: 2026-12-02
updated: 2026-12-29
revision: 2026-12-29 v1.9.0（口径 v3.4：ykla 2026-12-29 全面批准 Wave 2 二十组压并为十组，编号改为连续的 008-1—008-10；`卷域划分-wave2-10组.tsv` 为唯一真值；20 个组库并成 10 个、台账改 10 行、候选快照重建、旧二十组映射退役至 reference；旧 20 组任务书与批记留档）；2026-12-23 v1.8.0（口径 v3.3：ykla 令新增 008-21 定稿子节标题重拟独立线（与 008-1—008-20 并行，收尾工作一部分；FR-035；独立进度台账 `wave2/008-21-改题进度.tsv`）；全面修订 008 任务书）；2026-12-21 v1.7.1（口径 v3.2＋20 线轮转：ykla 批准 20 线并行轮转支持与 10 子代理授权，取代 ≤6 线与 008-14 试点；开工前遗留已清）；2026-12-21 v1.7（口径 v3.2，ykla 2026-12-21 批准：Wave 1 008-2—008-11 收尾；Wave 2 重拆二十卷域组 008-1—008-20（`卷域划分-wave2-20组.tsv`，剩余工作量等量 LPT 901—913）；Wave 0 基座改称 008-0、最终收尾改称 008-99；FR-017／NFR-011 改单评＋机判预核＋抽检；FR-031 增 A／B／C 分层验收）；2026-12-02 v1.6（口径 v3.1，ykla 令：008-2—008-7 六组均等拆为 008-2—008-11 十组，收尾组改 008-12，总 12 组）；v1.5（口径 v3.0，ykla 四项裁定）：FR-021 改“可追溯双射”（claim 侧唯一、同一小节可多条）；FR-031 明确“入纲块正文（素材叙述与引文）”非成书正文；FR-017 全量、按 claim 数等量拆分；FR-011／FR-014 增“分组输出＋单点合并”与写者分区；补 FR-006／FR-010／FR-018 任务承接与 NFR 判据；修“七组”“四态”“34 表”等旧口径；公理化重跑为 v3.0-traceable（30 命令、MISMATCH 0）。历史：v1.2 公理化初版（第五态 NEEDS_COMPLETION、FR-021／022）；v1.3（v2.0）合并 Task 8.2／8.3、吸收 162、八组；v1.4（v2.1）增 FR-029—034
goals: [1, 2, 3, 4, 5, 6, 7]
---

# 规格：claim 库与释疑库证据基座重建（008）

> **v3.4 现行口径（2026-12-29 ykla 全面批准）**：Wave 2 已由二十组压并为**十组 008-1—008-10**（编号连续；旧→新 crosswalk 见 `wave2/00-波2十组压缩合并-20261229.md`）；卷域唯一真值＝`05-卷册大纲/映射/卷域划分-wave2-10组.tsv`，组级真值＝`wave2/组级进度台账.tsv`（10 行）；旧二十组映射退役至 `05-卷册大纲/映射/reference/卷域划分-wave2-20组-退役-20261229.tsv`；文中凡 2026-12-29 以前书写的“008-1—008-20／二十组”均为历史沿革，以本条为准。

**Feature**：`specs/008-claim-doubt-evidence-base/`
**建议书**：`01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md`
**创建**：2026-12-02
**状态**：approved（目的层＝证据基座重构＋大纲填充＋改题；处置＝分层；分组＝A 卷域综合组：Wave 0 基座 **008-0**＋Wave 1 旧十卷域组 008-2—008-11（2026-12-21 收尾）＋Wave 2 十卷域组 **008-1—008-10**＋Wave 2.5 独立收尾线 **008-21**（定稿子节标题重拟，2026-12-23 增）＋最终收尾 **008-99**；**v1.8.0（口径 v3.3）经 ykla 2026-12-23 令：新增 008-21 定稿子节标题重拟独立线（FR-035），与 008-1—008-10 并行、改题进度单独标识；v1.7（口径 v3.2）经 ykla 2026-12-21 批准：Wave 1 收尾＋Wave 2 十组＋基座改 008-0／收尾改 008-99＋FR-017 单评＋FR-031 分层；v1.6（口径 v3.1）全部口径经 ykla 2026-12-02 批准**）
**批准**：ykla 2026-12-02 批准三项决策与最终判据（每条须可填充进既有 05 大纲子节且合格，无法填充即不合格、允许删除）；同日令合并 Task 8.2／8.3 与吸收 162 号文剩余任务，重排 A 卷域综合组 8 组并重跑公理化；同日四项裁定落为 v3.0（可追溯双射、入纲素材块、全量等量拆分、分组输出单点合并）；后续令 008-2—008-7 六组均等拆为 008-2—008-11 十组，收尾组改 008-12，总 12 组（v3.1）。2026-12-21 批准 v3.2：Wave 1 008-2—008-11 收尾、重拆 Wave 2 二十卷域组（008-1—008-20，`卷域划分-wave2-20组.tsv`）、基座改称 008-0、最终收尾改称 008-99、FR-017／NFR-011 单评＋机判预核＋抽检、FR-031 分层验收（A／B／C＋不计成本补证）。；2026-12-21 后令 v1.7.1：批准 20 线并行轮转支持与 10 子代理授权，二十组均 READY（开工前遗留已清，本批不推进）。2026-12-29 全面批准 v1.9.0（口径 v3.4）：Wave 2 二十组压并为十组 008-1—008-10，映射 `卷域划分-wave2-10组.tsv`，20 组库并 10、台账 10 行、旧映射退役至 reference。

## 0. 意图确证（档 A 摘要）

- **用户原话（逐字）**：清洗验证统一复核 claim 库，释疑库，如何交叉关联他们。目标：删除与项目主题无关内容，参见 05 大纲拟定主题，纯粹 Linux 史（且无法用于比较）。允许删除，改写等等。全量逐条复核，与本地原始数据库交叉复核关联。不计成本代价。最终目的是每条都能填充进既有 05-大纲子节，且符合要求。无法填充的一律不合格允许删除。将任务分 4-7 组，008-1/2/3/4/5/6/7 组与组可并行推进。
- **目标**：两库重建为可审计证据基座，并端到端直通 05 大纲骨架填充与子节改题（合并 Task 8.2／8.3）；可填充性为唯一验收闸门；全量逐条；与本地原始库交叉对账；按 A 卷域综合组并行：Wave 2 十卷域组 008-1—008-10（20 线并行轮转；ykla 2026-12-21 批准 20 线轮转支持与 10 个子代理授权）＋Wave 0 基座 008-0＋Wave 2.5 定稿子节标题重拟线 008-21（ykla 2026-12-23 立）＋最终收尾 008-99。
- **非目标**：不改写史实结论；不编纂正文；不新建根目录；不设定时任务；不手改目录装配产物。
- **验收判据**：FR-001—FR-035 现行；`checklist.md` 全过；第四十九件 PASS。
- **手段自由度**：DuckDB 2.0.1、`dbtool`、语义判定（模型或人工，留痕）、Tavily／官方源；Python 3.15 仅限 `script/` 临时脚本，不作长期流水线入口（FR-020）。
- **未知／[待验证]**：见建议书 §八 U-01—U-06。

## 1. 范围

### 1.1 范围内

- `04-现代研究文献/historical_claims.duckdb` 全部 40 表（2026-12-02 实测；含 4 张既有 quarantine 表）。
- `04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb` 全部 6 表。
- 现行 75 卷大纲目标集抽取（只读）与新旧大纲相关条目纠正。
- 九张契约表（含三张审计表、目标集表、身份层与 `fill_link`）的建立、索引、门禁。
- 本地原始库交叉对账（`original_sources`、各项目库、`references_fulltext` 等经 `raw_source` 指向者）。
- 既有 4 张 quarantine 表（orphan evidence／source missing／raw_source dup／source_chapter orphan）全量清点并纳入对账。
- **05 大纲骨架填充**（v1.3 合并 Task 8.2）：对卷域内 `skeleton` 小节按 P1—P5 工序入纲落块，清空空骨架；沿用 `exceptions`／`surplus`／supplement 台账与 `closed` 状态机。
- **子节标题重拟**（v1.3 合并 Task 8.3）：卷域内子节标题按 8.3 判据重拟，键于不可变 `target_uid`，改题留版本与 `alias`，走装配与门禁链。
- **定稿子节标题重拟**（v1.8.0，008-21）：对 008 定稿（`status: filled`＋`closed`，2026-12-23 实测 10,008 小节）按第一卷题面标准逐题重拟子节标题；独立线、独立进度台账，与 008-1—008-10 并行（FR-035）。
- **162 号文剩余任务吸收**：Task 8.2／8.3 的剩余任务并入本规格；8.2 现有进度不作排期依据。

### 1.2 范围外

- 正文层编纂（红线 1）。
- `05-卷册大纲/目录/index.html` 装配产物手改（改走装配器）。
- 未由 `raw_source` 指向的外部库。

## 2. 功能需求

- **FR-001 目标集抽取**：从 `05-卷册大纲/目录/data/outline.txt` 与磁盘树抽取 active 四级目标集（卷／章／节／小节），落 `target_set` 表，含 `target_uid`（主键，不可变）、`target_id`（显示码，卷.章.节.小节）、题名、层级、路径、主题标签。目标集为落位判定的唯一目标。
- **FR-002 判据字典**：落 `criteria_dict` 表，固化三判据 T（主题相符）／E（证据充分）／F（格式合规）的判定规则、阈值与版本；三判据为六维的阈值投影（`quality-rubric.md` v2 §二），判据版本随目标集版本绑定。**允许补全**：claim 无须自带完整五字段，只须可补全；补全后须过 F 与质量阈值（FR-019）。
- **FR-003 落位判定**：对每条 claim 输出 `slot_assignment`：候选 `target_uid`、`match_score`、六维分（T/E/A/F/P/L）与 T/E/F 三判据结果、五态 verdict（合格落位／待补证据／待补全／出让待定／不合格归档）、判定批号、判据版本、判定器版本。五态须 100% 覆盖全部 claim（守序链：拒斥＞合格＞待补证据＞出让待定＞待补全；公理化计算 PASS）。
- **FR-004 分层处置**：不合格者入 `quarantine_claim_008`（保留原行快照与理由）→ 主表标 `out_of_scope`／`unfillable`（经 ADR 加列或建侧表，走 schema 门禁）→ 审计闭合后按批硬删；每批前后备份至 `12-数据库备份/` 专项槽。
- **FR-005 释疑库全量复核**：每条 `doubts_to_resolve` 输出 `doubt_review_008`：保留／落位／关闭／不合格四态，含判定依据与对应小节；`non_doubt_markers` 与 `doubts_archive_20260924` 同步核验。
- **FR-006 交叉关联**：建 `doubt_claim_link`（claim↔doubt 双向，锚 claim_id／dual_marker_id／关键词＋时间窗），并修复 `outline_path` 失真（旧路径与非卷路径归一）。
- **FR-007 旧→新映射**：把 `source_chapter` 的 vol 1—24 经 `映射/mapping.duckdb` 与 `映射/reference/` 映射表归一到 75 卷；缺口与多义全部留痕，不用猜测填补。
- **FR-008 原始库对账**：建 `source_reconciliation`，按 `(source_db, source_table, local_pk, text_column)` 重取原文 → 规范化 → 子串定位 → 计算引文级哈希；源级 `raw_source.text_hash` 分列对照；差异分五类（缺失／哈希不符／定位器缺口／版本漂移／引文异常）留痕。
- **FR-009 格式口径归一**：两库 `schema_meta`、字段口径、证据等级（L1—L5）、命名、`claim_type` 枚举统一并登记；改 schema 走 ADR 与写库门禁。
- **FR-010 大纲同步纠正**：对 `05-卷册大纲/` 与 `旧大纲-20261023/` 中与新判据冲突的条目同批纠正（改题、挂靠、删并），走装配与九件门禁链。
- **FR-011 契约登记与分组输出**：`target_set`／`slot_assignment`／`source_reconciliation`／`doubt_claim_link`／`quarantine_claim_008`／`doubt_review_008` 六张核心表，加 `criteria_dict`／`target_identity`／`fill_link` 三张冻结表，共九表 schema 冻结，作为 Wave 2 十组与基座／收尾间契约；字段级定义见 `data-model.md`，契约版本入登记表。各组写**独立输出库**（`slot_assignment_g{N}` 等），008-12／合并者单点并入主库；建主键与查询索引。
- **FR-012 写库门禁**：任何批量写库前 `dbtool audit guard --db`，register 类走 `dbtool lock probe→acquire→…→release`；写前写后 `rotate_guard_state.py`。
- **FR-013 台账与变更**：每批写 `changelog.duckdb` 与批次台账；判定器版本、判据版本、目标集版本三者在台账中可复现。
- **FR-014 分批、并行与写者分区**：按 A 卷域综合组 **Wave 结构**分解：Wave 0／0.5 基座 **008-0**＋Wave 1 旧十卷域组 **008-2—008-11**（2026-12-21 已收尾，任务书留档 `wave1/`）＋Wave 2 十卷域综合组 **008-1—008-10**（`05-卷册大纲/映射/卷域划分-wave2-10组.tsv`，按剩余工作量＝小节 − closed − 严格达标 v2 等量 LPT 冻结：全库 18 140，负载 901—913，极差 1.32%，卷不可分，同卷章不跨组）＋Wave 2.5 独立收尾线 **008-21**（定稿子节标题重拟，与十组并行，不领卷域、不参与 T301—T325 标准包，见 FR-035）＋最终收尾 **008-99**（Wave 3）；十组并行轮转（ykla 2026-12-21 批准 20 线并行轮转支持与 10 个子代理授权），按队列／水位轮转；claim 全量分批判定（单批 ≤2 000 条，以水位锁持有时间与事务可回滚为准）；组间只经九表与 `target_set`／判据版本契约通信；T115b 的 `claim_count` 已回填 v0 归卷 92,897 条（13 卷）；UNDECIDED 405,562 条待 T301 归卷，按 claim 数复平衡结构性推迟至 T301 首轮全量精判后一次（不阻塞开工）。**写者分区**：各组只写本组输出库（Wave 2 新库建议 `historical_claims_audit_w2g<组号>.duckdb`，表 `*_w2g<组号>`；旧 `g2..g11` 库只读继承，不得复用）与本卷独占面；`outline.txt`／`SUMMARY.md`／`index.html`／`targets.tsv`／`approvals.tsv`／`changelog.duckdb`／tag 台账为全局面，仅合并者单写；锁序固定为写库锁→全局面锁→提交锁，禁逆序。
- **FR-015 可逆与回退**：任一步可回退；硬删前必备份槽与逐条台账；回退演练在首批执行。
- **FR-016 质量评价体系**：建六维质量评分（T 主题／E 证据／A 准确／F 格式／P 溯源／L 可填充），权重与阈值见 `quality-rubric.md` v2；每行落 `quality_score`（六维分、Q、五态、判据版本、评审批号）；外部锚为 ISO/IEC 25012、ISO 15489、ISO 16363／OAIS、FAIR、档案剔除原则，以及 GB/T 7713.2／15834／15835／7714、CY/T 154、ISO 690／999、IEEE 与项目史学规范。
- **FR-017 逐条判定（单评口径，ykla 2026-12-07 裁定）**：全部 claim 与 doubt 逐条评分，**不用抽样替代全量**；机判预核（`claimaudit judge`）＋主会话主评（`reviewer_a`）单评，`reviewer_b=single-review-<日期>`；每批 ≥10% 独立人工抽检，关键批（首次批／判据变更批／抽检不合格批）执行双人独立复核与第三人裁决；每批统计分维一致率与抽检一致率（关键批分维加权 Kappa ≥0.80，抽检一致率 ≥0.80）；不计成本。
- **FR-018 既有项全量复核**：既有 `resolved`／`supported`／`rejected`／`doubts_archive_20260924` 结论不作免检依据，一律重评；重评结论与原结论不一致者单列裁定清单。
- **FR-019 允许补全条款**：claim 可补全至五字段骨架；补全内容须质量合规（F≥4、A≥4、P≥4）方可转合格落位；补全与原文本分开留痕，不篡改原文。
- **FR-020 长期工具链 Rust 化**：008 的长期工具（目标集抽取、落位判定、对账、互指、归一、评分汇总、报表）一律以 Rust crate 实现（`claimaudit`，随工作区 `unsafe_code = "forbid"`）；Python 仅限临时探索，置 `script/` 不入库。
- **FR-021 可追溯双射与去重**：05 大纲入纲条目与 claim 库须可追溯——每条入纲条目唯一对应一条 claim，每条 claim 至多入纲一次；**同一小节可容纳多条 claim**（受 P3 ≤12 块／小节限制）；`Filled` 标记与真实链接互推（无幽灵、无漏登）；同内容哈希至多一条被链接；`REJECTED`／`UNDECIDED` 不得入纲；容量界 `#fill_link ≤ min(#claim, 12 × #target)` 须在总闸门披露。公理化计算（`correspondence.als`，v3.0-traceable，30 命令 0 mismatch）PASS 为设计依据。
- **FR-022 目标身份稳定层**：任意层级标题频繁变动，故链接一律键于不可变 `target_uid`，不以题名或路径为键；`title` 保留版本历史、`path` 变动入 `alias`（`old_path→uid`）；拆分／合并须显式重指并留审计；门禁 `audit_target_identity` 校验 uid 唯一、路径／别名无冲突、无悬空／幽灵／重复链接，并校验同版本 `target_set` 与 `target_identity` 行集一一对应（行数差 0）。
- **FR-023 双层形式验证**：Alloy 承担有界全域检查（五态穷尽／互斥／可靠、可追溯双射、容量界、身份稳定、违例可探测），v3.0-traceable 现行 PASS；核心 Lean（不依赖 mathlib）承担机器可验见证与不变式（五态见证、G2 构造性反例、uid 不变、题名非键、去重检测），**v3.0 定义待 elan 重装后移植，补建前相关结论标 `[待验证]`**。证书绑定模型与工具链哈希，语料以批次快照单列。
- **FR-024 卷域综合组端到端**：Wave 2 008-1—008-10 各卷域综合组对**本卷域**执行端到端全栈——claim 精判（单评＋机判预核＋抽检，六维五态）→疑库四态→原始库哈希对账＋E 回填→**子节改题（5 候选→落账）**→骨架填充；每组交付前完成全量自我复核（覆盖／一致／可复算／留痕四判据），未闭合不得交付 008-99。
- **FR-025 骨架填充工序（并入 Task 8.2）**：沿用 162 号文 P1—P5（库内交叉复核→联网补证→入纲落块→回填收口→残余处置）；卷域内 `skeleton` 清零；`exceptions`／`surplus`／`supplement` 台账守恒；`closed`／`unresolvable` 字段齐备；不得删题面充数或静默置 `filled`。
- **FR-026 子节标题重拟（并入 Task 8.3）**：卷域内子节标题按 8.3 判据源重拟；键于不可变 `target_uid`，`title_version` 留史、改号旧路径入 `alias`；走 `title-design` 改账、装配、九件门禁与三套浏览器回归。
- **FR-027 162 号文剩余任务吸收与进度裁量**：Task 8.2／8.3 剩余任务并入本规格；8.2 现有分组与 G 线进度不作 008 排期依据（ykla 令）；162 号文转历史参照并加指针注记，正文不改不删。
- **FR-028 合并域公理化重算**：以合并域（判定＋疑库＋骨架填充＋改题＋卷域划分）重跑 Alloy 四模型，证书 `certificate.json` 重绑模型与判据哈希（语料以批次快照单列）；`verification_output.txt` 再生；Lean 层待 elan 工具链重装后补建。
- **FR-029 每子节 5 候选择优（改题机制）**：每个子节标题须**先拟 5 个候选**（排除旧题、互不雷同、符合题名形态规范），再按评分细则择优 1 个；五维细则：T 主题相符／C 简洁准确／S 风格合规（去 AI 味、符 GB/T 15835 与 IEEE）／D 同级差异化／R 术语通行可检索。五候选与选中理由、评审批号留痕；链接键 `target_uid`。**首章样本（V75 第 1 章）先行供审，再全量**（ykla 2026-12-02 口径）。
- **FR-030 改题进度置空**：Task 8.3 改题进度以 `映射/title-design/V*.tsv` 的 `status` 列为准；**按卷惰性置空**：某卷进入作业前把 `status` 存入 `status_pre008`，再置空；同批重签 `approved/V{NN}.title.ok` 与 `approvals` 重批行，避免 `ledger_sha256` 失效阻断合并器；置空后按 FR-029 重拟；执行留待明示启动。
- **FR-031 严格填充完整度**：填充须**完整展示材料**并符专著体例——① 有图必嵌源文档图（带题注与来源）；② 每小节**入纲块正文（素材叙述与引文，不含题注与文献）≥1 200 字**，且含 **≥2 段完整长引文**；③ 参考文献按 GB/T 7714-2015 全著录；④ 图表题注／来源齐备；⑤ 符合 GB/T 7713.2-2022《学术论文编写规则》的学术体例（专著体例参照执行）。**“入纲块正文”不指成书正文；正文层编纂仍在范围外（红线 1）。** 全库素材量约 1 519 万字（12 661 × 1 200），须写入产能模型。不足者不得置 `filled`（ykla 2026-12-02“严格”口径）。 **分层验收（v1.7，ykla 2026-12-21 批准）**：按材料分诊三档——A 档（≥2 段可引长文且题材相关）按上列严格口径填；B 档（仅 1 段）先 T306 联网补证后重判；C 档（0 段）立专项 T306 补证（按卷批、穷尽本地＋联网源，不计成本），补证后仍不足者按 T309 走 `exceptions`→`unresolvable／closed`，不得置 `filled`；分层条款同步入质量矩阵。
- **FR-032 逐项目质量评价体系**：为 008 的 16 个实体（`target_set`、`target_identity`、`criteria_dict`、`slot_assignment`、`quality_score`、`quarantine_claim_008`、`doubt_review_008`、`doubt_claim_link`、`source_reconciliation`、`fill_link`、`skeleton_state`、`title_version`、`title_candidate`、`surplus_block`、`quality_eval`、`global_guard`）＋2 过程项（骨架填充、子节改题）按 GB/T 7713.2／15834／15835／7714／148＋CY/T 154＋ISO 690／999／15489／25012／16363＋FAIR＋IEEE＋史学规范建评价矩阵（细则 `quality-eval-matrix.md`），每项含指标、阈值、外部锚与判据。
- **FR-033 充分调用疑库与全文库**：P1 库内复核须**系统调用** `doubts_standalone`（疑点→查证闭环）与 `references_fulltext`（`key_facts`／`summaries`／`fulltext_blocks` 抽取），不得仅作声明；命中与未命中逐题留痕，命中须与全文库交叉复核。
- **FR-034 全局防垃圾入库与 CI 修订**：新增全局规范任务——禁止 rust 二进制（`target/`、`*.exe`／`*.dll`／`*.rlib`／`*.pdb`／`*.obj` 等）与构建垃圾入库；补 `.gitignore` 忽略规则与 CI 门禁（tracked-binary／artifact 扫描），修订 CI workflow；沿用禁旁路副本纪律。
- **FR-035 定稿子节标题重拟（008-21，v1.8.0 增，ykla 2026-12-23 令）**：对 008 定稿（`status: filled` 或 `closed`；2026-12-23 实测 10,008 小节，75 卷；不含 `skeleton`）逐题重拟子节标题，**只拟题**、不改正文与卷／章／节三级题、不改结构。①合格标准以第一卷第 1—10 章 370 题现有题面为参照（学术名词性论题短语、信息完整、长短参差），并符《小节建制与题名规则》T1—T7／C1—C8／S1—S4；②每子节先拟 5 候选（排除旧题、互不雷同），按 FR-029 五维 T／C／S／D／R 评分择优 1 题（T≥4、S≥4，同分取 R）；③依据限已填充正文、卷题、章题、节题、既有子节题（`outline.txt`／`design/V{NN}.tsv`／树件文件名为现行旧题真值；`title-design/V{NN}.tsv` 为历史台账，滞后时以现行题面为准）及必要库检／联网核证；④独立子任务编号 008-21，与 008-1—008-10 并行不冲突；本线只写 `映射/title-design/final-rev/` 与 `wave2/008-21-*`，全局面由合并者单写（T312 链落账）；⑤改题进度单独标识于 `wave2/008-21-改题进度.tsv`（状态前缀 `TR-`），不并入 `组级进度台账.tsv` 的十组状态；⑥树内 H1 与台账题面漂移（2026-12-23 实测 3,529 件，定稿面 1,138 件）由落账同批以新题统一重写 H1；⑦正文快照 `content_sha256` 变化者置 `TR-STALE` 重拟；⑧每 3 章或卷末成批提交 ykla 验收，未验收不落账；验收通过后落账走 T312 装配、九件、三套浏览器回归、第十件与 `title.ok`／`approvals` 重签；`skeleton` 转 `filled` 后按同规则追补。

## 3. 非功能需求

- **NFR-001 全量覆盖**：claim 与 doubt 判定覆盖率 100%，无静默跳过。
- **NFR-002 可复现**：给定判据版本与目标集版本，重跑得同结果；随机性来源固定种子。
- **NFR-003 不损原文**：`quote`／`claim_text` 逐字保真；改写只限格式与归属字段。
- **NFR-004 门禁通过**：第四十九件、写库门禁、数据结构门禁、审计表完整性门禁全 PASS。
- **NFR-005 安全**：SQL 全部参数绑定，禁拼接／format／f-string 组装。
- **NFR-006 规模**：49.8 万条判定在分批下可收敛，单批可中断可续跑。
- **NFR-007 留痕**：每条删除与改写可追溯到批号、判据版本与批准人。
- **NFR-008 不新建根目录**：产物落既有目录。
- **NFR-009 长期工具链 Rust**：长期运行的判定／对账／归一／报表工具一律 Rust，工作区级 `unsafe_code = "forbid"`；第三方依赖版本锁定并审计；Python 仅限临时脚本且不入库。
- **NFR-010 质量可复现**：给定判据版本、评分锚点与评审记录，可复算 Q 与五态；评审分歧裁决链可追溯。
- **NFR-011 一致率**：单评＋机判预核＋每批 ≥10% 人工抽检；抽检一致率每批 ≥0.80，关键批（首次／判据变更／抽检不合格）双人复核加权 Kappa ≥0.80，未达标该批重评并回训判据。

## 4. 需求自检

- FR-001 目标集 → FR-003 判定 → FR-004 处置，链路闭合。
- FR-005／006／007／008 覆盖双库与原始库四类关联。
- FR-011 九表为组间契约，满足 Wave 2 十组并行不互等；分组输出与单点合并（FR-014）保证写入面不冲突。
- FR-016—FR-020 覆盖质量评价、逐条人工、既有复核、补全条款与 Rust 工具链。
- FR-021／FR-022 覆盖可追溯双射与身份稳定，依据 v3.0 公理化 30 命令 0 mismatch。
- FR-023 覆盖双层形式验证（Alloy＋核心 Lean），Lean 构建 7 jobs success。
- FR-024—FR-028 覆盖合并后卷域综合组端到端、骨架填充（8.2）、子节改题（8.3）、162 剩余任务吸收与合并域公理化重算；每组卷域自足、组间仅经契约。
- FR-029—FR-034 覆盖改题 5 候选择优、改题进度置空、严格填充完整度、逐项目质量评价矩阵、疑库＋全文库调用、全局防垃圾入库与 CI 修订。
- FR-035 覆盖 008-21 定稿子节标题重拟独立线，与 008-1—008-10 并行、进度单独标识、落账走既有 T312 链。
- 每条 FR 均有 `checklist.md` 对应二值判据。

## 5. 关键实体

| 实体 | 含义 | 关键属性 |
| ---- | ---- | -------- |
| target_set | 75 卷四级目标 | target_uid（主键）、target_id（显示码）、title、level、path、topic_tag、target_set_ver |
| slot_assignment | claim 落位判定 | claim_id、target_uid、T/E/F、A/P、verdict、criteria_ver、target_set_ver、batch |
| source_reconciliation | 原始库对账 | claim_id、source_id、hash_match、diff_class |
| doubt_claim_link | 双库互指 | doubt_id、claim_id、link_basis、confidence |
| quarantine_claim_008 | 不合格归档 | 原行快照、reason、batch |
| doubt_review_008 | 释疑四态 | doubt_id、verdict、target_id、basis |
| quality_score | 六维评分 | claim_id／doubt_id、T/E/A/F/P/L、Q、verdict、criteria_ver、reviewer_a、reviewer_b、adjudicator |
| target_identity | 目标身份层 | target_uid（不可变）、level、parent_uid、path（可变）、title（可变）、title_version、alias（old_path） |
| fill_link | 可追溯链接（claim 侧唯一、target 侧可多） | target_uid、claim_id、filled（布尔）、block_no、batch、审计戳 |
| skeleton_state | 骨架状态（并入 8.2） | subsection_id、status（filled／skeleton／closed）、exceptions_status、closed_at、closed_ref |
| title_version | 题名版本（并入 8.3） | target_uid、title、version、changed_at、approval |
| surplus_block | 旧树挂账块 | source_file、host_subsection、disposition、judged_at、batch |
| title_candidate | 改题五候选（FR-029） | target_uid、candidate_no（1—5）、title、T/C/S/D/R 五维分、selected（布尔）、reason、batch |
| quality_eval | 逐项目评价（FR-032） | item_type、item_id、metrics、score、threshold、standard_anchor、verdict |
| global_guard | 全局防垃圾（FR-034） | guard_type（binary／artifact／junk）、pattern、ci_job、verdict |
| final_title_review | 定稿子节标题重拟台账（008-21 过程件，FR-035） | subsection_id、vol、旧题、五候选、五维分、selected、reason、content_sha256、batch、state（TR-*） |

## 6. 假设

- 现行 75 卷口径以 `index.html` doc-metrics 与 `outline.txt` 为准。
- `mapping.duckdb` 与 reference 映射表可支撑旧 24 卷→75 卷映射，缺口需实测。
- 语义判定可采用离线模型或人工，二者均须留痕并可复现。
- 九张契约表可建于 claim 库内（同库事务便于回退）或独立库（需登记 registry），建库方案在 008-0 决策并登记；字段级定义见 `data-model.md`，版本入契约登记表。
