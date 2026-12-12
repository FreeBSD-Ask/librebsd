# 验收检查点：项目结构标准化（007）

**规格**：`specs/007-project-structure-standardization/spec.md`
**任务**：`specs/007-project-structure-standardization/tasks.md`
**建议书**：`01-项目管理/01-编纂规划与报告归档/007-项目结构标准化建议书-20261129.md`
**日期**：2026-11-29

语义：每项二值判定；`[x]` 表示经复核通过；生成时一律 `[ ]`。

## 1. 本批完整性（Phase 0）

- [x] Check 001：建议书存在，含六字段意图确证（来源：FR-001；证据：建议书 §一）
- [x] Check 002：建议书标准表 ≥20 条，每条有版本状态与冲突处置（来源：FR-008；证据：建议书 §三，40 条）
- [x] Check 003：建议书差距清单 ≥8 条，有严重级别与实测证据（来源：FR-008；证据：建议书 §五，14 条）
- [x] Check 004：建议书建议清单 ≥8 条，有优先级、落点、验收、批准人（来源：FR-001；证据：建议书 §七，13 条）
- [x] Check 005：建议书决策点 ≥6 条，有选项、建议、批准人、截止（来源：FR-001；证据：建议书 §八，8 条）
- [x] Check 006：`spec.md` 存在，FR-001—015、NFR-001—006 有编号与验收（来源：FR-003）
- [x] Check 007：`plan.md` 存在，含技术路线、文件地图、门禁计划、回退（来源：FR-003）
- [x] Check 008：`tasks.md` 存在，Phase 0—3 任务有 FR 引用与验收（来源：FR-003）
- [x] Check 009：`checklist.md` 存在，本件即证据（来源：FR-003）
- [x] Check 010：四件套均为非空文件，位于 `specs/007-project-structure-standardization/`（来源：FR-003）

## 2. 编号与配对

- [x] Check 011：`specs/` 编号 001—007 连续，无缺口（来源：FR-002；证据：第四十九件 N1）
- [x] Check 012：`specs/007` 目录名匹配 `^\d{3}-[a-z0-9][a-z0-9-]*$`（来源：FR-002）
- [x] Check 013：`spec.md` frontmatter 含 `recommendation:` 并指向 007 建议书（来源：FR-005）
- [x] Check 014：建议书头部“配对规格”指向 `specs/007-project-structure-standardization/`（来源：FR-001）
- [x] Check 015：建议书文件名以 `007-` 开头，日期 `YYYYMMDD`（来源：FR-002）
- [x] Check 016：`specs/README.md` 覆盖 001—007，每号恰一行（来源：FR-004；证据：第四十九件 N5）
- [x] Check 017：001—006 标“历史豁免”，不因缺建议书 FAIL（来源：FR-006）
- [x] Check 018：索引无虚构号 099 行或无目录行（来源：FR-004）

## 3. 规则与门禁

- [x] Check 019：`工程实践规则.md` §13 登记配对、编号、状态、落点、门禁（来源：FR-001—FR-007）
- [x] Check 020：`audit_spec_pairing.py` 存在，含 N1—N7 与 `--selftest`（来源：FR-007）
- [x] Check 021：`audit-spec-pairing --selftest` 正向＋10 个负向夹具全过（实测 **11/11**：缺 checklist／建议书他号／未回指／缺 status／目录未入索引／索引行无目录／编号缺号／游离目录／建议书无同号 spec／任务书无同号 spec）（来源：NFR-004）
- [x] Check 022：`audit-spec-pairing --check` 在现行树 PASS（来源：FR-007）
- [x] Check 023：`audit-gate-registry` REGISTRY 与 STAGE_MAP 已登记第四十九件（来源：FR-007）
- [x] Check 024：`脚本与命令/README.md` 与 `AGENTS.md` 门禁表已登记第四十九件（来源：FR-007）
- [x] Check 025：门禁只读，不写库、不删文件、不新建根目录（来源：NFR-005；证据：脚本无写操作）
- [x] Check 026：门禁 `--check` 在 7 包规模下 <2 秒（实测 **0.078 秒**）（来源：NFR-006）

## 4. 回归与安全

