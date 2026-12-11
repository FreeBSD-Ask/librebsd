# 任务清单：项目结构标准化（007）

**规格**：`specs/007-project-structure-standardization/spec.md`
**计划**：`specs/007-project-structure-standardization/plan.md`
**验收**：`specs/007-project-structure-standardization/checklist.md`
**建议书**：`01-项目管理/01-编纂规划与报告归档/007-项目结构标准化建议书-20261129.md`
**日期**：2026-11-29｜**风险级别**：中｜**复核轮次**：1
**批准状态**：ykla 2026-11-29 批准全部建议，但不实施；同日修订授权 R14。2026-11-30 按“执行除了数据库外的任务”完成 Phase 1（T020—T024）；2026-12-01 按“全部批准，授权”完成 Phase 2 T030—T038 与 Phase 3 T042；2026-12-01 按“全权执行 007-A”完成 T041 首审并勾、T040 接线（连续两季待满）。

## Phase 0 治理层（本批）

- [x] T001 形成建议书 007：现状地图、标准四问、差距、方案、决策点（FR-001、FR-002）
- [x] T002 建立 `spec.md`：FR-001—015、NFR-001—006、需求自检（FR-003、FR-005）
- [x] T003 建立 `plan.md`：技术路线、文件地图、门禁计划、回退（FR-003）
- [x] T004 建立 `tasks.md`：Phase 0—3 任务与验收（FR-003）
- [x] T005 建立 `checklist.md`：本批与后续二值判据（FR-003）
- [x] T006 建立 `specs/README.md`：001—007 索引、配对表、历史豁免（FR-004、FR-006）
- [x] T007 增补 `工程实践规则.md` §13：配对、编号、状态、落点、门禁（FR-001—FR-007）
- [x] T008 新增第四十九件 `audit_spec_pairing.py`：N1—N7＋`--selftest`（FR-007）
- [x] T009 登记：`audit_gate_registry.py` REGISTRY／STAGE_MAP、`脚本与命令/README.md`、`AGENTS.md` 门禁表（FR-007）
- [x] T010 跑门禁并留证据：第四十九件、元门禁、工具表、规则语料、条文用语、校对、引号、文档格式、旁路备份、口径、长线（NFR-004）

**Phase 0 退出判据**：建议书与四件套齐；索引覆盖 001—007；规则 §13 登记；第四十九件 `--selftest` 与 `--check` PASS；Phase 0（形成期）无搬迁／改名／删除、无数据库写入、无 `05-` 改动；实施批按 Phase 2b。

## Phase 1 标准与架构（已实施，2026-11-30）

**例外**：T025 为批准记录，已完成；其余任务未实施。

- [x] T020 建标准基线登记表：覆盖 S01—S20＋STD-001—082，列版本、状态、条款、约束、例外、冲突、复审（FR-008；D-04）
- [x] T021 增补架构五视图：上下文、功能、信息、生命周期、工作区（FR-009；D-05）
- [x] T022 制定记录生命周期与处置政策：三态判定、保留期限、归档触发、处置权限（FR-010）
- [x] T023 制定命名与编号总表：目录、卷章节、spec、建议书、ADR、任务 ID、文件名日期（FR-011）
- [x] T024 登记数据元与引用元数据：日期、语种、国家、编码、DOI／ISBN／ISSN（FR-012）
- [x] T025 完成 D-01—D-05 批准与建议书／spec 状态回写（仅批准记录；不实施 Phase 1 产物）（FR-006）

**Phase 1 退出判据**：五件治理文档齐；标准表每条有复审列；五视图各有干系人与关注点；生命周期三态可操作。

## Phase 2 清理、保存与结构施工（部分实施：T030／T032／T034 完成；处置与施工未启动）

