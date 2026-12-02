# 实施计划：claim 库与释疑库证据基座重建（008）

**规格**：`specs/008-claim-doubt-evidence-base/spec.md`
**建议书**：`01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md`
**日期**：2026-12-02｜**风险级别**：高｜**复核轮次**：4（v3.1）
**批准状态**：ykla 2026-12-02 批准目的层、处置语义与分组；同日令合并 Task 8.2／8.3 与吸收 162 剩余任务，重排 A 卷域综合组 8 组；**v1.4 新增口径、v3.0 四项裁定与 v3.1 十组拆分（008-2—008-11）经 ykla 2026-12-02 批准**。执行另行明示启动。

## 一、技术路线

1. **只读起步**：008-1 先只读抽取目标集与 schema 勘察，产出判据字典 v0 与九表 schema；此阶段不写库。
2. **契约先行**：九表（六张核心表＋`criteria_dict`／`target_identity`／`fill_link`）schema 冻结后，其余组方可并行。
3. **分批裁决**：claim 全量按批（单批 ≤2 000 条，以水位锁持有时间与事务可回滚为准）判定；每批产出 `slot_assignment` 行，五态齐全方可提交。
4. **对账独立**：本卷域内对账与精判以 `claim_id` 异步连接；E 回填前“合格落位”为暂定，回填后方可转最终合格。
5. **分层删除**：归档→软标→复核→硬删，四步分离；硬删前必备份槽与台账。
6. **大纲纠正后置**：各卷域组在本卷域结论稳定后执行纠正；全库终检在 008-12，走装配与九件门禁链。
7. **合并后：卷域综合、端到端**（v1.3）：合并 Task 8.2／8.3 后，008-2—008-11 改为十个卷域综合组，每组对其卷域（**按 claim 数等量划分，卷为不可分单元**）端到端执行“claim 精判→疑库→对账→**子节改题（先 5 候选，再落账）**→骨架填充（P1—P5）”；**恢复 162 §15.2.1“先改题后填充”与 §15.3.3 每 3 章人工验收**；008-1 承担全局基座与全局初判归卷（卷域分区的前提）；008-12 收尾。组内全量自我复核四判据。
8. **v1.4 新增口径（本轮仅并入文档、不执行）**：改题前 `title-design/V*.tsv` 的 `status` 仅置空（FR-030）；每子节先拟 5 候选再五维择优，先 V75 第 1 章样本供审（FR-029）；填充严格化——有图必嵌、≥2 段完整长引文、≥1200 字、GB/T 7714 全著录（FR-031）；逐项目质量评价矩阵 `quality-eval-matrix.md`（FR-032，锚 GB/T＋ISO＋FAIR＋IEEE）；P1 系统调用疑库＋全文库（FR-033）；全局防垃圾入库与 CI 修订（FR-034）；整体再计算留待收尾（T811）。

## 一之二 工具链与实现语言（ykla 2026-12-02 令）

- **长期工具链一律 Rust**：新增 crate `crates/claimaudit`（加入 `00-编纂规则与格式规范/01-规则/脚本与命令/rust/Cargo.toml` workspace，成员继承 `[lints] workspace = true`，`unsafe_code = "forbid"`），子命令：
  - `targets` 抽目标集；`judge` 落位判定；`reconcile` 哈希对账；`link` 双库互指；`normalize` 旧→新映射与路径归一；`rubric` 六维评分汇总与阈值判定；`report` 台账与报表。
  - 全部以 prepared statement 参数绑定写读，`--dry-run` 为默认，`--apply` 显式写盘；大表流式读取，不整表载入内存。
  - 依赖版本锁定并审计；第三方 unsafe 以版本锁定控制，自有代码零 unsafe（第五十件 `audit_rust_unsafe.py`）。
