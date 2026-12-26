# 《给我自由——一部 BSD 的历史》编纂项目 - 文件结构与协作指南

本文件是项目根目录协作指南，只承载三件事：**项目布局**（一级目录与根目录保留件）、**协作入口**（长线任务、规则调用、内容扩展接口）、**每批必跑的操作纪律**（红线、门禁速查、Lint）。**规则正文一律在 `00-编纂规则与格式规范/01-规则/`**，本文件不复述判据细节，只给触发条件与指针；规则如有冲突，以该目录最新版本为准。

本文件（`AGENTS.md`）是项目根目录协作指南的**唯一标准与唯一载体**，不设别名副本；任何修改直接改本文件。

用户为 ykla，不接受主理人或其他称呼。

## 项目背景

本项目以 AI 撰写一部约 300~400 万字的科学技术史体裁学术专著《给我自由——一部 BSD 的历史》。

- **编纂基准**：新版编纂总纲 v1.0，见 `05-卷册大纲/目录/00-v3-方法论增强-新版编纂总纲.md`。
- **大纲基准**：commit `8010dce` 为结构基准（已插入第 1 章“UNIX 前史”并全书重编号）——该哈希为 2026-10-17 历史重写前的陈旧标识，现行历史已不含此提交；重写前全史备份＝`script/_bak/20261017/librebsd-mirror-pre-rewrite.git`。
- **现行大纲目录**：`05-卷册大纲/目录/index.html`（S-me 目录预览）——**装配产物**，一切修改走装配器（见“修改规范”第八件）；页首 `doc-metrics` 是全项目口径的**唯一机器可读权威**。
- **书评挂靠与外迁**：目录页“本章书目述评”以编号小节挂靠宿主章，卷级综述升格“卷末书目述评”章（每卷至多 1 个）；折叠体全文外迁 `08-核查报告与多轮复核/12-重构大纲书目述评/`，目录页禁载全文（见 28 号文与 `流程规则/00-索引.md`）。
- **范围**：**禁止编纂正文**；工作范围限于大纲、考据、数据库与目录页。

<!-- BEGIN 口径基准（脚本自动维护，勿手改数字，最后同步 2026-11-18） -->
- **现行大纲目录口径：75 卷 539 章 3 918 节 19 363 小节**（四级；小节数随 Task 8 卷批逐卷回写，2026-11-06 起 V01／V02／V03／V04／V11／V21／V31／V51／V61 等卷已落，逐卷清单见 92 号文 §十一；src 标注见 index.html doc-metrics；本行由 `dbtool sync-baseline --sync` 自动维护）。
<!-- END 口径基准（脚本自动维护） -->

卷章数只在标记块与 `05-卷册大纲/目录/index.html` 的 `doc-metrics` 维护，别处不应手写。

## 长线任务入口（跨会话续跑）

接手**任何长线任务**（跨多会话、会被中断的作业），**先读《长线任务总登记表》**：

[01-项目管理/01-编纂规划与报告归档/长线任务总登记表.md](01-项目管理/01-编纂规划与报告归档/长线任务总登记表.md)

它汇总全项目 **20 条长线**的**状态 / 权威源（唯一真值）/ 续跑入口 / 健康检查**。已收官线（`CLOSED`／收官／一次性完成）的登记层内容已拆分归档至 [长线任务归档总登记表/](01-项目管理/01-编纂规划与报告归档/长线任务归档总登记表/index.md)（按任务分目录；归档口径与操作规则见 `任务轮替与归档规则.md`），总登记表对应节仅存指针。§十五 变更记录**只保留近三日窗口**：更早条目已轮替至 [长线任务归档总登记表/07-登记表变更记录轮替/](01-项目管理/01-编纂规划与报告归档/长线任务归档总登记表/07-登记表变更记录轮替/index.md)，永久变更记录的唯一载体是 `01-项目管理/00-变更记录/changelog.duckdb`（轮替口径见 `任务轮替与归档规则.md` §三之一）。在推线的**已闭环批次逐批流水**（“`XX_bNNN 已全链闭环`”一类历史叙述）已按任务分别轮替至 08—11 四个分册（mail2d H1／H2／H3／H4），总登记表 §三 子线只留当前状态、下一站、真值源、续跑入口与跨批教训（轮替口径见 `任务轮替与归档规则.md` §三之二）。

- **校验**：`00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe longline-status --check`（exit 1 = 数值不一致或权威源缺失）。
- **刷新**：`… longline-status --write-block` 重写内嵌机读块（唯一写操作：写前零副本并打印 SHA-256／字节数、写后断言块外内容逐字节未变、内容不变则不写盘）。
- **总进度**：`… longline-status --progress`（**分档口径**，不提供单一数字：消息口径被 mail2d 主导、等权口径被已收官小线抬高；见登记表 §十六）。
- **原则**：登记表是**派生视图**，数字一律由各线权威源派生；与权威源冲突时**以权威源为准**。
- **纪律**：诊断写权限绝不可对真实登记表试 `'w'` 或截断写（2026-10-15 实测本表一度被清零），应在沙箱副本上做。

**本项目不应自动化（automation），不应创建定时/循环任务**（2026-09-16 ykla 裁定，活跃自动化 0 条）：不应调用 `automation_update`，亦不应假定“退出后会有别的会话或任务把自己拉起”；长任务由**人在场的会话按批连续推进**。（`mail2d` 语料中的“自动化占比”指**机器人邮件比例**，是方法论指标，与本禁令无关。）

## 文件结构

顶层共 **12 个编号目录**（00—13，编号缺口 **06** 与 **09**）＋ **6 个未编号保留目录**。全部采用“数字序号-中文名称”命名；编号缺口与序号调整的唯一规则见 `流程规则/04-大纲结构与编号.md`“序号调整例外”“编号缺口登记”小节。

### 一级文件夹（12 个编号目录）