- [x] T030 根目录四路径只读溯源：`498116/`、`state/`、`498827/`、`499285/`，逐件记录路径、字节、sha256、来源提交（FR-013；D-06）
- [x] T031 出处置清单并取得 ykla 明示；删除或隔离后复扫为零（FR-013）
- [x] T032 建引用元数据字段映射：`references_fulltext` 与 GB/T 7714／ISO 690／DOI／ISBN／ISSN（FR-012）
- [x] T033 声明 AIP 并做一次恢复演练：命令、校验、结果、限制（FR-014）
- [x] T034 评估 `specs/` 是否纳入 `audit_task_lifecycle.py`；结论成文，不重复判据（FR-015；D-07）
- [x] T035 结构施工清单：原路径／目标／动作／字节／sha256／引用／回退（FR-016；R14）
- [x] T036 全库引用扫描与修复：规则／spec／AGENTS／台账／目录页／数据库路径（FR-017）
- [x] T037 执行搬迁／改名／删除：`git mv`／`git rm`；无旁路副本；ykla 明示；不含 `.trae/specs/` 清理（FR-016）
- [x] T038 门禁复跑与回退演练：`audit_rule_dup`／`audit_markdown_lint`／`audit_spec_pairing`／`audit_sidecar_backup`；05 加跑 05 门禁（FR-017）

**Phase 2 退出判据**：四路径有溯源与处置记录；B2 能拦新路径；引用映射可回查；AIP 声明与演练记录齐；搬迁／改名／删除清单、引用零悬空、门禁与回退演练通过。

**Phase 2 执行记录（2026-12-01）**：T031 已删除 `498116/`、`state/` 空目录；T033 AIP 恢复演练已完成，报告见 `01-项目管理/02-工程决策与技术债/AIP恢复演练-20261201.md`，AIP 声明见 `12-数据库备份/README.md`；T035 施工清单见 `01-项目管理/02-工程决策与技术债/结构施工清单-20261201.tsv`；T036 引用扫描无活引用；T037 无新增搬迁／改名／删除项；T038 门禁全部 PASS，旁路备份存量 1 件已按 `旁路备份残留处置-20261201.md` 处置。

## Phase 2c 资源足迹与构建缓存（2026-12-01 立）

- [x] T043 建立构建／缓存基线：`rust/target` 总／debug／release 体积、二进制体积、可再生缓存清单（FR-018）
- [x] T044 统一 Rust 构建配置：release strip／LTO／codegen-units／debug／incremental；dev incremental／debug（FR-018）
- [x] T045 清理可再生构建产物：`cargo clean --profile dev`、临时 target、空缓存；清理前后测量（FR-018）
- [x] T046 落体积预算与常态：`rust/README.md`、每批收口检查、`target/` 不入库；record 例外（FR-018）

**Phase 2c 退出判据**：release 二进制 ≤10 MB；本批结束 `target/` ≤500 MB；`target/debug` 为 0 或登记例外；`target/` 未入库。

## Phase 3 常态（已批，部分实施：T041／T042 完成，T040 待满两季）

- [ ] T040 第四十九件纳入每批收口（2026-12-01 接入 AGENTS.md 与 06-门禁体系每批必跑清单）；连续两季无空转（待满，最早 2027-Q1／Q2 收口；FR-007；记录见 `01-项目管理/02-工程决策与技术债/007-A-规范与常态台账.md` §一；2026-12-12 E-6 矩阵件 7 已登记挂账，不勾完成）
- [x] T041 标准登记表季度复审；换版有差异记录（FR-008；2026-Q4 提前基线审 2026-12-01，见 `01-项目管理/02-工程决策与技术债/007-A-规范与常态台账.md` §二；2027-02-28 为下一期）
- [x] T042 架构视图随结构变更更新；年度可信保存自评（FR-009、FR-014；证据：`08-五视图.md` 2026-12-01 复核注、`09-2026年度可信保存自评.md`）

## 剩余任务分组（007-A—007-D）

