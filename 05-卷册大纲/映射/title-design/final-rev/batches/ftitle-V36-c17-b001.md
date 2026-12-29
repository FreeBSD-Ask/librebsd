# 008-21 拟题批记 ftitle-V36-c17-b001（V36 第 17 章）

**批次**：`ftitle-V36-c17-b001`｜**卷**：V36｜**章**：第 17 章｜**题数**：33（保留 0／替换 33）
**来源**：`script/_tmp_title_stage/V36-c17.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V36.17.1.1 | 提交入口的分流点 | Stacey 的 chipmunk 试编与 ports/cad 提交 | 块面 CL-RM-369275 载 1995 年 8 月 2 日 Stacey 打算次日抓 chipmunk 试编，若编成便提交入 ports/cad 与 acs、irsim、magic、pcb 同列。 |
| V36.17.1.2 | 移植请求的判定闸门 | 基线依赖不得取最小集的判据 | 块面 CL-RM-503013 与 CL-RM-500658 载 DEPENDS 按包、解压、补丁等类型分设变量，基线依赖须含多数用户受益者而不得取最小集。 |
| V36.17.1.3 | 新 Port 的归档单元 | git format-patch 的作者身份与树根补丁生成 | 块面 CL-RM-503014 与 CL-RM-500659 载 git format-patch 生成的补丁含作者身份与邮箱，PR 题面统一为 [NEW PORT]，shar 文件不再被接受。 |
| V36.17.2.1 | 升级提交的批次窗 | portmgr 的 8.4-RC1 硬冻结通知与 slush 分期 | 块面 CL-RM-500814 载 2013 年 3 月 26 日 portmgr 配合 8.4-RC1 发硬冻结通知，只放安全更新、关键修复与清理修复，树况良好后转 slush。 |
| V36.17.2.2 | 版本号一致性的核对 | Mesa 2.0 升级的共享库版本号 12.7 跳变追问 | 块面 CL-RM-386891 载 1996 年 12 月 16 日 Bill Fenner 追问 Mesa 由 1.2.7 升至 2.0 时共享库版本号由 12.7 跳至 2.0 是否合理。 |
| V36.17.2.3 | 跟进责任的归属链 | MAINTAINER 字段的两周超时与三个月归池条款 | 块面 CL-RM-503015 与 CL-RM-500660 载 MAINTAINER 登记维护归属，改动须送维护者批准，两周无回应即超时，长期失联与连续超时者可收回归池。 |
| V36.17.3.1 | 补丁形态的分类表 | PATCHDIR 下 patch-* 的字母序应用规则 | 块面 CL-RM-500669 载 PATCHDIR 默认 files 子目录下的 patch-* 在提取阶段按文件名字母序应用，CL-RM-503016 载 PATCHFILES 为可选块而 MAINTAINER 为必备块。 |
| V36.17.3.2 | 文件清单的修正法 | Makefile 与 PLIST 两份补丁：xemacs 的 lock 目录与清单修正 | 块面 CL-RM-401650 载 1997 年 11 月 8 日 Sheldon Hearn 报告 xemacs 的 lock 目录全局可写，给出 Makefile 与 PLIST 两份补丁以同步修正安装与清单。 |
| V36.17.3.3 | 修正的复核环节点 | poudriere 的 jail 隔离与 portlint 静态工具的限度 | 块面 CL-RM-503017 与 CL-RM-500670 载提交前各阶段无警告，以 poudriere 在 jail 中测试并以 portlint 查形式，portlint 为静态工具不可盲从。 |
| V36.17.4.1 | 状态机的节点设置 | open 到 closed 的六类状态节点与反向流转 | 块面 CL-RM-500835 载 1996 年 10 月 4 日 peter 的 State-Changed-From-To 邮件记 open-closed 并附 By、When、Why，导言统计出六类节点与 closed->open 反向流转。 |
| V36.17.4.2 | 关闭理由的分类项 | 关闭理由的八成已修复：不适用 541 与无法复现 117 | 块面 CL-RM-500836 载 1996 年 12 月 8 日 PR 2173 以 Duplicate of PR 2100 关闭，导言统计已修复约占关闭的 78%，不适用 541 条、无法复现 117 条。 |
| V36.17.4.3 | 回应周期的分布带 | 首复中位从 6 天降到 0 天：1996 至 2002 年的四分位带收窄 | 块面 CL-RM-500837 载 PR 1746 表单含 Arrival-Date 与 State 字段，导言以原帖与首复邮戳配对，得首复中位由 1996 年 6 天降到 2002 年 0 天、四分位带收窄。 |
| V36.17.5.1 | 缺陷反馈的入口数 | PR 15818 表单的固定字段与 Class 七类计数 | 块面 CL-RM-500972 载 PR 15818 表单以 Number、Category、Class、Arrival-Date 等固定字段集中登记，导言统计 Class 七类中 change-request 10 424 与 sw-bug 3 366。 |
| V36.17.5.2 | 异常分类的粒度档 | 缺 pkg/* 即坏件：Satoshi 的安装层异常判定 | 块面 CL-RM-500973 载 1995 年 7 月 14 日维护者 Satoshi 拒绝为安装目标加新变量，指缺 pkg/* 的 Port 属坏件须修，导言给出构建 1 799、安装 851、运行 232 的三层帖数。 |
| V36.17.5.3 | 反馈循环的时延段 | 首次关闭中位 9 天降至 1 天：1997 至 2002 年的四分位带 | 块面 CL-RM-500974 载 1998 年 12 月 19 日 steve 以 feedback->closed 关闭 PR 并称超时、请带补丁重交，导言统计首次关闭中位由 1997 年 9 天降到 2002 年 1 天。 |
| V36.17.6.1 | 编译故障的成因谱 | kdelibs 重试即消失的编译故障与不可复现档 | 块面 CL-RM-500994 载 1998 年 2 月 17 日 kdelibs 的 PR 回复称故障重试后消失，当事人自述改过 PATH 并 source 与 rehash，仍疑头文件位置，最终无法复现。 |
| V36.17.6.2 | 链接错误的定位术 | 库在列而符号仍缺：ImageMagick 的 animate.o 报错与升级重编通过 | 块面 CL-RM-500995 载 1998 年 6 月 1 日 ImageMagick 编译记录报 animate.o 的 SetClientName 与 XGetScreenDensity 未定义符号，链接行列 X11 等库标志，后升级重编通过。 |
| V36.17.6.3 | 工具链版本的牵动效应 | gcc 3.0.2 对省略号传参的 mode_t 提升诊断 | 块面 CL-RM-500996 载 2002 年 1 月 4 日 esound 与 gcc 3.0.2 往来，esddsp.c 的 mode_t 经省略号被提升为 int，回应者判为真 bug 而 x86 上无害。 |
| V36.17.7.1 | 安装故障的场景表 | fetch 至 deinstall 八阶段与证据形态的一一对应 | 块面 CL-RM-501202 载 1998 年 5 月 10 日 Jordan Hubbard 就 tclX80 称其相当坏、装完可试 make package，导言据此列 fetch 至 deinstall 八阶段与证据形态。 |
| V36.17.7.2 | 运行期故障的两层处理 | FreeBSD 3.2 的 ld.so 缺失：compat22 兼容包的安装处置 | 块面 CL-RM-501203 载 1999 年 7 月 12 日 ports/12608 报 FreeBSD 3.2 缺 /usr/libexec/ld.so 致 Communicator 不能用，Brett Taylor 回应须装 compat22 包。 |
| V36.17.7.3 | 复现条件的记录项 | /var/db/pkg/VERSION 的年月日拼接与系统版本记录 | 块面 CL-RM-427108 载 1999 年 3 月 26 日 asami 提出以 /var/db/pkg/VERSION 记录系统版本、由年月日拼接，bsd.port.mk 以 BSDPORTMKVERSION 存所需版本、过旧即拒绝执行。 |
| V36.17.8.1 | 架构差异的故障类型 | pcemu 的 -DLITTLE_ENDIAN 与 machine/endian.h 重定义冲突 | 块面 CL-RM-501896 载 1995 年 4 月 18 日 Jeffrey Hsu 指出 pcemu 的 -DLITTLE_ENDIAN 与 machine/endian.h 冲突，多个 Port 同撞，判据失效。 |
| V36.17.8.2 | 工具链的耦合点位 | netrexx 的 PowerPC 平台之问：FreeBSD 不跑该架构 | 块面 CL-RM-501412 载 2000 年 4 月 17 日 Kris 回应 netrexx 的目标平台询问，称 FreeBSD 当时不跑 PowerPC，应去问 NetBSD。 |
| V36.17.8.3 | 交叉构建的硬约束 | 无机器可测的 UNIX 交叉件与 ports 冻结后提交 | 块面 CL-RM-501413 载 1997 年 3 月 6 日开发者自述建 DOS、SCO、Linux 交叉编译器，DOS 已就绪，UNIX 交叉件因无机器可测而延后并在 ports 冻结后提交。 |
| V36.17.9.1 | 升级路径的断点列 | 元数据先行于产物：集群构建受挫时的版本误判 | 块面 CL-RM-501451 载 2001 年 7 月 17 日讨论者以五步时序说明 PKGREVISION 与共享库版本 bump 错位，构建集群受挫时元数据已前进，用户误判链接对象。 |
| V36.17.9.2 | 环境变量的干扰路径 | Nils M Holm 在 port Makefile 设环境变量之问 | 块面 CL-RM-461910 载 Nils M Holm 询问 port Makefile 中设置环境变量的干净做法，以便 B 依赖构建时能读取所需的环境配置。 |
| V36.17.9.3 | 回退方案的可用性 | ilu 的 man 页安装方式改动与容易回退的判断 | 块面 CL-RM-501452 载 1998 年 8 月 20 日 ilu 维护者就 man 页安装方式改动称如有意愿容易回退，导言区分源码层可逆与二进制层旧包留存。 |
| V36.17.10.1 | 依赖解析的故障形态 | 无包不是 bug：apsfilter 维护者的刻意决定 | 块面 CL-RM-501502 载 1998 年 1 月 4 日 J Wunsch 就 apsfilter 无包回复，称 Makefile 有 NO_PACKAGE 并写明理由，是维护者兼作者的刻意决定而非 bug。 |
| V36.17.10.2 | 取档源的可用程度 | xzx 的 unfetchable distfile 与 GNU_CONFIGURE 改写 | 块面 CL-RM-501503 载 1998 年 10 月 9 日针对 xzx 的 unfetchable distfile，Sheldon 撤回旧补丁改以 GNU_CONFIGURE 并提醒 patch -E。 |
| V36.17.10.3 | 校验不符的处置链 | 手取源后仍校验不符：Anthony Hill 的 rsynth 与 xmcd 实测 | 块面 CL-RM-369012 载 1995 年 6 月 25 日 Anthony Hill 实测 rsynth 与 xmcd 手取源后仍报 checksum errors，xmcd 抓下 274361 字节后校验不符；CL-RM-308320 载 2014 年 7 月 25 日 make checksum 行为变化。 |
| V36.17.11.1 | 未归类邮件的残留 | 到达即归档：命令邮件与讨论邮件同址的残留 | 块面 CL-RM-501543 载 1998 年 2 月 14 日一封无主题邮件进入 freebsd-ports 档，正文只有 subscribe 命令，指向 null@mantar.slip.netcom.com。 |
| V36.17.11.2 | 归类边界的划线规则 | ports@FreeBSD.org 的唯一官方语言英语与 ports-jp 分设 | 块面 CL-RM-501544 载 2000 年 5 月 15 日 Akinori MUSHA 回复日语误投件，称 ports@FreeBSD.org 唯一官方语言是英语，日语或日本相关邮件应发 ports-jp@jp.FreeBSD.org。 |
| V36.17.11.3 | 未归类条目的史料价值 | Steve Price 的 C/C++ 数学库之问与离题自陈 | 块面 CL-RM-501545 载 1999 年 9 月 7 日 Steve Price 询问 C/C++ 可调用数学库并自陈可能离题，理由是以为 FreeBSD 树里已有该 Port 却找不到。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：8—20，均值 14.8
- 8—12 字 5/33（15.2%）；≥15 字 14/33（42.4%）；冒号副题 12/33；含“的” 32/33（97.0%）