| 编号 | 目录 | 职责与关键入口 |
| ---- | ---- | -------------- |
| 00 | `00-编纂规则与格式规范/` | 规则唯一真相源 `01-规则/`（`README.md` 为索引入口）＋`02-操作手册/`（模板 A/B/C、体例参照、`14-工程实践模板/`）＋`03-叙事参照/`＋`04-史学方法论/`（G1；不应把项目统摄史观与西方流派并列） |
| 01 | `01-项目管理/` | `00-变更记录/changelog.duckdb`（修改记录唯一载体，`index.md` 为使用说明）＋`01-编纂规划与报告归档/`（含长线任务总登记表、长线任务归档总登记表/与正文层规划报告类文档）＋`02-工程决策与技术债/`（ADR、技术债、复审台账、基线审计）＋`03-架构与技术文档/`（入库架构说明，派生视图，`ADR-0018`） |
| 02 | `02-sacred源材料/` | 编纂指导思想源材料＋`sacred_sources.duckdb`（29 章 191 子节原文）；核心文件 `shigang.md`／`lishidagang.md`／`dagang.md` 在此；子目录内容存于 `sacred_sources.duckdb` |
| 03 | `03-原始史料库/` | 一手史料：`original_sources.duckdb`（含 G4 硬件史料）＋`01-代码仓库史料/`（14 个 DuckDB：9 项目库＋4 专题库＋本体 `资料数据库.duckdb`，Schema v1.4）＋`02-man源与posix仓库/`（15 个仓库目录，7 个带 sparse-checkout 清单，**不可拆散**）＋`06-考据记录/`＋`10-技术器物史料/`（G4，7 个技术域文件）＋`11-邮件列表史料/`（4 大 BSD＋Linux kernel 全量存档）＋`12-multics史料/`＋`13-44doc文档史料/`（papers／psd／smm／usd／IPv6，240 文件）＋`14-播客史料/`（10 个独立库，待转写清单见该目录）＋`15-login杂志史料/`＋`16-TUHS-Wiki史料/`（DokuWiki 全量语料＋`tuhs_wiki.duckdb`，正文一律 Markdown）＋`17-DDJ期刊史料/`（DDJ/CUJ/SA/TPJ 四刊快照，原根目录 `dvd6/` 2026-12-21 迁入；`15-login` 原 `login-db/` 同批迁入其 `login-db/`）；**md/txt 语料入库面**（2026-10-29 复核）：`06-考据记录/` 与 `10-技术器物史料/` 入库，`15-login`／`16-TUHS` 第三方全文语料**不入库**（以 duckdb 为工作副本，`.gitignore` 就地注明豁免），其余子目录维持不入库 |
| 04 | `04-现代研究文献/` | 研究产出：`research_notes.duckdb`＋**`historical_claims.duckdb`（claim 唯一真值）**＋`05-参考文献全文数据库/`＋`06-存疑数据库/`（`doubts_standalone.duckdb`）＋`01-参考文献总目/`（30 个分类子文件）＋`02-卷级文献综述/`＋`03-文献下载/`（pdf／epub／ocr）＋`11-翻译与多语种史料/`（G12） |
| 05 | `05-卷册大纲/` | 新盘层大纲：`目录/`（目录页装配源＋165 件号文＋`tests/`／`server/`）＋`映射/`（`reference/` 18 件历史映射表＋目标注册表 `targets.tsv`（4 579 节点，2026-11-06 实测；active 76／544／3 954，另 5 个 retired 节）＋清点台账 `inventory.tsv`／`path-coupling.tsv`／`old-tree-normalization.tsv`）＋76 卷／544 章／3 954 节目录（`.gitkeep` 占位，第四级小节层待落）＋`SUMMARY.md`；迁移前旧 24 卷树全文在根级 `旧大纲-20261023/` |
| 07 | `07-事实核查记录/` | 单条核查原子记录＋`fact_checks.duckdb`；汇总报告归 `08-核查报告与多轮复核/` |
| 08 | `08-核查报告与多轮复核/` | 汇总报告／多轮复核／目录审计＋`review_reports.duckdb`；`重构2026/` 仅存历史归档（`review_logs/`、`目录裁决归档-20261022/`、`_prep_20260915/`、内层 `12-重构大纲书目述评/`、`script/`），活动目录页与号文已迁 `05-卷册大纲/目录/`＋`12-重构大纲书目述评/`（25 卷分卷＋`index.md`，无块卷不建文件）＋`06-全书综合核查/`＋`07-目录审计/`＋G5 历史争议图谱／G6 比较史／G8 同行评议／G11 可复现性（各目录仅存 `index.md`，内容在库）＋`13-deepseek-cankao消解归档/`；`07-目录审计/` 旧件冻结、**新批次不入库**（执行记录归 `05-卷册大纲/目录/` 顶层，2026-10-20 起） |
| 10 | `10-交叉索引/` | 八类索引（人名／主题／命令／术语／年代 G9／组织机构 G10／概念史 G2／人物传记 G3）已入 `cross_indexes.duckdb`（10 表）；顶层存 `S03-历史对象登记表.md` 与 `S03-historical_objects.json` |
| 11 | `11-元数据接口/` | `01-章节元数据/chapter_index.json`、`02-交叉引用/cross_reference_map.csv`、`09-文件夹数据库索引/`（`folder_db_registry.csv`＋`cross_db_references.csv`＋`dashboard.md`）＋`metadata_interfaces.duckdb`（含 `build_citation_records` 引文记录＝G7／`timeline_records`）＋`ndb构建脚本-20260922/` |
| 12 | `12-数据库备份/` | 备份与归档层（补编号缺口 12）；Rust `dbtool backup`（SCOPE 30 库＝16 功能/史料库＋12 代码仓库库＋2 邮件 core 库〔`freebsd_mail_core`／`netbsd_mail_core`〕，2026-12-12 增补；`--all` 实轮 29 库，historical_claims 由 hc 专项独担；`linux_mail_core` 43 GB／压缩 17 GB 为派生库，不纳常规 SCOPE，按手动专项备份）＋`dbtool backup-outline`（`05-卷册大纲/` tar.gz），均经三计划任务以 `rust/target/release/dbtool.exe` 入口每 5 小时运行（S4U，session 0，无控制台窗口）；运行日志 `backup_log.jsonl`，健康诊断 `dbtool backup-audit`；**删除本目录任何内容应用户明示** |
| 13 | `13-软件工程/` | 工程实践方法论基线（原 `13-engineering-doctrine/`，2026-10-29 改名；`ADR-0001` 采纳）：`00-philosophy.md`—`10-standards-first.md` 十一篇（含项目侧增补 08 意图确证、09 反思与理论化、10 标准先行，2026-10-29／2026-11-14）＋`templates/` 九件模板＋`NOTICE.md` 回流记录。**正文不直接改**，可普适条款按 `NOTICE.md` 版本化回流（见 `工程实践规则.md`）；本项目无 PR 平台，模板以批次提交核对清单落地 |

**编号缺口 06、09**：06 为正文层停用后的空号，09 为保留空号；两号不应复用。

**二级结构要点**（仅列在用者）：

- **00-编纂规则与格式规范**：`02-操作手册/` 含 00-总览、03-史观原则、04-体例参照、05-每章写作模板、06-核心史料指引、07-写作风格指引、08-ai逐章生成操作流程、09-特别注意事项、10—12 附录、13-术语表编排原则、模板 A/B/C（正文编纂停用，8.4 节新增文献检测流程有效）。
- **02-sacred源材料**：`shigang.md` 是 `sacred_sources.duckdb`（29 章 191 子节 25 条总纲）的系统分析。
- **03-原始史料库**：`06-考据记录/` 按 `YYYYMMDD_<主题>.md` 命名；该目录自 2026-10-29 起入库，新考据记录随建随提交（此前 0 跟踪，属跟踪范围复核补登记）。
- **04-现代研究文献**：`13-临时放置文献处理20260806/` 为临时收件区；12 个研究主题的内容存于 `research_notes.duckdb`。
- **08-核查报告与多轮复核**：`06-全书综合核查/`（75 份时间戳报告）、`07-目录审计/`（按批次命名）。
- **10-交叉索引**：八类索引已入 `cross_indexes.duckdb`；`S03-历史对象登记表.md`／`S03-historical_objects.json` 为顶层载体。
- **11-元数据接口**：`01-`／`02-`／`09-` 存关键索引文件；引文与时间线记录在 `metadata_interfaces.duckdb`。

### 数据库五条通则

