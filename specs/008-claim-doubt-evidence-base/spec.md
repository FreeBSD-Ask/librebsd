---
spec_id: "008"
title: claim 库与释疑库证据基座重建（建议书 008 执行规格）
recommendation: 01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md
task_book: 01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md
version: 1.2.0
status: approved
owner: ykla
created: 2026-12-02
updated: 2026-12-02
revision: 2026-12-02 v1.2 公理化计算 PASS（Alloy 6.2.0，26 命令 0 mismatch）：新增第五态 NEEDS_COMPLETION；新增 FR-021 一一对应双向复核与去重、FR-022 目标身份稳定层（uid 键，题名／路径可变）；修补旧四态不穷尽与四条件不足推 Q 两处缺口
goals: [1, 2, 3, 4, 5, 6, 7]
---

# 规格：claim 库与释疑库证据基座重建（008）

**Feature**：`specs/008-claim-doubt-evidence-base/`
**建议书**：`01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md`
**创建**：2026-12-02
**状态**：approved（目的层＝证据基座重构；处置＝分层；分组＝7 组；执行另行明示启动）
**批准**：ykla 2026-12-02 批准三项决策与最终判据（每条须可填充进既有 05 大纲子节且合格，无法填充即不合格、允许删除）。

## 0. 意图确证（档 A 摘要）

- **用户原话（逐字）**：清洗验证统一复核 claim 库，释疑库，如何交叉关联他们。目标：删除与项目主题无关内容，参见 05 大纲拟定主题，纯粹 Linux 史（且无法用于比较）。允许删除，改写等等。全量逐条复核，与本地原始数据库交叉复核关联。不计成本代价。最终目的是每条都能填充进既有 05-大纲子节，且符合要求。无法填充的一律不合格允许删除。将任务分 4-7 组，008-1/2/3/4/5/6/7 组与组可并行推进。
- **目标**：两库重建为可审计证据基座；可填充性为唯一验收闸门；全量逐条；与本地原始库交叉对账；七组并行。
- **非目标**：不改写史实结论；不编纂正文；不新建根目录；不设定时任务；不手改目录装配产物。
- **验收判据**：FR-001—FR-015 现行；`checklist.md` 全过；第四十九件 PASS。
- **手段自由度**：DuckDB 2.0.1、Python 3.15 标准库、`dbtool`、语义判定（模型或人工，留痕）、Tavily／官方源。
- **未知／[待验证]**：见建议书 §八 U-01—U-06。

## 1. 范围

### 1.1 范围内

- `04-现代研究文献/historical_claims.duckdb` 全部 34 表。
- `04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb` 全部 6 表。
- 现行 75 卷大纲目标集抽取（只读）与新旧大纲相关条目纠正。
- 三张新审计表与目标集表的建立、索引、门禁。
- 本地原始库交叉对账（`original_sources`、各项目库、`references_fulltext` 等经 `raw_source` 指向者）。

### 1.2 范围外

- 正文层编纂（红线 1）。
- `05-卷册大纲/目录/index.html` 装配产物手改（改走装配器）。
- 未由 `raw_source` 指向的外部库。

## 2. 功能需求