- **007-A 规范与常态**：T040、T041。
- **007-B annex 全链路**：T021—T024、T030—T034、T040—T044、T050。
- **007-C 代码库例外收口**：T6（附录 D）。**已完成（2026-12-01）**：补齐 1 448 787 条提交，11/11 库同模板、孤儿 0。
- **007-D 工具链与原始层**：T10、T14 完整版、T17（附录 D）。

组间零依赖；详见 007 建议书 §十五。

### 007-D 意图确证（档 A，2026-12-01）

- **① 用户原话（逐字）**：“你现在全权执行 007-D，有问题问我先”。四问裁定（逐字）：“T10 按哪个口径执行”→“按工具链收口（推荐）”；“上一会话遗留的 T14 半成品批次如何处置”→“接手续完并提交（推荐）”；“T14 本轮推进到哪一深度”→“全量清零（尽力推进）”；“T17 的 mutate/reingest/rollback 如何验证”→“生产库受控修订一次”。2026-12-01 追加令（逐字）：“允许改写05-大纲涉及的工具链。淘汰的工具脚本直接复核后删除”。
- **② 目标（可判定终态）**：T10＝工具链收口（六道 DB 门禁核验＋27 写库件接 `dbtool`，以原任务书 §13.4 为准，订正 007 附录 D 的 T10 描述笔误）；T14＝Python 数据库工具链入口清零（inventory 34 个 pending 逐个退役／归档／Rust 化，`import duckdb`／`duckdb.connect` 在工具链目录命中 0）；T17＝`dbtool raw mutate|reingest|rollback` 三子命令可用，每笔修订写 `raw_source_history`（`source_id`／`revision`／old-new hash／`changed_fields`／`reason`／`actor`／`batch_id`），并在生产库完成一次受控修订（专项备份＋guard＋水位锁）。
- **③ 非目标**：不做 T10 的“邮件分片转 Parquet 与合并库”（仍冻结到 Task 8.2/8.3 收口）；不碰 007-C 的 `03-原始史料库/01-代码仓库史料/07-BSD衍生项目/`；不碰 007-B 的 `annex-008-axiomatic-proof/formal/`（含未跟踪 `Axioms.tla`／`tlc-run/`）；不改 `12-数据库备份/` 正式归档体；不写非必要库、不作无理由数据修改。**05 面（2026-12-01 追加令解除原限制）**：允许改写 `05-卷册大纲/` 内涉及已退役工具链的引用（`claimdb_guard.py`／`register_waterlock.py`／`backup_databases.py`／`backup_outline.py` → `dbtool audit guard`／`dbtool lock`／`dbtool backup`／`dbtool backup-outline`），不改大纲卷章结构、不改内容层块。**淘汰脚本处置**：经复核确认 Rust 等价物覆盖且无程序化 import 者，直接删除（不留 Python 薄包装）。
- **④ 验收判据**：T10——六道门禁（naming／types／metadata／schema_contract／vocab／orphans）对全库 0 FAIL 或既有豁免在案，写库脚本版本校验覆盖；T14——工具链目录与计划任务配置 `import duckdb`／`duckdb.connect`／`python.*duckdb` 命中 0，`dbtool` 为唯一入口、CLI 为辅；T17——三子命令 `--help` 可用、selftest 通过、生产库一次受控修订后 `raw_source_history` 行数 >0 且 `revision`／`content_hash`／`updated_at` 同步，`dbtool raw verify` 仍 PASS。收口跑常备五件（口径同步／长线／元门禁／旁路备份／语料去重）＋第四十二／四十四／四十五／四十八／四十九件。
- **⑤ 手段自由度**：Rust（`crates/dbtool`、workspace `unsafe_code = "forbid"`）＋DuckDB CLI 2.0.1 为正式执行面；只读勘察用 `duckdb -readonly`；写库走 `dbtool audit guard`＋`dbtool lock`＋专项正式备份；不引入 Python DB 入口、不新增定时任务、不以旁路副本留痕（Git＋`12-数据库备份/` 正式槽）。
- **⑥ 未知／[待验证]**：① 34 个 pending 脚本全量清零是否可在本轮完成——按“能推多少算多少，未完成项登记断点”处理；② 生产库受控修订的具体对象与理由——须先只读选定一行（`db_text` 类、非 claim-bearing 或可复算者），经专项备份与 guard 后再写；③ 部分活跃 audit 门禁（第十九／四十三件等）Rust 化后与既有规则引用的一致性，由第四十八件工具表与第四十二件规则去重门禁复核。

