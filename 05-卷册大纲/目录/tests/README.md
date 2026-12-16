# 05-卷册大纲/目录测试

本目录为视觉回归套件（2026-09-11 固化，架构评估期三产物；ykla 三期全部批准）。

## 文件

- `visual_regression.mjs` —— 25 项视觉几何 + 功能断言。运行方式：

```sh
bun visual_regression.mjs            # 有头模式（屏幕可见，人工核对）
bun visual_regression.mjs --headless # 无头模式（静默回归，失败退出码 1）
```

## 前置

- bun ≥ 1.4（2026-11-17 立“JS 运行时与包管理器基线”：禁止 npm，JS 一律 bun；见 `流程规则/02-脚本与执行安全.md`）；
- **测试面例外（2026-12-14，009）**：Playwright 回归以 `.mjs` 运行，属**开发工具**，不属生产或部署路径；目录页生产服务器与部署生成器均为 Rust（`dbtool serve-index`／`dbtool build-zola`），见 `specs/009-rust-production-stack/`；
- 本机 playwright：优先树内 `tests/node_modules/`，否则 `%APPDATA%\npm` 全局（本项目现实为 `@executeautomation/playwright-mcp-server/node_modules/playwright`；由 `_pw_loader.mjs` 按 Node 解析顺序动态定位）；
- Chromium：钉定修订版 `C:/Users/ykla/AppData/Local/ms-playwright/chromium-1254/chrome-win64/chrome.exe`；**2026-10-04 起夹具内置解析器**——钉定路径存在则用之，否则自动回落至 `ms-playwright/` 下现存最高 `chromium-<rev>` 修订版（环境更新浏览器集后无须逐文件改路径）。

页面与内容源路径自 2026-10-23 起由夹具自身位置推导（`import.meta.url`／`__file__` 向上求 `05-卷册大纲/目录` 与仓库根），迁移机器无须改；仍为机器固定值者仅 Playwright 安装路径与 Chromium 解析器常量 `__PW_DIR`／`__PINNED`，以及指向 `script/`、`review_logs/` 历史归档的引用（各件已就地注明“历史归档引用，勿改”）。

## 断言清单（25 项）

