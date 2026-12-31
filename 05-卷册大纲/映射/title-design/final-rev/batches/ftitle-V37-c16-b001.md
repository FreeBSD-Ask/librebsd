# 008-21 拟题批记 ftitle-V37-c16-b001（V37 第 16 章）

**批次**：`ftitle-V37-c16-b001`｜**卷**：V37｜**章**：第 16 章｜**题数**：30（保留 0／替换 30）
**来源**：`script/_tmp_title_stage/V37-c16.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V37.16.1.1 | 内核升级的步骤表 | buildkernel 与 installkernel：一台机为多机建内核 | 块面 CL-RM-506289 载 Mike Meyer 称 buildkernel 与 installkernel 便于一台机为多机建内核并 NFS 挂载安装，CL-RM-506288 载 Calvin NG 的 mknod 前置与近 5 小时二次重启，故以工具便利立题。 |
| V37.16.1.2 | 系统构建的变更表 | sysinstall 构建报错的源码与 world 版本错位 | 块面 CL-RM-168584 载 John Baldwin 诊断 sysinstall 构建失败源于用户源码与 world 版本错位并须先 buildworld 与 installworld，故以版本错位立题。 |
| V37.16.1.3 | 配置迁移的注意项 | 4.0-RELEASE 升 -STABLE 的引导块判断 | 块面 CL-RM-168576 载 David Malone 确认 4.0-RELEASE 干净安装升级后 boot blocks 通常无需重刷，导言另载 sysinstall 启动即改写 /etc/make.conf 的 USA_RESIDENT，故以引导块判断立题。 |
| V37.16.1.4 | 升级中断的恢复法 | /kernel.old 这条退路：先 installkernel 再 installworld | 块面 CL-RM-506290 载 Kent Stewart 称先换新内核再 installworld 因失败还能 boot /kernel.old 修，CL-RM-506291 载 Emmanuel Gravel 两个内核都起不来且无备份无 fixit 盘，故以退路立题。 |
| V37.16.1.5 | 版本跃迁的经验录 | 2.x 升 3.x 的 make bootstrap 与 mtree 卡点 | 块面 CL-RM-506292 载 Bruce Evans 列 2.x 升 3.x 时 make bootstrap 与 mtree 等五处失败，CL-RM-506293 载 Mark Hannon 列 2.2.8 升 3.0-STABLE 的得失，故以自举卡点立题。 |
| V37.16.2.1 | 驱动支持的分布表 | HARDWARE.TXT 的受支持设备清单与 Adaptec、Intel 的选型经验 | 块面 CL-RM-506294 载 Mike Tancsa 让人查 HARDWARE.TXT 的受支持设备清单，CL-RM-506295 载其生产环境选 SCSI 选 Adaptec 与以太网选 Intel EtherExpress Pro 100/B，故以清单与选型立题。 |
| V37.16.2.2 | 硬件外设的适配表 | 改源码与改配置：sbc.c 与 pccard.conf 的两种登记 | 块面 CL-RM-168581 载 Carlos Paniago 在 sbc.c 第 218 行加 CMI8330 识别表并改 joy.c，CL-RM-097475 载 William O’Higgins 在 /etc/pccard.conf 加 ASUS WL-100 条目，故以改源码与改配置立题。 |
| V37.16.2.3 | 设备识别的故障录 | bus 127 的 PCI 扫描与 ed_pnpids 之外的 BIOS 设置 | 块面 CL-RM-506296 载 Mike Smith 答 SMC EtherEZ 8416 PnP 不被识别须把 BIOS 设为 non-PnP OS，CL-RM-506297 载 Stefan Esser 答 PCI 扫描到 bus 127 的上限来自芯片组寄存器，故以 bus 127 立题。 |
| V37.16.2.4 | 驱动更新的节奏表 | 3c905C 的 Tornado ASIC 与 xl_reset() 的 TX/RX 块复位 | 块面 CL-RM-506847 载 Bill Paul 为 3c905C 的 Tornado ASIC 在 xl_reset() 加 TX/RX 块复位，CL-RM-506848 载其为 3c90xB 实现发送描述符轮询并列 11 种受影响卡型，故以 Tornado 复位立题。 |
| V37.16.2.5 | 硬件兼容的清单表 | ATA 驱动开机从 40 秒降到 7 秒的实测 | 块面 CL-RM-506849 载 Brian Feldman 报 ATA 驱动使开机从 40 秒降到 7 秒且 LS-120 读写正常，CL-RM-506850 载 Nick Folino 报并行口 Zip 超时，故以实测对照立题。 |
| V37.16.3.1 | 网络配置的争议集 | 4.1-RC 上 gif0 的封装包正常而回包未注入 | 块面 CL-RM-168586 载 Nick Sayer 报告 4.1-RC 上 gif0 静默、抓包显示封装包正常而回包未注入并附 rc.conf 的 ipv6 设置，故以回包未注入立题。 |
| V37.16.3.2 | 防火墙实现的取径 | ipfw 与 ipfilter 的取舍：规则语法与吞吐量的两维 | 块面 CL-RM-506851 载 Christopher Vance 问 ipfw 与 ipfilter 的取舍，CL-RM-506852 载 O. Hartmann 问两者性能取舍，故以语法与吞吐两维立题。 |
| V37.16.3.3 | 路由与 NAT 的实践 | ipfw 与 natd 端口转发时 POP 通而 web 不通 | 块面 CL-RM-506853 载 Benjamin Gavin 报 ipfw 加 natd 端口转发时 POP 通而 web 的 80 不通，CL-RM-506854 载 Rahul Dhesi 给出 DF 大包与被挡 ICMP 的可能，故以 80 端口不通立题。 |
| V37.16.3.4 | 网络服务的部署表 | BIND named 在 250 个 IP 别名上的 Too many open files | 块面 CL-RM-506855 载 Lutz Rabing 报 2.2.8 上 named 报 Too many open files 且网卡挂 250 个 IP 别名，CL-RM-506856 载 Konstantin Chuguev 提议给 Apache config.layout 加 FreeBSD 布局，故以 250 个别名立题。 |
| V37.16.3.5 | 安全策略的条目表 | autoboot_delay=0 与 password：loader 提示符的两种防护 | 块面 CL-RM-097491 载用户 Rob 说明 /boot/loader.conf 设 autoboot_delay=0 仍可在 loader 启动内核前按键进入单用户模式并指出 /boot.config 作用于 boot2，故以两种防护立题。 |
| V37.16.4.1 | Jail 使用的经验 | Jail 的用法说明与 -STABLE 补丁两问 | 块面 CL-RM-506887 载 Chuck Robey 希望看到讲清 jail 新功能如何使用的说明，CL-RM-506888 载 Sebastien GIORIA 问 -STABLE 上的 jail 补丁，故以用法说明与补丁两问立题。 |
| V37.16.4.2 | 虚拟化方案的比较 | vimage 的独立网络栈与 jail 隐藏部分的分野 | 块面 CL-RM-506889 载 Marko Zec 称 vimage 提供多个真正独立网络栈与 jail 隐藏部分思路不同，CL-RM-506890 载 Paul Robinson 称 jail() 当时还不算可投入生产，故以两条思路立题。 |
| V37.16.4.3 | 隔离配置的边界划定 | 可写子树只读挂入 jail：html 更新与 web 服务器共享 | 块面 CL-RM-506892 载 Don Lewis 要用 jail 配 nullfs 把可写子树只读挂入，CL-RM-506891 载 Thomas Stromberg 问 nullfs 能否用于 jail(8) 并是否跨文件系统边界，故以只读挂入立题。 |
| V37.16.4.4 | 资源限制的设置表 | options quota 之后 3.1-STABLE 的机器变慢与锁死 | 块面 CL-RM-506893 载 Phillip Salzman 报 3.1-STABLE 按手册配好 quota 后机器变慢甚至锁死，CL-RM-506894 载 Rod Taylor 称改 login.conf 后服务器每天至少宕一次，故以 quota 之后机器锁死立题。 |
| V37.16.4.5 | 虚拟网络的接法图 | 3c905B 的内置 PHY 与 ifconfig alias 时的丢包 | 块面 CL-RM-506895 载 tcobb 报 3c905B 上 ifconfig alias 时丢包且不响应 arp 须外发包踢醒，CL-RM-506896 载 Bill Paul 解释 3c905B 内置 PHY 的复位连带并给补丁，故以内置 PHY 立题。 |
| V37.16.5.1 | 存储配置的争点集 | softupdates 把 raid5 拷贝从 2500 秒降到 949 秒 | 块面 CL-RM-506967 载 Parag Patel 贴 vinum 卷实测称 softupdates 效果最明显且 raid5 拷贝 949 秒对 2500 秒，故以 softupdates 实测立题。 |
| V37.16.5.2 | 文件系统的选择表 | 新版 ZFS 在 samba、nfs 与 PostgreSQL 负载下 | 块面 CL-RM-506968 载 Goran Lowkrantz 称新版 ZFS 在 samba、nfs 与 PostgreSQL 负载下运行良好，CL-RM-506969 载 Peter Schuller 报 ktorrent 挂起，故以两封反馈立题。 |
| V37.16.5.3 | 磁盘阵列的实践录 | vinum 的条带取块大小约 16kB 的整数倍 | 块面 CL-RM-097477 载 Greg Lehey 称条带大小应取块大小约 16kB 的整数倍并倾向 496kB 条带，故以条带取块大小的整数倍立题。 |
| V37.16.5.4 | 容量扩展的方案集 | growfs(8) 让 vinum 扩卷后的文件系统长大 | 块面 CL-RM-506970 载 Christoph Herrmann 宣布 growfs(8) 使 vinum 扩卷后文件系统可长大，CL-RM-506971 载 Kiril Mitev 问加盘是否要记下现有设备，故以 growfs(8) 立题。 |
| V37.16.5.5 | 数据恢复的案例集 | 装 SCO 后分区表由第 1 区变第 4 区的 /usr 挂载 | 块面 CL-RM-506972 载 Randall DuCharme 报装 SCO 后分区表由第 1 区变第 4 区致挂不上 /usr，CL-RM-506973 载 ShashiKant Joshi 报三次 00:15 重启后只能 newfs /altroot，故以分区表移位立题。 |
| V37.16.6.1 | 安装介质的制作法 | make release 后 boot.flp 的 No /boot/loader 与 No /kernel | 块面 CL-RM-506974 载 Andreas Klemm 报 make release 后 boot.flp 不能启动并提示 No /boot/loader 与 No /kernel，故以 boot.flp 立题。 |
| V37.16.6.2 | 发布镜像的获取法 | 约 28 Gbyte 的 ftp.freebsd.org 与 omi 镜像的 ftp7.de | 块面 CL-RM-507027 载 Oliver Fromme 答 ftp.freebsd.org 约 28 Gbyte 且 ftp7.de 用 omi 镜像无 rsyncd，CL-RM-507028 载其提议统一 current 与 releng22 目录命名，故以容量与 omi 立题。 |
| V37.16.6.3 | 安装流程的问题集 | Toshiba Tecra 8000 上 4.9 安装盘的 Emulated El Torito 引导 | 块面 CL-RM-097480 载 4.9 安装光盘无法在 Toshiba Tecra 8000 上启动而改用 5.2-Beta 后成功，故以 Tecra 8000 与 Emulated El Torito 假设立题。 |
| V37.16.6.4 | 光盘软盘的分发表 | kern.flp 与旧的 2.88 镜像同名之议 | 块面 CL-RM-507030 载 Rasmus Skaarup 反对 kern.flp 与旧的 2.88 镜像同名，CL-RM-507029 载 Mark Ovens 给出软件包分两片 CD 的符号链接解法，故以 kern.flp 命名立题。 |
| V37.16.6.5 | 安装中断的诊断法 | legacy free 机型上的六项尝试：安装排查的一份消去表 | 块面 CL-RM-097484 载 Thor Anderson 列更新 BIOS、测试 4.6 到 4.9.1 的 ISO、购买 5.1 商业版与 USB 软驱均挂起并推测与 legacy free 机型有关，故以六项尝试立题。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：9—20，均值 13.1
- 8—12 字 14/30（46.7%）；≥15 字 8/30（26.7%）；冒号副题 7/30；含“的” 24/30（80.0%）
