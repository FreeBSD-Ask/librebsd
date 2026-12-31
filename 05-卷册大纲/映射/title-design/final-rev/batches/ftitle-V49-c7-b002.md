# 008-21 拟题批记 ftitle-V49-c7-b002（V49 第 7 章）

**批次**：`ftitle-V49-c7-b002`｜**卷**：V49｜**章**：第 7 章｜**题数**：20（保留 6／替换 14）
**来源**：`script/_tmp_title_stage/V49-c7.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V49.7.1.1 | Xen 支持的引入阶段 | 虚拟内核引入的三阶段：可启动、可运行与可生产 | 正文以 2006 年 qemu 安装器挂起、2007 年 1 月 Dillon 三报与 2010 年 64 位内核之答记三阶，明言 Xen 材料见 4.1.4；旧题称 Xen 与正文不合。 |
| V49.7.1.2 | 半虚拟化的适配工作 | 页表修改位、tap 桥接与信箱信号的三层适配 | 正文以 2007 年 1 月 10 日 Dillon 的页表修改位疑点、Ziehau 的 tap 与 bridge 之试及 4 月 9 日信箱信号之议记三层适配；旧题半虚拟化一词过泛。 |
| V49.7.1.3 | 虚拟化路线的资源投入 | 虚拟内核排错、调校与 reboot 之便的投入账 | 正文以 2007 年五件邮件记虚拟内核重编排错、sleep 2 计时 3.99 秒与 reboot 十八至二十八秒之便；旧题只言投入，未及收益。 |
| V49.7.1.4 | Xen 支持的延续状况 | VMware 与 qemu 的体验之限：安装、USB 传递与 dloader 倒计时 | 正文五件为 2004 至 2010 年 VMware 安装挂起、USB 传递 panic、无 slice 镜像被拒与 dloader 倒计时，明言条目之数不在材料；旧题称 Xen 与正文不合。 |
| V49.7.1.5 | 虚拟化探索的实际产出 | vkernel.7 手册、initvkernel 与 virtio 驱动的产出清单 | 正文列 2007 年 vkernel.7 的 vn0s0 修订、2008 年 leaf 的 initvkernel 与 runvkernel 脚本、2012 年 virtio 驱动导入；旧题只言产出未列其物。 |
| V49.7.2.1 | NVMM 自 NetBSD 的移植 | NVMM 移植源方的接口简化、NetBSD 9.0 与上游树之议 | 正文五件皆 NetBSD 列表：2018 年 Rhialto 问 Qemu 可用时点，2019 年 Rytarowski 议接口简化，Nestor 记 nvmm 入 9.0，2020 年 Campbell 问上游树；旧题六字过简。 |
| V49.7.2.3 | 硬件虚拟化的性能表现 | NVMM 加速下的 Linux 引导、virtio 与 qemu-nvmm 中的 chromium | 正文五件为 NVMM 加速下 Linux 引导、virtio 网络、NFS 上 ffs 损坏与 qemu-nvmm 中 chromium 可跑，明言无吞吐时延之数；旧题称性能表现过实。 |
| V49.7.2.5 | 移植后的维护归属 | NVMM 维护的 REPE CMPS 补丁、ATF 之难与 DragonFlyBSD 回流 | 正文记 2020 年 11 月补丁回退后 Nestor 二问、Zandijk 的 libnvmm 补丁与 ATF 之难及 2024 年 Brownlee 自 DragonFlyBSD 同步；旧题抽象。 |
| V49.7.3.2 | 隔离边界的技术实现 | 隔离边界的三处漏项：chroot 句柄逃逸、devfs 与 sysvipc | 正文以 1997 年 Losh 的 chroot 句柄逃逸、2010 年 jail 内 devfs 与控制台登出 panic、2017 年 allow.sysvipc 之漏记边界；旧题抽象。 |
| V49.7.3.3 | 容器化用法的实际场景 | jail 服务托管与构建交互隔离的两类用法 | 正文以 2002 年 Shorter 的 sshd 与 syslogd 托管、2004 年 rcng 刷屏、2005 年 less 断开与 2015 年 Lucas 的 ezjail 之问记两类用法；旧题泛称场景。 |
| V49.7.3.5 | 机制限制与安全取舍 | jail 安全取舍的 allow.mount 默闭与 reaper 隔离 | 正文以 2004 年 Dillon 的 userland audit、2021 年 SA-21:10 的 allow.mount 挂载逃逸与 2025 年两 reaper 隔离致 newsyslog 不转日志记取舍；旧题抽象。 |
| V49.7.4.1 | 云主机上的安装可行性 | EC2 AMI 补丁入树、ena(4) 默认网卡与云镜像之可得 | 正文以 2004 年 LiveCD 双光驱 panic、2005 年安装盘 libpanel 缺失、2014 年 freebsd-cloud 列表、2015 年 EC2 AMI 补丁与 2018 年 ena(4) 默认；旧题笼统。 |
| V49.7.4.4 | 小规模部署的适用判断 | 小规模部署的尺度：安装默认、DHCPD 取舍与 ACL 之缺 | 正文以 2005 年 Pressey 安装器网络默认、2004 年 DHCPD 留作 package、2014 年 MATHRICE 五城八机之 ACL 需求与 2015 年无 ACL 支持；旧题抽象。 |
| V49.7.4.5 | 云适配的投入产出评估 | 云适配投入的 bhyve 移植、热迁移与 EC2 AMI 品类细分 | 正文列 2018 年 bhyve 移植 SmartOS、2021 年热迁移评审、2024 年 small 品类 AMI 与 2026 年 pre-patched AMI，以维护之费与用户增量论取舍；旧题泛称评估。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |
| V49.7.2.2 | hypervisor 接口的实现层次 | 正文以 2019 年 Villard 的 /dev/nvmm 权限与 nvmm_init 公开、2020 年 REPE CMPS 解码、2023 年 PKU 之议记两层；旧题准确通顺，保留。 |
| V49.7.2.4 | NVMM 与既有虚拟化方案的并置 | 正文以 2020 至 2023 年 KVM 与 XEN 经验、上游 QEMU 只支持 CURRENT 与 -vga vmware 之荐记方案并置；旧题准确，保留。 |
| V49.7.3.1 | Jail 机制的继承来源 | 正文以 2004 年 DragonFly 1.1 的 rc.d/jail 未知 OID、2006 年 kern_jail.c 构建失败与 2009 年 Gritton 新框架记继承；旧题准确，保留。 |
| V49.7.3.4 | 隔离与现代部署的衔接 | 正文以 2008 年 multi-IP jail、2010 年 rc 系统不堪、2012 年 jail.conf、2014 年 iocage 与 2018 年 VIMAGE 入 base 记衔接；旧题准确，保留。 |
| V49.7.4.2 | 虚拟化平台兼容的验证 | 正文以 2004 年 VMware 4.5.1、2018 年 bhyve UEFI 黑屏与 Xen 自启之问、2025 年 virtio 协议与 2026 年 jail 内 bhyve 记平台与版本；旧题准确，保留。 |
| V49.7.4.3 | 云环境运维的实际门槛 | 正文以 2017 年 512MB VPS 之 IPFW3 泄漏、Marketplace 名义错位与 2019 年 ZFS 及 ARM64 AMI 自建记资源与镜像门槛；旧题准确，保留。 |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：8—20，均值 14.6
- 8—12 字 6/20（30.0%）；≥15 字 11/20（55.0%）；冒号副题 4/20；含“的” 19/20（95.0%）
- 本批为 partial 批：本章其余 12 题尚未拟（见 `V49-c7-todo.tsv`）