- T1：桌面 TOC 激活链接可见性（5 位点，视觉几何）
- T2：溯源注徽标展开（功能）
- T3：人名浮层（plink 注入，功能；只断言“已注入且浮层可开”，**不锁计数**——链接数随正文人名出现次数浮动）
- T4：文献浮层（reflink，功能）
- T5：长节名展开/收起（功能）
- T6：卷导航点击跳转（功能）
- T7a/b/c：图谱完整无省略、零重叠、点击放大（视觉几何，**记 3 项**；T7a 的卷短名真值取**内容源** `data/outline.txt`，不取页面 `h2`——后者含运行时计数徽标，与图谱标签同源会使判据相互抵消，详见夹具纪律⑥⑦）
- T8：阅读进度条（功能）
- T9：面包屑可见（视觉）
- T10：键盘 j 跳下一章（功能）
- 桌面段 JS 错误为零（功能，随桌面段执行）
- T18：载入后收窄视口仍无横向溢出（几何／回归）——先以 1920×1080 载入，再依次收窄到 390×844／320×568／820×1180，断言 `.doc-page` 渲染宽度跟随视口、`documentElement.scrollWidth ≤ innerWidth ＋ 1`、左右均不越界（2026-09-27 新增；既有三套件皆为“每档重新载入”，此类“载入宽固化”缺陷对它们恒不可见）
- T11：手机抽屉选中卷可见（视觉几何）
- T12：手机图谱完整零重叠（视觉几何）
- 手机段 JS 错误为零（功能，随手机段执行）
- T13：SUMMARY 导出内容一致（数据）——除行数与统计串外，**逐条比对卷／章／节题与内容源** `data/outline.txt`，并覆盖 JSON／TXT 两种导出的同层校验（2026-09-20 强化）
- T14：打印媒体回落浅色（暗/浅双主题下 `body`／`h2` 亮度 <0.4、背景为白、`::before` 回落浅渐变、零 JS 错误；**须以 `emulateMedia('print')` 直接测**，页面自带“输出 PDF”的另开窗口样式会掩盖该缺陷）
- T15：抽屉层叠高于面包屑（视觉几何／层叠）——抽屉／遮罩 z-index 须大于面包屑，且面包屑中心 `elementFromPoint` 不命中面包屑自身（2026-09-26 新增，对应原漏检的“面包屑压住左侧目录”）
- T16：面包屑可见态下两角浮动按钮中心可点（视觉几何／层叠）——滚动态（scrollY>120，面包屑须 visible）下，左上“目录”与右上“设置”按钮**中心**的 elementFromPoint 须命中按钮自身；以 visibility 断言锚定可见态、防隐藏态空转（2026-09-26 立；2026-10-14 重写——对应 ykla 报障“左侧边栏按钮与面包屑存在干涉”，处置同右侧按钮：按钮浮于面包屑之上）
- T17：CSV 与 PDF 导出内容（数据）——CSV 逐行（卷／章／节号／节名）与内容源 `data/outline.txt` 多重集一致、PDF 打印视图 h2／h3／li 计数与副题计数串一致（2026-09-26 增；T13 只覆盖 SUMMARY／JSON／TXT）
- T19：章卷题面文字可选中（功能／回归）——①`h2`／`h3.chapter` 本体 `user-select` 非 none；②装饰箭头仍不入选区（判据取 `::after` 伪元素计算值，不取选区文本，免得“选区无 ▾”由选择失败被动满足）；③拖选卷／章题真选到题文（判据＝选区文本是本处题文子串）且不折叠；④**双击选词全程零跳动**——确认窗内逐次采样折叠计数须恒 0（2026-09-27 二修新增，专拦“先折后折回”一闪的回归）；⑤**特征正控**——单击卷／章题仍能折、再单击仍能展（把折叠闸死亦判 FAIL）（2026-09-27 增，对应 ykla 报障“章卷文字在网页上无法选中”；点击点须取“文字行”几何，用元素盒会把点击落到 h2 左缘 4px 竖线／h3 盒心空白处而误判）

- T20：HTML 本体导出一致性（数据／回归，双通道）——“HTML 本体”菜单项按打开方式分通道：**http(s) 通道**＝同源 `<a download>` 直取服务器原始字节，判据＝下载事件触发＋下载名形制 `目录-<页面版本>.html`（版本取 `.page-version`、冒号净化为 `-`，五项导出共用 `exportFileName()` 单一实现）＋下载文件与磁盘 `index.html` **逐字节相等**（套件自起 127.0.0.1 随机端口临时服务器，跑完即关）；**file:// 通道**＝Chromium 对 file 源不授同源（含自身）、download 属性不生效且脚本无 API 直读自身字节，页面回退为文档序列化导出（blob 通道），判据＝可下载＋文件名同形制＋DOMParser 解析后**逐条**卷／章／节题面（与页面 `pureTitle` 同构净化）与内容源 `outline` 派生真值全等（逐条非仅计数，防“计数同而内容错”；逐字节保真仅 http 通道承诺）（2026-10-14 增，145 批）

- T21：页内导航历史中性（数据／回归）——ykla 令“无论怎样点击都不应当产生历史记录（应仅有一个）”。判据＝history.length 差量恒 0：①点卷链接 ②点章链接 ③按 n ④按 p ⑤滚轮增量滑动，逐步记录 len 且全部等于初始值；同时以滚动位置变化与片段非空确证操作已生效（防“全拦死”假绿）（2026-10-14 增）

> 上列 23 条对应 `record()` **25 项**（T7a/b/c 记 3 项）。清单条目与 `record()` 调用的一一对应由第九件门禁 `dbtool audit-page-assets` 的 E 层静态核验。

## 配套门禁（改后必跑）

