# 008-21 拟题批记 ftitle-V37-c15-b001（V37 第 15 章）

**批次**：`ftitle-V37-c15-b001`｜**卷**：V37｜**章**：第 15 章｜**题数**：25（保留 0／替换 25）
**来源**：`script/_tmp_title_stage/V37-c15.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V37.15.1.1 | 工具链议题的分布 | gcc 950414 快照与 gdb mmalloc 警告的 1995 年个案 | 块面 CL-RM-506036 与 CL-RM-506037 分载 Steinberg 用 gcc 950414 快照以 -O3 重建与 Robey 的 gdb mmalloc 警告两帖，故以两例个案立题。 |
| V37.15.1.2 | 编译错误的求助帖 | signal 11 与 mkstemps 未定义引用：2000 年 7 月 freebsd-stable 的三件编译求助 | 块面 CL-RM-168573、CL-RM-168577 与 CL-RM-168591 载 2000 年 7 月 freebsd-stable 的 signal 11、mkstemps 未定义引用与 sql_yacc.c 卡住三件求助，故以三件编译求助立题。 |
| V37.15.1.3 | 调试工具的用法则 | DDB 命令与 BREAK_TO_DEBUGGER 的用法口述 | 块面 CL-RM-506038 载 J Wunsch 的 DDB 用法要点，CL-RM-506039 载 Evans 的挂起调试，故以 DDB 命令与 BREAK_TO_DEBUGGER 的用法口述立题。 |
| V37.15.1.4 | 版本兼容的反馈表 | libc.a 的不变与 /usr/lib/compat 的链接 | 块面 CL-RM-506040 载 Wackerbarth 主张 libc.a 不该改变，CL-RM-506041 载 Smørgrav 记 /usr/lib/compat 链接需删，故以两者并立。 |
| V37.15.1.5 | 构建环境的差异表 | FreeBSD 与 Mandrake 同版 gcc 的 specs 悬案 | 块面 CL-RM-168599 载 Uhring 转引 PR 19245 论 FreeBSD 与 Mandrake 同版 gcc 的 specs 差异且结论未定，故以悬案立题。 |
| V37.15.2.1 | 第三方软件的引入 | 补丁与打包：wu-ftpd 的 patch-ab 修正与 thud 上的 ports 全树构建 | 块面 CL-RM-506042 载 wu-ftpd 的 patch-ab 权限修正，CL-RM-506043 载 Asami 在 thud 全树构建 ports，故以补丁与打包并立。 |
| V37.15.2.2 | 版权问题的争点集 | GPL 与内核边界的划定：ksmfs 进内核的门槛 | 块面 CL-RM-506045 载 Lambert 称 ksmfs 因 GPL 不能入内核、改 LGPL 方可作模块分发，故以 GPL 与内核边界的划定立题。 |
| V37.15.2.3 | 许可条款的辨析录 | fcrypt.c 的 GPL 误判与 Eric Young 许可证原文 | 块面 CL-RM-506121 与 CL-RM-506122 载 Grimes 误判 fcrypt.c 为 GPL 而 Murray 贴出 Eric Young 许可证原文纠正，故以误判与原文立题。 |
| V37.15.2.4 | 二进制分发的疆界 | GPL 的三年源码义务与 secure/eBones 的出口分置 | 块面 CL-RM-506123 载 GPL 三年内须提供源码，CL-RM-506124 载 secure 与 eBones 因出口限制分置，故以两项并立。 |
| V37.15.2.5 | 源码归属的争议集 | FreeBSD.CONTRIB 署名清点工作的由来 | 块面 CL-RM-506125 载 Hubbard 招募遍历源码树清点 FreeBSD.CONTRIB 遗漏署名，故以署名清点的由来立题。 |
| V37.15.3.1 | 共同体协作的方式集 | 导师俱乐部与 BSD-nomads：1995 年两种志愿协作形态 | 块面 CL-RM-506127 载导师俱乐部的硬件匹配，CL-RM-506128 载 HOSOKAWA 与 BSD-nomads 的 sys/pccard 工作，故以两种志愿协作形态立题。 |
| V37.15.3.2 | 文档编写的分工表 | Terry Tyson 的术语表切口与文档改写意向 | 块面 CL-RM-071219 载 Terry Tyson 以技术写作背景自荐并选术语表为切口，故以其术语表切口与改写意向立题。 |
| V37.15.3.3 | 倡导活动的记事簿 | KapuT 的用户组名录动议与 Jonathan 的 silbsd.org 通报 | 块面 CL-RM-071247 载 Jonathan 在南伊利诺伊州发起用户组并设 silbsd.org，故以其通报立题。 |
| V37.15.3.4 | 新用户的引导法则 | Dan Langille 的安装日记与新手引导空白 | 块面 CL-RM-071216 载 Dan Langille 记安装日记并问推广，同线程有 Apache 与 DES 检索两小时的抱怨，故以日记与引导空白立题。 |
| V37.15.3.5 | 邮件礼仪的惯例志 | freebsd-newbies 的 First Aid Kit 分流规则与异议 | 块面 CL-RM-071277 载 clayton rollins 提议接手分拣或删去 FAK 忽略错帖一条，故以分流规则与异议立题。 |
| V37.15.4.1 | 用户硬件的报告表 | AMI Excalibur 主板与 Digital Hinote 开发机两例 | 块面 CL-RM-506192 载 Dave Strout 问 AMI Excalibur 主板，CL-RM-506193 载 HOSOKAWA 列 Digital Hinote 开发机，故以两例立题。 |
| V37.15.4.2 | 兼容反馈的汇总表 | laptop survey 的 DTD 草稿与 in current development 释义 | 块面 CL-RM-506195 载 Fieber 的 laptop survey DTD 草稿，CL-RM-506194 载 Lambert 释 in current development，故以两者立题。 |
| V37.15.4.3 | 主板芯片组的相容 | EISA 的边缘触发中断与 APM 的硬盘几何改写 | 块面 CL-RM-506196 载 VanLoon 称边缘触发为 EISA 特性，CL-RM-506197 载 PHK 记 APM 改写硬盘几何，故以两者并立。 |
| V37.15.4.4 | 外设支持的登记册 | Winbond W83877F 并口的 ECP 与 ZIP 识别故障 | 块面 CL-RM-506198 载 Winbond W83877F 并口开 ECP 时 ZIP 认不出，CL-RM-506199 载 Souchu 的 flags 建议，故以该故障立题。 |
| V37.15.4.5 | 使用环境的差异表 | 商业厂商与 -current：1998 年两种使用环境 | 块面 CL-RM-506200 载 Lambert 问商业厂商二进制包的测试计划，CL-RM-506201 载 Nordier 论 -current 使用者界限，故以两种使用环境立题。 |
| V37.15.5.1 | 零散议题的归类原则 | multimedia 列表的虚拟小组主张与离题分流标注 | 块面 CL-RM-506231 载 Amancio Hasty 的虚拟小组说法，CL-RM-506232 载 Sheldon Hearn 的 OFF-TOPIC 分流标注，故以两者立题。 |
| V37.15.5.2 | 邮件档的整理规约 | digest 的按量成卷与 v01.n001 的按期取用 | 块面 CL-RM-506233 载摘要版按量成卷，CL-RM-506234 载 cvs 摘要归档以 v01.n001 按期取用，故以两者并立。 |
| V37.15.5.3 | 跨主题线索的抽取 | 完整归档上关键词检索的设想与实证 | 块面 CL-RM-506235 载 Cobbs 提议完整归档上关键词检索，CL-RM-506236 载 Robey 以 ssh 与 inet_ntoa 检索档案，故以设想与实证立题。 |
| V37.15.5.4 | 档案缺口的残片录 | 单条丢信与系列缺档：cvs-cur.3341.gz 与重发帖之缺 | 块面 CL-RM-506237 载 Graichen 重发未见于归档的帖子，CL-RM-506238 载 Stacey 报 cvs-cur.3341.gz 缺档，故以两类之缺立题。 |
| V37.15.5.5 | 编目方法的说明书 | MH 归档、NOV 数据库与 exploder 的字段顺序 | 块面 CL-RM-506239 载 ygoolama 建议 MH 格式与 NOV 数据库，CL-RM-506240 载 Lambert 论 exploder 与摘要主题引用，故以字段顺序立题。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：9—19，均值 13.8
- 8—12 字 9/25（36.0%）；≥15 字 11/25（44.0%）；冒号副题 6/25；含“的” 21/25（84.0%）