1. **DuckDB 为唯一工作副本**（可写）；SQLite 原库以 `ARCHIVE_FINAL_*.db.gz` 永久归档于 `12-数据库备份/` 各库子目录（prune 豁免）。细则见 `流程规则/07-数据库与数据层.md`“DuckDB 分析层与主存储层规则”。**运行时版本锁定 `duckdb==2.0.1`**（2026-11-30 由 2.0.0 升级，`ADR-0025`；唯一声明源 `01-规则/脚本与命令/duckdb-version-baseline.txt`，变更应先走 ADR；三脚本启动校验不一致即退出码 2）；Python 2.0.1 装于 user site（普通模式生效），DuckDB CLI 2.0.1 为正式 SQL 执行面，全局 site 仍 2.0.0 的 `-I` 为过渡遗留（详见 ADR-0025）；**33 个库已为 v2.0.0 存储格式（编号 69），`changelog.duckdb` 已于 T11 迁至 `v2.0.0+`；303 个 v1 库登记豁免**——1.5.5 已读不了已迁库，库回退只能靠 `12-数据库备份/` 既有归档重灌（`ADR-0017`，台账 `duckdb-2.0-migration-ledger.md`）。**存储版本只能用 `SELECT tags FROM duckdb_databases()` 读**（`storage_version` 键），禁读文件头偏移 12（2.0.0 起该字段固定为弃用哨兵 999）；巡检入口＝`dbtool db-report` 的 `StorVer` 列与“存储版本分布”、`dbtool audit guard` 头部的 `存储版本=`。
2. **claim 库唯一真值**：`04-现代研究文献/historical_claims.duckdb`（34 表；行数随批次增长，以库为准）。大纲 ROW_MINE 块头与目录溯源注中的 `historical_claims.duckdb` 均为**逻辑名**，物理路径唯一；同名空壳已清除，防再生见 `流程规则/07-数据库与数据层.md`“功能数据库唯一真值路径与空壳防治”。
3. **数据库备份保留规则（系统化，2026-10-14 起）**：三计划任务（`librebsd-dball-backup-5h`／`librebsd-hc-backup-5h`／`librebsd-outline-backup-5h`，均以 S4U 身份在 session 0 执行、无控制台窗口、执行时限 2 小时；频次每 5 小时，2026-10-15 ykla 令；2026-12-15 由交互式令牌改 S4U 并更名去 30min），常规备份**不再是人工义务**；备份健康由 `dbtool backup-audit` 诊断（按库判最新归档失败／陈旧／缺失，有问题 exit 1）；重大施工前应向 `12-数据库备份/<db>/` 追加一份**专项正式备份**（`<YYYYMMDD_HHMMSS>.db.gz` 或 `before_<批次>_<日期>.db.gz`，同目录落 `.json` 清单），**不应**在工作区或备份目录使用 `prebak*` 等旁路副本（2026-10-23 用户令）；功能/史料库用**24 小时密槽（30 分钟粒度）＋1/2/3/4/7/15 日槽**，代码仓库 12 库用**轻槽**（无密槽，≤7 份）；播客 10 库／邮件列表库／新闻组库明确不备份，`references_fulltext` 保留；日志 `12-数据库备份/backup_log.jsonl` 与桌面《数据库备份.txt》（滚动 15 日）。**归档体是 `EXPORT DATABASE (FORMAT PARQUET)` → tar → gzip 的逻辑导出**（34 parquet ＋ `schema.sql` ＋ `load.sql`）——**恢复应跑档内 `load.sql`，不是单文件拷贝**；完整性由 `verify_archive()` 三段校验，判据不应使用“档内前 6 字节 == DUCK 魔数”。
4. **写库门禁**：任何批量写库（受控修库／register／批量导入）前必跑 `dbtool audit guard --db <库名>`（PASS 才写、FAIL 即停；基线刷新用 `dbtool audit guard-write`，全库用 `guard-all`，SCOPE 外文件用 `guard-path`）；register 另应 `dbtool lock acquire` 水位锁，写后 `dbtool lock release`，写前写后各落 `rotate_guard_state.py` 一槽。详见 `流程规则/07-数据库与数据层.md`“写库门禁与全库健康哨兵”。
5. **文件夹级数据库**：`*.duckdb` 不入库；新表应两处登记＋`schema_meta`；`files` 行随源文件级联刷新；转库、源文件清理与交叉引用同步见 `流程规则/07-数据库与数据层.md`“其他文件夹转数据库规则”。

### 根目录未编号保留目录

| 目录／文件 | 性质 | 入库 |
| ---------- | ---- | ---- |
| `旧大纲-20261023/` | 迁移前旧 `05-卷册大纲/` 全文（37 486 件 `.md`：37 484 子节＋2 件卷根，原 24 卷磁盘树）；按“最终只保留未迁移件”逐批消化，迁出即删 | 入库（迁移前取证入口：标签 `outline-pre-landing-20261023`） |
| `script/` | **仅临时脚本与中间产物**（可随时清理）；固定脚本一律置 `01-规则/脚本与命令/`（全库唯一 `.py` 入库豁免） | 一律不入库，不应 `git add`（含 `-f`），除非 ykla 显式声明 |
| `_tmp/` | 临时工作区（千余项） | 不入库 |
| `review_logs/` | 评审日志与运行中间件目录；执行记录归 `05-卷册大纲/目录/` 顶层，2026-10-20 起新件不入库 | 冻结（18 件正式报告在库，83 件中间产物已清除跟踪） |
| `.trae/specs/` | Spec 配置（223 个 spec 子目录，含 `spec.md`／`tasks.md`／`checklist.md`） | 不入库（2026-10-17 ykla 裁决，目录保留作工作区） |
| `specs/` | Spec Kit feature 产出（`NNN-<slug>/`） | 入库（2026-11-27 ykla 令：specs 不排除，进行跟踪） |
| `.zcode/` | ZCode 工作区路径 | 忽略 |
| `bsd-family-tree.txt`、`bsd-family-tree-zh.txt` | 第三方维护的 BSD 家族树纯文本参照件（逐年更新）；被 `01-项目管理/03-架构与技术文档/07-附录-谱系与术语.md` 与 115 号文引用 | **已不在库（2026-11-19 实测订正）**：`bcfe37828`（初始）引入、`e75542ae6` 删除，磁盘与 Git 索引均无此件；引用处以“文件缺失”处理，恢复须重新抓取并另批补登记 |
| `.autocorrectrc`、`.gitattributes`、`.gitignore`、`.zcodeignore`、`LICENSE`、`SECURITY.md` | 根配置（`SECURITY.md` 为安全策略与漏洞报告渠道） | 入库 |
| `CONTRIBUTING.md`、`CODE_OF_CONDUCT.md`、`.github/ISSUE_TEMPLATE/`、`.github/PULL_REQUEST_TEMPLATE.md` | 开源协作面（GitHub 社区健康档案）：参与指引、行为准则、三类 Issue 表单、PR 核对清单；2026-12-15 ykla 批准补齐（health 50%→100%） | 入库 |

`.trae/specs/`、`specs/`、`.zcode/` 已获“根目录禁止生成新路径规则”豁免（2026-09-30 ykla 批准，见 `流程规则/00-索引.md`）；**2026-10-17 ykla 裁决：`.trae/` 不入库**；**2026-11-27 ykla 令：`specs/` 不排除、入库跟踪**（`.trae/specs/` 仍为工作区，根 `.gitignore` 已放行 `specs/`）。

## 规则调用

**唯一入口**：`00-编纂规则与格式规范/01-规则/README.md`——规则体系总览、文件索引与调用时机。`01-规则/` 是**全部规则（含命名规范）的唯一来源真相**；本文件仅保留项目级布局与操作纪律，不复制规则正文。

**全任务前置（2026-10-29 立）**：任何任务开工前先写意图确证（含内容编纂、考据、数据库、大纲、归档、一次性小任务与长线续跑）：先明确任务方向与目标，手段是次要的；档 A（六字段）／档 B（三要素）与三问 STOP 见 `00-编纂规则与格式规范/01-规则/流程规则/01-复核与验证.md`“意图确证（知难行易；全任务适用；2026-10-29 立）”节。三问答不出不应开工，已收口任务不追溯。

