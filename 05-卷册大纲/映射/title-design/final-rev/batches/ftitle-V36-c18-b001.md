# 008-21 拟题批记 ftitle-V36-c18-b001（V36 第 18 章）

**批次**：`ftitle-V36-c18-b001`｜**卷**：V36｜**章**：第 18 章｜**题数**：21（保留 0／替换 21）
**来源**：`script/_tmp_title_stage/V36-c18.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V36.18.1.1 | 构建工具的演进线 | portupgrade 与 poudriere：批量升级到托管构建的所有权转移 | 要点块 CL-RM-501655 记 2001 年 Akinori MUSHA 的 Ruby 工具 portupgrade 与七个开关，导言并记 2012 年 pkgng beta1 线程的 poudriere 设想，题面据两节点立所有权转移。 |
| V36.18.1.2 | 管理工具的三段结构 | 主目标与 do-* 目标的阶段次序保证 | 要点块 CL-RM-501657 记 bsd.port.mk 的 do-* 目标承担默认动作、主目标只保证阶段次序，改提取须改 do-extract 而不改 extract。 |
| V36.18.1.3 | 二进制包的产出链 | make stage 至 make package 的二进制包四道验收 | 要点块 CL-RM-501658 记 make stage、check-plist、stage-qa、make package 四道验收与 poudriere 洁净 jail 的签名仓库。 |
| V36.18.2.1 | 选项框架的开关机制 | 选项框架的四种分组形态与 OPT_IMPLIES 约束 | 要点块 CL-RM-501659 记 OPTIONS_* 把选择存入 /var/db/ports 下的 options 文件并定义 OPTIONS_DEFINE，导言并记四种分组与 OPT_IMPLIES。 |
| V36.18.2.2 | 默认值取舍的分界 | DOCS、NLS、EXAMPLES 与 IPV6 四项始终默认开启 | 要点块 CL-RM-501660 记 DOCS、NLS、EXAMPLES、IPV6 四项始终默认开启，GNU configure 的自动检测须以 --without 或 --disable 显式关闭。 |
| V36.18.2.3 | 配置组合的爆炸度 | mplayer 选项组合爆炸之争与回归抽样 | 要点块 CL-RM-501781 记 2004 年 Erik Trulsson 以 mplayer 的 20 多个独立选项算出 2^20 个 slave-port，CL-RM-505907 记 OPTIONS 分组约束。 |
| V36.18.3.1 | 维护者身份的登记 | MAINTAINER 字段与 2014 年的手册修订 | 要点块 CL-RM-308222 记 2014 年 Frederic Culot 以 portmgr-secretary 身份修订手册澄清维护者身份，CL-RM-197840 记放弃维护者身份的请求，CL-RM-481572 记 PR 42012 的 MAINTAINER 字段移交。 |
| V36.18.3.2 | 移交产生的责任断点 | slrn 的维护者邮箱改为 ports 公共地址 | 要点块 CL-RM-405793 记 1998 年 mcj 把 slrn 的维护者字段改为 ports 公共地址，CL-RM-458321 与 CL-RM-458537 记 ports/23799 与 ports/24738 的变更请求关闭。 |
| V36.18.3.3 | 无人维护件的清偿 | distfile 在档与否：DEPRECATED 与 BROKEN 的分支 | 要点块 CL-RM-501726 记 2006 年 Ion-Mihai Tetcu 的判据：distfile 全在 ftp 则标 DEPRECATED 否则 BROKEN，报告者可自提 EXPIRATION DATE。 |
| V36.18.4.1 | 树同步的节奏分布 | cvs-supfile 等三份 supfile 加入 contrib 集合 | 要点块 CL-RM-064774 记 1996 年 Poul-Henning Kamp 转发提交记录，在 cvs-supfile、stable-supfile 与 standard-supfile 加入 contrib 集合并提醒 SUP 镜像调整。 |
| V36.18.4.2 | 基础设施的组件表 | INDEX 的每小时刷新：构建集群与 www.freebsd.org 发布 | 要点块 CL-RM-501727 记 2004 年 Kris Kennaway 公告 INDEX 每小时由 tinderbox 构建后发布于 www.freebsd.org，并省下约 40 分钟本地生成。 |
| V36.18.4.3 | 冻结与解冻的程序 | ports-2.1 定型上传与 release 切开的解冻条件 | 要点块 CL-RM-501728 记 1999 年 Satoshi Asami 说明 release 切开方能解冻、已建 2 360 个包，并记 1995 年 ports-2.1 定型上传后的 freeze is over 公告。 |
| V36.18.5.1 | 校验和的核对流程 | heyu-1.35 的五列哈希与 distinfo 核对 | 要点块 CL-RM-501661 记 2004 年 Jason Harris 报告 heyu-1.35 校验失败并列出 MD5、SHA1、RMD160、SHA256、SIZE 五列哈希，CL-RM-505909 记 distinfo 与 files/ 的职责。 |
| V36.18.5.2 | 版本号的书写规范 | dyyyy.mm.dd 日期与句点分段的版本号书写规范 | 要点块 CL-RM-501662 记 Handbook 规定分量以句点分段、日期用 dyyyy.mm.dd、包名唯一，并给出 pkg version -t 对 a、b、p 的排序解释。 |
| V36.18.5.3 | 不一致的处置规程 | 四种标记的处置梯度与到期移除的先后 | 要点块 CL-RM-501663 记 BROKEN 与 FORBIDDEN 为临时手段、DEPRECATED 与 EXPIRATION_DATE 预告移除，安全类约一个月、构建类约两个月的通知惯例。 |
| V36.18.6.1 | 去留判据的公开化 | hylafax 取代 flexfax 的移除程序 | 要点块 CL-RM-501729 记 1995 年 Satoshi Asami 给出 hylafax 取代 flexfax 的移除程序：公告新件可用、旧件下周移除并邀人反对，再执行 CVS 删除与 modules 同步。 |
| V36.18.6.2 | 政策争论的焦点项 | Julian Stacey 的三句：旧件、更名与许可之争 | 要点块 CL-RM-501730 记 1995 年 Julian Stacey 以旧件落后一年、上游因法律原因更名、新件许可不更严三句提议以 hylafax 取代 flexfax，CL-RM-505910 记预告期惯例。 |
| V36.18.6.3 | 政策落地的三步走 | PORTREVISION 与 PORTEPOCH：包名公式的提案 | 要点块 CL-RM-501731 记 2000 年 Kris Kennaway 提案 PORTREVISION 与 PORTEPOCH 构造包名并列出应递增情形，CL-RM-505911 记 DEPRECATED 提交说明中的替代 port 提及。 |
| V36.18.7.1 | 共享库版本的联动 | libgcrypt 共享库版本 15 升 16 后的重建 | 要点块 CL-RM-188353 记 2009 年 libgcrypt-1.4.3 共享库版本 15 升 16 后依 pkg_libchk 须重建 cups-base 等依赖，CL-RM-065293 记 libzip 升级的 UPDATING 写入。 |
| V36.18.7.2 | 依赖冲突的解法集 | cle_base 与 linux_base 的 /compat/linux 覆盖冲突 | 要点块 CL-RM-455353 记 2000 年 Jing-Tang Keith Jang 指出 cle_base 是完整的 /compat/linux、zh-linux-ns 须加 -f 才能装，并提出依赖声明加 mv 指令的笨办法。 |
| V36.18.7.3 | 重建批次的排序法 | libXpm 4.3 升 4.5 后的全量重建 | 要点块 CL-RM-501732 记 1995 年 libXpm 共享库版本提升后的全量重建与 ats 的 rebuild all ports，CL-RM-505912 记共享库依赖版本升高须升 PORTREVISION。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：8—18，均值 12.7
- 8—12 字 9/21（42.9%）；≥15 字 5/21（23.8%）；冒号副题 5/21；含“的” 18/21（85.7%）
