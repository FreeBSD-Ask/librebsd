# 验收检查点：claim 库与释疑库证据基座重建＋大纲填充（008，v3.4 十组版＋008-21 定稿题面重拟线）

> **v3.4 现行口径（2026-12-29 ykla 全面批准）**：Wave 2 已由二十组压并为**十组 008-1—008-10**（编号连续；旧→新 crosswalk 见 `wave2/00-波2十组压缩合并-20261229.md`）；卷域唯一真值＝`05-卷册大纲/映射/卷域划分-wave2-10组.tsv`，组级真值＝`wave2/组级进度台账.tsv`（10 行）；旧二十组映射退役至 `05-卷册大纲/映射/reference/卷域划分-wave2-20组-退役-20261229.tsv`；文中凡 2026-12-29 以前书写的“008-1—008-20／二十组”均为历史沿革，以本条为准。

**规格**：`specs/008-claim-doubt-evidence-base/spec.md`
**任务**：`specs/008-claim-doubt-evidence-base/tasks.md`
**建议书**：`01-项目管理/01-编纂规划与报告归档/008-claim库与释疑库证据基座重建建议书-20261202.md`
**日期**：2026-12-02（2026-12-21 升版 v3.2／v1.7.1 20 线轮转注记；2026-12-29 升版 v3.4 十组并组）

语义：每项二值判定；`[x]` 表示经复核通过；未执行项一律 `[ ]`。

## 1. 立项与合并（Phase 0／0.5）

- [x] Check 001：建议书存在，含档 A 意图确证六字段（来源：FR-001；证据：建议书 §一）
- [x] Check 002：建议书含现状实测数字（claim 498 459／doubts 2 995／落位 5 722＝1.15%）（证据：建议书 §二）
- [x] Check 003：建议书含可填充性三判据与五态（证据：建议书 §三）
- [x] Check 004：建议书含更高目的五要素（含端到端填充）（证据：建议书 §四）
- [x] Check 005：建议书含分层处置三步（证据：建议书 §五）
- [x] Check 006：建议书含 A 卷域综合组 8 组分解与并行波次（证据：建议书 §七）
- [x] Check 007：`spec.md` 存在，FR-001—FR-034 有编号与验收（来源：FR-001—FR-034）
- [x] Check 008：`plan.md` 存在，含技术路线、文件地图、A 组契约、门禁、回退（来源：FR-014）
- [x] Check 009：`tasks.md` 存在，8 组任务有 FR 引用与依赖（来源：FR-014）
- [x] Check 010：`checklist.md` 存在，本件即证据（来源：FR-003）
- [x] Check 011：`specs/README.md` 有 008 行且与磁盘一致（来源：FR-001）
- [x] Check 012：第四十九件 `--selftest` 与 `--check` PASS（来源：NFR-004）
- [x] Check 013：四件套升版 v1.5（口径 v3.0），标注四项裁定、合并 Task 8.2／8.3 与吸收 162 剩余任务（来源：FR-027）
- [x] Check 014：162 号文加“剩余任务已并入 008”指针注，正文未改未删（来源：FR-027）
- [x] Check 015：v2.1（FR-029—034）与 v3.0 四项裁定均经 ykla 2026-12-02 批准，执行待启动明示（来源：FR-029—FR-034）

## 2. 008-0 基座与判据

