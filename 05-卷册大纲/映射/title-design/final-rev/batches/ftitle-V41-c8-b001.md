# 008-21 拟题批记 ftitle-V41-c8-b001（V41 第 8 章）

**批次**：`ftitle-V41-c8-b001`｜**卷**：V41｜**章**：第 8 章｜**题数**：35（保留 7／替换 28）
**来源**：`script/_tmp_title_stage/V41-c8.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V41.8.1.1 | Packages 集合的源头 | pkgsrc 的源头：1997 年 10 月导入、pkg_install 先导与 FreeBSD Ports 派生 | 十周年专题载 1997 年 10 月 3 日 Alistair Crooks 创建 pkgsrc 并源自 FreeBSD Ports；旧题未及时点与来源。 |
| V41.8.1.3 | 包描述文件的字段约定 | 描述文件字段表：Makefile 变量、pkg-descr 与 pkg-plist | Porter Handbook 最小 Makefile 列 PORTNAME、DISTVERSION 等变量；旧题“字段约定”末二字与卷内三题撞簇，改拟。 |
| V41.8.1.4 | 从集合到框架的蜕变 | 集合到跨平台框架：1999 年 Solaris 与 2001 年 Mac OS X 的移植 | Alistair Crooks 1999 年移植 Solaris 2.6、2001 年扩至 Mac OS X；旧题“蜕变”为比喻。 |
| V41.8.1.5 | 早期生态的规模天花板 | pkgsrc 的 7300 包规模：平台摊薄与人力渐进的双重上限 | 访谈载 pkgsrc 7300 包，起步仅 Crooks 与 Feyrer 两人，Hubbard 称 scaling 最大难题；旧题“天花板”口语化。 |
| V41.8.2.1 | pkgsrc 框架的成型标识 | 框架成型的标识：buildlink 统一构建与一致的包编号 | Crooks 视 Johnny C. Lam 的 buildlink 为首要创新，并以包编号与 1998 年通配符支撑依赖；旧题“成型标识”过虚。 |
| V41.8.2.2 | 包描述的元数据骨架 | 版本、依赖与许可：pkgsrc 包描述的元数据字段 | 正文述一致包编号、DISTVERSION 0.10 派生 gtkmumble-0.10 与 LICENSE_PERMS；旧题“骨架”为比喻，未点出字段。 |
| V41.8.2.3 | 构建框架的分段设计 | NetBSD 构建框架的跨架构交叉编译：2006 年 Andrew Reilly 的评述 | 仅 2006 年 1 月 23 日 Andrew Reilly 评述赞 NetBSD 构建框架可跨架构交叉编译；旧题“分段设计”正文无据。 |
| V41.8.2.4 | pkgsrc 与 Ports 树的取向之别 | 重数量与重架构：pkgsrc 与 FreeBSD Ports 的取向分野 | Erwin Lansing 称 FreeBSD ports 数量胜出而 pkgsrc 架构见长，Espie 无 buildlink；旧题“取向之别”泛泛。 |
| V41.8.3.1 | 系统整合的路径契约 | pkgsrc 四个根目录与 bootstrap 的默认安装前缀 | pkgsrc Guide 第 9 章载四根目录可在 bootstrap 配置，root 默认 LOCALBASE=/usr/pkg；旧题“路径契约”生造。 |
| V41.8.3.3 | 包数据库的本地账本 | pkgsrc 包数据库：PKG_DBDIR 下的 db/pkg 与已装包信息 | pkgsrc Guide 载 db/pkg 为 ${PKG_DBDIR} 位置并保存包信息，bootstrap 建 /usr/pkg；旧题“本地账本”为比喻。 |
| V41.8.3.4 | 整合对升级的牵动 | 季度分支下的 pkgin upgrade：repositories.conf 的仓库调整 | pkgsrc Guide 第 5 章载 pkgin upgrade 比较远端与本地已装包，换季须改 repositories.conf；旧题“牵动”生硬。 |
| V41.8.4.1 | bootstrap 的引导阶梯 | pbulk 构建两步：基础设施先行与干净目录建包 | pkgsrc Guide 第 8 章载 pbulk 先建基础设施再自干净目录建包，pbulk.sh -n 用本机 make；旧题“引导阶梯”未落 pbulk。 |
| V41.8.4.2 | 跨平台构建的适配夹层 | Zoularis 兼容层到 POSIX 接口：跨平台构建的适配层 | 正文述 Zoularis 兼容层难以为继而改移 POSIX 接口，并以 mk.conf 片段与 chroot 或远端节点集中差异；旧题“适配夹层”生造。 |
| V41.8.4.3 | 非 NetBSD 平台的支撑名录 | pkgsrc 平台清单：Solaris 起步、Mac OS X 与 IRIX 等商业 UNIX | 十周年专题开篇列 Mac OS X、多种 Unix、QNX、Windows，受访者更列 Solaris、IRIX、HP-UX、AIX；旧题“支撑名录”含糊。 |
| V41.8.4.4 | 引导中断的排查线索 | bob 的 log、scan 与 rebuild 命令：引导中断的分步排查 | pkgsrc Guide 第 8 章列 bob log、bob scan 与 bob rebuild -a 等排查命令；旧题“排查线索”未点命令族。 |
| V41.8.4.5 | 跨平台构建的验证射程 | 批量构建的 report.txt 摘要与 bob publish 报告 | pkgsrc Guide 第 8 章载构建后 /mnt 有分发文件与报告，report.txt 为摘要，bob publish 发报告；旧题“射程”生造。 |
| V41.8.5.1 | 二进制包的仓库编目 | 二进制仓库的三级目录：操作系统、架构与版本 | pkgsrc Guide 载仓库先选操作系统、再架构、第三步选 OS 版本与 pkgsrc 版本，cdn.NetBSD.org 供包；旧题“编目”抽象。 |
| V41.8.5.2 | pkgin 的依赖求解 | pkgin 作为 pkg_* 前端：前置包求解与批量安装 | pkgsrc Guide 第 5 章称 pkgin 为 pkg_* 工具的用户友好前端，会一并安装前置包，PKG_PATH 以分号分隔多来源；旧题未及前端。 |
| V41.8.5.4 | 仓库同步的更新时点 | PKG_PATH 分级与换季改仓：仓库同步的两条更新节拍 | pkgsrc Guide 载 PKG_PATH 分级，换季须改 repositories.conf，漏洞文件每日拉取；旧题“更新时点”含糊。 |
| V41.8.5.5 | 二进制体系的可用条件 | 二进制包的可用条件：镜像、平台与可验签名 | pkgsrc Guide 第 5 章述平台三级选择与 PKG_PATH 镜像，Crooks 称签名自 2001 年 9 月起即有但少人知；旧题未落实据。 |
| V41.8.6.1 | 季度分支的发行韵律 | 每季一版与冻结两周：pkgsrc 季度分支的发行节拍 | Alistair Crooks 述每年四版、季度末切分支（如 pkgsrc-2007Q2），冻结约两周并由稳定工程接手；旧题“发行韵律”为比喻。 |
| V41.8.6.3 | 版本升级的批量作业 | bob rebuild -a 与 bob clean：先前未成包的增量重建 | pkgsrc Guide 述 bob clean、bob scan 与 bob rebuild -a 的次序，只重建先前未成包；旧题“版本升级”不符。 |
| V41.8.6.4 | 长期维护的资源紧箍 | pbulk 完整构建的磁盘配额：distfiles 70 GB 与二进制包 60 GB | pkgsrc Guide 第 8 章列完整批量构建磁盘配额，distfiles 70 GB、二进制包 60 GB 等；旧题“资源紧箍”为生造比喻。 |
| V41.8.6.5 | 维护模式的组织开销 | 分支与平台矩阵：测试负担与协调成本的放大 | Jordan K. Hubbard 称 scaling 是 ports 系统最大问题，包数与季度分支乘平台成矩阵，推高测试与协调成本；旧题未点两维。 |
| V41.8.7.1 | 漏洞通告的处置链条 | pkgsrc 漏洞列表：安全团队维护与每日 3 时 09 分审计 | pkgsrc Guide 第 5 章载安全团队维护漏洞列表，每日 3 时更新、3 时 09 分审计；旧题“处置链条”比喻。 |
| V41.8.7.2 | 安全更新的发布通道 | pkgin upgrade 与 crontab：安全更新沿用的包更新通道 | pkgsrc Guide 第 5 章以 pkgin upgrade 更新包，crontab 定时以 pkg_admin audit 审计；旧题泛泛。 |
| V41.8.7.3 | 包审计的核查条目 | pkg_admin audit：对已装包与漏洞列表的逐包比对 | pkgsrc Guide 第 5 章载 pkg_admin audit 检查已装包是否易受攻击，并可自动下载漏洞列表；旧题未点命令。 |
| V41.8.7.4 | 安全维护与上游的接力 | 具体配置下 CVE 可利用性：判断与每日漏洞文件 | pkgsrc Guide 第 5 章提醒并非每个 CVE 漏洞在各配置下都可利用，有些缺陷因修复未标记而标为活跃；旧题“上游的接力”无据。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |
| V41.8.1.2 | 早期包管理的脚本雏形 | Hubert Feyrer 回忆 NetBSD 1.3 周期写批量构建框架，Alistair Crooks 先导 pkg_install；旧题“脚本雏形”贴切。 |
| V41.8.2.5 | 分支与发行节奏的确立 | Alistair Crooks 述每年四版、季度末切分支（如 pkgsrc-2007Q2），冻结两周后由稳定工程接手；旧题与正文相符。 |
| V41.8.3.2 | 基本系统与软件包的边界线 | 正文引指南述 LOCALBASE 与基本系统前缀分界、xbase 与 xcomp 发行集，并论 Perl 不入基本系统；旧题“边界线”准确。 |
| V41.8.3.5 | 系统整合的维护工具集 | pkgsrc Guide 第 5 章列 pkg_info 显示已安装包信息、pkg_admin 执行管理功能；旧题“维护工具集”与这两项命令相符。 |
| V41.8.5.3 | 二进制与源码构建的分流 | pkgsrc Guide 第 8 章述多机各自源码构建是浪费，批量构建在干净沙箱产出 pkg_summary 供 pkgin 升级；旧题“分流”概括两类路径。 |
| V41.8.6.2 | 包维护者的职责划分 | Hubert Feyrer 述管理层极浅、Crooks 管行政而开发者自认任务，日常为加包与升版，新包经 pkgsrc-wip；旧题“职责划分”准确。 |
| V41.8.7.5 | 安全维护的响应限度 | 正文以清单只及 pkgsrc 包、CVE 可利用性视配置而定、审计覆盖已装包及依赖三事划出响应边界；旧题“响应限度”准确。 |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：9—19，均值 15.6
- 8—12 字 7/35（20.0%）；≥15 字 25/35（71.4%）；冒号副题 26/35；含“的” 29/35（82.9%）
