# 任务清单：claim 库与释疑库证据基座重建（008）

**规格**：`specs/008-claim-doubt-evidence-base/spec.md`
**计划**：`specs/008-claim-doubt-evidence-base/plan.md`
**验收**：`specs/008-claim-doubt-evidence-base/checklist.md`
**建议书**：`01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md`
**日期**：2026-12-02｜**风险级别**：高｜**复核轮次**：1
**批准状态**：ykla 2026-12-02 批准立项与三项决策；任务默认未开工，执行另行明示。

## Phase 0 立项（已完成）

- [x] T001 形成建议书 008：意图确证、现状测绘、可填充性判据、七组分解（FR-001）
- [x] T002 建立 `spec.md`：FR-001—FR-015、NFR-001—NFR-008（FR-001—FR-015）
- [x] T003 建立 `plan.md`：技术路线、文件地图、七组契约、门禁、回退（FR-014）
- [x] T004 建立 `tasks.md`：七组任务与依赖（FR-014）
- [x] T005 建立 `checklist.md`：二值判据（FR-003）
- [x] T006 `specs/README.md` 增 008 行（FR-001）
- [x] T007 跑第四十九件 `--selftest` 与 `--check`（NFR-004）

## 008-1 基座与判据（Wave 0）

- [ ] T101 只读勘察：`outline.txt` 四级结构与磁盘树一致性，量出卷／章／节／小节总数（FR-001）
- [ ] T102 抽 `target_set`：为每个 active 小节生成 `target_id`、题名、层级、路径、主题标签（FR-001）
- [ ] T103 主题标签映射：按 75 卷主题域给每个目标打 BSD 血统／Linux 锚定／比较类标签（FR-002）
- [ ] T104 固化 `criteria_dict` v0：T／E／F 三判据规则、阈值、版本号（FR-002）
- [ ] T105 冻结六表 schema：主键、外键、索引、`criteria` 与 `target_set` 版本列（FR-011）
- [ ] T106 决策六表落点（claim 库内或独立库）并登记 `folder_db_registry.csv`／`schema_meta`（FR-009、FR-011）
- [ ] T107 写库门禁基线：`dbtool audit guard` PASS 证据（FR-012）
- [ ] T108 发布判据 v0 与目标集 v0，通知 Wave 1 五组开跑（FR-014）
- [ ] T109 冻结 `quality-rubric.md` v1：六维权重、1／3／5 锚点、四态阈值（FR-016）
- [ ] T110 建 Rust crate `crates/claimaudit`：workspace 成员、unsafe forbid、`--dry-run` 默认、子命令骨架（FR-020）
- [ ] T111 `criteria_dict` 增补全条款与五态守序链：可补全判定与补全后重评阈值（FR-019、FR-003）
- [ ] T112 身份层 `target_identity`：为每个 active 目标分配不可变 `target_uid`，建 `parent_uid`、`path`、`title`、`title_version`、`alias`（FR-022）
- [ ] T113 `fill_link` 表：target_uid↔claim_id 一一对应、filled 标记、审计戳（FR-021）
- [ ] T114 身份稳定校验器 `audit_target_identity`：uid 唯一、路径别名无冲突、无悬空（FR-022）
- [ ] T115 公理化计算复跑：四 Alloy 模型＋证书（PASS 基线，`axiomatic/`）（FR-021、FR-022）
- [ ] T116 Lean 层：核心 Lean 包 `axiomatic/lean/`，见证／反例／不变式／去重检测，`lake build` 7 jobs success（FR-023）

## 008-2 claim 全量落位判定（Wave 1）

- [ ] T201 分批器（Rust `claimaudit`）：按 `claim_id` 稳定排序切批（建议 2 000 条/批），断点续跑（FR-014、FR-020、NFR-006）
- [ ] T202 逐条人工主题判定 T：双人独立评分，互不可见，分歧入裁决（FR-017）
- [ ] T203 证据判定 E：读 `claim_evidence`／`evidence` 与 008-5 回填（FR-003、FR-008）
- [ ] T204 格式判定 F：字段口径、证据等级、命名合规（FR-003、FR-009）
- [ ] T205 候选小节匹配：每 claim 输出 0／1／多 `target_id` 与 `match_score`（FR-003）
- [ ] T206 四态裁决：合格落位／待补证据／不合格归档／出让待定，写 `slot_assignment`（FR-003）
- [ ] T207 不合格归档：整行快照入 `quarantine_claim_008`，主表软标 `out_of_scope`／`unfillable`（FR-004）
- [ ] T208 纯 Linux 出范围专项：无 BSD 钩子且不在锚定卷者集中复核（FR-003）
- [ ] T209 全量跑批：25 批逐批提交，每批留台账与行数守恒断言（FR-004、FR-013）
- [ ] T210 抽样复核：每批 100 条人工／双模型交叉，合格率与误判率记录（NFR-002）
- [ ] T211 六维评分落库：逐条写 `quality_score`（T/E/A/F/P/L、Q、四态、评审批号）（FR-016）
- [ ] T212 一致率门禁：每批加权 Kappa ≥0.80，未达标重评并回训锚点（FR-017、NFR-011）
- [ ] T213 补全队列：T∧L 达标、E／F 不足者入队，补全后重评（FR-019）
- [ ] T214 质量报表：每批六维均分、Q 分布、五态计数、出范围率（FR-016）
- [ ] T215 一一对应写入：合格者入 `fill_link`，REJECTED／UNDECIDED 零入纲（FR-021）
- [ ] T216 双向复核与去重：`claimaudit verify-links`，无幽灵／漏登／重复哈希链接（FR-021）

