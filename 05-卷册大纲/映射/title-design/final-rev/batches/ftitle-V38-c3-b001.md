# 008-21 拟题批记 ftitle-V38-c3-b001（V38 第 3 章）

**批次**：`ftitle-V38-c3-b001`｜**卷**：V38｜**章**：第 3 章｜**题数**：12（保留 1／替换 11）
**来源**：`script/_tmp_title_stage/V38-c3.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V38.3.1.1 | 内存子系统的早期贡献 | Dillon 自述的 3.x 到 4.x VM 修复与缓冲缓存 | 正文据 2003 年 10 月 3 日 Slashdot IRC 访谈，Dillon 自述为 3.x 到 4.x 的 VM 修复主推者、缓冲缓存同列，并承认工作引来摩擦；1997 年权限起点未证。 |
| V38.3.1.2 | 并发路线的判断分歧 | Dillon 对 5.x 抢占与互斥锁路线的批评 | 正文据同一访谈：Dillon 批 5.x 内核线程抢占、CPU 间抢先迁移与互斥锁 API 复杂，并称 4.x 临寿终；DragonFly 以无互斥锁调度器相对。 |
| V38.3.1.4 | 新项目的技术起点 | DragonFly 公告的无锁 LWKT 起点与 4.x 基线选择 | 正文据 2003 年 7 月 DragonFly 公告：接 4.x 树、无互斥锁 LWKT 与中断线程起点，称 5.x too heavily mutexed；附 1997 年 kern/5274 补丁。 |
| V38.3.4.1 | 安全扩展的项目起点 | TrustedBSD MAC Framework 的模块化访问控制扩展 | 正文据 Watson 等 2003 年 DISCEX 论文：MAC 框架为模块化访问控制扩展，作者四人属 Network Associates 实验室，附 Biba 策略；论文未写 1999 年。 |
| V38.3.4.2 | 审计框架的移植范围 | Capsicum 的 capability 扩展路线与 Chromium 验证 | 正文实为 Capsicum 论文：扩展而非取代 UNIX API，计划纳入 FreeBSD 9，以 FreeBSD 工具与 Chromium 验证；旧题审计框架与正文不合，作者剑桥与 Google UK。 |
| V38.3.4.6 | 安全路线的制度支撑 | Capsicum 与 bhyve 安全审计：基金会委托 Synacktiv 的六十人日 | 正文据 2024 年 11 月基金会报告：基金会委托 Synacktiv 审计 Capsicum 40 人日与 bhyve 20 人日，Alpha-Omega 赞助；会议网络未在该报告。 |
| V38.3.5.1 | 分配器的规模瓶颈 | 多处理器普及后 FreeBSD malloc(3) 的扩展性瓶颈 | 正文引 Evans 2006 年论文摘要，记 FreeBSD 自第 5 版推进 SMP 后 malloc(3) 成多处理器应用的扩展性瓶颈；旧题未点明扩展性。 |
| V38.3.5.2 | 新实现的基准比较 | jemalloc 与 phkmalloc 的基准对照：扩展性与选择偏差 | 正文据 Evans 2006 年论文基准章节，记 jemalloc 与 phkmalloc 的多线程对照及作者自陈的选择偏差；旧题“基准比较”过泛。 |
| V38.3.5.3 | 与旧实现的替换关系 | jemalloc 接替 phkmalloc 的工程断点与许可归属 | 据 Evans 2006 年论文引言与 Availability，phkmalloc 服务十年、jemalloc 入 libc 采 BSD 式许可；旧题缺主语。 |
| V38.3.5.4 | 多核时代的工程条件 | phkmalloc 设计年代的多处理器条件与替换动因 | 据 Evans 2006 年论文引言，记 phkmalloc 设计时多处理器罕见、多线程支持零星，SMP 推进后成瓶颈；旧题“多核时代”与原文“多处理器”不合。 |
| V38.3.5.6 | 分配器工程的后续 | jemalloc 的跨项目扩散：Facebook 服务器上的堆剖析改造 | 正文据 Evans 2009 年 Meta 工程博客，记其在 Facebook 为 jemalloc 加堆剖析并优化；旧题“分配器工程的后续”过泛且未点明场景。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |
| V38.3.5.5 | 论文与代码的双重载体 | 据 Evans 2006 年论文 Availability 与致谢，源码入 FreeBSD libc、论文在 BSDCan 2006 发表；旧题准确概括双载体。 |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：10—18，均值 14.7
- 8—12 字 2/12（16.7%）；≥15 字 7/12（58.3%）；冒号副题 3/12；含“的” 12/12（100.0%）
