# 008-21 拟题批记 ftitle-V41-c10-b001（V41 第 10 章）

**批次**：`ftitle-V41-c10-b001`｜**卷**：V41｜**章**：第 10 章｜**题数**：25（保留 3／替换 22）
**来源**：`script/_tmp_title_stage/V41-c10.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V41.10.1.1 | Xen 域的运行位阶 | Xen 域：控制域与客户域的权限分级 | 旧题“运行位阶”系自造词。正文据 NetBSD/xen 移植页与 Belopuhov 2016 年 BSDCan 演讲，述 domain 0 管理客户域、授权表条目以域号授帧访问权，改以控制域与客户域的权限分级立题。 |
| V41.10.1.4 | Xen 支持的版本鼓点 | NetBSD/xen 移植的来历与版本变更：2004 年提交与 11.0、12.0 | 旧题“版本鼓点”为自造比喻。正文引 NetBSD/xen 移植页：Christian Limpach 于 2004 年 3 月 11 日提交，移植为 i386 与 amd64 扩展，并列 11.0、12.0 变更清单，故改题。 |
| V41.10.1.5 | 虚拟化平台的适配账单 | 适配 Xen 的代价：PVHVM 驱动实现与移植扩展 | 旧题“适配账单”为自造比喻。正文引 NetBSD/xen 移植页的 i386 与 amd64 扩展及 Belopuhov 2016 年 BSDCan 演讲的 PVHVM 驱动实现，故改以驱动实现与移植扩展立题。 |
| V41.10.2.1 | NVMM 的接口形制 | NVMM 内核驱动：MI 前端与可插拔 MD 后端 | 旧题“接口形制”用词生硬。正文引 nvmm(4) 手册页：nvmm 驱动由通用 MI 前端与可插拔 MD 后端构成，实践中由 libnvmm(3) API 使用，故以 MI 前端与可插拔 MD 后端立题。 |
| V41.10.2.2 | libnvmm 的调用范式 | libnvmm 调用接口：QEMU 加速与 nvmmctl 上限输出 | 旧题“调用范式”用词失准。正文引《NetBSD Guide》2026 年版：nvmm 常用作 QEMU 加速器，nvmmctl identify 列出最大机器 128、每机 VCPU 256 与内存 128G，故以调用接口立题。 |
| V41.10.2.3 | 虚拟处理器的执行轨辙 | QEMU 的 NVMM 加速与无加速时的指令模拟 | 旧题“执行轨辙”为自造词。正文引《NetBSD Guide》2026 年版的 qemu-system-x86_64 -accel nvmm 命令，并称无加速时每条 CPU 指令皆须模拟，故改题。 |
| V41.10.2.4 | NVMM 的硬件依附 | NVMM 的硬件前提：AMD SVM、Intel VMX 与固件启用 | 旧题“硬件依附”为比喻。正文引《NetBSD Guide》2026 年版：需 AMD SVM 或 Intel VMX 的 CPU，未来可增 MD 后端，且固件默认关闭虚拟化须启用，故以硬件前提立题。 |
| V41.10.2.5 | 监控框架的安全外沿 | NVMM 设备权限与 securelevel：非 root 运行与开机加载 | 旧题“安全外沿”为自造词。正文引《NetBSD Guide》2026 年版：/dev/nvmm 默认属 root 与 nvmm 组、建议非 root 运行，开机加载可保 securelevel 1 并阻止开机后载入模块，故改题。 |
| V41.10.3.1 | 云镜像的制作流水 | NetBSD 预装镜像：自定义 live 镜像与 build.sh 构建 | 旧题“制作流水”为自造比喻。正文引《The NetBSD Guide》只述自定义预装 live 镜像（嵌入式大规模部署）与 build.sh -m evbarm -a aarch64 release，未述发行产物转换，改按正文立题。 |
| V41.10.3.2 | 云平台的驱动装具 | NetBSD 8.0 的网络栈与存储驱动：NET_MPSAFE、WAPBL 与 cgd | 旧题“驱动装具”为自造比喻。正文引《Announcing NetBSD 8.0》（2018 年 7 月 17 日）的 NET_MPSAFE 网络栈加固与 WAPBL 改进，及《The NetBSD Guide》的 cgd 逻辑磁盘驱动，改题。 |
| V41.10.3.3 | 云环境的启动约束 | NetBSD 启动配置：NVMM 的 securelevel 与 UEFI、FDT 设备树 | 旧题“云环境的启动约束”与正文不合：所引《The NetBSD Guide》的 NVMM 启动加载与 securelevel、NetBSD 8.0 公告的 (U)EFI 与 evbarm FDT 均非云环境专论，改以启动配置立题。 |
| V41.10.3.4 | 云部署的运维接口层 | build.sh 与 etcupdate：云镜像的构建与配置更新 | 旧题“运维接口层”为自造概括。正文引《The NetBSD Guide》的 build.sh distribution 与 kernel=GENERIC modules 构建，及 etcupdate 以 -s srcdir 指源码树更新配置，改题。 |
| V41.10.3.5 | 云场景的适用判定 | NetBSD 许可与虚拟机用途：测试、多系统与隔离 | 旧题“适用判定”空泛。正文引《Announcing NetBSD 8.0》称代码全为非限制性许可、免版税，又引《The NetBSD Guide》列虚拟机用于测试、运行不同操作系统与隔离系统各部分，改题。 |
| V41.10.4.1 | 隔离形态的技术货架 | NetBSD 隔离手段：虚拟机用途与 NVMM 硬件加速 | 旧题“技术货架”为自造比喻，thesis 称含进程隔离与轻量容器而正文未述。正文只引《The NetBSD Guide》的虚拟机用途与 nvmm(4) 的 MI 前端、MD 后端结构，按正文改题。 |
| V41.10.4.2 | 进程隔离与系统隔离的界线 | 共享内核与独立内核：NVMM 的 securelevel 1 与无加速客户机 | 旧题“进程隔离与系统隔离的界线”与正文不合：正文未述两种隔离，只以 NVMM 启动加载的 securelevel 1 与无加速时逐条指令模拟比附共享内核与独立内核，故按引文降级改题。 |
| V41.10.4.3 | 部署形态的资源紧箍 | 便携设备的敏感信息：cgd 卷权限与 securelevel | 旧题“资源紧箍”为自造比喻，thesis 称资源约束决定形态选择；正文引《The NetBSD Guide》只述便携设备硬盘敏感信息易失、cgd 卷挂载后的文件权限与 securelevel 等措施，未涉资源约束，改题。 |
| V41.10.4.4 | 隔离方案的组合配方 | CCD 磁盘拼接与 securelevel 2 的 Veriexec 挂载防护 | 旧题“组合配方”为自造比喻。正文引《The NetBSD Guide》述 CCD 驱动拼接物理磁盘为伪卷（对照 RAIDframe 跨几何限制），及挂载后升 securelevel 至 2 防新层危及 Veriexec，改题。 |
| V41.10.4.5 | 部署实践的取舍准绳 | libnvmm 的 API 与 NetBSD 10 的 vm.swap_encrypt 加密交换开关 | 旧题“取舍准绳”为自造比喻，正文两段引文仅述 nvmm 由 libnvmm(3) API 使用及 NetBSD 10 以 sysctl 开关 vm.swap_encrypt=1 取代加密交换，未涉部署取舍，降级改题。 |
| V41.10.5.2 | 轻量隔离的实现地基 | 轻量隔离的实现：NVMM 加速与 virtio_mmio 配置 | 旧题“实现地基”为自造比喻。正文引《The NetBSD Guide》：nvmm(4) 借 CPU 虚拟化扩展作 QEMU 加速器；引《FreeBSD on Firecracker》：Firecracker 内核配置加 device virtio_mmio，改题。 |
| V41.10.5.3 | 轻量方案的资源效率 | Firecracker 的内存与精简内核：128 MB 限制与 mptable 增补 | 旧题“资源效率”空泛。正文引《FreeBSD on Firecracker》：128 MB 内存的测试虚拟机进程频因 OOM 被杀，且 Firecracker 宜用精简内核配置并加 device mptable，改按内存与内核配置立题。 |
| V41.10.5.4 | 与既有虚拟化的接驳 | NetBSD 的 HAXM、Xen 支持与 KVM 的 hypercall 缺失 | 旧题“接驳”为自造词且以介词起首。正文引《FreeBSD on Firecracker》：KVM 非 Xen 不提供 hypercall，用即崩溃；《The NetBSD Guide》另列 HAXM 与设计不同的 Xen，改题。 |
| V41.10.5.5 | 轻量隔离的适用半径 | AWS Lambda 的 Linux 限定与 QEMU 无加速的性能下降 | 旧题“适用半径”为自造比喻。正文引《FreeBSD on Firecracker》述 AWS Lambda 仅支持 Linux、Firecracker 支持为前提，及《The NetBSD Guide》称 QEMU 无加速器性能显著降低，改题。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |
| V41.10.1.2 | Xen 驱动与设备通道 | 题文相合：正文据 Belopuhov 2016 年 BSDCan 演讲述 XenStore 的 backend 与 frontend 字段、Netfront 的授权表与共享环，驱动与设备通道覆盖前后端配对，8 词过门禁。 |
| V41.10.1.3 | PV 与 HVM 的实现分歧 | 题文相合：正文引 Belopuhov 2016 年 BSDCan 演讲，述 OpenBSD 的 pvbus(4) 早期检测与 xen(4) 的 HVM 初始化及 xnf(4) 挂接，PV 与 HVM 两条路径各有依据，8 词过门禁。 |
| V41.10.5.1 | 微型虚拟机的启动时延 | 题文相合：正文引 Percival《FreeBSD on Firecracker》（FreeBSD Journal 2023 年 7—8 月号），述加速 FreeBSD 启动过程及修改 DAD 等待逻辑省下 2 秒，10 词过门禁。 |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：8—19，均值 14.2
- 8—12 字 4/25（16.0%）；≥15 字 13/25（52.0%）；冒号副题 17/25；含“的” 18/25（72.0%）
