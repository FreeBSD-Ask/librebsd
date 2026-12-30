# 008-21 拟题批记 ftitle-V44-c2-b001（V44 第 2 章）

**批次**：`ftitle-V44-c2-b001`｜**卷**：V44｜**章**：第 2 章｜**题数**：45（保留 19／替换 26）
**来源**：`script/_tmp_title_stage/V44-c2.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V44.2.1.1 | 2.x 序列的起讫 | 2.0 的起点：第四次发行与七个二进制集 | 正文据公告 fourth release 与 2.0 tars 目录七个二进制集，只确认起点为 2.0，自认 2.9 讫点无材料覆盖；旧题“起讫”越出材料，降为起点。 |
| V44.2.1.2 | 半年节奏的实测偏差 | 名义的半年节奏：2.0 公告的 1996 年 10 月 18 日 | 正文以公告 six months apart 对照 2.0 公告 1996 年 10 月 18 日的单一实测点，自认不能计算偏差；旧题“实测偏差”越出材料，改作名义与日期的对照。 |
| V44.2.1.3 | 随版本分发的组件清单 | 2.0 的组件清单：七个 tar.gz 集合与安装注记 | 正文据 2.0 的 tars 七个集合与 INSTALL.i386 的 Net/2、4.4BSD-Lite 出身及加密组件说明，自认只覆盖 2.0；旧题“随版本分发”泛化，改为 2.0 组件清单。 |
| V44.2.1.4 | 光盘载体的加密巧计 | 2.6 光盘：无 RSA 库与安装时联网替换 | 正文据 OpenSSH 页记 2.6 在 RSA 专利到期前发行、光盘 libssl 与 libcrypto 不带 RSA、安装时经 FTP 或 HTTP 替换，并引 2-CD 30 美元邮购；旧题“巧计”口语。 |
| V44.2.1.5 | 专利到期后的默认变更 | RSA 专利到期：光盘去 RSA 的权宜之计不再需要 | 正文据 OpenSSH 页记 hackery no longer needed 与 compile OpenSSL without patented algorithms，并明言未载到期日与版本；旧题“默认变更”无所指版本。 |
| V44.2.2.3 | 审计对象的判读取向 | 逐文件分析：找基本软件缺陷而非安全漏洞 | 正文引 security 页 not so much looking for security holes 与 basic software bugs，并以逐文件分析为方法；旧题“判读取向”行话空转，改以找基本软件缺陷入题。 |
| V44.2.3.3 | OSSH 分支的复起 | OSSH 的缘起：Björn Grönvall 重新发现并修复旧版 | 正文据 OpenSSH 页记 1999 年初 Björn Grönvall 重发现旧自由版并开始修缺陷、其分支名 OSSH 且仅支持 SSH 1.3；旧题“复起”生硬，改标缘起人物与旧版。 |
| V44.2.3.4 | 分叉决策的两月窗口 | 两月窗口：得知 OSSH、1999 年 9 月 26 日导入与 2.6 发行 | 正文仅记 2.6 发布前不足两月得知 OSSH、1999 年 9 月 26 日首次导入与两月后发行，并述清理与去非移植性；未载分叉决策本身，旧题改以两月窗口的节点与环节入题。 |
| V44.2.3.5 | 首版随发行物落地 | OpenSSH 的项目化：导入两月后随 2.6 发行与 RCS 修订 | 正文据 OpenSSH 页记 1999 年 9 月 26 日首次导入、两月后随 2.6 发行时文件已达 RCS 1.34、个别 1.66；旧题“落地”口语，改以项目化与修订号入题。 |
| V44.2.4.1 | 创建班底的国别构成 | OpenSSH 首批参与者：加拿大、德国与在美德国人 | 正文以 OpenSSH 页对五人的括号标注列加拿大、德国与 GERMANY but living in USA，并以 road trips to Canada 证跨地域；旧题“班底”口语，改以五人与标注入题。 |
| V44.2.4.5 | 手册页承担的归属 | 手册页完整的归因：Aaron Campbell 的文档与代码改进 | 正文据 OpenSSH 页记 Aaron Campbell 改 documentation flaws 与 a few other code problems，并称 manual pages 完整 mostly due to him；旧题“承担的归属”拗口。 |
| V44.2.5.4 | 审计与编译器的衔接 | 编译器默认的栈保护：propolice 与 W^X 的启用 | 正文据 3.4 变更页的 propolice 由内核扩至模块与 ld.so 的 GOT、PLT 用 W^X，并引讲稿列第一代缓解；旧题“审计与编译器的衔接”空泛。 |
| V44.2.5.5 | 变更日志的汇总地位 | 变更日志：机器无关主要改动清单与公开讨论 | 正文据 2.0 变更页的条目形态与 partial list of major machine independent changes，并引 Theo de Raadt 的发布与 Thor Lancelot Simon 的质疑；旧题“汇总地位”空泛。 |
| V44.2.6.1 | 继承工具的入树时点 | 2.1 的 bcrypt：大盐值、可配轮数与 adduser 支持 | 正文据 2.1 变更页 scalable BLOWFISH crypt algorithm、大盐与可配轮数及 adduser(8) 支持，自认无具体日期；旧题“入树时点”泛称，未落 bcrypt 与 2.1 首发要点，改拟。 |
| V44.2.6.2 | 内核事件接口的引入 | 2.9 变更页的两条 kqueue 条目：设备层与 vnode 内核事件 | 正文据 2.9 变更页记 kqueue(2) 下延设备层与 vnode 内核事件，kqueue(2) 手册页记 filter 与 kevent 标识，并自认未载引入版本；旧题“引入”与正文不合，改拟。 |
| V44.2.6.3 | 兼容层的取舍标准 | 2.9 的兼容层：模拟四个 Linux 64 位调用并修正 FreeBSD ELF | 正文据 2.9 变更页记模拟 Linux 的 truncate64、stat64、lstat64、fstat64 四调用，及 compat_freebsd 的 signal 与 ELF 修正，自认无应用数量；旧题“取舍标准”无正文依据，改拟。 |
| V44.2.7.1 | 成本争论的长期存在 | 军备竞赛与收益递减：审计投入的长期性 | 正文据 security 页 arms race 比喻、diminishing returns 自述与 1996 下半年至 1997 上半年数千个问题，自认未录批评方成本说法；旧题“成本争论”无正文依据，改拟。 |
| V44.2.7.2 | 性能抱怨的技术根据 | 同步写的代价：磁盘速度制约文件创建与删除 | 正文据论文记同步写下创建文件须等磁盘写、创建与删除按磁盘速度而非处理器内存速度进行，并引 2.9 软更新条目，自认未覆盖多核扩展；旧题“性能抱怨”无正文依据，改拟。 |
| V44.2.7.5 | 批评与回应的公开性 | NetBSD 列表存档：过滤公告与 core 请辞通知 | 正文据 current-users 1996-10-20 过滤存档与 netbsd-users 所存 1994 年 core 请辞通知，两文公开可查，自认未涉会议记录；旧题“批评与回应”泛称，改拟。 |
| V44.2.8.2 | 漏洞报告者的致谢惯例 | 集体致谢与特别致谢：2.3 公告的致谢两档 | 正文据 2.3 公告 thank all the people who sent in bug reports 等集体致谢与 specially thank Secure Networks 的点名致谢，自认仅一份公告；旧题“惯例”过强，改拟。 |
| V44.2.8.3 | 移植线的独立编队 | 首页修订 1.1 的自述：多数平台无 OpenBSD 专职开发者 | 正文据首页修订 1.1（1996-01-09）记多数平台无 specific OpenBSD developer、平台无关代码可能与 NetBSD 相同，并引 multiplatform 目标；旧题“独立编队”无正文依据，改拟。 |
| V44.2.8.4 | 商业产品的嵌入式采用 | 目标页鼓励按需取用：光盘销售才是主要收入 | 正文据 goals 页 encourage companies 与 commercial spin-offs、2.3 公告光盘销售为 primary income source，及 2006 年邮件 semi-embedded 用例，自认未证共同体边缘化；旧题“商业产品”夸大，改拟。 |
| V44.2.9.1 | 企业赞助的稀薄程度 | 2.3 公告的收入结构：光盘销售为主而 Secure Networks 被点名 | 正文据 2.3 公告光盘销售为 primary income source、specially thank Secure Networks 的 financial contribution 及 donation cheques 致谢，自认未载商用规模；旧题“稀薄程度”生造，改拟。 |
| V44.2.9.4 | 厂商采用的鼓励口径 | 任意用途不设限：面向公司的鼓励措辞 | 正文据 goals 页 encourage companies to use whichever pieces they want to 与 ANY PURPOSE、no restrictions 两处措辞及 ISC 或 Berkeley 优先，自认未载采用实况；旧题只言鼓励口径，未落无限制措辞，改拟。 |
| V44.2.10.1 | 同期许可的分野界线 | 商业 SSH 的许可边界：禁 Windows 与限制商业使用 | 正文据 OpenSSH 页记首个收紧许可禁 Windows 或 DOS 版本、后续限商业使用并须向 Datafellows 买昂贵版本，及 1.2.12 为最后可自由复用版；旧题“分野界线”抽象且无他系对照，改拟。 |
| V44.2.10.5 | 硬件加密的同期位置 | 硬件加密的单一芯片限定：HiFn 7751 与 IPSEC | 正文据 2.7 变更页 hifn(4) 两条目，及 Theo de Raadt 公告 only cards using the HiFn 7751 chip、IPSEC 加速与约 300 美元，自认无商业 UNIX 对比；旧题“同期位置”越出材料，改拟。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |
| V44.2.2.1 | 审计工作的起点年份 | 正文据 security 页 since the summer of 1996 与团队六至十二人，并以 2.0 发布于 1996-10-18 对照，起点在 2.0 前的夏天；旧题准确通顺。 |
| V44.2.2.2 | 审计规模的峰值时段 | 正文据 security 页记最密集时段为 2.0 发布前与 2.0 到 2.1 过渡期、1996 年后三分之一至 1997 年上半年、一年间修数千个问题；旧题准确通顺。 |
| V44.2.2.4 | 可利用性未证时的处置 | 正文据 security 页 even though exploitability is not proven 仍 endeavor to fix，并以 goals 页 before anyone else does 佐证；旧题准确概括先修后证。 |
| V44.2.2.5 | 审计与发版的耦合 | 正文据 security 页记峰值在 2.0 到 2.1 过渡期、多数问题在 2.1 发布前修毕、2.2 需修者远少、修补 rapidly；旧题“耦合”有原文支撑且通顺。 |
| V44.2.3.1 | 1.2.12 版本的许可遗产 | 正文据 OpenSSH 页记 ssh 1.2.12 为 Tatu Ylönen 的 original free release 且 last one free enough for reuse，后续夹 libgmp 致 GPL 违规；旧题准确。 |
| V44.2.3.2 | 许可收紧的历史路径 | 正文据 OpenSSH 页记先禁 Windows 或 DOS 版本、后限商业使用并要求向 Datafellows 购买昂贵版本，且夹带 libgmp 构成 GPL 违规；旧题合于分步收紧的叙述。 |
| V44.2.4.2 | 加密组件的清理者 | 正文据 OpenSSH 页记 Niels Provos 赴加拿大往返移除剩余加密与 GPL 组件，使代码库完全自由可复用；旧题准确点出清理者，通顺过门禁。 |
| V44.2.4.3 | 协议移植的承担者 | 正文据 OpenSSH 页记 Markus Friedl 把 1.2.12 的 SSH 1.3 协议代码换成兼容 ssh 1.2.27 的 1.5 实现；正文即以协议移植称之，旧题准确通顺。 |
| V44.2.4.4 | 构建层的专利规避 | 正文据 OpenSSH 页记 Bob Beck 以 Makefile magic 确保 compile OpenSSL without patented algorithms，背景为 2.6 光盘不含 RSA；旧题准确。 |
| V44.2.5.1 | 修补进入变更日志的标记 | 正文据 2.0 变更页记 patches exist 者 marked in red、清单属 partial list，并引公告致谢外部 bug reports；旧题准确指红字标记，通顺过门禁。 |
| V44.2.5.2 | 缺陷公告的独立载体 | 正文据 2.0 勘误页记正式勘误流程 had not been developed yet，公告只给 errata.html 链接，自认未涉规避法；旧题准确且通顺。 |
| V44.2.5.3 | 全量披露的立场宣示 | 正文据 security 页 we believe in full disclosure 与 operating system arena 中 probably the first to embrace the concept；旧题准确通顺。 |
| V44.2.6.4 | 控制台驱动的统一 | 正文据 2.9 变更页 wscons(4) 支持 powerpc adb 键盘与 alpha 跟进，及 1998 年邮件要 pcvt 与 pccons 退场、wscons 处处可用；旧题准确通顺。 |
| V44.2.6.5 | 文件系统缓冲的收益 | 正文据 2.9 变更页 fsck 为 soft updates 改动与稳定性提升，及 FreeBSD FFS 四项优化在微基准下超两个数量级、自认无 OpenBSD 基准；旧题准确概括缓冲收益。 |
| V44.2.8.1 | 边缘开发者的署名方式 | 正文据 OpenSSH 页姓名加括号国别的署名与 2.3 公告 System builds by 六人名清单，并述署名只及于谁；旧题准确通顺。 |
| V44.2.8.5 | 规模自述与人力实况 | 正文据 security 页六至十二人审计团队、2.3 公告 System builds by 六人与 spaced six months apart，并辨构建者与审计团队口径不同；旧题准确通顺。 |
| V44.2.9.3 | 商业衍生的合法性 | 正文据 goals 页 There are commercial spin-offs、encourage companies 与 ISC 或 Berkeley 许可优先、anyone 可 ANY PURPOSE 且 no restrictions，并述无契约约束；旧题准确通顺。 |
| V44.2.9.5 | 实现的完整度自述 | 正文据 OpenSSH 页 SFTP 服务端由 Markus Friedl 写于 2.3.0（2000 年 11 月）发布、客户端 2.5.0 首发及 SSH 2 加入，自认未证完整度；旧题以自述限定，准确。 |
| V44.2.10.2 | 组件供应的外部依赖 | 正文据 2.0 变更页 zlib 标 non-GPL 与 Kerberos 可导出、tars 七集合及 Porter 手册称第三方软件在 base 之外，自认未载他系清单；旧题准确通顺。 |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：7—19，均值 13.3
- 8—12 字 18/45（40.0%）；≥15 字 22/45（48.9%）；冒号副题 26/45；含“的” 37/45（82.2%）
