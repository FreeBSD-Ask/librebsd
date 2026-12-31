# 008-21 拟题批记 ftitle-V37-c17-b001（V37 第 17 章）

**批次**：`ftitle-V37-c17-b001`｜**卷**：V37｜**章**：第 17 章｜**题数**：25（保留 0／替换 25）
**来源**：`script/_tmp_title_stage/V37-c17.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V37.17.1.1 | Ports 树的使用 | Ports 树检索：make search 的七栏输出与 pkg_version 的 INDEX 回退 | 块面 CL-RM-507032 与 CL-RM-507031 载明 pkg_version 4.3 以后按包内编码信息查版本并回退 INDEX、4.6-STABLE 的 make search 输出七栏，故以七栏输出与回退立题。 |
| V37.17.1.2 | 包管理的依赖关系 | 4.1-RC2 上 gnumeric 包的四层依赖链全删与重装 | 块面 CL-RM-168583 载明 Bill Trost 在 4.1-RC2 上把 gnumeric 连同依赖与依赖它的包逐层删净后重装，故以四层依赖链全删立题。 |
| V37.17.1.3 | Port 构建中断的成因 | mozilla 构建中断与未被拾起的 lcms 漏链 | 块面 CL-RM-507034 与 CL-RM-507033 载明 gnucash 的 swig 不认 -stat、mozilla 的 libmng 依赖 lcms 未被依赖链拾起，故以构建中断立题。 |
| V37.17.1.4 | 软件源的配置项目 | PACKAGESITE 改指与 bzip2 改回 gzip 的两封答帖 | 块面 CL-RM-507035 与 CL-RM-507036 载明 2002 年 9 月 FTP 站旧包移除、默认压缩改 bzip2 后经 Release Engineering 判定改回 gzip，故以改指与改回立题。 |
| V37.17.1.5 | 包升级的经验汇编 | pkg_version -c、make clean install 与 portupgrade 三条路 | 块面 CL-RM-507165 与 CL-RM-507166 载明 make clean install、pkg_version -c 与 portupgrade 为当时三条升级路径且无类 apt 工具，故以三条路立题。 |
| V37.17.2.1 | 桌面应用的兼容表 | Enlightenment 与 GNOME：gtk 库版本下的两个桌面端口 | 块面 CL-RM-507167 与 CL-RM-507168 载明 gnomecore-0.99.1 标 broken、enlightenment 在 2.2.7 上卡在 gtk-1.1.11 缺 glib11d.1，故以两个桌面端口立题。 |
| V37.17.2.2 | X11 配置的故障 | 3.2-RELEASE 上的 startx 屏幕全黑与两块 Matrox Millenium | 块面 CL-RM-507169 与 CL-RM-507170 载明 3.2-RELEASE 上 startx 屏幕全黑、两块 Matrox Millenium 与 Artec 鼠标的 moused 配置，故以屏幕全黑与鼠标配置立题。 |
| V37.17.2.3 | 图形驱动的适配表 | nVidia TNT 与非 Intel 芯片组的 AGP 兼容疑问 | 块面 CL-RM-507171 与 CL-RM-507172 载明 nVidia TNT 与非 Intel 芯片组的 AGP 问题、Linux X/GLX 二进制搬到 FreeBSD 后鼠标停在左上角，故以兼容疑问立题。 |
| V37.17.2.4 | 桌面环境的选用表 | 默认 startx 的 twm 加 xterm 与 KDE2 的两端 | 块面 CL-RM-507173 与 CL-RM-507174 载明默认 startx 为 twm 加 xterm、2000 年底的 KDE2 体验帖，故以桌面环境选用表的两端立题。 |
| V37.17.2.5 | 字体与输入法的设置表 | CXwin 显示与 chinput 在 KDE 2.2.2 下的输入 | 块面 CL-RM-507555 与 CL-RM-507556 载明 CXwin、CXterm 的中文显示与 chinput 在 KDE 2.2.2 下不能输入，故以中文可用性的两端立题。 |
| V37.17.3.1 | 系统管理的惯例志 | sendmail 的编译开关 NO_SENDMAIL 与 NO_MAILWRAPPER | 块面 CL-RM-168572 载明 NO_SENDMAIL 仅控制不编译 sendmail、/usr/sbin/sendmail 实为 mailwrapper 别名，须同时设两个开关，故以编译开关立题。 |
| V37.17.3.2 | 命令行工具的选型 | GNU tar 与 BSD tar 的默认选择 | 块面 CL-RM-507404 与 CL-RM-507405 载明 BSD tar 在多数标准场景下不能用、GNU tar 为事实上的互联网标准，以及 tar 写 4GB 的退出，故以默认之争立题。 |
| V37.17.3.3 | 用户账户的维护表 | UID 的 32000 上限与 adduser -batch 的撤销 | 块面 CL-RM-507407 与 CL-RM-507406 载明 adduser 把 32000 定为最大 UID、3.1 上 adduser -batch 不再支持，故以撤销与上限立题。 |
| V37.17.3.4 | 日志监控的做法集 | newsyslog 的指定时刻轮转：4.0-current 有而 2.2-STABLE 未进的第二份配置 | 块面 CL-RM-507408 与 CL-RM-507409 载明 newsyslog 指定时刻轮转未进 2.2-STABLE、httpd-access.log 只见 turned over 与 ProxyHunter 请求，故以轮转落差立题。 |
| V37.17.3.5 | 脚本自动化的疆界 | root 的 cron 脚本放 /root 与 /var/log/messages 诊断 | 块面 CL-RM-507410 与 CL-RM-507411 载明 root 的 cron 脚本不入 /etc 而放 /root、2.2.7-RELEASE 的 messages 除 su 外一周无异常，故以存放与诊断立题。 |
| V37.17.4.1 | Web 服务的部署 | Apache 日志轮转后的信号重开与 path_to_pid_file | 块面 CL-RM-507412 与 CL-RM-507413 载明 Apache 日志轮转后须发信号重开且 newsyslog 可用 path_to_pid_file、natd 后虚拟主机总见 document root，故以信号重开立题。 |
| V37.17.4.2 | 数据库的选型考量 | PostgreSQL 6.4.2 的 int8 补丁与 mysql322 编译 | 块面 CL-RM-507464 与 CL-RM-507463 载明 PostgreSQL 6.4.2 的 int8 补丁未进官方、mysql322 port 在 3.0-RELEASE 上报 bsd.port.pre.mk 找不到，故以两个端口立题。 |
| V37.17.4.3 | Web 服务器的调优 | 128MB 内存与 250—500 个 Apache 进程的实测 | 块面 CL-RM-507465 与 CL-RM-507466 载明 3.4-STABLE 上 128MB 内存跑 250—500 个 Apache 进程、低 MaxClients 与 login.conf 限制都不见效，故以进程限制立题。 |
| V37.17.4.4 | 动态页面的配置表 | mysql.h 找不到：Apache 1.3.9 上的 PHP 与 MySQL | 块面 CL-RM-507468 与 CL-RM-507467 载明 Apache 1.3.9 上 phpinfo() 无 MySQL 扩展、Apache 1.3.6 报 mysql_connect() 未定义，故以编译支持缺失立题。 |
| V37.17.4.5 | 数据备份的实践录 | dump 的 14MB/s 上限与 cpio、tar 的 30MB/s | 块面 CL-RM-097478 载明 4.6-RELEASE 上 dump 读盘上限约 14MB/s 而 cpio 与 tar 可超 30MB/s、AIT-3 可稳定 25MB/s，故以上限对比立题。 |
| V37.17.5.1 | 散见议题的归档表 | 可检索的存档与 Netgear XM128 测试清单：1999 年 1 月的两帖 | 块面 CL-RM-507469 与 CL-RM-507470 载明提问者在可检索的存档中找不到 Netgear XM128 资料、Mark Ovens 的 5 封邮件收到 primenet.com 退信又在列表上重现，故以存档与退信立题。 |
| V37.17.5.2 | 跨列表的交叉讨论 | 抄送 -questions 扩大受众与每周列表摘要 | 块面 CL-RM-507471 与 CL-RM-507472 载明 Nik Clayton 抄送 -questions 扩大受众并请 postmaster 放宽跨列表限制、Doug Rabson 去掉 -hackers 抄送，故以两次跨列表取舍立题。 |
| V37.17.5.3 | 问答线程的整理法 | rshd 补丁与 2.2.7 的 bug 7381：rdump 的远程磁带 | 块面 CL-RM-507557 与 CL-RM-507558 载明 rdump 远程磁带报 Protocol to remote tape server botched 靠 rshd 补丁解决（2.2.7 的 bug 7381）、xpm 问题手工 make install 后解决，故以 rshd 补丁立题。 |
| V37.17.5.4 | 档案残片的辨识法 | 转发帖的原信完整头与 Message-ID 字段 | 块面 CL-RM-507559 与 CL-RM-507560 载明两封 [Fwd] 帖附原信完整头（Message-ID、Date、From、References），故以原信完整头立题。 |
| V37.17.5.5 | 邮件编目的收束表 | list 应为 lists 的订阅命令更正与完整信头 | 块面 CL-RM-507561 与 CL-RM-507562 载明两帖均列完整信头（From、Subject、Date、Message-ID、X-Mailer），Crist J. Clark 指出命令应为 lists，故以订阅命令更正与邮件头立题。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：9—20，均值 12.8
- 8—12 字 12/25（48.0%）；≥15 字 6/25（24.0%）；冒号副题 6/25；含“的” 23/25（92.0%）
