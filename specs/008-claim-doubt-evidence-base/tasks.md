# 任务清单：claim 库与释疑库证据基座重建＋大纲填充（008，v1.3 合并版）

**规格**：`specs/008-claim-doubt-evidence-base/spec.md`
**计划**：`specs/008-claim-doubt-evidence-base/plan.md`
**验收**：`specs/008-claim-doubt-evidence-base/checklist.md`
**建议书**：`01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md`
**日期**：2026-12-02｜**风险级别**：高｜**复核轮次**：2
**批准状态**：ykla 2026-12-02 批准立项与三项决策；同日令合并 Task 8.2／8.3 与吸收 162 剩余任务，重排 A 卷域综合组 8 组；**v2.1 新增口径（FR-029—034）经 ykla 2026-12-02 全量批准**。任务默认未开工，执行另行明示。

**分组原则（A 卷域综合组）**：008-1 基座与判据（Wave 0／0.5，跨卷域）＋ 008-2—008-7 六卷域综合组（Wave 1，各约 12—13 卷，端到端）＋ 008-8 收尾（Wave 2）。原 008 功能组任务（旧 T201—T708）已并入下述 008-1 与“卷域综合组标准包”，旧编号作废，不另保留。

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
- [x] T010 合并域重跑公理化 Alloy 四模型并重绑证书（FR-028；见 §十五；26 命令 MISMATCH 0，证书 version v2.0-merge）

## 008-1 基座与判据（Wave 0／0.5）

- [ ] T101 只读勘察：`outline.txt` 四级结构与磁盘树一致性；量出卷／章／节／小节与 `filled`／`skeleton`／`closed`（FR-001、FR-025）
- [ ] T102 抽 `target_set`：为每个 active 小节生成 `target_id`、题名、层级、路径、主题标签（FR-001）
- [ ] T103 主题标签映射：按 75 卷主题域打 BSD 血统／Linux 锚定／比较类标签（FR-002）
- [ ] T104 固化 `criteria_dict` v0：T／E／F 三判据规则、阈值、版本号（FR-002）
- [ ] T105 冻结六表 schema：主键、外键、索引、`criteria` 与 `target_set` 版本列（FR-011）
- [ ] T106 决策六表落点并登记 `folder_db_registry.csv`／`schema_meta`（FR-009、FR-011）
- [ ] T107 写库门禁基线：`dbtool audit guard` PASS 证据（FR-012）
- [ ] T108 冻结 `quality-rubric.md` v1：六维权重、1／3／5 锚点、五态阈值（FR-016）
- [ ] T109 建 Rust crate `crates/claimaudit`：workspace 成员、`unsafe_code = "forbid"`、`--dry-run` 默认、子命令骨架（FR-020）
- [ ] T110 `criteria_dict` 增补全条款与五态守序链（FR-019、FR-003）
- [ ] T111 身份层 `target_identity`：不可变 `target_uid`、`parent_uid`、`path`、`title`、`title_version`、`alias`（FR-022）
- [ ] T112 `fill_link` 表：target_uid↔claim_id 一一对应、filled 标记、审计戳（FR-021）
- [ ] T113 身份稳定校验器 `audit_target_identity`：uid 唯一、路径别名无冲突、无悬空（FR-022）
- [ ] T114 导入 162 S0 状态机与 P0 前置：`closed` 机入规则、`surplus` 四列、`exceptions` 基线对齐（FR-025、FR-027）
- [ ] T115 卷域划分：按 §四 LPT 均衡切 6 卷域组（约 12—13 卷/组，卷为不可分单元，同卷章不跨组），冻结 `卷域划分表`（FR-014、FR-024）
- [ ] T116 全局初判归卷：`claimaudit` 批量语义匹配 claim→卷／节，产 `slot_assignment` v0（49.8 万分批）；无匹配者入出范围候选（FR-003、FR-024）
- [ ] T117 公理化重算：合并域 Alloy 四模型跑批＋重绑 `certificate.json`（FR-028）
- [ ] T118 Lean 层：待 elan 工具链重装后补建核心见证／不变式（FR-023、FR-028）
- [ ] T119 发布判据 v0＋目标集 v0＋卷域划分表，通知 Wave 1 六组开跑（FR-014）
- [ ] T120 判据升 v1：Wave 2 对差异集增量复跑（FR-002、FR-014）
- [ ] T121 改题台账置空准备：`title-design/V*.tsv` 的 `status` 列**仅置空**（保留 `title`／`thesis`；`approvals.tsv` 与 `approved/*.ok` 保留对照），为 FR-029 重拟起点（FR-030；执行待启动明示）
- [ ] T122 建质量评价矩阵 `quality-eval-matrix.md`：逐项目 × GB/T 7713.2／15835／7714／148＋CY/T 154＋ISO 690／999／15489／25012／16363＋FAIR＋IEEE（FR-032）
- [ ] T123 全局防垃圾规格：`.gitignore` 防二进制／构建垃圾规则集＋CI tracked-binary 扫描方案（FR-034；规格层）

