# 008-21 拟题批记 ftitle-V29-c3-b001（V29 第 3 章）

**批次**：`ftitle-V29-c3-b001`｜**卷**：V29｜**章**：第 3 章｜**题数**：35（保留 0／替换 35）
**来源**：`script/_tmp_title_stage/V29-c3.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V29.3.1.1 | 名称早期用例的会议录考订 | 名称早期用例的两条线索：1983 年 9 月号 USENIX 会刊与 1977 年 Joy 磁带口述 | 正文两块为 1983 年 9 月号 USENIX 会刊刊出 2.9BSD 发行说明（CL-1-00632，L4）与讲者口述 1977 年 Joy 将改动汇成磁带并命名 BSD（CL-15-1548，L1 存疑），旧题未点出会刊与口述两条线索。 |
| V29.3.1.2 | 全称与简称并用的正式与口头分工 | BSD 全称的两处纠正：Gibbs 与 Sutter 对错误展开的辨正 | 正文两块为 Justin Gibbs 纠正 BSD 全称为 Berkeley Software Distribution 而非 Development（CL-RM-199425）与 Gregory Sutter 澄清其非 Berkeley Systems（CL-RM-287698），旧题未点出两处纠正的对象。 |
| V29.3.1.3 | 数次发行之后固定的名称形态 | BSDI 公司信息的两次给出：全称、科罗拉多泉地址与联系人 | 正文两块为 BSDI 非免费系统的公司全称、科罗拉多泉地址与官网（CL-RM-050251）及 Andy Stefancik 给出 BSDI 全称与 Kolstad、Karels、Polk 联系方式（CL-RM-054031），旧题未点出 BSDI 公司资料。 |
| V29.3.1.4 | 名称与多机构关联的逐层说明 | Unix98 pty 与 X Windows 的称谓来源：Kettenis 与发帖人两则说明 | 正文两块为 Mark Kettenis 解释 Unix98 pty 命名取自 SUS 简称以区别 BSD 风格（CL-RM-311282）与发帖人自述 X Window System 书面、X Windows 口头的偏好（CL-RM-350704），旧题未点出这两个术语。 |
| V29.3.1.5 | 名称史研究余地中的新材料补入 | 缩写展开的两则戏言：EATA 控制器与 proc 的全称戏解 | 正文两块为 Ignatios Souvatzis 请对方展开 EATA 等缩写（CL-RM-112499）与 Patrick Schaaf 戏称 proc 可解作 Portable Runtime Operation Control（CL-RM-112985），旧题未点出缩写展开与戏解。 |
| V29.3.2.1 | 缩写首现年代的会议文献考订 | 缩写的澄清与评审：KNF 全称 Kernel Normal Form 与 Kerberos5 章节 | 正文两块为 naddy 澄清 KNF 即 Kernel Normal Form（CL-RM-470905）与 Martin Heinen 内联评审 Kerberos5 章节并要求展开缩略语（CL-RM-158084），旧题未点出 KNF 与 Kerberos5 章节。 |
| V29.3.2.2 | 缩写传播论文手册邮件的媒介链 | 命名讨论中的两例取名：restoreit 改名与 bpfilter 设备 | 正文两块为 Terry Lambert 议将 restore 改名 restoreit 以复用 fixit（CL-RM-352967）与 Jordan K. Hubbard 命名通用包过滤器设备为 bpfilter（CL-RM-352979），旧题未点出这两个新名。 |
| V29.3.2.3 | 缩写与全称的日常正式功能分工 | 过时缩写与全称之选：NBPG 改 PAGE_SIZE 与 B_MEDIASYNC 命名 | 正文两块为 NBPG 作为每页字节数过时名称应改用 PAGE_SIZE（CL-RM-231120）与 Jaromir Dolecek 认可 B_MEDIASYNC 并称全称优于缩略词（CL-RM-233760），旧题未点出 NBPG 与 B_MEDIASYNC 两例。 |
| V29.3.2.4 | 外部使用者接受曲线的两阶段 | 缩写哈希的歧义与宏定义边界：40cd7bc 与 -Di386 两例 | 正文两块为 Tobias Kortkamp 定位 libretro/picodrive 缩写哈希歧义并改用完整哈希（CL-RM-353426）与 Nate Williams 说明 -ansi 下不再定义 -Di386（CL-RM-352910），旧题未点出哈希歧义与宏定义边界。 |
| V29.3.2.5 | 缩写史文本用例的薄弱标注 | 缩写长度的判据：7 位哈希之辨与 csh 提示符元字符 | 正文两块为 J Wunsch 说明纯 csh 提示符目录元字符为 %（CL-RM-352771）与 Mathieu Arnold 反对把哈希随手截成前 7 位而主张由 git 判定缩写长度（CL-RM-353332），旧题未点出 7 位哈希之辨与 csh 元字符。 |
| V29.3.3.1 | 编号序列的起点与年份证据 | 版本编号方案的沿用：3.0 选定至 4.4 与 x.2 稳定惯例 | 正文两块为 Jordan K. Hubbard 称 3.0 已选编号方案并沿用至 4.4（CL-RM-269255）与 Doug Barton 称新分支到 x.2 才被视为稳定（CL-RM-092838），旧题未点出 3.0 至 4.4 与 x.2 惯例。 |
| V29.3.3.2 | 编号对应发行批次而非功能 | 奇偶版本惯例与其纠正：4.4BSD-Lite2 的例外与 minor release 之辨 | 正文两块为 Terry Lambert 称 BSD 奇偶小版本分工因诉讼在 4.4BSD-Lite2 被打破（CL-RM-092839）与 Joerg Sonnenberger 纠正小版本升级为另一 minor release（CL-RM-236592），旧题未点出 4.4BSD-Lite2 例外与 minor release 之辨。 |
| V29.3.3.3 | 惯例延续使序列可读的长期性 | NetBSD 编号用语的两则记录：1.6.X 改称 maintenance release 与 1.5.2 发布 | 正文两块为 NetBSD 自 1.6.X 后 minor release 改称 maintenance release 并更新 bsd-family-tree（CL-RM-185063）与 Vierling 于 2001 年 9 月 23 日发布 NetBSD 1.5.2 及纪念 T 恤（CL-RM-021010），旧题未点出这两则编号用语记录。 |
| V29.3.3.4 | 分支自立后的编号断裂与重排困难 | 版本比较规则与错位个案：pkg version 字母序与 uname 报 6.2 之错位 | 正文两块为 Mathieu Arnold 说明点分标签内字母排在数字之前使 gYYYYMMDD 排序在 0 之前（CL-RM-353084）与 uname 报 6.2 而内核时间戳似 7 的错位（CL-RM-352296），旧题未点出版本比较规则与错位个案。 |
| V29.3.3.5 | 批次号与功能号区分的解读要领 | 版本号更正与端口命名：GCC 2.4.5 与 postfix 系列的分工 | 正文两块为 Charles M. Hannum 更正 GCC 版本号为 2.4.5 而非 1.4.5（CL-RM-352997）与 Vivek Khera 就 postfix 端口版本编号征询意见并列出 postfix1、postfix 与 postfix-current 分工（CL-RM-106172），旧题未点出这两例版本号。 |
| V29.3.4.1 | 词源考自动力学传统的追溯 | daemon 的词源与用法：讲者口述半神之义与 sendmail 读 .forward | 正文两块为 J Wunsch 引 Eric Allman 的 READ_ME 称 daemon 读 .forward 为安全特性（CL-RM-352828）与讲者口述 daemon 并非 demon 而为半神之义（CL-15-1602，L1 存疑），旧题未点出 daemon 用法与词源两则材料。 |
| V29.3.4.2 | 术语经分时系统进入通用语汇的路径 | BSD daemon 本无名字：Chuck 与 Chucky 称呼之误与 beastie 之名 | 正文两块为 George Reid 澄清 BSD daemon 本无名字而可称 beastie（CL-RM-097783）与引述 Jordan Hubbard 请求勿用 Chucky 称呼（CL-RM-071640），旧题未点出 Chuck 与 Chucky 称呼之误。 |
| V29.3.4.3 | 插画师应约创作形象的经过 | Beastie 定名与手持物之辨：讲者口述定名经过与 fork 双关 | 正文两块为讲者口述 Beastie 定名及命名者身份无从确证（CL-15-1601，L1 存疑）与 Bill Moran 称 Beastie 手持叉子为 fork 双关（CL-RM-092840），旧题未点出定名经过与叉子双关。 |
| V29.3.4.4 | 名称先于形象而形象强化传播 | T 恤话题的两则戏言：跨物种交流与织毛衣企鹅图案 | 正文两块为 Perry Metzger 就 T 恤话题称跨物种交流为社群本色（CL-RM-112807）与 Mason Loring Bliss 戏议怀孕织毛衣企鹅图案（CL-RM-112862），旧题未点出两则 T 恤戏言。 |
| V29.3.4.5 | 用法从文档扩展到商品的范围 | 商标条款与周边：基金会许可非商业制作 T 恤、贴纸与帽子 | 正文两块为基金会商标条款许可非商业制作 T 恤、贴纸与帽子（CL-RM-506248）与 Paul Goyette 戏问何处可购该 T 恤（CL-RM-112812），旧题未点出商标条款与周边制作。 |
| V29.3.5.1 | 插图的作者归属辨 | 吉祥物名与图案之辩：Hexley 的误拼来源与 Tux、Beastie | 正文两块为 Rahul Siddharthan 称 Hexley 之名系 Huxley 的误拼（CL-RM-092813）与 Perry E. Metzger 戏为 Tux 与 Beastie 图案辩护（CL-RM-112809），旧题未点出 Hexley 与两吉祥物图案。 |
| V29.3.5.2 | 使用许可的实际状况 | 认证标志与商标登记：shrink wrap 贴标与 Walnut Creek CDROM | 正文两块为 Greg Lehey 议商用软件厂商在 shrink wrap 贴 FreeBSD 认证标志（CL-RM-198992）与 Gary Swearingen 查 USPTO 称 FreeBSD 商标属 Walnut Creek CDROM（CL-RM-092815），旧题未点出认证标志与商标登记。 |
| V29.3.5.3 | 商业使用的边界争议 | 公司登记与 UNIX 商标：FreeBSD Inc. 的加州注册与 SCO 商标 | 正文两块为 Ulf Zimmermann 查出 FreeBSD Inc. 为加州公司 C1948888 而 2003 年已 suspended（CL-RM-092814）与 greywolf 回应 UNIX 衰败之论并注明 UNIX 为 SCO 商标（CL-RM-112797），旧题未点出公司登记与商标归属。 |
| V29.3.5.4 | 商标化的尝试与结果 | SPARC 命名与 siop 驱动：SPARC International 律师函与 NCR 商标 | 正文两块为 1997 年 6 月 SPARC International 律师认定 SPARC/Linux 等命名构成商标问题并波及 NetBSD/sparc（CL-RM-011366）与 Manuel Bouyer 就 siop 命名与 NCR 商标回应（CL-RM-117997），旧题未点出 SPARC 与 NCR 两例商标问题。 |
| V29.3.5.5 | 权利主张的演变脉络 | 认证方案与 BSDDay 授权：Paul Robinson 的书面计划与阿根廷 | 正文两块为 Paul Robinson 自述两年前为雇主设计 BSD 专项认证方案并写成书面计划（CL-RM-092827）与 Sdavtaker 称阿根廷继巴西后第二个办 BSDDay 并获 BSDCertification 授权（CL-RM-196495），旧题未点出书面计划与 BSDDay 授权。 |
| V29.3.6.1 | 认证推广计划的史料甄别 | BSD Certification Group 的两份发布：首份新闻稿与认证项目路线图 | 正文两块为 Dru 发布 BSD Certification Group 首份新闻稿启动 BSD 认证倡议（CL-RM-196320）与 Jeremy C Reed 转认证项目路线图源于 7 月任务分析调查（CL-RM-196209），旧题未点出新闻稿与路线图两份发布。 |
| V29.3.6.2 | 旧报线索的可靠性边界 | BSDA 认证的募资与考纲：35000 美元首轮募资与 2006 年第二季度计划 | 正文两块为 Dru 转 BSD Certification Group 启动 35000 美元首轮募资用于 BSDA 认证考试（CL-RM-196212）与 BSD Certification Group 公布 BSDA 入门考试目标并计划 2006 年第二季度启动（CL-RM-196351），旧题未点出募资与考纲。 |
| V29.3.6.3 | 收费发行与组织购买的可核事实 | 授权价格与支持计划：BSDI 约 1000 美元与 ScholarPac 年费 11000 美元 | 正文两块为求购 BSDI 1.1 以上合法授权者称 16 用户以下版本约 1000 美元（CL-RM-030881）与华盛顿大学 ScholarPac 计划 50 至 300 套系统年费 11000 美元（CL-RM-060594），旧题未点出这两项价格。 |
| V29.3.6.4 | 计划得失叙述的证据限度 | CLU 与 Andrew 的分发条款：教育许可、100 美元分发费与 4.2BSD | 正文两块为 Scheifler 称 CLU 语言系统可用于 4.2BSD VAX 且教育许可免费（CL-RM-014936）与 CMU Andrew 系统 Release 1 分发公告含 IBM 版权与 100 美元分发费（CL-RM-011647），旧题未点出 CLU 与 Andrew 两例分发条款。 |
| V29.3.6.5 | 存疑对象的标注层级 | UNIX 专刊定价与 370 编译器行情：BSTJ 单册 17 美元与三家报价 | 正文两块为 BSTJ 1984 年 10 月 UNIX 专刊单册价降至 17 美元并赠 6 册（CL-RM-011645）与 Bennett Todd 考 370 C 编译器三家报价（CL-RM-022910），旧题未点出专刊定价与编译器行情。 |
| V29.3.7.1 | 记录中的参与类型 | 业余人士参与与驱动补丁：FreeBSD 2.1 文档之问与 Realtek 8139 | 正文两块为 Andrew Soroka 代澳洲业余人士问 FreeBSD 2.1 获取渠道与文档（CL-RM-352790）与多位贡献者讨论 Realtek 8139 PCI vendor 0x1904 匹配补丁提交（CL-RM-471976），旧题未点出这两则参与记录。 |
| V29.3.7.2 | 采纳与拒绝的实际标准 | 钩子与积压：py3 端口新增之阻与老端口提交积压之议 | 正文两块为 Philip Paeps 发现阻止新增 py3 系列端口的钩子（CL-RM-353111）与老端口提交积压及按类别分配维护责任人之议（CL-RM-469662），旧题未点出钩子与积压。 |
| V29.3.7.3 | 署名与致谢的处理成例 | archivers/lha 的责任人交接：PR 57319 的转出与接手 | 正文两块为 Andrey Chernov 在 PR 57319 转出 archivers/lha 责任人（CL-RM-106084）与 Norikatsu Shigemura 在同 PR 接手该端口（CL-RM-106085），旧题未点出 archivers/lha 与 PR 57319。 |
| V29.3.7.4 | 参与边界的争议事项 | 贡献者名单邮箱更新与 gcc 报错：edwin@mavetju.org 与 RELENG_6 | 正文两块为 Edwin Groothuis 请求更新贡献者名单中自己过时邮箱（CL-RM-473316）与署名 corecode 的 Simon 分析 RELENG_6 上 gcc 报错（CL-RM-106563），旧题未点出名单邮箱与 gcc 报错。 |
| V29.3.7.5 | 可证与不可证的界线 | OpenBSD 分支与贡献者规模：单一 current 与无独立 STABLE | 正文两块为 Dave Uhring 称 OpenBSD 只有 current 而无独立 STABLE（CL-RM-105813）与同人解释 OpenBSD 贡献者远少于 FreeBSD（CL-RM-105855），旧题未点出 OpenBSD 分支结构与贡献者规模。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：14—24，均值 19.2
- 8—12 字 0/35（0.0%）；≥15 字 34/35（97.1%）；冒号副题 35/35；含“的” 22/35（62.9%）
