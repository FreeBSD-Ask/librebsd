# 验收检查点：claim 库与释疑库证据基座重建（008）

**规格**：`specs/008-claim-doubt-evidence-base/spec.md`
**任务**：`specs/008-claim-doubt-evidence-base/tasks.md`
**建议书**：`01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md`
**日期**：2026-12-02

语义：每项二值判定；`[x]` 表示经复核通过；未执行项一律 `[ ]`。

## 1. 立项完整性（Phase 0，已完成）

- [x] Check 001：建议书存在，含档 A 意图确证六字段（来源：FR-001；证据：建议书 §一）
- [x] Check 002：建议书含现状实测数字（claim 498 459／doubts 2 995／落位 5 722＝1.15%）（证据：建议书 §二）
- [x] Check 003：建议书含可填充性三判据与四态（证据：建议书 §三）
- [x] Check 004：建议书含更高目的四要素（证据：建议书 §四）
- [x] Check 005：建议书含分层处置三步（证据：建议书 §五）
- [x] Check 006：建议书含七组分解与并行波次（证据：建议书 §七）
- [x] Check 007：`spec.md` 存在，FR-001—FR-015 有编号与验收（来源：FR-001—FR-015）
- [x] Check 008：`plan.md` 存在，含技术路线、文件地图、七组契约、门禁、回退（来源：FR-014）
- [x] Check 009：`tasks.md` 存在，七组任务有 FR 引用与依赖（来源：FR-014）
- [x] Check 010：`checklist.md` 存在，本件即证据（来源：FR-003）
- [x] Check 011：`specs/README.md` 有 008 行且与磁盘一致（来源：FR-001）
- [x] Check 012：第四十九件 `--selftest` 与 `--check` PASS（来源：NFR-004）

## 2. 008-1 基座与判据

- [ ] Check 101：`target_set` 覆盖全部 active 小节，`target_id` 唯一（来源：FR-001）
- [ ] Check 102：`target_set` 行数与 05 大纲 doc-metrics 小节数一致，差异有解释（来源：FR-001）
- [ ] Check 103：每个目标有主题标签，覆盖 BSD 血统／Linux 锚定／比较三类（来源：FR-002）
- [ ] Check 104：`criteria_dict` v0 含 T／E／F 阈值与版本号（来源：FR-002）
- [ ] Check 105：六表 schema 冻结，主键／外键／索引齐备（来源：FR-011）
- [ ] Check 106：六表落点已登记 registry 与 schema_meta（来源：FR-009）
- [ ] Check 107：写库门禁基线 PASS 有证据（来源：FR-012）

## 3. 008-2 claim 判定

- [ ] Check 201：全部 claim 有且仅有一条 `slot_assignment`（来源：FR-003、NFR-001）
- [ ] Check 202：五态计数之和等于 claim 总数（来源：FR-003）
- [ ] Check 203：每行含 `criteria` 版本与 `target_set` 版本（来源：NFR-002）
- [ ] Check 204：不合格者全部入 `quarantine_claim_008` 且主表软标（来源：FR-004）
- [ ] Check 205：纯 Linux 无钩子且不在锚定卷者零漏判（抽查）（来源：FR-003）
- [ ] Check 206：每批有行数守恒断言与台账（来源：FR-013）
- [ ] Check 207：抽样复核记录合格率与误判率（来源：NFR-002）

## 4. 008-3 释疑库

- [ ] Check 301：2 995 条 doubt 全部有 `doubt_review_008` 记录（来源：FR-005、NFR-001）
- [ ] Check 302：`outline_path` 非卷路径全部归一或单列（来源：FR-006）
- [ ] Check 303：`non_doubt_markers` 与 `doubts_archive` 核验结论留痕（来源：FR-005）
- [ ] Check 304：`doubt_review_log` 与主表状态无矛盾（来源：FR-006）

## 5. 008-4 交叉关联

- [ ] Check 401：`source_chapter` 映射缺口分类完整，无猜测填补（来源：FR-007）
- [ ] Check 402：`doubt_claim_link` 抽样准确率达标，误链已剔（来源：FR-006）
- [ ] Check 403：链接方向双向可查（来源：FR-006）

## 6. 008-5 原始库对账

- [ ] Check 501：`raw_source` 定位器可用率实测并留痕（来源：FR-008）
- [ ] Check 502：哈希对账结果四分类齐全（来源：FR-008）
- [ ] Check 503：与原件逐字比对不一致者全部留痕（来源：FR-008、NFR-003）
- [ ] Check 504：E 判据回填与 008-2 一致（来源：FR-008）

## 7. 008-6 口径归一

- [ ] Check 601：两库 schema 差异清单完整（来源：FR-009）
- [ ] Check 602：证据等级与 `claim_type` 枚举统一并登记（来源：FR-009）
- [ ] Check 603：改 schema 有 ADR 与门禁证据（来源：FR-009、FR-012）

## 8. 008-7 大纲纠正与收口

- [ ] Check 701：新大纲冲突条目全部处置（来源：FR-010）
- [ ] Check 702：旧大纲同源条目一并处置（来源：FR-010）
- [ ] Check 703：装配与九件＋三套浏览器回归 PASS（来源：FR-010）
- [ ] Check 704：硬删批次有备份槽与逐条台账（来源：FR-004、FR-015）
- [ ] Check 705：总台账与 changelog 收口，第四十九件 PASS（来源：FR-013、NFR-004）
- [ ] Check 706：大纲每个已填充条目与 claim 一一对应，反向复核无"不存在"填充（来源：FR-021）

## 9. 质量评价体系与工具链

- [ ] Check 901：`quality-rubric.md` 冻结六维权重、1／3／5 锚点、四态阈值（来源：FR-016）
- [ ] Check 902：每条 claim／doubt 有 `quality_score`，含两名评审 id 与 Q（来源：FR-017、FR-016）
- [ ] Check 903：每批加权 Kappa ≥0.80，未达标有重评记录（来源：FR-017、NFR-011）
- [ ] Check 904：既有 `resolved` 2 415 条逐条重评，差异有裁定清单（来源：FR-018）
- [ ] Check 905：补全条目重评 F≥4、A≥4、P≥4 方可转合格（来源：FR-019）
- [ ] Check 906：`claimaudit` 为 Rust crate，`unsafe_code = "forbid"`，第五十件 PASS（来源：FR-020、NFR-009）
- [ ] Check 907：长期流水线无 Python 入口；临时 Python 均在 `script/` 且未入库（来源：FR-020）
- [ ] Check 908：质量报表含六维均分、Q 分布、五态计数、出范围率（来源：FR-016）
- [ ] Check 909：公理化计算 PASS，26 命令 0 mismatch，`certificate.json` 与模型哈希一致（来源：FR-021、FR-022）
- [ ] Check 910：`target_uid` 唯一且不可变；`title`／`path` 变更不改 uid（来源：FR-022）
- [ ] Check 911：`fill_link` 双向唯一，无幽灵、无漏登、无重复哈希链接（来源：FR-021）
- [ ] Check 912：`REJECTED` 与 `UNDECIDED` 零入纲；`alias` 表承接改号旧路径无悬空（来源：FR-021、FR-022）
- [ ] Check 913：Lean 层 `lake build` 成功（7 jobs），证书登记 Lean 版本、commit 与文件哈希（来源：FR-023）

## 10. 回退与留痕

- [ ] Check 801：首批完成一次回退演练（来源：FR-015）
- [ ] Check 802：每条删除与改写可追溯到批号／判据版本／批准人（来源：NFR-007）