## 008-3 释疑库全量复核与落位（Wave 1）

- [ ] T301 `doubts_to_resolve` 2 995 条全量盘点，按 `resolution_status` 与 `outline_path` 分组（FR-005）
- [ ] T302 路径归一：旧路径与非卷路径（`shenyue/*`、增补对照表）映射到 `target_id`（FR-006、FR-007）
- [ ] T303 逐条四态判定：保留／落位／关闭／不合格，写 `doubt_review_008`（FR-005）
- [ ] T304 `non_doubt_markers` 1 302 条核验：是否仍成立、是否应转疑（FR-005）
- [ ] T305 `doubts_archive_20260924` 64 条复核：归档理由是否仍有效（FR-005）
- [ ] T306 `doubt_review_log` 4 290 条一致性：日志与主表状态不矛盾（FR-006）
- [ ] T307 结论注入：T303 结论回写 `resolution_status`／`resolution_summary`（FR-004）
- [ ] T308 既有结论重评：`resolved` 2 415 条逐条重评，不作免检（FR-018）
- [ ] T309 归档与标记重评：`doubts_archive_20260924` 64 条、`non_doubt_markers` 1 302 条重评（FR-018）

## 008-4 交叉关联修复（Wave 1）

- [ ] T401 `source_chapter` vol 1—24 → 75 卷映射：用 `mapping.duckdb`＋`reference/` 映射表（FR-007）
- [ ] T402 映射缺口实测：一对一／一对多／无映射，逐类留痕，不猜测填补（FR-007）
- [ ] T403 重建 `source_chapter` 新口径表（旁表，不改原表直至 008-7 批准）（FR-007）
- [ ] T404 `doubt_claim_link`：claim↔doubt 双向匹配（`claim_id`／`dual_marker_id`／关键词＋时间窗）（FR-006）
- [ ] T405 双库互指核验：抽样验证链接准确率，误链剔除（FR-006）
- [ ] T406 `outline_path` 全量归一为 `target_uid`，残留非卷路径单列（FR-006、FR-022）
- [ ] T407 改题／改号／拆分合并的别名迁移：旧路径入 `alias`，拆分合并显式重指并留审计（FR-022）

## 008-5 本地原始库交叉对账（Wave 1）

- [ ] T501 `raw_source` 定位器普查：`source_db`／`local_pk`／`local_path`／`text_column` 可用率（FR-008）
- [ ] T502 哈希对账：`evidence.text_hash`／`quote` ↔ `raw_source.text_hash`（FR-008）
- [ ] T503 原件回读：按 `source_db` 连本地库，取 `local_pk` 行，逐字比对 `quote`（FR-008）
- [ ] T504 差异四分类：缺失／哈希不符／定位器缺口／版本漂移，写 `source_reconciliation`（FR-008）
- [ ] T505 E 判据回填：对账一致者回填 008-2 的 E 结果（FR-008、FR-003）
- [ ] T506 差异处理队列：可补证者转补证，不可补者标证据不足（FR-004）

## 008-6 格式与 schema 口径归一（Wave 1）

- [ ] T601 两库 schema_meta 差异清单：表名、字段、类型、枚举（FR-009）
- [ ] T602 证据等级 L1—L5 口径统一：定义、映射、标注（FR-009）
- [ ] T603 `claim_type` 枚举收敛与登记（FR-009）
- [ ] T604 命名与字段口径 ADR：改 schema 走 ADR 与门禁（FR-009、FR-012）
- [ ] T605 归一脚本：参数绑定、幂等、dry-run 默认（NFR-005）

## 008-7 新旧大纲纠正与收口（Wave 2）

- [ ] T701 汇总 008-2／3／5 的冲突条目：大纲中与判据冲突的题名、挂靠、重复（FR-010）
- [ ] T702 新大纲纠正：`05-卷册大纲/` 相关条目改题／删并／挂靠调整（FR-010）
- [ ] T703 旧大纲纠正：`旧大纲-20261023/` 同源条目一并处置（FR-010）
- [ ] T704 装配与九件＋三套浏览器回归（FR-010）
- [ ] T705 硬删批次：审计闭合者按批删除，留逐条台账与备份槽（FR-004、FR-015）
- [ ] T706 总台账与 `changelog.duckdb` 收口；第四十九件与相关门禁全 PASS（FR-013、NFR-004）
- [ ] T707 `claimaudit` 登记：`build_tool_registry.py`／`audit_tool_registry.py`／`脚本与命令/README.md`（FR-020、NFR-009）
- [ ] T708 第五十件 `audit_rust_unsafe.py --selftest` → `--check` PASS（NFR-009）

## 依赖与并行

- Wave 0：008-1（T101—T108）先完成，发布判据 v0。
- Wave 1：008-2／3／4／5／6 并行；008-2 与 008-5 以 `claim_id` 异步连接。
- Wave 2：008-7 依前置结论收口；008-1 判据升 v1 后对差异集增量复跑。