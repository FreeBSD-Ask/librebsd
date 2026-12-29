# 008-21 拟题批记 ftitle-V26-c2-b001（V26 第 2 章）

**批次**：`ftitle-V26-c2-b001`｜**卷**：V26｜**章**：第 2 章｜**题数**：35（保留 0／替换 35）
**来源**：`script/_tmp_title_stage/V26-c2.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V26.2.1.1 | 专有网络与伯克利内核拼合 | Apollo DOMAIN 的 // 网络层与伯克利内核的拼合 | 正文为 Jim Magee 所述 Apollo 以 // 表示网络层、Gschwind 的批评与 RFS/NFS 之争，旧题未点出 // 网络层与拼合。 |
| V26.2.1.2 | 整包授权的引入方式 | 整包授权的引入方式：Berkeley 成分的整体授权 | 正文为 Peterson 1988 年移植 System V/BSD 设备驱动之问、Apollo 员工 uw 编译成功与 Gutekunst NFS 授权，旧题未点出整体授权。 |
| V26.2.1.3 | 专有网络层的内核外位置 | 专有网络层的内核外位置：分层仿真与 //node 映射 | 正文为 Rick Adams 指 Apollo 系分层仿真、Smelcer 的兼容评价与 Neumerkel 的 mmap //node，旧题未点出 //node 映射。 |
| V26.2.1.4 | 产品线的超预期延续 | 产品线的超预期延续：HP 收购后约两年并入工作站系统部 | 正文为 1989 年 4 月 HP 收购宣布、产品线又撑约两年至 1991 年并入工作站系统部及 barnettb 的锁定批评，旧题未点出两年并入。 |
| V26.2.1.5 | 一手清单缺失下的归属判定 | 一手清单缺失下的归属判定：POSIX 记录与 ISO 8859/1 旁证 | 正文为 IEEE POSIX PAR 把 Apollo 的 Faubel 列为副主席与 ISO 8859/1 采用名单，旧题未点出两类旁证。 |
| V26.2.2.1 | 四阶段与四次换基 | SunOS 四次换基：0.7 的 v7 基到 4.1.4 的 4.3BSD 基 | 正文为 SunOS 年表四段（0.7 v7 基、1.0 4.1BSD、2.0 4.2BSD、4.0 4.3BSD）与 select 语义迁移，旧题未点出四次换基。 |
| V26.2.2.2 | 虚拟文件系统层的并存机制 | 虚拟文件系统层：SunOS 的 VFS 与伯克利的 GVFS 之别 | 正文为 SunOS 4.0 发行说明与 lofs 手册、Torek 称伯克利无 VFS 而将用 GVFS、Harris 述 S5R4 改用 vnodes，旧题未点出 VFS 与 GVFS 之别。 |
| V26.2.2.3 | 网络共享的默认化 | NFS 随系统发售：RFC 1094 规范与 SunOS 2.0 的默认化 | 正文为 Sun 经 RFC 1094 发布 NFS 规范、SunOS 4.0 网络指南及 1988 年 AT&T 新闻稿，旧题未点出随系统发售的默认化。 |
| V26.2.2.4 | 后期版本的系统五成分 | 后期版本的系统五成分：共享内存与 STREAMS 的掺入 | 正文为 Guy Harris 所述 S5 共享内存 3.x 锁定、4.x 不锁与 STREAMS 从端，旧题未点出共享内存与 STREAMS 两处掺入。 |
| V26.2.2.5 | 主线终结与系统五转轨 | 主线终结与系统五转轨：4.1.4 末版与 SVR4 基的 5.x | 正文为 4.1.4 于 1994 年 11 月收尾、SunOS 5.x 换 SVR4 基及 Eggert 的 4.1.4 cc 例证，旧题未点出末版与 5.x。 |
| V26.2.3.1 | 小型机与工作站的双线覆盖 | Ultrix 的双线覆盖：VAX 线与 RISC 线的两类移植税 | 正文为 Hantman 的 VAX 785 安装 Ultrix 1.2 报告与 Barrett 的 DS3100 未对齐数据访问，双线覆盖两类硬件，旧题未点出两类移植税。 |
| V26.2.3.2 | 工具与库的掺入范围 | 工具与库的掺入范围：/bin/sh 与 /bin/sh5 的双轨 | 正文为 Win Treese 所述 Ultrix 保留 BSD 的 /bin/sh 而另存 /bin/sh5 及 Robbins 的二进制兼容性总结，旧题未点出双轨做法。 |
| V26.2.3.3 | 标准与厂商协议的并置 | 标准与厂商协议的并置：DECnet 与 TCP 共享 DEUNA | 正文为 TWG TCP/IP 带 DECnet 与 TCP 共享 DEUNA 的可选模块（L1 存疑）及 Butcher 的 RPC 认证失败，旧题未点出共享 DEUNA。 |
| V26.2.3.4 | 支持期远超发售期 | 支持期远超发售期：4.5 末版后的补丁磁带与年度修正 | 正文为 Rouch 的 Ultrix 3.0 umask 缺陷与 DEC 寄送补丁磁带、SPD 标注 4.5 于 1995 年 11 月，旧题未点出补丁磁带与年度修正。 |
| V26.2.3.5 | 双线并行的测试代价 | 双线并行的测试代价：RISC 与 VAX 两套镜像的发布节奏 | 正文为 4.5 分 RISC 与 VAX 两套镜像并行、Moore 问 5000 为何配 3.1D 与 Schemers 答，旧题未点出两套镜像的发布节奏。 |
| V26.2.4.1 | 共享总线多处理的调度器 | 共享总线多处理的调度器：Symmetry 5000 的 DYNIX/ptx | 正文为 Symmetry 5000 最高 30 颗处理器、DYNIX/ptx 为 System V 与 4.2BSD 混合及 ofiles 移植，旧题未点出 Symmetry 5000。 |
| V26.2.4.2 | 对称多处理的硬件路径 | 对称多处理的硬件路径：mmap 按页映射与 vfork 负载 | 正文为 Bob Beck 否认“把缓冲常驻再映射”而说明 mmap 按页映射、以及 vfork 链制造负载均值的说明，旧题未点出两处内核痕迹。 |
| V26.2.4.3 | 九十年代初的系统五转轨 | 九十年代初的系统五转轨：DYNIX/ptx 2.1 的移植经验 | 正文为 Paul Southworth 把 NetBSD telnetd 移植到 Sequent DYNIX/ptx 2.1 的兼容头经验与 Meissner 的 sh/sh5 双轨评论，旧题未点出移植经验。 |
| V26.2.4.4 | 转轨后的源流重归 | 转轨后的源流重归：手册仍标 4.2 bsd derivative | 正文为 Tim Cook 1991 年 7 月所引 DYNIX kill(1) 手册仍标 4.2 bsd derivative 与 Southworth 的 ptx 之名，旧题未点出标记与实现错位。 |
| V26.2.4.5 | 经验遗产的两类载体 | 经验遗产的两类载体：2 至 12 颗 CPU 与 Balance 21K 卡死 | 正文为 Bill Johnston 1985 年所述 2 至 12 颗 CPU 的对称多处理架构与 Andy Rosen 的六处理器 Balance 21K 卡死报告，旧题未点出两类载体。 |
| V26.2.5.1 | 实时与分时的同内核并存 | 实时与分时的同内核并存：Concentrix 的 FX/2800 系列 | 正文为 Peter Dufault 所述 Alliant FX/2800 上的 Concentrix 实时工作与 Spencer 的无界等待驱动，旧题未点出 Concentrix 与 FX/2800。 |
| V26.2.5.2 | 条带化文件系统的首例 | 条带化文件系统的首例：Convex、Alliant 与 Cray 的实测 | 正文为 charisse 的条带化界说、Bernholdt 汇总四家实测与 Truesdell 的 20 GB 系统，旧题未点出三家实测。 |
| V26.2.5.3 | 向量机体系结构的约束 | 向量机体系结构的约束：Alliant 的向量并发编译器 | 正文为 Martin Lewitt 1989 年所述向量并发编译器优化与 Mike Muuss 1986 年对 FX/8 的评价，旧题未点出向量并发编译器。 |
| V26.2.5.4 | 退出与并购的关联 | 退出与并购的关联：Alliant 1992 年第十一章破产 | 正文为 Bloomberg 公司档案所记 1992 年 5 月申请第十一章破产保护与 Gruner 访谈，旧题未点出 1992 年破产。 |
| V26.2.5.5 | 首创技术的论文传播 | 首创技术的论文传播：Disk Striping 论文与 4.3BSD 条带驱动 | 正文为 Bill Wyatt 1986 年书目（Salem 与 Garcia-Molina 的 Disk Striping）与 Don Speck 1988 年 4.3BSD 条带伪设备驱动，旧题未点出论文与驱动。 |
| V26.2.6.1 | 微内核加服务层的商用 | 微内核加服务层的商用：MachTen 的 4.3BSD 跑在 Mach 2.5 | 正文为 Tenon 所述 MachTen 是 4.3BSD 跑在 Mach 2.5 内核之上（含 NFS、TCP/IP 与 Reno 增强）及 Kempf 1994 年答复，旧题未点出 Mach 2.5 与 4.3BSD。 |
| V26.2.6.2 | 应用内虚拟机的适配规避 | 应用内虚拟机的适配规避：MacOS 上的一个应用窗口 | 正文为 Vince Del Vecchio 对 Tenon UNIX 是否即 MachTen 的询问与 MachTen 作为 MacOS 应用运行的形态，旧题未点出应用窗口。 |
| V26.2.6.3 | 变种与分叉之间的移植 | 变种与分叉之间的移植：Acorn RISC iX 的按页压缩 | 正文为 Mark Taunton 所述 Acorn RISC iX 的 squeeze 按页压缩与内核解压及 Roger 的 gcc 评论，旧题未点出 Acorn RISC iX 与按页压缩。 |
| V26.2.6.4 | 两条路线的寿命落差 | 两条路线的寿命落差：MachTen 的 595 美元与 A/UX | 正文为 Lau-Kee 所述 MachTen 2 用户授权 595 美元与 A/UX 推广部门离职之说、Kullmann 的公开反驳，旧题未点出 595 美元与 A/UX。 |
| V26.2.6.5 | 性能与兼容的双重代价 | 性能与兼容的双重代价：Perl 编译六小时与 MacOS 文件系统 | 正文为 Simon 的 MachTen 局限详评、Southworth 的 Perl 4.035 编译六小时批评与 Bubba 评论，旧题未点出 Perl 编译与 MacOS 文件系统。 |
| V26.2.7.1 | 三源成分的混合结构 | 三源成分的混合结构：OSF/1 的 Mach 内核与伯克利、SVR4 | 正文为 Morse 所述 Ultrix 将改以 OSF/1 的 Mach 内核、Avolio 的官方口径澄清与 Meyer 转述，旧题未点出三源成分。 |
| V26.2.7.2 | 内核替换程度的三档 | 内核替换程度的三档：OSF/1 高级开发套件的 Mach 内核 | 正文为 DEC 的 Haxby 所述 OSF/1 源码许可与 Kittredge 转发的 OSF/1 高级开发套件公告，旧题未点出 Mach 内核与三档。 |
| V26.2.7.3 | 内核主体自建与否 | 内核主体自建与否：Mach 2.5 微内核与 BSD Reno 之辨 | 正文为 Patience 称 OSF/1 是 Mach 2.5 与 BSD 4.4 整合、Dunn 纠正 Mach 2.5 非微内核且所融为 Reno，旧题未点出 Mach 2.5 与 Reno 之辨。 |
| V26.2.7.4 | 共享子系统的归属难题 | 共享子系统的归属难题：1.0 发布 1990 年 12 月 7 日 | 正文为 Patience 以开发团队成员身份回应 OSF/1 1.0 于 1990 年 12 月 7 日发布及 Dunn 的纠正，旧题未点出发布时点与归属难题。 |
| V26.2.7.5 | 厂商文档的史料边界 | 厂商文档的史料边界：OSF 研讨会公告与文档可得性 | 正文为 OSF 官方研讨会公告（Motif、OSF/1、DCE）与 Larry Allen 所述文档无须源码许可即可获得，旧题未点出文档可得性与史料边界。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：12—24，均值 17.6
- 8—12 字 1/35（2.9%）；≥15 字 32/35（91.4%）；冒号副题 34/35；含“的” 34/35（97.1%）
