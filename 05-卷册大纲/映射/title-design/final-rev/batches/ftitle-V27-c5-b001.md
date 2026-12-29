# 008-21 拟题批记 ftitle-V27-c5-b001（V27 第 5 章）

**批次**：`ftitle-V27-c5-b001`｜**卷**：V27｜**章**：第 5 章｜**题数**：60（保留 0／替换 60）
**来源**：`script/_tmp_title_stage/V27-c5.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V27.5.2.1 | 目标差异的平台性能治理三类 | 目标差异的平台性能治理三类：可靠性修复与性能修复之别 | 正文为 Demetriou 称 NetBSD 目标与 386BSD 主要开发者不同及 Theo 称 OpenBSD 先做可靠性修复而非影响性能的修复，旧题未点出两类修复之别。 |
| V27.5.2.2 | 命名发行与对外表述的身份机制 | 命名发行与对外表述的身份机制：新基础二进制发行版与 2.0 发行 | 正文为 J Fieber 称新基础二进制发行版将名为 FreeBSD 及 Todd C. Miller 称随 OpenBSD 2.0 正式发行外界兴趣与用户群增长，旧题未点出两步实例。 |
| V27.5.2.4 | 四系比较中的身份与目标不同步 | 四系比较中的身份与目标不同步：Net/2 向 Intel 386 的两个移植 | 正文为 L1 讲者口述 Net/2 向 Intel 386 两个移植（FreeBSD 与 BSD/386）、三位补丁协调人计划与 AT&T 诉讼，旧题未点出 Net/2 两个移植。 |
| V27.5.3.1 | 项目竞争的三条战线形态 | 项目竞争的三条战线形态：FreeBSD 并非仅属美国与合入用户态代码 | 正文为 Dyson 反问 Linus 在美国工作是否即意味着成果属美国、Fieber 称方向分歧分出 NetBSD 与 Theo 称合入 FreeBSD 用户态改动，旧题未点出三条战线实例。 |
| V27.5.3.2 | 知识传播的三种渠道类型 | 知识传播的三种渠道类型：comp.unix.bsd FAQ 与跨项目合入 | 正文为 Dave Burgess 维护的 comp.unix.bsd FAQ 列出四系及 Theo 称合入 FreeBSD 用户态改动，旧题未点出 FAQ 与跨项目合入。 |
| V27.5.3.3 | 竞争对传播的促进与重复建设 | 竞争对传播的促进与重复建设：三支独立内核与资源耗费之疑 | 正文为 Usenet 帖质疑 BSD 三支独立内核是否浪费资源及 Guy Helmer 称 BSDI 工作反而刺激他人，旧题未点出三支独立内核。 |
| V27.5.3.4 | 竞争代价的碎片化与兼容负担 | 竞争代价的碎片化与兼容负担：四套 libc 许可限制 | 正文为 Rex Ballard 称同一份代码在四系编译因 libc 库许可不同可能有 4 套不同限制及 Hubbard 称四系使用同一份代码，旧题未点出四套 libc 许可限制。 |
| V27.5.3.5 | 竞争叙述不渲染对立的分寸 | 竞争叙述不渲染对立的分寸：Yet Another BSD 争论与四系互相攻击 | 正文为 Allen Briggs 称 Yet Another BSD 争论大概无用及 Todd Graham Lewis 不解外界成见从何而来，旧题未点出争论与互相攻击。 |
| V27.5.4.1 | 代码共享的许可与接口条件 | 代码共享的许可与接口条件：接口是否超出 SCSI 设备 | 正文为 David Edelsohn 担心新接口是否真能超出 SCSI 设备及 Dyson 回应 Metzger 对可移植性的辩护，旧题未点出 SCSI 设备之问。 |
| V27.5.4.2 | 回流两路路径与有限规模 | 回流两路路径与有限规模：387 浮点仿真器移植与 UFS2 回移 | 正文为 White 移植 387 浮点仿真器到 386BSD、Torvalds 说明 fsqrt 指令及 Hsu 建议 UFS2 容量扩展回移，旧题未点出 387 仿真器与 UFS2 回移。 |
| V27.5.4.3 | 混合代码时集中出现的许可问题 | 混合代码时集中出现的许可问题：USL 同时起诉 BSDI 与 UCB | 正文为 Rahul Dhesi 称 USL 因 Net/2 发行同时起诉 BSDI 与 UCB 及三系同出于 Net/2 的 BSD 代码基，旧题未点出同时起诉。 |
| V27.5.4.4 | 共享背后的政治合法性论据 | 共享背后的政治合法性论据：Cygnus 反例与回馈上游之善 | 正文为 Sean Eric Fagan 以 Cygnus 为反例反驳 BSDI 说法及认为靠支持免费软件同样能盈利，旧题未点出 Cygnus 反例与回馈上游。 |
| V27.5.4.5 | 共享的长期效果与公共代码池 | 共享的长期效果与公共代码池：用户态改动合入与 Net/2 同源 | 正文为 Theo 称合入 FreeBSD 用户态改动及 Rahul Dhesi 称三系同出于 Net/2 的 BSD 代码基，旧题未点出合入与同源。 |
| V27.5.5.1 | 四系关系演变的阶段序列划分 | 四系关系演变的阶段序列划分：J Wunsch 的衍生叙述与个人争执 | 正文为 J Wunsch 系统叙述 386BSD 被分成两组衍生 NetBSD 与 FreeBSD、OpenBSD 因个人争执自 NetBSD 分出及 Fieber 与 Theo 两帖，旧题未点出 J Wunsch 衍生叙述。 |
| V27.5.5.2 | 合作与对立交替的非单向演进 | 合作与对立交替的非单向演进：RS/6000 之问与 OpenBSD 补丁回流 NetBSD | 正文为 Dyson 答 RS/6000 移植之问及 Hudson 指出虚存换页泄漏修复出自 OpenBSD 开发者 Hallqvist，旧题未点出两例。 |
| V27.5.5.3 | 人员往来的关系缓和中介 | 人员往来的关系缓和中介：部分贡献者同时为 BSDI 工作 | 正文为 Dyson 称 FreeBSD 核心参与者不会劝人离开 BSD/OS 及极化之前两项目之间确有大量交叉授粉，旧题未点出同时为 BSDI 工作。 |
| V27.5.5.4 | 外部竞争与技术趋同的驱动 | 外部竞争与技术趋同的驱动：Linux 庞然大物与 PF 并入三系 | 正文为 Hubbard 称即便统一仍要面对 Linux 庞然大物及 Hansteen 称 OpenBSD 的 PF 已并入 FreeBSD、NetBSD 与 DragonFlyBSD 基础系统，旧题未点出两例。 |
| V27.5.5.5 | 邮件与会议记录的史料不均 | 邮件与会议记录的史料不均：USENIX 的 386BSD BOF 记录 | 正文为 Demetriou 公告 386BSD 将在 USENIX 举行 BOF 及询问是否有人发言，旧题未点出 USENIX BOF 公告。 |
| V27.5.6.1 | 生态位许可与市场的三维度设定 | 生态位许可与市场的三维度设定：FPU 控制字初值与 SPARC 对比漏列 | 正文为 Kevin Buhr 解释 Linux 与 BSD 浮点差异源于 FPU 控制字初值、Iain Hibbert 质疑 SPARC 对比未列 NetBSD 及 Pechter 引 Hubbard 社论，旧题未点出 FPU 初值与 SPARC 漏列。 |
| V27.5.6.2 | 生态位差异的九十年代定型 | 生态位差异的九十年代定型：nullfs 已知缺陷与 in_addr 类型改动 | 正文为 Hakanson 遍历亲友运行之例请选型、Seebach 称 in_addr 类型改动使移植到 Alpha 几乎不可能及 Gierth 引手册证 nullfs 已知有缺陷，旧题未点出 nullfs 与 in_addr。 |
| V27.5.6.3 | 许可策略对商业采用的决定 | 许可策略对商业采用的决定：Wunsch 答选 BSD 而非 Linux 与技术差异不大 | 正文为 J Wunsch 答为何选 BSD 而非 Linux 称技术差异其实不大及 Viro 给出 VFS 重构方案与 Simon 称用户态 PPP，旧题未点出 Wunsch 之答。 |
| V27.5.6.4 | 市场路径分野与正面竞争稀少 | 市场路径分野与正面竞争稀少：Digital UNIX 与 FreeBSD 同出 4.3-Reno | 正文为 da Silva 称 Digital UNIX 与 FreeBSD 同出 4.3-Reno 反倒相当接近及 Schnoebelen 述 64 位清洁与 Brian 抱怨求助死寂，旧题未点出同出 4.3-Reno。 |
| V27.5.6.5 | 比较结论限于差异描述的界限 | 比较结论限于差异描述的界限：自旋锁测试与四棵独立源码树 | 正文为 Arun Sharma 自测 FreeBSD 自旋锁略快于 Linux 内联实现及 Rex Ballard 称 BSD 至少有四棵互相独立源码树，旧题未点出自旋锁测试与四棵源码树。 |
| V27.5.7.2 | 当事人叙述自我辩护的偏向 | 当事人叙述自我辩护的偏向：core 未联系与 Chacon 的回驳 | 正文为 Theo 称 core 并未就眼前这桩事联系过他及 Chacon 称 Theo 自被移出 core 后从未提供技术讨论，旧题未点出双方叙述内容。 |
| V27.5.7.3 | 邮件列表留存不全的史料局限 | 邮件列表留存不全的史料局限：Theo 被删除与 FAQ 标题列四系 | 正文为 Theo 称被从邮件列表删除及 Dave Burgess 维护的 comp.unix.bsd FAQ 标题列出四系，旧题未点出删除与 FAQ 两例。 |
| V27.5.7.5 | 史料边界对结论强度的约束 | 史料边界对结论强度的约束：删除邮件列表与从未提供技术讨论 | 正文为 Theo 称被从邮件列表删除及 Chacon 称 Theo 从未提供技术讨论，旧题未点出两方叙述。 |
| V27.5.8.1 | 四系共享的同一许可底本 | 四系共享的同一许可底本：同出于 Net/2 代码基与 USL 起诉 | 正文为 Rahul Dhesi 称 BSD/386 与 NetBSD、386BSD 并非同一系统但同出于 Net/2 代码基及 USL 因 Net/2 发行同时起诉 BSDI 与 UCB，旧题未点出 Net/2 代码基与起诉。 |
| V27.5.8.2 | 用户空间共享面大于内核的范围 | 用户空间共享大于内核：FreeBSD 用户态大量进入 OpenBSD 树 | 正文为 Jason T. Nelson 述大量 FreeBSD 用户态进入 OpenBSD 及 Peter Seebach 释三家分家原因，旧题未点出用户态进入 OpenBSD。 |
| V27.5.8.3 | 文化继承的术语习惯与体例 | 文化继承的术语习惯与体例：comp.unix.bsd FAQ 与 FreeBSD 2.0 FAQ | 正文为 Dave Burgess 维护的 comp.unix.bsd FAQ 标题列出四系及 Hubbard 维护的 FreeBSD 2.0 FAQ 标题列出版本，旧题未点出两份 FAQ。 |
| V27.5.8.4 | 共同遗产在分叉中的实际分割 | 共同遗产在分叉中的实际分割：合入用户态改动与方向分歧分出 NetBSD | 正文为 Theo 称合入 FreeBSD 用户态改动及 Fieber 称方向意见不一分出 NetBSD，旧题未点出合入与分出两例。 |
| V27.5.8.5 | 共享等同源同质的叙述误区 | 共享等同源同质的叙述误区：并非同一系统而同出 Net/2 代码基 | 正文为 Rahul Dhesi 称三系并非同一系统尽管同出于 Net/2 代码基及 Theo 称合入 FreeBSD 用户态改动，旧题未点出并非同一系统。 |
| V27.5.9.1 | 人员流动的环形与有限规模 | 人员流动的环形与有限规模：PF 已被移植到 FreeBSD 与 NetBSD 两处 | 正文为 jiho 称用 FreeBSD 约两年最近转到 NetBSD 及 Darren Reed 称 PF 已被至少一个人移植到 FreeBSD 与 NetBSD 两处，旧题未点出 PF 移植两处。 |
| V27.5.9.2 | 代码论文与口传的三载体流动 | 代码论文与口传的三载体流动：合入用户态改动与 FAQ 标题列四系 | 正文为 Theo 称合入 FreeBSD 用户态改动及 Dave Burgess 维护的 comp.unix.bsd FAQ 标题列出四系，旧题未点出合入与 FAQ 两例。 |
| V27.5.9.3 | 人员流动的技术与争论双重效应 | 人员流动的技术与争论双重效应：交叉授粉高于 Linux 各发行版 | 正文为 Jordan Hubbard 称三个 BSD 项目组互相阅读 PR 数据库且交叉授粉程度高于 Linux 各发行版及 Todd Graham Lewis 称外界成见不公平，旧题未点出交叉授粉。 |
| V27.5.9.4 | 知识传播数年滞后的影响 | 知识传播数年滞后的影响：一两个点版本后跟进与安全几年后才加上 | 正文为 Jason Denton 称前沿功能先在 FreeBSD 出现而 NetBSD 通常在一两个点版本后跟进及 Chris Baird 称 OpenBSD 安全方面是几年后才加上的，旧题未点出跟进与安全滞后。 |
| V27.5.9.5 | 提交致谢与访谈的成分证据链 | 提交致谢与访谈的成分证据链：几乎不提 Bill 贡献与 source-changes 存档 | 正文为 John L. Sokol 称各 BSD 项目几乎不提 Bill 的贡献及 Thor Lancelot Simon 称 NetBSD 源码树 CVS 提交信息发往 source-changes 列表，旧题未点出两例。 |
| V27.5.10.1 | 家族称谓的九十年代后期固定 | 家族称谓的九十年代后期固定：合并惨败与新闻组层级之问 | 正文为 J Wunsch 自述 NetBSD 与 FreeBSD 合并惨败及 Dave Burgess FAQ 标题列四系与 Todd Miller 称新闻组层级不满足需要，旧题未点出合并惨败与新闻组层级。 |
| V27.5.10.2 | 家族共同要素的许可与血缘 | 家族共同要素的许可与血缘：秘密太多四字作答与同出 Net/2 | 正文为 David Todd 讥合并话题不宜公开讨论而 Theo 以秘密太多作答及 Rahul Dhesi 称三系同出于 Net/2 代码基，旧题未点出秘密太多作答。 |
| V27.5.10.3 | 对外表述趋同与内部弱化 | 对外表述趋同与内部弱化：并入 FreeBSD 多数用户态改动与 locale 暂缓 | 正文为 Theo 自述在 OpenBSD 安全扫描时已并入 FreeBSD 多数用户态改动及持续并入 NetBSD 良好改动唯 locale 与 libc 线程暂缓，旧题未点出 locale 暂缓。 |
| V27.5.10.4 | 同源不同路的差异处理方式 | 同源不同路的差异处理方式：FreeBSD 源自 4.4BSD Lite 的 x86 优化 | 正文为 Chuck Rose 请求对比 BSDI 2.0.1 与 386BSD、FreeBSD 的差异及 Craig Johnston 论三大 BSD 分野，旧题未点出 4.4BSD Lite 的 x86 优化。 |
| V27.5.10.5 | 家族身份形成的十余年跨度 | 家族身份形成的十余年跨度：先行者 Jolitz 与 2001 年的新手之答 | 正文为 Ch. Buckley 称 Jolitz 是先行者及 Mike Bristow 2001 年答新手问称 BSD 是 CSRG 一群人工作形成的一族，旧题未点出先行者 Jolitz。 |
| V27.5.11.1 | 自建发布治理与分流的判准 | 自建发布治理与分流的判准：NetBSD 0.9 与 FreeBSD 2.0 ALPHA 的发布 | 正文为 Demetriou 公告 NetBSD 0.9 可公开取得及 Hubbard 公告 FreeBSD 2.0 ALPHA，旧题未点出两份公告。 |
| V27.5.11.2 | 四系适用判准的无例外情形 | 四系适用判准的无例外情形：OpenBSD 2.6 第 6 次 CDROM 发布与四系兼容 | 正文为 Theo 公告 OpenBSD 2.6 正式发布为 CDROM 第 6 次及 Dyson 称四系各有优点且彼此相对兼容，旧题未点出第 6 次发布与四系兼容。 |
| V27.5.13.1 | 分裂三形态的人事程序与路线 | 分裂的人事、程序与路线三类：BSD 联盟倡议与 Vixie 的可行性论 | 正文为 BSD Consortium 倡议组建 BSD 联盟统一收集 4.4-Lite 修复及 Vixie 论可行性（厂商资助动机缺失与自尊障碍），旧题未点出联盟倡议与可行性论。 |
| V27.5.13.2 | 判准依据的决策权与代码控制权 | 判准依据的决策权与代码控制权：CVS 更新受控与代码审查文化 | 正文为 David Burgess 称 CVS 更新在 NetBSD 受控而在 OpenBSD 较少受控及 Malome Khomo 称 OpenBSD 被迫实行代码审查，旧题未点出受控之别与代码审查文化。 |
| V27.5.13.3 | 组织分裂与代码分叉的概念区分 | 组织分裂与代码分叉的概念区分：自 386BSD 分化而成独立发行版 | 正文为 Allen Briggs 答问称 OpenBSD 是自 NetBSD 分出的一支及 Jordan Hubbard 称 FreeBSD 与 NetBSD 各已成独立发行版，旧题未点出自 386BSD 分化。 |
| V27.5.13.4 | 案例适用中两义常并存之难 | 案例适用中两义常并存之难：被 NetBSD 团队告知 fork off 与回传修补 | 正文为 Jason Denton 称 OpenBSD 被 NetBSD 团队告知 fork off 且回传大量修补及 David Burgess 称分裂核心是伤人情绪与代码归属主张，旧题未点出 fork off 与回传修补。 |
| V27.5.14.2 | 许可开放与治理封闭的条件 | 许可开放与治理封闭的条件：4.4BSD-Lite 可自由再分发但不是完整系统 | 正文为 Jason R. Thorpe 称 4.3 与 4.4 均需许可、4.4BSD-Lite 可自由再分发但不是完整系统及 Dyson 称完整访问 NetBSD 树需要法律安排，旧题未点出 Lite 不是完整系统。 |
| V27.5.14.3 | 治理结构对分歧消化的决定 | 治理结构对分歧消化的决定：被删除邮件列表与 core 未联系 | 正文为 Theo 称 NetBSD 团体已把他从邮件列表删除及称 core 并未就眼前这桩事联系过他，旧题未点出删除与未联系两例。 |
| V27.5.15.1 | 锁调度与文件系统的实质冲突 | 锁调度与文件系统的实质冲突：三种 SMP 实现与 soft updates 窗口 | 正文为 Hubert Feyrer 称各 BSD 之间没有统一的 SMP 实现（FreeBSD 大锁、NetBSD 实验代码、OpenBSD 没有 SMP）及 Theo 称 soft updates 数据丢失窗口更大，旧题未点出三种 SMP 实现。 |
| V27.5.15.2 | 硬件与人力资源的获取落差 | 硬件与人力资源的获取落差：需要硬件捐赠与雇主许可之难 | 正文为 Matt Garman 称 OpenBSD 缺乏开发多处理器的资源、需要硬件捐赠及 Gustaf Erikson 称未获雇主许可不能捐赠硬件，旧题未点出硬件捐赠与雇主许可之难。 |
| V27.5.16.1 | 官方史与当事人自述的两说依据 | 官方史与当事人自述的两说依据：以安全为重的系统与邮件列表删除 | 正文为 Todd C. Miller 称 OpenBSD 是以安全为重的 UN*X 类系统及 Theo 称 NetBSD 团体已把他从邮件列表删除，旧题未点出两说内容。 |
| V27.5.16.2 | 独立建项目动议先后的焦点 | 独立建项目动议先后的焦点：NetBSD 或 FreeBSD 谁在先与 Jolitz 原始努力 | 正文为 Dyson 称难以说 NetBSD 或 FreeBSD 谁在先及 Burgess 称没有 Jolitz 原始努力就没有这些项目，旧题未点出谁在先与 Jolitz 原始努力。 |
| V27.5.16.3 | 证据矛盾时的暂不裁断理由 | 证据矛盾时的暂不裁断理由：被删除与 core 未联系两帖 | 正文为 Theo 称 NetBSD 团体已把他从邮件列表删除及称 core 并未就眼前这桩事联系过他，旧题未点出两帖。 |
| V27.5.16.4 | 高敏史料的并陈与标注规则 | 高敏史料的并陈与标注规则：被删除与从未提供技术讨论并陈 | 正文为 Theo 称被从邮件列表删除及 Chacon 称 Theo 自被移出 core 后从未提供技术讨论，旧题未点出双方并陈内容。 |
| V27.5.16.5 | 档案开放与新口述的研究空间 | 档案开放与新口述的研究空间：cvs 日志之盼与 AT&T 的 C&D 函 | 正文为 Theo 1997 年称期待看到 NetBSD 源码树的 cvs 日志及 Burgess 1999 年称收到 AT&T 的 C&D 函后空军特别调查处上门问话，旧题未点出 cvs 日志之盼与 C&D 函。 |
| V27.5.17.1 | 技术争议与路线分立的区分 | 技术争议与路线分立的区分：方向分歧分出 NetBSD 与从未提供技术讨论 | 正文为 J Fieber 称方向意见不一一支分出称 NetBSD 及 Chacon 称 Theo 自被移出 core 后从未提供技术讨论，旧题未点出方向分歧与回驳。 |
| V27.5.17.2 | 误分类的话语权与便利机制 | 误分类的话语权与便利机制：FreeBSD 与 BSDI 是否同一系统之问 | 正文为 Wallace Sheldon 问 FreeBSD 与 BSDI 是否为同一系统、Illenseer 批评 OpenBSD 策略及 Theo 称 core 未联系，旧题未点出是否同一系统之问。 |
| V27.5.17.3 | 技术词汇转移组织责任的常见手法 | 技术词汇转移组织责任的常见手法：被框定为技术问题的商业问题 | 正文为 Ted Mittelstaedt 称这不是技术问题尽管被框定为技术问题而是经典的商业问题及 Jeremy Allison 称那是商业决定，旧题未点出被框定与商业问题。 |
| V27.5.17.4 | 判别标准的决策记录与代码两证 | 判别标准的决策记录与代码两证：source-changes 存档与保密借口 | 正文为 Thor Lancelot Simon 称 CVS 提交信息发往 source-changes 列表及 John S. Dyson 称所谓需要保密只是限制代码树的借口，旧题未点出存档与保密借口。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：17—29，均值 23.8
- 8—12 字 0/60（0.0%）；≥15 字 60/60（100.0%）；冒号副题 60/60；含“的” 55/60（91.7%）
