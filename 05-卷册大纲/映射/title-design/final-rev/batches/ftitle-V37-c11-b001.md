# 008-21 拟题批记 ftitle-V37-c11-b001（V37 第 11 章）

**批次**：`ftitle-V37-c11-b001`｜**卷**：V37｜**章**：第 11 章｜**题数**：50（保留 0／替换 50）
**来源**：`script/_tmp_title_stage/V37-c11.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V37.11.1.1 | src 树的提交权限 | Peter da Silva 的 2001 年 Usenet 回帖与 commit privs 自述 | 块面 CL-RM-026092 载 Peter da Silva 于 2001 年 12 月 21 日自述因维护 FreeBSD FAQ 仍持提交权限，故以该回帖与自述立题。 |
| V37.11.1.2 | 提交者指南的规范 | development(7) 指向的 Committer’s Guide：文档、port 与源码树三权限 | 块面 CL-RM-504607 与 CL-RM-504588 载 development(7) 指向 Committer’s Guide 且提交权限分文档、port、源码树三类，故以三类权限立题。 |
| V37.11.1.3 | 提交说明的体例表 | FreeBSD Journal 的提交说明专文与 git blame 标注 | 块面 CL-RM-504608 与 CL-RM-504589 载提交说明记录变更、git blame 以哈希与主题行标注每行，故以专文与标注立题。 |
| V37.11.1.4 | 评审与合并的门限 | ports 开发者比源码树更强的评审文化与 Phabricator 实例 | 块面 CL-RM-504609 与 CL-RM-504590 载有效评审需双方合作且 ports 评审文化更强并搭建 Phabricator 实例，故以评审文化与实例立题。 |
| V37.11.1.5 | 权限收回的程序表 | 提交权限的七步授予与 18 个月收回流转 | 块面 CL-RM-504610 与 CL-RM-504591 载 18 个月不活动后权限收回、回归时复权并配导师，另载授予七步，故以授予与收回立题。 |
| V37.11.2.1 | style(9) 的格式纪律 | style(9) 的 8 空格制表符与 acpi_GetInteger 接口 | 块面 CL-RM-056887 载 Nate Lawson 要求 8 空格制表符并改用 acpi_GetInteger，故以制表符与接口立题。 |
| V37.11.2.2 | cstyle 的自动检查 | 格式检查的前置：KNF、style(9) 与审计前格式化 | 块面 CL-RM-504592 载 Schwarze 称代码审计前需按 KNF 与 style(9) 重排，故以格式检查前置立题。 |
| V37.11.2.3 | KNF 风格的来源 | KNF 成文化的 1990 年 cstyle.tar.Z 与 style(9) 数十年沿用 | 块面 CL-RM-504593 与 CL-RM-504612 载 1990 年 cstyle.tar.Z 与 style(9) 数十年沿用，故以 KNF 成文化立题。 |
| V37.11.2.4 | 提交前的格式门限 | 格式门槛在提交前的拦截与合入界线 | 块面 CL-RM-504613 与 CL-RM-504594 载提交前须参 intro(9) 与 style(9)、越近现有风格越易获评审协助，故以拦截与合入界线立题。 |
| V37.11.2.5 | 风格争议的裁决例 | sbin/reboot/boot_i386.8 的拼写方言异议 | 块面 CL-RM-093832 载 Stephen McKay 于 1996 年 1 月 31 日就 boot_i386.8 英式拼写改美式提出异议，故以拼写方言之争立题。 |
| V37.11.3.1 | 邮件评审的协作做法 | 指名评审人与邮件征询：D41265 的双层协作 | 块面 CL-RM-123155 载 Rick Macklem 于 2023 年 8 月 1 日将 D41265 提交评审并邮件征询，故以指名评审人与邮件征询立题。 |
| V37.11.3.2 | Phabricator 的上线 | development(7) 文件清单中的三个 Phabricator 评审工具 | 块面 CL-RM-504614 与 CL-RM-504595 载 development(7) 文件清单列三个 Phabricator 评审工具，故以清单中的工具立题。 |
| V37.11.3.3 | 审查票的流转链条 | 审查票的流转：范围不变与另开拉取请求 | 块面 CL-RM-504615 与 CL-RM-504596 载评审期间拉取请求范围不变、扩大应另开且评审应及时响应，故以流转规则立题。 |
| V37.11.3.4 | 评审意见的归档法 | 评审意见随 Phabricator 归档的追溯线索 | 块面 CL-RM-504616 载提交说明元数据表列 Differential Revision 字段指向 Phabricator 评审 URL，故以归档与追溯立题。 |
| V37.11.3.5 | 平台更替的迁移开销 | 平台更替的文档代价：CVS 转 Subversion 与手册页修改 | 块面 CL-RM-504617 与 CL-RM-504598 载创始人选 CVS、2000 年 Subversion 带来压力且开发手册页随转换修改，故以文档代价立题。 |
| V37.11.4.1 | Kyua 的测试框架 | devel/kyua port 的 14 起 IGNORE 与 13.x 保留 | 块面 CL-RM-299856 载 Kristof Provost 同意 devel/kyua port 于 14 起标 IGNORE、仅留 13.x，故以退场条件立题。 |
| V37.11.4.2 | CI 的构建矩阵表 | Jenkins.FreeBSD.org 的 head、stable-11 与 amd64 组合 | 块面 CL-RM-504618 与 CL-RM-504599 载 Jenkins.FreeBSD.org 覆盖 head、stable-11 等分支与 amd64、i386 等架构，故以矩阵组合立题。 |
| V37.11.4.3 | tinderbox 的构建中断监测 | Dag-Erling Smørgrav 的 Tinderbox 2002 至 2014 年存续 | 块面 CL-RM-504600 与 CL-RM-504619 载 Tinderbox 由 Dag-Erling Smørgrav 于 2002 年启动、2014 年停止并为 Jenkins 独立后继，故以存续立题。 |
| V37.11.4.4 | 测试覆盖的度量法 | 用例结局的差分：aarch64 lib32 与 armv7 chroot 的 1021 行 | 块面 CL-RM-123157 载 Mark Millard 于 2023 年 8 月 1 日比较 aarch64 lib32 与 armv7 chroot 的 Kyua 用例结局并得 1021 行差异，故以差分立题。 |
| V37.11.4.5 | 回归测试的准入线 | tests(7) 的自动化测试与修改源码树时的缺陷、回归检测 | 块面 CL-RM-504620 与 CL-RM-504601 载 tests(7) 提供自动化测试以检测缺陷与回归，故以检测与回归套件立题。 |
| V37.11.5.1 | MFC 的维护者同意程序 | MFC 请求的两端：自测证据与 cherry-pick 被拒 | 块面 CL-RM-056862 与 CL-RM-123056 载 Gordon Bergling 请求 MFC 附自测、Rick Macklem 的 cherry-pick 被拒，故以两端立题。 |
| V37.11.5.2 | HEAD 到 STABLE 的行程 | CURRENT 到 STABLE 的分支切分与回并 | 块面 CL-RM-504602 载 main 代表 CURRENT、改动 cherry-pick 回 STABLE、发布分支从 STABLE 分出，故以切分与回并立题。 |
| V37.11.5.3 | 合并窗口的时限表 | FreeBSD 2015 年第三季度状态报告：10.2-RELEASE 9 周周期与提前两周 | 块面 CL-RM-504603 载 10.2-RELEASE 周期 9 周、自 code slush 起并提前两周，故以周期立题。 |
| V37.11.5.4 | 冲突解决的惯例集 | 12-STABLE 的 epoch(9) 与 iflib MFC 的版本表变迁 | 块面 CL-RM-504623 与 CL-RM-504604 载 12-STABLE 的 epoch(9) 六条与 iflib 三条 MFC 后的版本表条目，故以版本表立题。 |
| V37.11.5.5 | 稳定分支的守护法 | STABLE 的定位：主要发布依据而非最终用户资源 | 块面 CL-RM-504605 与 CL-RM-504624 载 STABLE 为主要发布依据的开发分支、非最终用户资源且争议修复在列表公告，故以定位立题。 |
| V37.11.6.1 | 发布工程团队的建制 | 发布镜像的四处报错：make memstick、NO_ROOT、delete-old 与证书扫描 | 块面 CL-RM-147965 载 make memstick 失败、CL-RM-056307 载 NO_ROOT 路径含 .. 段、CL-RM-056312 载 delete-old 遗留旧文件、CL-RM-056323 载 ecpubkey.pem 中断安装，故以四处报错立题。 |
| V37.11.6.2 | 版本命名的规则表 | Handbook 表 41 的对应：X.Y-RELEASE 归 releng/X.Y 与 STABLE 的 ABI 不变 | 块面 CL-RM-504606 载 Handbook 表 41 列 X.Y-RELEASE 对应 releng/X.Y、X.Y-STABLE 对应 stable/X 且 STABLE 指 ABI 不变，故以表 41 的对应立题。 |
| V37.11.6.3 | 公告文稿的体例表 | 14.0-RELEASE 公告的日期、团队、版本、亮点与两条链接 | 块面 CL-RM-504657 载 14.0-RELEASE 公告写明日期、由发布工程团队发布且为 stable/14 首个发布，CL-RM-504658 载其体例依次给出发布说明、勘误表与 releng 页面链接。 |
| V37.11.6.4 | 发布日程的协调法 | 周期开始前约两个月的日程决定与三类里程碑 | 块面 CL-RM-504659 载发布工程团队在周期开始前约两个月决定日程，CL-RM-504660 载日程含冻结、分支与构建三类日期。 |
| V37.11.6.5 | 质量门禁的责任人 | 质量门禁的三张责任表 srcmgr@、doceng@ 与 portmgr@ | 块面 CL-RM-504661 载 Committer’s Guide 列 src 归 srcmgr@、doc 归 doceng@、ports 归 portmgr@，CL-RM-504662 载 portmgr 政策由 core 通过 charter 控制。 |
| V37.11.7.1 | Ports 树工程的 QA 流程 | poudriere 维护 jail 的自动化测试与宿主状态隔离 | 块面 CL-RM-504663 载 Porter’s Handbook 要求各阶段无警告并称 poudriere 维护 jail 可在不影响宿主状态下测试，CL-RM-504664 载 stage-qa 与 check-plist 检查 STAGEDIR 与 pkg-plist 对应项。 |
| V37.11.7.2 | poudriere 的批量校验 | poudriere 单任务构建 lang/gcc12 的 lto1 被杀链条 | 块面 CL-RM-123172 载 Matthias Apitz 于 2023 年 8 月 12 日报告 8 核 16 GB 的 Dell R210 上单任务构建 lang/gcc12 时 lto1 因线程等待分配页过久被杀，故以该链条立题。 |
| V37.11.7.3 | port 管理者的职责 | portmgr 的三项职责：Ports 树方向、包构建与人事事务 | 块面 CL-RM-504665 载 Ladan 讲稿称 Ports Management Team 负责 Ports 树总体方向、包构建与人事并拥有全部 Mk/，CL-RM-504666 载 core 由活跃开发者每两年选举。 |
| V37.11.7.4 | 构建中断的分类表 | Tinderbox 的 PHP 分散运行与 Poudrière 的 Shell 集中运行 | 块面 CL-RM-504667 载 Tinderbox 以 PHP 写、分散运行，Poudrière 以 Shell 写、在 FreeBSD 集群集中运行，CL-RM-504668 载集群为 main 与 quarterly 的 Tier 1 与部分 Tier 2 架构每周多次构建。 |
| V37.11.7.5 | 包质量的门槛线值 | 包质量门槛的四道检查命令与 stage-qa 的 strip 警告 | 块面 CL-RM-504669 载 Porter’s Handbook 给出 make stage、check-plist、stage-qa 与 package 命令链，CL-RM-504670 载 stage-qa 建议以 post-install 行修复 strip 警告。 |
| V37.11.8.1 | Handbook 的维护程序 | Handbook 移入源码树的主张与 13.0、12.2、11.4 的版本覆盖 | 块面 CL-RM-122919 载 Mehmet Erol Sanliturk 主张把 Handbook 移入源码树并按当前版本维护且手册只覆盖 13.0、12.2 与 11.4，CL-RM-056317 与 CL-RM-056325 载 etcupdate 引导说明位置与冲突确认。 |
| V37.11.8.2 | man 页的同步机制 | mdoc(7) 标记语言与手册页的持续更新 | 块面 CL-RM-504672 载 Block 文章称手册页是快速参考、持续更新改进且多用 mdoc(7)，CL-RM-504671 载所有提交者可提交 src 树手册页等文档改动。 |
| V37.11.8.3 | release notes 的成文 | Relnotes 行设为 yes 与 src 根 RELNOTES 文件的汇总 | 块面 CL-RM-504673 载 Committer’s Guide 称用户可见变化等发布说明候选应设 Relnotes 行为 yes 且细节可写进 src 根 RELNOTES 文件，CL-RM-504674 载 14.0 发布说明摘要。 |
| V37.11.8.4 | 文档翻译的协作网 | PO 文件翻译方法：2012 年的讨论与 2015 年的可用系统 | 块面 CL-RM-504675 载 Block 文章称 2012 年 Abthorpe 与 Reuschling 讨论 PO 文件翻译方法、2015 年有可用系统，CL-RM-504676 载 2021 年第二季度状态报告称 Weblate 文档项目对公众开放并复用原 DocBook 译文。 |
| V37.11.8.5 | 文档工程的版本对齐 | Handbook 摘要的版本覆盖：15.0、14.4 与 13.5-RELEASE | 块面 CL-RM-504677 载 Handbook 摘要称本书涵盖 15.0-RELEASE、14.4-RELEASE 与 13.5-RELEASE，CL-RM-504678 载 2021 年第二季度状态报告称网站翻译暂未通过 Weblate 发布以免返工。 |
| V37.11.9.1 | GNATS 的缺陷库 | Walnut Creek CD-ROM 时期的 core 团队与 GNATS 启用 | 块面 CL-RM-504679 载治理专文称最初所有人可提交 CVS、后创建 core 团队并启用 GNATS，CL-RM-504680 载 Eugene Grosbein 称 1999 年开始用 GNATS 提交问题报告、PR 15301 是第一个。 |
| V37.11.9.2 | 缺陷跟踪的迁移决策 | GitHub 只读存在与议题移入 Phabricator 或 Bugzilla | 块面 CL-RM-504681 载缺陷跟踪起初用 GNATS、后用 Bugzilla 但评审较大改动不足，CL-RM-504682 载 GitHub 上开的 PR 与议题必须先移到 Phabricator 或 Bugzilla 才能提交进 Subversion。 |
| V37.11.9.3 | Bugzilla 的上线准备 | Bugzilla 的 New 按钮与摘要前的 port 名前缀 | 块面 CL-RM-504683 载 FreeBSD Journal 文章称提交流程为登录后点 New 开新 PR 并在摘要前加 port 名，CL-RM-504684 载 Bugzilla 提交缺陷、Phabricator 评审源码改动两种方式。 |
| V37.11.9.4 | 工单数据的保全法 | GNATS 数据库的 51156 个 PR 与 6082 个唯一报告人 | 块面 CL-RM-504686 载 2005 年论文称邮件列表档案确定 6082 个唯一报告人、16115 个问题而 GNATS 数据库有 51156 个 PR，CL-RM-504685 载数据取自 CVS 仓库、缺陷报告数据库与邮件归档且每个 PR 分配参考编号。 |
| V37.11.9.5 | 平台更替的使用反馈 | Phabricator 的 URL 归档与私下邮件线程的局限 | 块面 CL-RM-504688 载代码评审专文称 Phabricator 归档评审讨论并可从提交 URL 找到而私下邮件线程只留在参与者处，CL-RM-504687 载 ports 报告称切换到 Bugzilla 后仍有边角情况待打磨但开发者相当满意。 |
| V37.11.10.1 | 14.0 的发布时点 | stable/ 分支改动显著增长后的下一版发布 | 块面 CL-RM-504690 载发布工程文档称经过数月且 stable/ 分支改动显著增长后就到了发布下一版的时候，CL-RM-504689 载 14.0-RELEASE 公告的献词与架构列表。 |
| V37.11.10.2 | stable-14 分支的建立 | 每两年从 main 切出的 dot-zero 发布与 stable/14 | 块面 CL-RM-504691 载发布工程文档称 stable/ 发布之间约每两年直接从 main 切出一个发布，CL-RM-504692 载 14.0 发布说明称该发布是 14-STABLE 创建以来的最新点。 |
| V37.11.10.3 | 14.x 的特性集 | 14.0 与 14.1 共用包集与最早受支持分支的构建机 | 块面 CL-RM-092676 载 Matthew Seaman 于 2024 年 8 月 4 日解释官方包按大版本分支统一构建、14.0 与 14.1 的包都在 14.0 系统上生成，故以包集与构建机立题。 |
| V37.11.10.4 | 发布工程的交接单 | Glen Barber 的辞职与 Colin Percival 的接任副手 | 块面 CL-RM-504693 载 Glen Barber 公告邮件称辞去 Release Engineering Team Lead 由 Colin Percival 接任、他担任副手，CL-RM-504694 载 Committer’s Guide 称发布工程团队在代码冻结期间有最终决定权。 |
| V37.11.10.5 | 版本升级的用户告知 | pam_opie.so 缺失、udp6_bind 的 panic 与启动分区过小 | 块面 CL-RM-123167 载 pam_opie.so 缺失报错、CL-RM-092623 载 udp6_bind 与 kern_bindat 的 panic、CL-RM-092626 载启动分区过小使 freebsd-update 失效、CL-RM-092679 载三方合并只在版本升级时提供。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：8—21，均值 14.7
- 8—12 字 8/50（16.0%）；≥15 字 23/50（46.0%）；冒号副题 14/50；含“的” 48/50（96.0%）
