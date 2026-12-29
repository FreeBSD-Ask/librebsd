# 任务清单：claim 库与释疑库证据基座重建＋大纲填充（008，v3.4 十组版＋008-21 定稿题面重拟线）

> **v3.4 现行口径（2026-12-29 ykla 全面批准）**：Wave 2 已由二十组压并为**十组 008-1—008-10**（编号连续；旧→新 crosswalk 见 `wave2/00-波2十组压缩合并-20261229.md`）；卷域唯一真值＝`05-卷册大纲/映射/卷域划分-wave2-10组.tsv`，组级真值＝`wave2/组级进度台账.tsv`（10 行）；旧二十组映射退役至 `05-卷册大纲/映射/reference/卷域划分-wave2-20组-退役-20261229.tsv`；文中凡 2026-12-29 以前书写的“008-1—008-20／二十组”均为历史沿革，以本条为准。

**规格**：`specs/008-claim-doubt-evidence-base/spec.md`
**计划**：`specs/008-claim-doubt-evidence-base/plan.md`
**验收**：`specs/008-claim-doubt-evidence-base/checklist.md`
**建议书**：`01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md`
**日期**：2026-12-02（2026-12-29 升版 v3.4 十组并组）｜**风险级别**：高｜**复核轮次**：2
**批准状态**：ykla 2026-12-02 批准立项与三项决策；同日令合并 Task 8.2／8.3 与吸收 162 剩余任务，重排 A 卷域综合组 8 组；**v2.1 新增口径（FR-029—034）经 ykla 2026-12-02 全量批准**；**v3.0 四项裁定（可追溯双射／入纲素材块／全量等量拆分／分组输出单点合并）与 v3.1 十组拆分（008-2—008-11，收尾改 008-12）经 ykla 2026-12-02 批准**。**2026-12-21 状态：Wave 1 收尾；Wave 2 二十组建账（READY），先清障后以 008-14 试点。**2026-12-21 ykla 批准 v3.2：Wave 1 008-2—008-11 收尾；重拆 Wave 2 二十卷域组 008-1—008-20；Wave 0 基座改 008-0、最终收尾改 008-99；FR-017／NFR-011 单评＋抽检；FR-031 分层验收**；**2026-12-21 后令：批准 20 线并行轮转支持与 10 个子代理授权，二十组均 READY（开工前遗留已清，本批不推进）**。**2026-12-23 ykla 令（v3.3／spec v1.8.0）：新增 008-21 定稿子节标题重拟独立线（FR-035，T331—T342），与 008-1—008-20 并行，改题进度单独标识。**

**分组原则（A 卷域综合组）**：Wave 0／0.5 基座 **008-0**（跨卷域）＋ Wave 1 旧十卷域综合组 **008-2—008-11**（2026-12-21 收尾，任务书留档 `wave1/`；结转 Wave 2）＋ Wave 2 十卷域综合组 **008-1—008-10**（按剩余工作量等量 LPT 划分，卷不可分，端到端；旧二十组任务书 `wave2/008-1..008-20-卷域综合组任务书.md` 留档为历史件，十组续跑入口见 `wave2/00-波2十组压缩合并-20261229.md`，划分表 `05-卷册大纲/映射/卷域划分-wave2-10组.tsv`）＋ Wave 2.5 独立收尾线 **008-21**（定稿子节标题重拟；不领卷域、不参与 T301—T325；任务书 `wave2/008-21-定稿子节标题重拟任务书.md`；进度台账 `wave2/008-21-改题进度.tsv`）＋最终收尾 **008-99**（Wave 3）。原 008 功能组任务（旧 T201—T708）已并入下述 008-0 与“卷域综合组标准包”，旧编号作废，不另保留。

## Phase 0 立项（已完成）

- [x] T001 形成建议书 008：意图确证、现状测绘、可填充性判据、分组分解（FR-001）
- [x] T002 建立 `spec.md`：FR-001—FR-015、NFR-001—NFR-008（FR-001—FR-015）
- [x] T003 建立 `plan.md`：技术路线、文件地图、组契约、门禁、回退（FR-014）
- [x] T004 建立 `tasks.md`：分组任务与依赖（FR-014）
- [x] T005 建立 `checklist.md`：二值判据（FR-003）
- [x] T006 `specs/README.md` 增 008 行（FR-001）
- [x] T007 跑第四十九件 `--selftest` 与 `--check`（NFR-004）