| 触及面 | 规则文件 |
| ------ | -------- |
| 史料考据、来源可信度、许可证与判例、存疑处理 | `考据规则.md` |
| 文字标点、术语与翻译、加粗与代码、手册页引用、结构化大纲 | `写作规则.md` |
| 工作流程、修改前后复核、脚本安全、文件编码、数据库与备份、目录页门禁、G0—G5 阶段与裁剪 | `流程规则/00-索引.md` |
| 工程类批次的需求基线、ADR、技术债、04／05／06 专项、复审、G6 反思与理论化与既有规则治理 | `工程实践规则.md` |
| 角色卡与技能模板（title-designer／block-triage／gate-reviewer／volume-merger；四技能）及其使用映射 | `13-软件工程/templates/qoder-plugin/README.md`（E11 接线） |
| 任何任务开工前的目标与方向判定（含内容编纂、考据、数据库、大纲、归档与一次性小任务） | `流程规则/01-复核与验证.md`“意图确证（知难行易；全任务适用；2026-10-29 立）”＋`工程实践规则.md` §0.6（工程类批次落地细目） |
| 工程类批次开工前的标准化文献启发式阅读（ISO／IEEE／国标／官方文档／规范／建议；知难行易第二体现） | `13-软件工程/10-standards-first.md`＋`工程实践规则.md` §0.8 |
| 高风险任务、长线收口、结构加级后的反思、普适性判定与全局回流 | `13-软件工程/09-reflection-generalization.md`＋`工程实践规则.md` §0.7 |
| 不可逆里程碑的 tag 命名、annotated 说明、台账与禁移动/force | `13-软件工程/09-reflection-generalization.md` §2.10＋`工程实践规则.md` §11 |
| 临时文件、垃圾文件、旁路副本、缓存与错名目录的清理 | `工程实践规则.md` §12＋`脚本与命令/cleanup_temp.py`＋`脚本与命令/root-manifest.tsv`＋`脚本与命令/script-quota.txt`＋`dbtool audit-temp-residue`（第四十件） |
| Rust 与 C/C++ 工具链选型、LLVM 原生、不引入 GNU 工具与淘汰 MSVC | `工程实践规则.md` §17＋`脚本与命令/rust/engineering-standards.txt` |
| 合规认证、Linux 文化挪用、仅 FreeBSD 内容跨 BSD/UNIX/macOS 扩展 | `主题规则.md` |
| 项目统摄史观的引用、释读、映射 | `释读规则.md` |
| 操作系统功能对比与结果回写代码仓库数据库 | `功能对比与数据库回写规则.md` |
| 历史镜像站挖掘与扫描件 OCR 流水线 | `镜像站挖掘与OCR流水线规则.md` |
| ROW_MINE 块体格式（块头、自述抬头、证据等级真值来源） | `ROW_MINE块体格式规则.md` |
| 非邮件来源补证块（DOC_MINE 块形、抬头表、补证链 S0—S5、先库后网去重、与 ROW_MINE 分治） | `DOC_MINE补证块格式规则.md` |
| 小节建制、题名、四源合成、空骨架、升格、卷级批准与全量标题 | `小节建制与题名规则.md` |
| 任务轮替与归档（长线／其他任务六态、批次史与版本史轮替、工程批次规格留存、归档目录维护） | `任务轮替与归档规则.md` |
| 书籍下载与 OCR 操作细节 | `04-现代研究文献/03-文献下载/README.md` |

- **脚本与命令**：规则引用的脚本、SQL 与程序命令集中于 `01-规则/脚本与命令/`，索引见其 `README.md`。**固定脚本须由规则文件引用**——未被任何规则或索引文档引用者，由第十六件门禁 R4 判出。
- **历史哲学比较研究**：查斯坦福哲学百科、IEP、Routledge Encyclopedia of Philosophy。
- **与 memory 文件的关系**：用户偏好与项目历史决策存于 memory（`MEMORY.md` 及会话记忆），本文件与 `01-规则/` 是其项目侧固化沉淀；memory 可存项目特定约束，但**不复制规则正文**，冲突时以 `01-规则/` 最新版本为准。

### 编纂指导思想（全部写作与复核的方法论底色）

**双核心，应同时参考，不可偏废**：① `02-sacred源材料/shigang.md`（第三部分 §2—§33 共 32 个哲学域，回答“为什么这样写”）；② `02-sacred源材料/lishidagang.md`（仿 QAA SBS 格式，回答“怎样写才算合格”——写作时逐条对照其第四部分“基准标准：最低阈值与超越基线”，复核时按其第五部分“质量控制体系”）。二者哲学基础为 `sacred_sources.duckdb` 中 29 章 191 子节原文。

**七条方法论规范**（shigang.md §32“结论：BSD 史编纂方法论”32.1 节）：自反性声明（每卷开头声明所书皆为形式主义化的重构，不声称呈现“真实的 BSD 历史”）｜拒绝进步叙事｜循环结构呈现｜偶然性优先｜多方平等｜经验优先（当事人一手史料优先）｜动手者叙事。

**核心概念（不限于）**：形式主义、非存在、自反性、辩证构造、循环而非进步、偶然性优先、和解优于斗争、动手者创造历史、经验优先、多方平等。

**名称禁用**：正文与一切读者可见交付物中**不应出现**“一刻哲学”“构造哲学”等称呼——指导思想是隐含底色而非显式标签；规则文件、脚本、数据库元数据等非正文场景可用别名索引（见 `释读规则.md`“名称禁止使用规则”）。

**12 缺口增强**：G1 史学方法论 → `00-…/04-史学方法论/`（`index.md`＋7 个子文件）｜G2 概念史与思想谱系 → `10-交叉索引/07-…/`｜G3 群体传记学与学术谱系 → `10-交叉索引/08-…/`｜G4 硬件与物质文化史料 → `03-原始史料库/`（`original_sources.duckdb`）＋`10-技术器物史料/`｜G5 历史争议图谱 → `08-…/08-历史争议图谱/`｜G6 比较史框架 → `08-…/09-比较史研究/`｜G7 引文网络分析 → `11-元数据接口/metadata_interfaces.duckdb`（`build_citation_records`）｜G8 同行评议 → `08-…/10-同行评议/`｜G9 年代学与历史分期 → `10-交叉索引/05-年代索引/`｜G10 机构史分析 → `10-交叉索引/06-组织机构索引/`｜G11 可复现性实验 → `08-…/11-可复现性实验/`｜G12 翻译与多语种史料 → `04-现代研究文献/11-…/`。所有缺口文件应含自反性声明，史观映射至少覆盖 5 条相关总纲；**所有史学判断应遵循 0 信任原则与三次复查流程**。

## 内容扩展接口

新增内容应四要素齐备：**路径、命名、必含字段、登记处**。登记处一律是 `规则/README.md` 或 `脚本与命令/README.md`——**本文件不再承担逐条规则登记**（去重规则见 `流程规则/11-治理与体例裁定.md`“AGENTS.md 与规则目录去重规则”）。

| 类别 | 路径与命名 | 必含内容 | 登记／同步 |
| ---- | ---------- | -------- | ---------- |
| 新增章节 | `05-卷册大纲/第N卷/第XX章-slug/`；slug ≤40 字符，语言不限；章题禁 ABCD／上下等编号 | 子节深化五字段：**要点**（2—4 句核心史实）、**史料**、**史观**（总纲映射）、**辨析**、**文献** | 先登记 `第N卷/00-总览.md` 卷头，再建章文件夹与 `index.md`，最后 `sync_gitbook_summary.py --write`；插入章节应递归改后序章号，不计成本 |
| 研究 | `04-现代研究文献/<主题中文slug>/` | `index.md` 入口＋按子主题拆分的子文件，每件含背景、史料、考据过程、结论四段 | 在 `04-现代研究文献/index.md`（如有）追加条目 |
| 规则 | `00-编纂规则与格式规范/01-规则/<类别>规则.md` | 按条目编号组织，每条含规则名、说明、示例、例外；**最高规则**：不计成本、不计代价，应确保学术性、遵守学术规范 | 先登记 `01-规则/README.md`，再建文件；**不再要求**在 `AGENTS.md`“修改规范”追加概览条目 |
| 考据 | `03-原始史料库/06-考据记录/YYYYMMDD_<主题>.md` | 三字段：**查证来源**、**交叉验证方法**、**存疑判定依据**（无法确证者标〔存疑〕） | 多日考据按日建独立文件，最后汇总至主题文件 |
| 事实核查 | `07-事实核查记录/`（原子记录）／`08-核查报告与多轮复核/`（汇总） | 模板 B（`02-操作手册/模板B-单条事实核查记录.md`）：id、claim、evidence_strength、page、controversy、verifier、verified_date、status；YAML Frontmatter ＋ Markdown 正文；**evidence_strength 应按 0 信任原则评级** | 按子目录归类（02-代码复核／03-时间节点复核／04-核查清单） |
| 参考文献 | `04-现代研究文献/01-参考文献总目/index.md`；卷级综述另置 `02-卷级文献综述/` | GB/T 7714-2015：作者、题名、出版地、出版者、出版年、页码、ISBN/DOI | 追加著录后同步更新总目 `index.md`；若为大纲级综述来源，再登卷级综述子文件 |
| 文献本体下载 | `04-现代研究文献/03-文献下载/01-pdf/`、`02-epub/`、`03-ocr/` | `YYYYMMDD_作者_书名.pdf`；OCR 输出同名 Markdown | 下载后在总目 `index.md` 追加完整著录（详见 `03-文献下载/README.md`） |
| 脚本 | 临时 → `script/`；固定 → `01-规则/脚本与命令/` | Python，文件头 docstring 说明用途，见名知义 | 固定脚本应被规则文件引用并登记 `脚本与命令/README.md`（见 `流程规则/02-脚本与执行安全.md`“规则引用脚本与命令独立存储规则”） |
| Spec 配置 | `.trae/specs/<主题>-<YYYY-MM-DD>/` | `spec.md`（Why／What Changes／Impact＋SSOT Schema）、`tasks.md`、`checklist.md` | 在 `.trae/specs/` 下新建三文件（**不入库**，2026-10-17 裁决，仍为工作区）；`specs/<NNN-slug>/` 的 spec 包**入库**（2026-11-27 ykla 令） |

