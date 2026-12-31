# 008-21 拟题批记 ftitle-V34-c1-b001（V34 第 1 章）

**批次**：`ftitle-V34-c1-b001`｜**卷**：V34｜**章**：第 1 章｜**题数**：42（保留 0／替换 42）
**来源**：`script/_tmp_title_stage/V34-c1.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V34.1.1.1 | “类 UNIX”称谓的两个所指 | UNIX-like 称谓在 Open Group 商标指南中的划界 | 块面 CL-RM-495474 载 Open Group 商标指南把 UNIX-like 列为错误写法，CL-RM-495473 载两义以 1980 年代 POSIX 与单一 UNIX 规范为历史根源。 |
| V34.1.1.2 | UNIX 商标归属与技术传统的分界 | UNIX 商标的正式认证与 1995 年起的 Linux 发行版 | 块面 CL-RM-495475 与 CL-RM-495476 载 Open Group 经认证程序发放商标许可，1995 年起的正式认证连一个 Linux 发行版也已取得，商标与代码血统不可互证。 |
| V34.1.1.3 | 外观相似与代码同源的判别 | 二进制兼容计划放弃与接口观感的相似 | 块面 CL-RM-495481 与 CL-RM-495482 载二进制兼容计划因差异扩大而放弃、系统仍很像，作者在 RELNOTES-0.01 自述架构取向与接口观感的分野。 |
| V34.1.1.4 | 标准符合性作为类 UNIX 判据 | EPERM 与 EACCES 的取舍：BSD 与 Linux 的 errno 对齐 | 块面载 2024 年 1 月 Theo de Raadt 在 mseal 串中主张以 EPERM 取代 EACCES 促成 BSD 与 Linux 对齐，另载 XSAVE 转储与 NT_X86_XSTATE 布局一致的跨系统 ABI 互操作。 |
| V34.1.1.5 | 类 UNIX 系统的共同技术基础 | FreeBSD 上 syslog fd 竞争场景的非典型性 | 块面载 2020 年 6 月 Kyle Evans 在 open 补丁 v5 的 close_range 串中称该 syslog fd 竞争场景在 FreeBSD 上看似无害且非常规，构成跨系统语义对照。 |
| V34.1.1.6 | 命名歧义与系统归属之争 | 双向检验的早期标本与 freebsd-hackers 的来源之争 | 块面载 Julian Elischer 1996 年 1 月 17 日在 freebsd-hackers 主动更正 Linux 网络源自 BSD 的假声明，双向检验以其为最早完备标本。 |
| V34.1.2.1 | 系统调用接口的稳定边界 | MAP_EXCL 的同名复用：FreeBSD 与 Linux 的实现差异 | 块面载 2017 年 12 月 MAP_FIXED_SAFE 补丁串中 Edward Napierala 引 FreeBSD mmap(2) 手册提议 MAP_EXCL 命名，Michal Hocko 以 Linux 实现不同拒绝同名复用但承认 FreeBSD 先行语义。 |
| V34.1.2.2 | 命令解释器与工具链的接口约定 | GPL 代码移植 FreeBSD 的 BSD 许可重写主张 | 块面载 2024 年 Cy Schubert 称 GPL 代码移植 FreeBSD 不是好主意而以 BSD 许可重写可行，另载 2015 年 Thiago Macieira 确认 FreeBSD pdfork() 正是 Linux CLONE_FD 所需模板。 |
| V34.1.2.3 | 独立实现中的接口复刻路径 | FreeBSD i8042 驱动作为 Linux 2.6 故障定位基准 | 块面载 2005 年 1 月 Dmitry Torokhov 称曾查看 FreeBSD 代码，把其 i8042 访问延迟实现作为 Linux 2.6 输入子系统故障定位的对照基准。 |
| V34.1.2.4 | 净室重写与源码隔离的纪律 | 净室纪律的公开描述与人员隔离 | 块面 CL-RM-495483 与 CL-RM-495484 载净室只给已公开描述、让人从零重写、报酬仅署名，且方法先经内部辩论与核验才获发布许可。 |
| V34.1.2.5 | 接口兼容与二进制兼容的落差 | Linux 2038 兼容治理：NetBSD 与 OpenBSD 的 time_t ABI 破例 | 块面载 2014 年 5 月 Andy Lutomirski 以 CONFIG_COMPAT_VDSO 追问 Linux 兼容治理规则，John Stultz 援引的 NetBSD 与 OpenBSD time_t ABI 破例被纳入 2038 议程。 |
| V34.1.2.6 | 移植层对接口传统的延续 | coda.h 共享障碍与 FreeBSD 和 Linux 的 include 差异 | 块面载 2001 年 Jan Harkes 回复 Alan Cox 称同一份 coda.h 同时用于 FreeBSD 内核构建 Coda 模块，Linux 与 FreeBSD 内核的 include 与 typedef 要求不同，故主张在 arch/uml/Makefile 加 -D__linux__。 |
| V34.1.3.1 | AT&T 版权声明在源码中的分布 | OpenBSD iwlwifi 参考文档版权声明行的移除 | 块面载 2016 年 5 月 Stefan Sperling 移除 OpenBSD 中基于 Linux iwlwifi 作为参考文档的版权声明行，另载 2003 年 1 月 Bill Studenmund 在 lkml 的来源陈述。 |
| V34.1.3.2 | 系统调用接口的命名对照 | strlcpy 内核版本与 OpenBSD 版本的语义分歧 | 块面载 2003 年 7 月 Petr Vandrovec 在 strlcpy 转换串中指出内核 strlcpy 与 OpenBSD 版本语义不同，OpenBSD 版本最多复制 size-1 个字符。 |
| V34.1.3.3 | 头文件与结构体定义的异同 | FreeBSD aic7xxx 维护者的 Linux 端口：SRC、RPM 与 DUD | 块面载 2004 年 2 月 FreeBSD aic7xxx 驱动维护者 Justin T. Gibbs 在 LKML 称 6.3.3 版已修正该缺陷，并给出 people.FreeBSD.org/~gibbs/linux/ 下 SRC、RPM、DUD 三个 Linux 端口链接。 |
| V34.1.3.4 | 汇编语法与编译工具的来源 | DRM 代码库的 FreeBSD 支持与抽象层时序 | 块面载 2004 年 Keith Whitwell 回应 Arjan van de Ven 对 DRM 代码库 BSD 支持的批评，澄清多数抽象层早于 FreeBSD 支持加入，因果被混淆。 |
| V34.1.3.5 | 许可证条款划定的代码边界 | Tim Bird 的 SPDX 补丁：TIPC 许可来源的 BSD-3-Clause 依据 | 块面载 2026 年 Tim Bird 在 SPDX 标识行补丁串中反驳 TIPC 原许可仅为 GPL-2.0 之说，称 2006 年 1 月以 BSD-3-Clause 引入并在 commit 9ea1fd3c1a15 追加 GPL 备选条款。 |
| V34.1.3.6 | 无直接代码关联的取证空白 | NIST SP 800-86 的两种说法逐一考虑与报告要求 | 块面 CL-RM-495494 载 NIST SP 800-86 规定信息不完整时可能给不出确定解释，若有两种以上合理说法报告须逐一考虑，缺证不得补推。 |
| V34.1.4.1 | 套接字接口在两侧的实现差异 | 套接字选项的数值对齐：Kegel 的符号名统一 | 块面载 Kegel 2001 年对比两侧 tcp.h 中 TCP_NOPUSH 与 TCP_CORK 同义异值并提议统一符号名与数值，题面取此数值对齐。 |
| V34.1.4.2 | 终端驱动与 termios 的沿用范围 | FreeBSD 与 Linux 伪终端 read 的返回值对照 | 块面载 Schouten 2009 年报告伪终端 read 在 Solaris、Mac OS X 与 FreeBSD 返回 0 而 Linux 返回 EIO，题面取两侧返回值对照。 |
| V34.1.4.3 | 网络协议栈的独立编写证据 | Linux UFS 驱动因 BSD 变体繁多而只读化 | 块面载 Henriques 称 each BSD has its own thing 致 Linux UFS 驱动只读化，题面取 BSD 变体繁多与只读化的因果。 |
| V34.1.4.4 | 文件系统布局的相似性辨析 | Souhlal 对 softupdates 将被弃用说的回应 | 块面载 Souhlal 2006 年反驳 FreeBSD 将弃用 softupdates 之说并称并行保留，题面取此反驳。 |
| V34.1.4.5 | BSD 许可证代码流入 Linux 的实例 | Garzik 指向 FreeBSD ata-promise.c 的 SX4000 驱动 | 块面载 Garzik 2009 年指向 FreeBSD ata-promise.c 供 SX4000 驱动参考，题面取此源码指向。 |
| V34.1.4.6 | 共同技术传统与代码借用的分野 | ath5k 调试宏取自 FreeBSD HAL 的改良移植 | 块面载 Chadd 称 ath5k 调试宏源自 FreeBSD HAL 并改良移植，题面取此来源与改良。 |
| V34.1.5.1 | Linux 0.01 源码的目录构成 | UFS 驱动维护者申请：跨 FreeBSD、NetBSD 与 OpenBSD 的磁盘读取 | 块面载 2026 年 UFS 维护者申请定位为读取 FreeBSD、NetBSD、OpenBSD 与 Solaris 磁盘，题面取跨四系统的磁盘读取。 |
| V34.1.5.2 | Minix 环境下开发的具体含义 | v4l2-common.h 双许可为 GPL 与 BSD 以同步 OpenBSD | 块面载 Linux 上游将 v4l2-common.h 双许可为 GPL 与 BSD 以便 OpenBSD 同步，题面取此双许可让步。 |
| V34.1.5.3 | 文件系统兼容的取舍与代价 | ZFS 许可冲突下的系统转向 | 块面载 Schickbauer 2019 年在 ZFS 相关串中称宁可转向 FreeBSD 也不换文件系统，题面取此系统转向。 |
| V34.1.5.4 | 宏内核与微内核的路线差异 | OpenBSD strlcpy 在 Linux 内核中的引入与移除 | 块面载 strlcpy 由 OpenBSD 引入后被 Linux 采用又由 KSPP 以 strscpy 批量替换，题面取此引入与移除。 |
| V34.1.5.5 | 无 Minix 代码声明的证据地位 | free 与 minix-like：形态自述不等于血统证明 | 块面 CL-RM-495477 载 RELNOTES-0.01 以 free 与 minix-like 自述形态，CL-RM-495478 载作者以 resembles 划开参照与来源，题面取此自述的证据地位。 |
| V34.1.5.6 | 从 Minix 引导的依赖链条 | Landlock 设计灵感所引的 BSD 安全沙箱 | 块面载 Landlock LSM 明言以 FreeBSD Capsicum 与 OpenBSD Pledge 为设计灵感，题面取此设计参照。 |
| V34.1.6.1 | 开发主机与目标平台的错位 | Minix 上的开发环境不等于为 Minix 写代码 | 块面 CL-RM-495480 载在 minix 里做的项目促使其查 POSIX 定义，开发环境不等于为 Minix 写代码。 |
| V34.1.6.2 | 编译工具链的来源与影响 | bpftool 全部文件的 GPL 与 BSD 双授权统一 | 块面载 Kicinski 将 bpftool 全部文件统一为 GPL-2.0-only 或 BSD-2-Clause 双授权，题面取此统一。 |
| V34.1.6.3 | 设计参照的文献形态 | Robert Nagy 维护的 1280 处补丁与 mseal 的 OpenBSD 参照 | 块面载 de Raadt 称 Nagy 维护 1280 处补丁使 Chrome 可在 OpenBSD 运行并以此讨论 mseal，题面取此参照。 |
| V34.1.6.4 | 代码来源的物证要求 | forenfs 补丁的 BSD 派生来源 | 块面载 2008 年 forenfs 补丁为 FreeBSD 派生代码经 GPL 抽象层挂入 Linux 内核，题面取此挂接路径。 |
| V34.1.6.5 | 三类关系的混同与澄清 | 设计评价不构成来源主张：Tanenbaum 的两类话 | 块面 CL-RM-495493 载 Tanenbaum 亲笔分开不同意 Linux 设计与 Linux 不是其孩子两类话，题面取设计评价不构成来源主张。 |
| V34.1.6.6 | 参照关系在判定中的权重 | 符合同一参照并不说明代码同源 | 块面 CL-RM-495518 载 POSIX.1-2017 socket 标准固定接口而地址族留给实现，题面取同参照不证同源。 |
| V34.1.7.1 | POSIX 标准的接口抽象层 | Drysdale 移植 Capsicum 的 11 个补丁与等效能力框架 | 块面载 Drysdale 2014 年以 11 个补丁移植 Capsicum RFC 并主张 Linux 需等效能力框架，题面取此移植。 |
| V34.1.7.2 | 标准文本与实现之间的空隙 | Smirl 对 ath5k 剥离 BSD 许可再回流的追问 | 块面载 Smirl 2007 年追问 ath5k 自 BSD 导入后被剥离 BSD 许可再回流的合法性，题面取此追问。 |
| V34.1.7.3 | 符合性测试的裁决功能 | IPv6 符合性测试套件对平台的依赖 | 块面 CL-15-1630 载 IPv6 符合性套件对平台有依赖，FreeBSD 可用后转向 Linux 而设备名不同，题面取此平台依赖。 |
| V34.1.7.4 | Linux 对 POSIX 的选择性实现 | fq_codel 的许可来源：BSD 技术流入 Linux 的保留 | 块面载 Taht 指出 Linux 内核 fq_codel 实现本身是 BSD 许可，题面取此许可来源与保留。 |
| V34.1.7.5 | BSD 在标准形成中的参与 | POSIX 1003.1 版本序列与接口实践的陆续进入 | 块面 CL-RM-495519 载 POSIX 1003.1 FAQ 版本序列说明标准持续修订，接口实践可随后续版本进入。 |
| V34.1.7.6 | 标准中介的限度与副作用 | Libc 版本升级方案：NetBSD 2008 年讨论的直接参照 | 块面载 Stultz 2014 年称 NetBSD 开发者 2008 年已讨论同一 Libc 版本升级方案，题面取此直接参照。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：9—18，均值 13.9
- 8—12 字 5/42（11.9%）；≥15 字 13/42（31.0%）；冒号副题 11/42；含“的” 37/42（88.1%）
