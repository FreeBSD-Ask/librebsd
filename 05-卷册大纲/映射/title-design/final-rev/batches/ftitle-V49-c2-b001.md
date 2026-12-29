# 008-21 拟题批记 ftitle-V49-c2-b001（V49 第 2 章）

**批次**：`ftitle-V49-c2-b001`｜**卷**：V49｜**章**：第 2 章｜**题数**：8（保留 2／替换 6）
**来源**：`script/_tmp_title_stage/V49-c2.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V49.2.1.2 | 多处理器启动路径的继承缺陷 | 分叉初期 FreeBSD 4.x 遗留缺陷的集中暴露 | 正文四则自述为 ATA 驱动不可见、ospfd 段错误、TCP NewReno 拥塞窗口缺陷、Core Duo 笔记本 SMP 启动 panic，均系 4.x 遗留缺陷带入分叉；旧题只覆盖启动路径一隅，应改为遗留缺陷集中暴露。 |
| V49.2.2.2 | per-CPU 数据结构的引入节奏 | callout timer 初始化次序与 SMP 子系统的冲突 | 正文 Dillon 定位 6/15 panic 根因为 callout timer 以 SI_SUB_CPU 与 SI_ORDER_FIRST 初始化、与 SMP 子系统初始化次序冲突，conf 改动经 linker 重排暴露；旧题所称 per-CPU 数据结构引入节奏正文未及，应改题。 |
| V49.2.3.2 | 线程迁移与消息重定向 | pf(4) 对 ftp-proxy 入站连接的重定向失效 | 正文 Adamopoulos 2005-05-09 证实 1.3-Preview 上 pf 不把 ftp-proxy 的包重定向，报错 cannot connect to 127.0.0.1:8021 端口占用；旧题所称线程迁移与消息重定向正文无据，应改题为 pf 重定向失效。 |
| V49.2.4.2 | token 化改造的推进顺序 | dhclient 触发 tulip panic 暴露的 IFP 序列化器缺装 | 正文 Dillon 2006-02-06 定位 tulip 跑 dhclient 致 panic，因 bus_setup_intr 未装 IFP 的 serializer 而装私有 serializer；旧题所称 token 化改造推进顺序无直接证据，应聚焦序列化器安装缺陷。 |
| V49.2.5.1 | 调度器在多核下的负载均衡 | 多核下交互性能与 SMP 竞争的治理 | 正文 Hornung 2014-02-18 承认重 I/O 下交互性能劣化、须把 BFQ 或 dsched 政策做到位，Dillon 2013-10-17 汇报含名字缓存共享锁的 SMP 竞争缓解；旧题负载均衡仅沾核间迁移，宜改题。 |
| V49.2.6.2 | 内存局部性策略的实现限度 | umount MFS 崩溃根因：mount_mfs 用户态进程触碰已释放挂载结构 | 正文 Srinivas 2012-02-16 剖析 umount MFS 崩溃：mount_mfs 用户态进程驻留 mfs_start 经 copyin 服务 I/O，sys_unmount 已释放挂载结构致 MPUNLOCK 与记账访问已释放内存；NUMA 内存局部性正文无据，旧题错置。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |
| V49.2.1.1 | 4.x 时代 SMP 的粗粒度锁遗留 | 正文 Dillon 2003-09-13 解释 top 无中断占比是因中断仍持 Giant 大锁、时钟中断无法打断中断，与旧题所述 4.x 时代 SMP 粗粒度锁遗留相合，术语名词短语通顺过门禁。 |
| V49.2.1.3 | 内核抢占与临界区的旧约束 | 正文 Dillon 定位 HEAD 冻结为临界区进入未释放、缺 crit_exit 及 pf_purge_expired_states 的 RB_断言 panic，并记 spl 全转临界区后 soreceive panic，印证内核抢占与临界区旧约束，旧题准确过门禁。 |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：11—21，均值 14.5
- 8—12 字 2/8（25.0%）；≥15 字 4/8（50.0%）；冒号副题 1/8；含“的” 7/8（87.5%）