## 修改规范

分三层：**绝对红线**（任何批次不应触碰）→ **每批必跑门禁**（按触发面查表）→ **规则索引**（完整清单在 `规则/README.md`，此处不重复）。**判据正文一律见 `流程规则/00-索引.md` 对应小节**，本表只给触发条件与脚本；件次索引与流程规则同名，可互查。

### 一、绝对红线

1. **不撰写正文**（2026-10-14 ykla 令）：全量证据复核止于阶段稿，正文批未经明示批准不应启动。
2. **不手改装配产物**：`05-卷册大纲/目录/index.html` 是装配产物，一切修改走 `dbtool assemble-index`；内容只改 `data/outline.txt`，非正文文案只改 `data/ui-strings.json`；不应在源中写 HTML 标记，不应硬编码口径数字（应用占位符）。
3. **0 信任与联网复核**：事实改写应联网复核；聚合站不应作一手；“未获一手确证”≠“不存在”。
4. **引号**：一律用弯引号 “”‘’；**禁直角引号（U+300C／U+300D／U+300E／U+300F）**。**引用与代码块逐字保真**，禁“顺手美化”。**文档类文件（.md/.txt，非内容层）的直角引号由 pre-commit hook（`git_commit_gate.py`）自动转弯引号**（仅围栏代码块与行内代码段之外的文本；内容层与逐字保真档案不在改正面，应人工改）。不可见字符清理为全口径、与引号改正面不同（见红线 5）。
5. **禁 AI 不可见字符**（不可见字符由 pre-commit hook **F2 全口径自动清理**——Cf 删除＋Zs 归一半角空格；U+FFFD 只披露；commit-msg **B4 兜底阻断**，批准标记 `APPROVED-BY-OWNER:` 放行）。**清理口径（2026-10-17 ykla 裁定，详见 `流程规则/03-文件、编码与路径.md`“AI 不可见字符清理规则”）**：①零宽／格式控制符（Unicode Cf 全体，含 U+200B—U+200F、U+2060—U+206F、U+FEFF、U+00AD 等）一律删除；②空格类（U+3000、U+00A0、U+202F 等 Zs 除 U+0020）一律改 1 个半角空格并合并空白串，行首／行尾整段删除；③U+FFFD 系编码损坏标记，默认只报告；经 ykla 明示可清理（2026-10-21 令），应先落台账（文件／位置／前后文），可确证缺字者恢复原字母，无从确证者删除、不臆造字符；④引文内的原文残留字符经 2026-10-17 ykla 明示一并清除（逐字保真红线的明示豁免）；⑤换行形态逐行保留，写盘 UTF-8 无 BOM。工具：`dbtool scan-invisible`（复扫判据）＋`脚本与命令/fix_md_invisible.py`（执行器，默认 dry-run）；分层总览见 `流程规则/03-文件、编码与路径.md`“统一门禁分层总览”。
6. **含反引号或 `$` 的文本禁用 `python -c` 双引号内联**（bash 命令替换会掏空内容）；一律写临时脚本（`script/`，UTF-8 无 BOM＋LF）再跑。
7. **时区与时钟**：取本地时间用系统 `date`／`Get-Date`，勿加 TZ 覆盖；**会话注入的 current_time ≠ 机器时钟**，“是否到点／超时”以实测双源互证。
8. **根目录不应新建文件、脚本或目录**，未经显式批准；允许条目以 `脚本与命令/root-manifest.tsv` 为唯一机读清单（2026-12-21 立 010 批，B2 与第四十件校验）。
9. **删除 `12-数据库备份/` 任何内容应用户明示**。
10. **抓取不受 robots.txt 或类似限制约束**（项目既定口径）。
11. **Git 暂存门槛**：除非显式批准，不应 `git add` 被 `.gitignore` 排除的条目（含 `-f`／`--force`）与单个 **>5 MB**（5 242 880 字节）的文件；暂存前用 `git status --ignored`、`git diff --cached --numstat` 自查，误加用 `git rm --cached` 撤回。**已由双阶段 hook（`git_commit_gate.py`，2026-10-17 ykla 批准安装并扩展）自动执行**：pre-commit 自动改正（直角引号弯化／零宽删除／CRLF→LF，仅文档类文件）；commit-msg 阻断（G1 忽略条目／G2 大文件／B2 根目录新条目／B3 备份删除／B4 全角空格／**B5 旁路备份副本**（无放行标记，与红线 12 同口径；状态 D 不拦以免堵死整改删除）／**H3 暂存 .md 含直角引号六码位**——与第二十四件同口径的提交期兜底，F1 不触及的代码上下文与内容层面在此阻断／**H1 提交说明质量**——首行非空、≥8 字符、非占位、无 BOM，无放行标记），批准标记 `APPROVED-IGNORED:`／`APPROVED-BIGFILE:`／`APPROVED-BY-OWNER:` 放行，`--no-verify` 绕过应留痕。详见 `流程规则/08-Git 与提交.md`“Git 暂存规则”。
12. **不应旁路备份副本**（2026-10-23 用户令）：任何目录（**含 `script/`**）不应创建 `.bak`／`.bak-`／`.bak_`／`.pre`／`.prebak*`／`-bak`／`.orig`／`.rej`／`~` 等备份副本或 `script/_bak/`、`prebak-*` 备份目录；留痕与回滚唯一靠 Git（提交、标签、`git show`），数据库快照唯一靠 `12-数据库备份/` 三计划任务＋专项正式槽。违规件按“识别→逐件记录路径/字节/sha256→删除→复扫为零”处置，第四步由第三十六件 `dbtool audit-sidecar-backup` 常态执行（`--dump` 落逐件台账）。**执行器与输出目录命名不应含被清扫模式**（实测清扫器自删致台账丢失）。详见 `流程规则/03-文件、编码与路径.md`“临时文件规则”与“旁路备份残留扫描门禁”。
13. **LLVM 原生工具链铁律**（2026-12-26 ykla 令）：Rust 与 C/C++ 构建链一律 LLVM 原生（Windows 宿主 `x86_64-pc-windows-gnullvm`，链接与 C 编译走 LLVM clang／lld／rust-lld／llvm-*）；不引入 GNU 工具（gcc／binutils／MSYS2／MinGW-GCC），全面淘汰 MSVC（cl.exe／link.exe／Windows SDK／VS Build Tools 与 MSVC Rust 工具链）；判据正文见 `工程实践规则.md` §17，版本单点见 `脚本与命令/rust/engineering-standards.txt`。

### 二、每批必跑门禁

**门禁链（改装配源后，缺一不可）**：装配 → 目录页九件门禁 → 三套浏览器回归（`visual_regression.mjs`／`full_matrix_regression.mjs`／`fullsize_regression.mjs`）；触及文档格式闸面文件加跑第十件。**不应以“改动很小”为由豁免或只跑子集**。