- 验收：`cargo fmt --check`、`cargo clippy -- -D warnings`、`cargo test`、`cargo deny check`、`cargo geiger`、第五十件全过；按工程实践规则 §16 以库／文件／分区并行，上限 1—8，输出顺序与串行版逐行一致，并附峰值并发 >1 单测。
- **Python 仅限临时**：一次性探查、抽样核验、图表生成置 `script/`，不入库、不被规则引用；不得作为长期流水线入口。
- **DuckDB 运行面**：仍由 `dbtool`（Rust）承担写库门禁与水位锁；`claimaudit` 只做判定与对账计算，写库经 `dbtool` 契约。

## 二、文件地图

| 产物 | 落点 | 组 |
| ---- | ---- | -- |
| 目标集表 | claim 库内 `target_set`（或独立库，008-1 决策并登记） | 008-1 |
| 判据字典 | `criteria_dict` 表＋`specs/008-…/criteria.md`（可选） | 008-1 |
| 落位判定 | 各组 `slot_assignment_g{N}` → 合并入 `slot_assignment` | 008-2—008-11（各卷域） |
| 释疑复核 | 各组 `doubt_review_008_g{N}` → 合并 | 008-2—008-11（各卷域） |
| 双库互指 | 各组 `doubt_claim_link_g{N}` → 合并 | 008-2—008-11（各卷域） |
| 原始库对账 | 各组 `source_reconciliation_g{N}` → 合并 | 008-2—008-11（各卷域） |
| 归档 | 各组 `quarantine_claim_008_g{N}` → 合并 | 008-2—008-11（各卷域） |
| 口径归一 | 两库 `schema_meta`＋ADR | 008-1（全局） |
| 大纲纠正 | `05-卷册大纲/`／`旧大纲-20261023/` | 008-2—008-11（本卷域）＋008-12 终检 |
| 骨架填充 | 树内 `.md` frontmatter（`filled`／`closed`）＋`exceptions`／`surplus`／`supplement` 台账 | 008-2—008-11 |
| 子节改题 | `映射/title-design/V{NN}.tsv`＋`alias`＋装配产物 | 008-2—008-11 |
| 卷域划分 | LPT 结果表（**按 claim 数等量**，6 卷域组，卷为不可分单元） | 008-1 |
| 质量评价矩阵 | `specs/008-…/quality-eval-matrix.md`（16 实体 × 标准） | 008-1（T122） |
| 改题五候选 | `title_candidate` 表＋`title-design` 改账 | 008-2—008-11（T317） |
| 全局防垃圾 | `.gitignore`＋CI workflow（tracked-binary 扫描） | 全局（T901／T902） |
| 台账 | `changelog.duckdb`＋批次台账（合并者单写） | 各组产出，合并者落账 |
| 质量评分 | `quality_score`（六维＋Q＋评审批号） | 008-2—008-11 |
| 身份层 | `target_identity`（uid／path／title 版本／alias） | 008-1 |
| 可追溯链接 | `fill_link`（claim 侧唯一、target 侧可多，filled 标记） | 008-2—008-11 |
| 长期工具 | `00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/claimaudit`（Rust，unsafe forbid） | 008-1 起 |
| 形式层 | `axiomatic/`（Alloy 模型、收据、证书） | 008-1 |
| 合并 | 008-12 单点并入主库＋合并对账表 | 008-12 |

## 三、十二组契约与依赖（A 卷域综合组，v3.1）

| 组 | 输入 | 输出（契约） | 依赖 | 波次 |
| -- | ---- | ------------ | ---- | ---- |
| 008-1 基座与判据 | `outline.txt`、磁盘树、两库 schema、162 S0 台账 | `target_set`、`target_identity`、`criteria_dict` v0、九表 schema、`claimaudit`、公理化、**全局 `slot_assignment` v0（claim 归卷）**、**按 claim 数等量的卷域划分表** | 无 | Wave 0／0.5 |
| 008-2—008-11 卷域综合组（十组，按 claim 数等量，卷不可分） | `target_set`、判据 v0、`slot_assignment` v0（本卷域）、162 台账 | 本卷域：`slot_assignment` 精判、`doubt_review_008`、`source_reconciliation`、骨架填充（`filled`／`closed`）、`title_version`／`alias`、`fill_link`；**各写本组输出库** | 008-1 | Wave 1 |
| 008-12 收尾 | 2—11 全量自我复核结论＋各组输出库 | 总验收闸门判决、**单点合并与对账**、硬删台账、证书、checklist | 2—7 | Wave 2 |