## Phase 0.5 合并重排（本批）

- [x] T008 合并 Task 8.2／8.3 入 008，重排 A 卷域综合组 8 组；四件套同步升版 v1.3（FR-014、FR-024）
- [x] T009 吸收 162 号文剩余任务；162 转历史参照加指针注，正文不改不删（FR-027）
- [x] T010 合并域重跑公理化 Alloy 四模型并重绑证书（FR-028；见 §十五；v2.0 为 26 命令 MISMATCH 0，证书 v2.0-merge；v3.0 见 T117）

## 008-0 基座与判据（Wave 0／0.5）

- [ ] T101 只读勘察：`outline.txt` 四级结构与磁盘树一致性；量出卷／章／节／小节与 `filled`／`skeleton`／`closed`（FR-001、FR-025）
- [ ] T102 抽 `target_set`：为每个 active 小节生成 `target_id`、题名、层级、路径、主题标签（FR-001）
- [ ] T103 主题标签映射：按 75 卷主题域打 BSD 血统／Linux 锚定／比较类标签（FR-002）
- [ ] T104 固化 `criteria_dict` v0：T／E／F 三判据规则、阈值、版本号（FR-002）
- [ ] T105 冻结九表 schema：主键、外键、索引、`criteria` 与 `target_set` 版本列（FR-011、NFR-002）
- [ ] T106 决策九表落点并登记 `folder_db_registry.csv`／`schema_meta`（FR-009、FR-011）
- [ ] T107 写库门禁基线：`dbtool audit guard` PASS 证据（FR-012）
- [ ] T108 冻结 `quality-rubric.md` v1：六维权重、1／3／5 锚点、五态阈值（FR-016）
- [ ] T109 建 Rust crate `crates/claimaudit`：workspace 成员、`unsafe_code = "forbid"`、`--dry-run` 默认、子命令骨架（FR-020、NFR-005、NFR-009）
- [ ] T110 `criteria_dict` 增补全条款与五态守序链（FR-019、FR-003）
- [ ] T111 身份层 `target_identity`：不可变 `target_uid`、`parent_uid`、`path`、`title`、`title_version`、`alias`（FR-022）
- [ ] T112 `fill_link` 表：claim 侧唯一、target 侧可多（≤12 块）、filled 标记、审计戳（FR-021）
- [ ] T113 身份稳定校验器 `audit_target_identity`：uid 唯一、路径别名无冲突、无悬空（FR-022）
- [ ] T114 导入 162 S0 状态机与 P0 前置：`closed` 机入规则、`surplus` 四列、`exceptions` 基线对齐（FR-025、FR-027）
- [ ] T115 卷域划分：T115a 按骨架／卷数预分旧 10 组（Wave 1）；T115b 已按剩余工作量等量 LPT 复平衡并冻结 Wave 2 十组（`卷域划分-wave2-10组.tsv`；2026-12-29 并组后剩余 666—985）；`claim_count` 已回填 v0 归卷 92,897 条（13 卷），UNDECIDED 405,562 条待 T301 归卷，claim 复平衡结构性推迟至 T301 后一次（不阻塞开工）（FR-014、FR-024）
- [ ] T116 全局初判归卷：按 T124（元数据路由）→ T125（语义精化）两段执行，产 `slot_assignment` v0（49.8 万分批，可中断续跑）；无匹配者入出范围候选（FR-003、FR-024、NFR-006）
- [x] T117 公理化重算：合并域 Alloy 四模型跑批＋重绑 `certificate.json`（FR-028；v2.0 见 T010；v3.0-traceable 已重跑，30 命令、MISMATCH 0）
- [x] T118 Lean 层：v3.0 定义已移植并重建，`lake build` 7 jobs success（FR-023、FR-028）
- [ ] T119 发布判据 v0＋目标集 v0＋卷域划分表，通知 Wave 1 十组开跑（历史；Wave 2 十组按 `wave2/` 任务书启动）（20 线并行轮转，已批准 20 线轮转支持与 10 子代理）（FR-014）
- [ ] T120 判据升 v1：最终收尾 Wave 3 对差异集增量复跑（FR-002、FR-014）
- [ ] T121 改题台账置空准备：**按卷惰性置空**——某卷进入作业前，把 `title-design/V{NN}.tsv` 的 `status` 存入新列 `status_pre008`，再将 `status` 置空；同批重签 `approved/V{NN}.title.ok`＋`approvals` 重批行，避免 `ledger_sha256` 失效阻断合并器（FR-030；执行待启动明示）
- [ ] T122 质量评价矩阵升版 `quality-eval-matrix.md` v2：16 实体 × 标准；修 GB/T 7713.2 名称、GB/T 148 限定，补 GB/T 15834 与史学规范（FR-032）
- [ ] T123 全局防垃圾规格：`.gitignore` 防二进制／构建垃圾规则集＋CI tracked-binary 扫描方案（FR-034；规格层）
- [ ] T124 元数据路由（Wave 0.5 前段）：按 `raw_source.source_db`／`namespace`／`source_chapter`／`entity` 规则归卷，产 `slot_assignment v0a`（FR-003、FR-024）
- [ ] T125 语义精化（Wave 0.5 后段）：对无规则命中者做语义匹配，产 `slot_assignment v0b`；无匹配者入出范围候选（FR-003、FR-024）
- [ ] T126 双库互指契约：建 `doubt_claim_link` schema（claim_id／dual_marker_id／关键词＋时间窗／confidence）＋`outline_path` 归一规则（旧路径与非卷路径）（FR-006）
- [ ] T127 两库口径归一：`schema_meta`、字段口径、证据等级 L1—L5、命名、`claim_type` 枚举统一并登记；改 schema 走 ADR（FR-009）

