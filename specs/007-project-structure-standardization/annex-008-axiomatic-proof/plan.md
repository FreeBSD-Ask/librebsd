---
spec_id: "007-annex-008"
title: 历史编纂的公理化证明 实施计划（原 008，007 附录 C）
recommendation: 01-项目管理/01-编纂规划与报告归档/007-项目结构标准化建议书-20261129.md
version: 1.8.0
status: in-progress
owner: ykla
created: 2026-11-30
updated: 2026-12-12
---

# 实施计划：历史编纂的公理化证明（原 008，并入 007）

**规格**：`specs/007-project-structure-standardization/annex-008-axiomatic-proof/spec.md`
**任务书**：`01-项目管理/01-编纂规划与报告归档/007-项目结构标准化建议书-20261129.md`
**日期**：2026-11-30
**状态**：in-progress（P0—P4 完成，P2 四层机检 Alloy／TLC／Lean／Python 均实跑；P5 机制已落、季度点未到）
**项目性质**：历史学科学技术史编纂项目；本计划证明历史编纂方法的结构可靠性，不证历史真值。

## 一、技术路线

本计划把 006 的软件治理实例证明降为**元层支撑**，把 008 的主对象改为**历史编纂**：史料、证据、claim、解释、叙事、分期、人物、机构、引文、存疑、审阅。

1. **史料层**：Source、Document、Archive、Evidence、License、Translation；provenance 闭合。
2. **论证层**：Claim、Interpretation、Doubt、Review、Citation、Term；证据—claim、矛盾—存疑、多视角—复查。
3. **结构层**：Volume、Chapter、Section、Period、Event、Actor、Institution、Narrative；claim 映射、分期、年代。
4. **元层**：`shigang.md`／`lishidagang.md`、G1—G12、0 信任／三次复查、006／007、证书。
5. **形式层**：`S = (Σ, A, D, R)`；A01—A30 历史公理；D1—D8；T1—T20。
6. **机检层**：Alloy 找反例；TLC 检查审阅状态机；Lean 证明核心引理；Python 做闭包与夹具。
7. **证据层**：证书、追溯、负向夹具、限制、复现；证书绑定快照，变更即过期。

### 1.1 为什么以历史编纂为主对象

本项目不是软件产品开发，而是历史学科学技术史编纂。若 008 只证明 specs／gates／工具表，它证明的是治理外壳，不是历史知识生产。历史编纂的核心风险是：

- 史料无出处、证据不足、claim 过强；
- 反证被叙事压制、矛盾未登记；
- 叙事越证据、分期重叠、年代错置；
- 单一视角冒充定论、解释多元被抹平；
- 史料缺口被写成“不存在”。

008 的公理必须首先覆盖这些风险。

### 1.2 为什么保留 006／007

006／007 是**元层**：spec 配对、编号、门禁、工具表、结构边界。它们保证“证明过程本身可追”，但不是历史公理。008 以 C 项引用其回归结果，不占历史 A／T 编号。

## 二、文件变更地图

### 2.1 P0（本批，已完成）

| 类型 | 路径 | 动作 | 说明 |
| ---- | ---- | ---- | ---- |
| 任务书 | `01-项目管理/01-编纂规划与报告归档/007-项目结构标准化建议书-20261129.md` | 新增 | G0；历史编纂定位 |
| 规格 | `specs/007-project-structure-standardization/annex-008-axiomatic-proof/spec.md` | 新增 | FR-001—013 |
| 计划 | `specs/007-project-structure-standardization/annex-008-axiomatic-proof/plan.md` | 新增 | 本件 |
| 任务 | `specs/007-project-structure-standardization/annex-008-axiomatic-proof/tasks.md` | 新增 | P0—P5 |
| 验收 | `specs/007-project-structure-standardization/annex-008-axiomatic-proof/checklist.md` | 新增 | Check 001—062 |
| 索引 | `specs/README.md` | 增补 008 行 | 001—008 |

### 2.2 P1 形式系统

