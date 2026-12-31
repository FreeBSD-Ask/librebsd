# 008-21 拟题批记 ftitle-V37-c6-b001（V37 第 6 章）

**批次**：`ftitle-V37-c6-b001`｜**卷**：V37｜**章**：第 6 章｜**题数**：65（保留 0／替换 65）
**来源**：`script/_tmp_title_stage/V37-c6.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V37.6.1.1 | 源码树的目录分层 | development(7) 的三子工程与 src 内的两层划分 | 块面 CL-RM-495087 载 development(7) 将 doc、ports、src 三子工程并列且 src 内 kernel 与 world 两分，故以三子工程与两层划分立题。 |
| V37.6.1.2 | contrib 与 src 的界线 | OpenSSL 3 头文件脱节：contrib 与 src 的责任归属 | 块面 CL-RM-123177 载 OpenSSL 3 导入后 base 头文件声明与 libcrypto 定义脱节致 ports 链接失败，CL-RM-299393 载 VersionAddendum 本地补丁退役，故以头文件脱节与 contrib 责任归属立题。 |
| V37.6.1.3 | 构建系统的入口文件 | 顶层 Makefile 与 Makefile.inc1：入口与规则的二级分层 | 块面 CL-RM-503189 载 make -N 用于调试顶层 makefile，CL-RM-503188 载 SUBDIR_OVERRIDE 与 buildworld 合用时仍建库与头文件，CL-RM-503190 载 4.3BSD 的 config(8) 生成 Makefile，故以顶层入口与规则二级分层立题。 |
| V37.6.1.4 | 树内文档的组织法 | boot_* 手册页删除与 Attic 中的可取回性 | 块面 CL-RM-093839 载 1996 年 2 月 12 日删除 hp300、sparc、tahoe、vax 启动手册页且 J Wunsch 说明留在 CVS Attic 可取回，故以删页与 Attic 可取回性立题。 |
| V37.6.1.5 | 源码布局的历史层累 | vmparam.h 里 1981 年 VAX 内存价格注释的存续 | 块面 CL-RM-093847 载 1996 年 3 月 11 日 vmparam.h 中 1981 年 4 月 22 日 VAX 内存每兆 4600 美元注释与 Bresler 的遗产主张，故以注释存续立题。 |
| V37.6.2.1 | config 的配置语法 | sys/conf/files 的按组书写：Selasky 的两组 config(8) 补丁 | 块面 CL-RM-056314 载 Selasky 于 2021 年 12 月 2 日提出两组 config(8) 补丁以在 sys/conf/files 按组书写文件名并附评审 D33224，故以按组书写与补丁立题。 |
| V37.6.2.2 | KERNCONF 的多配置构建 | KERNCONF 多内核清单：首个入 /boot 其余带名后缀 | 块面 CL-RM-503191 载 KERNCONF 以空格列出多个内核且首个装 /boot/${INSTKERNNAME}、其余带名后缀，CL-RM-503192 载 KERNFAST 跳过清理与 config(8)，故立此题。 |
| V37.6.2.3 | 设备选项的依赖检查 | WITHOUT_INET6 内核下 periodic daily 的 90 GB 报告 | 块面 CL-RM-123170 载 Michael Grimm 于 2023 年 8 月 11 日在 14.0-ALPHA1 上以 WITHOUT_INET6=yes 编内核后 periodic daily 每天生成逾 90 GB 畸形报告并定位到 netstat，故立此题。 |
| V37.6.2.4 | 内核配置的最小化 | 9.2-RELEASE 从 GENERIC 移除 firewire(4) 的基线裁剪 | 块面 CL-RM-503196 载 9.2-RELEASE 将 firewire(4) 从所有架构 GENERIC 移除，CL-RM-503195 载 MYKERNEL 以 include 基线增删 device 与 options，故以基线裁剪立题。 |
| V37.6.2.5 | 配置文件的版本管理 | etcupdate(8) 的三方合并与 /etc 不随 installworld 更新 | 块面 CL-RM-503198 载 etcupdate(8) 以本地版本与新版三方合并处理 /etc 下不随 installworld 更新的文件，CL-RM-503200 载 SRCCONF 覆盖默认 /etc/src.conf，故立此题。 |
| V37.6.3.1 | buildworld 的阶段分区 | buildworld 与 toolchain：除内核、etc 与 release 之外的构建范围 | 块面 CL-RM-503201 载 buildworld 构建除内核、etc 配置与 release 之外的一切，CL-RM-503202 载 toolchain 目标建交叉工具链，CL-RM-503204 载 WORLDFAST 跳过 bootstrap，故立此题。 |
| V37.6.3.2 | 工具链的自举顺序 | Clang 3.0 入默认工具链：world 无 -Werror 构建的前提 | 块面 CL-RM-503626 载 2012 年状态报告记 9.0-STABLE 与 10.0-CURRENT 默认装 Clang 3.0 且 world 与 GENERIC 可无 -Werror 构建，CL-RM-503629 载 buildenv 指定 TARGET_ARCH 与 TARGET，故立此题。 |
| V37.6.3.3 | 并行构建的作业调度 | make -j 的递归传递与 NFS 并行安装的 rpc.lockd(8) 条件 | 块面 CL-RM-495115 载上层 make 把 -j 传给子 make 由作业令牌队列协同，CL-RM-495116 载 NFS 上并行安装须两端 rpc.lockd(8) 就位，故立此题。 |
| V37.6.3.4 | 构建缓存的复用跨度 | NO_CLEAN 与 WITH_META_MODE、filemon(4) 的对象树保留 | 块面 CL-RM-503630 载 NO_CLEAN 为 WITH_META_MODE 配合 filemon(4) 时的默认且蕴含 NO_KERNELCLEAN，CL-RM-503632 载 /usr/obj 保留已编译代码避免重编，故立此题。 |
| V37.6.3.5 | 用户空间构建的验证 | installworld 缺 libdialog.so.8：obj 中旧系统 legacy 二进制的遗留 | 块面 CL-RM-123165 载 2023 年 8 月 6 日 installworld 到 DESTDIR 因缺 libdialog.so.8 失败并查明 buildworld 在 obj 遗留旧系统 legacy 二进制，CL-RM-299354 载移除 WITHOUT_CXX 的评审 D33108，故立此题。 |
| V37.6.4.1 | buildkernel 的依赖链 | buildkernel 的 config(8) 环节与 opt_*.h 的接口约定 | 块面 CL-RM-503635 载 NO_KERNELCONFIG 令 buildkernel 不运行 config(8)，CL-RM-503637 载 KERNCONFDIR 覆盖默认 sys/${ARCH}/conf，CL-RM-503636 载 opt_*.h 定义内核接口，故立此题。 |
| V37.6.4.2 | 内核模块的编译单元 | link_elf_obj.c 与 link_elf.c：REL 与 EXEC、DYN 两种 ELF 类型 | 块面 CL-RM-123153 载 Zhenlei Huang 于 2023 年 4 月 26 日说明 link_elf.c 面向 EXEC 或 DYN、link_elf_obj.c 面向 REL，CL-RM-123154 载 Belousov 说明 MODULE_DEPEND 显式声明，故立此题。 |
| V37.6.4.3 | 配置与源码的对应 | KERNCONF=MYKERNEL 的自定义内核流程与 config(8) 步骤 | 块面 CL-RM-503278 载 Handbook 自定义内核流程以 KERNCONF=MYKERNEL 调用 buildkernel，CL-RM-503277 载 NO_KERNELCONFIG 跳过配置步骤，CL-RM-503276 载 KERNCONFDIR 覆盖默认目录，故立此题。 |
| V37.6.4.4 | 构建产物的安装进路 | installkernel 的 /boot/kernel 装入与 kernel.old 改名 | 块面 CL-RM-503280 载 installkernel 装入 ${DESTDIR}/boot/kernel 并把运行中内核旧目录改名 kernel.old，CL-RM-503283 载 INSTKERNNAME 与 nextboot(8) 试启动，故立此题。 |
| V37.6.4.5 | 内核构建的错误诊断 | vm_phys_enq_range 页与页数未对齐 panic 的 cpu_startup 阶段 | 块面 CL-RM-123164 载 Kevin Oberman 于 2023 年 8 月 4 日报新拉取源码构建的内核无法启动，panic 报 vm_phys_enq_range 页与页数未对齐且回溯落在 vm_ksubmap_init 与 cpu_startup，故立此题。 |
| V37.6.5.1 | DESTDIR 的安装根 | DESTDIR 缺省空串与绝对路径要求 | 块面 CL-RM-495117 载 DESTDIR 缺省为空串且设置须绝对路径，CL-RM-495118 载 release(7) 介质产物同以 DESTDIR 为落点，故立此题。 |
| V37.6.5.2 | 交叉构建的目标描述 | TARGET 与 TARGET_ARCH：贯穿构建与发布的目标平台标识 | 块面 CL-RM-495089 载 TARGET 与 TARGET_ARCH 描述目标平台并由 xdev 建交叉工具链与 sysroot，CL-RM-495090 载 release(7) 沿用同一变量，故立此题。 |
| V37.6.5.3 | 工具链前缀的约定 | xdev-links 的 autoconf 风格链接与 /usr/bin 落点 | 块面 CL-RM-503285 载 xdev-links 在 ${DESTDIR}/usr/bin 建 autoconf 风格链接，CL-RM-503284 载 xdev 装入 ${DESTDIR}/${XDTP} 且 XDDIR 默认 ${TARGET_ARCH}-freebsd，故立此题。 |
| V37.6.5.4 | 暂存目录的清理法 | make cleandir 两遍次序：规范对象目录与源码目录 | 块面 CL-RM-503287 载 build(7) 建议 make cleandir 跑两遍先清规范对象目录再清 ${.CURDIR}，CL-RM-503290 载 NO_CLEAN 蕴含 NO_KERNELCLEAN，故立此题。 |
| V37.6.5.5 | 跨架构构建的验证 | TARGET_ARCH=aarch64 的交叉构建与 DESTDIR=/client 安装 | 块面 CL-RM-503292 载 build(7) 交叉构建示例以 TARGET_ARCH=aarch64 构建并 DESTDIR=/client 安装，CL-RM-503291 载 native-xtools 供 QEMU jail 减少模拟，CL-RM-503293 载 rescue/sh 检查未过即中止安装，故立此题。 |
| V37.6.6.1 | 基本系统与 Ports 树的分界 | /usr/src 的 base system 与 /usr/ports 两树并列的维护责任 | 块面 CL-RM-495113 载第三方软件进 /usr/ports 而 base system 留源码树且两侧构建安装接口一致，CL-RM-495114 载 ports(7) 为统一入口，故立此题。 |
| V37.6.6.2 | 第三方代码的引入规则 | cvs import 的 vendor 分支与版本标签的导入流程 | 块面 CL-RM-503295 载 1998 年 cvs import 以版本标签把第三方源码导入 vendor 分支再合并回主干，CL-RM-503297 载提交者指南要求以 Obtained from 记录来源项目，故立此题。 |
| V37.6.6.3 | 许可审查的准入线 | ZFS 初期仅作内核模块：非 BSD 许可代码的处理方式 | 块面 CL-RM-503305 载 ZFS 初期仅以内核模块编译以符合非 BSD 许可代码的处理方式，CL-RM-503304 载版权人未许可不得改变许可条款，CL-RM-503302 载 GENERIC 许可策略与模块例外，故立此题。 |
| V37.6.6.4 | 内嵌第三方代码的维护 | vi、em、pico、ee 四个编辑器：基本系统收录的四种归属 | 块面 CL-RM-093873 载 1996 年 5 月 21 日 Paul Richards 就 em 与 vi 的界面争论主张传统 Unix 预期 vi 为默认编辑器且 pico 入基本系统意义不大，导言列 vi、em、pico、ee 四种归属，故立此题。 |
| V37.6.6.5 | 升级路径的耦合风险 | vendor import 的双父 merge commit 与 stable 回移困难 | 块面 CL-RM-503309 载提交者指南记 vendor import 的双父 merge commit 使向 stable 回移更困难，CL-RM-503308 载本地修改过的文件离开 vendor 分支后再导入有合并风险，故立此题。 |
| V37.6.7.1 | 发布工程的职责分区 | 洁净环境的三树一致性与 ci.FreeBSD.org 的持续可查 | 块面 CL-RM-495091 载 release(7) 以洁净环境与三树版本一致为正式发布先决条件，CL-RM-495092 载 development(7) 把 CURRENT 与 STABLE 的构建测试状态指向 ci.FreeBSD.org，故立此题。 |
| V37.6.7.2 | 构建流水线的节点 | 2.0.5 的冻结、快照与母盘日期：1995 年 4 月核心会议 | 块面 CL-RM-503313 载 1995 年核心会议给出 2.0.5 的冻结、快照与母盘日期，CL-RM-503317 载 PKG_REPO_SIGNING_KEY 控制仓库签名，CL-RM-503315 载发布公告附 MD5 与 SHA256，故立此题。 |
| V37.6.7.3 | 发布经理的轮值制 | Glen Barber 交接 Colin Percival 的 2023 年发布工程负责人更替 | 块面 CL-RM-503323 载 2023 年 11 月 18 日发布工程团队负责人交接给 Colin Percival，CL-RM-503322 载 2016 年 6 月 24 日首任 Release Engineer 回归，CL-RM-503319 载治理综述记 Glen Barber 与约 10 名提交者，故立此题。 |
| V37.6.7.4 | 公告体例的成文法 | 14.4 公告的 Dedication 节与前发布工程负责人 Ken Smith | 块面 CL-RM-503669 载 14.4 公告设 Dedication 节纪念前发布工程负责人 Ken Smith，CL-RM-503639 载 15.0 公告沿用同一句式并注明 stable/15 首次发布，CL-RM-503638 载 13.2 公告列出日期、版本号与团队，故立此题。 |
| V37.6.7.5 | 发行节奏的组织限制 | stable/ 分支三天最短等待期与发布日程的提前两月决定 | 块面 CL-RM-503643 载发布工程文档称合并到 stable/ 的默认最短等待期为三天，CL-RM-503640 载发布日程由发布工程团队在周期开始前约两个月决定，CL-RM-503642 载信息页列出 14.5 至 16.0 的目标日程，故立此题。 |
| V37.6.8.1 | 发布分支的切出与冻结 | 7.4 末版与 9.0 首版：发布宣告的分支标记 | 块面 CL-RM-013448 与 CL-RM-013379 载明 7.4 为 7-STABLE 最后一版、9.0 为 stable/9 首个正式版，宣告文本以末版与首版自我定位，故以宣告的分支标记立题。 |
| V37.6.8.2 | RC 阶段的冻结规约 | 分支冻结规约的 1996 年前史 | 块面 CL-RM-093865 载明 1996 年 5 月 9 日 J Wunsch 解释 -current 与 -stable 以 2.0.5 为共同祖先分叉并给出 certified consistent 释义，故以冻结规约的 1996 年前史立题。 |
| V37.6.8.3 | 版本号的三段式规约 | 主版本、次版本与补丁级在 14.3-RELEASE-p7 中的三段构成 | 块面 CL-RM-503644 与 CL-RM-503646 载明 6.0-RELEASE 起的两级编号与 14.3-RELEASE-p7 的补丁级口径，故以主版本、次版本与补丁级的三段构成立题。 |
| V37.6.8.4 | 发布候选的验收清单 | 三个月升级窗口与 EoL 延期规则的形成 | 块面 CL-RM-013385 载明 8.2 的 EoL 因发布间隔推迟并保留三个月 upgrade window 政策，故以升级窗口与 EoL 延期规则的形成立题。 |
| V37.6.8.5 | 分支维护的寿命期 | stable 分支五年与点发布三个月的双层寿命 | 块面 CL-RM-503647 与 CL-RM-503648 载明 stable 分支自 X.0-RELEASE 起支持五年、点发布在下一点发布后支持三个月，故以双层寿命立题。 |
| V37.6.9.1 | 快照构建的自动化 | Ken Smith 的三架构自动快照与其余架构的临时构建 | 块面 CL-RM-064437 与 CL-RM-013478 载明 snapshots.jp.freebsd.org 自动系统仅覆盖三架构、其余架构由开发者按需临时构建，故以三架构自动快照与其余架构临时构建立题。 |
| V37.6.9.2 | 每周快照的生成链 | CTM 四条流增量生成与 freefall 磁盘满的中断 | 块面 CL-RM-093868 载明新版 CTM 在四条流上约 4803 个增量、2000A 号因 freefall 磁盘满未生成，故以增量生成与磁盘满中断立题。 |
| V37.6.9.3 | 快照产物的校验法 | 哈希、PGP 签名与启动测试的三道校验 | 块面 CL-RM-503651 与 CL-RM-503650 载明公告末尾 SHA512、SHA256 哈希与 signatures 路径 PGP 签名校验和，故以哈希、签名与启动测试三道校验立题。 |
| V37.6.9.4 | 构建中断的告警链 | tinderbox 与 Build checker：构建中断报告的两代载体 | 块面 CL-RM-503655 与导言载明 tinderbox 汇总未过目标、2000 年 Kamp 的 Build checker 与 Jenkins 告警邮件，故以两代报告载体立题。 |
| V37.6.9.5 | 持续集成的接入口 | ci.FreeBSD.org 与 release.sh 的构建入口两层交接链 | 块面 CL-RM-503680 与 CL-RM-503656 载明 release.sh 的构建入口与 ci.FreeBSD.org 的状态入口，故以构建入口两层交接立题。 |
| V37.6.10.1 | CVS 档案的迁移批次 | 以分支为批次的组织惯例在 1996 年的成形 | 块面 CL-RM-010171 与 CL-RM-010172 载明 LITE2 分支类比 RELENG_2_1_0、LINT 无警告与 make world 跑通两条验收门槛，故以分支为批次惯例的成形立题。 |
| V37.6.10.2 | SVN 过渡期的元数据 | 镜像每小时同步与 $FreeBSD$ 标签：元数据的两端 | 块面 CL-RM-013421 与 CL-RM-299453 载明 CVSup 镜像每小时同步的等价性与 $FreeBSD$ 标签保留至 stable/12 出保，故以元数据两端立题。 |
| V37.6.10.3 | Git 三批迁移的次序 | doc、src、ports：Git 迁移的三批次序与依赖 | 块面 CL-RM-013468 载明 ports 树 2013 年 2 月 28 日停止 CVS 导出，导言补记 doc、src、ports 三批迁移日期，故以三批次序与依赖立题。 |
| V37.6.10.4 | 提交历史的保全法 | 从 svn copy 到 git 重命名检测：语义的转向 | 块面 CL-RM-056321 载明 svn copy 与 svn move 的带历史操作在 git 世界无所依，故以从 svn copy 到 git 重命名检测的语义转向立题。 |
| V37.6.10.5 | 迁移工具的复用条件 | ident(1) 存废之争与 $FreeBSD$ 整批移除的时点 | 块面 CL-RM-122898 与 CL-RM-122902 载明 $FreeBSD$ 不随改动删除、整批移除待定与 ident(1) 二十五年旧数据的存废之争，故以存废之争立题。 |
| V37.6.11.1 | 2.0 的发布节点 | 2.0R 安装危机与每日重灌软盘：非常规发行机制 | 块面 CL-RM-016744 与 CL-RM-016746 载明 2.0R 安装缺陷集中修复与按日期滚动软盘，故以安装危机与每日重灌软盘立题。 |
| V37.6.11.2 | 2.x 演进的版本序列 | 2.x 修正版后缀向次版本整数的转向 | 块面 CL-RM-503661 与 CL-RM-503659 载明 2.0.5、2.1.7.1、2.2.1 等非规则编号，故以修正版后缀向次版本整数的转向立题。 |
| V37.6.11.3 | 发行包的组成结构 | disc1.iso 与 bootonly.iso：完整安装盘与引导盘并存 | 块面 CL-RM-503685 与 CL-RM-503664 载明 cdrom 目标产出 disc1.iso 与 bootonly.iso、packagesystem 生成四类归档，故以完整安装盘与引导盘并存立题。 |
| V37.6.11.4 | 早期用户的反馈环 | 2.0.5 的 boot.flp 修正与 UPDATES 目录 | 块面 CL-RM-503666 与 2.0.5 邮件载明 2.1.5 的 ISP 口碑与 boot.flp 修正经 UPDATES 目录发布，故以反馈环现场立题。 |
| V37.6.11.5 | 版本跃迁的兼容损耗 | 12.0-CURRENT 的 powerpc time_t 64 位改动与 1200036 | 块面 CL-RM-505457 载明 1200036 将 powerpc 32 位的 time_t 改为 64 位，故以该接口改动与 1200036 立题。 |
| V37.6.12.1 | 2.x 的技术债务清单 | bin/726 与 kern/742：2.x 磁盘标签债务的两条 PR 单位 | 块面 CL-RM-166707 与 CL-RM-166722 为 PR bin/726 与 kern/742 两条可核债务单位，故以磁盘标签债务的两条 PR 单位立题。 |
| V37.6.12.2 | SMP 滞后的竞争压力 | 951005 与 950726 快照的显示、定位与几何缺陷 | 块面 CL-RM-166763 与 CL-RM-166789 为 951005 与 950726 快照上的安装缺陷报告，辨析明言其证发行可用性赤字而非 SMP 滞后，故以安装缺陷与 SMP 证据缺席立题。 |
| V37.6.12.3 | 批评话语的来源构成 | Jin Guojun、Bruce Evans 与 Frank Durda 的三种发言位置 | 块面 CL-RM-166819、CL-RM-170230 与 CL-RM-170265 为 Jin Guojun、Bruce Evans 与 Frank Durda 三种发言位置，故以三种发言位置立题。 |
| V37.6.12.4 | 架构缺陷的修复顺序 | Seagate ST12550N 的几何值被丢弃 | 块面 CL-RM-170389 为 Seagate ST12550N 真实几何值被拒的缺陷单，故以几何值被丢弃立题。 |
| V37.6.12.5 | 技术债的计量难题 | VMM 讲稿与 2020 年第二季度状态报告的 technical debt 两次出现 | 块面 CL-RM-505458 与 CL-RM-505459 分别为 VMM 讲稿的偿还技术债与 2020 年第二季度状态报告的技术债，故以 technical debt 的两次出现立题。 |
| V37.6.13.1 | 2.x 驱动维护者的名录残片 | 报告者与回答者之名在名录中的错位 | 块面 CL-RM-153563 与 CL-RM-153569 为报告者与回答者两条线程，故以二者之名在名录中的错位立题。 |
| V37.6.13.2 | 硬件支持的隐性投入 | NDA 门槛与三项条件下的驱动投入隐性账 | 块面 CL-RM-093871、CL-RM-093872 与 CL-RM-153570 载明 NDA 门槛、机会成本权衡与批量闭单，故以三项条件下的驱动投入隐性账立题。 |
| V37.6.13.3 | 驱动失修的累积效应 | ls -R 不递归与 ls -lR 正常的间歇缺陷 | 块面 CL-RM-154017 载明 ls -R 不递归而 ls -lR 正常、find 加 exec 可触发，故以两种 ls 的间歇缺陷对照立题。 |
| V37.6.13.4 | 维护者退出的空缺 | 维护者退出的空缺与接任规则的由来 | 块面 CL-RM-505460 与 CL-RM-505461 载明安全官交接与提交者一年不活跃收回权限规则，故以维护者退出的空缺与接任规则由来立题。 |
| V37.6.13.5 | 边缘岗位的史料痕迹 | Napierała 的 2025 年退休邮件：core@ 忽视社区之论 | 块面 CL-RM-505462 载明 Napierała 2025 年退休邮件批评 core 团队忽视开发者社区，故以退休邮件与忽视社区之论立题。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：8—22，均值 14.7
- 8—12 字 12/65（18.5%）；≥15 字 36/65（55.4%）；冒号副题 22/65；含“的” 59/65（90.8%）
