# 008-21 拟题批记 ftitle-V18-c5-b002（V18 第 5 章）

**批次**：`ftitle-V18-c5-b002`｜**卷**：V18｜**章**：第 5 章｜**题数**：35（保留 4／替换 31）
**来源**：`script/_tmp_title_stage/V18-c5.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V18.5.1.4 | 归档链接可追溯性的推理 | 归档链接的可追溯诉求与 msgid 兼容方案 | 正文据 Bottomley 2025 年 10 月 ksummit 帖，论 lore 服务端以 msgid 为输入产出可点击链接、兼容既有工具链的折中方案；旧题“推理”非所指，与 H1 可追溯诉求不合。 |
| V18.5.2.7 | 链接标签格式从惯例到成文 | Link 标签格式规范：msgid 链接与 lore 链接的取舍 | 正文据 Ryabitsev 2024 年 6 月 ksummit 帖，Link 写法在 patch.msgid.link 与 lore.kernel.org 间二选一、/r/ 早已不必要，规范核心在溯源；旧题“从惯例到成文”为谓语句且无成文文档之据。 |
| V18.5.3.2 | 反对冗余与失真的核心理由 | git notes 集中共享与合并树层级化的反对意见 | 正文据 Bottomley 2025 年 10 月与 Levin 2024 年 6 月 ksummit 帖，反对 notes 集中共享与合并树层级化，Levin 另提共维护者组；正文无冗余与失真之论，旧题失据。 |
| V18.5.5.4 | 静态检查工具停摆的处置插曲 | 静态检查工具的迁移与 sparse 的 bitwise 属性落地 GCC | 正文据 Triplett 2017 年 10 月 ksummit-discuss 帖引 GCC bugzilla 59852，提议把 sparse 的 bitwise 属性落地 GCC，并及端序标注责任；材料明言无 sparse 停摆记录，旧题失据。 |
| V18.5.5.7 | 静态检查实测价值的当事人辩护 | bpftool 双授权标签补正与 2.6.18-rc4-mm2 宣告评语 | 正文两块分记 Monnet 2021 年 11 月 bpftool 双授权 SPDX 标签补丁与 Morton 发布 2.6.18-rc4-mm2 的评语及 1544 个补丁，未涉静态检查实测，旧题与正文不符。 |
| V18.5.6.1 | 搬运工具链的离线流程构想 | public-inbox 多收件箱镜像的 grokmirror 清单构想 | 正文据 Eric Wong 2023 年 11 月 ksummit 帖：已发布 clone 与 fetch 镜像单个 inbox，2.0 版拟以 grokmirror 清单一次镜像多个 inbox 且仍在开发；正文无离线流程之说。 |
| V18.5.7.1 | 归档链接格式之争的收束落处 | 归档链接格式之争的收束与可行性审查 | 正文据 Bonzini 2023 年 11 月 ksummit 帖，格式之争收束于能否从 public-inbox 拉取全部补丁：lore 仓库覆盖接近但不完全，/all 仓库无从过滤非 Linux 项目；旧题“落处”为自造搭配。 |
| V18.5.8.1 | 维护者聚会会前议程的编排过程 | 维护者峰会会前议程：草稿日程与预读问题 | 正文据 Ts’o 2024 年 9 月 ksummit 帖，议程以草稿发给与会者，按时段列回归跟踪、passthrough、Rust 等议题并附 Prework 预读问题；旧题“聚会”与“编排过程”不合正文。 |
| V18.5.8.2 | 工作流是否分享的辩论论点并列 | 工作流分享的征集与开放场次录像差别 | 正文仅据块内摘要：Ted 问还有谁愿分享工作流、拟放 KS 开放场次，KS track 录像而 MS 不录；正文无辩论论点并列，旧题“论点并列”为自造搭配。 |
| V18.5.9.1 | 评审链文件定稿过程的往来步骤 | 评审链文件的初稿承诺与合并窗口追问 | 正文据 Zohar 2017 年 10 月 ksummit-discuss 帖引 Williams 承诺一两周内起草维护者职责文档初稿、Zohar 追问能否赶在下一合并窗口前；本页未见成稿，旧题“定稿过程”失据。 |
| V18.5.11.3 | 加速器议题穿插的原貌保留 | 加速器用户态直提交的 ENQCMD 与 PASID 硬件依据 | 正文据 Luck 2021 年 9 月 ksummit 帖，以 Intel ENQCMD 指令、PASID 与 IOMMU 机制反驳加速器用户态直提交是空想；正文无议题原貌保留之说，旧题失据。 |
| V18.5.11.7 | DRM 统一接口的底层职能 | DRM 核心双许可与内核约十分之一的 SPDX 比例 | 正文据 Asahi Lina 2022 年 8 月 rust-for-linux 帖，以 DRM 核心与大量驱动双许可、SPDX 行约十分之一为双许可反驳棘手之说；正文未论内存管理与 DMA，旧题“底层职能”失据。 |
| V18.5.11.8 | 加速器剥离的设备类型隔离动机 | 加速器剥离的许可动机与 DRM 绑定双许可诉求 | 正文据 Asahi Lina 2022 年 8 月 rust-for-linux 帖：Rust for Linux 约定 GPL-2.0，DRM 与 OpenBSD、FreeBSD 活跃共享代码，故望 DRM 绑定与进程宏双许可；正文无设备类型隔离之论。 |
| V18.5.11.9 | 机器学习负载定位的用户空间契约 | Rust 抽象的责任归属与高层维护者决定权 | 正文据 Ojeda 2022 年 8 月 rust-for-linux 帖，论核心子系统抽象只要有人负责即可写、最终由高层维护者决定；正文未涉机器学习负载与用户空间契约，旧题失据。 |
| V18.5.11.10 | 新主设备号与字符设备的隔离布局 | 字符设备驱动与不可热插拔设备的 devm 去留 | 正文仅据块内摘要：Pinchart 主张字符设备驱动弃 devm 改引用计数加 .release 释放，Mauro 认为 regulator 等不可热插拔设备仍宜用 devm；正文未涉新主设备号，旧题失据。 |
| V18.5.11.11 | 并入 DRM 的复用与区隔权衡 | DRM 的 BSD 支持之争与抽象层来历澄清 | 正文据 Whitwell 2004 年 8 月 lkml 帖，澄清 DRM 宏滥用与 BSD 支持无因果、抽象层先于 FreeBSD 支持存在，Airlie 正整理代码库；正文未论并入 DRM 之复用与区隔。 |
| V18.5.11.12 | 开放用户态门槛争议的直通分歧 | fbdev 合并的 GPL 与 BSD 兼容：drm 三目录分许可 | 正文据 Smirl 2004 年 9 月 lkml 帖，fbdev 目录 8 万行代码难重写难改许可，提出 drm/shared、drm/bsd 用 BSD 与 drm/linux 用 GPL 的目录分许可；正文未论开放用户态门槛。 |
| V18.5.12.1 | 预发布树流程的陈说 | linux-next 流程交代的两面：树间分合与接口边界 | 旧题“陈说”非通行词且漏掉正文核心：Wysocki 与 Johansson 就 fw_get_something 与 of_ 趋同的争论，及 -fixes 并入 linux-next、next-fixes 收窗口补丁的流程。 |
| V18.5.12.9 | 回退补丁的逐版交代 | strlcpy 移植回退请求中的实现语义分歧 | 正文实为 2003 年 Petr Vandrovec 在 strlcpy 转换串中回应 John Belmonte 的 revert 请求，指出 OpenBSD 实现只复制最多 size-1 字符、语义异于 Linux；旧题“逐版交代”无正文支撑。 |
| V18.5.12.10 | 深夜评语的现场笔触 | sun4m 与 sun4d 退役 RFC 回帖的两种相反意见 | 正文实为 Sam Ravnborg 2020-12-19 在 sparclinux 回帖中并置两位来信者对 sun4m 与 sun4d 退役的相反意见，并提及 temlib 项目；旧题“现场笔触”为生造搭配且“深夜”无据。 |
| V18.5.12.11 | 集成树的日常聚合 | Fixes 标签逾八成入稳定树的约定失衡 | 正文实为 Sasha Levin 2024-07-14 在 ksummit 指出逾八成带 Fixes 标签提交进入稳定树，作者因此省略 Stable 标签，并提议引入 Improves 标签；旧题“日常聚合”与正文不合。 |
| V18.5.12.12 | 二分定位的方法源流 | NFSv4 客户端回归的二分定位与提交根因 | 正文实为 2013 年 NFSv4 客户端回归中 Rydberg 二分定位到 Trond Myklebust 的提交 b4a2cf76，Linux 为兼容 FreeBSD 服务端改用 2 word bitmap；旧题“方法源流”与单一案例不合。 |
| V18.5.14.1 | 回移拣选冲突处理的技术面 | CoreOS 五例稳定回归的逐案归因 | 正文为 Sasha Levin 2018-09-07 在 ksummit-discuss 对 CoreOS 五例稳定回归的逐案归因：ext4 三 TB 以上文件系统、tcp 缺前驱、hv_netvsc 误分类等；旧题“技术面”为尾缀垫长。 |
| V18.5.14.7 | IO-APIC 警告洪流的应对策略 | 内核树混用非 GPL 许可证的警告与负担 | 正文实为 Greg KH 在 rust-for-linux 警告 Miguel Ojeda 勿在内核树混用非 GPL 许可证，双重许可须律师签核、是长期维护负担；旧题 IO-APIC 警告洪流与正文完全不合。 |
| V18.5.14.8 | 定时器接线缺陷的源码注释记录 | FreeBSD 虚拟化与图形代码借用中的 GPL 许可障碍 | 正文实为 freebsd-hackers 两帖：Maslan 引 Kip Macy 称 lguest 属 GPL 且 IBM 持权，Craig R 以 FreeGPL 拒吸 Linux fbdev；旧题定时器接线缺陷与正文完全不合。 |
| V18.5.14.9 | 芯片组手册讹误的勘误链条 | htmldocs 噪音四大来源与无警告构建政策 | 正文实为 2002 年 Matthew Emmerton 谈 valgrind 的 GPL 冲突与 htmldocs 噪音四大来源（ABI 校验含 2815 个未文档化 sysfs 符号），并主张无警告构建；旧题芯片组手册讹误与正文不合。 |
| V18.5.14.10 | 启动警告措辞的逐字转述在案 | BSD 系统调用语义影响 Linux 的 getrandom() 警告设计 | 正文实为 2019 年 Ahmed Darwish 与 Andy Lutomirski 在 getrandom() 补丁串中对照 FreeBSD 行为、仅加 GRND_INSECURE 与 GRND_SECURE_BLOCKING；旧题 devik 的 APIC 警告与正文不合。 |
| V18.5.15.7 | 向稳定树回移的三种官方路径 | stable 参与的自愿原则与 Cc 标注规范 | 正文实为 Kroah-Hartman 澄清 stable 参与完全自愿、参与者应按文档用 Cc 标注，并称资深开发者仍混淆 Fixes 与 Cc 标注；正文未载三种官方路径，旧题失据。 |
| V18.5.16.7 | 无评语跟帖补丁范式的反复出现 | 跨 OS 缓存一致性测试：BSD 作为 SHMLBA 语义验证参照 | 正文实为 Jamie Lokier 2003 年 9 月在 Virtual alias cache coherency results 串汇总 NetBSD、OpenBSD、FreeBSD 跨 OS 缓存一致性数据，作 SHMLBA 语义验证参照；旧题无评语跟帖范式与正文不合。 |
| V18.5.18.2 | 工具链改进路线的分歧方案 | io_uring 提案：BPF 控制 I/O 与提交队列轮询 | 正文实为 Pavel Begunkov 2021-06-25 的 ksummit 提案：io_uring 以减少上下文切换为动机，将部分提交与控制 I/O 交 BPF，作为提交队列轮询的替代；旧题“分歧方案”空泛。 |
| V18.5.18.7 | 专有工具断供催生的自研版本控制 | 跨内核 UFS 回归与 BSD 技术的反向采纳 | 正文实为 Richard Narron 2017 年复现 Linux 4.12 写 OpenBSD 6.1 UFS 磁盘的 fsck 回归，及 systemd 采纳 strlcpy 与 BSD syslog 协议；旧题专有工具断供与正文完全不合。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |
| V18.5.12.7 | 宣告体例的评语结构 | 正文以 Andrew Morton 2005-07-27 在 linux-kernel-announce 的 -mm 宣告为例：开头评语加补丁清单构成固定体例，评语本身即发布流程一手史料；旧题准确通顺，予以保留。 |
| V18.5.12.8 | 已知问题的预警栏目 | 正文以 Andrew Morton 2005-12-15 的 2.6.15-rc5-mm3 宣告为例：已知问题栏列出 rc5-mm1 与 rc5-mm2 疑似未修的严重 bug，并要求报告者补全 Cc；旧题与正文吻合，保留。 |
| V18.5.15.2 | 稳定树自动挑选的定义争议 | 正文为 Guenter Roeck 2018-09-07 在 ksummit-discuss 回应 Sasha Levin：测试仍可跑但不发结果邮件，改以结果作为是否纳入 stable 的判据并知会提交者；旧题准确，保留。 |
| V18.5.15.8 | 稳定分支宣告的修复摘要体例 | 正文以 Chris Wright 2006-02-07 的 2.6.15.3 宣告为例：仅含 CVE-2006-0454 一项安全修复，仍附 diffstat 与短摘要，并预告回帖附补丁；旧题与正文吻合，保留。 |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：9—19，均值 15.6
- 8—12 字 4/35（11.4%）；≥15 字 26/35（74.3%）；冒号副题 6/35；含“的” 30/35（85.7%）