| 类型 | 路径 | 动作 | 说明 |
| ---- | ---- | ---- | ---- |
| 主文 | `specs/007-project-structure-standardization/annex-008-axiomatic-proof/formal/公理化体系.md` | 新增 | 签名、A01—A30、D1—D8、T1—T20 |
| Lean | `formal/Axioms.lean`／`Proofs.lean` | 新增 | 核心引理 |
| TLA+ | `formal/Axioms.tla` | 新增 | 审阅状态机 |
| Alloy | `formal/axioms.als` | 新增 | 史料—证据—claim 关系 |
| Python | `formal/verify_axioms_008.py` | 新增 | 闭包、provenance、claim、叙事、分期 |
| 追溯 | `formal/traceability.tsv` | 新增 | 目标→公理→定理→证据 |
| 版本 | `formal/versions.tsv` | 新增 | 工具版本／命令／退出码 |

### 2.3 P2 机检

| 类型 | 路径 | 动作 | 说明 |
| ---- | ---- | ---- | ---- |
| Alloy 运行 | `formal/alloy-run/` | 新增 | 输出与 receipt |
| TLC 运行 | `formal/tlc-run/` | 新增 | 输出与指纹 |
| Lean 构建 | `formal/lean-build/` | 新增 | `lake build` 输出 |
| 006 元层回归 | `formal/006-regression.txt` | 新增 | 支撑证据，不占 A／T 编号 |
| 夹具 | `formal/fixtures/` | 新增 | 无出处、无证据、矛盾未登记、叙事越证据、分期重叠、引文断裂 |

### 2.4 P3 历史对象域

| 类型 | 路径 | 动作 | 说明 |
| ---- | ---- | ---- | ---- |
| provenance | `formal/provenance.tsv` | 新增 | Source→Archive／Document |
| claim | `formal/claims.tsv` | 新增 | 证据—claim、状态—强度 |
| doubts | `formal/doubts.tsv` | 新增 | 矛盾、反证、裁决 |
| narrative | `formal/narrative.tsv` | 新增 | 叙事→claim→section |
| citations | `formal/citations.tsv` | 新增 | 引文→Source／Claim |
| periods | `formal/periods.tsv` | 新增 | Period／Event／Time |
| interpretations | `formal/interpretations.tsv` | 新增 | 多视角 |
| reviews | `formal/reviews.tsv` | 新增 | 三次复查、状态机 |

### 2.5 P4 证书与收口

| 类型 | 路径 | 动作 | 说明 |
| ---- | ---- | ---- | ---- |
| 证书 | `formal/certificate.json` | 新增 | 快照指纹＋判决＋版本 |
| 人读证书 | `formal/verification_output.txt` | 新增 | 可读摘要 |
| 限制 | `formal/limitations.md` | 新增 | 历史真值、绝对完备、解释唯一不可证 |
| 复现 | `formal/README.md` | 新增 | 命令、依赖、复跑 |
| 复核 | `formal/review.md` | 新增 | 独立复核记录 |

### 2.6 P5 常态

- 季度重跑；对象变更即重证；证书过期即失效；连续两季零引用则按 `13-软件工程/00-philosophy.md` §9 降级。

## 三、门禁计划

| 阶段 | 门禁 | 命令 | 通过判据 |
| ---- | ---- | ---- | -------- |
| P0 | 建议书—spec 配对 | `audit_spec_pairing.py --selftest` → `--check` | 001—008 连续、四件套齐、配对与索引一致 |
| P0 | 引号 | `audit_md_quote_glyphs.py` | 0 直角引号 |
| P0 | 校对形式 | `audit_proofread_forms.py` | 0 FAIL |
| P0 | 文档格式 | `audit_markdown_lint.py` | 0 error（若入闸面） |
| P0 | 05 零改动 | `git status --porcelain -- 05-卷册大纲` | 0 行 |
| P0 | 006／007 零改动 | `git status --porcelain -- specs/006... specs/007...` | 0 行（008 批内） |
| P1 | 008 验证器 | `formal/verify_axioms_008.py --selftest` → 默认 | 0 FAIL |
| P2 | Alloy | `java -jar alloy.jar formal/axioms.als` | 无未解释反例 |
| P2 | TLC | `tlc formal/Axioms.tla` | 0 violation |
| P2 | Lean | `lake build` | 0 error |
| P2 | 夹具 | `formal/verify_axioms_008.py --fixtures` | 全命中 |
| P3 | 史料 provenance | `formal/verify_axioms_008.py --provenance` | A01／T8 PASS |
| P3 | 证据—claim | `formal/verify_axioms_008.py --claims` | A02—A04／T1／T10 PASS |
| P3 | 矛盾／存疑 | `formal/verify_axioms_008.py --doubts` | A05／A17／A24／T4／T17 PASS |
| P3 | 叙事／分期／引文 | `formal/verify_axioms_008.py --narrative` | A07—A12／T3／T5／T6 PASS |
| P3 | 多视角／复查 | `formal/verify_axioms_008.py --reviews` | A06／A14—A16／A27 PASS |
| P3 | 006 元层回归 | 006 `verify_axioms.py` | 18/18、12/12、6/6（支撑） |
| P4 | 证书 | `formal/verify_axioms_008.py --json` | 证书可解析、指纹一致 |
| P4 | 复核 | 独立复核 | 无未闭环意见 |
| P5 | 季度重跑 | 同一命令集 | 证书有效或已刷新 |