## 卷域综合组标准包（008-2—008-7 各执行一遍，端到端）

> 每组以其卷域（`卷域划分表`）为界，T301—T316 全量适用于本卷域；六组并行。卷为不可分单元。

- [ ] T301 本卷域 claim 精判：`claimaudit` 分批，双人独立六维五态，写 `slot_assignment`（FR-003、FR-017）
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
- [ ] T315 批台账：`changelog` → 92 §十一 → 98 §十一（FR-013）
- [ ] T316 卷级回归 6/6＋门禁矩阵（§八）＋第四十三件 D1—D6（FR-025、NFR-004）
- [ ] T317 每子节 5 候选→择优：先 V75 第 1 章样本供审，再卷内全量；五维 T/C/S/D/R 评分＋选中理由，写 `title_candidate`（FR-029）
- [ ] T318 严格填充：有图必嵌源图（题注＋来源）＋≥2 段完整长引文＋正文 ≥1200 字＋GB/T 7714 全著录＋符 GB/T 7713.2 体例；不足不得 `filled`（FR-031）
- [ ] T319 疑库＋全文库系统调用：`doubts_standalone` 疑点→查证、`references_fulltext` key_facts／summaries／fulltext_blocks 抽取并交叉复核，命中与未命中逐题留痕（FR-033）

## 008-8 收尾（Wave 2）

- [ ] T801 交叉复验 008-2—008-7 全量自我复核结论，判据 FAIL 退回补正（FR-024）
- [ ] T802 总验收闸门：五态 100% 覆盖、可填充集 100% 可追溯、一一对应双向闭合、无幽灵／漏登／重复（FR-021）
- [ ] T803 硬删批次：审计闭合后按批删除，`12-数据库备份/` 专项槽＋逐条台账（FR-004、FR-015）
- [ ] T804 骨架清零与改题一致性终检：全库 `skeleton`＝0、`title` 改账与 `alias` 无悬空（FR-025、FR-026）
- [ ] T805 证书重签：`certificate.json` 绑定合并域新快照与模型哈希（FR-028）
- [ ] T806 `checklist.md` 全过收口（FR-013）
- [ ] T807 第四十九件 `audit_spec_pairing --check` PASS（NFR-004）
- [ ] T808 第五十件 `audit_rust_unsafe --selftest → --check` PASS（NFR-009）
- [ ] T809 `claimaudit` 工具登记：`build_tool_registry.py`／`audit_tool_registry.py`／`脚本与命令/README.md`（FR-020、NFR-009）
- [ ] T810 总台账与 `changelog.duckdb` 收口（FR-013）
- [ ] T811 整体再计算：合并域＋新需求（5候选择优、严格填充、质量矩阵、防垃圾）后总重跑 Alloy 并重签证书（FR-028、FR-034）

## 全局规范任务（FR-034，跨组常备）

- [ ] T901 落地 `.gitignore` 防二进制／构建垃圾：`target/`、`*.exe`/`*.dll`/`*.rlib`/`*.pdb`/`*.obj`/`*.o`/`*.a`/`*.so`/`*.dylib`、`_tmp/`、`script/`、`*.bak*`（执行待启动明示）
- [ ] T902 修订 CI：新增 tracked-binary／artifact 扫描作业，命中即 fail；docs 门禁与既有 CI 兼容（执行待启动明示）

## 依赖与并行

- Wave 0：008-1（T101—T115、T117—T119）先完成，发布判据 v0、目标集 v0、卷域划分表与公理化结果。
- Wave 0.5：008-1（T116）全局初判归卷，产 `slot_assignment` v0。
- Wave 1：008-2—008-7 六卷域组并行，各跑标准包 T301—T316；claim 与对账以 `claim_id` 异步连接。
- Wave 2：008-8（T801—T810）收尾；008-1（T120）判据升 v1 对差异集增量复跑。
- 组间只经六表、`target_set`、判据版本与卷域划分表通信；卷为不可分单元。