# 008-21 拟题批记 ftitle-V36-c11-b001（V36 第 11 章）

**批次**：`ftitle-V36-c11-b001`｜**卷**：V36｜**章**：第 11 章｜**题数**：24（保留 0／替换 24）
**来源**：`script/_tmp_title_stage/V36-c11.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V36.11.1.1 | AArch64 进入发行体系 | ARMv8 专号所记：arm64 端口为 11.0 补齐 Tier-1 属性 | 块面 CL-RM-499655 与 CL-RM-499656 载 2016 年 Journal ARMv8 专号记 arm64 端口为 11.0 补齐 Tier-1 属性。 |
| V36.11.1.2 | 架构覆盖的扩张幅度 | 架构版图由 x86 扩至 ARM 的发行件组合 | 块面 CL-RM-499728 与 CL-RM-499729 载 11.0 注记新增 ARM AArch64 初步支持并由发行工程构建 arm64 虚拟机与存储棒镜像。 |
| V36.11.1.3 | 新架构的发行门槛 | 新架构 Tier-1 门槛的自举与 Ports 包覆盖 | 块面 CL-RM-499657 与 CL-RM-499658 载 Tier-1 须自举并具完整 Ports 包集合、ThunderX 网络驱动 4 核饱和 10 Gbps。 |
| V36.11.2.1 | 启动链的架构分歧 | ThunderX 启动链：Boot ROM 至 Cavium UEFI 的四级固件 | 块面 CL-RM-499667 与 CL-RM-499668 载 ThunderX 启动链经 Boot ROM、BL1 至 BL3 到 Cavium UEFI，loader(8) 原生 ARM64 几乎不改。 |
| V36.11.2.2 | 设备模型的移植要点 | PCIe zone 拓扑与 ITS 中断映射的设备模型移植 | 块面 CL-RM-499669 与 CL-RM-499670 载 ThunderX 200 多个 PCIe 端点分三 zone、中断仅 MSI 与 MSI-X 且 ITS 需 quirk。 |
| V36.11.2.3 | 用户空间的连续性保障 | freebsd-update 二进制升级与未改动文件的界线 | 块面 CL-RM-499946 与 CL-RM-499947 载 freebsd-update 更新未改动用户态工具与 GENERIC 内核、mrouted 移出由 net/mrouted port 承接。 |
| V36.11.3.1 | UEFI 的引入步骤 | mkimg 的 MBR EFI 分区类型与 EFI loader 的 bzipfs 挂载 | 块面 CL-RM-499957 与 CL-RM-499958 载 mkimg 支持 MBR EFI 分区类型、EFI loader 新增 bzipfs 支持。 |
| V36.11.3.2 | 安全启动的签名环节 | uefisign(8) 签名工具与安全启动的发行链环节 | 块面 CL-RM-501988 载 11.0 注记新增 UEFI Secure Boot 签名工具 uefisign(8)（r279315，FreeBSD 基金会赞助）。 |
| V36.11.3.3 | 固件更替的过渡账 | mkimg 两项改动：MBR EFI 分区与 r279139 镜像容量 | 块面 CL-RM-501989 载 mkimg 支持 MBR EFI 分区类型（r276893）并可指定镜像容量（r279139），为双路径并存的一笔。 |
| V36.11.4.1 | 终端硬件假设的退场 | vt(4) 默认控制台与 syscons 的 kern.vty 开关 | 块面 CL-RM-499942 与 CL-RM-499943 载 vt(4) 成为默认控制台而 syscons 留 kern.vty 开关、新增 ttys 类 3wire。 |
| V36.11.4.2 | 控制台驱动的替代件 | spclkeys 位图改为逐键变量与 vt(4) 并入 GENERIC | 块面 CL-RM-499778 与 CL-RM-499779 载 VT 配置移除而 vt(4) 并入 GENERIC、spclkeys 位图改为逐键 kbd_* 变量。 |
| V36.11.4.3 | 图形与控制台的衔接 | kern.vty=vt 的 loader 提示符设置与图形会话衔接 | 块面 CL-RM-501990 载 r268045 移除 VT 内核配置、vt(4) 并入 GENERIC 并以 kern.vty=vt 在 loader 启用。 |
| V36.11.5.1 | 无线支持的扩面进程 | 无线栈默认隐藏物理设备：net.wlan.devices 查询 | 块面 CL-RM-499732 与 CL-RM-499733 载 iwm(4) 自 OpenBSD 导入、无线栈默认隐藏物理设备并以 net.wlan.devices 查询。 |
| V36.11.5.2 | 图形栈的期望提升 | drm 与 Linux 3.8.13 对齐及 Mesa 9.2 的版本门槛 | 块面 CL-RM-499944 与 CL-RM-499945 载 drm/i915 新增硬件上下文并支持 Mesa 9.2 起、drm 对齐 Linux 3.8.13。 |
| V36.11.5.3 | 现代设备的接入顺序 | nvd(4) 与 nvme(4) 驱动默认并入 GENERIC 内核 | 块面 CL-RM-499963 与 CL-RM-499964 载 iwm 自 OpenBSD 导入、nvd 与 nvme 驱动默认并入 GENERIC。 |
| V36.11.6.1 | 历史平台的系统性退出 | pc98 自 Tier-2 降档至 12.0 前移除的版次节点 | 块面 CL-RM-499688 与 CL-RM-499689 载 pc98 维护至 2010、软盘引导移除时降 Tier-2、12.0-RELEASE 前移除。 |
| V36.11.6.2 | 退出判据的公开化 | 退出判据的两种公开：nfe(4) 默认归属与 IPX 协议 | 块面 CL-RM-499948 与 CL-RM-499949 载 nve(4) 移除改指 nfe(4)、IPX 协议移除且 11 及以后不再支持。 |
| V36.11.6.3 | 退出后的维护责任 | Unsupported 表的 Last Supported Release 列与末版登记 | 块面 CL-RM-499954 与 CL-RM-499955 载 Platforms 页 Unsupported 表以 Last Supported Release 列登记 Alpha 6.4 与 PC98 11.4。 |
| V36.11.7.1 | 多平台操作的成型 | arm64 初始支持与初始 SMP 的多平台扩展 | 块面 CL-RM-499959 与 CL-RM-499960 载 11.0 新增 ARM AArch64 初始支持与 FreeBSD/arm64 初始 SMP。 |
| V36.11.7.2 | 发行件组合的重排 | 发行工程的云托管商 VM 镜像与 u-boot ARM 镜像 | 块面 CL-RM-499961 与 CL-RM-499962 载发行工程为云托管商生产 VM 镜像、无外部工具构建 ARM 镜像。 |
| V36.11.7.3 | 通用化的制度含义 | Platforms 页页脚的具名维护者与修订日 | 块面 CL-RM-499967 与 CL-RM-499968 载 Platforms 页自界为受支持平台清单、页脚署具名维护者与修订日。 |
| V36.11.8.1 | 平台分级的档位表 | 档位表三列：amd64 各版 Tier 1 与 i386 的降档 | 块面 CL-RM-499950 与 CL-RM-499953 载 Platforms 页三列档位表列 amd64 各版 Tier 1、i386 自 15.x 起 Unsupported 并预告未来档位。 |
| V36.11.8.2 | 档位变更的留痕法 | 逐版次留痕的档位表与 Unsupported 表末版列 | 块面 CL-RM-499965 与 CL-RM-499966 载 Platforms 页三列档位表逐版次留痕、Unsupported 表记 Alpha 6.4 与 pc98 11.4 等末版。 |
| V36.11.8.3 | 平台更替的年度排期 | i386 与 armv6 的 15.x 除名及 riscv64 的 16.x 拟除名 | 块面 CL-RM-499952 载 Platforms 页 i386 与 armv6 于 15.x 除名、riscv64 于 16.x 拟除名。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：12—18，均值 14.5
- 8—12 字 4/24（16.7%）；≥15 字 11/24（45.8%）；冒号副题 6/24；含“的” 19/24（79.2%）