**门禁纪律**：未运行的层不得写入证书；工具版本不符即证书无效；证书过期不得作为现行证据；修订不改号，diff 应显示编号行未变。

## 四、迁移与回退

### 4.1 P0

1. 新增任务书与四件套。
2. 增补 `specs/README.md` 008 行。
3. 跑第四十九件、引号、校对、文档格式。
4. 回退＝`git revert` 单提交；无数据、无目录、无 05 改动。

### 4.2 P1—P4

1. 新增 `formal/` 文件，不改 006／007。
2. 机检输出与证书落 `formal/`。
3. 回退＝删除 `formal/` 新增文件；006／007 不受影响。
4. 证书失效：对象变更后重跑；不手改证书。

### 4.3 P5

- 季度重跑；失败即标 stale；修复后重跑；不保留过期证书为现行证据。

## 五、标准映射

| 活动 | 标准 | 落点 |
| ---- | ---- | ---- |
| 形式规格 | ISO/IEC 13568:2002（Z） | `formal/公理化体系.md` |
| 保证案例 | ISO/IEC/IEEE 15026-1:2025、ISO/IEC 15026-2:2011 | `formal/README.md`、`limitations.md` |
| 需求与验收 | ISO/IEC/IEEE 29148:2018 | `spec.md` FR／NFR |
| 文档信息项 | ISO/IEC/IEEE 15289:2019 | 任务书／spec／证书 |
| 质量特性 | ISO/IEC 25010:2023 | NFR |
| 史料与记录 | ISO 15489-1:2016 | provenance、存疑、审阅 |
| 长期保存 | ISO 14721:2025 | 证书、归档 |
| 文化遗产本体 | ISO 21127:2023 | 人物／机构／事件关系 |
| 元数据 | ISO 15836-1:2017 | Source／Claim 元数据 |
| 引文 | GB/T 7714-2015、ISO 690:2021 | Citation |
| 日期 | GB/T 7408.1-2023 | Event／Period |
| 档案 | GB/T 11822-2008、DA/T 31-2017、DA/T 70-2018 | Archive／Document |
| 方法论 | `shigang.md`、`lishidagang.md` | 七条方法论规范、0 信任、三次复查 |

## 六、风险与缓解

| 风险 | 概率 | 影响 | 缓解 |
| ---- | ---- | ---- | ---- |
| 历史真值不可证 | 高 | 高 | 只证方法结构；限制文件写明 |
| 史料绝对完备不可证 | 高 | 高 | 只证声明语料域；缺口登记 |
| 解释多元／不可通约 | 高 | 高 | 允许多解释并存；登记、标注、可追 |
| 反证被叙事压制 | 中 | 高 | A24 反例优先；夹具检出 |
| claim／存疑库快照漂移 | 高 | 高 | 证书绑定指纹；变更重跑 |
| 形式化工具不可用 | 中 | 中 | 版本检查；不可用标 `[待验证]` |
| 证明工期超预期 | 中 | 中 | D-04 限定核心引理数 |
| 05 在途冲突 | 中 | 中 | 008 只读 05；不并批 |
| 多会话并发 | 中 | 中 | 只读；快照指纹；变更重跑 |

## 七、未决项

- D-01 历史语料域范围；D-02 证明助手（Lean 已解除封存，重新纳入）；D-03 机检分层；D-04 Lean 深度；D-05 证书绑定；D-06 常态复跑；D-07 006／007 元层回归。
- 以上均见任务书 §十二；未批前不执行 P1—P5。
- 修订不改号：本次 P0 已按 008／A01—A30／T1—T20／G1—G10／FR-001—013 等原编号重述，不新增、不删除、不重排。
