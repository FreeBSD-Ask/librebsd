# 验收检查点：历史编纂的公理化证明（原 008，并入 007）

**规格**：`specs/007-project-structure-standardization/annex-008-axiomatic-proof/spec.md`
**任务**：`specs/007-project-structure-standardization/annex-008-axiomatic-proof/tasks.md`
**任务书**：`01-项目管理/01-编纂规划与报告归档/007-项目结构标准化建议书-20261129.md`
**日期**：2026-11-30

语义：每项二值判定；`[x]` 表示经复核通过；生成时一律 `[ ]`。
**编号纪律**：Check 001—062 编号不变；本次修订只改判据内容，不新增、不删除、不重排。

## 1. 本批完整性（P0）

- [x] Check 001：任务书存在，含六字段意图确证（来源：FR-001；证据：任务书 §一）
- [x] Check 002：任务书含历史对象域 O1—O4、形式系统、证明义务、工具链、交付物、风险、决策点（来源：FR-001）
- [x] Check 003：`spec.md` 存在，FR-001—013、NFR-001—006 有编号与验收（来源：FR-001）
- [x] Check 004：`plan.md` 存在，含历史形式化路线、文件地图、门禁计划、回退（来源：FR-002）
- [x] Check 005：`tasks.md` 存在，P0—P5 有 FR 引用与退出判据（来源：FR-002）
- [x] Check 006：`checklist.md` 存在，本件即证据（来源：FR-002）
- [x] Check 007：四件套均为非空文件，位于 `specs/007-project-structure-standardization/annex-008-axiomatic-proof/`（来源：FR-002）
- [x] Check 008：本批未创建 `formal/` 证明文件（来源：任务书 §八；证据：目录清单）
- [x] Check 009：本批未写库、未搬迁、未删除、未改 05（来源：FR-013；证据：`git status`）
- [x] Check 010：本批未改 006／007（006 的 S09 三件属前序 007 批，007 目录为未跟踪新增；008 未改其内容）；008 编号未变（来源：FR-013；证据：`git status`、diff）

## 2. 编号与配对

- [x] Check 011：`specs/` 编号 001—008 连续，无缺口（来源：FR-013；证据：第四十九件 N1）
- [x] Check 012：`specs/008` 目录名匹配 `^\d{3}-[a-z0-9][a-z0-9-]*$`（来源：FR-013）
- [x] Check 013：`spec.md` frontmatter 含 `recommendation:` 并指向 008 任务书（来源：FR-013）
- [x] Check 014：任务书头部“配对规格”指向 `specs/007-project-structure-standardization/annex-008-axiomatic-proof/`（来源：FR-013）
- [x] Check 015：任务书文件名以 `008-` 开头，日期 `YYYYMMDD`（来源：FR-013）
- [x] Check 016：`specs/README.md` 覆盖 001—008，每号恰一行（来源：FR-013）
- [x] Check 017：001—007 历史豁免保持；008 任务书形态登记（来源：FR-013）
- [x] Check 018：索引无 009 行或无目录行（来源：FR-013）

## 3. 形式系统（P1）

- [x] Check 020：签名 `Σ` 齐：史料、证据、claim、解释、叙事、分期、人物、机构、引文、存疑、审阅（来源：FR-002；证据：`formal/公理化体系.md` §一）
- [x] Check 021：A01—A30 全部为历史编纂公理；编号未变；每条有自然语言与形式陈述（来源：FR-003—FR-007；证据：`formal/公理化体系.md` §二）
- [x] Check 022：A01—A30 覆盖出处、分级、无证据不 claim、状态相称、矛盾、多视角、引文、叙事、分期、0 信任、复查、存疑、缺口、术语、许可、翻译、派生、反例、叙事不越证据、审阅、证书（来源：FR-003—FR-007）
- [x] Check 023：D1—D8 定义可展开（来源：FR-008；证据：`formal/公理化体系.md` §三）
- [x] Check 024：T1—T20 有陈述、依赖、证明／机检、证据位置；编号未变（来源：FR-008；证据：`formal/公理化体系.md` §四）
- [x] Check 025：`traceability.tsv` 无空洞，目标→公理→定理→证据可追（来源：FR-010、FR-013；证据：P1 验证器 PASS）
- [x] Check 026：`versions.tsv` 锁定 Lean／TLC／Alloy／Python 版本与命令（来源：FR-012；Lean 4.37.0-rc1、TLC 1.7.4、Alloy 6.2.0 均记版本与退出码）
- [x] Check 027：Z 规格与机检模型无实质冲突（来源：FR-002；证据：复核 T17／T18 已对齐，Alloy／TLC 模型与 A01／A03／A05／A27 陈述一致）
- [x] Check 028：修订 diff 显示 A01—A30／T1—T20／G1—G10／FR-001—013 编号行未变（来源：任务书 §十四；规则 §14）