**契约铁律**：组间只经九表、`target_set`、判据版本与卷域划分表通信，不直接读写他组中间文件；`target_uid`、判据版本号与目标集版本号写入每一行，保证可复现；卷为不可分单元，同卷章不跨组，卷域按 **claim 数等量 LPT** 冻结；全局面仅合并者单写。

## 三之二 质量评价体系与逐条人工工作流

- **评分本体**：`quality-rubric.md` 定义 T／E／A／F／P／L 六维、权重、1／3／5 锚点与四态阈值；Q＝加权和。
- **逐条人工（不计成本）**：每条 claim 与 doubt 逐条评分，不以抽样替代全量；双人独立、互不可见；任一维分差 ≥1 或四态不一致即入第三人裁决，裁决理由留痕。
- **批次节奏**：建议 2 000 条/批；每批完成即算一致率与加权 Kappa（目标 ≥0.80），未达标该批重评并回训锚点。
- **补全流程**：T∧L 达标而 E 或 F 不足者入补全队列；补全只补骨架与格式，不改原文；补全后重评，F≥4、A≥4、P≥4 方可转合格落位（FR-019）。
- **既有复核**：`resolved`／`supported`／`rejected`／归档结论一律重评（FR-018）；差异单列裁定清单，不静默沿用旧结论。
- **报表**：每批六维均分、Q 分布、四态计数、一致率、误判抽检；全库质量趋势。

## 三之三 写入与合并（Q4 裁定：分组输出＋单点合并）

- **分组输出**：008-2—008-11 各写本组输出库（`slot_assignment_g{N}`／`doubt_review_008_g{N}`／`source_reconciliation_g{N}`／`doubt_claim_link_g{N}`／`quarantine_claim_008_g{N}`），表结构与主库一致；只写本卷域行，不写他组。
- **单点合并**：008-12 或合并者按 `claim_id`／`target_uid` 全序合并；合并前校验各组 schema 版本、行数、主键唯一；合并后跑对账（输入＝输出＋归档＋待处理归零、无重复、无孤儿）。
- **全局面单写**：`outline.txt`／`SUMMARY.md`／`index.html`／`targets.tsv`／`approvals.tsv`／`changelog.duckdb`／tag 台账仅合并者单写；组内不直接改，改经合并者队列。
- **锁序**：写库锁 → 全局面锁 → 提交锁，禁逆序；单批 ≤2 000 条，锁持有时间以事务可回滚为上限。
- **冲突**：同 claim 多组命中，以判据版本高者为准；仍冲突入人工裁决并留痕。同 target 多 claim 合法（≤12 块／小节），不视为冲突。
- **回退**：组库可整库回退；主库合并前写 `12-数据库备份/` 专项槽，合并失败按备份还原。

## 四、并行波次（A 卷域综合组）

