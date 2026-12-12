---
spec_id: "007-annex-008"
title: 历史编纂的公理化证明 任务清单（原 008，007 附录 C）
recommendation: 01-项目管理/01-编纂规划与报告归档/007-项目结构标准化建议书-20261129.md
version: 1.8.0
status: in-progress
owner: ykla
created: 2026-11-30
updated: 2026-12-12
---

# 任务清单：历史编纂的公理化证明（原 008，并入 007）

**规格**：`specs/007-project-structure-standardization/annex-008-axiomatic-proof/spec.md`
**计划**：`specs/007-project-structure-standardization/annex-008-axiomatic-proof/plan.md`
**验收**：`specs/007-project-structure-standardization/annex-008-axiomatic-proof/checklist.md`
**任务书**：`01-项目管理/01-编纂规划与报告归档/007-项目结构标准化建议书-20261129.md`
**日期**：2026-11-30｜**风险级别**：高｜**复核轮次**：1
**批准状态**：in-progress（ykla 2026-12-01 授权剩余任务）；P0—P4 完成（P2 四层机检：Alloy／TLC／Lean／Python）；P5 机制已落、季度重跑未到点。
**编号纪律**：T001—T050 编号不变；本次修订只改任务内容，不新增、不删除、不重排。实存 28 条（T001—T006／T010—T015／T020—T024／T030—T034／T040—T044／T050），跳号 22 个为阶段间预留，不补号、不复用。

## Phase 0 立项与基线（本批）

- [x] T001 形成 008 任务书：历史编纂定位、对象域、形式系统、证明义务、工具链、交付物、风险、决策点（FR-001）
- [x] T002 建立 `spec.md`：FR-001—013、NFR-001—006、需求自检（FR-001）
- [x] T003 建立 `plan.md`：历史形式化路线、文件地图、门禁计划、回退（FR-002）
- [x] T004 建立 `tasks.md`：P0—P5（FR-002）
- [x] T005 建立 `checklist.md`：二值判据（FR-002）
- [x] T006 增补 `specs/README.md` 008 行：001—008 索引（FR-013）

**Phase 0 退出判据**：008 四件套齐；第四十九件 PASS；006／007 零改动；05 零改动；未创建 `formal/` 证明文件；008 编号未变。

## Phase 1 形式系统（2026-12-01 完成）

- [x] T010 定义签名 `Σ`：史料、证据、claim、解释、叙事、分期、人物、机构、引文、存疑、审阅（FR-002）
- [x] T011 重述 A01—A30 为历史编纂公理：出处、分级、无证据不 claim、状态相称、矛盾登记、多视角、引文、叙事、分期、0 信任、复查、存疑、缺口、术语、许可、翻译、派生、反例、叙事不越证据、审阅状态机、证书（FR-003—FR-007）
- [x] T012 定义 D1—D8：证据充分、相对一致、相对完备、溯源闭合、引文闭合、存疑登记、叙事可追、证书有效（FR-008）
- [x] T013 重述 T1—T20 为历史编纂定理（FR-008）
- [x] T014 建 `traceability.tsv`：目标→公理→定理→证据（FR-010、FR-013）
- [x] T015 版本锁定 `versions.tsv`：Lean／TLC／Alloy／Python（FR-012）

**Phase 1 退出判据**：历史公理／定理／定义表齐；编号 A01—A30／T1—T20／D1—D8 未变；追溯无空洞。

## Phase 2 机检

