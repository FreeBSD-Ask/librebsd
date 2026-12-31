# 008-21 拟题批记 ftitle-V29-c2-b001（V29 第 2 章）

**批次**：`ftitle-V29-c2-b001`｜**卷**：V29｜**章**：第 2 章｜**题数**：30（保留 0／替换 30）
**来源**：`script/_tmp_title_stage/V29-c2.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V29.2.1.1 | 磁带复制的专用设备与人工限制 | 磁带复制的专用设备与人工限制：USENIX 磁带分发三次与 ftp 取代 | 正文为 USENIX 自 1976 年 5—6 月起组织磁带分发（三次、多机构贡献、80 年代末被 ftp 取代）及 Herrick 转载与 William 的往来邮件，旧题未点出 USENIX 三次分发与 ftp 取代。 |
| V29.2.1.2 | 邮寄名单与高校节点的分发网络 | 邮寄名单与高校节点的分发网络：USENIX 1981 至 1982 磁带清单与 SCO 列表 350 站点 | 正文为 1985 年 2 月 ;login: 刊载 USENIX 1981/1982 磁带内容清单（高校、军方与商业公司共同贡献）及 Dave Armbrust 宣布 SCO mailing list 已有 350 站点寄挂 uunet，旧题未点出磁带清单与 350 站点。 |
| V29.2.1.3 | 带宽与协议限制的早期传输 | 带宽与协议限制的早期传输：squeeze 压缩与 Taylor UUCP 改组 | 正文为 Thor Lancelot Simon 回溯 1991 年 11/750 校园服务器扩容（Usenet 日传输量超极限后换 squeeze 压缩、改用 Taylor UUCP 并改组 feed）及 Nate Williams 转述 Alan Cox 对 Linux 1.3 网络栈的看法，旧题未点出 squeeze 与 Taylor UUCP。 |
| V29.2.1.4 | 复制成本随介质普及的下降 | 复制成本随介质普及的下降：FreeBSD 1.1.5 公告与 4.3 BSD 受限文件问答 | 正文为 FreeBSD 1.1.5 RELEASE 公告（最终 Net/2 版、1.x 绝唱、2.0 全 4.4LITE 转型宣言）及 FAQ 更新新增 4.3 BSD 受限文件问答，旧题未点出 1.1.5 公告与受限文件问答。 |
| V29.2.1.5 | 传播三段的阶段性特征 | 传播三段的阶段性特征：VM 镜像 URL 调整与 mkisofs 刻录之议 | 正文为 Colin Percival 2023 年 6 月通告官方 VM 镜像 URL 体系调整及 J Wunsch 建议用 mkisofs 生成 ISO9660 镜像再传刻录机，旧题未点出两项实务。 |
| V29.2.2.1 | 源码文本载体形态的留存影响 | 源码文本载体形态的留存影响：nroff 驱动表与 4.2 行式打印后台改进 | 正文为 nroff 驱动表制作方法（涉及行式打印）及 4.2 行式打印后台程序改进版发布（Powell 与 Radia），旧题未点出 nroff 驱动表与后台改进。 |
| V29.2.2.2 | 手册页分节体例的术语稳定 | 手册页分节体例的术语稳定：mdoc 宏由 Cynthia Livingston 设计 | 正文为 Chris Torek 追述 man 手册格式史（CSRG 重写并形成 mdoc，宏由 Cynthia Livingston 设计）及 J Wunsch 称 fcntl 手册未列举所有错误码，旧题未点出 mdoc 宏设计者。 |
| V29.2.2.3 | 发行说明分条惯例的固定 | 发行说明分条惯例的固定：release notes 错别字与发布后不应再改之问 | 正文为发布前集中提出现行 release notes 遗留错别字（GENERIC 着色与缺冠词）及提出补丁却被告知发布后不应再改，旧题未点出错别字与发布后不应再改之问。 |
| V29.2.2.4 | 勘误短文与补丁包的核对便利 | 勘误短文与补丁包的核对便利：i386 002 号与 009 号可靠性勘误 | 正文为 Marc Espie 指出 X 显示模式故障为 i386 的 002 号可靠性勘误及回帖转述 XF86Setup 缺陷须打 i386 的 009 号勘误补丁，旧题未点出两个勘误号。 |
| V29.2.2.5 | 文本痕迹断代归属的证据价值 | 文本痕迹断代归属的证据价值：UVM 版权文件与 NetBSD VM 重写之辩 | 正文为 mrg 称 UVM 版权与许可文件位于 src/sys/uvm（部分 Mach/CMU 许可、其余 UCB 许可）及 John Dyson 与 Ted Lemon 争辩 NetBSD VM 是否为重写，旧题未点出 UVM 版权与重写之辩。 |
| V29.2.3.1 | 编辑器的文化分量与争论焦点 | 编辑器的文化分量与争论焦点：csh 是 BSD 默认 shell 与恢复 shell | 正文为 J Wunsch 称 csh 是 BSD 默认 shell、更是 /stand 与 /bin/sh 受损时的恢复 shell 及 EDITOR 设置方法，旧题未点出 csh 默认与恢复 shell。 |
| V29.2.3.2 | 命令解释器风格争议的文本遗产 | 命令解释器风格争议的文本遗产：chsh -s 换主 shell 与 popd 内建 | 正文为 Gary Palmer 称 chsh -s 加 tcsh 全路径即可换主 shell 及 Mike Pritchard 称 popd 是 csh 弹出目录栈的内建命令，旧题未点出 chsh 与 popd。 |
| V29.2.3.3 | 文件系统吞吐与可靠性的取舍 | 文件系统吞吐与可靠性的取舍：ZFS 上 poudriere 快与 FFS statfs 缺陷 | 正文为 Adam Weinberger 建议新手用 ZFS（poudriere 在 ZFS 上快而在 UFS/FFS 上慢）及 Bruce Evans 称 df 报 avail 负因 2.1R 有缺陷，旧题未点出 ZFS 与 FFS statfs 缺陷。 |
| V29.2.3.4 | 网络栈以采用范围确立的参考地位 | 网络栈以采用范围确立的参考地位：Berkeley DB 1.85 单文件键值库 | 正文为 mark thompson 称 FreeBSD 2.0R 挂载不了 NetBSD ffs 磁盘及 Berkeley DB 1.85 是单文件键值库非 SQL 也无事务、无友好检视工具，旧题未点出 Berkeley DB 1.85。 |
| V29.2.3.5 | 对象选择可证文化痕迹的理由 | 对象选择可证文化痕迹的理由：ports/COPYRIGHT 描述更新与 PR 抄送规则 | 正文为 Yasuhiro KIMURA 提交 Bug 223298 更新 ports/COPYRIGHT 描述及 Kris Kennaway 指出提交 PR 时不应抄送他人，旧题未点出描述更新与 PR 抄送规则。 |
| V29.2.4.1 | 纸质记录保存优于个人文件 | 纸质记录保存优于个人文件：题名页机构表述与 BBN 侧史料 | 正文为致谢页与题名页机构表述（URM、USD、PRM 题名页均作 Computer Systems Research Group）及 Salus 访谈录记 BBN 版本细节、Gurwitz 为 DARPA steering committee 成员，旧题未点出题名页与 BBN 侧史料。 |
| V29.2.4.2 | 磁带转储与光盘刻录的迁移损耗 | 磁带转储与光盘刻录的迁移损耗：mt fsf 强制前进与 Archive Anaconda 卡住 | 正文为 Jonathan M Bresler 称新磁带需先强制前进一个块（mt -f /dev/rst0 fsf 1 报 HARDWARE FAILURE）及 Peter da Silva 称 Archive Anaconda 等待磁带就绪卡住，旧题未点出两项磁带故障。 |
| V29.2.4.3 | 系列与编号引用执行的参差 | 系列与编号引用执行的参差：四条线程定位与 RSS 源失效之验 | 正文为自建档案定位四条八九月相关线程并列出 subject 与引用号及 Miklos Quartus 用两种 RSS 客户端验证 news rss.xml 可用而 security rss.xml 与 errata.xml 均失效，旧题未点出四项实务。 |
| V29.2.4.4 | 人事与私人往来集中的档案缺口 | 人事与私人往来集中的档案缺口：tulp-3.0.3 与 mailing kit Patch15 | 正文为 Christophe Wolfhugel 1993 年 4 月 16 日发布 tulp-3.0.3（listserv 类邮件列表管理器）及 ram@acri.fr 1993 年 5 月 5 日发布 kit Patch15（共 16 部分），旧题未点出两份邮件列表工具。 |
| V29.2.4.5 | 版权与馆藏政策下的利用限制 | 版权与馆藏政策下的利用限制：Sega v. Accolade 反汇编合理使用与 UVM 版权之问 | 正文为第九巡回法院 Sega v. Accolade（1992）裁定反汇编构成合理使用及 E. C. Lalor 询问 UVM 的版权政策，旧题未点出 Sega 案与 UVM 之问。 |
| V29.2.5.1 | 反垄断政策的间接效应 | 反垄断政策的间接效应：Greene 判决同意令与 COCOM 解散 | 正文为 Terry Lambert 称 Greene 反垄断判决同意令禁止 AT&T 靠卖软件牟利、UCB 据此取得源码许可及 COCOM 解散与瓦森纳协定成立，旧题未点出 Greene 判决与 COCOM 解散。 |
| V29.2.5.2 | 出口管制的实际约束 | 出口管制的实际约束：KTH Kerberos 出口文书与 ECCN 5D96G | 正文为 Theo de Raadt 详述 KTH Kerberos 出口文书始末（含 1994 年商品管辖权申请与 ECCN 5D96G）及认证用密码学可出口但源码可被扩用故裁定不适用、须由非美籍者重写，旧题未点出 Kerberos 文书与 ECCN 5D96G。 |
| V29.2.5.3 | 放松管制的产业背景 | 放松管制的产业背景：出口法规松动分析与 1.4 双轨分发困局 | 正文为 David Brownlee 2000 年 2 月转发美国密码学出口法规松动分析并征求对 NetBSD 的影响评估及 Perry Metzger 1999 年 9 月提出 1.4 因仅含美国境内密码学而只能美国发布的发行难题，旧题未点出两项实务。 |
| V29.2.5.4 | 政策与项目的接点 | 政策与项目的接点：USENIX 1999 年发行资助与加拿大强加密 | 正文为 USENIX 1999 年向 OpenBSD、FreeBSD、NetBSD 和 Debian 提供资助并补贴发行成本、赠新发行版予年会技术注册与会者及 Bob Bernstein 摘 Boston Globe 称 OpenBSD 因在加拿大得集成强加密，旧题未点出 USENIX 资助与加拿大强加密。 |
| V29.2.5.5 | 政策解释的分寸问题 | 政策解释的分寸问题：加拿大规避之说与 FrontPage DES 链接之疑 | 正文为 Scott Vintinner 转述 OpenBSD 为规避美国加密出口管制而设在加拿大之说并问加拿大新管制是否影响 OpenBSD 及 Gary Palmer 回应 FrontPage 与 DES 加密链接疑问，旧题未点出两项。 |
| V29.2.6.1 | 总目的编制的口径 | 总目的编制的口径：TUHS 志愿者与 Caldera 释放 32/V 使 CSRG 源码可公开 | 正文为镜像与原始馆藏区分（Unix Archive 镜像站点）及 TUHS 志愿者与 Caldera 释放 32/V 使 CSRG 全套源码可公开、书评记 BSD 终结与 Novell 进入，旧题未点出 Caldera 释放 32/V。 |
| V29.2.6.2 | 发行物的著录项目 | 发行物的著录项目：DIST_SUBDIR 分目录存放之议 | 正文为提议多分发文件端口改用 DIST_SUBDIR 分目录存放以免总目录混乱及维护者认同好处但担心逐端口建目录，旧题未点出 DIST_SUBDIR 之议。 |
| V29.2.6.3 | 磁带与光盘的登记规程 | 磁带与光盘的登记规程：ALT 端口编目 FTP 站点与 UID 冲突普查 | 正文为 Michael Smith 提议引入 ALT 端口到 ports 树（用于编目 FTP 站点并通过 web 浏览器搜索）及 Olivier Tharan 对 ports 树做 UID 冲突普查，旧题未点出 ALT 端口与 UID 普查。 |
| V29.2.6.4 | 手册与补丁的归档规程 | 手册与补丁的归档规程：-current 进展与勘误页百分之一之比 | 正文为 Marc Espie 称 -current 远不止勘误页所列内容（勘误页大约只占全部进展的百分之一）及 64MB 应为 64KB 勘误，旧题未点出百分之一之比与勘误更正。 |
| V29.2.6.5 | 总目的使用方式说明 | 总目的使用方式说明：ID 名称不译与 IPng 改名 IPv6 | 正文为答复锚点等 ID 名称不被翻译以避免链接破损及 Warner Losh 指出 IPng 是制定 IPv6 时期的工程名称、完成后改名 IPv6，旧题未点出锚点 ID 不译与 IPng 改名。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：16—29，均值 22.8
- 8—12 字 0/30（0.0%）；≥15 字 30/30（100.0%）；冒号副题 30/30；含“的” 29/30（96.7%）