- **FR-001 目标集抽取**：从 `05-卷册大纲/目录/data/outline.txt` 与磁盘树抽取 active 四级目标集（卷／章／节／小节），落 `target_set` 表，含 `target_id`（卷.章.节.小节）、题名、层级、路径、主题标签。目标集为落位判定的唯一目标。
- **FR-002 判据字典**：落 `criteria_dict` 表，固化三判据 T（主题相符）／E（证据充分）／F（格式合规）的判定规则、阈值与版本；判据版本随目标集版本绑定。**允许补全**：claim 无须自带完整五字段，只须可补全；补全后须过 F 与质量阈值（FR-019）。
- **FR-003 落位判定**：对每条 claim 输出 `slot_assignment`：候选 `target_uid`、`match_score`、T/E/F 三判据结果、五态 verdict（合格落位／待补证据／待补全／出让待定／不合格归档）、判定批号、判定器版本。五态须 100% 覆盖全部 claim（守序链：拒斥＞合格＞待补证据＞出让待定＞待补全；公理化计算 PASS）。
- **FR-004 分层处置**：不合格者入 `quarantine_claim_008`（保留原行快照与理由）→ 主表标 `out_of_scope`／`unfillable` → 审计闭合后按批硬删；每批前后备份至 `12-数据库备份/` 专项槽。
- **FR-005 释疑库全量复核**：每条 `doubts_to_resolve` 输出 `doubt_review_008`：保留／落位／关闭／不合格四态，含判定依据与对应小节；`non_doubt_markers` 与 `doubts_archive_20260924` 同步核验。
- **FR-006 交叉关联**：建 `doubt_claim_link`（claim↔doubt 双向，锚 claim_id／dual_marker_id／关键词＋时间窗），并修复 `outline_path` 失真（旧路径与非卷路径归一）。
- **FR-007 旧→新映射**：把 `source_chapter` 的 vol 1—24 经 `映射/mapping.duckdb` 与 `映射/reference/` 映射表归一到 75 卷；缺口与多义全部留痕，不用猜测填补。
- **FR-008 原始库对账**：建 `source_reconciliation`，逐条校验 `evidence.quote`／`text_hash` ↔ `raw_source.text_hash` ↔ 本地原件行；差异分四类（缺失／哈希不符／定位器缺口／版本漂移）留痕。
- **FR-009 格式口径归一**：两库 `schema_meta`、字段口径、证据等级（L1—L5）、命名、`claim_type` 枚举统一并登记；改 schema 走 ADR 与写库门禁。
- **FR-010 大纲同步纠正**：对 `05-卷册大纲/` 与 `旧大纲-20261023/` 中与新判据冲突的条目同批纠正（改题、挂靠、删并），走装配与九件门禁链。
- **FR-011 审计表契约**：`target_set`／`slot_assignment`／`source_reconciliation`／`doubt_claim_link`／`quarantine_claim_008`／`doubt_review_008` 六表 schema 冻结，作为七组组间契约；建主键与查询索引。
- **FR-012 写库门禁**：任何批量写库前 `dbtool audit guard --db`，register 类走 `dbtool lock probe→acquire→…→release`；写前写后 `rotate_guard_state.py`。
- **FR-013 台账与变更**：每批写 `changelog.duckdb` 与批次台账；判定器版本、判据版本、目标集版本三者在台账中可复现。
- **FR-014 分批与并行**：按七组分解；claim 全量分批判定（批大小以水位锁与事务可回滚为准）；组间只经六表契约通信。
- **FR-015 可逆与回退**：任一步可回退；硬删前必备份槽与逐条台账；回退演练在首批执行。
- **FR-016 质量评价体系**：建六维质量评分（T 主题／E 证据／A 准确／F 格式／P 溯源／L 可填充），权重与阈值见 `quality-rubric.md`；每行落 `quality_score`（六维分、Q、四态、判据版本、评审批号）；外部锚为 ISO/IEC 25012、ISO 15489、ISO 16363／OAIS、FAIR、档案剔除原则。
- **FR-017 逐条人工判定**：全部 claim 与 doubt 逐条人工评分，不用抽样替代全量；双人独立评分、分歧入第三人裁决；每批统计一致率与加权 Kappa，目标 ≥0.80；不计成本。
- **FR-018 既有项全量复核**：既有 `resolved`／`supported`／`rejected`／`doubts_archive_20260924` 结论不作免检依据，一律重评；重评结论与原结论不一致者单列裁定清单。
- **FR-019 允许补全条款**：claim 可补全至五字段骨架；补全内容须质量合规（F≥4、A≥4、P≥4）方可转合格落位；补全与原文本分开留痕，不篡改原文。
- **FR-020 长期工具链 Rust 化**：008 的长期工具（目标集抽取、落位判定、对账、互指、归一、评分汇总、报表）一律以 Rust crate 实现（`claimaudit`，随工作区 `unsafe_code = "forbid"`）；Python 仅限临时探索，置 `script/` 不入库。
- **FR-021 一一对应双向复核与去重**：05 大纲填充条目与 claim 库须一一对应——每条被填充 claim 至多落一个小节，每个小节至多由一条 claim 填充；`Filled` 标记与真实链接互推（无幽灵、无漏登）；同内容哈希至多一条被链接；`REJECTED`／`UNDECIDED` 不得入纲。公理化计算（`correspondence.als`）PASS 为设计依据。
- **FR-022 目标身份稳定层**：任意层级标题频繁变动，故链接一律键于不可变 `target_uid`，不以题名或路径为键；`title` 保留版本历史、`path` 变动入 `alias`（`old_path→uid`）；拆分／合并须显式重指并留审计；门禁 `audit_target_identity` 校验 uid 唯一、路径／别名无冲突、无悬空／幽灵／重复链接。
- **FR-023 双层形式验证**：Alloy 承担有界全域检查（五态穷尽／互斥／可靠、一一对应、身份稳定、违例可探测）；核心 Lean（不依赖 mathlib）承担机器可验见证与不变式（五态见证、G2 构造性反例、uid 不变、题名非键、去重检测）。两层均须 PASS，证书绑定模型与工具链哈希。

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
- **NFR-010 质量可复现**：给定判据版本、评分锚点与评审记录，可复算 Q 与四态；评审分歧裁决链可追溯。
- **NFR-011 一致率**：双人独立评分的加权 Kappa 每批 ≥0.80，否则该批重评并回训判据。

