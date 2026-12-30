# specs 索引

**性质**：`specs/` 的唯一索引与配对表。
**规则**：`00-编纂规则与格式规范/01-规则/工程实践规则.md` §13（2026-11-29 立）。
**门禁**：`dbtool audit-spec-pairing`（第四十九件；源 `00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/spec_pairing.rs`）。

## 编号与配对规则

- **号段**：`specs/<NNN>-<slug>/` 与建议书 `<NNN>-<标题>-<YYYYMMDD>.md` 共用三位编号；从 001 起连续，不跳号、不复用；作废保留号位并标 `retired`；经用户明示并入他号者，删行并在表下说明（如原 008 并入 007），其号位可经用户明示释放给新任务书（新 008 须重新立项，不复用原内容）。
- **历史豁免**：001—006 为 spec-only 历史件，建议书栏记 `—（历史豁免）`；自 007 起强制配对，不追溯改写。
- **四件套**：`spec.md`／`plan.md`／`tasks.md`／`checklist.md` 为最小集，缺一即不成立；`research.md`、`data-model.md`、`contracts/` 等为可选扩展件。
- **配对**：`spec.md` frontmatter 的 `recommendation:` 指向建议书；建议书头部“配对规格”指回 spec 包；任务书形态的 G0 文件与建议书同权，按同号配对。
- **状态**：`draft` → `approved` → `in-progress` → `closed`／`retired`；建议书与 spec 状态应一致。
- **落点**：建议书置 `01-项目管理/01-编纂规划与报告归档/`；spec 包置 `specs/`；不新增根目录。

## 索引