1. `bun tests/visual_regression.mjs --headless`（本套件）；
2. `dbtool audit-data-integrity`（DATA 净化门禁，0 问题；`rust/crates/dbtool/src/audit_data_integrity.rs`，2026-12-06 Rust 化、`audit_data_integrity.py` 退役）；
3. `00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe sync-baseline --check`（口径漂移检测）；
4. `00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe audit-sequence-continuity`（节号／章号连续性＋述评恒末）；
5. `00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe xref-audit`（分工注交叉引用悬空）；
6. `00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe audit-index-structure（实现：`audit_index_structure.rs`）`（**第七件：目录页结构静态自检 A／A2／B-N／O**（**O 组＝标题计数概括式与集合名词**，2026-09-27 立：卷／章题命中判 FAIL、节题与注文只 WARN；另含 K／L／M 三组），2026-09-18 新增，其中 **A2 空格形制**于同日补入；**K 三级结构／L 不设附录／M OS 比较节位次**三组于 2026-09-27 补入，见下节；不依赖浏览器，可对备份件用 `--path` 交叉验证）；
7. `00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe embed --check`（Rust 模块 `embed.rs`；**DATA 门禁：catalog 与内嵌数据块一致性**，2026-12-05 簇A Rust 化、`embed.py` 退役）；
8. `00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe assemble-index --check`（Rust 模块 `assemble_index.rs`；**第八件：四层解耦装配器的漂移检测**，2026-09-18 新增、2026-12-05 簇A Rust 化、`assemble_index.py` 退役；重装到内存与磁盘 `index.html` 逐字节比对，不一致即 FAIL；内嵌数据块按 `_blob_canon` 解压载荷比对，不再受 zlib 实现漂移影响——原 Python 版的解释器钉定告示随 Rust 化失效）。`index.html` 自此为**装配产物**，一切修改走 `dbtool assemble-index`）；
9. `00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe audit-page-assets`（**第九件：页面资产层完整性**，2026-09-18 新增；内嵌字体子集覆盖度／品牌派生件形制／自包含性／**本目录夹具口径一致性＋未决项交叉核验（E4，2026-10-11 补）**——其中 E3 即本 README 断言清单与 `visual_regression.mjs` `record()` 编号集的双向吻合、E4 即页面“未决项”格与内容源结构性待补声明双向一致（独立实现；`--selftest` 四用例；实现：`audit_page_assets.rs`）。**2026-12-07 起纯 Rust 解码**（woff2-patched 0.4.0＋ttf-parser 0.25.1，ADR-0029），不再要求 fontTools＋brotli；`--refresh-source-cmap` 已移交 `font_subset_rebuild.py`）；
10. `00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe tri-structure-negtest`（**第十二件：结构判据负向自检**（实现 `tri_structure_negtest.rs`；，2026-09-27 新增；构造**二十二种**缺陷副本——K 组三级结构三类／L 组章题以“附录”起首／M 组比较节后接非述评节／N 组结构裁决八类（N-a2／N-b1／N-c／N-d 2026-09-27 随 M-7 追加；N-e／N-g／N-h／N-i 同日补遗）／C 组卷内重题（2026-10-10）／O 组计数概括式两类／P 组括注不配对（2026-09-30）／Q 组可见标记泄漏三形态（加粗／章题 @@／**语言标记 ⟦⟧，2026-10-12 136 批追加**）／Q2 组谱系残留（2026-10-08）／R 组卷头主体声明（2026-10-06）——逐一确认第七件能把它们判 FAIL，且拦下原因正是对应判据。**判据“存在”不等于判据“有效”**，无负向自检则判据逻辑写错而恒判 PASS 无法察觉。夹具副本置于 `script/_vol_adjust_20260927/negfix/`，保留不清理）。
11. `00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe audit-server-contract`（**第十一件：目录页服务器契约**，2026-09-28 新增；实现 `audit_server_contract.rs`；以**运行中的服务器**为对象——既有九件对象面为产物 `index.html` 与大纲 `.md`，服务器此前**不在任何门禁面内**。八项真实 HTTP 断言：压缩且解压正文与磁盘**逐字节相等**／`Cache-Control` 不含 `no-store`／条件请求回 304 且正文 0 字节／目录列表不可枚举／白名单（备份件与构建期件一律 404）／三项安全响应头齐备／路径穿越拦截／新鲜度。**自动起临时实例、绑 `127.0.0.1` ＋ 空闲端口、跑完即杀**，不触碰正式服务。`--selftest` 对内置缺陷服务器跑须 A／B／D／F 全命中）。
12. `dbtool fixture-check`（**第十三件：测试夹具新鲜度**，2026-09-28 新增，2026-12-03 Rust 化、`audit_fixture_freshness.py` 退役；从内容源 `data/outline.txt` **派生**真值比对 `tests/*.mjs` 写死值——口径族／溯源注族／豁免防腐烂／判据覆盖。**设立缘由**：第 9 件门禁 E3 只验**编号集**双向吻合，**不验数值新鲜度**，内容源一改而夹具未改即静默陈旧。**豁免**：现为空表——`_regr_on_backup.mjs` 已于 2026-10-29 淘汰（所绑定备份件磁盘与 git 均无，套件恒不可跑）；豁免不等于免检——不再需要豁免即 FAIL）。
13. `dbtool audit-gate-registry`（**第十六件：门禁体系元门禁**，2026-09-28 新增，2026-12-04 Rust 化、`audit_gate_registry.py` 退役；断言“登记表 ↔ 磁盘实况 ↔ 规则文档”三方一致。**设立缘由**：本项目反复出现“工具已文档化 ≠ 工具已生效”——`markdownlint-cli2` 长期未接入门禁、`_scan_blockfn_scope.py` 未升格即随临时目录消失、`serve_refactor2026.py` 标称固定脚本却无登记无引用。首跑即抓出三处真实不一致）。
14. `00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe outline-selfcheck`（**目录自检——目录批次收口复核（A-J 判据组）**，2026-10-11 入常备面，承 129 号文 §四-2 批准；独立复核通道——其立件缘由即九件门禁与三套回归**均未捕获**的一轮两处缺口；只读、秒级、无参数。C／J 组锚点与真值源登记见下节；锚点失效**逐项自报**、不再整件中断（2026-10-11 三修 R7 后加固）；**硬判负面＝C 组全 ✅＋G 组 0 处**，其余为软示面）
15. `00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe audit-a11y`（Rust 模块 `audit_a11y.rs`；**第二十二件：无障碍自动化审计（axe-core）**，2026-10-12 新增，138 批 wave3，**2026-12-04 Rust 化、Python 退役**；四组合 axe 扫描 critical/serious=0（moderate 记 INFO）＋`#exportMenu` 键盘契约＋三媒体分支非空转；axe 经 `addInitScript` 特权注入绕过页面 CSP；`--selftest` 缺陷副本自证——页面含两处 `</body>` 字面，夹具须 `rpartition` 锚定 DOM 层闭合。依赖 bun（PATH）＋同目录 `axe.min.js`（4.14.0，MPL-2.0）。首跑即抓出 `.page-version` 对比度 serious 与 `.opt-tools` 非 landmark，均于 138 批修复）
16. `00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe audit-js-blockscope`（**第二十三件：行为源块作用域逃逸审计**，2026-10-12 新增，143 批 wave5 H2 升格；function 具名声明于普通块内且块外引用即 FAIL——严格模式 ReferenceError 风险的历史教训固化；mini-lexer 净文本＋括号栈分类；豁免＝同名多声明遮蔽／形参绑定（现库实测校准）；`--selftest` 五用例自证。清单驱动扫描 src/js/*＋theme-preset.js）
17. `dbtool audit-page-budget`（**资源预算门禁**，2026-12-16 新增，ADR-0003 §13；实现 `page_budget.rs`；四项离线判据——行为层 JS gzip ≤50 KB／CSS 扣内嵌字体 gzip ≤20 KB／整页 raw ≤500 B/小节且 ≤10 MB／整页 gzip ≤120 B/小节且 ≤2.5 MB；`--selftest` 正负五例。DOM 元素／全节点两档由本机浏览器抽查，不入本件）

> 上列 17 件中，第 1 件为浏览器侧；第 9 件自 2026-12-07 起为纯 Rust 解码（无需 fontTools＋brotli）；第 11 件起进程内临时服务；第 14 件为目录自检（只读、秒级）；其余以 `dbtool` 子命令无参或 `--check` 运行即可；第 15 件为无障碍 axe 扫描（约 1.5 分钟，四组合＋键盘＋媒体）。

> 另两套件：`full_matrix_regression.mjs`（36 组合 × 17 断言）、`fullsize_regression.mjs`（27 档宽度），与 `visual_regression.mjs` 同属浏览器侧。**常备 20 件**：本清单 17 项（第 1 项即浏览器套件 `visual_regression.mjs`）＋另两套同族。沿革：2026-09-28 由 12 件扩为 16 件（新增第 11／12／13 件）；2026-10-11 补入目录自检为第 14 项（2026-12-08 Rust 化为 `dbtool outline-selfcheck`）；2026-10-12 补入 `audit-a11y` 为第 15 项、`audit-js-blockscope` 为第 16 项；2026-12-16 补入 `audit-page-budget` 为第 17 项（19 → 20 件）。全绿方得登记台账与 changelog。

## outline_selfcheck 锚点登记（2026-10-11 入常备面同步登记）

原 `tests/outline_selfcheck.py`（2026-12-08 Rust 化为 `dbtool outline-selfcheck`，实现 `outline_selfcheck.rs`）的 C／J 两组以**卷题关键词**为锚（真值源＝`data/outline.txt` 卷题，按内容识别、不读设计表）。**改对应卷题前须同步本件**，否则报“锚点失效”自报行；锚腐已四度发生（C1 于 10-05、R4 于 10-10、R7 于 10-11、R2／R10／C2 于 10-23）——本清单即此类改动的同步面：

- **C1**：`UNIX 战争` 位次早于 `BSD UNIX 大分裂`
- **R2**：`BSD UNIX 文化、社会与哲学` 位次早于 `BSD UNIX 技术专题史`
- **R4**：`技术发展史的横向比较` 位次早于 `社会与哲学的横向比较`（149 批起间隔人物专卷 #48）
- **R7**：`技术的扩散与商业化` 位次早于 `macOS` 卷
- **R10**：`传言所在卷`（按**卷块内容**定位，见下）位次早于 `BSD 史学史`
- **C2**：`传言所在卷` 位次早于 `会者定离`（原“＝ 会者定离 − 2”等式随旧 43 卷消解改判先序）
- **C3**：`传播载体与公众记忆` ＝ `会者定离` − 1
- **J**（抽查列示，软示面）：`UNIX 战争`／`BSD–Linux 关系史`／`编程之夏`／`BSD UNIX 技术专题史`／`技术发展史的横向比较`

> 2026-10-23 修锚说明：旧第 43 卷“BSD 的传言、都市传说、俚语与习俗”已消解，内容并入各期文化卷（最早落位现第二十九卷第 7 章），“传言”不再作卷题。R10／C2 改由 `find_in_volume()` 按**卷块内容**（卷题＋章题＋节题）动态定位，并按其现行真值改写判据（C2 由等式降为严格先序）。

> D 组另读 `index.html` 现行口径串（六处）作独立计数比对；脚本无参数、无判负退出码——收口时全输出目检。

## 第七件新增三组判据（2026-09-27）

- **K 三级结构**：无章之卷／无节之章／章外孤立节行恒为 0。缘由：B／C／D 三组只验“已有编号是否连续”，上述三类破坏在三组判据下均判“无异常”而静默通过。实现须先屏蔽 `<script>/<style>`——页面构建脚本含 `'<li>'` 字面量，直接计数会误判为孤立节行。
- **L 不设附录**：章题去“第 N 章”前缀后不得以“附录”起首。**按章题判，不得按裸词“附录”判**——全库另有 2 处“杂志附录”等合法用词（正文非章题）。
- **M OS 比较节位次**：节题命中 `操作系统比较|OS 比较|同时期操作系统|同时代操作系统|同期操作系统` 者，须居“本章书目述评”前一位，无述评则居章末。**只判节题**（src 注之前）——卷 43 ch3 3.1 的溯源注内磁盘路径含“同时期操作系统的比较”，按整行判会复现第四批唯一假阳性。复核真值：全库命中 29 处、违规 0。

## 全覆盖矩阵套件（2026-09-17 结构执行后复核）

- `full_matrix_regression.mjs` —— 36 组合 × 17 断言 = 628 项。维度：4 视口（1920×1080／1366×768／768×1024／412×915 手机触屏）× 3 主题（light／dark／跟随系统暗色 prefers-color-scheme）× 3 字号（85%／100%／140%，`sme-fs` 持久化 + 滑杆交互）。每组合断言：零 JS 错误、零横向溢出、`data-theme` 生效、`.doc-page` zoom 生效、自校验 6/6、注 584、口径 3456、目录开关、搜索面板、溯源注展开（li.note-open）、人名/文献浮层挂载、长节名展开、进度条/面包屑/回顶、章跳转、导出 SUMMARY 口径、导出内容无装饰残留（2026-09-20 增）；另在 4 个抽样组合加测：跨卷图谱零省略、修订史面板、研/阅切换、字号滑杆交互。

> **夹具同步纪律（2026-09-18）**：本套件与 `visual_regression.mjs` 含少量**随目录变动须同步的夹具值**——①口径串（现为 `44 卷 414 章 3435 节`，两处：页内文本与 SUMMARY 导出）；②溯源注计数（现为 `注 665`，等于 `ul.sections > li` 中带 `.src` 的节数）；③图谱标签数（已改为**动态**取 `section[id^='vol-']` 计数，不再写死）；④长节名折叠（阈值 150 字符，全库节题未越阈时功能休眠，断言改为“休眠与内容一致”而非“必现按钮”）；⑤**卷题分隔符**（`<h2>` 卷号与题名之间为 **2 个半角空格**，依流程规则 L1532；`visual_regression.mjs` T7a 据此 `indexOf('  ')`＋`slice(+2)` 剥离卷号取短名，页面 `volShort()` 同构，两者必须同改）；⑥**导出保真基准**（T13 的卷／章／节题真值一律读 `data/outline.txt`；**内容源迁址或改语法时须同步该常量**，否则判据静默失效；**2026-10-12 136 批实例**：内容源引入 `⟦lang:文本⟧` 语言标记后，`readOutlineTitles()` 基准须同口径 `stripLang()` 剥离〔标记于装配期被 esc() 消费、DOM 导出为纯文本〕——否则 T13／T17 与导出比对恒 FAIL）；⑦**判据真值不得取被测对象自身**（2026-09-20 立，实例即 T7a：原以页面 `h2` 现文本为真值，而页面 `h2` 与图谱标签同带运行时计数徽标，两侧同源使“包含”判据恒成立而失灵——缺陷被自身掩盖）。⑧**面包屑避让与层叠**（`561–1099px` 面包屑左右各让位 56px 几何错开两角按钮；`≤560px` 顶覆态两角按钮浮于面包屑之上——左“目录”已同右侧“设置”处置（z 90），T16 判据＝可见态下两按钮中心命中自身；抽屉 45＞遮罩 44＞面包屑 40——**改顶栏控件尺寸、面包屑内边距或其 z 层叠后须同步 T15/T16 判据**）。⑨**断言标签与断言同源**（2026-09-28 立）——`ok()` 的**标签**里若嵌入期望值（如 `注计数537`／`口径3435`），该数值须与断言实际使用的真值**由同一常量派生**，不得各写一份。缘由：`full_matrix_regression.mjs` 曾出现断言真值 537 而标签写 535——**标签在输出里显示了一个错误的期望值**，且当时两件门禁（第 9 件 E2 与第 13 件的溯源注判据）都只匹配“注＋数字”形态、**匹配不到“注计数＋数字”**，长期无人发现。现该套件已收敛为单一常量 `const FX = { triple, notes, secs }`，标签一律写成 `'注计数' + FX.notes` 形式；第十三件门禁已扩为覆盖“注＋数字”“注计数＋数字”`notes:` 常量三种形态。**目录增删节、改口径、改卷题分隔符、改内容源语法、改顶栏控件或改夹具常量后必须同步这九处**，否则套件会以陈旧夹具误报。

```sh
bun tests/full_matrix_regression.mjs            # 有头
bun tests/full_matrix_regression.mjs --headless # 无头（CI）
```

### 已修复的缺陷（矩阵首轮发现）

1. **字号缩放横向溢出（P1）**：`applyFontSize` 仅设 `.doc-page { zoom }`，盒宽（372 布局 px）随 zoom 等比放大，140% 时 412px 视口渲染 521px、768px 视口渲染 1014px。修复：zoom 设置前取 `document.body.clientWidth`（不受子元素 zoom 影响；注意不能用 `documentElement.clientWidth`——Chromium 标准化 zoom 下它会返回已放大值），同步写入 `width: calc(vw/z − 水平边距)`，并挂 `resize` 监听重算；100% 档与原值完全一致，零回归。
2. 矩阵自身选择器两处（进度条 `.breadcrumb .prog i`、图谱 `#optGraph`）按页实况校正。

### 现代化层实施状态（2026-09-12 第五轮 P0 批次·已落地）

- 已实施（index.html 内 modern-layer 样式块，全部特性检测式渐进增强）：
  - 滚动驱动进度条：`animation-timeline: scroll(root block)` 纯 CSS 推进 `.breadcrumb .prog i`；JS 更新器经 `CSS.supports('animation-timeline: scroll()')` 检测自动降级；`prefers-reduced-motion` 守卫。
  - CJK 学术版式：`text-wrap: balance`（题名）/`pretty`（注文）；`overflow-wrap: anywhere`（正文区）。
  - `h3.chapter[id] { scroll-margin-top: 100px }`（锚点跳转预留头部）。
- 联动改造（随现代化层一并落地）：j/k 跳章改用 `scrollIntoView`（替代 c-v 研究中发现不可靠的实时 offsetTop）；抽屉/侧栏双导航"卷链接优先"跟随；`rebuildOffsets` 强制度量加固（现态 no-op，为 content-visibility 复活预留）。
- **2026-09-13 火焰图批复（O-1 已实施；O-2/O-3 已批准待施工）**：O-1 rebuildOffsets 强制度量条件化（80→33ms，滚动期热点消除，17+628 全绿）；O-2 DATA JSON script 化＋Compression Streams 瘦身（4.5→约 1.2MB，需异步初始化重构）；O-3 setupToc/injectAllPlink 拆"Worker 预计算＋主线程套用"（DOM 构建不可入 Worker）。施工顺序：O-2 数据层先行（断言口径不变）→ O-3 → 两套件全绿为准出。字体 base64 方案红线维持。
- 已登记缓办（规格原文《网页技术现代化建议-20260912.md》已归档 changelog.duckdb file_archive，2026-09-13）：content-visibility（三根因已查明的原型修复已在会话验证：跳过态子树 offsetTop 不可靠，需 rebuildOffsets/j/k/抽屉点击三处联动，其中两处已先行改造）、JSON-in-JS→JSON script 标签、Compression Streams 单体瘦身、Blob Worker、自定义元素、SQLite WASM、Popover/Anchor Positioning、View Transitions、dialog 化、Highlight API 搜索、CSP/Trusted Types。
- **2026-10-11 状态刷新（130 批）**：除**自定义元素**与 **SQLite WASM** 外，其余 9 项均已实施或复核完毕（O-2 数据块 gzip 化〔2026-09-13 实施〕；O-3 Blob Worker 与 content-visibility／dialog／VT／CSP 复核／Popover／Highlight 七批〔2026-10-11，`id=2352–2358`〕）。余 2 项经 ykla 批准**裁结**（承 129 §四，130 批落定）：**自定义元素＝维持暂缓（正文成稿期复评）**；**SQLite WASM＝暂缓不实施（单体文件与字体基线红线）**。
