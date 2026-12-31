# 008-21 拟题批记 ftitle-V42-c2-b001（V42 第 2 章）

**批次**：`ftitle-V42-c2-b001`｜**卷**：V42｜**章**：第 2 章｜**题数**：21（保留 2／替换 19）
**来源**：`script/_tmp_title_stage/V42-c2.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V42.2.1.1 | MD 与 MI 的两区划分 | Demetriou 的 HWRPB 校验和函数复核：必要性与归属 | 正文仅 1998 年 1 月 Demetriou 一条：疑 HWRPB 校验和函数之必要、谓其置于 alpha_cpu.h 不妥，声明应归 rpb.h；官方页两区划分不在正文。 |
| V42.2.1.2 | 单一驱动的多平台复用 | DECstation 移植中 px 驱动未 MI 化的改造难易 | 正文仅 1999 年 1 月 Thorpe 一条：DECstation 的 px 驱动未 MI 化而改造不难，并及 PMAG-C 板与 DECstation 3000/400；官方页单一驱动复用不在正文。 |
| V42.2.1.3 | 驱动一次编写的规范地位 | bus_space(9) 手册与 Thorpe 邮件的规范层对勘 | 正文以 bus_space(9) 手册两级目标与 Thorpe 1996、1998 年三封邮件对读，记屏障补齐、tcds 改用 bus_space 与 BUS_SPACE_DEBUG；旧题规范地位系自造。 |
| V42.2.1.4 | 架构独立的制度化路径 | 复用 MD 代码须连带 MI 设施：Lambert 的 1997 年之论 | 正文仅 1997 年 5 月 Lambert 一条：复用 NetBSD/alpha 的 MD 代码须连带 MI 代码，因 MD 用 MI 设施、MI 又依赖 MD；tier 制度化不在正文。 |
| V42.2.1.6 | 分层清理的持续状态 | Alpha 的 MI SCC 驱动重整与 8200 多处理器支持 | 正文仅 1999 年 1 月 Thorpe 一条：重整 Alpha 的 MI SCC 驱动以令 8200 支持多处理器，修好 ioasic 挂接并设为默认；旧题分层清理不在正文。 |
| V42.2.2.1 | portmaster 职责的载明文件 | Thorpe 出任 port-alpha 的 co-portmaster：Harvey 的欢迎与开发机征集 | 正文仅 Harvey 在 port-alpha 一条：欢迎 Thorpe 出任维护者与 co-portmaster，并征集一两台 21164 ev5 以上开发机；维护人页职责不在正文。 |
| V42.2.2.3 | 维护记录的两页互证 | SPARC port 维护分工的两页互证：Demetriou 与 Hannum | 正文以 de Raadt 存档块 16 与块 61 对读：1995 年 4 月 Demetriou 答 Theo 的 CVS 请求，5 月 Hannum 列 port-sparc 沿革清单，分处置权、访问与改动三层。 |
| V42.2.2.4 | 1990s 世代的移植者群 | 1.3 发行确认与 BETA 构建：Sampson 的 portmaster 职责 | 正文仅 Sampson 在 port-alpha 一条：1.3 正式发行将会存在，其自承承担 portmaster 大部分职责、BETA 集在构建；早年 port 导入年表不在正文。 |
| V42.2.2.5 | 缺主 port 的支持边界判定 | sun2 与 sparc 的 portmaster 缺位：2009 年 Attic 拟移中的辨析 | 正文仅 2009 年 11 月 12 日 Kantee 一条：sun2 长期被忽视且无 portmaster，sparc 因自有 MACHINE_ARCH 亦无；官方页支持边界不在正文。 |
| V42.2.2.6 | 维护人制度与世代划分 | Zandijk 接任 acorn32 的 portmaster：引导器与安装内核版本失配 | 正文仅 2002 年初 Zandijk 在 acorn32 列表一条：自承已接任该 port 的 portmaster，并释引导器与安装内核版本失配；世代划分不在正文。 |
| V42.2.3.3 | 新世代导入的年表记录 | port-arm26 邮件列表于 2002 年随端口更名改称 acorn26 的通告 | 正文仅一条 L4 记载，述 2002 年初 Jorvang 通告 port-arm26 邮件列表随端口更名改称 port-acorn26；题旨所称导入年表无正文支撑，故按实际内容降级拟题。 |
| V42.2.4.6 | 邮件档与名单页交叉 | 邮件档与名单页交叉：未署名参与者的六步识别 | 正文以 matthew green 2009-11-30 与 2010-03-08 两帖为样本，立六步交叉步骤；旧题止于交叉二字，未明对象与步骤。 |
| V42.2.5.1 | 官方自述的措辞层次 | 可移植一词在项目层、子系统层与工程层的三种措辞 | 正文以 VanLoon 1994 年帖、Merino 的 pkg_comp 提案与 OS/2 移植请求分述三层措辞，并自承材料均非官方页面；旧题官方自述不确。 |
| V42.2.5.4 | 自述形容词的层级差 | 1.5 与 1.6 公告中最高级口号与程度副词的两层表述 | 正文以 1.5 与 1.6 公告对照，述 most portable 口号与 highly portable 内核描述分属两层，口号稳定而计数单位变动；旧题层级差不成词。 |
| V42.2.5.6 | 年代与页面的对勘 | NetBSD 1.5 发行源码与 CVS 检出的版本差异 | 正文仅一条 L4 记载，述 2001 年 2 月 3 日 Chadalavada 报告 ftp 源码与 CVS 检出在 sys 下不同；无年代与页面对勘，故按实际内容拟题。 |
| V42.2.6.1 | 中止个案的早期记录 | Core 由 Kantee 代表发出的 sun2 与 playstation2 移除通告 | 正文仅一条 L4 记载，述 2009 年 11 月 12 日 Kantee 代表 Core 通告 sun2 与 playstation2 移入 Attic；题旨所称 pc532 不在正文，故降级拟题。 |
| V42.2.6.2 | 移除时点的年表可考 | playstation2 移除判据 usable state 与两个中止时点 | 正文述 2009 年 Kantee 移除公告与 usable state 判据，及 2019 年 Villard 合并 MIPS 列表；旧题年表可考为谓语句，年表未见于正文。 |
| V42.2.6.3 | Attic 机制与移除去处 | 移除去处的三层：源码 Attic、列表归并与发行收录 | 正文据 2015 年 acorn26 移除通告与 2019 年 port-arc 列表关闭公告，归出源码、列表与发行三层去处；旧题 Attic 机制超出材料。 |
| V42.2.6.4 | 生命末期的缓冲层 | FreeBSD Platforms 页 Tier 分级表与 Unsupported 末版表 | 正文据 FreeBSD Platforms 页 ref 3920 的 Tier 1 至 3 表与末版表，述 i386 与 ARMv6 退出；旧题缓冲层为归纳读法，未明平台。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |
| V42.2.1.5 | 可移植目标的逐年对读 | 正文以 1994 年 VanLoon、2000 年 Tinguely 与 2005 年 Hansteen 三段文本对读可移植目标的措辞漂移；旧题逐年对读与正文相合，通顺过门禁。 |
| V42.2.4.3 | 组外开发者的实质投入 | 正文以 1995 年 6 月 21 日 Demetriou 在 core 邮件列表的说明为据，de Raadt 存档 ref 2788 块 47，述多数贡献者无源码树访问权；正文自引本节标题，旧题与文相合。 |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：10—22，均值 15.4
- 8—12 字 3/21（14.3%）；≥15 字 13/21（61.9%）；冒号副题 9/21；含“的” 19/21（90.5%）