| 触发面 | 门禁与脚本 | 判据正文 | 件次 |
| ------ | ---------- | -------- | ---- |
| 改任一装配源／模板／行为层 | `dbtool assemble-index --check` → 九件 → 三套浏览器回归 | `流程规则/05-目录页与重构2026.md`“重构大纲目录四层解耦与装配规则”“目录页与文档门禁判据索引” | 第八件 |
| 装配产物结构（增删卷章、改口径、改述评挂靠、重编号） | `dbtool audit-index-structure` | `流程规则/06-门禁体系.md`“目录页与文档门禁判据索引” | 第七件 |
| 内容源 `outline.txt` 章结构或改号 | `dbtool audit-renumber-guard`（原 `audit_renumber_guard.py` 已退役）、`dbtool audit-silent-loss-guard` | `流程规则/05-目录页与重构2026.md`“改号同源守卫”“重构静默丢失守卫” | 第十七／二十件 |
| 注文、分工注、`catalog.json` 的 refs | `dbtool audit-note-xref`、`dbtool xref-audit` | `流程规则/06-门禁体系.md`“目录页与文档门禁判据索引” | 第十四／五件 |
| 向 `05-卷册大纲/` 写回证据等级标注块 | `dbtool evidence-labels`（原 `audit_evidence_level_labels.py` 已退役） | `流程规则/06-门禁体系.md`“目录页与文档门禁判据索引” | 第六件 |
| 改动 `05-卷册大纲/` 的 BEGIN/END 标记（常备） | `dbtool audit-anchor-pair-order` | `TD-022-成对锚处置判据书.md` §四 D4、§十 | 第三十四件 |
| 改动 `05-卷册大纲/` 内容或入纲写入后（常备） | `dbtool audit-outline-dup` | `流程规则/06-门禁体系.md`“大纲重复锚与重复块门禁” | 第三十五件 |
| 写／改 `DOC_MINE` 补证块、补证台账或例外台账状态后 | `dbtool audit-supplement-chain`（`--selftest` → `--check`） | `DOC_MINE补证块格式规则.md` §八（D1—D6） | 第四十三件 |
| 改规则、模板、号文或新增读者可见文档后 | `dbtool audit-proofread-forms`（`--selftest` → 默认） | `流程规则/06-门禁体系.md`“目录页与文档门禁判据索引”；`流程规则/01-复核与验证.md`“校对规程” | 第四十四件 |
| 改规则语料（`AGENTS.md`／`01-规则/**`／`02-操作手册/**`）后 | `dbtool audit-rule-modality --selftest` → `--diff`（默认 HEAD） | `流程规则/11-治理与体例裁定.md` §二、§四 | 第四十五件 |
| 打／移动／删除任一 tag，或改标签台账后 | `dbtool audit-tag-ledger`（`--selftest` → `--dump` → `--check`） | `工程实践规则.md` §11；`13-软件工程/09-reflection-generalization.md` §2.10 | 第四十六件 |
| `specs/006-toolchain-db-standardization/` 包或标准化任务书改动后 | `dbtool audit-task-spec-binding`（`--selftest` → 默认 `--check`） | `specs/006-toolchain-db-standardization/binding.md` §5；任务书 §16 | 第四十七件 |
| 工具总表重生成后、新增／删除固定脚本后（`audit_*.py` 必登记；每批常备） | `build_tool_registry.py`（先 `--check`）→ `dbtool audit-tool-registry --selftest` → `--check` | `specs/006-toolchain-db-standardization/subspecs/S09-global-tool-registry/spec.md` §4 | 第四十八件 |
| 新增／修改建议书或 `specs/` 包后 | `dbtool audit-spec-pairing`（`--selftest` → `--check`） | `工程实践规则.md` §13；`specs/007-project-structure-standardization/spec.md` FR-007 | 第四十九件 |
| 新增／修改 Rust 源码、Rust 工具链或 CodeQL Rust 后 | `dbtool audit-rust-unsafe`（`--selftest` → `--check`） | `工程实践规则.md` §15；`数据库重构任务书-20261129.md` §14.5 | 第五十件 |
| 改动 `05-卷册大纲/` 内容落地、映射台账、`targets.tsv`／`layout.tsv` 再生（常备） | `dbtool audit-outline-landing` | `流程规则/06-门禁体系.md`“大纲落地一致性门禁（L1–L19）” | 第三十七件 |
| 目录页 DATA 段（persons／refs／revs） | `dbtool audit-data-integrity`、`dbtool embed --check` | `流程规则/05-目录页与重构2026.md`“DATA 数据完整性门禁” | DATA 门禁 |
| 页面资产（字体子集／品牌件／自包含性） | `dbtool audit-page-assets` | `流程规则/05-目录页与重构2026.md`“重构大纲目录页面资产层完整性门禁” | 第九件 |
| 涉页面变更的每批收口 | `dbtool audit-page-version-bump` | `流程规则/05-目录页与重构2026.md`“页面版本号递增兜底门禁” | 第十八件 |
| 改内容源或测试夹具 | `dbtool fixture-check` | `流程规则/05-目录页与重构2026.md`“夹具新鲜度门禁” | 第十三件 |
| 改 `dbtool serve-index` 及服务行为 | `dbtool audit-server-contract` | `流程规则/05-目录页与重构2026.md`“05-卷册大纲/目录服务器” | 第十一件 |
| 改装配源或模板后（常备） | `dbtool audit-a11y` | `流程规则/06-门禁体系.md`“目录页与文档门禁判据索引” | 第二十二件 |
| 改装配源／模板／行为层后（资源预算） | `dbtool audit-page-budget` | `01-项目管理/02-工程决策与技术债/ADR/ADR-0003-目录页资源预算采用实测基线.md` §13 | 新增（ADR-0003 §13） |
| 改 `src/js` 行为源或 `doc.js`（常备） | `dbtool audit-js-blockscope` | `流程规则/06-门禁体系.md`“目录页与文档门禁判据索引” | 第二十三件 |
| 新增／改动任何 `.md`（常备） | `dbtool md-quote-glyphs`（原 `audit_md_quote_glyphs.py` 已退役） | `流程规则/06-门禁体系.md`“直角引号清零门禁” | 第二十四件 |
| 新增／改动 `05-卷册大纲/` 树内 `.md`（常备） | `dbtool md-bold-spacing`（原 `audit_md_bold_spacing.py` 已退役） | `流程规则/06-门禁体系.md`“Markdown 加粗空格门禁” | 第二十八件 |
| 人物库任何写入 | `dbtool person-bio`（原 `audit_person_bio_integrity.py` 已退役） | `流程规则/05-目录页与重构2026.md`“人物库语义完整性门禁” | 第十五件 |
| `provenance_history` 任何写入 | `dbtool provenance`（原 `audit_provenance_dupes.py` 已退役） | `流程规则/06-门禁体系.md`“审计表完整性门禁” | 数据库类 |
| 任何批量写库（受控修库／register／批量导入） | `dbtool audit guard --db <库名>`＋`dbtool rotate-guard-state pre/post` | `流程规则/07-数据库与数据层.md`“写库门禁与全库健康哨兵” | 写库门禁 |
| register 写库 | `dbtool lock probe → acquire → register → release`（Rust；Python 锁脚本为历史兼容） | `流程规则/07-数据库与数据层.md`“写库门禁与全库健康哨兵” | 写库门禁 |
| F 线开批前（认领清单新鲜度） | `dbtool oaa-remap-claims --group Fn --check`（存在率／唯一回映率 100% 方可开批；回映用 `--write --apply`） | `F1-F4-全链路规格.md` FR-F13；`ADR-0008` §1.1 | —（回映器，非门禁） |
| 向 `05-卷册大纲/` 写 ROW_MINE 块（mail2d／OAA 入纲） | `dbtool outline-writer --selftest` → `--check-only` → `--write`（应配 `--anchor`；dry-run 默认） | `流程规则/07-数据库与数据层.md`“入纲写入器规则”；`ADR-0010` | —（写入器，非门禁） |
| 改动 `05-卷册大纲/` 磁盘层 | `dbtool audit-disk-terminology` | `流程规则/06-门禁体系.md`“目录页与文档门禁判据索引” | P2-11 |
| 目录注新增 mat／CL 锚 | `dbtool anchors`（原 `audit_anchor_resolution.py` 已退役） | `流程规则/05-目录页与重构2026.md`“锚解析审计门禁” | 第十九件 |
| 新增／删除门禁脚本 | `dbtool audit-gate-registry` | `流程规则/05-目录页与重构2026.md`“门禁体系元门禁” | 第十六件 |
| 小节设计台账（`映射/design/`）任何写入后 | `dbtool audit-subsection-design`（D1 outline↔台账／D2 台账↔树 .md／L land.ok；零态合法） | `ADR-0020`；《小节建制与题名规则.md》§九 | 第三十八件 |
| 小节标题台账（`映射/title-design/`）任何写入后 | `dbtool audit-title-consistency --check` | `小节建制与题名规则.md` §九；`05-卷册大纲/映射/title-design/风格规范.md` §八 | 第三十九件 |
| 标题台账术语形态（官方名／人物名／版次） | `dbtool audit-title-term-forms` | `小节建制与题名规则.md` §4.4；`05-卷册大纲/映射/title-design/风格规范.md` §八 | 第四十一件 |
| 规则语料任何写入后（常备） | `dbtool audit-rule-dup` | `流程规则/11-治理与体例裁定.md`“规则语料单一落点与去重规则”（R1—R4） | 第四十二件 |
| 新增／修改 ADR、技术债、工程实践规则或模板 | `dbtool audit-engineering-practice` | `工程实践规则.md`“门禁与模板接线”（E1—E10） | 第二十九件 |
| 新任务准入、复核、收口与台账轮替 | `dbtool audit-task-lifecycle` | `工程实践规则.md`“任务强制审计、复核与轮替”（L1—L12） | 第三十二件 |
| 改动闸面内 `.md` 文件 | `dbtool audit-markdown-lint` | `流程规则/06-门禁体系.md`“文档格式门禁” | 第十件 |
| 目录页结构或计数变动 | `dbtool sync-baseline --check` | `流程规则/05-目录页与重构2026.md`“重构大纲目录口径同步规则” | 口径同步 |
| **常备（每批必跑，不涉改动亦跑）** | `dbtool sync-baseline --check`＋`dbtool longline-status --check`＋`dbtool audit-gate-registry`＋`dbtool audit-sidecar-backup`＋`dbtool audit-rule-dup`＋`dbtool audit-spec-pairing --check`＋`dbtool audit-temp-residue --scope repo` | `流程规则/05-目录页与重构2026.md`“重构大纲目录口径同步规则”“门禁体系元门禁”“旁路备份残留扫描门禁”；`任务轮替与归档规则.md`；`流程规则/11-治理与体例裁定.md`“规则语料单一落点与去重规则”；`工程实践规则.md`§13（第四十九件 N1—N7）与 §12（第四十件） | 口径同步·长线·元门禁·旁路备份·语料去重·第四十九件·第四十件 |