- [ ] Check 101：`target_set` 覆盖全部 active 小节，`target_id` 唯一（来源：FR-001）
- [ ] Check 102：`target_set` 行数与 `doc-metrics`／`title-design`／`outline.txt` 三方一致（19 363），差异有解释（来源：FR-001）
- [ ] Check 103：每个目标有主题标签，覆盖 BSD 血统／Linux 锚定／比较三类（来源：FR-002）
- [ ] Check 104：`criteria_dict` v0 含 T／E／F 阈值与版本号（来源：FR-002）
- [ ] Check 105：九表 schema 冻结，主键／外键／索引齐备（来源：FR-011）
- [ ] Check 106：九表落点已登记 registry 与 schema_meta（来源：FR-009）
- [ ] Check 107：写库门禁基线 PASS 有证据（来源：FR-012）
- [ ] Check 108：`target_uid` 唯一且不可变；`title`／`path` 变更不改 uid；同版本 `target_set` 与 `target_identity` 行集一一对应（来源：FR-022）
- [ ] Check 109：`fill_link` 为 claim_id 唯一、target_uid 可多（≤12 块），含 filled 与审计戳（来源：FR-021）
- [ ] Check 110：导入 162 S0 状态机与 P0 前置，`closed`／`surplus` 台账对齐（来源：FR-025、FR-027）
- [ ] Check 111：卷域划分表冻结，Wave 2 十组覆盖 75 卷、互斥、卷不跨组、剩余工作量 LPT 均衡（2026-12-29 并组后十组剩余 666—985，极差 319）；旧 Wave 1 十组已收尾结转（来源：FR-014、FR-024）
- [ ] Check 112：全局初判归卷 100% 覆盖 49.8 万 claim（赋卷或入出范围候选），无静默跳过（来源：FR-024、NFR-001）
- [ ] Check 113：合并域公理化 PASS，`certificate.json` 与模型哈希一致，mismatch 0（来源：FR-028）
- [x] Check 114：Lean v3.0 已移植并 `lake build` 7 jobs success，工具链与文件哈希入证书（来源：FR-023、FR-028）
- [ ] Check 115：`doubt_claim_link` schema 与 `outline_path` 归一规则冻结（来源：FR-006）
- [ ] Check 116：两库 `schema_meta`／字段口径／证据等级／命名／`claim_type` 统一并登记，改 schema 有 ADR（来源：FR-009）
- [ ] Check 117：元数据路由与语义精化两段产出 v0a／v0b，49.8 万 100% 赋卷或入出范围候选（来源：FR-003、FR-024）
- [ ] Check 118：卷域划分按剩余工作量等量（Wave 2 十组 2026-12-29 并组后剩余 666—985）；`claim_count` 已回填 v0 归卷 92,897 条（13 卷）；UNDECIDED 405,562 条待 T301 归卷，claim 复平衡结构性推迟至 T301 后一次（不阻塞开工）；卷不跨组（来源：FR-014、FR-024）
- [ ] Check 120：Wave 0 基座 008-0／Wave 2 十卷域组 008-1—008-10／最终收尾 008-99 编号自洽无同号冲突；10 本任务书与 `卷域划分-wave2-10组.tsv` 一一对应（来源：FR-014）

## 3. 卷域综合组标准包（Wave 2 008-1—008-10；Wave 1 旧组留档）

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
- [ ] Check 316：`fill_link` claim 侧唯一、target 侧可多且 ≤12 块／小节，REJECTED／UNDECIDED 零入纲，同哈希至多一条（来源：FR-021）
- [ ] Check 317：组内全量自我复核四判据闭合并留痕（来源：FR-024）
- [ ] Check 318：批台账 changelog→长线任务总登记表；仅大纲面变更同步 92 §十一（来源：FR-013）
- [ ] Check 319：`doubt_claim_link` 双向可查、`outline_path` 非卷路径全部归一或单列（来源：FR-006）
- [ ] Check 320：本卷域与新判据冲突的挂靠／删并／改题同批纠正，走装配与九件门禁（来源：FR-010）
- [ ] Check 321：本卷域既有 `resolved`／`supported`／`rejected`／归档结论逐条重评，差异有裁定清单（来源：FR-018）
- [ ] Check 322：`non_doubt_markers`（1 302）与 `doubts_archive_20260924`（64）逐条核验并与四态交叉（来源：FR-005）
- [ ] Check 323：每 3 章完成即提交 ykla 验收请求，未验收不开下一批，记录在案（来源：162 §15.3.3）
- [ ] Check 324：本组输出库对账 0 差异（行数守恒、主键唯一、无孤儿、无重复哈希）（来源：FR-011、FR-014）
- [ ] Check 325：入纲块正文（素材叙述与引文，不含题注与文献）≥1 200 字，且 ≥2 段完整长引文；A 档按此严格验收，B／C 档按 FR-031 分层验收（T306 补证→仍不足走 `exceptions`→`unresolvable／closed`）（来源：FR-031）
- [ ] Check 326：全量评审：机判预核＋单评（`reviewer_b=single-review-<日期>`）＋每批 ≥10% 人工抽检；关键批双人复核 Kappa ≥0.80（来源：FR-017、NFR-011）
- [ ] Check 327：FR-031 分层验收生效：A／B／C 分诊、B／C 档 T306 补证与 `exceptions`→`unresolvable／closed` 逐节留痕（来源：FR-031、T318b）
- [ ] Check 328：单评口径生效：`reviewer_b=single-review-<日期>`，每批 ≥10% 抽检并留痕，关键批双人复核（来源：FR-017、NFR-011）
- [ ] Check 329：Wave 2 十组任务书／划分表／组库 `w2g` 命名一致；旧 `g2..g11` 库只读继承不复用（来源：FR-014）

## 4. 008-99 最终收尾（Wave 3）

