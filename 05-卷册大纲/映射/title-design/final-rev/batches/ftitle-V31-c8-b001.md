# 008-21 拟题批记 ftitle-V31-c8-b001（V31 第 8 章）

**批次**：`ftitle-V31-c8-b001`｜**卷**：V31｜**章**：第 8 章｜**题数**：30（保留 0／替换 30）
**来源**：`script/_tmp_title_stage/V31-c8.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V31.8.1.1 | 网关发信的现实需求 | delivermail 的单网关起点：一网一网关与主机名改道 | 块面引 intro.me 所记 delivermail 一网一网关、sendmail 依主机名改道的差异（CL-RM-495908），旧题只泛说网关发信需求。 |
| V31.8.1.2 | SMTP 适配的重写 | SMTP 适配的重写：RFC 733 格式与 TCP/IP 新协议 | 块面是 1982 年 1 月克罗克帖所记 RFC 733 与 Postel 完成的 SMTP（CL-RM-013886），旧题只言适配重写而未及协议标准。 |
| V31.8.1.3 | 队列机制的增设 | 邮件队列的增设：delivermail 投递隐患与 mq 显示程序 | 两块帖分别讲 delivermail 文件投递隐患（CL-RM-014238）与队列显示程序 mq（CL-RM-045776），旧题未写安全与显示两条线。 |
| V31.8.1.4 | 重写规则与配置语言 | sendmail 配置机制：冻结文件与地址重写规则 | 块面是冻结配置文件、sendmail -bz 与 EASE 工具等十四帖（CL-RM-048088、CL-RM-048184、CL-RM-048608），旧题只提配置语言。 |
| V31.8.1.5 | 域名支持需求的触发 | sendmail 8 重写动因：DNS 回退查 hosts 与 IDA 增强套件 | 块面为 sendmail 5.64 移植的 hosts 回退与 IDA 增强套件（CL-RM-048876、CL-RM-046198），旧题未写 DNS 与套件两条具体动因。 |
| V31.8.1.6 | 邮件路由的史学评价 | 邮件路由生态：sendmail 安全修补与 smail、deliver 并存 | 块面涉及 Bostic 安全修补通告、smail 两版与 deliver 脚本配置（CL-RM-011941、CL-RM-037821、CL-RM-046199），旧题为空泛史学评价。 |
| V31.8.2.1 | DARPA 资助的立项背景 | BIND 起点：1980 年代初伯克利研究生项目与 DARPA 资助 | 块面引 ISC 回顾页所记 1980 年代初伯克利研究生项目与 DARPA 资助（CL-RM-495909），旧题泛称立项背景。 |
| V31.8.2.2 | 初始团队的四名成员 | BIND 初始团队：Terry、Painter、Riggle 与 Zhou 及 1984 年报告 | 块面点名 Terry、Painter、Riggle、Zhou 四人（CL-RM-495910）并以 1984 年报告署名对读（CL-RM-495911），旧题未及报告。 |
| V31.8.2.3 | CSRG 的维护期 | 4.3BSD 命名解析缺陷：res_send.c 与 hosts 回退失效 | 块面是 1987 年 3 月 Bostic 的 4.3BSD res_send.c 缺陷公告（CL-RM-015958），旧题只泛称 CSRG 维护责任线。 |
| V31.8.2.4 | DEC 借调的两年 | DEC 借调两年：Dunlap 于 1985—1987 年在 CSRG 专职 BIND | 块面引 ISC 回顾页所记 DEC 的 Dunlap 于 1985—1987 年在 CSRG 做 BIND（CL-RM-495912），旧题未写人名与时段。 |
| V31.8.2.5 | RFC 1034／1035 的地基 | DNS 解析实践：res_mkquery 查询与 /etc/hosts 取舍 | 块面是 res_mkquery、res_send、dn_comp 等解析接口与 /etc/hosts 维护的帖（CL-RM-040025、CL-RM-040895），旧题只提两份 RFC。 |
| V31.8.2.6 | ISC 接管的后续分驻 | BIND 8 配置实践：named.conf 的 allow 与 deny 访问控制 | 块面是 1998 年 BIND 8 配置文档求助与 1999 年只读模式及 named.conf 列表（CL-RM-299068、CL-RM-339438），旧题只言 ISC 接管。 |
| V31.8.3.1 | 单一守护代多守护 | Marshall Rose 为 4.2BSD 写的单一守护服务器 | 块面为 1984 年 1 月 Marshall Rose 自述已为 4.2BSD 实现单一守护进程服务器并监听 echo 等小协议、附 whois 客户端（CL-RM-014974），旧题只泛说单一守护代多守护。 |
| V31.8.3.2 | 连接到达的按需启动 | inetd 手册页所记的按需调用三步规程 | 块面是 4.4BSD inetd 手册页所记发现连接、判定服务、调起程序的三步规程（CL-RM-495729），旧题未落到三步动作序列。 |
| V31.8.3.3 | 配置字段的标准化 | inetd 配置文件的七个字段与 # 注释 | 块面是 inetd 手册页所记七个字段一个都不能缺、注释另以 # 起首的字段规矩（CL-RM-495913），旧题只泛说标准化。 |
| V31.8.3.4 | 等待与不等待的两态 | wait/nowait 只属数据报套接字的两态 | 块面是 inetd 手册页所记 wait/nowait 只适用于数据报套接字、其余套接字应作 nowait（CL-RM-495730），旧题未落到数据报面的限定。 |
| V31.8.3.5 | 内建服务的轻量化 | munetd 对 BSD inetd 5.25 的 RPC、UNIX 域套接字与 PTY 支持 | 块面是 1992 年 5 月 comp.sources.unix 发布的 munetd，为 BSD inetd 5.25 改版并支持 RPC、UNIX 域套接字与 PTY（CL-RM-039481），旧题的内建轻量化之说块面无载。 |
| V31.8.3.6 | 服务生态的枢纽角色 | inetd 一守护调多服务格局的形成 | 块面是 inetd 手册页自陈一守护调起多个程序以降低系统负载（CL-RM-495731），旧题未落到负载削减与启动时机的让渡。 |
| V31.8.4.1 | 登场前夜的技术环境 | 科里·韦斯特的 BSD/386 与 Mosaic 二进制求助 | 块面是 1993 年 12 月 Joe Beauchamp 转发 BSD/386 用户科里·韦斯特缺 Motif 而求 Mosaic 二进制的求助，旧题只泛说登场语境。 |
| V31.8.4.2 | 大学站点的服务器实践 | CICNet 的保罗·索思沃思答 BSDi 上 NCSA httpd 1.3 之问 | 块面是 1994 年 9 月 CICNet 的保罗·索思沃思答 BSDi 上架设 HTTP 服务器用 NCSA httpd 1.3 一次编译即用，旧题只泛说大学站点实践场。 |
| V31.8.4.3 | 超文本服务的雏形 | Chinoy 所答的 Mosaic 浏览器与 NetBSD、FreeBSD 平台 | 块面是 1994 年 3 月华盛顿大学 Chinoy 所答 NCSA Mosaic 为 WWW 浏览器且可在 NetBSD 或 FreeBSD 运行，旧题只泛说超文本服务雏形。 |
| V31.8.4.4 | 与邮件、域名的并置 | 同一张服务表里的 smtp 25 与 domain 53 相邻而立 | 块面是 4.4BSD services 文件里 smtp 25 与 domain 53 相邻而立（CL-RM-495923），旧题未落到同一张服务表这一实物。 |
| V31.8.4.5 | 网络应用的分类盘点 | services 文件的三段分类：互联网、UNIX 特有与 Kerberos | 块面是 4.4BSD services 文件自分三段为互联网式、UNIX 特有与 Kerberos 服务（CL-RM-495924），旧题只泛说分类盘点。 |
| V31.8.4.6 | 比较卷的分驻交代 | NCSA httpd 的最流行地位：1995 年 2 月的 Web 服务器 | 块面是 Apache 基金会所记 1995 年 2 月最流行的 Web 服务器为 NCSA 的 httpd、主战场不在 BSD（CL-RM-495925），旧题只说分驻安排。 |
| V31.8.5.1 | Ingres 的关系数据库奠基 | Roger Bielefeld 的 QUEL 段错误报告与 Kalash 回应 | 块面是 1983 年 9 月 Roger Bielefeld 报 VAX 上 Ingres 7.x 的 QUEL 段错误与两天后项目经理 Joe Kalash 的 4.2 磁带回应，旧题只泛说关系数据库奠基。 |
| V31.8.5.2 | POSTGRES 的八年计划 | 386BSD 移植计划的 SysV 共享内存与信号量缺口 | 块面是 1992 年 11 月 Tom Vijlbrief 计划把 Postgres 移植到 386BSD 并预判难点在 SysV 共享内存与信号量，旧题的八年计划块面无载。 |
| V31.8.5.3 | 对象关系的概念突破 | PostgreSQL 的对象关系之名与 POSTGRES 伯克利之源 | 块面是 PostgreSQL 简史页所记对象关系数据库管理系统现称 PostgreSQL 并源自伯克利 POSTGRES 包（CL-RM-495926），旧题未落到这一句双证。 |
| V31.8.5.4 | Berkeley DB 的无束缚重写 | Seltzer 与 Yigit 重写 db 1.6 以摆脱 AT&T 授权束缚 | 块面是 dbm 源自 V7 属 AT&T 授权软件、伯克利以 db 1.6 重写并以兼容桩替代 dbm(3) 与 ndbm(3)（CL-RM-076481、CL-RM-039826），旧题只泛说无束缚重写。 |
| V31.8.5.5 | 4.4BSD 的收录节点 | 4.4BSD 树内 VERSION 文件所记的 db 1.6 与 6/6/93 | 块面是 4.4BSD 源码树 libc/db/VERSION 记 1.6 版与 1993 年 6 月 6 日版本行（CL-RM-495927），旧题的首发 1991 年块面无载。 |
| V31.8.5.6 | PostgreSQL 分驻的说明 | Postgres95 上网：伯克利 POSTGRES 代码的开源后裔 | 块面是 PostgreSQL 简史页所记 Postgres95 改名上网并作原 POSTGRES 伯克利代码的开源后裔（CL-RM-495928），旧题只说分驻说明。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：11—18，均值 14.5
- 8—12 字 3/30（10.0%）；≥15 字 14/30（46.7%）；冒号副题 15/30；含“的” 21/30（70.0%）