## 4. 需求自检

- FR-001 目标集 → FR-003 判定 → FR-004 处置，链路闭合。
- FR-005／006／007／008 覆盖双库与原始库四类关联。
- FR-011 六表为组间契约，满足七组并行不互等。
- FR-016—FR-020 覆盖质量评价、逐条人工、既有复核、补全条款与 Rust 工具链。
- FR-021／FR-022 覆盖一一对应与身份稳定，依据公理化计算 PASS（26 命令 0 mismatch）。
- FR-023 覆盖双层形式验证（Alloy＋核心 Lean），Lean 构建 7 jobs success。
- 每条 FR 均有 `checklist.md` 对应二值判据。

## 5. 关键实体

| 实体 | 含义 | 关键属性 |
| ---- | ---- | -------- |
| target_set | 75 卷四级目标 | target_id、title、level、path、topic_tag |
| slot_assignment | claim 落位判定 | claim_id、target_id、T/E/F、verdict、batch |
| source_reconciliation | 原始库对账 | claim_id、source_id、hash_match、diff_class |
| doubt_claim_link | 双库互指 | doubt_id、claim_id、link_basis、confidence |
| quarantine_claim_008 | 不合格归档 | 原行快照、reason、batch |
| doubt_review_008 | 释疑四态 | doubt_id、verdict、target_id、basis |
| quality_score | 六维评分 | claim_id／doubt_id、T/E/A/F/P/L、Q、verdict、criteria_ver、reviewer_a、reviewer_b、adjudicator |
| target_identity | 目标身份层 | target_uid（不可变）、level、parent_uid、path（可变）、title（可变）、title_version、alias（old_path） |
| fill_link | 一一对应链接 | target_uid、claim_id、filled（布尔）、batch、审计戳 |

## 6. 假设

- 现行 75 卷口径以 `index.html` doc-metrics 与 `outline.txt` 为准。
- `mapping.duckdb` 与 reference 映射表可支撑旧 24 卷→75 卷映射，缺口需实测。
- 语义判定可采用离线模型或人工，二者均须留痕并可复现。
- 六个新表可建于 claim 库内（同库事务便于回退）或独立库（需登记 registry），建库方案在 008-1 决策并登记。