- [ ] Check 401：交叉复验 Wave 1／Wave 2 各组（008-2—008-11 与 008-1—008-10）全量自我复核，FAIL 已退回补正（来源：FR-024）
- [ ] Check 402：总闸门——五态 100% 覆盖、可填充集 100% 可追溯、可追溯双向闭合（来源：FR-021）
- [ ] Check 403：硬删批次有备份槽与逐条台账（来源：FR-004、FR-015）
- [ ] Check 404：全库 `skeleton`＝0、改题与 alias 一致性终检通过；008-21 定稿题面重拟 10,008 题全覆盖（`TR-ACCEPTED`／`TR-LANDED` 或经批准豁免）、树内 H1＝台账题面 0 漂移（来源：FR-025、FR-026、FR-035）
- [ ] Check 405：证书重签绑定合并域新快照与模型哈希（来源：FR-028）
- [ ] Check 406：`checklist.md` 全过收口（来源：FR-013）
- [ ] Check 407：第四十九件 PASS；第五十件 `audit_rust_unsafe` PASS（来源：NFR-004、NFR-009）

## 5. 质量评价体系与工具链

- [ ] Check 501：`quality-rubric.md` 冻结六维权重、1／3／5 锚点、五态阈值（来源：FR-016）
- [ ] Check 502：每条 claim／doubt 有 `quality_score`，含评审 id（单评；关键批双评审）与 Q（来源：FR-017、FR-016）
- [ ] Check 503：每批抽检一致率 ≥0.80（关键批加权 Kappa ≥0.80），未达标有重评记录（来源：FR-017、NFR-011）
- [ ] Check 504：既有 `resolved` 2 415 条逐条重评，差异有裁定清单（来源：FR-018）
- [ ] Check 505：补全条目重评 F≥4、A≥4、P≥4 方可转合格（来源：FR-019）
- [ ] Check 506：`claimaudit` 为 Rust crate，`unsafe_code = "forbid"`，第五十件 PASS（来源：FR-020、NFR-009）
- [ ] Check 507：长期流水线无 Python 入口；临时 Python 均在 `script/` 且未入库（来源：FR-020）
- [ ] Check 508：质量报表含六维均分、Q 分布、五态计数、出范围率（来源：FR-016）
- [ ] Check 509：公理化计算结果与模型哈希一致，`verification_output.txt` 再生（来源：FR-028）
- [ ] Check 510：`target_uid` 不可变、`alias` 承接改号旧路径无悬空（来源：FR-022）
- [ ] Check 511：`fill_link` claim 侧唯一、target 侧 ≤12 块，无幽灵、无漏登、无重复哈希链接（来源：FR-021）
- [ ] Check 512：SQL 全部参数绑定，无拼接／format／f-string 组装（来源：NFR-005）
- [ ] Check 513：49.8 万分批可中断续跑演练通过，断点续跑结果与整跑一致（来源：NFR-006）
- [ ] Check 514：产物全部落既有目录，未新建根目录（来源：NFR-008）
- [ ] Check 515：给定判据版本、锚点与评审记录可复算 Q 与五态，第三方复算一致（来源：NFR-010）

## 6. 回退与留痕

- [ ] Check 601：首批完成一次回退演练（来源：FR-015）
- [ ] Check 602：每条删除与改写可追溯到批号／判据版本／批准人（来源：NFR-007）
- [ ] Check 603：完成一次合并失败回退演练（组库整库回退＋主库备份还原）（来源：FR-015、Q4）

## 7. 改题／严格填充／质量体系／全局（v1.4）

- [ ] Check 701：改题前 `title-design/V*.tsv` 的 `status` 仅置空，`title`／`thesis` 与 `approvals.tsv`／`approved/*.ok` 保留对照（来源：FR-030）
- [ ] Check 702：每子节有 5 个 `title_candidate`，五维 T/C/S/D/R 分与选中理由留痕（来源：FR-029）
- [ ] Check 703：选中标题 T≥4 且 S≥4，同分取 R 高者并入裁决（来源：FR-029）
- [ ] Check 704：V75 第 1 章样本先行供审记录在案，方转全量（来源：FR-029）
- [ ] Check 705：填充有图必嵌源图并带题注与来源（来源：FR-031）
- [ ] Check 706：每小节入纲块 ≥2 段完整长引文且正文 ≥1200 字（来源：FR-031）
- [ ] Check 707：参考文献按 GB/T 7714 全著录；体例符 GB/T 7713.2（来源：FR-031、FR-032）
- [ ] Check 708：`quality-eval-matrix.md` 覆盖 16 实体 × 标准矩阵（GB/T 7713.2／15834／15835／7714／148＋CY/T 154＋ISO 690／999／15489／25012／16363＋FAIR＋IEEE＋史学规范）（来源：FR-032）
- [ ] Check 709：P1 调用 `doubts_standalone`＋`references_fulltext` 逐题留痕并交叉复核（来源：FR-033）
- [ ] Check 710：`.gitignore` 无 tracked 二进制／垃圾，CI tracked-binary 扫描作业生效（来源：FR-034）

