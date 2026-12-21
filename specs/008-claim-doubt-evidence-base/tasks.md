# 任务清单：claim 库与释疑库证据基座重建＋大纲填充（008，v3.2 二十组版）

**规格**：`specs/008-claim-doubt-evidence-base/spec.md`
**计划**：`specs/008-claim-doubt-evidence-base/plan.md`
**验收**：`specs/008-claim-doubt-evidence-base/checklist.md`
**建议书**：`01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md`
**日期**：2026-12-02｜**风险级别**：高｜**复核轮次**：2
**批准状态**：ykla 2026-12-02 批准立项与三项决策；同日令合并 Task 8.2／8.3 与吸收 162 剩余任务，重排 A 卷域综合组 8 组；**v2.1 新增口径（FR-029—034）经 ykla 2026-12-02 全量批准**；**v3.0 四项裁定（可追溯双射／入纲素材块／全量等量拆分／分组输出单点合并）与 v3.1 十组拆分（008-2—008-11，收尾改 008-12）经 ykla 2026-12-02 批准**。**2026-12-21 状态：Wave 1 收尾；Wave 2 二十组建账（READY），先清障后以 008-14 试点。**2026-12-21 ykla 批准 v3.2：Wave 1 008-2—008-11 收尾；重拆 Wave 2 二十卷域组 008-1—008-20；Wave 0 基座改 008-0、最终收尾改 008-99；FR-017／NFR-011 单评＋抽检；FR-031 分层验收**；**2026-12-21 后令：批准 20 线并行轮转支持与 10 个子代理授权，二十组均 READY（开工前遗留已清，本批不推进）**。

**分组原则（A 卷域综合组）**：Wave 0／0.5 基座 **008-0**（跨卷域）＋ Wave 1 旧十卷域综合组 **008-2—008-11**（2026-12-21 收尾，任务书留档 `wave1/`；结转 Wave 2）＋ Wave 2 二十卷域综合组 **008-1—008-20**（按剩余工作量等量 LPT 划分，卷不可分，端到端；任务书 `wave2/008-1..008-20-卷域综合组任务书.md`，划分表 `05-卷册大纲/映射/卷域划分-wave2-20组.tsv`）＋最终收尾 **008-99**（Wave 3）。原 008 功能组任务（旧 T201—T708）已并入下述 008-0 与“卷域综合组标准包”，旧编号作废，不另保留。

## Phase 0 立项（已完成）

- [x] T001 形成建议书 008：意图确证、现状测绘、可填充性判据、分组分解（FR-001）
- [x] T002 建立 `spec.md`：FR-001—FR-015、NFR-001—NFR-008（FR-001—FR-015）
- [x] T003 建立 `plan.md`：技术路线、文件地图、组契约、门禁、回退（FR-014）
- [x] T004 建立 `tasks.md`：分组任务与依赖（FR-014）
- [x] T005 建立 `checklist.md`：二值判据（FR-003）
- [x] T006 `specs/README.md` 增 008 行（FR-001）
- [x] T007 跑第四十九件 `--selftest` 与 `--check`（NFR-004）

## Phase 0.5 合并重排（本批）

- [x] T008 合并 Task 8.2／8.3 入 008，重排 A 卷域综合组 8 组；四件套同步升版 v1.3（FR-014、FR-024）
- [x] T009 吸收 162 号文剩余任务；162 转历史参照加指针注，正文不改不删（FR-027）
- [x] T010 合并域重跑公理化 Alloy 四模型并重绑证书（FR-028；见 §十五；v2.0 为 26 命令 MISMATCH 0，证书 v2.0-merge；v3.0 见 T117）

## 008-0 基座与判据（Wave 0／0.5）