## 卷域综合组标准包（Wave 2 008-1—008-10 各执行一遍，端到端；Wave 1 旧组留档）

> 每组以其卷域（`卷域划分表`）为界，T301—T325 全量适用于本卷域；十组并行轮转（ykla 2026-12-21 批准 20 线轮转支持；10 子代理授权）。卷为不可分单元。
> **执行顺序**：T317（5 候选）→T311（改题落账）→T312（装配门禁）→T301—T310（精判／疑库／对账／填充）→T313—T316（链接／复核／台账／回归）→T320—T325（互指／纠正／重评／疑库辅助／章批验收／组内对账）。**先改题后填充**，不得反转。

- [ ] T301 本卷域 claim 精判：`claimaudit` 分批，机判预核＋单评（`reviewer_b=single-review-<日期>`）＋每批 ≥10% 抽检，六维五态，写 `slot_assignment`（FR-003、FR-017、NFR-010、NFR-011）
  - **008-2 机判 v1 已跑（2026-12-06）**：`claimaudit judge --group 2`，12 236 条入 `slot_assignment_g2`；人工双盲签署未完成（`reviewer_b=machine-pending-human`）。口径见 `judge-engine-v1.md`。
- [ ] T302 本卷域疑库：`doubts_to_resolve` 四态（保留／落位／关闭／不合格），写 `doubt_review_008`（FR-005）
- [ ] T303 本卷域对账：`evidence.quote`／`text_hash` ↔ `raw_source` ↔ 本地原件行，差异四分类，写 `source_reconciliation`，E 回填（FR-008）
- [ ] T304 旧卷号映射：本卷域涉 vol 1—24 者经 `mapping.duckdb`／reference 表归一，缺口留痕不猜（FR-007）
- [ ] T305 P1 库内交叉复核＋旧大纲前置轮：核心四库＋二级库按触发；`surplus` 挂账再判读（FR-025）
- [ ] T306 P2 联网补证：全题面逐条检索留档；查重四键；≥2 独立来源；禁引来源置 `banned_source`（FR-025）
- [ ] T307 P3 入纲落块：按块规则写 ROW_MINE／DOC_MINE，≤12 块且 ≤16,797 B；`write_guard()`（FR-025）
- [ ] T308 P4 回填收口：树内 `status: filled`／`closed`＋`unresolvable`；`exceptions`／`supplement` 台账守恒（FR-025）
- [ ] T309 P5 残余处置：`unresolvable` 走查证；结构处置仅串行窗口报批（FR-025）
- [ ] T310 空骨架清零验证：本卷域 `status: skeleton` 计数＝0（FR-025）
- [ ] T311 子节标题重拟（8.3）：按判据源改题，`title_version` 留史、改号旧路径入 `alias`（FR-026）
- [ ] T312 装配与门禁：`assemble_index.py` → 九件 → 三套浏览器回归 → 第十件（FR-026）
- [ ] T313 `fill_link` 写入与去重：合格者入纲，REJECTED／UNDECIDED 零入纲，同哈希至多一条（FR-021）
- [ ] T314 组内全量自我复核：覆盖／一致／可复算／留痕四判据，未闭合不交付（FR-024）
- [ ] T315 批台账：`changelog` → 长线任务总登记表（008 行）；**仅大纲面变更**同步 92 §十一，claim 批次不写 92／98（FR-013、NFR-007）
- [ ] T316 卷级回归 6/6＋门禁矩阵（§八）＋第四十三件 D1—D6（FR-025、NFR-004）
- [ ] T317 每子节 5 候选→择优：先 V75 第 1 章样本供审，再卷内全量；五维 T/C/S/D/R 评分＋选中理由，写 `title_candidate`（FR-029）
  - **标题长度口径（ykla 2026-12-13 裁定，全局）**：每个英语单词算 1 字；空格、标点、数字不计；CJK 每字 1；40 字上限不变。第三十九件已按此实现：C8e 阈值调高至 80%；J1 过短标题全部重新拟定；B6 越界允许豁免。各卷拟题、自检与批次收口一律采用此口径，并处理本卷过短标题（新口径下 B6 下限 6 字为硬线，J1 节题下限 8 字由结构线重拟）。
