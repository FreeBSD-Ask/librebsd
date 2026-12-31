# 008-21 拟题批记 ftitle-V37-c7-b001（V37 第 7 章）

**批次**：`ftitle-V37-c7-b001`｜**卷**：V37｜**章**：第 7 章｜**题数**：50（保留 0／替换 50）
**来源**：`script/_tmp_title_stage/V37-c7.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V37.7.1.1 | 源码分发的安装困境 | Hubbard 回忆的源码构建与配置标志口传 | 块面 CL-RM-503888 记 Hubbard 回忆二进制包普及前只能从源码构建、配置标志全靠记忆与口耳相传，故以源码构建与配置标志口传立题。 |
| V37.7.1.2 | 源码编译的传统惯性 | ports 本地编译与 packages 预编译的路线对照 | 块面 CL-RM-503890、CL-RM-503891 与 CL-RM-503892 记源码编译构成 BSD 传统、讲稿并置 ports 与 packages 两条路线、旧包工具长期缺乏改进，故以路线对照立题。 |
| V37.7.1.3 | 二进制包的信任门槛 | pkg(8) 的指纹校验：本地公钥与仓库目录签名 | 块面 CL-RM-503893、CL-RM-503894 与 CL-RM-503895 记 pkg 以指纹校验仓库目录、引导流程先验签名再安装、提供指纹与本地公钥两种目录签名校验，故以指纹与本地公钥立题。 |
| V37.7.1.4 | 依赖关系的解析难题 | INDEX 由 make describe 逐端口生成的依赖汇总 | 块面 CL-RM-503896、CL-RM-503897 与 CL-RM-503898 记旧包体系缺少依赖表达与版本处理、包与 ports 具备依赖感知、依赖关系靠 make describe 逐端口生成的 INDEX 汇总，故以 INDEX 生成立题。 |
| V37.7.1.5 | 安装方式的路线分岔 | 源码与二进制两条安装路线的分岔 | 块面 CL-RM-503899、CL-RM-503900 与 CL-RM-503901 记讲稿区分装程序用 packages 与构建用 ports、Hubbard 承认先做包工具后做 Ports 的整合成本、pkg 仅面向二进制包，故以两条路线分岔立题。 |
| V37.7.2.1 | Ports 集合的草创阶段 | ports 树的版本控制：CVS、Subversion 与 Git 三次更替 | 块面 CL-RM-503902、CL-RM-503903 与 CL-RM-503904 记 Ports 框架 1994 年 8 月首次提交、pkg_install 更早于 1993 年 8 月提交、约 300 个 port 时移交首任 portsmeister Satoshi Asami、版本控制历经 CVS、Subversion、Git 三次更替，故以版本控制更替立题。 |
| V37.7.2.2 | Makefile 驱动的构建 | 最小 Makefile 的六个变量与 bsd.port.mk 的共享框架 | 块面 CL-RM-503905、CL-RM-503906 与 CL-RM-503907 记每个 port 以一行 .include 接入统一框架、最小 Makefile 由端口名、版本、分类、下载站、维护者、简介等变量构成、bsd.port.mk 以 do-something 目标实现默认动作，故以最小 Makefile 与共享框架立题。 |
| V37.7.2.3 | Port 提交的审核流程 | 维护者审核与两周超时的默认门槛 | 块面 CL-RM-503908、CL-RM-503909 与 CL-RM-503910 记补丁以 ports 树根部为基准生成并走 Bugzilla 的 Ports & Packages 流程、维护者审核是默认门槛而两周超时规则提供例外、提交走 Bugzilla 与 Phabricator 两条通道，故以维护者审核与两周超时立题。 |
| V37.7.2.4 | 镜像站与分发网络 | 镜像站的 ftp、http、rsync 与 cvsupd 四类服务 | 块面 CL-RM-064418、CL-RM-064420 与 CL-RM-064443 记新镜像可致函 mirror-admin@freebsd.org 经基本检查加入、ftp-mirror.internap.com 提供 ftp、http、rsync 与 cvsupd 服务、镜像甄选条件含非美国略优先与每日至少两次同步，故以四类镜像服务立题。 |
| V37.7.2.5 | Ports 树规模的扩张曲线 | Ports 树规模从 300 个到 32000 个 port 的扩张 | 块面 CL-RM-503911、CL-RM-503912 与 CL-RM-503913 记 2014 年 ports 树约 25000 个可构建包、2020 年前后超过 32000 个 port、Handbook 记载超过 36000 个第三方应用，故以规模扩张立题。 |
| V37.7.3.1 | Ports 树的 Skeleton 模板 | 一个目录、Makefile、distinfo 与 pkg-plist 的固定布局 | 导言记 Skeleton 以一个目录、Makefile、distinfo、pkg-descr、pkg-plist 与可选补丁目录为最小组合，块面 CL-RM-104846 记 graphics/gd 以 repocopy 更名并牵动 25 个下游 port，故以最小文件布局立题。 |
| V37.7.3.2 | 维护者字段的约定 | 维护者约定：SSLTYPE 不可直设与 WITH 开关的位置 | 块面 CL-RM-104838、CL-RM-107598 与 CL-RM-107645 记 bsd.port.mk 已提供 USE_AUTOMAKE 等开关、用户不应直接设置 SSLTYPE 而应改用 WITHOUT_SSL 开关、OPTIONS 处理应拆入 bsd.options.mk，故以开关约定立题。 |
| V37.7.3.3 | 依赖声明的语法细节 | .info 文件数量在安装后确定与 generate-plist 的安装前运行 | 块面 CL-RM-098708、CL-RM-104855 与 CL-RM-107649 记 texinfo 导入致数十个端口打包出错、.info 文件实际数量只能在安装后确定而 generate-plist 在安装前运行、Mk 新增 USE_ICONV 宏，故以 .info 的延迟展开立题。 |
| V37.7.3.4 | 补丁目录的组织法 | rc.subr 破坏 POLA：未在 rc.conf 启用即静默不启动 | 块面 CL-RM-107640、CL-RM-107641 与 CL-RM-104850 记 USE_RC_SUBR 无条件安装 rc_subr、rc.subr 破坏 POLA 使未在 rc.conf 显式启用的脚本静默不启动、WAR_DIR 与 SERVLET_CONTAINER 路径标准化提议，故以 rc.subr 与 POLA 立题。 |
| V37.7.3.5 | 构建变量的继承链 | 命令行、make.conf 与 bsd.port.mk 的四层变量继承 | 导言记变量继承链为命令行或环境变量、/etc/make.conf、Port 的 Makefile、bsd.port.mk 及其 .mk 插件四层，块面 CL-RM-105083 记 ports 全基于 Makefile 一处错误即可破坏大量 port，故以四层变量继承立题。 |
| V37.7.4.1 | Porter 手册的成文 | Porter’s Handbook 把建 port 经验写成公共指南 | 块面 CL-RM-503914、CL-RM-503915 与 CL-RM-503916 记手册把 Ports 集合定位为志愿努力并说明提交新 port 无需提交权限、以指南形式把建 port 经验成文并指向 bsd.port.mk、把 3.4 节测试步骤与第 10 章 poudriere 指南串联成入门路径，故以手册成文立题。 |
| V37.7.4.2 | 维护者职责的界定 | MAINTAINER 强制字段与三个月无回应的收回机制 | 块面 CL-RM-503917、CL-RM-503918 与 CL-RM-503919 记维护者职责是保持 port 更新与可用但 port 属于社区、三个月无回应或连续三次超时可被收回 port、MAINTAINER 是强制字段且新 port 不得指派给通用邮件列表地址，故以 MAINTAINER 与收回机制立题。 |
| V37.7.4.3 | 提交者准入的导师制 | Approved by 与 Mentored by 署名：观察期与转正 | 导言记提交权限由既有提交者提名、导师带教并在若干个月观察期后转正，观察期内每次提交以 Approved by 与 Mentored by 署名，故以观察期署名立题。 |
| V37.7.4.4 | 无偿投入的规模估算 | clear_tmp_enable 与 cleartmp 的 rc.d 启动次序 | 块面 CL-RM-053670 记 Bug 254776 中 elasticsearch7 在 clear_tmp_enable 为 YES 时因先于 tmp 清理启动而失败、建议在 REQUIRE 中加入 cleartmp，块面 CL-RM-099560 记 cleanvar 与 cleartmp 以 rcvar 参数执行会删除文件，故以 rc.d 启动次序立题。 |
| V37.7.4.5 | 维护倦怠的制度回应 | 缺陷延迟样本：kibana7 的 Mach-O 与 Epiphany 的 libxul | 导言记项目侧对倦怠有三类制度回应而本节两条记录属第三类回应的反面证据，块面 CL-RM-053673 记 kibana7 的 re2.node 为 Mach-O 格式、CL-RM-058679 记 libxul 构建的 Epiphany 无法使用 gecko19 插件，故以缺陷延迟样本立题。 |
| V37.7.5.1 | pkg_install 的元数据 | pkg_install 的 +CONTENTS 文本目录与构建选项空白 | 导言记每个已安装包在 /var/db/pkg/<包名>/ 下留 +CONTENTS、+COMMENT、+DESC、+REQUIRED_BY 等文本文件，块面 CL-RM-107631 记 Raaf 以 WITH_THREADS 重建 perl 并 portupgrade -f 重装 p5-*，故以文本目录与构建选项空白立题。 |
| V37.7.5.2 | 安装脚本的执行序 | pkg_add 的 pre-install、install 与 post-install 执行序 | 导言记 pkg_add 依次执行 pre-install、展开文件清单、install、post-install 并显示 pkg-message，卸载方向对称，块面 CL-RM-104864 记 bsd.port.mk 1.458 修复 4.6.2 及更早发行版的安装与卸载，故以安装脚本执行序立题。 |
| V37.7.5.3 | 包数据库的本地状态 | 多 @cwd 时 deinstall 把第二个当作安装前缀 | 导言记本地状态为 /var/db/pkg/<包名>/+CONTENTS 中的 packing list 指令集 @cwd、@exec、@dirrm、@comment，块面 CL-RM-098706 记 packing list 含多个 @cwd 时 deinstall 把第二个当作安装前缀，故以多 @cwd 立题。 |
| V37.7.5.4 | 卸载与升级的回滚 | pkg_add 与 pkg_delete 的非原子登记与删旧装新 | 导言记 pkg_add 写文件与登记 +CONTENTS 两步之间不存在可回滚边界、升级只能以删旧装新近似、补偿手段是 portupgrade 备份包与 pkgdb -F，块面 CL-RM-104835 与 CL-RM-104856 记 utmpx 与 SCHED_FIFO 等接口缺失，故以非原子登记与删旧装新立题。 |
| V37.7.5.5 | 旧包体系的维护终点 | pkg2ng 不可逆转换与旧 pkg_* 工具的退役 | 块面 CL-RM-503920、CL-RM-503921 与 CL-RM-503922 记核心团队 2013Q3 报告启用 pkg.freebsd.org 并计划弃用旧 pkg_add、pkg(8) 自 2014 年 9 月起成为唯一受支持工具、pkg2ng 转换不可逆且旧 pkg_* 工具退役，故以转换与退役立题。 |
| V37.7.6.1 | pkgng 的架构换代 | Daroussin 笔下的 pkgng 重写：libpkg 与事务化操作 | 块面 CL-RM-503923 与 CL-RM-503924 记 pkg(8) 因旧代码库老化从零重写并内置事务化操作，导言以 Daroussin 与 libpkg 立论。 |
| V37.7.6.2 | 远程仓库的协议族 | 依赖求解从遍历 Ports 树转向读取仓库索引 | 块面 CL-RM-090868 记 apache22 与 apr1 循环依赖，CL-RM-090997 记 ab 过度链接 db5 与 gdbm，导言以读一份索引替代遍历 Ports 树立论。 |
| V37.7.6.3 | 依赖求解的算法集 | BUILD_DEPENDS 展开出的依赖图与拓扑排序 | 块面 CL-RM-090963 记 apache24 二进制包不含 mod_ldap 致约 400 个站点 LDAP 授权失效，导言以依赖图、拓扑序与 SAT 求解器展开。 |
| V37.7.6.4 | 包格式的兼容迁移 | staging 更新后 extra 目录与 share/doc 样式目录的缺失 | 块面 CL-RM-090885 记 2012 年 apache22 卸载中断与 etc/apache22 目录丢失，CL-RM-090915 记 staging 更新后 extra 目录缺失。 |
| V37.7.6.5 | pkg 子命令的分组 | pkg install、pkg upgrade 与 pkg delete 三者的动作分组 | 块面 CL-RM-090922 记 AP_GENPLIST 默认生成 @unexec 与 @exec 规则，导言列 pkg install、pkg upgrade 与 pkg delete 的动作分组。 |
| V37.7.7.1 | 二进制仓库的组织 | portupgrade、sysinstall 与 pkg_add 共用的 INDEX | 块面 CL-RM-105964 记 CVS 中 INDEX 极少最新，CL-RM-107613 记 make fetchindex 与索引构建权转移，导言以 portupgrade 等工具共用 INDEX 立论。 |
| V37.7.7.2 | ABI 版本的对齐 | 13.3-R 上 firefox 123 升级至 130 的 NSS 符号版本错配 | 块面 CL-RM-092683 记 13.3-R 上 firefox 由 123 升到 130 的 NSS_3.101 符号错配，CL-RM-092723 记 Qt5 库版本混用。 |
| V37.7.7.3 | 季度分支的发布节奏 | Red Hat 9.x 的 EOL 期限与 linux_base 的替代方案 | 块面 CL-RM-108680 记 Trevor Johnson 回应 linux_base 支持问题，述 Red Hat 7.x 与 8.x 已 EOL 及两份 RHSA 公告未并入。 |
| V37.7.7.4 | 镜像同步的带宽成本 | rsync 增量算法与同步频次的持续成本 | 块面 CL-RM-064453 记德国 622 MBit/s 的 rsync 站回应，导言述镜像目录与实际可用站点的落差与同步频次成本。 |
| V37.7.7.5 | 包索引的完整性校验 | 目录级签名：不给每个包单独签名的校验路线 | 块面 CL-RM-503927 记仓库目录由 meta.txz 与 packagesite.txz 构成，CL-RM-503928 记 Poudriere 原子仓库保证构建完成前索引不被改动。 |
| V37.7.8.1 | Poudriere 的批量构建 | bento 与 pointyhat 两台中央构建机 | 块面 CL-RM-104842 记 2003 年 7 月 bento 上 5.x 包构建与 gcc 3.3 编译问题，导言列 bento 与 pointyhat 两个前身。 |
| V37.7.8.2 | Jail 隔离的构建环境 | 全树冻结、十四小时构建与截断源文件的隔离前夜 | 块面 CL-RM-107648 记 2004 年 gettext 升级触及三千余个端口而冻结全树，CL-RM-053615 记 OpenOffice 十四小时构建。 |
| V37.7.8.3 | 构建中断的日志分析 | 构建脆弱性之问的自答：make.conf 一处变量 | 块面 CL-RM-017074 记 Schweikhardt 自解根因为 make.conf 设 WITHOUT_MAILNEWS=yes 致 mozilla 子项目缺 include 文件。 |
| V37.7.8.4 | 多版本并行的产能 | ports 树冻结、portmgr 审批与通知的三种协调 | 块面 CL-RM-106157 记 2004 年 4 月 ports 树为 4.10-RELEASE 冻结一周，CL-RM-106097 记 USE_ICONV 改动需 portmgr 批准。 |
| V37.7.8.5 | 包农场的运维规模 | 非 x86 架构在包农场中的边缘化 | 块面 CL-RM-058691 记团队无 ia64 机器可测，CL-RM-058682 记 bsd.gecko.mk 的 pthread 冒号取舍与 powerpc 回退。 |
| V37.7.9.1 | pkgbase 的组件化设想 | pkgbase 的 11.0 排期落空与 beta 降格 | 块面 CL-RM-010391 与 CL-RM-010384 记 11.0-RELEASE 基本系统打包降为 beta，仍由 freebsd-update(8) 任主要升级机制。 |
| V37.7.9.2 | 基本系统拆包的范围 | ports-mgmt/pkg 导入基本系统的动议与 /usr/sbin/pkg 打包 | 块面 CL-RM-010379 记 2016 年 2 月提议把 ports-mgmt/pkg 导入基本系统，CL-RM-010371 记快照包版本号去掉日期字段。 |
| V37.7.9.3 | 可选安装的默认界线 | libpam.so 丢失与 pkg autoremove 移除 FreeBSD-lib | 块面 CL-RM-010385 记 libpam.so 与符号链接丢失、pkg autoremove 移除 FreeBSD-lib 致 login(1) 不可用，CL-RM-010373 记约 10 个元包的折中。 |
| V37.7.9.4 | 升级路径的重构法 | etcupdate(8) 与 pkg(8) 配合下的 /etc 合并两周研究 | 块面 CL-RM-010396 记 2017 年 9 月 Barber 以 etcupdate(8) 引导 /var/db/etcupdate 配合 pkg(8) 的两周研究。 |
| V37.7.9.5 | 与 Ports 树的职责分担 | PC-BSD 转向包化基本系统与基础包 origin 的关切 | 块面 CL-RM-010378 记 PC-BSD -CURRENT 镜像次月转向包化基本系统，CL-RM-010377 记 wiki 条目与 NGINX 自建仓库。 |
| V37.7.10.1 | 包签名的信任链条 | RESTRICTED、NO_PACKAGE 与 NO_CDROM 的分发许可证元数据 | 块面 CL-RM-104858 记 2003 年 biology/tinker 标为 RESTRICTED 而源码包仍可从 ftp.freebsd.org 取得，CL-RM-105049 记 math/djbfft 的 NO_PACKAGE 缘由。 |
| V37.7.10.2 | 签名密钥的轮换制 | IS_INTERACTIVE=yes 与 GPL 许可的交互确认方式 | 块面 CL-RM-104867 记 2003 年 py-qt 与 sip 的 GPL 许可交互确认，CL-RM-105031 记 LICENSE 与 ACCEPTABLE_LICENSES 判断补丁。 |
| V37.7.10.3 | 仓库元数据的防篡改 | fetchindex 与 portaudit：索引生成权与内容质量的审查 | 块面 CL-RM-107488 记 2004 年 print/gv 仍停在受影响版本且漏洞未被 portaudit 收录，导言以 fetchindex 与 portaudit 的间接防线立论。 |
| V37.7.10.4 | 供应链的攻击面名录 | distfile 静默篡改与签名分发环节的集中 | 块面 CL-RM-503929 记 Porter 手册所载 distfile 被静默篡改，CL-RM-503931 记签名服务器与 CDN 环节。 |
| V37.7.10.5 | 校验未通过的处理法 | distfile 变更的暂存、diff 比对与作者确认流程 | 块面 CL-RM-503935 记校验和不匹配须拒绝使用并重新下载，CL-RM-503934 记 distfile 变更的比对与作者确认流程。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：8—21，均值 14.2
- 8—12 字 7/50（14.0%）；≥15 字 22/50（44.0%）；冒号副题 10/50；含“的” 43/50（86.0%）