- [ ] T101 只读勘察：`outline.txt` 四级结构与磁盘树一致性；量出卷／章／节／小节与 `filled`／`skeleton`／`closed`（FR-001、FR-025）
- [ ] T102 抽 `target_set`：为每个 active 小节生成 `target_id`、题名、层级、路径、主题标签（FR-001）
- [ ] T103 主题标签映射：按 75 卷主题域打 BSD 血统／Linux 锚定／比较类标签（FR-002）
- [ ] T104 固化 `criteria_dict` v0：T／E／F 三判据规则、阈值、版本号（FR-002）
- [ ] T105 冻结九表 schema：主键、外键、索引、`criteria` 与 `target_set` 版本列（FR-011、NFR-002）
- [ ] T106 决策九表落点并登记 `folder_db_registry.csv`／`schema_meta`（FR-009、FR-011）
- [ ] T107 写库门禁基线：`dbtool audit guard` PASS 证据（FR-012）
- [ ] T108 冻结 `quality-rubric.md` v1：六维权重、1／3／5 锚点、五态阈值（FR-016）
- [ ] T109 建 Rust crate `crates/claimaudit`：workspace 成员、`unsafe_code = "forbid"`、`--dry-run` 默认、子命令骨架（FR-020、NFR-005、NFR-009）
- [ ] T110 `criteria_dict` 增补全条款与五态守序链（FR-019、FR-003）
- [ ] T111 身份层 `target_identity`：不可变 `target_uid`、`parent_uid`、`path`、`title`、`title_version`、`alias`（FR-022）
- [ ] T112 `fill_link` 表：claim 侧唯一、target 侧可多（≤12 块）、filled 标记、审计戳（FR-021）
- [ ] T113 身份稳定校验器 `audit_target_identity`：uid 唯一、路径别名无冲突、无悬空（FR-022）
- [ ] T114 导入 162 S0 状态机与 P0 前置：`closed` 机入规则、`surplus` 四列、`exceptions` 基线对齐（FR-025、FR-027）
- [ ] T115 卷域划分：T115a 按骨架／卷数预分旧 10 组（Wave 1）；T115b 已按剩余工作量等量 LPT 复平衡并冻结 Wave 2 二十组（`卷域划分-wave2-20组.tsv`，负载 901—913）；`claim_count` 已回填 v0 归卷 92,897 条（13 卷），UNDECIDED 405,562 条待 T301 归卷，claim 复平衡结构性推迟至 T301 后一次（不阻塞开工）（FR-014、FR-024）
- [ ] T116 全局初判归卷：按 T124（元数据路由）→ T125（语义精化）两段执行，产 `slot_assignment` v0（49.8 万分批，可中断续跑）；无匹配者入出范围候选（FR-003、FR-024、NFR-006）
- [x] T117 公理化重算：合并域 Alloy 四模型跑批＋重绑 `certificate.json`（FR-028；v2.0 见 T010；v3.0-traceable 已重跑，30 命令、MISMATCH 0）
- [x] T118 Lean 层：v3.0 定义已移植并重建，`lake build` 7 jobs success（FR-023、FR-028）
- [ ] T119 发布判据 v0＋目标集 v0＋卷域划分表，通知 Wave 1 十组开跑（历史；Wave 2 二十组按 `wave2/` 任务书启动）（20 线并行轮转，已批准 20 线轮转支持与 10 子代理）（FR-014）
- [ ] T120 判据升 v1：最终收尾 Wave 3 对差异集增量复跑（FR-002、FR-014）
- [ ] T121 改题台账置空准备：**按卷惰性置空**——某卷进入作业前，把 `title-design/V{NN}.tsv` 的 `status` 存入新列 `status_pre008`，再将 `status` 置空；同批重签 `approved/V{NN}.title.ok`＋`approvals` 重批行，避免 `ledger_sha256` 失效阻断合并器（FR-030；执行待启动明示）
- [ ] T122 质量评价矩阵升版 `quality-eval-matrix.md` v2：16 实体 × 标准；修 GB/T 7713.2 名称、GB/T 148 限定，补 GB/T 15834 与史学规范（FR-032）
- [ ] T123 全局防垃圾规格：`.gitignore` 防二进制／构建垃圾规则集＋CI tracked-binary 扫描方案（FR-034；规格层）
- [ ] T124 元数据路由（Wave 0.5 前段）：按 `raw_source.source_db`／`namespace`／`source_chapter`／`entity` 规则归卷，产 `slot_assignment v0a`（FR-003、FR-024）
- [ ] T125 语义精化（Wave 0.5 后段）：对无规则命中者做语义匹配，产 `slot_assignment v0b`；无匹配者入出范围候选（FR-003、FR-024）
- [ ] T126 双库互指契约：建 `doubt_claim_link` schema（claim_id／dual_marker_id／关键词＋时间窗／confidence）＋`outline_path` 归一规则（旧路径与非卷路径）（FR-006）
- [ ] T127 两库口径归一：`schema_meta`、字段口径、证据等级 L1—L5、命名、`claim_type` 枚举统一并登记；改 schema 走 ADR（FR-009）

## 卷域综合组标准包（Wave 2 008-1—008-20 各执行一遍，端到端；Wave 1 旧组留档）

> 每组以其卷域（`卷域划分表`）为界，T301—T325 全量适用于本卷域；二十组并行轮转（ykla 2026-12-21 批准 20 线轮转支持；10 子代理授权）。卷为不可分单元。
> **执行顺序**：T317（5 候选）→T311（改题落账）→T312（装配门禁）→T301—T310（精判／疑库／对账／填充）→T313—T316（链接／复核／台账／回归）→T320—T325（互指／纠正／重评／疑库辅助／章批验收／组内对账）。**先改题后填充**，不得反转。