## 8. 008-21 定稿子节标题重拟（Wave 2.5 收尾独立线）

- [ ] Check 801：008-21 编号独立且无冲突（非 008-1—008-10 卷域组之一；008-0／008-99 号位不动）；并行契约与写者分区写入任务书：本线只读树件与组面，只写 `映射/title-design/final-rev/` 与 `wave2/008-21-*`；不改组库、不改十组进度行（来源：FR-035）
- [ ] Check 802：定稿集基线实测并落 `wave2/008-21-改题进度.tsv`（75 行；`filled` 9,946＋`closed` 62＝10,008 小节；`skeleton` 9,355 不纳）；逐卷量、H1 漂移（3,529／定稿面 1,138）入账（来源：FR-035）
- [ ] Check 803：以第一卷第 1—10 章 370 题为合格参照的画像文件存在（题长 8—29、均值 11.1、9 字 31%、含“的”69%、问句 3、冒号副题 12），并与 T1—T7／C1—C8／S1—S4 对照；C8d 冲突登记待裁（来源：FR-035）
- [ ] Check 804：替换题有 5 个候选（排除旧题、互不雷同、不重复同节他题），T／C／S／D／R 五维分、selected、选中理由与批号留痕；保留题以旧题为基准并记录不替换理由（`final-rev/V{NN}.tsv`）（来源：FR-029、FR-035）
- [ ] Check 805：替换题选中 T≥4 且 S≥4，同分取 R 高；五候选全低于门槛者不替换、保留旧题并披露（来源：FR-029）
- [ ] Check 806：每题的拟题依据为定稿正文全部入纲块、卷题、章题、节题、既有子节题（现行旧题＝`outline.txt`／`design/V{NN}.tsv`／树件文件名；`title-design/V*.tsv` 滞后时以现行题面为准并记差异）与必要库检／联网；`content_sha256` 入账；未据未填内容或旧树反推（来源：FR-035）
- [ ] Check 807：语义判据 S1—S4 逐题复核：所指为正文实际论证者、上下位一致、同节平行、异质不上题（来源：FR-035）
- [ ] Check 808：形态与分布自检：T1—T7（长度按 2026-12-13 口径，6—30 常／40 硬）；每节句式族 ≥3、题长极差 ≥6、“的”题不过半；卷级对照第一卷画像；C8d／C8e 按第三十九件口径披露并压降（来源：FR-035）
- [ ] Check 809：C1—C8 合规：弯引号、全角句读、官方专名半角斜杠、禁“谱系”、禁 AI 不可见字符；第三十九／四十一件该卷 0 新增 FAIL（来源：FR-035）
- [ ] Check 810：批记、呈审表与独立进度台账齐备：`final-rev/batches/ftitle-V{NN}-c{CC}-bNNN.md`、`呈审/ftitle-V{NN}-c{CC}-呈审-YYYYMMDD.md`、`008-21-改题进度.tsv`（状态 `TR-PENDING／TR-DRAFTING／TR-SUBMITTED／TR-ACCEPTED／TR-LANDED／TR-STALE／TR-BLOCKED`；不并入十组状态列）（来源：FR-035）
- [ ] Check 811：每 3 章（或卷末不足 3 章）合并提交一次 ykla 验收请求并记 `pending_acceptance`／`last_acceptance`；未获验收不落账、不开下一验收单元（来源：FR-035）
- [ ] Check 812：落账由合并者按 T312 单写：`title-design/V{NN}.tsv`（`title_version` 留史）、`design/`、`fragments/`、树内 H1（同批修正漂移）与文件名、`outline.txt`、`SUMMARY.md`、`index.html`（装配器）、`alias`、`title.ok` 重签、`approvals` 重批行、字体子集重建；装配＋九件＋三套浏览器回归＋第十件＋L19 双射＋卷级回归 6/6 PASS（来源：FR-026、FR-035）
- [ ] Check 813：并发一致性：拟题后正文 sha 变化者置 `TR-STALE` 重拟；落账前逐题复核 `content_sha256`；不写十组任何面（来源：FR-035）
- [ ] Check 814：收口：定稿 10,008 题全部 `TR-ACCEPTED` 或 `TR-LANDED`（或经 ykla 批准豁免留痕）；`skeleton` 转 `filled` 者按同规则追补；与 008-99 T804／Check 404 衔接（来源：FR-035）