**件次索引**（判据正文见 `流程规则/00-索引.md` 同名小节）：第五件＝目录页交叉引用门禁（`dbtool xref-audit`）｜第六件＝大纲注入块证据等级门禁｜第七件＝目录页结构自检门禁（`dbtool audit-index-structure`）｜第八件＝目录页四层解耦与装配｜第九件＝目录页页面资产层完整性门禁｜第十件＝文档格式门禁｜第十一件＝目录页服务器契约门禁｜第十二件＝目录页结构负向自检（`tests/tri_structure_negtest.py`）｜第十三件＝目录页测试夹具新鲜度门禁｜第十四件＝分工注四判据门禁（`dbtool audit-note-xref`）｜第十五件＝人物库语义完整性门禁｜第十六件＝门禁体系元门禁｜第十七件＝改号同源守卫｜第十八件＝页面版本号递增兜底门禁｜第十九件＝锚解析审计门禁｜第二十件＝重构静默丢失守卫｜第二十二件＝目录页无障碍自动化门禁｜第二十三件＝目录页行为源块作用域门禁｜第二十四件＝全库 Markdown 直角引号清零门禁（`dbtool md-quote-glyphs`）｜第二十八件＝Markdown 加粗空格门禁（`dbtool md-bold-spacing`）｜第二十九件＝工程实践基线门禁（`dbtool audit-engineering-practice`）｜第三十二件＝任务强制审计、复核与轮替门禁（`audit_task_lifecycle.rs`）｜第三十三件＝成对锚配平门禁（`dbtool audit-anchor-pairs`）｜第三十四件＝BEGIN/END 章内配对门禁（`dbtool audit-anchor-pair-order`）｜第三十五件＝大纲重复锚与重复块门禁（`dbtool audit-outline-dup`）｜第三十六件＝旁路备份残留扫描门禁（`dbtool audit-sidecar-backup`）｜第三十七件＝大纲落地一致性门禁（`dbtool audit-outline-landing`）｜第三十八件＝小节设计台账一致性门禁（`dbtool audit-subsection-design`；Task 5.4a，ADR-0020）｜第三十九件＝小节标题一致性与证据完整性门禁（`dbtool audit-title-consistency`）｜第四十一件＝题名术语形态门禁（`dbtool audit-title-term-forms`）｜第四十二件＝规则语料单一落点与去重门禁（`dbtool audit-rule-dup`）｜第四十三件＝DOC_MINE 补证链门禁（`dbtool audit-supplement-chain`，D1—D6）｜第四十五件＝条文用语门禁（`dbtool audit-rule-modality`）｜第四十六件＝里程碑标签台账门禁（`dbtool audit-tag-ledger`）｜第四十七件＝任务书—specs 绑定校验门禁（`dbtool audit-task-spec-binding`）｜第四十八件＝全局工具表校验门禁（`dbtool audit-tool-registry`，B1—B11）｜第四十九件＝建议书—specs 四件套配对与三位编号门禁（`dbtool audit-spec-pairing`，N1—N7）｜第五十件＝Rust 禁用 unsafe 门禁（`dbtool audit-rust-unsafe`，U1—U3）。

**门禁纪律**：判据非空、自检连跑、门禁自身会失效三条见 `流程规则/06-门禁体系.md`“目录页与文档门禁判据索引”→“门禁纪律”。

**PR 推送后（Sourcery／SonarCloud 复核）**：等 `Sourcery review` 与两个 Sonar 检查结束再判读——`SonarCloud Code Analysis`（App 装饰，success／neutral／failure）与 `SonarCloud 静态分析`（本仓库 workflow，success／failure）；**以 workflow 的 success 为门禁**，App 的 neutral／not computed 不算通过。首次分析 not computed 时先完成第二次 main 分析或手动 dispatch/重跑。Sourcery 按被指行逐条修复或回评说明理由；SonarCloud workflow 必须等到 success，5 分钟免等只适用于 Sourcery。判据正文见 `流程规则/08-Git 与提交.md`“PR 与外部复核”。

### 三、常触及的规则与运维要点