- [ ] T301 本卷域 claim 精判：`claimaudit` 分批，机判预核＋单评（`reviewer_b=single-review-<日期>`）＋每批 ≥10% 抽检，六维五态，写 `slot_assignment`（FR-003、FR-017、NFR-010、NFR-011）
  - **008-2 机判 v1 已跑（2026-12-06）**：`claimaudit judge --group 2`，12 236 条入 `slot_assignment_g2`；人工双盲签署未完成（`reviewer_b=machine-pending-human`）。口径见 `judge-engine-v1.md`。
- [ ] T302 本卷域疑库：`doubts_to_resolve` 四态（保留／落位／关闭／不合格），写 `doubt_review_008`（FR-005）
- [ ] T303 本卷域对账：`evidence.quote`／`text_hash` ↔ `raw_source` ↔ 本地原件行，差异四分类，写 `source_reconciliation`，E 回填（FR-008）
- [ ] T304 旧卷号映射：本卷域涉 vol 1—24 者经 `mapping.duckdb`／reference 表归一，缺口留痕不猜（FR-007）
- [ ] T305 P1 库内交叉复核＋旧大纲前置轮：核心四库＋二级库按触发；`surplus` 挂账再判读（FR-025）
- [ ] T306 P2 联网补证：全题面逐条检索留档；查重四键；≥2 独立来源；禁引来源置 `banned_source`（FR-025）
- [ ] T307 P3 入纲落块：按块规则写 ROW_MINE／DOC_MINE，≤12 块且 ≤16,797 B；`write_guard()`（FR-025）
- [ ] T308 P4 回填收口：树内 `status: filled`／`closed`＋`unresolvable`；`exceptions`／`supplement` 台账守恒（FR-025）
- [ ] T309 P5 残余处置：`unresolvable` 走查证；结构处置仅串行窗口报批（FR-025）
- [ ] T310 空骨架清零验证：本卷域 `status: skeleton` 计数＝0（FR-025）
- [ ] T311 子节标题重拟（8.3）：按判据源改题，`title_version` 留史、改号旧路径入 `alias`（FR-026）
- [ ] T312 装配与门禁：`assemble_index.py` → 九件 → 三套浏览器回归 → 第十件（FR-026）
- [ ] T313 `fill_link` 写入与去重：合格者入纲，REJECTED／UNDECIDED 零入纲，同哈希至多一条（FR-021）
- [ ] T314 组内全量自我复核：覆盖／一致／可复算／留痕四判据，未闭合不交付（FR-024）
- [ ] T315 批台账：`changelog` → 长线任务总登记表（008 行）；**仅大纲面变更**同步 92 §十一，claim 批次不写 92／98（FR-013、NFR-007）
- [ ] T316 卷级回归 6/6＋门禁矩阵（§八）＋第四十三件 D1—D6（FR-025、NFR-004）
- [ ] T317 每子节 5 候选→择优：先 V75 第 1 章样本供审，再卷内全量；五维 T/C/S/D/R 评分＋选中理由，写 `title_candidate`（FR-029）
  - **标题长度口径（ykla 2026-12-13 裁定，全局）**：每个英语单词算 1 字；空格、标点、数字不计；CJK 每字 1；40 字上限不变。第三十九件已按此实现：C8e 阈值调高至 80%；J1 过短标题全部重新拟定；B6 越界允许豁免。各卷拟题、自检与批次收口一律采用此口径，并处理本卷过短标题（新口径下 B6 下限 6 字为硬线，J1 节题下限 8 字由结构线重拟）。
- [ ] T318 严格填充：有图必嵌源图（题注＋来源）＋≥2 段完整长引文＋入纲块正文 ≥1200 字＋GB/T 7714 全著录＋符 GB/T 7713.2 体例；不足不得 `filled`（FR-031、NFR-003）
- [ ] T318b FR-031 分层验收：按 A／B／C 材料分诊——A 档严格填；B 档先 T306 补证后重判；C 档专项 T306 补证（不计成本），仍不足走 `exceptions`→`unresolvable／closed`（FR-031、T309）
- [ ] T319 疑库＋全文库系统调用：`doubts_standalone` 疑点→查证、`references_fulltext` key_facts／summaries／fulltext_blocks 抽取并交叉复核，命中与未命中逐题留痕（FR-033）
- [ ] T320 双库互指写入：按 T126 契约写 `doubt_claim_link_g{N}`，锚 claim_id／dual_marker_id／关键词＋时间窗；同步归一 `outline_path`（FR-006）
- [ ] T321 大纲同步纠正：本卷域与新判据冲突的挂靠、删并、改题同批纠正，走装配与九件门禁（FR-010）
- [ ] T322 既有结论重评：本卷域 `resolved`／`supported`／`rejected`／归档结论一律重评，差异列裁定清单（FR-018）
- [ ] T323 疑库辅助面核验：`non_doubt_markers`（1 302）与 `doubts_archive_20260924`（64）逐条核验，与 `doubts_to_resolve` 四态交叉（FR-005）
- [ ] T324 章批验收：每 3 章完成（迁移＋填充＋门禁）后提交 ykla 验收请求；未获验收不得开始下一批（162 §15.3.3）
- [ ] T325 组内输出与对账：写本组输出库（`*_g{N}`），跑行数守恒、主键唯一、无孤儿、无重复哈希对账（Q4；FR-011、FR-014）