- [ ] T318 严格填充：有图必嵌源图（题注＋来源）＋≥2 段完整长引文＋入纲块正文 ≥1200 字＋GB/T 7714 全著录＋符 GB/T 7713.2 体例；不足不得 `filled`（FR-031、NFR-003）
- [ ] T318b FR-031 分层验收：按 A／B／C 材料分诊——A 档严格填；B 档先 T306 补证后重判；C 档专项 T306 补证（不计成本），仍不足走 `exceptions`→`unresolvable／closed`（FR-031、T309）
- [ ] T319 疑库＋全文库系统调用：`doubts_standalone` 疑点→查证、`references_fulltext` key_facts／summaries／fulltext_blocks 抽取并交叉复核，命中与未命中逐题留痕（FR-033）
- [ ] T320 双库互指写入：按 T126 契约写 `doubt_claim_link_g{N}`，锚 claim_id／dual_marker_id／关键词＋时间窗；同步归一 `outline_path`（FR-006）
- [ ] T321 大纲同步纠正：本卷域与新判据冲突的挂靠、删并、改题同批纠正，走装配与九件门禁（FR-010）
- [ ] T322 既有结论重评：本卷域 `resolved`／`supported`／`rejected`／归档结论一律重评，差异列裁定清单（FR-018）
- [ ] T323 疑库辅助面核验：`non_doubt_markers`（1 302）与 `doubts_archive_20260924`（64）逐条核验，与 `doubts_to_resolve` 四态交叉（FR-005）
- [ ] T324 章批验收：每 3 章完成（迁移＋填充＋门禁）后提交 ykla 验收请求；未获验收不得开始下一批（162 §15.3.3）
- [ ] T325 组内输出与对账：写本组输出库（`*_g{N}`），跑行数守恒、主键唯一、无孤儿、无重复哈希对账（Q4；FR-011、FR-014）

## 008-21 定稿子节标题重拟（Wave 2.5 收尾独立线，与 008-1—008-10 并行）

> **边界**：只拟题，不改正文、不改卷／章／节三级题、不改结构；只写 `映射/title-design/final-rev/` 与 `wave2/008-21-*`；全局面与树件落账由合并者按 T312 单写。定稿口径=`status: filled`＋`closed`（2026-12-23 实测 10,008 小节；`skeleton` 不纳，转 `filled` 后追补）。合格标准以第一卷第 1—10 章现有题面为参照，符 T1—T7／C1—C8／S1—S4；进度单独标识于 `wave2/008-21-改题进度.tsv`（`TR-*`）。

