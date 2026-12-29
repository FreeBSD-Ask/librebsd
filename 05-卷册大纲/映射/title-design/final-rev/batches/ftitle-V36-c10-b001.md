# 008-21 拟题批记 ftitle-V36-c10-b001（V36 第 10 章）

**批次**：`ftitle-V36-c10-b001`｜**卷**：V36｜**章**：第 10 章｜**题数**：27（保留 0／替换 27）
**来源**：`script/_tmp_title_stage/V36-c10.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V36.10.1.1 | 编译器与标准库的移出 | 10.0 发行注记：clang 默认平台停建 GCC 与 libstdc | 块面 CL-RM-499602 载 clang 默认平台不再默认构建 GCC 与 GNU libstdc，CL-RM-499603 载 pc98 等平台仍默认构建。 |
| V36.10.1.2 | 编译器默认的更换 | 从 GPLv3 争议到 clang 默认：系统编译器的更换 | 块面 CL-RM-501907 载 clang 在 i386、amd64、arm 为默认系统编译器且 GCC 4.2.1 仍在 pc98 等平台默认构建。 |
| V36.10.1.3 | 依赖减少的连带账 | GNU patch 与 sort 移除后的 BSD 许可替代 | 块面 CL-RM-499604 与 CL-RM-499605 载 GNU patch、sort 移除改由 BSD 许可实现替代，ar、ranlib 改基于 libarchive，bc、dc 由 BSD 版替换。 |
| V36.10.2.1 | 默认工具的重新排位 | 解析器生成器换位：byacc 引入与 flex 取代 lex | 块面 CL-RM-499626 载 byacc 引入并保 yacc 兼容、lex 由 flex 2.5.37 取代，CL-RM-499627 载 BSD 许可 cpio 取代 GNU cpio 而 gcpio 保留。 |
| V36.10.2.2 | 构建环境的自举链 | 构建环境自举的 build-env 目标 | 块面 CL-RM-501975 载 1997 年 12 月 6 日 Gurney 以 src/Makefile 的 build-env 目标导出环境变量，CL-RM-505865 载手册所列 macOS 与 Linux 构建前提。 |
| V36.10.2.3 | 用户空间组件的替换 | 安装器整簇替换：sysinstall 退出与 bsdinstall 接替 | 块面 CL-RM-499619 载 sysinstall 与 libdisk、sade 移除由 bsdinstall 与 bsdconfig 接替，CL-RM-499620 载 bsdinstall 支持 ZFS 根安装并统一配置菜单。 |
| V36.10.3.1 | 软件安装路径的二进制转向 | 六个旧包工具移除与 pkg(7) 的单一入口 | 块面 CL-RM-499606 载 pkg_add 等六个旧包工具移除而 pkg(7) 成为二进制包入口，CL-RM-499607 载升级须先跑 pkg2ng 转换包数据库。 |
| V36.10.3.2 | 包与 Ports 树的衔接环节 | Ports 与 packages 的两条互补路线 | 块面 CL-RM-499671 与 CL-RM-499672 载 Ports 从源码、packages 从预编译二进制互补且几乎每 port 另有 package，CL-RM-499673 载 HEAD 与季度分支须同分支。 |
| V36.10.3.3 | 包元数据的治理规则 | pkg2ng 转换不可逆与包数据库的迁移 | 块面 CL-RM-501908 载六个旧包工具移除而 pkg(7) 成为唯一入口，CL-RM-505296 载 pkg2ng 转换不可逆且转换后传统 pkg_* 工具不应再使用。 |
| V36.10.4.1 | 宿主虚拟化的准入线 | bhyve 进入基本系统的 VT-x 与 EPT 门槛 | 块面 CL-RM-499608 载 bhyve(8) 随 FreeBSD 提供且需 VT-x 与 EPT，CL-RM-499609 载 virtio(4) 的 BSD 许可净室实现覆盖磁盘、网络与内存气球。 |
| V36.10.4.2 | 宿主角色的资源分配 | amd64 内核可寻址内存由 1TB 增至 4TB | 块面 CL-RM-499628 载 amd64 内核可寻址内存上限由 1TB 升至 4TB，CL-RM-499629 载 UFS 可在挂载读写状态下用 growfs 扩容。 |
| V36.10.4.3 | 虚拟化与容器的分工 | jail 轻量隔离与 bhyve 完整虚拟化的分工 | 块面 CL-RM-501920 载 bhyve 纳入基本系统并同段列 virtio、Hyper-V、vmx 与 Xen PVHVM 支持，CL-RM-505297 载虚拟化共享资源的背景。 |
| V36.10.5.1 | 域名解析件的换装 | BIND 移出基本系统与 unbound 本地解析接入 | 块面 CL-RM-499610 载 BIND 移出基本系统并导入 NLnet Labs 的 unbound(8) 提供本地解析与 DNSSEC，CL-RM-499611 载 nslookup、dig 改用 host 与 drill。 |
| V36.10.5.2 | 服务组件的专门化 | unbound 非 BIND 替代品与权威服务分工 | 块面 CL-RM-499714 与 CL-RM-499715 载 unbound 作本地解析且非 BIND 替代品、BIND 仍在 Ports，CL-RM-499716 载 nslookup、dig 移出基本系统。 |
| V36.10.5.3 | 替换过程的兼容要求 | resolv.conf 的转发器配置与 DNSSEC 兼容边界 | 块面 CL-RM-501909 载 BIND 换 unbound 与工具替代，CL-RM-505298 载 resolv.conf 名称服务器配置为 Unbound 转发器且不支持 DNSSEC 时本地解析失败。 |
| V36.10.6.1 | 新硬件进入的门径 | nvme(4) 加入与 NVM Express 标准接入 | 块面 CL-RM-499621 载 nvme(4) 加入并支持面向 PCIe SSD 的 NVM Express，CL-RM-499622 载 Mellanox 驱动固件更新至 2.30.3200 并新增 ConnectX3 VPI。 |
| V36.10.6.2 | 嵌入式平台的门槛 | ARM 默认 ABI 转向 ARM EABI 的第二层门槛 | 块面 CL-RM-499623 载 Raspberry Pi 支持加入，CL-RM-499624 载 ARM 默认 ABI 改为 ARM EABI 及 ARMv6、ARMv7、SMP、TLS 改进，CL-RM-499625 载 ARM 超级页支持。 |
| V36.10.6.3 | 硬件清单的维护责任 | re(4) 与 vr(4) 大修和 wpi(4) 稳定性修补 | 块面 CL-RM-499630 载 USB 音频参考设计 2.0 支持加入，CL-RM-499631 载 re(4) 与 vr(4) 大修及 wpi(4) 稳定性修复。 |
| V36.10.7.1 | 长期过渡的工具替换终点 | byacc 导入与 flex 替代 lex 的终点样式 | 块面 CL-RM-499939 载 byacc 导入与 flex 替代 lex，CL-RM-499940 载 BSD 许可 cpio 取代 GNU 版而 gcpio 仍在。 |
| V36.10.7.2 | 过渡完成的验收步骤 | 验收步骤：GCC 停建与旧包工具的删除 | 块面 CL-RM-499711 与 CL-RM-499712 载 clang 默认平台不建 GCC 与 GNU libstdc 而 pc98 仍默认构建，CL-RM-499713 载六个旧 pkg_* 工具移除。 |
| V36.10.7.3 | 过渡后的兼容承诺 | freebsd-update 的二进制升级承诺 | 块面 CL-RM-501921 载 freebsd-update 二进制升级只更新未改动的用户空间工具与 GENERIC、SMP 内核，CL-RM-505299 载大版本 ABI 差异与包升级要求。 |
| V36.10.8.1 | 许可构成的改写过程 | GNU patch 与 sort 的 BSD 许可对换 | 块面 CL-RM-499937 载 GNU patch、sort 由 BSD 版替换，CL-RM-499938 载 ar、ranlib 与 bc、dc 的 BSD 版取代 GNU 版。 |
| V36.10.8.2 | 许可与功能的权衡 | GPL 不带版权文件分发二进制的合规追问 | 块面 CL-RM-501937 载 1995 年 8 月 29 日 Satoshi Asami 追问 GPL 是否允许不带版权文件分发二进制，CL-RM-505950 载 GPL 传染性与版本不兼容。 |
| V36.10.8.3 | 许可治理的长期效果 | COPYRIGHT 文件便于许可核查 | 块面 CL-RM-501938 载 1995 年 8 月 28 日 Paul Richards 主张在 Ports 区每 Port 放 COPYRIGHT 文件便于核查许可，CL-RM-505951 载 Porter 手册要求每 port 记录许可。 |
| V36.10.9.1 | Linux 3.x 的同期线 | drm2 Radeon 驱动自 Linux 3.8 移植 | 块面 CL-RM-501947 载 drm2 Radeon 驱动自 Linux 3.8 移植，CL-RM-505300 载 OFED 与 InfiniBand 核心更新至与 Linux 3.7 相同版本。 |
| V36.10.9.2 | Windows 10 的合并策略 | Hyper-V 半虚拟化驱动并入 GENERIC | 块面 CL-RM-501948 载 Hyper-V 半虚拟化驱动并入 amd64 GENERIC 且 i386 须以 loader 变量加载，CL-RM-505301 载 Hyper-V 小组与一等客体及 bhyve 的 Windows 支持。 |
| V36.10.9.3 | Solaris 11 的收缩 | zio nop-write 改进自 Illumos 引入 | 块面 CL-RM-501949 载 zio nop-write 改进自 Illumos 引入 ZFS 且校验和相同则跳过覆盖以减少 I/O。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：8—17，均值 12.6
- 8—12 字 10/27（37.0%）；≥15 字 7/27（25.9%）；冒号副题 5/27；含“的” 15/27（55.6%）
