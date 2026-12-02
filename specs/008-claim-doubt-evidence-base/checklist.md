# 验收检查点：claim 库与释疑库证据基座重建＋大纲填充（008，v1.3 合并版）

**规格**：`specs/008-claim-doubt-evidence-base/spec.md`
**任务**：`specs/008-claim-doubt-evidence-base/tasks.md`
**建议书**：`01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md`
**日期**：2026-12-02

语义：每项二值判定；`[x]` 表示经复核通过；未执行项一律 `[ ]`。

## 1. 立项与合并（Phase 0／0.5）

- [x] Check 001：建议书存在，含档 A 意图确证六字段（来源：FR-001；证据：建议书 §一）
- [x] Check 002：建议书含现状实测数字（claim 498 459／doubts 2 995／落位 5 722＝1.15%）（证据：建议书 §二）
- [x] Check 003：建议书含可填充性三判据与五态（证据：建议书 §三）
- [x] Check 004：建议书含更高目的五要素（含端到端填充）（证据：建议书 §四）
- [x] Check 005：建议书含分层处置三步（证据：建议书 §五）
- [x] Check 006：建议书含 A 卷域综合组 8 组分解与并行波次（证据：建议书 §七）
- [x] Check 007：`spec.md` 存在，FR-001—FR-028 有编号与验收（来源：FR-001—FR-028）
- [x] Check 008：`plan.md` 存在，含技术路线、文件地图、A 组契约、门禁、回退（来源：FR-014）
- [x] Check 009：`tasks.md` 存在，8 组任务有 FR 引用与依赖（来源：FR-014）
- [x] Check 010：`checklist.md` 存在，本件即证据（来源：FR-003）
- [x] Check 011：`specs/README.md` 有 008 行且与磁盘一致（来源：FR-001）
- [x] Check 012：第四十九件 `--selftest` 与 `--check` PASS（来源：NFR-004）
- [x] Check 013：四件套升版 v1.3，标注合并 Task 8.2／8.3 与吸收 162 剩余任务（来源：FR-027）
- [x] Check 014：162 号文加“剩余任务已并入 008”指针注，正文未改未删（来源：FR-027）
- [x] Check 015：v2.1（FR-029—034）全部口径经 ykla 2026-12-02 全量批准，执行待启动明示（来源：FR-029—FR-034）

## 2. 008-1 基座与判据

- [ ] Check 101：`target_set` 覆盖全部 active 小节，`target_id` 唯一（来源：FR-001）
- [ ] Check 102：`target_set` 行数与 05 大纲 doc-metrics 小节数一致，差异有解释（来源：FR-001）
- [ ] Check 103：每个目标有主题标签，覆盖 BSD 血统／Linux 锚定／比较三类（来源：FR-002）
- [ ] Check 104：`criteria_dict` v0 含 T／E／F 阈值与版本号（来源：FR-002）
- [ ] Check 105：六表 schema 冻结，主键／外键／索引齐备（来源：FR-011）
- [ ] Check 106：六表落点已登记 registry 与 schema_meta（来源：FR-009）
- [ ] Check 107：写库门禁基线 PASS 有证据（来源：FR-012）
- [ ] Check 108：`target_uid` 唯一且不可变；`title`／`path` 变更不改 uid（来源：FR-022）
- [ ] Check 109：`fill_link` 结构为 target_uid↔claim_id 一一对应，含 filled 与审计戳（来源：FR-021）
- [ ] Check 110：导入 162 S0 状态机与 P0 前置，`closed`／`surplus` 台账对齐（来源：FR-025、FR-027）
- [ ] Check 111：卷域划分表冻结，6 组卷域覆盖 75 卷、互斥、卷不跨组、LPT 均衡（来源：FR-014、FR-024）
- [ ] Check 112：全局初判归卷 100% 覆盖 49.8 万 claim（赋卷或入出范围候选），无静默跳过（来源：FR-024、NFR-001）
- [ ] Check 113：合并域公理化 PASS，`certificate.json` 与模型哈希一致，mismatch 0（来源：FR-028）
- [ ] Check 114：Lean 层状态披露（重装后 build 成功或标 `[待验证]`）＋工具链哈希（来源：FR-023、FR-028）

## 3. 卷域综合组标准包（008-2—008-7）