- [ ] T331 基线冻结（008-21）：实测定稿集（filled＋closed 10,008 小节，75 卷）、逐卷量与 H1 漂移清单（树内 H1≠台账题 3,529 件，定稿面 1,138 件），落 `wave2/008-21-改题进度.tsv`（初始 `TR-PENDING`）；本批不改树、不改库（FR-035）
- [ ] T332 标准标定（008-21）：以第一卷第 1—10 章 370 题为样本，测题长（8—29，均值 11.1，9 字 31%）、题面句法（名词性论题短语为主）、含“的”比（69%）、问句（3）、冒号副题（12）、尾簇分布，写 `final-rev/00-合格标准与第一卷样本.md`；与现行 T1—T7／C1—C8／S1—S4 及 C8d／C8e 冲突处登记待裁（Q1）
- [ ] T333 逐题对读（008-21）：按章批读卷题、章题、节题、既有子节题、`thesis` 与定稿正文全部入纲块（含引文与文献）；必要时查本地库与联网核专名；记 `content_sha256`；不改写正文（FR-035）
- [ ] T334 五候选拟题（008-21）：每定稿小节拟 5 候选（排除旧题、互不雷同、不重复同节他题），按 FR-029 五维 T／C／S／D／R 评分（1—5），selected=1，写选中理由；T≥4、S≥4，同分取 R 高；全部低于门槛者重拟披露（FR-029、FR-035）
- [ ] T335 语义与形态自检（008-21）：S1 忠于定稿内容、S2 上下位一致、S3 同节平行、S4 异质不上题；T1—T7（含 2026-12-13 长度口径 6—30／40 硬上限）；C1—C8（弯引号、全角、官方专名、禁“谱系”、禁不可见字符）；每节句式族 ≥3、题长极差 ≥6、“的”题不过半；卷级对照第一卷画像；C8d／C8e 按第三十九件口径披露（FR-035）
- [ ] T336 批次留痕（008-21）：写 `映射/title-design/final-rev/V{NN}.tsv` 与 `final-rev/batches/ftitle-V{NN}-c{CC}-bNNN.md`、`final-rev/呈审/ftitle-V{NN}-c{CC}-呈审-YYYYMMDD.md`（旧题→五候选→选中→依据→分布自检→异常披露）（FR-035）
- [ ] T337 验收（008-21）：每 3 章（或卷末不足 3 章）合并提交一次 ykla 验收请求；登记 `pending_acceptance`；未获验收不得落账、不得开下一验收单元；验收结论写台账（`TR-SUBMITTED`→`TR-ACCEPTED`）（FR-035）
- [ ] T338 落账交接（合并者单写）：按 T312 链写 `title-design/V{NN}.tsv`（`title_version` 留史）、`design/`、`fragments/`、树内 H1（同步修正 1,138 件漂移）与文件名、`outline.txt`、`SUMMARY.md`、`index.html`（装配器）、`alias`、`title.ok` 重签、`approvals` 重批行、字体子集重建；跑装配＋九件＋三套浏览器回归＋第十件＋第三十九／四十一件＋L19 双射＋卷级回归 6/6（FR-026、FR-035）
- [ ] T339 并发一致性（008-21）：拟题后正文 sha 变化（组内返工／T318 重填）者置 `TR-STALE` 重拟；落账前逐题复核 `content_sha256`；本线只读树件，不写十组任何面（FR-035）
- [ ] T340 独立进度标识（008-21）：维护 `wave2/008-21-改题进度.tsv`（75 行；`TR-PENDING／TR-DRAFTING／TR-SUBMITTED／TR-ACCEPTED／TR-LANDED／TR-STALE／TR-BLOCKED`）；不并入 `组级进度台账.tsv` 十组状态；改题进度与填充进度分开报告（FR-035）
- [ ] T341 追补与收口（008-21）：`skeleton` 转 `filled` 后按同规则追补；定稿全集 10,008 题全部 `TR-ACCEPTED` 或 `TR-LANDED`（或经 ykla 批准豁免留痕）；向 008-99 交收口账（FR-035）
- [ ] T342 判据固化（008-21）：将第一卷画像与拟题自检（题长带宽、的题比、尾簇、问句、冒号、禁词、弯引号、不可见字符、H1 一致性）落固定脚本／门禁检查表并登记；防人判漂移（FR-035、NFR-010）

## 008-99 最终收尾（Wave 3）