### 007-C 执行记录（2026-12-01）

- **① 用户原话（逐字）**：“你现在全权执行 007-C，有问题问我先”；路径裁定（逐字）：“有的本地有，没必要重复。不足的按1执行”。
- **② 执行**：`bsd-derivatives` 三仓缺失提交补齐——hardenedbsd-src 603 362（本地对象库 572 871＋远端按 SHA 补取 30 491）、pfsense-src 583 712（本地 467 850＋祖先补全 100 630＋远端补取 15 012）、trueos-src 261 713（新建 `--filter=tree:0` 克隆，81 MB）；共 **1 448 787** 条，抽取口径经 200 条在库提交逐字段回归 0 差异。
- **③ 迁移**：T6 core／files／tags 三件 SQL；commits PK `(repo_name, commit_hash)`、commit_files PK `id`＋UNIQUE＋FK、日期 TIMESTAMP、`commit_parent` 2 482 936、contributors 视图；自然键重复 1 277 行入 `quarantine_commit_files_dup`，孤儿 0。
- **④ 验收**：commits 2 412 344；commit_files 19 574 558；`dbtool audit guard` PASS；naming 0；orphans 0；schema-contract 0（`dbtool contract --write` 已刷新契约）；types 仅 `schema_meta.checksum` 误报。
- **⑤ 回退**：替换前专项备份 `20261201_182121.duckdb.gz`（integrity ok）；影子库在系统临时目录完成，逐项验证后替换。
- **⑥ 证据**：数据库重构任务书 §13.19b；007 建议书 §十五 007-C 与附录 D.5；changelog.duckdb 本批条目。

### 007-E 收口承接（2026-12-12）

- **范围**：`007-E-并行会话任务书-20261202.md`（v1.29）六组 E-1—E-6，承接本任务书与数据库重构的剩余任务；E-1 必要前提，E-2—E-5 并行，E-6 收尾。
- **结果**：E-1—E-5 分别于 2026-12-02／03 闭环（`2eca809f6`、`6f2d45641`、changelog 3755／3758、3757＋`334e3bd3b`、`86c978ad9`）；E-6 于 2026-12-12 收口，矩阵 `007-E-6-验收矩阵-20261203.md` v1.0：七族 49 格 PASS 40／WARN 5／PENDING 0／N/A 4，十一件 11 闭环，开放缺口 G1—G14 已闭环 6／接受差异 2／登记遗留 4／外部线 1／记录 1。
- **对本任务书的影响**：T040／T050 仍为时间闸门，只挂账不勾完成；G4 的 FreeBSD 日期残余 21 行待 ykla 人工裁定；G9 cargo-vet 为持续项；G5／G6／G7／G12 为接受终态。
- **一致性核对**：`01-项目管理/02-工程决策与技术债/007-一致性与执行标准-20261212.md`。

## 规则

- 每个任务有需求来源与验收 Check；未完成不得勾选。
- 新增任务保持编号唯一，不重用已删除编号。
- 任务变更同步 `checklist.md` 与建议书状态。
- Phase 1—2 已获原则批准；2026-11-30 已执行 Phase 1（T020—T024）与 Phase 2 只读项（T030／T032／T034）；2026-12-01 已执行 T031／T033／T035—T038，Phase 2 全部完成。
- 本批不执行 `05-卷册大纲/` 与 `.trae/specs/` 的搬迁／改名／删除，不删除 `12-数据库备份/` 正式归档体；R14 仅覆盖已列入清单的根目录处置。
