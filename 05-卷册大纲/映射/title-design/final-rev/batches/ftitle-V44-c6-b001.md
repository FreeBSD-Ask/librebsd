# 008-21 拟题批记 ftitle-V44-c6-b001（V44 第 6 章）

**批次**：`ftitle-V44-c6-b001`｜**卷**：V44｜**章**：第 6 章｜**题数**：9（保留 0／替换 9）
**来源**：`script/_tmp_title_stage/V44-c6.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V44.6.1.1 | 二进制补丁工具的出现 | 资源不足时无二进制补丁的当事人自述 | 旧题称二进制补丁工具出现；正文自述称源码审计使问题在利用前数年即修、因资源不足当时不提供二进制补丁、并建议定期查 errata，材料所见为缺位而非出现，按正文改拟。 |
| V44.6.2.1 | 越权调用的进程终止 | pledge 错误语义的红线：errno 与直接终止之争 | 旧题称越权调用直接终止；正文仅 2017-04-17 de Raadt 表态反对 pledge 以插入自定义 errno 代替硬失败、称那会制造 POSIX 变体，另及磁带 ioctl 例外，未载不可捕获信号，按该表态改拟。 |
| V44.6.2.2 | 承诺集合的单向收缩 | 承诺集合的单向收缩：2016 年邮件讨论 | 旧题称承诺单向收缩；正文仅 2016-04-15 de Raadt 回应跨 exec 持久化 pledge 之议，要求先给出需要它的程序（SHOW a program），未载正式规则，按该邮件改拟。 |
| V44.6.2.3 | 承诺项的增补办法 | promise id 的引入：uid 与 gid 管理及 su、doas 示范 | 旧题称增补办法；正文仅 2015-10-17 de Raadt 引入 promise id（uid 与 gid 管理、即 setuid(2) 类调用）并给出 su 与 doas 示范 diff，未及提升位，按该件改拟。 |
| V44.6.2.4 | 承诺项的细化步骤 | dpath 承诺项的文档缺项与 mkfifo、mknod 放行 | 旧题称细化步骤；正文仅 2015-12-16 Marie 指出 dpath 承诺项未写入 pledge(2) 手册、仅放行 mkfifo(2) 与 mknod(2) 两调用并忽略 setuid 位，未及视频承诺项，按该件改拟。 |
| V44.6.3.1 | 文件访问的接口引入 | unveil 引入前的旧接口清理：path 支持的移除 | 旧题称新系统调用限制文件访问；正文仅 2017-09-09 Fresh 从 OpenBSD 的 Pledge Perl 模块移除 path 支持，称 in preparation for the hot new thing，被视为 unveil 预告，按该件改拟。 |
| V44.6.3.2 | 三重机制的配合条件 | pledge 反向塑造 libtls 接口：EWANTSPASSWORD 与 tls_configure_keypair() 的取舍与边界 | 旧题称三重机制配合；正文仅 2017-06-10 Unangst 处理 httpd 携密码私钥违反 pledge 一事，解法为 libtls 的 tls_configure_keypair() 返回 EWANTSPASSWORD，未涉三重机制，按该件改拟。 |
| V44.6.8.1 | 新守护进程的模板 | vmd 的 openpty() 场景与 pledge 的 fd 打开规则 | 旧题称守护进程模板；正文仅 2017-01-25 Floeter 以 vmd 的 openpty() 场景论 pledge 后 fd 与早期打开之议，方案为提前打开 PATH_PTMDEV，未及 fork 后 exec 细节，按该件改拟。 |
| V44.6.9.3 | 旧承诺项的退场路径 | de Raadt 公布 pledge 完整签名与 paths 禁用预告 | 旧题称旧承诺项退场；正文仅 2016-01-07 de Raadt 公布完整签名 int pledge(const char *promises, const char *paths[]) 并预告下一发布版禁用 paths 参数，未载错误码，按该件改拟。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：13—17，均值 15.2
- 8—12 字 0/9（0.0%）；≥15 字 6/9（66.7%）；冒号副题 5/9；含“的” 8/9（88.9%）