- [x] T020 Alloy 6.2.0：史料—证据—claim 关系反例搜索（FR-009；证据：`formal/alloy-run/receipt.json`，run SAT／check UNSAT）
- [x] T021 TLA+ TLC 1.7.4：审阅状态机与证据状态迁移（FR-009；证据：`formal/tlc-run/`，18 496 状态 0 违反，两个变异体被捕）
- [x] T022 Lean 4＋mathlib4：核心引理证明（FR-008、FR-009；证据：`formal/lean-build/`，1025 jobs 成功，5 条引理无 `sorry`）
- [x] T023 Python 验证器：provenance、claim、存疑、叙事、分期、引文闭包（FR-009；证据：`formal/data/`、`--all` 判决 `PASS_WITH_GAPS`）
- [x] T024 负向夹具：无出处、无证据、矛盾未登记、叙事越证据、分期重叠、引文断裂（FR-013；证据：`formal/fixtures/` 实存 7 件 01—07，7／7 命中；第 7 件 A06 单视角为并入后补建）

**Phase 2 退出判据**：Alloy／TLC／Lean／Python 各至少一条实跑；夹具全命中；未运行层标 `[待验证]`。

## Phase 3 历史对象域

- [x] T030 史料 provenance 入模：Source→Archive／Document；许可、翻译字段（FR-003；`provenance.tsv` 79 源）
- [x] T031 证据—claim 入模：L1—L5、状态—强度、单源高置信禁止（FR-004；`claims.tsv` 240 条，A04 记 partial）
- [x] T032 矛盾／存疑入模：正反证据、Doubt、裁决、反例保留（FR-005；`doubts.tsv` 3 059 条，归档 64 条保留）
- [x] T033 叙事／分期／引文入模：叙事→claim→section；Period／Event；Citation 闭合（FR-006；`narrative.tsv`／`periods.tsv`／`citations.tsv`）
- [x] T034 多视角／复查入模：≥2 解释、0 信任、三次复查、审阅状态机、术语受控（FR-007；`interpretations.tsv`／`reviews.tsv`，A06 空真披露）

**Phase 3 退出判据**：历史不变量 PASS；覆盖矩阵闭合；006 元层回归作为支撑在案。

## Phase 4 证书与复核

- [x] T040 生成 `certificate.json` 与 `verification_output.txt`：快照指纹＋判决＋版本（FR-013）
- [x] T041 写 `limitations.md`：历史真值、绝对完备、解释唯一不可证；假设与失效（FR-013）
- [x] T042 写 `README.md`：复跑命令、依赖、版本（FR-013）
- [x] T043 独立复核：公理、证明、证书、历史边界（FR-013；证据：`formal/review.md`，一审 PASS WITH FINDINGS 9 项处置，二审 PASS WITH RESIDUALS，第 9 项部分闭环、残余 4 项已处置）
- [x] T044 收口：checklist 无未披露项；证书有效；未闭环项显式标注；编号未变（FR-013；证据：`review.md`、`certificate.json`；Check 046 以 `[待验证]` 披露 A08／A21／A22）

**Phase 4 退出判据**：证书绑定快照；复核 PASS；限制非空；命令可执行；编号未变。

## Phase 5 常态

- [ ] T050 季度重跑；对象变更即重证；连续两季零引用则降级（FR-013；机制已落 `README.md` §六与 `--stale`，季度点未到；**2026-12-12 探针验证**：`verify_axioms_008.py --stale` exit 0，证书快照 `4f9226e1…` 与当前两库一致，机制可用、证书未过期）

## 剩余任务分组

- 本 annex 仅余 T050 归 **常态层**（原归 007-B；007-B 已于 2026-12-02 收口，T050 属季度重跑时间闸门，由 007 常态层承接，不并入已收口组）；T050 待季度点，机制已落 `README.md` §六与 `--stale`。

## 规则

- 每个任务有需求来源与验收 Check；未完成不得勾选。
- 未运行的机检层不得写入证书；未取得的证据标 `[待验证]`，不伪造。
- 不写正文、不写库、不搬迁／改名／删除、不改 05、不改 006／007。
- 修订不改号：T001—T050、A01—A30、T1—T20、G1—G10、FR-001—013 等编号不变。
- 执行进度：P0—P4 已完成（2026-12-02），P5 季度重跑待季度点。