- [ ] T801 交叉复验 Wave 1／Wave 2 各组（008-2—008-11 与 008-1—008-10）及 008-21 全量自我复核结论（全量、不分层抽样），判据 FAIL 退回补正（FR-024、FR-035）
- [ ] T802 总验收闸门：五态 100% 覆盖、可填充集 100% 可追溯、可追溯双向闭合、无幽灵／漏登／重复（FR-021）
- [ ] T803 硬删批次：审计闭合后按批删除，`12-数据库备份/` 专项槽＋逐条台账（FR-004、FR-015）
- [ ] T804 骨架清零与改题一致性终检：全库 `skeleton`＝0、`title` 改账与 `alias` 无悬空；008-21 定稿题面重拟 10,008 题全部 `TR-ACCEPTED`／`TR-LANDED`（或经批准豁免）；树内 H1＝台账题面 0 漂移（FR-025、FR-026、FR-035）
- [ ] T805 证书重签：`certificate.json` 绑定合并域新快照与模型哈希（FR-028）
- [ ] T806 `checklist.md` 全过收口（FR-013）
- [ ] T807 第四十九件 `audit_spec_pairing --check` PASS（NFR-004）
- [ ] T808 Rust 工具链验收：第五十件 `audit_rust_unsafe --selftest → --check`、`cargo fmt --check`、`cargo clippy -- -D warnings`、`cargo test`、`cargo deny check`、`cargo geiger` 全 PASS（NFR-009）
- [ ] T809 `claimaudit` 工具登记：`build_tool_registry.py`／`audit_tool_registry.py`／`脚本与命令/README.md`（FR-020、NFR-009）
- [ ] T810 总台账与 `changelog.duckdb` 收口（FR-013）
- [ ] T811 整体再计算：合并域＋新需求（5候选择优、严格填充、质量矩阵、防垃圾）后总重跑 Alloy 并重签证书（FR-028、FR-034）
- [ ] T812 单点合并与对账：Wave 2 008-1—008-10 各组输出库按 `claim_id`／`target_uid` 全序并入主库；校验 schema 版本、行数守恒、主键唯一、无孤儿、无重复哈希；合并对账表 0 差异（Q4；FR-011、FR-014）

## 全局规范任务（FR-034，跨组常备）

- [ ] T901 落地 `.gitignore` 防二进制／构建垃圾：`target/`、`*.exe`/`*.dll`/`*.rlib`/`*.pdb`/`*.obj`/`*.o`/`*.a`/`*.so`/`*.dylib`、`_tmp/`、`script/`、`*.bak*`（FR-034；执行待启动明示）
- [ ] T902 修订 CI：新增 tracked-binary／artifact 扫描作业，命中即 fail；docs 门禁与既有 CI 兼容；同步 duckdb 版本钉定（FR-034；执行待启动明示）

## 依赖与并行

- Wave 0：008-0（T101—T115、T117—T119、T121—T123、T126—T127）先完成，发布判据 v0、目标集 v0、卷域划分表（T115a）与公理化结果。
- Wave 0.5：008-0（T116＝T124→T125）全局初判归卷，产 `slot_assignment` v0；T115b 按 claim 数等量复平衡。
- Wave 1（历史）：008-2—008-11 十卷域组（2026-12-21 已收尾；任务书 `wave1/` 留档；未完成项全部结转 Wave 2）。
- Wave 2：008-1—008-10 十卷域组（`wave2/` 任务书；`卷域划分-wave2-10组.tsv` 分卷；20 线并行轮转已批准，10 子代理授权；开工前遗留已清，十组均 READY，本批不推进；各组写本组 `w2g` 输出库，`claimaudit --wave2 --group N` 就绪）；claim 与对账以 `claim_id` 异步连接。
- Wave 2.5：008-21 定稿子节标题重拟独立线（`wave2/008-21-定稿子节标题重拟任务书.md`，T331—T342）；与 008-1—008-10 并行，只读定稿树件、只写 `final-rev` 与独立进度台账；落账由合并者按 T312 单写。
- Wave 3：008-99（T801—T812）最终收尾，含 T812 单点合并与对账；008-0（T120）判据升 v1 对差异集增量复跑。
- 组间只经九表、`target_set`、判据版本与卷域划分表通信；卷为不可分单元；全局面仅合并者单写。