- [ ] Check 301：本卷域 claim 有且仅有 `slot_assignment`，五态计数＝总数（来源：FR-003、FR-024）
- [ ] Check 302：本卷域每 rows 含 `criteria` 版本与 `target_set` 版本（来源：NFR-002）
- [ ] Check 303：不合格者全入 `quarantine_claim_008` 且主表软标（来源：FR-004）
- [ ] Check 304：本卷域 2 995 条 doubt 全有 `doubt_review_008`（来源：FR-005）
- [ ] Check 305：`outline_path` 非卷路径全部归一或单列（来源：FR-006）
- [ ] Check 306：对账四分类齐全，`quote` 逐字不一致者全留痕，E 回填一致（来源：FR-008、NFR-003）
- [ ] Check 307：旧卷号映射缺口分类完整，无猜测填补（来源：FR-007）
- [ ] Check 308：P1 库内复核＋旧大纲前置轮产物齐（`s1-…tsv`／`p1-…tsv`）（来源：FR-025）
- [ ] Check 309：P2 联网补证逐题留档、查重四键、≥2 独立来源、禁引来源置 `banned_source`（来源：FR-025）
- [ ] Check 310：P3 入纲落块符合块规则（≤12 块／≤16,797 B），写盘 UTF-8 无 BOM／LF（来源：FR-025）
- [ ] Check 311：P4 回填后树内 `filled`／`closed`／`unresolvable` 字段齐备（来源：FR-025）
- [ ] Check 312：`exceptions`／`supplement`／`surplus` 台账守恒，第四十三件 D1—D6 0 FAIL（来源：FR-025、NFR-004）
- [ ] Check 313：本卷域 `status: skeleton` 计数＝0（来源：FR-025）
- [ ] Check 314：子节改题键于 `target_uid`，`title_version` 留史、旧路径入 `alias` 无悬空（来源：FR-026）
- [ ] Check 315：装配＋九件＋三套浏览器回归 PASS（来源：FR-026）
- [ ] Check 316：`fill_link` 双向唯一，REJECTED／UNDECIDED 零入纲，同哈希至多一条（来源：FR-021）
- [ ] Check 317：组内全量自我复核四判据闭合并留痕（来源：FR-024）
- [ ] Check 318：批台账 changelog→92 §十一→98 §十一 三处同步（来源：FR-013）

## 4. 008-8 收尾

- [ ] Check 401：交叉复验 1-7 全量自我复核，FAIL 已退回补正（来源：FR-024）
- [ ] Check 402：总闸门——五态 100% 覆盖、可填充集 100% 可追溯、一一对应双向闭合（来源：FR-021）
- [ ] Check 403：硬删批次有备份槽与逐条台账（来源：FR-004、FR-015）
- [ ] Check 404：全库 `skeleton`＝0、改题与 alias 一致性终检通过（来源：FR-025、FR-026）
- [ ] Check 405：证书重签绑定合并域新快照与模型哈希（来源：FR-028）
- [ ] Check 406：`checklist.md` 全过收口（来源：FR-013）
- [ ] Check 407：第四十九件 PASS；第五十件 `audit_rust_unsafe` PASS（来源：NFR-004、NFR-009）

## 5. 质量评价体系与工具链

- [ ] Check 501：`quality-rubric.md` 冻结六维权重、1／3／5 锚点、五态阈值（来源：FR-016）
- [ ] Check 502：每条 claim／doubt 有 `quality_score`，含两名评审 id 与 Q（来源：FR-017、FR-016）
- [ ] Check 503：每批加权 Kappa ≥0.80，未达标有重评记录（来源：FR-017、NFR-011）
- [ ] Check 504：既有 `resolved` 2 415 条逐条重评，差异有裁定清单（来源：FR-018）
- [ ] Check 505：补全条目重评 F≥4、A≥4、P≥4 方可转合格（来源：FR-019）
- [ ] Check 506：`claimaudit` 为 Rust crate，`unsafe_code = "forbid"`，第五十件 PASS（来源：FR-020、NFR-009）
- [ ] Check 507：长期流水线无 Python 入口；临时 Python 均在 `script/` 且未入库（来源：FR-020）
- [ ] Check 508：质量报表含六维均分、Q 分布、五态计数、出范围率（来源：FR-016）
- [ ] Check 509：公理化计算结果与模型哈希一致，`verification_output.txt` 再生（来源：FR-028）
- [ ] Check 510：`target_uid` 不可变、`alias` 承接改号旧路径无悬空（来源：FR-022）
- [ ] Check 511：`fill_link` 无幽灵、无漏登、无重复哈希链接（来源：FR-021）

## 6. 回退与留痕

- [ ] Check 601：首批完成一次回退演练（来源：FR-015）
- [ ] Check 602：每条删除与改写可追溯到批号／判据版本／批准人（来源：NFR-007）

## 7. 改题／严格填充／质量体系／全局（v1.4）

- [ ] Check 701：改题前 `title-design/V*.tsv` 的 `status` 仅置空，`title`／`thesis` 与 `approvals.tsv`／`approved/*.ok` 保留对照（来源：FR-030）
- [ ] Check 702：每子节有 5 个 `title_candidate`，五维 T/C/S/D/R 分与选中理由留痕（来源：FR-029）
- [ ] Check 703：选中标题 T≥4 且 S≥4，同分取 R 高者并入裁决（来源：FR-029）
- [ ] Check 704：V75 第 1 章样本先行供审记录在案，方转全量（来源：FR-029）
- [ ] Check 705：填充有图必嵌源图并带题注与来源（来源：FR-031）
- [ ] Check 706：每小节入纲块 ≥2 段完整长引文且正文 ≥1200 字（来源：FR-031）
- [ ] Check 707：参考文献按 GB/T 7714 全著录；体例符 GB/T 7713.2（来源：FR-031、FR-032）
- [ ] Check 708：`quality-eval-matrix.md` 覆盖 8 项目 × 标准矩阵（GB/T 7713.2／15835／7714／148＋CY/T 154＋ISO 690／999／15489／25012／16363＋FAIR＋IEEE）（来源：FR-032）
- [ ] Check 709：P1 调用 `doubts_standalone`＋`references_fulltext` 逐题留痕并交叉复核（来源：FR-033）
- [ ] Check 710：`.gitignore` 无 tracked 二进制／垃圾，CI tracked-binary 扫描作业生效（来源：FR-034）