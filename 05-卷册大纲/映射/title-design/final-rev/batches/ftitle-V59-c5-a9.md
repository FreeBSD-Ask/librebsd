# 008-21 拟题批记 ftitle-V59-c5-a9（V59 第 5 章）

**批次**：`ftitle-V59-c5-a9`｜**卷**：V59｜**章**：第 5 章｜**题数**：12（保留 5／替换 7）
**来源**：`script/_tmp_title_stage/V59-c5-a9.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V59.5.4.1 | 弱 Copyleft 的强弱分界 | 模块许可标注的限度：copyleft-next 头文件试验与 GPLv2 组合 | Luis Rodriguez 在 linux-arch 提议头文件用 copyleft-next，Cox 称 MODULE_LICENSE 只标模块自身许可。 |
| V59.5.5.5 | 文件级策略与 BSD 的并用 | 设备树绑定与中断号头文件的双许可 SPDX 标注 | microsoft,vmbus.yaml 与 AC200 头文件均标 GPL-2.0-only OR BSD-2-Clause，旧题未点名对象。 |
| V59.5.6.4 | 与 GPL 的不兼容争议 | CDDL 与 GPL 的不兼容：构建层的目录隔离与模块化 | 正文并置 FreeBSD 对 ZFS/DTrace 的 CDDL 隔离、open-vm-tools 入 base 争议与 batman 模块之问。 |
| V59.5.7.1 | APSL 的版本与生效日 | 内核非 GPL 导出层包装程序的 BSD 许可披露 | 正文仅 McKenney 在 invalidate_mmap_range 非 GPL 导出争论中披露 wrapper 实为 BSD 许可，旧题不符。 |
| V59.5.7.3 | Darwin 源码的许可分布 | infiniband 栈从 GPL 改双许可的版权人范围 | 正文为 2015 年 Lameter 追问 infiniband 栈由 GPL 改二选一时版权人如何认定，未涉 Darwin 源码，旧题题文不符。 |
| V59.5.8.3 | 兼容性判断的文本依据 | GPL 驱动跨系统移植与 Wine 兼容性的许可问讯 | 正文为 2003 年 omestre 问 GPL 的 sis7018 驱动移植 Solaris、2007 年 Stacey 论 Wine 用 LGPL。 |
| V59.5.8.4 | 不兼容的法律处置 | gettext 改 GPLv3 的诉讼风险辨析 | 正文为 2008 年 Weisgerber 驳 gettext 改 GPLv3 招致诉讼之说，指明变更仅限消息目录工具、libintl 仍 LGPL，旧题不符。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |
| V59.5.1.3 | 声明保留的唯一义务 | 正文为 Berezin 答 Bullock 论 bc 非交互模式不打印版权声明，仅涉复现版权与许可声明义务，旧题题文一致。 |
| V59.5.4.2 | 链接行为的法律定性 | 并置 Lambert 论 GPL 第 6 条、Christiansen 的 readline 替代实现与 Mikesell 的 gdbm 之例，定性由条款决定。 |
| V59.5.4.4 | 弱 Copyleft 的采纳场景 | 正文以 Tsirkin 论 pci_ids.h 与 libpci、2021 年内核构建解耦 GPL 版 stdarg.h 为例，旧题与正文一致。 |
| V59.5.5.3 | 源码形式的强制分发 | 正文为 2005 年 Henderson 论 ext2 与 reiserfs 驱动仅以目标码再分发而不供源码，属强制分发典型违规，旧题准确。 |
| V59.5.9.2 | 组合发行的许可清单 | 正文以 iproute2 的 SPDX 清理系列为例，Hemminger 声明不改授权安排而替换 codel 与 fq 样板文本，旧题准确。 |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：7—19，均值 13.2
- 8—12 字 5/12（41.7%）；≥15 字 5/12（41.7%）；冒号副题 2/12；含“的” 12/12（100.0%）