## 008-99 最终收尾（Wave 3）

- [ ] T801 交叉复验 Wave 1／Wave 2 各组（008-2—008-11 与 008-1—008-20）全量自我复核结论（全量、不分层抽样），判据 FAIL 退回补正（FR-024）
- [ ] T802 总验收闸门：五态 100% 覆盖、可填充集 100% 可追溯、可追溯双向闭合、无幽灵／漏登／重复（FR-021）
- [ ] T803 硬删批次：审计闭合后按批删除，`12-数据库备份/` 专项槽＋逐条台账（FR-004、FR-015）
- [ ] T804 骨架清零与改题一致性终检：全库 `skeleton`＝0、`title` 改账与 `alias` 无悬空（FR-025、FR-026）
- [ ] T805 证书重签：`certificate.json` 绑定合并域新快照与模型哈希（FR-028）
- [ ] T806 `checklist.md` 全过收口（FR-013）
- [ ] T807 第四十九件 `audit_spec_pairing --check` PASS（NFR-004）
- [ ] T808 Rust 工具链验收：第五十件 `audit_rust_unsafe --selftest → --check`、`cargo fmt --check`、`cargo clippy -- -D warnings`、`cargo test`、`cargo deny check`、`cargo geiger` 全 PASS（NFR-009）
- [ ] T809 `claimaudit` 工具登记：`build_tool_registry.py`／`audit_tool_registry.py`／`脚本与命令/README.md`（FR-020、NFR-009）
- [ ] T810 总台账与 `changelog.duckdb` 收口（FR-013）
- [ ] T811 整体再计算：合并域＋新需求（5候选择优、严格填充、质量矩阵、防垃圾）后总重跑 Alloy 并重签证书（FR-028、FR-034）
- [ ] T812 单点合并与对账：Wave 2 008-1—008-20 各组输出库按 `claim_id`／`target_uid` 全序并入主库；校验 schema 版本、行数守恒、主键唯一、无孤儿、无重复哈希；合并对账表 0 差异（Q4；FR-011、FR-014）

## 全局规范任务（FR-034，跨组常备）

- [ ] T901 落地 `.gitignore` 防二进制／构建垃圾：`target/`、`*.exe`/`*.dll`/`*.rlib`/`*.pdb`/`*.obj`/`*.o`/`*.a`/`*.so`/`*.dylib`、`_tmp/`、`script/`、`*.bak*`（FR-034；执行待启动明示）
- [ ] T902 修订 CI：新增 tracked-binary／artifact 扫描作业，命中即 fail；docs 门禁与既有 CI 兼容；同步 duckdb 版本钉定（FR-034；执行待启动明示）

## 依赖与并行

- Wave 0：008-0（T101—T115、T117—T119、T121—T123、T126—T127）先完成，发布判据 v0、目标集 v0、卷域划分表（T115a）与公理化结果。
- Wave 0.5：008-0（T116＝T124→T125）全局初判归卷，产 `slot_assignment` v0；T115b 按 claim 数等量复平衡。
- Wave 1（历史）：008-2—008-11 十卷域组（2026-12-21 已收尾；任务书 `wave1/` 留档；未完成项全部结转 Wave 2）。
- Wave 2：008-1—008-20 二十卷域组（`wave2/` 任务书；`卷域划分-wave2-20组.tsv` 分卷；20 线并行轮转已批准，10 子代理授权；开工前遗留已清，二十组均 READY，本批不推进；各组写本组 `w2g` 输出库，`claimaudit --wave2 --group N` 就绪）；claim 与对账以 `claim_id` 异步连接。
- Wave 3：008-99（T801—T812）最终收尾，含 T812 单点合并与对账；008-0（T120）判据升 v1 对差异集增量复跑。
- 组间只经九表、`target_set`、判据版本与卷域划分表通信；卷为不可分单元；全局面仅合并者单写。
