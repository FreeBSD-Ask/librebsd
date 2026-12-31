# 008-21 拟题批记 ftitle-V48-c1-b001（V48 第 1 章）

**批次**：`ftitle-V48-c1-b001`｜**卷**：V48｜**章**：第 1 章｜**题数**：31（保留 0／替换 31）
**来源**：`script/_tmp_title_stage/V48-c1.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V48.1.1.1 | FreeBSD 4.x 内核的分工格局 | Dillon 在 FreeBSD 4.x 的 VM 页面修补与 syncer 观测 | 正文据 2000 年 10 月 26 日 Dillon 的 VM pager 补丁，记他改 vm_page.c、vm_page.h 与 vm_pageout.c 并观测 syncer 冻结系统；旧题未点名 Dillon 与 VM。 |
| V48.1.1.2 | 子系统改造经验的积累 | Dillon 的 VM 修补：减法改造与自造场景验证 | 正文从同一 VM pager 补丁读出三条减法意图及 MAP_NOSYNC 约 1GB 脏页自测，归为造场景、定路径、划边界；旧题只泛称经验积累，未点方法内容。 |
| V48.1.1.3 | 单系统映像构想的萌芽 | Dillon 的单系统映像：MESI 前提与整内核转向 | 正文串起 2003 年 7 月 MESI 讨论、2003 年 10 月 UCBerkeley 讲座的 SSI design goals 与 2006 年 9 月整内核接入修正；旧题未点 Dillon 与 MESI 前提。 |
| V48.1.1.4 | 分叉前技术判断的由来 | Dillon 的基座取舍：5.x 过重互斥锁与 4.x 顺推判断 | 正文以 2003 年 7 月 16 日公告的 too heavily mutexed、MESI 的 CRITICAL 判断与 2006 年整内核转向立论；旧题未标明 4.x 与 5.x 的取舍内容。 |
| V48.1.2.1 | 大锁内核的并发状况 | 并发改造的起点：大锁与 legacy SPL 的拆解次序 | 正文据 2000 年 6 月 21 日与 23 日 Dillon 在 freebsd-smp 的发言，记 BSDI mutex 与 legacy SPL 的纠缠及 MP 构建先破后修；旧题未点出 SPL 与次序。 |
| V48.1.2.2 | 网络栈线程化的先行 | YouTube 访谈口述中的轻量内核线程与消息传递 | 本节仅有 L1 级存疑材料：YouTube 访谈口述 DragonFly 轻量内核线程、消息传递与 Hammer 文件系统，正文无更多论证；旧题“网络栈线程化的先行”无材料支撑，降级改拟。 |
| V48.1.3.1 | 分叉目标的自我修正 | 分叉公告到 1.0 公告：DragonFly 定位从接管转为替换 | 正文以 2003 年 7 月 16 日公告的 take over development of the 4.x tree 与 2004 年 7 月 1.0 公告五项自有子系统对照；旧题未点明 DragonFly 定位从接管转为替换。 |
| V48.1.3.2 | 5.x 路线的时间基准 | FreeBSD 5.3 与 5.4 的两则发行公告及其分支意义 | 正文据 2004 年 11 月 6 日 Scott Long 的 5.3-RELEASE 与 2005 年 5 月 9 日 Ken Smith 的 5.4-RELEASE 两则公告立发行坐标；旧题“时间基准”过泛，未点公告与分支意义。 |
| V48.1.3.3 | 并发路线的两种取向 | per-cpu 令牌与 FreeBSD 5.x 细锁的路线分岔 | 正文以 2004 年 2 月 8 日 Dillon 的 per-cpu token 说明、IPI 1 微秒与 99.9% 同步 IPI 数据、MP 锁并入 LWKT 调度器立论；旧题未点令牌与细锁之别。 |
| V48.1.3.4 | 技术分歧的公开记载 | 1.0 公告待办：用户级线程与 ports 体系的短板 | 正文只据 2004 年 7 月 1.0 公告，列用户级线程与 ports、packages 两项最大待办及移出 BGL、VFS 线程化、异步消息系统调用；旧题未点明短板与待办。 |
| V48.1.4.2 | 周年公告的文本构成 | DragonFly 1.0 周年公告的标题、抬头、正文与署名 | 正文逐层拆 1.0 周年公告邮件 1416835 的标题、抬头、正文与集体署名，并分出列表公告与官网 diary 两层史料；旧题未点明四层构成与 diary 分工。 |
| V48.1.4.3 | 周年自述的项目定位 | 周年自述的三重身份：继承者、替换者与改良者 | 正文按 1.0 公告 retain 4.x 的 vaunted stability、replacing major subsystems 与 superior coding model 拆出继承者、替换者、改良者三重身份；旧题未点三重身份。 |
| V48.1.4.4 | 创建初期的工程条目 | 取材、重制与安装器：1.0 公告的三类条目 | 正文据 1.0 公告列三类工程条目：自三家 BSD 取 NEWBUS、BUS_DMA、USB、RCNG，重制构建与发布设施，新系统安装器仍处初期；旧题未点三路并进。 |
| V48.1.5.1 | 1.2 系列的后续补丁 | 1.2.1 补丁三项：ports 构建、X 锁死与 ifconf 泄露 | 正文只据 2005 年 4 月 23 日 1.2.1 公告，三项为 ports .mk、X 锁死与 ifconf() 栈信息泄露，并经 DragonFly-release1_2-supfile 更新；旧题过宽且 SMP 一项无材料。 |
| V48.1.5.2 | 首个发行版的功能限度 | 1.0 的两项权宜：旧 pthreads 模型与 ports 覆写 | 正文据 1.0 公告，1.0 仍用旧 4.x pthreads 模型，第三方软件靠 FreeBSD ports 树加 DragonFly 覆写，公告自评近乎最糟的 hack；旧题未点两项权宜。 |
| V48.1.5.3 | 1.0 与 1.0A 的次序 | 1.0 与 1.0A 的两日之隔：署期与发出日的口径差 | 正文据 1.0 公告署期 12 July 2004、邮件 2004-07-13 发出与 1.0A 公告 2004-07-15 发出，算得两日或三日间隔；旧题仅 5 词且未点署期与发出日口径。 |
| V48.1.5.4 | 镜像补丁的交付手段 | 1.0A 交付：整盘 ISO、xdelta 差量补丁与镜像站 | 正文据 2004 年 7 月 15 日 1.0A 公告，记其修正安装器在非末分区损坏分区表，并以 xdelta 二进制补丁把 1.0 ISO 转 1.0A ISO；旧题未点 xdelta 与整盘 ISO。 |
| V48.1.6.2 | 核心贡献者的长期留存 | DragonFly 仓库提交量前五的贡献者账户 | 正文只有 dragonfly.duckdb.commits.dragonfly 的发现块列出 DPorts Builder 562567 等前五提交量，无活跃区间或留存率，另有路由、locale、IRC 等无关块；旧题无据，降级改拟。 |
| V48.1.7.1 | 分叉成果的技术论点 | 1.0 公告的技术论点：四项基础设施替换与五项构件 | 正文据 1.0 公告的总断言加五项构件：slab 分配器、LWKT、细粒度内核计时器、轻量消息系统与核间 IPI；旧题未点出四项基础设施与五项构件结构。 |
| V48.1.7.2 | 首版稳定性的外部压力 | 首版稳定性自评与 1.0A 修正的落差 | 正文反复申说 1.0 公告的 4.x vaunted stability 与 1.0A 安装器修正的反差，却未引任何外部批评或发行说明原文；旧题“外部压力”缺少材料支撑。 |
| V48.1.8.1 | FreeBSD 基础代码的沿用 | 合于自身模型：自三家 BSD 择取 NEWBUS、USB 与 RCNG | 正文据 1.0 公告 bringing in those pieces from FreeBSD、NetBSD、OpenBSD that fit our model，举 NEWBUS、BUS_DMA、USB、RCNG；旧题只看 FreeBSD 沿用。 |
| V48.1.8.2 | BSD 用户空间的取材 | ports 破损中的兼容优先：新 patch 向旧 -b 语义的让步 | 正文记 2004 年 10 月 1 日 Dillon 就 OpenBSD patch 的 -b 语义与 ports/Mk 冲突，决定让新 patch 向旧语义让步而不改 FreeBSD ports 文件；旧题“取材”过泛。 |
| V48.1.8.3 | 内核自主改造的覆盖面 | 1.0 的自主改造：线程、进程、中断与网络的替换 | 正文据 1.0 公告 replaced nearly all of the core threading、process、interrupt 与 network infrastructure，并自认公告未列未覆盖边界；旧题未点四类核心。 |
| V48.1.9.1 | 安全修复的分支策略 | FreeBSD 安全公告的分支范围：-STABLE 与安全分支 | 正文仅一条 L3 FreeBSD 安全文档块：安全官只向 -STABLE 与各安全分支发布公告，不为 -CURRENT 发布，releng/14.4 对应 14.4-RELEASE-p4；材料为 2026 年文档。 |
| V48.1.9.2 | 通报渠道的邮件载体 | 漏洞通报的邮件分层：安全团队与安全官 PGP 密钥 | 正文仅一条 L3 FreeBSD 安全文档块：基本系统安全问题经邮件报安全团队，需高保密者以安全官 PGP 密钥加密报安全官团队；旧题未点两路分层。 |
| V48.1.9.3 | 安全补丁的随版发布 | FreeBSD 安全分支的补丁版号：releng/14.4 对应 -p4 | 正文仅一条 L3 FreeBSD 安全文档块：每个发行版对应一个安全分支，补丁版以 14.4-RELEASE-p4 之类命名，可按分支与版号逐条复原；旧题未点版号。 |
| V48.1.9.4 | 漏洞信息的公开节奏 | 安全公告的 PGP 签名与 advisories 归档序列 | 正文仅一条 L3 FreeBSD 安全文档块：安全公告恒以安全官 PGP 密钥签名，并连同补丁归档于 security.FreeBSD.org 的 advisories 与 patches 子目录；旧题过泛。 |
| V48.1.10.1 | 编译器默认值的更替 | CCVER 通道：两代 GCC 并存与默认值逐步迁移 | 正文据 2004 年 1 月 20 日 Dillon 与 1 月 23 日 Joerg 的讨论：gcc2、gcc3 并存，GCCVER 改名 CCVER，objformat 包装器承担切换；旧题未点 CCVER 通道。 |
| V48.1.10.4 | 源码树的版本管理 | Bug 2315：新注册用户 Reporter 权限的缺位 | 正文仅一条 L3 块：2012 年 2 月 26 日 Alex Hornung 报 Bug 2315，新注册用户拿不到 reporter 权限、须管理员手动加组；旧题“源码树的版本管理”与材料无关。 |
| V48.1.12.1 | 比较窗口的时间基准 | Hsu 的 TCP 慢启动补丁：snd_ssthresh 比较替换 snd_nxt | 正文仅一条 L4 块：2005 年 3 月 14 日 Hsu 给出 tcp_input.c 与 tcp_output.c 补丁，以临时变量保存 snd_ssthresh 替代 snd_nxt 比较，避免慢启动误发 panic；旧题无据。 |
| V48.1.12.3 | SACK 与千兆网性能调优 | 创建期的两条硬件报告：HP DL140 的 BTX halted 与 RealTek 8169S | 正文仅两条 L4 硬件块：Urmas Lett 的 HP DL140 上 DragonFly 报 BTX halted，与 2005 年 12 月 22 日 Tomaž Borštnar 报 RealTek 8169S 不被 re(4) 识别；旧题无据。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：12—20，均值 15.9
- 8—12 字 1/31（3.2%）；≥15 字 21/31（67.7%）；冒号副题 23/31；含“的” 26/31（83.9%）
