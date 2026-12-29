# 008-21 拟题批记 ftitle-V37-c14-b001（V37 第 14 章）

**批次**：`ftitle-V37-c14-b001`｜**卷**：V37｜**章**：第 14 章｜**题数**：35（保留 0／替换 35）
**来源**：`script/_tmp_title_stage/V37-c14.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V37.14.1.1 | 协议栈的邮件线索 | SLIP 线路 TCP 会话失效的边界判定 | 块面 CL-RM-503691 与 CL-RM-503692 载 1995 年 3 月 18 日 Gibbs 报告经 SLIP 连接 FreeBSD 时 TCP 会话无响应、同网段以太网正常，故以该边界判定立题。 |
| V37.14.1.2 | 性能问题的分布表 | 2.2.6-RELEASE 与 NetWare 的缓存吞吐对比 | 块面 CL-RM-505623 载 1998 年 7 月 17 日 Mark Powell 同硬件对比 2.2.6-RELEASE 与 NetWare 缓存吞吐，CL-RM-505622 载 1996 年 1 月 John Birrell 的 BASE2 丢包，故以吞吐与丢包立题。 |
| V37.14.1.3 | 带宽约束的记录册 | Dennis 的专线不开 LCP echo 主张 | 块面 CL-RM-505625 载 1995 年 12 月 Dennis 主张专线不开 PPP 的 LCP echo，CL-RM-505624 载 1996 年 4 月 Sergio Lenzi 的 56kbps 专线配置，故以两者立题。 |
| V37.14.1.4 | 实现分歧的争点集 | Rizzo 的 SACK 选项编码提案 | 块面 CL-RM-505627 载 1995 年 12 月 Luigi Rizzo 的 SACK 选项编码提案，CL-RM-505626 载 1997 年 5 月 Awadallah 与 Rai 的重复 ACK 慢启动报告，故以两者立题。 |
| V37.14.1.5 | 性能数据的援引例 | Rizzo 的 Pentium 90 发包耗时：ed、lnc 与 de 驱动 25、5、1 个 tick | 块面 CL-RM-505628 载 1998 年 9 月 Luigi Rizzo 在 Pentium 90 上给出 ed、lnc 与 de 驱动的发包 tick 数，CL-RM-505629 载其 rdtsc() 测法，故以两者立题。 |
| V37.14.2.1 | 网卡驱动的邮件线索 | 3C509 的 ep 驱动补丁与 LINK 标志收发器选择 | 块面 CL-RM-505693 载 1995 年 3 月 27 日 Serge A. Babkin 的 3C509 补丁按 LINK 标志选收发器，CL-RM-505694 载 1995 年 3 月 31 日 Luigi Rizzo 问 NE2000 plus 克隆卡，故以两者立题。 |
| V37.14.2.2 | 硬件兼容的报告条目 | 3c509 热重启后不被识别的探测边界：冷启动才识别 | 块面 CL-RM-505695 载 1995 年 1 月 Thomas David Rivers 的 3c509 热重启失认报告，CL-RM-505696 载 1998 年 8 月 Andre Albsmeier 的共享中断 dmesg，故以探测边界立题。 |
| V37.14.2.3 | 驱动作者的协作网 | Matt Thomas 改写 de 驱动的 alpha 测试者征集 | 块面 CL-RM-505697 载 1996 年 8 月 Matt Thomas 为改写后的 de 驱动征集 alpha 测试者，CL-RM-505698 载 1995 年 3 月 Babkin 的第二份 3C509 补丁，故以两者立题。 |
| V37.14.2.4 | 设备支持的缺口表 | DE-660 PCMCIA 网卡的 3.0-BETA 实测支持 | 块面 CL-RM-505700 载 1998 年 10 月 Tamiji Homma 的 DE-660 在 3.0-BETA 实测可用，CL-RM-505699 载 1995 年 2 月 HOSOKAWA Tatsumi 的 3C589 驱动追问，故以两者立题。 |
| V37.14.2.5 | 驱动问题的分类表 | Howard Leadmon 的 DE21140 全双工吞吐骤降与冲突计数 | 块面 CL-RM-505701 载 1998 年 8 月 Howard Leadmon 的 DE21140 全双工吞吐骤降与冲突计数，CL-RM-505702 载 1996 年 6 月 Mark J. Taylor 的 de0 传输超时回应，故以两者立题。 |
| V37.14.3.1 | SCSI 议题的归档 | tagged queueing 开关的稳定性边界：AHC2940 与 Seagate 盘 | 块面 CL-RM-505746 载 1995 年 5 月 Justin T. Gibbs 的 aic7xxx sequencer 修复与 Seagate 盘错误，CL-RM-505745 载 1995 年 4 月 Motonori Shindou 的 AHC2940 与 Micropolis 4221，故以稳定性边界立题。 |
| V37.14.3.2 | ATA 适配的记录 | mi@aldan 验证 Promise ATA100 简易补丁的三块适配器 | 块面 CL-RM-168593 载 2000 年 7 月 25 日 mi@aldan 验证 Boris Staeblow 的 Promise ATA100 简易补丁、三块适配器与磁盘均正确识别且 newfs 达 14MB/s，故以该验证立题。 |
| V37.14.3.3 | 磁光设备的痕迹录 | 富士通 DynaMO 640M 磁光盘的 2k 字节扇区 | 块面 CL-RM-505747 载 1997 年 6 月 Andrew Reilly 问富士通 DynaMO 640M 并指出 2k 字节扇区，CL-RM-505748 载 MINOURA Makoto 在三个平台均无问题，故以两者立题。 |
| V37.14.3.4 | 故障诊断的往来录 | AdvanSys 3550 的 adw0 报障：telnet 应答而登录提示不再出现 | 块面 CL-RM-168580 载 2000 年 7 月 23 日 David Gilbert 报告 AdvanSys adw0 在 4.1-RC2 高负载下出现 Invalidating pack 且登录提示不再出现，故以该报障立题。 |
| V37.14.3.5 | 选购经验的札记簿 | Atipa 与 John S. Dyson 的 IDE 与 SCSI 选购权衡 | 块面 CL-RM-505749 载 1997 年 8 月 Atipa 的单盘与多盘权衡，CL-RM-505750 载 John S. Dyson 的 IDE 与 SCSI dd 测速，故以两者立题。 |
| V37.14.4.1 | 文件系统的邮件议题 | John Dyson 的 FreeBSD 虚拟内存优势列举 | 块面 CL-RM-037332 载 1994 年 3 月 John Dyson 列举真实 VM 加速与分页算法改进，CL-RM-037310 载 cdrom.com 的 FTP 站支撑两百个并发会话，故以两者立题。 |
| V37.14.4.2 | 虚拟内存的调优法 | UFS 目录项的 d_reclen 为零语义与 direnter 压缩 | 块面 CL-RM-037258 载 Terry Lambert 的 d_reclen 为零语义与 direnter 压缩，CL-RM-093867 载 1996 年 5 月 Robert Nordier 的并行 fsck 调用纠正，故以两者立题。 |
| V37.14.4.3 | 换页行为的观察记 | 2.2-stable 耗尽 swap 时的 swap_pager 报错 | 块面 CL-RM-505752 载 1997 年 8 月 Marc Slemko 的 swap 耗尽报错，CL-RM-505751 载 1996 年 2 月 Mark Tinguely 的换出页改写统计与读回即释放的改动，故以两者立题。 |
| V37.14.4.4 | 文件系统一致性检查 | fsck 的 auto-nuke 阶段把孤儿树根归入 lost+found | 块面 CL-RM-505753 载 1998 年 10 月 Kirk McKusick 的 fsck auto-nuke 阶段与孤儿树根归入 lost+found，CL-RM-505754 载 1995 年 5 月 Peter Galbavy 的备份超级块失效退路，故以两者立题。 |
| V37.14.4.5 | 内存压力的应对法 | wcarchive 的 maxusers=200 与近千个进程 | 块面 CL-RM-505832 载 1995 年 9 月 David Greenman 在 wcarchive 设 maxusers 为 200，CL-RM-505833 载 Martin Cracauer 查出 ASUS-Trition-PCI 主板 BIOS 时序过激，故以两者立题。 |
| V37.14.5.1 | 内核架构的议题集 | clists 被环形缓冲取代的 tty 层一帖 | 块面 CL-RM-037252 载 1994 年 5 月 John Dyson 称以环形缓冲取代 clists 且 tty 代码与机器无关，CL-RM-037315 载 1994 年 3 月 bounce buffers 约两百行并由 David Greenman 测试，故以两者立题。 |
| V37.14.5.2 | 启动故障的复盘录 | 经典 1024 柱面 BIOS 限制下的 /kernel 引导失败 | 块面 CL-RM-016743 载 Poul-Henning Kamp 解释 2.0R 安装失败的 1024 柱面 BIOS 限制，CL-RM-093828 载 1996 年 1 月 J Wunsch 的串口控制台说明，故以两者立题。 |
| V37.14.5.3 | 配置争议的条目表 | boot.config 文档未列 -v：-b 与 -P 也被提前清除 | 块面 CL-RM-505835 载 1998 年 8 月 Bruce Evans 指出 boot.config 文档未列 -v 且 -b 与 -P 也被提前清除，CL-RM-505834 载 Dave Cole 的默认 -v 启动之问，故以两者立题。 |
| V37.14.5.4 | 编译经验的札记簿 | 4.1-RC 上 GENERIC 内核的 splx 与 splbio 告警 | 块面 CL-RM-168575 载 2000 年 7 月 23 日 Rodney Grimes 在 4.1-RC 编译 GENERIC 内核时告警过多并附完整输出，故以该告警报告立题。 |
| V37.14.5.5 | 排查路径的还原法 | ie0 与 ep 同用 0x100 探测端口的冲突 | 块面 CL-RM-505837 载 1995 年 5 月 Bruce Evans 诊断 ie0 与 ep 探测端口同为 0x100，CL-RM-505836 载 Mark Hittinger 的 ep0 启动卡住报告，故以两者立题。 |
| V37.14.6.1 | 网络配置的实践录 | 登录等级机制为 BSDi/FreeBSD 系最初采用 | 块面 CL-RM-017280 载 login classes 机制为 BSDi/FreeBSD 系最初采用且由 Jordan Hubbard 侧面指认，故以该机制来源立题。 |
| V37.14.6.2 | 防火墙规则的往来 | ipfw 规则示例：100 deny、200 divert 与 300 pass | 块面 CL-RM-505839 载 1997 年 6 月 BRiGHTMN 的 flush 后 100 deny、200 divert 与 300 pass 规则示例，CL-RM-505838 载 1996 年 1 月 Angelo Turetta 的 setsockopt failed 报错，故以两者立题。 |
| V37.14.6.3 | 站点运维的札记簿 | NFS 服务器短暂离线后 FreeBSD 客户端不恢复 | 块面 CL-RM-505841 载 1996 年 1 月 Brian Tao 列举 NFS 服务器短暂离线后 FreeBSD 客户端不恢复，CL-RM-505840 载 1995 年 9 月 Christian Kratzer 的 INN 吞吐报告，故以两者立题。 |
| V37.14.6.4 | 拨号接入的记录册 | 2.2.5 拨号接入乱码的 ttyd2 与 /etc/rc.serial 设置 | 块面 CL-RM-505978 载 1998 年 3 月 Doug White 对 2.2.5 拨号乱码的 ttyd2 与 /etc/rc.serial 检查，CL-RM-505977 载 1995 年 2 月 Amancio Hasty 的 Zyxel U1496-E 下载实测，故以两者立题。 |
| V37.14.6.5 | 故障处置的复盘录 | buildworld 的 list.h 缺两字符与末尾两字节 0 | 块面 CL-RM-505979 载 1998 年 9 月 Alexander Sanda 报告 buildworld 时 list.h 缺两字符且末尾多两字节 0，CL-RM-505980 载 Stéphane E. Potvin 的清盘后连续 buildworld 正常，故以两者立题。 |
| V37.14.7.1 | 系统调用的辩论集 | FreeBSD 的 Linux ABI 跟踪与 iBCS2 兼容层 | 块面 CL-RM-017319 载 John S. Dyson 明言跟踪 Linux ABI 与 iBCS2 兼容层，CL-RM-210743 载 1996 年 9 月 Michael Smith 发布首个 doscmd，故以两者立题。 |
| V37.14.7.2 | POSIX 语义的校准 | linux 仿真的 semctl() SETALL 缺失与 ptrace 未实现 | 块面 CL-RM-210716 载 2002 年 4 月 Mike Roth 的 semctl() SETALL 未实现，CL-RM-210728 载 2002 年 12 月 Scott T. Hildreth 的 ptrace 未在 Linux 仿真中实现，故以两者立题。 |
| V37.14.7.3 | 兼容争议的条目表 | unlink(2) 删目录：POSIX 既不要求也不禁止 | 块面 CL-RM-505981 载 1995 年 5 月 Terry Lambert 主张 root 不应 unlink(2) 目录，CL-RM-505982 载 1997 年 8 月 Christoph Kukulies 的旧 Linux 二进制报错，故以两者立题。 |
| V37.14.7.4 | 接口扩展的界线判定 | syslimits.h 的 NGROUPS_MAX=16：NFS 截断风险 | 块面 CL-RM-097476 载 2003 年 12 月 Dan Nelson 解释 NGROUPS_MAX 为 16 时调大并重编译会使 NFS 访问出错或截断组列表，故以该上限与风险立题。 |
| V37.14.7.5 | 标准符合的记录册 | POSIX.4 信号结构 union 与 POSIX.1 的 sigaction 不兼容 | 块面 CL-RM-505984 载 1996 年 6 月 Bruce Evans 质疑 POSIX.4 信号结构 sa_handler 与 sa_sigaction 的 union 与 POSIX.1 不兼容，CL-RM-505983 载其 CLK_TCK 解释，故以两者立题。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：8—20，均值 12.9
- 8—12 字 12/35（34.3%）；≥15 字 8/35（22.9%）；冒号副题 8/35；含“的” 30/35（85.7%）