- **逐行逐句检查与联网复核**｜**修改前后复核**｜**临时文件与脚本**｜**文件编码**（UTF-8 无 BOM／LF，禁 CRLF）｜**PowerShell 转 Python**｜**批量过滤与删除型修复的安全规则**（正向收紧优先、删除前影响面评估、双向复核、对称验证、禁黑名单膨胀、误杀即回退）→ `流程规则/00-索引.md`。
- **网页参考与全量文件入库**：所有落盘文件均入库（网页参考提取正文，md／txt／pdf／epub 全量），sha256 去重；不应根目录新路径（`流程规则/00-索引.md`）。
- **两份“分工注”门禁的分工**：第五件 `dbtool xref-audit` 只验引用的章是否存在（悬空）；第十四件 `dbtool audit-note-xref` 验引号节名／章号节号／自指卷号／ref 著录四判据。二者互补不重复，改 `outline.txt` 注文后**两件都跑**。
- **源文件注释合规**：`assets/doc.css`／`modern.css`／`page.template.html`／`doc.js`／`theme-preset.js` 的**注释会原样进入产物**，故同属第七件（A 编码禁直角引号、P 注文括注配对）与第九件（B3 页面字符集应被内嵌字体子集覆盖，口径明含 `doc.js`／`theme-preset.js` 源码字符）判据面；改这类源文件后应确认注释未引入禁符号与新用字，**引入新用字应同批跑 `font_subset_rebuild.py` 并重装**——三套浏览器回归**不覆盖注释层**。
- **标点符号**｜**路径与 IP 加粗**｜**加粗渲染边界**｜**行间代码**｜**手册页引用**｜**一段一行**｜**人名翻译**｜**中文引号强制与代码不可篡改** → `写作规则.md`。
- **changelog 去重**｜**数据库格式统一**｜**数据库 Schema 优化**｜**文件夹转数据库**｜**过时内容处理**（工作日志式日期标注直接删除；废止小节走“复核→备份→删除→修引用→记 changelog”）→ `流程规则/00-索引.md`。
- **0 信任**｜**多源交叉验证不可靠性**｜**三次复查**｜**失效网址查询**｜**存疑处理**｜**许可证考据**（逐个考据／CC 定性／法哲学／判例案号防错／判决细节防错／版权法体系）→ `考据规则.md`；**引用标准**见 `05-卷册大纲/SUMMARY.md`“引用标准决策 A”。
- **Git 克隆目录与更新规则**：所有克隆统一置 `03-原始史料库/01-代码仓库史料/<项目>/`，不应克隆到 `script/`；**强制 `--filter=tree:0`**；增量更新 8 步流程见 `流程规则/00-索引.md`，脚本 `脚本与命令/git_update_duckdb_20260818.py`。
- **大纲写入幂等防护（WO-007）**：任何脚本向 `05-卷册大纲/` 写自动增补块前应 `has_block()` 检查，写盘统一走 `write_guard()`（`*.db`→`*.duckdb`、UTF-8 无 BOM、LF），见 `rust/crates/dbtool/src/wo007_idempotency.rs`；判据正文见 `流程规则/00-索引.md`“写入幂等（WO-007 续）”。
- **目录页更新总则**（2026-09-25 ykla 立规）：`index.html` **每次更新**（不限于结构与计数变动）应 ①联动改毕所有因此失真的周边文件（口径声明、规则与号文、tests 夹具、mounts 分工注；历史快照豁免）②全量测试。
- **目录页口径同步**：`doc-metrics` 为唯一权威；`dbtool sync-baseline --check` 检测漂移、`--sync` 只重写 BEGIN/END 标记块。
- **05-卷册大纲/目录 两账**：施工事实入口＝92 号文 §十一；状态判读＝98 号文 §十一（冲突以 98 为准）；每批收口三处同步落（`changelog`→92 §十一→98 §十一）。
- **账目纪律**：`id` 应回库核、勿信记载（动态取 `max+1`）；断言是最后防线；“另线 FAIL”集合动态，他线问题只披露不代改。

## 修改记录

修改记录存储于 [01-项目管理/00-变更记录/changelog.duckdb](01-项目管理/00-变更记录/changelog.duckdb)（DuckDB 数据库），避免协作指南与修订日志耦合。数据库使用说明见 [01-项目管理/00-变更记录/index.md](01-项目管理/00-变更记录/index.md)。

## 路径与标识说明

- **`bsd_commits.db` 引用**：`05-卷册大纲/` 中大量引用该名，属**概念性标识**（指代 BSD 仓库提交数据集）。该库已拆为 10 个项目级 DuckDB（`freebsd.duckdb`、`netbsd.duckdb` 等），实际查询应指向具体项目库。
- **`historical_claims.duckdb` 真值路径说明**：唯一物理真值＝`04-现代研究文献/historical_claims.duckdb`，与 `folder_db_registry.csv`、`dbtool backup` 的 SCOPE、`dbtool db-report`、`dbtool anchors` 四处一致；判据与防再生见 `流程规则/07-数据库与数据层.md`“功能数据库唯一真值路径与空壳防治”。

## Lint 配置

- 不带选项与参数的裸命令（`mv`、`cp` 等）一般不加反引号。
- **markdownlint**（`.markdownlint.json`）：版本钉定不在本文件复述——唯一声明源＝`01-规则/脚本与命令/markdownlint-version-baseline.txt`（2026-11-17 起，G-05 单落点）；安装通道为 bun（禁 npm，见 `流程规则/02-脚本与执行安全.md`“JS 运行时与包管理器基线”）。闸面（活动文件显式清单）、豁免范围与判据见 `流程规则/06-门禁体系.md`“文档格式门禁”。
  - **检查**（仓库根目录）：`markdownlint-cli2 "**/*.md" "!en/**" "!.github/**" "!.gitbook/**" "!node_modules/**" "!.qoder/**" "!script/**" --config .markdownlint.json`
  - **自动修复**：同上加 `--fix`（可修 MD012／MD047／MD034；**修不了 MD060 对齐**）
  - **MD060 表格列风格**：`compact` ＋ `aligned_delimiter`；管道符两侧各一个空格，空单元格写 `| |`。分隔行 dash 数＝**表头**该列显示宽度 W − 2（无冒号）／− 3（单侧冒号）／− 4（双侧冒号），**CJK 按 2 宽计**。例：表头 `| 脚本 | 用途 |` 每列 W＝6 → `| ---- | ---- |`（4 个 dash）。
  - **MD060 批量修复**：`脚本与命令/fix_md060_delimiters.py`（缺省 dry-run，`--apply` 写盘；只改分隔行，不动表头与数据行，跳过围栏代码块内伪表格）。
  - **MD056**：数据行列数应与表头一致；缺末尾单元格时补 `| |`，不应省略管道符。
- **AutoCorrect**（`.autocorrectrc`，CLI 2.14.0）：治理 CJK／英文混排空格（`space-word`／`space-punctuation`／`space-bracket`／`space-backticks`／`no-space-fullwidth` 等）；调用规范见 `流程规则/06-门禁体系.md`“AutoCorrect 调用规范”。
- **闸面与豁免**：闸面＝`AGENTS.md`＋`01-规则/*.md`＋`01-规则/流程规则/*.md`＋`01-规则/脚本与命令/*.md`＋`02-操作手册/14-工程实践模板/*.md`＋`01-项目管理/02-工程决策与技术债/*.md`＋`01-项目管理/02-工程决策与技术债/ADR/*.md`＋`01-项目管理/03-架构与技术文档/*.md`＋`05-卷册大纲/目录/` 号文（全域号段，70 号起）＋`05-卷册大纲/目录/tests/*.md`＋`12-重构大纲书目述评/index.md`＋`长线任务总登记表.md`＋`10-交叉索引/S03-历史对象登记表.md`。**豁免**（有意识选择，非遗漏）：`01-项目管理/00-变更记录/**`、`01-项目管理/01-编纂规划与报告归档/**` 历史规划与报告归档、`05-卷册大纲/目录/` 70 号以前历史件、`第*-章级书目述评.md`（逐字保真档案）、`01-规则/script/**`（脚本运行日志）。
- **工具与门禁的接线**：凡在本文件列为检查工具者，应有门禁或定期自查与之配套——“工具已文档化 ≠ 工具已生效”。

## 特殊规则

- 记忆文件超量时，允许自行压缩。
- 引号（一律弯引号）、AI 不可见字符、根目录禁新建等通则见“一、绝对红线”，本文件同样受其约束。
