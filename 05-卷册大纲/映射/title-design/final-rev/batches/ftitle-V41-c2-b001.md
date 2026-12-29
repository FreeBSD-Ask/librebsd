# 008-21 拟题批记 ftitle-V41-c2-b001（V41 第 2 章）

**批次**：`ftitle-V41-c2-b001`｜**卷**：V41｜**章**：第 2 章｜**题数**：35（保留 19／替换 16）
**来源**：`script/_tmp_title_stage/V41-c2.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V41.2.1.3 | VAX 地址空间限制下的内存管理适配 | VAX 分页虚存与 64K 传输上限的适配 | 正文以 4.4BSD 前 VAX 分页虚存迁 Mach VM 方可优化、pr 49517 的 NCR5380 受 MAXPHYS 64K 上限为据；旧题的地址空间限制偏虚。 |
| V41.2.1.5 | 按维护者熟悉度分派的四平台并行 | 非 i386 架构盘点与 SPARC 维护者自荐 | 正文只列 1995 年 Graichen 盘点 i386 与 sparc 状态、1994 年 Kranenburg 自认 SPARC 维护者，四平台无据；旧题不成立。 |
| V41.2.2.2 | MIPS 支持缘何转向评估板？ | MIPS 评估板转向：24K 核与 QEMU 的 Malta 平台 | 正文引 2009 年 AR71xx 征询举 RouterStation-Pro 零售易得、2008 年 24K 核补丁与 Malta 默认核；旧题为设问式，改拟评估板转向。 |
| V41.2.3.2 | TURBOchannel 设备覆盖与 Alpha 工作站可用性 | TGA 与 ZLXp-E2 图形驱动在 AlphaStation 上的进展 | 正文仅 1998 年 1 月 Thorpe 四条邮件，谈 TGA 的 Bt463 手册、AlphaStation 200 测试与 ZLXp-E2 panic 修复；旧题覆盖过宽。 |
| V41.2.3.3 | 工作站架构的维护层级下调 | Alpha 芯片停产与 Alpha XL 的 NT 专供限定 | 正文仅两条 1996 年通报：Peritek 的 21066／21066A 因缺大批量用户停产，Alpha XL 因 SRM 与 NT 专供受限；未及维护层级下调。 |
| V41.2.3.4 | 发行矩阵中列为二级移植的 Alpha | Alpha 商用机型的固件前提与可运行实例 | 正文为 1996 年 Multia、DGC 机器与 Easy Web Server 问答，关键在 OSF 的 PALcode 而非 NT 固件；旧题发行矩阵无据。 |
| V41.2.3.5 | 工作站移植留给后续架构的遗产台账 | 第三方 Alpha 移植意向与引导程序许可 | 正文止两条：1995 年 Parsys 征集 21066 多节点机移植建议，1997 年 Sampson 称 Alpha 引导程序许可宽于 GPL；旧题遗产台账无据。 |
| V41.2.4.5 | 写入层级规则的 ARM 维护责任 | evbarm 的用户配置与 anita、qemu 测试工具 | 正文仅据 evbarm 移植页配置与测试两节：用户配置写 SD 卡 MS-DOS 分区、creds.txt 与 anita、qemu 测试；层级规则无据。 |
| V41.2.5.1 | 64 位 ARM 需求推动的 AArch64 移植 | aarch64 变体：64 位内核、用户态与 compat32 兼容 | 正文两引文均出 evbarm 移植页，只述 aarch64 为 64 位 ARMv8-A、完全 64 位内核与用户态及 compat32；需求推动在正文无证据。 |
| V41.2.5.2 | 集中于网络与存储的服务器设备覆盖 | Alpha 服务器取向与 X 支持投入的争议 | 正文仅 1998 年 1 月 Chris Demetriou 一条自述，否认 NetBSD/alpha 偏重无头服务器并称用户未贡献 X 支持代码；旧题设备覆盖无据。 |
| V41.2.5.4 | 以长期支持版本为主的服务器发行取向 | evbarm 单一内核的 ServerReady 支持与 11.1 发行条目 | 正文引 GENERIC 内核经设备树与 ACPI 支持 ServerReady 硬件及 evbarm-aarch64 11.1、earmv6hf 11.0；长期支持版本无据。 |
| V41.2.5.5 | 含测试套件的 ARM64 一级移植验收基线 | anita 构建测试与 autobuild 发行子目录命名约定 | 正文仅述 creds.txt、useradd 配置、anita 测试构建、qemu 与 autobuild 命名约定；一级移植标准无正文依据。 |
| V41.2.6.1 | 开放指令集与评估板促成的 RISC-V 起步 | RISC-V 移植的起步条件：RV64 与板级 U-Boot | 正文仅述 NetBSD/riscv 定位、port-riscv 订阅、RV64/SV39 变体与多数板须板级 U-Boot；开放指令集之说出自命题，正文未立。 |
| V41.2.6.5 | 复用既有 MI 接口的 RISC-V 移植主体 | 新移植的 MD/MI 接口清单之问与 splraiseipl 入主干 | 正文两条 2002、2005 年 tech-kern 邮件：新移植须实现函数的清单之问与 splraiseipl 由 newlock 分支入主干；未提 RISC-V。 |
| V41.2.7.2 | 随源码树同步的跨架构构建节律 | 每日构建的全配置内核覆盖与 evbarm 磁盘占用 | 正文引 ozaki-r 2018 年 daily builds 全配置提议及 Husemann 报 evbarm 的 OBJDIR 11.4GB；节律为虚称。 |
| V41.2.7.5 | 以响应分层为代价的三层维护模型 | acorn26 降为 Tier III 的公平性争议与用户实况 | 正文引 2009 年移除 uarea 换出时 acorn26 仅余前维护者 bjh21 一人，及移入 Tier III 并不公平、应体面退出；三层模型仅出命题。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |
| V41.2.1.1 | 作为早期发行主力平台的 i386 | 正文据 1995 年 Demetriou 的 i386 快照、磁盘映像与 1.0 安装说明及 1993 年 John Kohl 的 syscall(2) 报告，旧题准确。 |
| V41.2.1.2 | 自 4.3BSD 继承驱动的 68k 工作站 | 正文以 1994 年 Hannum 的 4.4BSD-Lite hp300 变更波及全部 m68k 端口、68040 FPSP 导入为据，旧题点明驱动继承与 68k 工作站。 |
| V41.2.1.4 | sun4 系列移植与总线、MMU 差异 | 正文记 1994 年 Cranor 将 NetBSD/sparc 扩到 sun4、Theo de Raadt 借 SS5 试 sun4m，逐机型适配总线与 MMU；旧题相符。 |
| V41.2.2.1 | PowerPC 移植逐项可溯的既有驱动与工具链 | 正文述源码树内 EGCS 的非对齐访问修补、GCC 3.3.1 切换与 va_list 验证，及 macppc 与 prep 共享代码；旧题点明复用与可溯，贴切。 |
| V41.2.2.3 | 嵌入式移植的板级资源裁剪 | 正文以无 MMU 的 mips32、NOFPU+SOFTFLOAT 询问与 loongson 仅支持 Gdium notebook 的差异为据；旧题裁剪板级资源，贴切。 |
| V41.2.2.4 | 同一驱动跨平台复用的总线抽象 | 正文引 bus_space 大改弄坏 shark 与 Matt Thomas 谈大端须改 bus_space 并保 DMA 字节交换，支撑跨平台复用；旧题准确。 |
| V41.2.2.5 | 以实测硬件名册为准的移植验收 | 正文记 2012 年 BEAGLEBOARDXM 仅能启动安装内核而 SD/MMC 与 USB 未支持、hawkboard 以 USB 挂根，验收按实测名册；旧题贴切。 |
| V41.2.3.1 | 以 LP64 数据模型为前提的 Alpha 移植 | 正文引 1995 年 cgd 的 NetBSD/Alpha 发布公告与数据模型讨论，short 16 位、int 32 位、long 与指针 64 位；旧题准确。 |
| V41.2.4.1 | 以评估板为单位的 ARM 板级切分 | 正文据 NetBSD/evbarm 移植页 evb 即 evaluation boards 的来历与按板列项的支持表，支撑评估板单位切分；旧题准确。 |
| V41.2.4.2 | evbarm 的多变体内核组织 | 正文据 evbarm 移植页 CPU types 一节，earmv6hf、earmv7hf、aarch64 与大端后缀等变体按 CPU 特性划分；旧题通顺保留。 |
| V41.2.4.3 | 固件与引导装载决定的可运行范围 | 正文引 evbarm 移植页：多数板须另写板特定 U-Boot 镜像，UEFI 板例外，单一 GENERIC/GENERIC64 经设备树与 ACPI 引导；旧题切合。 |
| V41.2.4.4 | 通用内核与板级支持的分化程度 | 正文以单一 GENERIC/GENERIC64 内核覆盖多类机器、板特定 U-Boot 镜像与大端测试镜像并存为据，言通用内核与板级支持分化；旧题成立。 |
| V41.2.5.3 | 由架构差异划定的 ARM64 与 ARM 代码交集 | 正文引 earmv7hf 的 ARMv7-A 与 EABI 硬件浮点、evbarm 默认小端及大端镜像用于测试与端序洁净，支撑共享范围之题；保留。 |
| V41.2.6.2 | 扩展指令集在编译与运行期的分别处置 | 正文述 sljit 在九个 ARM 端口按 v5、v7、thumb2 配置指令集的编译期难题，及 armv8 变体需运行期判定；旧题准确完整。 |
| V41.2.6.3 | 止于已实测评估板的板级支持名单 | 正文记 Gumstix Overo Fire 配 Chestnut43 可启动、Pandaboard 因 Cortex-A9 中断支持尚在计划，名单只列实测板；旧题贴切。 |
| V41.2.6.4 | 新兴架构进入矩阵的构建与测试门槛 | 正文引 2006 年 timecounters 分支同步 head 与可测硬件耗尽、2002 年新移植须用 wscons 之说，构建与测试门槛成立；旧题保留。 |
| V41.2.7.1 | 按层级划分的架构维护者职责 | 正文记 port-sun2 的 tier 分层动议与 1995 年 port-alpha 的 maintainer、co-portmaster 名分，层级职责有据；旧题保留。 |
| V41.2.7.3 | 移植分支并入主干的构建与测试要件 | 正文以 2004 年 acx 移植待真机测试才公告、2007 年 x86 PCI 共享补丁试编 GENERIC.MP 与 XEN_DOM0 后询异议为据；旧题要件准确。 |
| V41.2.7.4 | 从生命支持到退役的架构判定流程 | 正文记 2015 年 acorn26 移入 Tier III 并留至 10 月中旬接手窗口、sun2 用户有无之问与可用状态标准；旧题判定流程成立。 |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：9—18，均值 14.1
- 8—12 字 5/35（14.3%）；≥15 字 15/35（42.9%）；冒号副题 3/35；含“的” 30/35（85.7%）