- [x] Check 030：本批（形成期）无目录搬迁、改名、删除；实施批另按 Check 055—059（来源：NFR-002）
- [x] Check 031：本批无数据库写入、无备份变更（来源：NFR-005）
- [x] Check 032：本批无 `05-卷册大纲/` 改动（来源：NFR-002）
- [x] Check 033：本批零新增旁路备份；存量 1 件已于 2026-12-01 按 `旁路备份残留处置-20261201.md` 处置，复扫 PASS（来源：NFR-005）
- [x] Check 034：直角引号清零门禁 PASS（来源：项目红线 4）
- [x] Check 035：文档格式门禁 PASS（实际 `--check` 0 error；`--selftest` 因夹具未复制版本基线文件呈 exit 2，属既有假红，另案）（来源：项目门禁第十件）
- [x] Check 036：规则语料去重与条文用语门禁 PASS（来源：项目门禁第四十二、四十五件）
- [x] Check 037：口径同步与长线登记表检查 PASS（来源：项目常备门禁）

## 5. Phase 1—3（Phase 1 已完成；Phase 2—3 未启动）

- [x] Check 040：标准基线登记表覆盖 S01—S20＋STD-001—082，含复审列（来源：FR-008）
- [x] Check 041：架构五视图齐，每视图有干系人、关注点、模型、理由（来源：FR-009）
- [x] Check 042：记录生命周期三态判定表可操作，含保留期限与处置权限（来源：FR-010）
- [x] Check 043：命名与编号总表覆盖六类对象，例外有登记（来源：FR-011）
- [x] Check 044：数据元与引用元数据字段表可回查（来源：FR-012）
- [x] Check 045：根目录四路径有溯源与处置记录，B2 能拦新路径（来源：FR-013）
- [x] Check 046：AIP 声明成文，恢复演练记录含命令、校验、结果、限制（来源：FR-014）
- [x] Check 047：`specs/` 生命周期门禁覆盖评估结论成文，不重复判据（来源：FR-015）

## 5b. 结构施工（已批，2026-12-01 执行）

- [x] Check 055：施工清单含原路径／目标／动作／字节／sha256／引用／回退（来源：FR-016）
- [x] Check 056：全库引用扫描零悬空（来源：FR-017）
- [x] Check 057：每项有 ykla 明示；`12-数据库备份/` 删除逐次明示（来源：FR-016）
- [x] Check 058：执行后门禁通过；触及 05 时 05 内容／目录页门禁通过（来源：FR-017；`audit_rule_dup`、`audit_markdown_lint`、`audit_spec_pairing`、`audit_sidecar_backup` 均 PASS）
- [x] Check 059：回退演练通过；零未批准删除（来源：FR-016；锁文件回退 blob sha256 已复算，空目录 `mkdir` 可重建）
- [x] Check 060：记录 `rust/target` 总／debug／release 与二进制基线（来源：FR-018）
- [x] Check 061：Rust release／dev 构建配置统一，`target/` 未入库（来源：FR-018）
- [x] Check 062：本批结束 `target/` ≤500 MB，release 二进制 ≤10 MB，`target/debug` 为 0 或登记例外（实测 **161 MB／8.56 MB／0**；`cache check` PASS）（来源：FR-018）
- [x] Check 063：`rust/README.md` 含构建／清理／预算与例外口径（来源：FR-018）

## 6. 证据

- [x] Check 050：本批每项通过有可复现命令或产物路径（来源：Check 001—037、050—054）
- [x] Check 051：未取得证据项明确标注，未伪造（来源：本件全部检查项）
- [x] Check 052：建议书与 spec 状态一致：建议书 `in-progress`（Phase 1 完成；Phase 2 T030—T038 完成；Phase 3 T042 完成；007-A T041 完成、T040 接线完成待满；007-E 全链收口），spec `in-progress`（同）（来源：FR-006）
- [x] Check 053：批准记录已回写；Phase 1 T020—T024、Phase 2 T030—T038、Phase 2c T043—T046、007-A T041 首审已勾选；T040 接线完成、连续两季待满（来源：AC-10）
- [x] Check 064：007-E 全链收口承接：E-1—E-6 状态、矩阵 v1.0、开放缺口 G1—G14 处置已登记；T040／T050 时间闸门未勾完成（来源：FR-007、FR-019；证据：`007-E-6-验收矩阵-20261203.md` v1.0、`007-一致性与执行标准-20261212.md`）
- [x] Check 054：Phase 1 产物已落；`05-卷册大纲/` 零改动；R14 仅执行根目录四路径处置（来源：AC-11）
