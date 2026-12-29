# 008-21 拟题批记 ftitle-V36-c12-b001（V36 第 12 章）

**批次**：`ftitle-V36-c12-b001`｜**卷**：V36｜**章**：第 12 章｜**题数**：25（保留 0／替换 25）
**来源**：`script/_tmp_title_stage/V36-c12.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V36.12.1.1 | 64 位成为主要环境 | 32 位内核移除 mps(4) 与 powerpc64 默认启用 ixl(4) | 块面 CL-RM-499879 载 mps(4) 移出 32 位 GENERIC，CL-RM-499880 载 ixl(4) 于 powerpc64 默认启用，一减一加支撑方向判断。 |
| V36.12.1.2 | 平台重心的计量尺 | amd64 与 aarch64 的 Tier 1 地位与 i386 的 Unsupported 退场 | 块面 CL-RM-502021 载 Platforms 页 amd64 与 aarch64 为 Tier 1、i386 自 15.x 起 Unsupported，CL-RM-505471 载 2003 年 amd64 与 2021 年 AArch64 的 Tier-1 时点。 |
| V36.12.1.3 | 32 位角色的转换 | 32 位测试迁往 64 位硬件的 lib32 与 COMPAT_FREEBSD32 | 块面 CL-RM-499784 载 32 位测试靠 64 位硬件与 lib32、i386 CPUTYPE 最后上调，CL-RM-499785 载 mps(4) 改用 atomic_swap_64 后在 32 位 powerpc 与 mips 禁用。 |
| V36.12.2.1 | 移植对象转为维护对象 | armv6 与 armv7 的默认 EFI 引导与 capsicum(4) 启用 | 块面 CL-RM-499828 载 ARM 默认启用 USB OTG 串口终端、armv6 与 armv7 默认 EFI 及 PINE64-LTS 镜像，CL-RM-499829 载 armv6 与 armv7 默认启用 capsicum(4)。 |
| V36.12.2.2 | 维护承诺的资源底账 | 12.0 注记的赞助署名：iXsystems 存储模拟与 HardenedBSD 的 jail | 块面 CL-RM-499830 载 virtio_scsi 与 NVMe 模拟由 iXsystems 赞助，CL-RM-499831 载 jail 内 bhyve 的 sysctl 由 HardenedBSD 与 G2 赞助。 |
| V36.12.2.3 | 长期维护的技术债 | 15 个网卡驱动的 12.0 弃用、13.0 移除与 DRM 的 kmod 替代 | 块面 CL-RM-499832 载 DRM 驱动弃用并改走 kmod 包与 pkg、module_blacklist 强建议，CL-RM-499833 载 15 个网卡驱动 12.0 弃用且 13.0 不在。 |
| V36.12.3.1 | 退出按版次逐轮推进 | ctm(1) 与 amd(8) 的弃用和 13.0 移除 | 块面 CL-RM-499834 载 amd(8) 弃用并定于 13.0 移除（r355075），CL-RM-499835 载 ctm(1) 及相关工具弃用、13.0 移除（r340444）。 |
| V36.12.3.2 | 退出与连续性的平衡 | freebsd-update(8) 的升级通道与 CPUTYPE 的 13.0 版本界限 | 块面 CL-RM-499837 载 i386 默认 CPUTYPE 自 13.0 起由 486 改为 686 且不影响 12.x，CL-RM-499838 载 freebsd-update(8) 支持跨 RELEASE 与安全分支二进制升级。 |
| V36.12.3.3 | 退出清单的史料面貌 | ubsec(4)、ufm(4) 与 apm(4) 三个驱动的 13.0 预告 | 块面 CL-RM-499789 载 ctm 与 timed 弃用并已在 13.0 移除，CL-RM-499790 载 ubsec、ufm 与 apm 弃用并预告 13.0 移除，均附提交号。 |
| V36.12.4.1 | 引导配置的脚本化改写 | 默认 libstand 解释器改为 Lua 与 kernels_autodetect 选项 | 块面 CL-RM-499744 载默认 libstand 解释器改为 Lua（r338050），CL-RM-499745 载 lua loader 支持模块黑名单、kernels_autodetect 默认 YES。 |
| V36.12.4.2 | 脚本化引导的收益 | 内存盘引导、无特性池与 hint.dev.X.disabled | 块面 CL-RM-499839 载内存盘引导、无特性池与 hint.dev.X.disabled，CL-RM-499840 载控制台显示在引导器内并可切换设备。 |
| V36.12.4.3 | 引导错误的定位法 | 引导期 errata：UEFI 加载器内存碎片与微码挂起 | 块面 CL-RM-499841 载 12.2 errata 记 UEFI 加载器内存碎片，CL-RM-499842 载 12.3 errata 记引导期微码加载挂起。 |
| V36.12.5.1 | 安装链路的完整化 | bsdinstall 与 zfsboot 的 UEFI+GELI 安装选项 | 块面 CL-RM-499739 载 bsdinstall 与 zfsboot 提供 UEFI+GELI 安装选项（r338282），CL-RM-499740 载 loader 支持 geli 覆盖全架构与类磁盘设备。 |
| V36.12.5.2 | 加密与启动的耦合 | geli_groups 与 rc 阶段的多 provider 挂接 | 块面 CL-RM-499843 载 geli(8) 同口令一次初始化多个 provider，CL-RM-499844 载 geli_groups 使 rc 启动时挂接多 provider。 |
| V36.12.5.3 | 链路完整性的验收 | large_dnode 数据集引导与已安装内核清单探测 | 块面 CL-RM-499881 载 loader 可从 large_dnode 的 ZFS 数据集引导，CL-RM-499882 载 lua loader 可探测已安装内核清单。 |
| V36.12.6.1 | NUMA 成为普通条件 | 普通条件的确立：NUMA 默认启用与 bhyve 拓扑配置 | 块面 CL-RM-499859 载 NUMA 在 amd64 GENERIC 与 MINIMAL 默认启用，CL-RM-499860 载 bhyve 可从用户态控制 CPU 拓扑。 |
| V36.12.6.2 | 服务器硬件的规格差异 | powernv POWER9 的 MMU 初始化与 mlx5tool 的固件更新 | 块面 CL-RM-499861 载 powernv POWER9 的 MMU 初始化支持，CL-RM-499862 载 mlx5tool 覆盖 ConnectX-4、ConnectX-5 与 ConnectX-6 固件更新。 |
| V36.12.6.3 | 拓扑感知的调度开销 | NUMA 默认后调度器的拓扑图、决策与测试 | 块面 CL-RM-502022 载 NUMA 在 amd64 GENERIC 与 MINIMAL 默认启用（r338602，Dell EMC Isilon 与 Netflix 赞助），导言述及拓扑图、决策与测试三处复杂度。 |
| V36.12.7.1 | 兼容包袱的计量单位 | ixlv 与 iavf 的硬链接与旧 gdb 的移位 | 块面 CL-RM-499864 载 ixlv 为 iavf 硬链接以保升级兼容，CL-RM-499865 载旧 gdb 移位至 /usr/libexec 且 gdbserver 与 gdbtui 不再安装。 |
| V36.12.7.2 | 减轻包袱的具体手法 | 两类移除：15 个网卡驱动与 1970 年代的 lint 工具 | 块面 CL-RM-499741 载 15 个网络驱动 12.0 弃用、13.0 移除（r339735），CL-RM-499742 载 xlint 与 lint 构建能力已移除。 |
| V36.12.7.3 | 包袱减轻的取舍线 | pmtimer 移出 i386 GENERIC 与 COMPAT_LINUXKPI 加入 | 块面 CL-RM-499866 载 pmtimer 移出 i386 GENERIC 且功能并入 apm，CL-RM-499867 载 amd64 GENERIC 新增 COMPAT_LINUXKPI 与 mlx5en。 |
| V36.12.8.1 | 旧设计包袱的主动卸载 | lmc(4)、ixgb(4)、nxge(4) 与 vxge(4) 的整批移除 | 块面 CL-RM-499845 载 lmc、ixgb、nxge 与 vxge 四驱动移除，CL-RM-499846 载 token-ring 与 Arcnet 协议支持移除。 |
| V36.12.8.2 | 卸载对象的甄选线 | kdb_on_nmi 的移除与 panic_on_nmi 的承接 | 块面 CL-RM-499916 载 kdb_on_nmi 移除而 panic_on_nmi 承接（r364002），CL-RM-499917 载 xlint 与 lint 构建能力移除。 |
| V36.12.8.3 | 卸载后的替代方案 | asf(8) 的功能并入 kgdb(1) 与 jedec_ts 的替换 | 块面 CL-RM-499847 载 asf(8) 移除而 kgdb(1) 已接管，CL-RM-499848 载 jedec_ts(4) 移除而由 jedec_dimm(4) 替代。 |
| V36.12.9.1 | Linux 5.x 的容器路线 | 单系写法下的接口对照：getrandom 与 Linux 的兼容 | 块面 CL-RM-502023 载 12.0 新增 getrandom(2) 与 getentropy(3) 且与 Linux、OpenBSD 兼容（r331279），CL-RM-505472 载 pot 框架始于 2018 年。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：9—18，均值 13
- 8—12 字 10/25（40.0%）；≥15 字 8/25（32.0%）；冒号副题 5/25；含“的” 19/25（76.0%）
