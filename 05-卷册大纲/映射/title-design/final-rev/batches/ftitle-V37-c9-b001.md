# 008-21 拟题批记 ftitle-V37-c9-b001（V37 第 9 章）

**批次**：`ftitle-V37-c9-b001`｜**卷**：V37｜**章**：第 9 章｜**题数**：45（保留 0／替换 45）
**来源**：`script/_tmp_title_stage/V37-c9.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V37.9.1.1 | UNIX 调试传统的工具链 | 4.3BSD 手册与 savecore：内核数据结构的转储解释 | 块面 CL-RM-504122 记 4.3BSD 手册对运行系统与 savecore 崩溃转储的内核数据结构解释，CL-RM-504121 记 Baldwin 所述 DDB 与 kgdb 两类调试工具，故以手册与 savecore 的转储解释立题。 |
| V37.9.1.2 | printf 调试的局限 | printf 调试、dumpon 配置与核心转储的前置条件 | 块面 CL-RM-504124 记 Jones 所述 printf 调试路径与先配置 dumpon 再进调试器的核心转储前提，CL-RM-504123 记 Johnston 所述 DTrace 免重编译内核的动态问答，故以前置条件与免重编译立题。 |
| V37.9.1.3 | 崩溃转储的分析进路 | 完整、小型与文本三类转储：info、core.txt 与 vmcore 三类文件 | 块面 CL-RM-504126 记 Gwydir 所列完整、小型与文本三类转储及 info、core.txt、vmcore 三类文件，CL-RM-504125 记 panic 后 dumpsys() 写 swap、savecore(8) 写出转储，故以三类转储与三类文件立题。 |
| V37.9.1.4 | 符号表的可读性评估 | kgdb 加载符号与 DDB 合并符号表的来源 | 块面 CL-RM-504127 记 DDB 经内核链接器随模块加载卸载更新合并符号表，CL-RM-504128 记 kgdb 以 add-symbol-file 加载符号且卸载清空全部符号，故以符号加载与合并表更新立题。 |
| V37.9.1.5 | 调试接口的历史层次 | 从 crash(8) 到加密转储的多代叠加调试接口 | 块面 CL-RM-504130 记 Gwydir 所述崩溃转储史自第 6 版 Research UNIX 的 crash(8) 延伸至 FreeBSD 12 的加密转储，CL-RM-504129 记内核调试服务可直用也可经 kgdb 间接使用，故以起点与加密转储立题。 |
| V37.9.2.1 | ktrace 的系统调用记录 | ktrace 对进程的启用与禁用：选定操作的事件记录 | 块面 CL-RM-504131 记 ktrace() 对一个或多个进程启用或禁用选定操作的跟踪，CL-RM-504132 记 KTRFAC_SYSCALL 由 unix_syscall() 调 ktrsyscall() 写出记录，故以启用禁用与记录写出立题。 |
| V37.9.2.2 | truss 的实时观察 | truss 的实时输出与 ktrace、kdump 的批处理两路 | 块面 CL-RM-504133 记 FreeBSD 7.0 发行说明所述 truss(1) 弃 procfs(5) 改用 ptrace(2)，CL-RM-504134 记 ktrace.out 落盘与 kdump 可读显示，故以实时打印与批处理两路立题。 |
| V37.9.2.3 | 跟踪缓冲的开关项 | 启用、禁用与停止三种 ops 取值：ktrace() 的开关粒度 | 块面 CL-RM-504135 记 Singh 所列 KTROP_SET、KTROP_CLEAR 与 KTROP_CLEARFILE 三种 ops 取值，CL-RM-504136 记 KTRFAC_INHERIT 使 fork() 子进程继承 p_traceflag，故以开关取值与继承立题。 |
| V37.9.2.4 | 调用参数的解读法 | ktr_syscall 的系统调用号、参数个数与 64 位参数数组 | 块面 CL-RM-504137 记 ktr_syscall 记录含系统调用号、参数个数与保存 64 位参数的数组，CL-RM-504138 记 read 大小在 Linux arg2 与 FreeBSD DTrace args[3] 的取值差异，故以参数还原与翻译立题。 |
| V37.9.2.5 | 性能开销的测量法 | 跟踪复杂工作负载的开销：可测、显著而未必过高的结论 | 块面 CL-RM-504140 记 Piotrowski 总结跟踪复杂工作负载的开销可测且显著但未必过高，CL-RM-504139 记两台同配置 amd64 服务器分别运行 FreeBSD 13.1 与 Ubuntu 20.04 的基准，故以开销结论与双服务器对照立题。 |
| V37.9.3.1 | DTrace 的动态插桩 | DTrace/MIPS 在 Octeon 板上的 927 项测试与四 provider 缺口 | 块面 CL-RM-020217 记 Tymoshenko 2012 年 3 月 1 日就 DTrace/MIPS 移植所述 Octeon 板 927 项测试过 853 败 74 与四 provider 未实现，故以移植测试与缺口立题。 |
| V37.9.3.2 | 探针与提供者的构型 | 探针的使能控制块与 provider 的跟踪点集合 | 块面 CL-RM-504141 记 Cantrill 等所述探针启用时创建使能控制块并与探针关联，CL-RM-504142 记 Anderson 等所述 provider 为收集一组跟踪点的 DTrace 代码并可借 D 语言过滤统计，故以控制块与跟踪点集合立题。 |
| V37.9.3.3 | 脚本语言的执行面 | provider、module、function 与 name：探针描述的四段格式 | 块面 CL-RM-504143 记 Cantrill 等所述探针子句由探针描述、谓词与动作语句构成且描述采用 provider、module、function 与 name 四段，CL-RM-504144 记 DIF 在探针触发上下文中的模拟须绝对安全，故以描述格式与安全模拟立题。 |
| V37.9.3.4 | 内核态追踪的安全 | DIF 载入内核时的操作码、寄存器与引用检查 | 块面 CL-RM-504146 记 Cantrill 等所述 DIF 载入内核时对操作码、保留位、寄存器、字符串与变量引用的检查，CL-RM-504145 记 DTrace 以统一且绝对安全的方式插桩用户级与内核级软件，故以载入期检查立题。 |
| V37.9.3.5 | DTrace 的移植历史 | Sun 的 Solaris 到 FreeBSD：2008 年移植后的各自维护 | 块面 CL-RM-504147 记 Anderson 等所述 DTrace 由 Sun 为 Solaris 开发、2008 年移植 FreeBSD 后各自维护并有交叉补丁，CL-RM-504148 记 OpenDTrace 推进 DIF、DOF、CTF 规范并支持 JIT 与净室重实现，故以移植与规范推进立题。 |
| V37.9.4.1 | PMC 的低开销事件采集 | hwpmc(4) MIPS 重构：CPU 描述结构与计数器读写函数 | 块面 CL-RM-020229 记 Tymoshenko 2012 年 3 月 18 日提交的 hwpmc(4) MIPS 重构所述 CPU 描述结构、计数器宽度与读写函数抽象及 PMC 钩子移入 cpu_intr，故以重构抽象与中断钩子立题。 |
| V37.9.4.2 | pmcstat 的采样模式 | x86 上 NMI 驱动的 PMC 溢出中断采样 | 块面 CL-RM-504150 记 Koshy 所述传统统计剖析依赖时钟 tick、需专门编译二进制且不能剖析内核临界区，CL-RM-504149 记 PmcTools 在 PMC 溢出时以 x86 NMI 驱动采样，故以溢出中断与 NMI 采样立题。 |
| V37.9.4.3 | 性能事件的分类表 | pmccontrol -L 的 194 种可计数事件与溢出中断日志 | 块面 CL-RM-504152 记 Neville-Neil 所述 pmccontrol -L 列出可计数事件且其主机有 194 种，CL-RM-504151 记事件可被计数或在计数器达设定值时中断并记日志，故以事件列举与两种用法立题。 |
| V37.9.4.4 | 计数器复用的调度 | 进程作用域 PMC 在各 CPU 上预留整行计数器 | 块面 CL-RM-504154 记 Neville-Neil 所述四个固定类型事件同时计数时工具报错且不计数，CL-RM-504153 记 Koshy 所述进程作用域 PMC 在各 CPU 上预留整行 PMC，故以整行预留与寄存器类型约束立题。 |
| V37.9.4.5 | 性能数据的校准法 | 常规剖析与 PmcTools 的开销、采样依据与临界区比较 | 块面 CL-RM-504199 记 Koshy 以对照表比较常规剖析与 PmcTools 的开销、采样依据与临界区支持，CL-RM-504200 记 Piotrowski 讲稿的基准检查清单，故以对照表与检查清单立题。 |
| V37.9.5.1 | ddb-内核内建调试器 | gdb 与 kgdb 的分工：2010 年 9 月内核调试工具往返 | 块面 CL-RM-142871 记 2010 年 9 月 16 日 Patrick Mahan 与 John Baldwin 在 freebsd-hackers 上就 gdb 与 kgdb 分工的往返，故以工具分工与往返立题。 |
| V37.9.5.2 | kgdb 的远程会话 | soekris net4801 上 nanobsd 装置的随机死机与转储缺失 | 块面 CL-RM-142877 记 2010 年 9 月 17 日 Alex Coulson 报告 soekris net4801 上 nanobsd 装置随机死机、不留转储且手工触发因输入输出错误中止，故以死机与转储缺失立题。 |
| V37.9.5.3 | 崩溃现场的保护法 | JUNOS 内核的飞行记录：二进制捕获与 DWARF2 解析器 | 块面 CL-RM-148303 记 2011 年 6 月 13 日 Ewart Tempest 在 JUNOS 的 FreeBSD 内核所开发飞行记录与对更可复用 DWARF2 解析器的询问，故以飞行记录与解析器需求立题。 |
| V37.9.5.4 | 符号加载的路径图 | lldb 从转储读出的 panic 字符串路径与行号 | 块面 CL-RM-504203 记 Jones 所述 panic 字符串含源码路径与行号且 lldb 可从转储读出，CL-RM-504201 记 kgdb 按调试信息路径打开源码并提示源码比可执行文件新，故以路径来源与提示立题。 |
| V37.9.5.5 | 调试器的安全风险 | 串口进入 DDB 的 BREAK_TO_DEBUGGER 与 DDB 编译选项 | 块面 CL-RM-504204 记 Handbook 所述串口进入 DDB 需编译 BREAK_TO_DEBUGGER 与 DDB 选项并提醒误发 BREAK 的危险，CL-RM-504205 记 debug.kdb.enter 非零值作为宿主机 kgdb 连接前置，故以编译选项与误发危险立题。 |
| V37.9.6.1 | 系统性能分析的三层展开 | Seira 报告的 8.1-RELEASE 性能回退：后台 fsck 的干扰 | 块面 CL-RM-147869 载明 Seira 于 2011 年 4 月 1 日报告同硬件升级 8.1-RELEASE 后后台 fsck 拖累 apache 与 mysql 并问及 nice(1) 与 sysctl 抑制，故以该回退与求助立题。 |
| V37.9.6.2 | 瓶颈定位的排除法 | 4.2BSD 瓶颈的日常剖析、跟踪与排除法 | 块面 CL-RM-504208 与 CL-RM-504207 载明 McKusick 等人以 4.2BSD 以来的日常剖析、系统跟踪与基准程序发现并缩小瓶颈，故以剖析、跟踪与排除法立题。 |
| V37.9.6.3 | 基准测试的设计法 | 同硬件 amd64 服务器上的 DTrace 与 eBPF 基准 | 块面 CL-RM-504209 至 CL-RM-504211 载明 Piotrowski 在两台硬件相同的 amd64 服务器上分别配置 FreeBSD 与 Ubuntu 作两次基准且高频事件追踪开销高达 600%，故以该双机基准立题。 |
| V37.9.6.4 | 负载模型的选取法 | 4.2BSD 调优负载取向的转向：真实条件而非模拟 | 块面 CL-RM-504212 载明 McKusick 等人明言不用模拟负载而求真实条件，CL-RM-504213 亦记同一文件系统在不同环境性能不同，故以真实条件对模拟负载的转向立题。 |
| V37.9.6.5 | 性能回归的监测链 | PmcTools 的持续测量与阈值告警 | 块面 CL-RM-504214 与 CL-RM-504215 载明 Koshy 的 PmcTools 要求持续运行的自动化测试套件，FreeBSD Journal 亦记持续集成构建与回归测试集，故以持续测量与阈值告警立题。 |
| V37.9.7.1 | jemalloc 的分配器设计 | jemalloc 的尺寸类与 arena 两级结构 | 块面 CL-RM-504264 与 CL-RM-504265 载明 jemalloc 以尺寸类加 arena 两级组织分配、arena 把 chunk 切分为小分配，故以尺寸类与 arena 两级结构立题。 |
| V37.9.7.2 | 内存碎片的控制法 | jemalloc 外部碎片的约 3% 控制目标 | 块面 CL-RM-504267 与 CL-RM-504268 载明多页 run 把最大小尺寸类外部碎片压到约 3%、线程缓存以增量 GC 与指数衰减冲回 arena，故以外部碎片的约 3% 目标立题。 |
| V37.9.7.3 | 多线程缓存的布局 | 每线程缓存与无锁分配：jemalloc 的锁竞争控制 | 块面 CL-RM-504269 与 CL-RM-504271 载明线程缓存分配无需加锁而 arena 分配须锁、前人多 arena 方案按线程标识哈希永久分配，故以每线程缓存与无锁分配立题。 |
| V37.9.7.4 | 分配统计的可观测性 | malloc_stats_print() 与退出时的详细统计 | 块面 CL-RM-504272 与 CL-RM-504273 载明 jemalloc 在 libc 编译期启用可选代码并指定 P 选项时于退出输出详细统计，且暴露 malloc_stats_print() 供反复调用，故以退出时的统计立题。 |
| V37.9.7.5 | 调优参数的暴露途径 | /etc/malloc.conf 与 MALLOC_OPTIONS 的运行期配置 | 块面 CL-RM-504275 至 CL-RM-504277 载明 FreeBSD 经 /etc/malloc.conf 符号链接、MALLOC_OPTIONS 环境变量与 malloc_options 全局变量在运行期配置分配器，故以该运行期配置立题。 |
| V37.9.8.1 | 文件描述符的极限 | 文件描述符上限的系统级与进程级划分 | 块面 CL-RM-494972 与 CL-RM-494973 载明 kern.maxusers 标定文件描述符上限底盘、RLIMIT_NOFILE 以软硬限额约束单进程，故以系统级与进程级两层划分立题。 |
| V37.9.8.2 | 网络缓冲的容量值 | sendspace 与 recvspace：32K 与 64K 的默认缓冲 | 块面 CL-RM-494974 与 CL-RM-494975 载明 sendspace 与 recvspace 默认发送 32K 与接收 64K、上限经 kern.ipc.maxsockbuf 查得，故以默认缓冲与绝对上限立题。 |
| V37.9.8.3 | 调度参数的调整法 | SCHED_ULE 与 rtprio(2)：编译期与运行期的调度调整 | 块面 CL-RM-495036 与 CL-RM-495037 载明调度器选择是编译期决策且 SCHED_ULE 编入即默认、运行期调整落在 rtprio(2)，故以编译期与运行期两条路径立题。 |
| V37.9.8.4 | 并发连接的压测法 | soacceptqueue 默认 128 与 netstat -m 的 mbuf 统计 | 块面 CL-RM-495038 与 CL-RM-495039 载明 soacceptqueue 默认 128 在重载 web 环境宜上调、netstat -m 读出 mbuf 统计，故以监听队列与 mbuf 两道瓶颈立题。 |
| V37.9.8.5 | 内核调优的限度判定 | 调优限度的边界：nmbclusters 越界与 RLIMIT_SBSIZE 配额 | 块面 CL-RM-495040 与 CL-RM-495041 载明 nmbclusters 任意取高可致启动期崩溃、网络内存按用户以 RLIMIT_SBSIZE 声明上限，故以文档明示的边界与配额立题。 |
| V37.9.9.1 | 动态追踪的路线分流 | DTrace 与 eBPF 平台分流：六个平台与 CDDL 许可 | 块面 CL-RM-504285 至 CL-RM-504287 载明 DTrace 覆盖 FreeBSD、illumos、Linux、macOS、NetBSD 与 Windows 六平台并采用 CDDL 许可、eBPF 仅列 Linux 与 Windows，故以平台分流与许可立题。 |
| V37.9.9.2 | DTrace 与 eBPF 的比照 | DIF 与 eBPF 虚拟机的寻址模式与指令集差异 | 块面 CL-RM-504288 至 CL-RM-504290 载明 DIF 为简单模拟设计且多数指令只操作寄存器、eBPF 为通用 BPF 虚拟机 ISA 带 LLVM 后端而验证器尚未实现，故以两者寻址模式与指令集差异立题。 |
| V37.9.9.3 | perf 工具的位置 | perf_events 之上的 perf 子工具 | 块面 CL-RM-504291 载明 perf 基于 Linux 内核的 perf_events 接口并包含丰富子工具，故以 perf_events 之上的 perf 子工具立题。 |
| V37.9.9.4 | 内核观测的准入政策 | FreeBSD 的 root 专属 DTrace 准入 | 块面 CL-RM-504294 与 CL-RM-504295 载明 FreeBSD 上只有 root 可使用 DTrace 且 /dev/dtrace/dtrace 严格限于 root、DIF 载入时检查操作码与引用有效性，故以 root 专属准入立题。 |
| V37.9.9.5 | 跨系统追踪的移植 | cpc provider 的缺位与探针参数类型的差异 | 块面 CL-RM-504298 载明 Solaris 的 cpc 等 provider 在 FreeBSD 不存在且共有 provider 探针参数类型不同，故以 provider 缺位与探针参数差异立题。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：8—23，均值 14.9
- 8—12 字 9/45（20.0%）；≥15 字 28/45（62.2%）；冒号副题 17/45；含“的” 41/45（91.1%）
