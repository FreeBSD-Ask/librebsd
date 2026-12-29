# 008-21 拟题批记 ftitle-V36-c2-b001（V36 第 2 章）

**批次**：`ftitle-V36-c2-b001`｜**卷**：V36｜**章**：第 2 章｜**题数**：27（保留 0／替换 27）
**来源**：`script/_tmp_title_stage/V36-c2.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V36.2.1.1 | Lite 的可用性以 Novell 声明为前提 | 4.4BSD-Lite 发行条款与 4.4BSD-Encumbered 的 USL 许可 | 块面 CL-RM-497506 载 Novell 祝福 4.4BSD-Lite 无负担，CL-RM-504644 载 1994 年 6 月发行条款与 4.4BSD-Encumbered 仍须 USL 源码许可。 |
| V36.2.1.2 | 重建以不完整 Lite 位重造整个系统 | 不完整 4.4BSD-Lite 位上的整体重造 | 块面 CL-RM-497507 载手册记 re-inventing itself 与 completely new and rather incomplete set of 4.4BSD-Lite bits，重建属整体重造而非补丁替换。 |
| V36.2.1.3 | 和解只要求移除三个文件 | 窄条款与宽后果：和解后的 FreeBSD 开发合并 | 块面 CL-RM-497508 载仅 System V 共享内存与信号量三文件移除，而 many other changes and bug fixes 并入属 huge task。 |
| V36.2.2.1 | 并入工作一直做到 1994 年 11 月 | 过渡到 11 月完成与 12 月 2.0 发行 | 块面 CL-RM-497555 载过渡至 1994 年 11 月完成、12 月发行 2.0，起点为 1994 年 7 月底和解期限。 |
| V36.2.2.2 | 洁净与否按代码来源判定 | BSD 三团体代码基的 4.4BSD-Lite 重启 | 块面 CL-RM-497556 载 2.0.5 的 README 自述 based on 4.4 BSD Lite，CL-RM-504645 载 BSDI、NetBSD、FreeBSD 以 Lite 源码重启代码基并与 CSRG 三年开发重新同步。 |
| V36.2.2.3 | 迁移取舍以可用性为先 | 2.0 边缘粗糙与 2.0.5 的健壮易装 | 块面 CL-RM-497557 载 2.0 为 rough around the edges 而 2.0.5 于 1995 年 6 月 more robust and easier to install，取舍以可用性为先。 |
| V36.2.3.1 | 换基带来内核结构差异而非版本延续 | config 行以 kernel 取代 386bsd 并移除 swap | 块面 CL-RM-497612 载 release/2.0.5 的 LINT config 行内核名改 kernel 并移除 swap 设定，版本戳 1.183 与 1.79 对照。 |
| V36.2.3.2 | MS-DOS 与 unionfs 加入支持面 | LINT 九类文件系统与 MSDOSFS、UNION、KERNFS 的加入 | 块面 CL-RM-497613 载 release/2.0.5 的 LINT 列 KERNFS、LFS、MFS、MSDOSFS、NULLFS、PORTAL、PROCFS、UMAPFS、UNION 九类，LFS、PORTAL、UNION 被标为 buggy。 |
| V36.2.3.3 | 可装载模块自 NetBSD 引入 | 按需装载：root、/usr、/tmp 之外的自动装载 | 块面 CL-RM-497614 载 LINT 注记仅 root、/usr、/tmp 静态编译、其余挂载时自动装载，UFS 族 FFS、MFS、LFS 不能按需装载。 |
| V36.2.4.1 | 拼接原则是把既有开发整体并入 Lite | 2.0.5 所需齐备与全源码在册的整体并入 | 块面 CL-RM-497662 载 2.0.5 发行说明称所需一切齐备且全源码在册，整体并入而非逐件重写。 |
| V36.2.4.2 | 注册范围决定设备与存储可用面 | FFS 或 NFS 强制其一：注册分层下的九类文件系统 | 块面 CL-RM-497663 载 LINT 文件系统选项 FFS/NFS 强制其一、余者可选，九类在册构成注册范围。 |
| V36.2.4.3 | 64 位偏移把存储接口推到新容量尺度 | 大文件系统 64 位偏移与存储接口容量尺度 | 该节正文仅存 THESIS 一句，块面与导言无引文；题面据大文件系统的 64 位偏移与存储接口容量尺度措辞。 |
| V36.2.5.1 | 安装可走磁带、光盘、NFS 与 FTP | 五路安装介质：CDROM、Floppy、磁带与 NFS、FTP | 块面 CL-RM-497679 载 2.0.5 的 INSTALL 目录节列 CDROM、Floppy、DOS 分区、QIC/SCSI 磁带与网络（NFS 与 FTP）五路介质。 |
| V36.2.5.2 | 与其它系统共处需挂载 DOS 分区 | bootmgr 并用禁忌与残留引导选择器故障 | 块面 CL-RM-173681 载 1996 年 1 月 23 日 Dave Muir Sharnoff 称警告只针对无法与其他操作系统共存、还应写明不能与 bootmgr 并用，故障缘于盘上残留旧引导选择器且 LILO 更灵活。 |
| V36.2.5.3 | 引导盘内附排障指南 | 引导软盘内附 Hardware Guide 与 386BSD 发行物先例 | 块面 CL-RM-497680 载 2.0.5 的 INSTALL 记引导软盘内附 Hardware Guide，CL-RM-504646 载 386BSD 发行物含 360K MS-DOS 差异软盘与安装说明、清单及注册表。 |
| V36.2.6.1 | Linux 兼容层自 2.2 起改用 ELF | Linux 兼容层 ELF 切换中 de Raadt 的 PIC 取舍 | 块面 CL-RM-061506 载 de Raadt 讨论 ELF 与 PIC 的关联与取舍及 BSD 二进制格式机制。 |
| V36.2.6.2 | 兼容边界止于系统调用层 | 2.2.2 的 Linux 仿真与共享库、Slackware ports | 块面 CL-RM-497698 载 2.2.2 的 RELNOTES 记 Linux emulation fully functional 含 ELF 支持，共享库与 Slackware 开发环境有 ports；CL-RM-504647 载 Linux 二进制在 FreeBSD 上运行。 |
| V36.2.6.3 | a.out 用到 3.0 才改 ELF | a.out 用到 3.0：格式惯性与并存过渡 | 块面 CL-RM-497699 载 3.0 的 RELNOTES 记默认二进制类型与编译器工具链从 a.out 切换 ELF、旧格式并存；CL-RM-504648 载 a.out 头部与各段构成。 |
| V36.2.7.1 | 2.0 以完整 32 位系统发行 | ABOUT.TXT 的 4.4 BSD Lite 定位与 x86 四厂商 | 块面 CL-RM-497802 载 2.2.2 的 ABOUT.TXT 自述基于 4.4 BSD Lite 面向 Intel、AMD、Cyrix 或 NexGen 的 x86 硬件，并含全部源码。 |
| V36.2.7.2 | 两年工程在 2.0 收束 | ports 从 270 到 750：两年工程量的清单计法 | 块面 CL-RM-497803 载 2.2.2 的 ABOUT.TXT 记逾 750 个 ports（编辑器、编程语言、图形应用），对 2.0.5 逾 270，两年间近三倍增长。 |
| V36.2.7.3 | 去除法律负担后发行节奏自主 | 2.0.5 与 2.2.2 同构自述的全源码在册 | 块面 CL-RM-497804 载 2.0.5 与 2.2.2 同构自述一切齐备、全源码在册与一条命令重编，仅 plus 与 including 措辞有别。 |
| V36.2.8.1 | 和解条款逐层传导到下游发行方 | Net/2 一万八千文件中移除三个与七十个 USL 版权文件 | 块面 CL-RM-497843 载 Net/2 用户受鼓励转用 Lite，CL-RM-504649 载 Networking Release 2 一万八千文件中移除三个、约七十个文件加入 USL 版权且仍可自由再分发。 |
| V36.2.8.2 | 停发 Net-2 产品的期限定在 1994 年 7 月 | 停发 Net/2 产品：1994 年 7 月底的发行约束而非代码约束 | 块面 CL-RM-497844 载手册记项目被给予至 1994 年 7 月底停止发行基于 Net/2 的产品，期限由外部给予。 |
| V36.2.8.3 | 协议允许末份 Net-2 发行即 1.1.5.1 | 协议允许的最后一份 Net/2 发行 1.1.5.1 | 块面 CL-RM-497845 载手册记协议允许期限前一次最后发行，即 FreeBSD 1.1.5.1。 |
| V36.2.9.1 | Linux 2.0 引入 SMP 与多架构支持 | Linux 2.0 的 1996 年 6 月发行与 i386、DEC Alpha 多架构 | 块面 CL-RM-497917 载 1996 年 6 月 Linux 2.0 发行，含 i386 与 DEC Alpha 多架构及 SMP 支持；CL-RM-504650 载 2.0 大内核锁为粗自旋锁、2.2 与 2.4 改用多自旋锁。 |
| V36.2.9.2 | NT 4.0 把图形子系统移入内核态 | NT 4.0 白皮书的 Window Manager 与 GDI 内核态迁移 | 块面 CL-RM-497918 载微软 NT 4.0 白皮书记 Window Manager、GDI 与图形设备驱动移入内核态 Windows NT Executive 系统服务，并以服务器与工作站平台定位。 |
| V36.2.9.3 | Solaris 2.4 以产品名统合 SunOS 5.x | SunOS 5.x 系统软件在 Solaris 2.4 环境中的分层 | 块面 CL-RM-497919 载 1994 年 8 月 Sun 的 Solaris 2.4 Introduction 写明 Solaris 2.4 环境包含 SunOS 5.x 系统软件，为 SVR4 UNIX 版本，过渡指南以 Solaris 1.x 与 2.x 名之。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：10—21，均值 13.6
- 8—12 字 11/27（40.7%）；≥15 字 8/27（29.6%）；冒号副题 7/27；含“的” 19/27（70.4%）