| 编号 | slug | 建议书 | 四件套 | 状态 | 备注 |
| ---- | ---- | ------ | ------ | ---- | ---- |
| 001 | oaa-f1f4-next-batch | —（历史豁免） | 齐 | 历史 | 原始输入见 `spec.md`；无 frontmatter |
| 002 | dvd6-journal-db | —（历史豁免） | 齐 | 历史 | 含 `contracts/`、`data-model.md`、`quickstart.md`、`research.md` |
| 003 | login-claim-outline | —（历史豁免） | 齐 | 历史 | 含 `final-report.md` 与扩展件 |
| 004 | refactor2026-backlog-merge | —（历史豁免） | 齐 | 历史 | 含 `contracts/` 与扩展件 |
| 005 | outline-landing-execution | —（历史豁免） | 齐 | 历史 | 含 `dryrun-20261024.md` 与扩展件 |
| 006 | toolchain-db-standardization | —（历史豁免） | 齐 | 已收口 | 含 `BINDING.tsv`、`axiomatic/`、`subspecs/`、`deliverables/` |
| 007 | project-structure-standardization | [007-项目结构标准化建议书-20261129.md](../01-项目管理/01-编纂规划与报告归档/007-项目结构标准化建议书-20261129.md) | 齐 | in-progress（v2.7／spec v1.12；Phase 1 完成；Phase 2 T030—T038 完成；Phase 2c 完成；Phase 3 T042 完成；007-A T041 完成、T040 待满；007-C T6 完成；annex P1 完成、P2 Alloy 层完成；Lean 已解除封存；2026-12-16 工程体检补遗） | Phase 1 T020—T024 完成；Phase 2 T030—T038 完成；Phase 2c T043—T046 完成（target 1 221.4→392.1 MB）；旁路备份存量已处置；007-C 完成 `bsd-derivatives` 补齐 1 448 787 条提交、T6 11/11 同模板、孤儿 0；annex P1 形式系统完成、P2 Alloy 层 run SAT／check UNSAT；Lean 已解除封存，P2 Lean 待安装；原 008 并入 007 附录 C，原 008 顶级编号释放，新任务书自 008 起；子规格 `annex-008-axiomatic-proof/`；**v1.12 补遗**：dbtool 拆 lib target、S09 工具总表重生成（第四十八件 PASS）、术语门禁 `--fix`、入纲写入器接 WO-007 三合一归一（T24）、ADR-0031／0032、部署体积警戒 |
| 008 | claim-doubt-evidence-base | [008-claim库与释疑库证据基座重建建议书-20261202.md](../01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md) | 齐（含 `quality-rubric.md` v2.1、`quality-eval-matrix.md`、`data-model.md`、`axiomatic/`＋Alloy 与 Lean 双层、`wave2/008-21-定稿子节标题重拟任务书.md`） | approved（spec v1.9.0／口径 v3.4；目的层＝证据基座重构＋05 大纲骨架填充＋子节改题＋008 定稿题面重拟；处置＝分层；Wave 0 基座 008-0＋Wave 1 旧十组（已收尾）＋Wave 2 十卷域组 008-1—008-10（2026-12-29 由二十组压并；旧二十组号退役）＋Wave 2.5 定稿题面重拟独立线 008-21＋最终收尾 008-99；**2026-12-23 增 FR-035**；逐条人工＋质量评价体系 v2.1；FR-029—035；执行待明示） | 可填充性为唯一验收闸门＋六维质量评分五态；49.8 万 claim 全量逐条单评＋抽检、2 995 条 doubt 重评；与本地原始库哈希对账；**claim 侧可追溯双射（同一小节可多条，≤12 块）**；长期工具 `claimaudit`（Rust，unsafe forbid）；v3.0 公理化 30 命令 0 mismatch；Lean 沿用 v1.2 基线待移植；**008-21**：定稿 10,008 小节子节标题重拟（第一卷标准＋五候选），独立进度台账 `wave2/008-21-改题进度.tsv`，与 008-1—008-10 并行不冲突；审阅见 `review-20261202.md` |
| 009 | rust-production-stack | [009-Rust生产栈迁移建议书-20261214.md](../01-项目管理/01-编纂规划与报告归档/009-Rust生产栈迁移建议书-20261214.md) | 齐 | closed | A（`serve-index`）＋B（`build-zola`）已落地；全量逐字节对照通过；Playwright 测试面例外保留 |
| 010 | storage-runtime-governance | [010-存储与运行时治理建议书-20261221.md](../01-项目管理/01-编纂规划与报告归档/010-存储与运行时治理建议书-20261221.md) | 齐 | in-progress | Phase A 止血：root-manifest、script 配额、B2 根目录拦截、第四十件扩展；存量由其他会话处置；Phase B—D 待窗口 |
| 011 | zola-site-deployment-and-audit-hardening | [011-Zola部署链与审计门禁加固建议书-20261230.md](../01-项目管理/01-编纂规划与报告归档/011-Zola部署链与审计门禁加固建议书-20261230.md) | 齐 | approved | 部署链 v1.2.0 钉定、`zola check`＋阻断 `zola-sep-audit`、540 编辑链接、条幅体积告警、`dbtool cache/gc` 修复、37 源文修复 |
| 012 | full-project-consistency-audit | [011-全项目一致性与完备性审计及治理建议书-20261228.md](../01-项目管理/01-编纂规划与报告归档/011-全项目一致性与完备性审计及治理建议书-20261228.md) | 齐 | draft | 全量一致性与完备性审计（2026-12-27—28）：69 件门禁基线＋四层精读＋整改方案 Phase A—D；整改执行另批明示 |

**008 号说明**：原 008 公理化证明任务书与 spec 已于 2026-11-30 并入 007（任务书附录 C＋`specs/007-project-structure-standardization/annex-008-axiomatic-proof/`）；原 008 顶级编号已释放。按 ykla 2026-11-30 令，新任务书从 008 起另立。现 008 号位由新任务（claim 库与释疑库证据基座重建）重新立项，不复用原 008 内容。

## 维护口径

- 新增 spec 包：先建目录与四件套，再补本表一行，最后跑第四十九件。
- 改名或改状态：同批改本表与 `spec.md` frontmatter，跑第四十九件。
- 作废：保留目录与号位，状态改 `retired`，本表备注写原因；不删号、不复用。
- 本表由人工维护；第四十九件只读校验，不自动改写。
