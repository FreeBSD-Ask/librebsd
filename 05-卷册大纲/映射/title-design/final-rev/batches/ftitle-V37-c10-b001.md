# 008-21 拟题批记 ftitle-V37-c10-b001（V37 第 10 章）

**批次**：`ftitle-V37-c10-b001`｜**卷**：V37｜**章**：第 10 章｜**题数**：60（保留 0／替换 60）
**来源**：`script/_tmp_title_stage/V37-c10.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V37.10.1.1 | i386 的 32 位系统基础 | 80386 的系统基础：段页两级转换与中断描述符表 | 块面 CL-RM-502710 载 80386 手册说明先段转换后页转换并以中断描述符表关联服务例程，CL-RM-502709 载 i386 为 32 位多用户且自 13.0 起列 Tier 2，故以手册模型立题。 |
| V37.10.1.2 | 分段与分页的地址构型 | i386 页表页越界的 panic 与 ctld 长度截断 | 块面 CL-RM-134990 载 i386/178565 的 pmap_promote_pde 页表越界 panic，CL-RM-135026 载 ctld 在 i386 上把 64 位长度截断为 32 位，故以两件报告立题。 |
| V37.10.1.3 | 早期硬件的适配列表 | BIOS 的 Memory Hole At 15-16M 选项与 md 设备载入 | 块面 CL-RM-134838 载 Peter Mulholland 回报 i386/113160 的安装启动问题源于 BIOS 的 Memory Hole At 15-16M 选项，故以该选项与 GNATS 记录立题。 |
| V37.10.1.4 | i386 平台的构建默认 | 受支持与构建默认的区别：i386 的四层证据来源 | 块面 CL-RM-502850 载 i386 的 32 位多用户与 Tier 2 定位，CL-RM-502849 载 arch(7) 记 i386 自 1.0 至 14.x，导言又分受支持、平台层级、构建默认与可安装四层，故以区别立题。 |
| V37.10.1.5 | 32 位时代的性能极限 | remko 在两份工单里对 amd64 迁移的劝告 | 块面 CL-RM-134873 载 squid 服务器报 PV 条目吃紧，CL-RM-134899 载 KVA_PAGES=512 下 ZFS 的三吉内存上限，CL-RM-134923 与 CL-RM-134940 载 remko 建议改用 amd64，故以两线立题。 |
| V37.10.2.1 | Alpha 的平台兴衰 | Alpha 列表上的 TurboChannel SCSI 捐赠与 NCR53C94 缺件 | 块面 CL-RM-171551 载 Clemmitt Sigler 捐 3000/300 主机推动 TurboChannel SCSI 支持并指 NCR53C94 缺件，CL-RM-171554 载 PWS 500au 的 BOOTP 广播到达率，故以列表排查立题。 |
| V37.10.2.2 | MIPS 的嵌入式承接 | Ambrose 发起的龙芯 3A 移植与 MIPS64r2 小端之问 | 块面 CL-RM-020233 载 Ambrose 开 Loongson 3A 移植之题，CL-RM-020230 载 MIPS 的 TARGET_ARCH 去 eb 后缀改名，CL-RM-020294 载 EBT5800 的 PCI 总线初始化之误，故以龙芯之题立题。 |
| V37.10.2.3 | SPARC64 的移植前提 | Kris Kennaway 所报 sparc64 的 4362 个包与三周耗时 | 块面 CL-RM-138853 载 Kris Kennaway 报 sparc64 的 4362 个包与三周耗时，CL-RM-138858 载 Marconi HE 卡驱动受 IOMMU 的 32K 映射所限，CL-RM-136852 载 medany 编译要求，故以包构建立题。 |
| V37.10.2.4 | 历史架构的维护开销 | FreeBSD 7.0 发行注记的 alpha 移除与旧分支保留 | 块面 CL-RM-504345 载 FreeBSD 7.0 注记移除 alpha 并保留 RELENG_5 与 RELENG_6，CL-RM-504344 载 MIPS 少维护而迁 RISC-V 后移除，CL-RM-504346 载 i386 起步后的架构扩展，故以移除与保留立题。 |
| V37.10.2.5 | 架构退役的共同模式 | PowerMac 记录：Open Firmware 的 r3 与 ofwcall64.S 的 ABI | 块面 CL-RM-150068 与 CL-RM-150073 载 Mark Millard 追问 PowerMac G5 的 Open Firmware r3 与 ofwcall64.S 的 ABI，CL-RM-150075 载 G4 上 X 退出，故以 PowerMac 记录立题。 |
| V37.10.3.1 | IA-64 的支持决策 | FreeBSD 5.0-RELEASE 公告所载的 ia64 与四个同级架构 | 块面 CL-RM-504347 载 FreeBSD 5.0-RELEASE 公告列出 ia64 与 i386、pc98、alpha、sparc64，CL-RM-504349 载 HP 成为 IA64 主要推动者，CL-RM-504348 载 Intel 定位为 i386 继任者，故以公告名单立题。 |
| V37.10.3.2 | Itanium 架构的移植难度 | IA64 移植的模拟手段与 Yahoo 测试硬件 | 块面 CL-RM-504350 载 IA64 移植大量使用模拟且 Yahoo 提供测试硬件，CL-RM-504351 载 LLVM 的 Itanium 后端因无人维护被移除，故以模拟与硬件立题。 |
| V37.10.3.3 | 指令集差异的移植 | FreeBSD 6.0 注记的 HZ 默认值在 i386 与 ia64 的调整 | 块面 CL-RM-504354 载 6.0 注记把 i386 与 ia64 的默认 HZ 从 100 提高到 1000，CL-RM-504353 载 7.0 移除 ai_addrlen 填充破坏 getaddrinfo ABI，CL-RM-504352 载 Clang 专文论 SPARC 与 IA64 前景，故以 HZ 调整立题。 |
| V37.10.3.4 | 退出前的维护投入 | FreeBSD 9.0 公告的六个架构名单与 ia64 在列 | 块面 CL-RM-504357 载 9.0 公告列出 amd64、i386、ia64、powerpc、powerpc64 与 sparc64，CL-RM-504355 载 7.0 注记 ia64 的 GENERIC 默认启用 SMP，CL-RM-504356 载 uart(4) 入默认内核，故以公告名单立题。 |
| V37.10.3.5 | 架构退出的公告程序 | 架构退出的公告程序：11.0 注记的 ia64 与 r268351 | 块面 CL-RM-504358 载 11.0 注记宣布自 11 起放弃 ia64 支持并附提交号 r268351，CL-RM-504359 载 7.0 注记同法移除 alpha 并说明旧分支保留，故以公告程序立题。 |
| V37.10.4.1 | AMD64 转型的迁移阻力 | amd64 的 64 位多用户与单处理器运行状态 | 块面 CL-RM-204754 载 David O’Brien 确认 amd64 跑在 64 位多用户模式且 SMP 硬件已支持但只以单处理器模式运行，CL-RM-204745 载规范架构符号名应为 __amd64__，故以运行状态立题。 |
| V37.10.4.2 | 兼容层的运行型式 | Mark Kettenis 所记 amd64 上 GDB 6.0 的开箱即用与 --host 配置 | 块面 CL-RM-204760 载 Mark Kettenis 说 GDB 6.0 以 --host=x86_64-freebsd 几乎开箱即用，CL-RM-204758 载 hammer01 的 Fatal trap 9 与未对齐 SSE2 之疑，CL-RM-204746 载 gcl 2.5.3 的 i386 版引导即崩，故以配置与崩溃立题。 |
| V37.10.4.3 | 地址空间的扩展幅度 | Tyan Thunder K8S 2880 上双 Opteron 244 的九十分钟重启 | 块面 CL-RM-204759 载 Tyan Thunder K8S 2880 双 Opteron 244 的六条内存九十分钟重启，CL-RM-204749 载 S2885 与 8G 注册 DDR，CL-RM-204768 载 4G 以上内存寻址的 ATA 控制器之问，故以双 Opteron 重启立题。 |
| V37.10.4.4 | amd64 的构建目标 | amd64 的构建目标：XFree86 补丁与 SMP 测试请求 | 块面 CL-RM-204752 载 Peter Wemm 分 XFree86-4-libraries 与 XFree86-4-server 两路修补 XFree86，CL-RM-204764 载 John Baldwin 请各方测试 mp_maxid 改动，CL-RM-204761 载 nForce3 Pro-150 雷区，故以构建目标立题。 |
| V37.10.4.5 | 32 位程序的迁移道途 | David O’Brien 上传的 amd64 快照与三个镜像 MD5 | 块面 CL-RM-204757 载 David O’Brien 上传 5-20031028-CURRENT-amd64 快照并列 bootonly、disc2、miniinst 三个镜像 MD5，CL-RM-204766 载 AMD 营销迟延致临时采用 x86-64，故以快照立题。 |
| V37.10.5.1 | ARM 移植的工程道途 | Compaq iPAQ 的 SA1110 与 SA110、21285 两个参考平台 | 块面 CL-RM-263817 载 Robert Swindells 提两个参考平台即 Compaq iPAQ 的 SA1110 与 SA110 加 21285，CL-RM-263824 载 ARM7TDMI 无 MMU 无缓存，CL-RM-020218 载 RouterStation Pro 的 NFS 引导之败，故以两个参考平台立题。 |
| V37.10.5.2 | 嵌入式主板的支持名录 | 嵌入式主板的支持名录：MikroTik RB450G 与 RouterBOOT 载入之限 | 块面 CL-RM-020220 与 CL-RM-020224 载 Mallett 揭 RB450G 的 RouterBOOT 载入逾 4MB 之限与 Kelsey 的 MikroTik RB450G 补丁，CL-RM-263819 载 Wind River 式原生支持不可得，故以板级支持立题。 |
| V37.10.5.3 | 交叉编译的配套件 | amd64 上交叉编译 arm64 的 lib32 阶段与 armv7 目标缺失 | 块面 CL-RM-123176 载 Juraj Lutter 在 amd64 上为 arm64 交叉编译 14.0-ALPHA1 时 lib32 阶段缺 armv7 目标，CL-RM-020223 载 Kelsey 的 mmcspi 驱动，故以 lib32 阶段立题。 |
| V37.10.5.4 | 设备树的接入办法 | fdt(4) 的扁平设备树与外部 blob 描述 | 块面 CL-RM-502800 载 fdt(4) 以外部 blob 描述不可自枚举的硬件资源，CL-RM-502801 载 openfirm(4) 以 ioctl 访问设备树且节点为整数 package handle，故以两种设备树接口立题。 |
| V37.10.5.5 | 低功耗场景的对接 | Handbook 所记 acpiconf 的 -s 标志与 1 至 5 号睡眠模式 | 块面 CL-RM-504361 载 Handbook 说明 acpiconf 的 -s 标志与 1 至 5 号睡眠模式，CL-RM-504362 载 11.0 修正 ACPI S3 挂起问题，CL-RM-504360 载第二季度状态报告的 S0ix 支持，故以 acpiconf 立题。 |
| V37.10.6.1 | AArch64 的平台取向 | AArch64 的平台取向：更新缺件与 espressobin 加密 panic | 块面 CL-RM-252381 载 Leif Lindholm 试 aarch64 的 12.0-RELEASE 镜像时 freebsd-update 缺 arm64 的 pub.ssl，CL-RM-271562 载 espressobin 上 geli attach 与 armv8crypto.ko 的 panic 修复仅存于 13，故以更新缺件立题。 |
| V37.10.6.2 | arm64 构建的固件与工具链 | aarch64 主机上 armv7 二进制的 ELF binary type 9 报错 | 块面 CL-RM-271737 载 Kristof Provost 报 aarch64 主机上 armv7 二进制报 ELF binary type 9 not known，CL-RM-252390 载 Clang 7.0.1 的 LookupBucketFor 崩溃，CL-RM-254311 载 stdint.h 冲突，CL-RM-123159 载 MACHINE_ARCH 与 Makefile 比较之异，故以 armv7 二进制报错立题。 |
| V37.10.6.3 | 服务器级 ARM 的对接 | SoftIron OverDrive 1000 上 Using DTB provided by 之后的引导卡住 | 块面 CL-RM-254382 载 Shawn Webb 报 SoftIron OverDrive 1000 的 12-CURRENT 引导卡在 Using DTB provided by 之后，CL-RM-254603 载 RPi3 的 efirtc_probe 数据中止，CL-RM-056327 载 Rock64 的 e.MMC HS400 启动中断，故以 OverDrive 引导卡住立题。 |
| V37.10.6.4 | 多核与缓存的一致性 | 多核与缓存的一致性：atomic(9) 的 acquire 与 release 全序 | 块面 CL-RM-502809 载 atomic(9) 说明 cache-coherent 内存上原子操作全序与 acquire/release 语义，CL-RM-502810 载架构手册记互斥锁由原子保护变量实现，CL-RM-254368 载 Scaleway ThunderX 部署，故以 atomic(9) 立题。 |
| V37.10.6.5 | 平台支持的分级发布 | bhyve 移植所需的 GICv3 开发板与 Thunderx、Marvell 37XX | 块面 CL-RM-254425 载 Emmanuel Vadot 检索设备树后 FreeBSD 能启动的仅 Thunderx 与 Marvell 37XX，CL-RM-254507 载 bob prohaska 比较 Pi3 与 Pi2 的内核字节数，故以 GICv3 开发板立题。 |
| V37.10.7.1 | RISC-V 移植的早期局面 | Ruslan Bukin 的 RISC-V 移植：2016 年 1 月合入源码树 | 块面 CL-RM-504418 载明 Rabson 称项目委托 Ruslan Bukin 移植并于 2016 年 1 月合入源码树，故以委托人、时间与合入立题。 |
| V37.10.7.2 | riscv64 的移植进度 | 用户态 RAM 盘、内核与 BBL 封装的构建链 | 块面 CL-RM-504421 载明讲稿所述构建流程为用户态 RAM 盘、内核与 BBL 封装三段，故以三者构成构建链立题。 |
| V37.10.7.3 | 开放指令集的工程机会 | 7 个构建补丁与 9 个修 bug 补丁：RV64 的 LLVM 起点 | 块面 CL-RM-504424 载明 RV64 的 Clang/LLVM 支持刚起步、构建 FreeBSD 需 7 个补丁及 9 个修 bug 补丁，故以两个补丁数立题。 |
| V37.10.7.4 | 平台碎片化的应对 | Kyua 原生构建与 QEMU 模拟的 5.5 小时夜间测试 | 块面 CL-RM-504428 载明 Kyua 需原生构建、QEMU 的 RISC-V 模拟慢且 20 核 Xeon 夜间测试约 5.5 小时，故以原生构建与夜间测试立题。 |
| V37.10.7.5 | 新架构的生态门槛 | gdbserver 重建与 CompilerRT 浮点模拟的锁死 | 块面 CL-RM-504430 与 CL-RM-504431 载明 gdbserver 缺失待重建、CompilerRT 浮点模拟与编译器缺陷致锁死，故以两项工具链障碍立题。 |
| V37.10.8.1 | ACPI 的电源管理接点 | acpi_ec 的命令重试、轮询短睡与中断回退 | 块面 CL-RM-056796 载明 Gapon 与 Naylor 的 acpi_ec 重写含命令重试、轮询前短睡、定期轮询状态与中断投递失效回退，故以三项改动立题。 |
| V37.10.8.2 | 设备枚举的固件道途 | SCI 极性与 _PRW：Nate Lawson 与 Len Brown 的分歧 | 块面 CL-RM-056804 与 CL-RM-056806 载明 Nate Lawson 与 Len Brown 就 SCI 极性交换意见、挂起恢复中的 _PRW 电源处理，故以二者并立。 |
| V37.10.8.3 | 睡眠状态的切换链 | Cx 状态停在 C2 与 S3 过夜耗电 | 块面 CL-RM-056849 与 CL-RM-056857 载明 Dell Inspiron 8600 的 Cx 状态停在 C2、Sony VGN-A290 在 S3 中过夜耗尽电池，故以两例立题。 |
| V37.10.8.4 | 笔记本支持的短板 | 5.3 发布前的驱动冻结与 asus、panasonic、toshiba 热键脚本的退场 | 块面 CL-RM-056821 与 CL-RM-056885 载明 5.3 发布前不接纳任何新驱动、停收 asus、panasonic、toshiba 机型专用热键脚本，故以发布窗口与脚本退场立题。 |
| V37.10.8.5 | 固件差异的兼容表 | ThinkPad T42 的电源键失效与 IBM T30 双电池的 acpi_cmbat1 告警 | 块面 CL-RM-129412 与 CL-RM-056864 载明 ThinkPad T42 电源键不再关机、IBM T30 双电池的 acpi_cmbat1 持续告警，故以两例立题。 |
| V37.10.9.1 | GPU 驱动的移植状况 | Project Evil：Intel Centrino 的 NDIS 驱动 | 块面 CL-RM-212095 载明 Bill Paul 汇报 Project Evil 使 Intel Centrino 无线网卡 NDIS 驱动正常工作，故以该项目与驱动立题。 |
| V37.10.9.2 | 图形栈的硬件依赖 | NetBSD 代码移植与 i915 补丁的失效 | 块面 CL-RM-414904 与 CL-RM-414898 载明 Iwasaki 的 drm/radeon 补丁移植自 NetBSD、Chadd 称 i915 的 acpi 补丁不解决视频损坏，故以移植与失效并立。 |
| V37.10.9.3 | 无线网卡的驱动供给 | hw.acpi.reset_video 与 VGA_80x60：控制台模式的恢复设错 | 块面 CL-RM-414918 载明设 hw.acpi.reset_video 为 1 后背光恢复而 VGA_80x60 控制台恢复后被设错，故以该开关与控制台设错立题。 |
| V37.10.9.4 | 固件分发的许可限制 | sysutils/hal 的设备类别声明与触摸板探测 | 块面 CL-RM-414971 载明 Jenkins 以 synaptics 与 hal 两处补丁让 Xorg 按 sysctl 与设备路径识别触摸板，故以 hal 的类别声明与探测立题。 |
| V37.10.9.5 | 桌面可用性的差距 | WiFi 栈、DRM 驱动与笔记本 ACPI：桌面体验的三个关键领域 | 块面 CL-RM-504433 载明访谈称桌面体验的关键领域是 WiFi 栈、DRM 驱动的 Linux 兼容性与笔记本 ACPI，故以三者并立。 |
| V37.10.10.1 | 性能比照的负载限定 | 处理器速度控制框架与 hwpmc(4) 的加入 | 块面 CL-RM-504437 与 CL-RM-504436 载明 6.0 新增处理器速度控制框架与 hwpmc(4) 硬件性能监控计数器驱动，故以两项加入立题。 |
| V37.10.10.2 | 功能覆盖的差异项 | LinuxKBI 的 shim 兼容层与 Linux KMS、DRM 驱动 | 块面 CL-RM-504439 载明 LinuxKBI 以一组 shim 兼容层使 Linux KMS 与 DRM 驱动最小改动工作，故以该项目与驱动立题。 |
| V37.10.10.3 | 基准测试的可比性 | 1 vCPU 与 3.5 GB：FreeBSD 13.0 与 Ubuntu 20.04 的 dd 实验 | 块面 CL-RM-504442 载明实验 1 为 1 vCPU、3.5 GB RAM 的虚拟机上 FreeBSD 13.0 与 Ubuntu 20.04 的 dd 对照，故以实验设置立题。 |
| V37.10.10.4 | 竞争压力的技术回应 | 从 OpenBSD 4.8 导入 pf 的 SMP 性能增强 | 块面 CL-RM-504443 载明 DragonFly 项目页称 FreeBSD 从 OpenBSD 4.8 导入 pf 并显著增强其 SMP 性能，故以导入与增强立题。 |
| V37.10.10.5 | 对比叙述的史料限度 | Windows NT 将埋葬 UNIX：Jolitz 演讲与 Unix Review 报道 | 块面 CL-RM-093969 载明 Unix Review 报道 Bill Jolitz 的演讲题为 Windows NT 将埋葬 UNIX，故以该演讲与报道立题。 |
| V37.10.11.1 | Giant 锁的退场 | Giant 的临时性质与细粒度锁的替代 | 块面 CL-RM-504492 与 CL-RM-504493 载明 Baldwin 称 Giant 为 SMPng 过渡期的临时互斥锁、Handbook 称开发者正以细粒度锁替代，故以二者并立。 |
| V37.10.11.2 | MPSAFE VFS 的改造 | debug.mpsafevfs：VFS 栈大部分脱离 Giant 的开关 | 块面 CL-RM-498533 载明 6.0 以细粒度锁使 VFS 栈大部分无需 Giant 并可由 debug.mpsafevfs 关闭，故以该开关立题。 |
| V37.10.11.3 | 旧同步机制的清理 | de(4)、dc(4) 与 debug.mpsafevm 的逐项清理 | 块面 CL-RM-504494、CL-RM-504495 与 CL-RM-504496 载明 de(4)、dc(4) 已 MPSAFE 且 debug.mpsafevm 默认启用，故以三者逐项清理立题。 |
| V37.10.11.4 | 淘汰清单的技术依据 | witness(4) 的 lock order reversal 与控制台输出 | 块面 CL-RM-504499 载明 Baldwin 展示 witness 输出中事件 2 与 3 依次触发时控制台报出 lock order reversal，故以该输出立题。 |
| V37.10.11.5 | 兼容性损失的评价 | struct ifnet 与网络接口 API 改变后的重编译 | 块面 CL-RM-504500 载明 struct ifnet 与网络接口 API 已改变、基本系统之外的驱动需更新并重新编译，故以该变化与重编译立题。 |
| V37.10.12.1 | 6.x 无名贡献者的痕迹 | 55 人到 319 人：1995 至 2002 年的提交者增长 | 块面 CL-RM-504503 与 CL-RM-504505 载明 1995 年 FreeBSD 2.0 有 55 名贡献者、2002 年底 319 人获提交权限，故以两数与增长立题。 |
| V37.10.12.2 | 补丁来源的署名缺失 | GNU grep 的 Fedora 补丁与个人署名的缺席 | 块面 CL-RM-504506 载明 6.0 以 Fedora grep-2.5.1-48 源码包中的补丁改进 GNU grep 而来源无个人署名，故以该补丁与缺席立题。 |
| V37.10.12.3 | 驱动维护的长尾段 | ath(4) 速率控制模块拆分与 ndisgen(8) | 块面 CL-RM-504509 与 CL-RM-504510 载明 6.0 注记称 ath(4) 把发送速率控制算法拆成独立模块、ndisgen(8) 构建内核模块，故以二者立题。 |
| V37.10.12.4 | 贡献统计的偏差值 | author_name 汇总的前十名与 178USA 的损坏字符 | 块面 DEEP_ANALYSIS 前十名按 author_name 汇总并登记 178USA 为损坏字符，故以榜单口径与损坏字符立题。 |
| V37.10.12.5 | 边缘贡献的史料重建 | BSD 相似程序模块与贡献者协调 | 块面 CL-RM-504512 载明 Bauer 与 Pizka 称 BSD 系统有相似的程序模块使贡献者努力更易协调，故以模块与协调立题。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：8—21，均值 14.1
- 8—12 字 14/60（23.3%）；≥15 字 24/60（40.0%）；冒号副题 18/60；含“的” 56/60（93.3%）
