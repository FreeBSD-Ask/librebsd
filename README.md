# 《给我自由——一部 BSD 的历史》

[![CI](https://github.com/FreeBSD-Ask/librebsd/actions/workflows/ci.yml/badge.svg)](https://github.com/FreeBSD-Ask/librebsd/actions/workflows/ci.yml)

科学技术史体裁学术专著《给我自由——一部 BSD 的历史》的编纂工程仓：以 AI 参与撰写、人在场的会话按批推进，规划规模约 300–400 万字。当前处于**大纲、考据、数据库与目录页**建设阶段，正文编纂尚未启动。

本 README 只作入口页与质量设施说明：结构职责、绝对红线与门禁判据一律以 [AGENTS.md](AGENTS.md) 为唯一权威；卷／章／节口径数字的唯一机器可读权威是目录页页首 `doc-metrics`，本文件不复述。

## 从哪里开始

- 项目结构、绝对红线与每批必跑门禁的唯一权威：[AGENTS.md](AGENTS.md)
- 全部编纂规则（含命名规范）的唯一真相源：[00-编纂规则与格式规范/01-规则/README.md](00-编纂规则与格式规范/01-规则/README.md)
- 长线任务状态、权威源与续跑入口：[长线任务总登记表](01-项目管理/01-编纂规划与报告归档/长线任务总登记表.md)
- 现行大纲目录页（装配产物）：[05-卷册大纲/目录/index.html](05-卷册大纲/目录/index.html)

## 仓库结构

顶层为 12 个编号目录（00–13，编号 06 与 09 为保留缺口）：

| 目录 | 内容 |
| ---- | ---- |
| `00-编纂规则与格式规范/` | 规则唯一真相源、操作手册与固定脚本 |
| `01-项目管理/` | 变更记录、规划归档、工程决策与技术债 |
| `02-sacred源材料/` | 编纂指导思想源材料 |
| `03-原始史料库/` | 一手史料：代码仓库、邮件列表、TUHS Wiki 等 |
| `04-现代研究文献/` | 研究产出、claim 唯一真值与参考文献全文 |
| `05-卷册大纲/` | 目录页（装配源与产物）、映射台账、卷章节树 |
| `07-事实核查记录/` | 事实核查原子记录 |
| `08-核查报告与多轮复核/` | 核查汇总报告与多轮复核 |
| `10-交叉索引/` | 八类交叉索引 |
| `11-元数据接口/` | 章节元数据、交叉引用与引文记录 |
| `12-数据库备份/` | 数据库备份归档层（内容删除须明示批准） |
| `13-软件工程/` | 工程实践方法论基线与模板 |

各目录完整职责与二级结构见 [AGENTS.md](AGENTS.md)“文件结构”；`script/`、`_tmp/` 等工作区目录不入库，职责同见该文件。

## 环境要求

- Python 3.15；门禁脚本除数据库类外只用标准库。
- DuckDB 运行时锁定 `duckdb==2.0.1`，唯一声明源为 `00-编纂规则与格式规范/01-规则/脚本与命令/duckdb-version-baseline.txt`；数据库工作副本不入库。
- Node ≥ 26（本地钉定 markdownlint-cli2 0.24.2，CI 侧装 Node 26）：目录页视觉回归三套件与 markdownlint 所需。
- 全新克隆只含文本与装配产物：数据库类门禁须在本机恢复 `12-数据库备份/` 副本后执行。
- 生产与部署路径全为 Rust 二进制：目录页服务器 `dbtool serve-index`、站点生成器 `dbtool build-zola`、Zola 与 Pagefind；不安装 Node.js／Python／Bun（Playwright 回归为开发工具例外，见 `05-卷册大纲/目录/tests/README.md`）。

## 本地运行门禁

命令均在仓库根目录执行（示例）：

```sh
00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe audit-markdown-lint
00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe audit-outline-landing --root 05-卷册大纲
00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe longline-status --check
node 05-卷册大纲/目录/tests/visual_regression.mjs --headless
```

每批必跑门禁链与触发面查表见 [AGENTS.md](AGENTS.md)“每批必跑门禁”，判据正文见 `00-编纂规则与格式规范/01-规则/流程规则/00-索引.md`。

## CI（GitHub Actions）

[.github/workflows/ci.yml](.github/workflows/ci.yml) 在 push、pull request 与手动触发时运行，收编范围为**不依赖本地数据库、浏览器与机器固定路径**的门禁，按层分步执行：

- 文本与格式层：Markdown 格式、直角引号清零、加粗空格、AI 不可见字符、行为源块作用域、磁盘术语一致性、旁路备份残留、测试夹具新鲜度、主题词索引等。
- 大纲与目录页结构层：目录页结构自检、节号章号连续性、DATA 数据完整性、内嵌数据块一致性、口径同步、页面资产层、服务器契约、页面版本号递增、小节标题一致性与题名术语形态、装配漂移自证、四级行合并器幂等自证。
- 守卫、锚与交叉引用层：改号同源守卫、静默丢失守卫、大纲重复锚与重复块、目录页交叉引用、分工注四判据。
- 落地与治理层：大纲落地一致性、门禁体系元门禁、工程实践基线、目录页自检测试。
- 另有 `compileall` 与 `node --check` 语法冒烟。

未收编门禁及原因（详因见工作流内注释）：

- 浏览器类（视觉回归三套件、无障碍门禁）：夹具硬编码本机 Playwright／Chromium 路径，限本机 Windows 运行。
- 数据库类（写库门禁、人物库语义完整性、锚解析、长线登记表数值校验等）：依赖不入库的 DuckDB 工作副本。
- 扫描面不入库（任务生命周期门禁）：扫描面 `.trae/specs/` 按裁决不入库，全新克隆下按设计退出。
- 存量缺损未清（成对锚配平、BEGIN/END 章内配对）：待 [锚配平缺损清单与处置施工单](01-项目管理/02-工程决策与技术债/锚配平缺损清单与处置施工单-20261029.md) 清零后，以显式 `--check` 收编。

供应链纪律：工作流引用的第三方 action 一律以 40 位提交 SHA 钉定（行尾注释记语义版本），不用浮动 tag；升级由 [.github/dependabot.yml](.github/dependabot.yml) 的 github-actions 生态提 PR。

派生索引同批义务：`05-卷册大纲/` 内题名变动须同批以 `build_theme_index.py --write` 重建 `chapter_keywords.json`／`theme_index.json`，漏重建会被主题词索引门禁按设计拦截。

## 参与与反馈

- 编纂工作按仓库内规则（`00-编纂规则与格式规范/01-规则/`）由维护者以会话批次推进，暂无对外协作流程。
- 发现内容或工程问题（史料引用、链接失效、脚本缺陷等）欢迎[提交 Issue](https://github.com/FreeBSD-Ask/librebsd/issues)。

## 安全

安全问题请勿以公开 Issue 披露，报告渠道与范围界定见 [SECURITY.md](SECURITY.md)。

## 许可

本仓库以 [LICENSE](LICENSE)（BSD 2-Clause）发布。库内史料与第三方文献版权归原权利人，收录、引用与存疑口径见 `00-编纂规则与格式规范/01-规则/考据规则.md`。