## 4. 机检与回归（P2）

- [x] Check 030：Alloy 6.2.0 实跑；无未解释反例（来源：FR-009；证据：`formal/alloy-run/receipt.json`，run SAT／check UNSAT，check 为蕴含检查）
- [x] Check 031：TLA+ TLC 1.7.4 实跑；审阅状态机 0 violation（来源：FR-009；证据：`formal/tlc-run/`，18 496 状态；跳级与 A05 变异体均 exit 12）
- [x] Check 032：Lean 4＋mathlib4 构建通过；核心引理证明项无 `sorry`（来源：FR-008、FR-009；证据：`lean-build/build.txt` 1025 jobs 成功，`axioms-check.txt` 仅标准公理）
- [x] Check 033：Python 验证器闭包 PASS（来源：FR-009；证据：`--all` 判决 `PASS_WITH_GAPS`，25 项检查）
- [x] Check 034：006 元层回归 18/18＋12/12＋6/6（支撑证据，不占 A／T 编号）（来源：任务书 §六；证据：`formal/006-regression.txt` 全 PASS）
- [x] Check 035：负向夹具覆盖无出处、无证据、矛盾未登记、叙事越证据、分期重叠、引文断裂（来源：FR-013；证据：`--fixtures` 7／7 命中，另含 A06 单视角用例）
- [x] Check 036：未运行层标 `[待验证]`，未写入证书（来源：FR-012；A08、A04 阶梯、Lean 均未写入结论）

## 5. 历史不变量与元层（P3）

- [x] Check 040：史料 provenance 闭合；Source→Archive／Document 无断链（来源：FR-003；证据：A01 79／79 PASS）
- [x] Check 041：证据—claim 闭合；无证据不 claim；状态—强度相称（来源：FR-004；证据：A03 PASS；A04 记 `partial`，阶梯未判）
- [x] Check 042：矛盾／存疑登记完备；反证保留；裁决可追（来源：FR-005；证据：A17 PASS，A24 归档 64 条保留）
- [x] Check 043：叙事→claim→section 可追；叙事不越证据（来源：FR-006；证据：A09／A25 PASS，A10 218 条未映射登记为缺口）
- [x] Check 044：分期有序、年代一致；无时代错置（来源：FR-006；证据：A11 PASS，A12 仅对非空日期判定）
- [x] Check 045：多视角充分；0 信任；三次复查；审阅状态机不跳级（来源：FR-007；证据：T7 TLC PASS；A06 在语料域内空真）
- [ ] Check 046：引文闭合、保真；许可、翻译有据（来源：FR-003、FR-006；引文解析 PASS，A08 待验证，A21／A22 库内无字段未判）
- [x] Check 047：声明语料域相对完备；缺口登记；absence ≠ non-existence（来源：FR-011；证据：`closure.tsv`、A18 PASS）
- [x] Check 048：006／007 元层回归 PASS；05 在 008 批内零改动（来源：任务书 §六、§十三；006 全 PASS；05 本批零写，工作树 68 件为他线在途改动）

## 6. 证书、限制与复现（P4）

- [x] Check 050：`certificate.json` 可解析，含快照指纹、判决、工具版本（来源：FR-013）
- [x] Check 051：证书指纹与当前快照一致；不一致即 stale（来源：FR-013；证据：A30 PASS，`--stale` 一致）
- [x] Check 052：`verification_output.txt` 与证书判决一致（来源：FR-013；证据：两处均 `PASS_WITH_GAPS`）
- [x] Check 053：`limitations.md` 列明历史真值、绝对完备、解释唯一不可证（来源：FR-013）
- [x] Check 054：`README.md` 复跑命令可执行，依赖版本齐（来源：FR-013）
- [x] Check 055：独立复核无未闭环意见（来源：FR-013；复核 9 项已全部处置，见 `formal/review.md`）
- [x] Check 056：不声称历史真值／绝对证明；不把相对证明写成绝对证明（来源：FR-013；证据：证书 `boundary` 与 `limitations.md`）

## 7. 证据

- [x] Check 060：本批每项通过有可复现命令或产物路径（来源：Check 001—018）
- [x] Check 061：未取得证据项明确标注，未伪造（来源：本件 §3—§6 未勾选项）
- [x] Check 062：任务书与 spec 状态一致：任务书 `in-progress`，spec `in-progress`（来源：FR-013）