- **Wave 0（短串行，008-1）**：发布 `target_set` v0、`criteria_dict` v0，冻结身份层 `target_identity`（uid 不可变、path／title 可变、alias 表）与 `fill_link`，九表 schema 冻结（含索引与主键），完成写库门禁基线；导入 162 的 S0 状态机与 P0 前置；完成 T121—T123（按卷惰性置空准备、矩阵升版、防垃圾规格）。
- **Wave 0.5（008-1，全局批）**：`claimaudit` 先做元数据路由（T124，小时级），再做语义精化（T125，天级），产 `slot_assignment` v0（claim→卷／节归卷；49.8 万分批）；**卷域划分按 claim 数等量 LPT 复平衡一次**（T115b）。
- **Wave 1（十卷域组逻辑并行，008-2—008-11；实际同时在线 ≤6 线轮转）**：各卷域组对本卷域端到端执行（claim 精判→疑库→对账→**子节改题（5 候选→落账）**→骨架填充 P1—P5）；claim 与对账以 `claim_id` 异步连接；每组建内全量自我复核后交付；**恢复 162 每 3 章人工验收**；各组写本组输出库。
- **Wave 2（收口，008-12）**：008-12 **全量、不分层抽样**交叉复验 1—11、总验收闸门、**单点合并与对账**、硬删批次、证书重签、checklist 收口；008-1 判据升 v1 并对差异集增量复跑；T811 整体再计算。

**可追溯闸门（FR-021）**：收口前跑 `audit_target_identity` 与 `claimaudit verify-links`，判据为：claim 侧唯一、target 侧 ≤12 块、无幽灵／漏登、无重复哈希链接、拒斥与出让待定零入纲；骨架清零与改题一致。该设计由 `axiomatic/` 公理化计算（`correspondence.als`，v2.0 合并域重算）验证。

## 五、门禁计划

| 触发 | 门禁 |
| ---- | ---- |
| 建九表／改 schema | `dbtool audit guard --db <库>`；ADR 登记；`audit_databases.py` |
| 批量写库 | `dbtool audit guard` → 水位锁 `probe→acquire→…→release` → `rotate_guard_state.py` pre/post |
| 审计表写入 | `audit_provenance_dupes.py`（provenance 类）、九表完整性门禁 |
| 合并组库 | schema 版本一致、行数守恒、主键唯一、无孤儿；合并对账表 0 差异 |
| 改大纲 | 装配 → 目录页九件 → 三套浏览器回归 → 第十件 |
| 新增文件 | 第二十四件（引号）、第二十八件（加粗空格）、第四十四件（校对）、第四十二件（规则去重） |
| 立项收口 | 第四十九件 `audit_spec_pairing.py --check`；第五十件（如涉 Rust） |
| 新增／改 Rust 源码 | 第五十件 `audit_rust_unsafe.py`（`--selftest` → `--check`）；`audit_tool_registry.py` 登记 `claimaudit` |
| 质量评分落库 | `quality_score` 一致性：五态和＝总数、Q 与五态不矛盾 |
| 可追溯链接／身份层写入 | `audit_target_identity`（uid 唯一、路径／别名无冲突、无悬空／幽灵／重复链接） |
| 公理化模型变更 | Alloy 复跑四模型；`certificate.json` 过期即重证 |

## 六、回退

- 每批前：`12-数据库备份/` 专项槽＋`dbtool backup`。
- 每批后：断言块外与主表行数守恒；失败即整批回滚（事务或备份还原）。
- 硬删批次：先软标与归档，复核通过才删；删后留逐条台账（原 id、哈希、批号）。
- 大纲改动：Git 留痕，按 `git show` 回退；装配产物由 `assemble_index.py` 再生。

## 七、风险

| 风险 | 级别 | 缓解 |
| ---- | ---- | ---- |
| 语义误判致有价值 claim 被删 | 高 | 分层处置＋抽检＋硬删前复核；软标可回滚 |
| 旧 24 卷→75 卷映射缺口 | 高 | T304 先实测缺口，不猜测填补；缺口单列 |
| 49.8 万全量成本 | 高 | 分批可续跑；判据版本化；只对差异集复跑 |
| 判据主观性 | 中 | 判据字典固化＋双人／双模型交叉＋留痕 |
| 组间契约漂移 | 中 | schema 冻结＋版本号入行＋契约门禁 |
| 十组并行写入冲突 | 高 | 分组输出＋单点合并；全局面单写；锁序固定；单批 ≤2 000 条 |
| 全量评审产能不足 | 高 | 按 claim 数等量拆分；12 名全职评审 1—2.4 年；增组不降抽样 |
