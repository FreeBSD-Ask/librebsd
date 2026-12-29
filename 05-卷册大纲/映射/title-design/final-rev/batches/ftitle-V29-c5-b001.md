# 008-21 拟题批记 ftitle-V29-c5-b001（V29 第 5 章）

**批次**：`ftitle-V29-c5-b001`｜**卷**：V29｜**章**：第 5 章｜**题数**：35（保留 0／替换 35）
**来源**：`script/_tmp_title_stage/V29-c5.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V29.5.1.1 | 工程惯例的三项内容 | 源文件头许可声明：Feyrer 的放置指引与 green 的重分发澄清 | 两块分别记 Hubert Feyrer 指导把 BSD 许可文本放到每个源文件头与 matthew green 澄清重分发不强制同一许可，旧题的三项概括在块面只落到附文与重分发两项（CL-RM-022561、CL-RM-246295）。 |
| V29.5.1.2 | 许可文本成文化的关键节点 | ports 包版权声明的纳入方案：Pax 1.1 修订与 Satoshi 的三项做法 | 两块分别记 Pax 1.1 修订公告改换版权表述与 Satoshi 提出 ports 包版权声明的三种实现方案，旧题只给成文化节点而未落到具体文本与方案（CL-RM-012191、CL-RM-369499）。 |
| V29.5.1.3 | 自由再分发为核心的价值表述 | RESTRICTED 标记的含义：distfile 不得再分发而非禁止抓取 | 两块均出自 Kris Kennaway 对 RESTRICTED 标记与 hlds 端口的说明，指向 distfile 不得再分发与用户自行下载安装，旧题泛说自由再分发核心而块面实为限制性许可的执行（CL-RM-105900、CL-RM-106050）。 |
| V29.5.1.4 | 口头惯例先于文本的落差 | 版权声明不一致的整理：统一头文件动议与 sam.README 保留 | 两块为 Lucio De Re 借统一头文件整理版权声明不一致的动议与 Satoshi 对 sam.README 保留及 ports 包声明统一的意见，旧题的口头惯例先于文本落差未及具体对象（CL-RM-113465、CL-RM-369493）。 |
| V29.5.1.5 | 惯例延续至分支时代的继承 | NO_PACKAGE 的撤销与授权澄清：Java 端口与法律声明文件的两目标 | 两块为 Satoshi Asami 确认 Java 端口提交并撤销 NO_PACKAGE 与 MaxKhon 解释法律声明文件两项目标，属端口与授权澄清的个案，旧题的分支时代继承只给方向未及端口与声明文件（CL-RM-379963、CL-RM-469634）。 |
| V29.5.2.1 | 自治基础的联邦合同与校方授权 | 校方软件报价与合同开发：ScholarPAK 费用与 ISC 的 386 移植 | 两块分别为某校 ScholarPAK 报价的转述与 Leavitt 回忆 ISC 受 AT&T 与 Intel 合同完成 386 移植，属报价与合同开发，旧题的联邦合同说法在块面无对应（CL-RM-060673、CL-RM-012975）。 |
| V29.5.2.2 | 当事人表述的回忆与发言来源 | 受雇关系的转述与计划：Jordan Hubbard 订约与 UDF DVD-R 支持 | 两块为 Brett Glass 转述 Jordan Hubbard 由 The FreeBSD Project Inc 订约与 Julian Elischer 受聘做 UDF DVD-R 支持的邮件，属聘用个案而非回忆与会议发言，旧题的发言来源说法与块面不符（CL-RM-095618、CL-RM-320048）。 |
| V29.5.2.3 | 所有权按职务与合同的归属 | XFree86 3.3 发布的开发保障：S.u.S.E. 聘用与 iir 驱动出资 | 两块为 XFree86 3.3 发布说明中 S.u.S.E. 聘用 Hohndel 的记载与发帖人寻求 iir 驱动重写共同出资的邮件，属公司聘用与出资个案，旧题的职务与合同归属说未落到这两例（CL-RM-021116、CL-RM-355700）。 |
| V29.5.2.4 | 技术裁量为主的决定权行使 | 技术提案的表决程序：Weppelman 的周末提案与 Eclipse 端口表决 | 两块为 Leo Weppelman 主张下一次提案交表决的邮件与 Panagiotis Astithas 在 freebsd-eclipse 列表转发官方 Eclipse port 表决，属技术提案与列表表决两例，旧题的技术裁量为主说未涵盖表决实例（CL-RM-113890、CL-RM-011125）。 |
| V29.5.2.5 | 自治叙述与实况之间的距离 | 诉讼风险与标准缺口：Dyson 的采用立场与 pcc 移植的算子冲突 | 两块为 John Dyson 反对永久采用可能招致诉讼的代码与 Shanahan 回忆 pcc 移植以实际行为为标准引发冲突，旧题的自治叙述距离说在块面只体现为诉讼成本与未成文惯例（CL-RM-109538、CL-RM-020554）。 |
| V29.5.3.1 | 修补日常性的零散与持续 | 补丁与 PR 的流转：SiS 修复补丁重提与 net-snmp 端口升级 | 两块为 SiS 修复补丁因无人测试被关闭后重提与 net-snmp 端口升级须附 diff 的问答，属问题报告中的补丁流转，旧题的日常性质概括未落到 PR 与端口个案（CL-RM-352427、CL-RM-352532）。 |
| V29.5.3.2 | 先可用后优雅的实用技术取向 | pkg-plist 显式清单的价值：变更影响可见与 TMPPLIST 的用途 | 两块为 Adam Weinberger 解释 pkg-plist 显式清单的价值与 TMPPLIST 准则及回帖者对端口集合的自我更正，属端口清单维护的取舍，旧题的先可用后优雅未及清单机制（CL-RM-364062、CL-RM-470473）。 |
| V29.5.3.3 | 可证行为与气质推论之间的分界 | 源码查证与类型纠正：f77 选项的 -onetrip 失效与 off_t 偏移上限 | 两块为 Steven G. Kargl 查 gcc.c 发现 -onetrip 选项未生效及对磁盘层偏移类型应为 off_t 的纠正，属源码与类型核证，旧题的气质可证部分说未落到具体缺陷（CL-RM-353054、CL-RM-229108）。 |
| V29.5.3.4 | 后设概念框架的适用限度 | 崩溃触发条件的纠正：ksh 语法形式与共享库构造器链接 | 两块为 Otto Moerbeek 纠正 ksh 崩溃触发条件与 Warner Losh 辨析 g++ 或 gcc 链接及共享库全局构造器调用，属缺陷条件与链接机制的个案，旧题的后设概念框架限度说与块面无直接对应（CL-RM-470821、CL-RM-352795）。 |
| V29.5.3.5 | 先证后论不以今释古的操作规则 | 升级请求与构建自测：deskutils/recoll 版本提升与 slapd 启动故障 | 两块为 recoll 端口升级附带自测构建步骤的请求与 6.3-STABLE 上 openldap23-server 链接失败的报告，属复现材料而非倒投规则本身，旧题的先证后论规则说未落到构建实例（CL-RM-353420、CL-RM-352435）。 |
| V29.5.4.1 | 再分发与署名为核心的许可表述 | 广告条款的不相容：XFS 合入 FreeBSD 之阻与 Linux 内核先例 | 两块为 Dag-Erling Smorgrav 论广告条款致 XFS 无法合入 FreeBSD 与 wrstuden 指 GPL 与 BSD 之争焦点在 advertising clause，属条款相容性个案，旧题的价值承诺说未落到条款冲突（CL-RM-483505、CL-RM-186403）。 |
| V29.5.4.2 | 磁带、机时与法律的共同作用 | 版权文件中的条款删改：/COPYRIGHT 广告条款移除与思想表达的区分 | 两块为 Rahul Siddharthan 指出 /COPYRIGHT 中 1999 年 7 月 12 日部分删除广告条款的转述与 Foulk 论版权只覆盖表达，属版权文本修订与范围辨析，旧题的磁带机时与法律约束说未落到这两项（CL-RM-092825、CL-RM-230204）。 |
| V29.5.4.3 | 商业采用时的许可张力 | 商业方案的替代与互操作：ocsinventory-ng 停用与 OpenBSD IPsec | 两块为 Kurt Buff 因公司决策改用商业方案的回忆与 Theo de Raadt 称 OpenBSD 与商业 IPsec 实现互操作良好，属商业采用的不同侧面，旧题的许可张力说在块面未出现许可争执（CL-RM-353901、CL-RM-106447）。 |
| V29.5.4.4 | 许可文本未承诺政治立场 | 混合版权的补丁使用障碍：GPL 与 BSD 声明及 COPYING 语义之辩 | 两块为双版权并存可能阻断补丁合法使用的转述与 Andy Newman 质疑 Linux COPYING 系统调用语义含糊，属许可文本明文争议，旧题的政治立场承诺说在块面无据（CL-RM-230203、CL-RM-054717）。 |
| V29.5.4.5 | 早期许可文本的搜集与比对 | 系统调用豁免原文的引用：Linux COPYING 摘录与 insque/remque 提交 | 两块为 Rob Partington 引出 Linux 内核 COPYING 中系统调用豁免原文与 Iain Hibbert 检查 Copyright Notice 后将 insque/remque 提交到 netiso，属原文比对与合入核对，旧题的早期文本搜集余地说未落到这两条具体材料（CL-RM-054242、CL-RM-309948）。 |
| V29.5.5.1 | 再分发条件与传染性的差异 | ssh 实现的分发差异：OpenBSD 源码树内置与 FreeBSD 的 port | 两块为 Chris Costello 比较 OpenBSD 源码树与 FreeBSD 端口对 GPL 版 ssh 的处置及 Todd Fries 论 OpenSSH 与商业 ssh2 的选择，旧题的传染性差异说在块面实为源码树与端口之分（CL-RM-106329、CL-RM-107197）。 |
| V29.5.5.2 | 目标相近而手段相异 | BSDL 与 GPL 的差异辨析：允许闭源与 FSF 治理不透明 | 两块为 bob johnson 比较 BSDL 允许闭源与 FSF 治理不透明及发帖人论 BSD 授权便于密码学家审阅与整合产品，属目的与手段差异的讨论，旧题的相近目标说未见于块面（CL-RM-107938、CL-RM-339020）。 |
| V29.5.5.3 | 工具采用与许可争论的实例 | bash 的安装途径与 FSF 辩护：ports 目录指引与许可声明公开 | 两块为回复指引用户经 ports 安装 bash 而非直接取 CVS 代码与为自由软件基金会辩护称许可声明明载软件各处，属获取渠道与许可争论两例，旧题的工具采用实例说只覆盖前一项（CL-RM-470102、CL-RM-041344）。 |
| V29.5.5.4 | 并置比较的制度后果 | 许可冲突的归因与误称：GPL 自身成因与 FreeBSD 公有领域之误 | 两块为 Terry Lambert 主张冲突源于 GPL 并引 Sendmail 与 BSD DB 的 copyleft 先例及 Brett Glass 纠正 FreeBSD 属公有领域的误称，属冲突归因与定性之争，旧题的并置制度后果说未落到这两项（CL-RM-095350、CL-RM-095189）。 |
| V29.5.5.5 | 差异被叙述为对立 | 合并裁决的戏称与 upcall 方案之争：Torvalds 与 Gates 委员会 | 两块为 Bill Bogstad 戏称合并应由 Torvalds 与 Gates 的委员会裁决与 Charles M. Hannum 反对 upcall 派生内核线程方案，属戏谑与对立两种表述，旧题的差异叙述为对立说只覆盖后者的语气（CL-RM-031132、CL-RM-116618）。 |
| V29.5.6.1 | 后设概念的年代界限 | GNU 组件的发布与 FSU 成立倡议：Hurd 内核 v0.0 与民主组织 | 两块为 Hurd 内核 v0.0 发布的存疑材料与 Free Software Union 民主组织成立倡议的邮件，属早期组织与项目文本，旧题的年代界限说在块面无年代论证（CL-21-02744、CL-RM-013670）。 |
| V29.5.6.2 | 语汇年代的考证方法 | 专名与通用词的辨析：OpenBSD 与 Free Software 及 copyleft 词源 | 两块为 Theo de Raadt 辨 OpenBSD 专名与 Free Software 通用词并举蔬果店之喻及 copyleft 词源与 GNU 宣言年代考订，属词义与年代考订，旧题的首次用例方法说未落到具体词例（CL-RM-054473、CL-RM-000505）。 |
| V29.5.6.3 | 倒投的两类典型情形 | copyleft 触发条件与许可合同之别：链接目标库与澳洲法口头撤销 | 两块为 Wm Davidsen 说明链接 FSF 目标库触发 copyleft 须公开源码与 Fergus Henderson 辨版权许可与合同之别，属许可触发与法律性质两例，旧题的开源释自由说只及前一项（CL-RM-077896、CL-RM-054298）。 |
| V29.5.6.4 | 分期各用语汇的纪律 | 源码披露与许可设计：Lions 书版权争议与 copyleft 符号入 Unicode | 两块为 Blair Houghton 论 Lions 书与 V6 源码披露须 copyleft 式许可与 G. Adam Stanislav 记 copyleft 符号入 Unicode 的推动，属许可设计与编码个案，旧题的各期用语汇规则说在块面无分期论证（CL-RM-023964、CL-RM-096851）。 |
| V29.5.6.5 | 分期纪律与话语挪用的分工 | 自由软件与开源软件的并称：Kelty 著作与 Veloren 发布派对 | 两块为 Kelty 的 Two Bits 将自由软件亦称开源软件的定位与 2024 年 12 月 Veloren 0.17 发布派对帖，属命名与社区文化样本，旧题的分期纪律与后续卷分工说在块面无分工论述（CL-4-124、CL-RM-010262）。 |
| V29.5.7.1 | 未被记录的口头争论 | 口头流传的两则材料：shell 中断方案与 Netscape 缺陷报告经历 | 两块为 Kashtan 口头给出 Eunice 下 shell 中断方案并流传 4BSD vi 移植清单与 peter hakanson 述展会上当面提交 Netscape 缺陷报告，属口头流传的实例，旧题的未记录争论说未落到这两条（CL-RM-013028、CL-RM-044493）。 |
| V29.5.7.2 | 边缘参与者的稀薄声音 | 采访记录与旁证补足：de Raadt 的 DARPA 资助访谈与 BE 演示 | 两块为 George Peter Staplin 述就 DARPA 资助采访 de Raadt 并将合写文章与 Teske Devin 自述 bsdnow.tv 采访谈 BE 重贴演示，属采访与节目来源，旧题的稀薄声音旁证说未落到这两项（CL-RM-092192、CL-RM-163228）。 |
| V29.5.7.3 | 记录者与发表渠道的筛选 | 广播采访与节目分享：Michael Lucas 自提问题与 Voxer CTO 迁移 | 两块为 Michael Lucas 受访 Computer Beat 并获准自提问题以宣传新书与 Craig Rodrigues 分享 BSDNow.tv 第 58 期采访 Voxer CTO 迁移 FreeBSD，属节目渠道实例，旧题的记录者与渠道筛选说未落到这两条（CL-RM-197438、CL-RM-196572）。 |
| V29.5.7.4 | 职位敏感与档案散失 | 内部讨论与私信往来：Flavours 破坏 portmaster 之议与 Karel 计划 | 两块为 Steve Kargl 论 Flavours 破坏 portmaster 与 portmgr 人员重叠及 Russell Haley 转述 Karel 的私信进展，属内部讨论与私信片段，旧题的职位敏感与档案散失说未落到这两条（CL-RM-353189、CL-RM-353483）。 |
| V29.5.7.5 | 档案开放与新口述采集 | Unix 档案的发行物覆盖：CD-ROM 分块年份与 4.2 错误磁带事故 | 两块为 Unix Archive 发行物 CD-ROM 分块覆盖与 4.2 发行中错误磁带随附有缺陷节省例程的事故，属发行物档案与物流个案，旧题的档案开放与新口述采集说未落到这两条（CL-RM-506131、CL-RM-014945）。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：17—25，均值 20.6
- 8—12 字 0/35（0.0%）；≥15 字 35/35（100.0%）；冒号副题 35/35；含“的” 30/35（85.7%）
