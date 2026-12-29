# 008-21 拟题批记 ftitle-V36-c14-b001（V36 第 14 章）

**批次**：`ftitle-V36-c14-b001`｜**卷**：V36｜**章**：第 14 章｜**题数**：22（保留 0／替换 22）
**来源**：`script/_tmp_title_stage/V36-c14.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V36.14.1.1 | 平台集合的收敛上限 | 14.0 发行说明中的 armv6 停供、MIPS 移除与 riscv64sf 退役 | 要点块 CL-RM-499793 与 CL-RM-499794 记 14.0 停供 armv6、移除 MIPS、退役 riscv64sf，并预告 15.0 的 32 位退场。 |
| V36.14.1.2 | 收敛后的支持档位 | armv7 进入 Tier 2：15.0 的档位安排与退出预告 | 要点块 CL-RM-499795 与 CL-RM-499796 记 armv7 以 Tier 2 进入 15.0 并预告 16.0 可能移除，全部 32 位属 Tier-2 或 Tier-3。 |
| V36.14.1.3 | 扩张终止的制度标记 | 32 位支持的五年缓冲与 2028 年终止时点 | 要点块 CL-RM-499799 与 CL-RM-499800 记 32 位平台支持于 2028 年 11 月终止，且 15.0 发行时可调整。 |
| V36.14.2.1 | 核心数上限的提升 | amd64 与 arm64 的 1024 核上限与 ABI 更新 | 要点块 CL-RM-499754 与 CL-RM-499755 记 amd64 与 arm64 支持至 1024 核、动态 CPU 集与 cpuset ABI 更新。 |
| V36.14.2.2 | 超大核数的调度假设 | bhyve 的 vCPU 默认值：hw.vmm.maxcpu 与宿主核数 | 要点块 CL-RM-499932 与 CL-RM-499933 记 bhyve vCPU 默认等于宿主核数、cpuset 前移至 /bin。 |
| V36.14.3.1 | 退出与连续的解耦 | CPU affinity 的宽容调用与 linux(4) ABI 对齐 | 要点块 CL-RM-499806 与 CL-RM-499807 记亲和性调用宽容与 arm64 linux(4) ABI 与 amd64 对齐。 |
| V36.14.3.2 | 连续性的经验证据 | 14.0 说明自述的版本序列位置 | 要点块 CL-RM-499808 与 CL-RM-499809 记 14.0 位于 13.2-RELEASE 与未来 14.1-RELEASE 之间、为 14-STABLE 最新点。 |
| V36.14.3.3 | 退出的公告与缓冲 | stable/14 的 EOL 与 32 位支持的缓冲期 | 要点块 CL-RM-499801 与 CL-RM-499802 记 stable/14 及更早分支保留 32 位内核、world 与 ports，EOL 标志终止。 |
| V36.14.4.1 | OpenSSL 3 的上位 | libcrypto.so.30 中 EVP_Cipher 的崩溃报告 | 要点块 CL-RM-092640 记 Dan Langille 自述 kstart 等崩溃在 libcrypto.so.30 的 EVP_Cipher 并暂停 14.0 部署。 |
| V36.14.4.2 | 密码库分层的治理 | 内核 crypto 的 XChaCha20-Poly1035 与 curve25519 API | 要点块 CL-RM-499772 与 CL-RM-499773 记内核 crypto 增 XChaCha20-Poly1035 与 curve25519 API、KTLS 接收卸载扩至 TLS 1.3。 |
| V36.14.4.3 | 算法迁移的兼容代价 | 基本系统 OpenSSL 3.0.12 升级与 1.1.1 的兼容 API | 要点块 CL-RM-499764 与 CL-RM-499765 记 OpenSSL 3.0.12 升级先以兼容 API、OCF 移除非对称操作。 |
| V36.14.5.1 | 后台检查的可用性 | 日志化软更新下的后台 UFS 检查 | 要点块 CL-RM-499812 与 CL-RM-499813 记日志化软更新下快照后台检查、超级块 120 项与柱面组 20 项校验哈希。 |
| V36.14.5.2 | 日志化 UFS 的维护手法 | dump -L 的在线转储：快照与软更新的兼容解除 | 要点块 CL-RM-499814 与 CL-RM-499815 记软更新下可取快照与 dump -L 后台转储、libufs 纳入检查。 |
| V36.14.6.1 | 服务实现的小型化 | telnetd 守护进程移除与 PROFILE 的默认禁用 | 要点块 CL-RM-499819 与 CL-RM-499820 记 telnetd 移除转 port、PROFILE 默认禁用改推 hwpmc。 |
| V36.14.6.2 | 专用组件的替换表 | OPIE 移出与 iscsi_initiator 移除的替代条目 | 要点块 CL-RM-499757 与 CL-RM-499758 记 OPIE 转 security/opie 并清理 PAM、iscsi_initiator 由 iscsi 替代。 |
| V36.14.6.3 | 服务边界的重新划线 | x86 内核配置中 VESA 与 pms(4) 的移出 | 要点块 CL-RM-499821 与 CL-RM-499822 记 VESA 与 pms(4) 移出 x86 GENERIC 与 MINIMAL 内核配置。 |
| V36.14.7.1 | 成熟形态的能力基线 | portsnap 移除后以 pkg 与 git 获取 ports 树 | 要点块 CL-RM-499823 与 CL-RM-499824 记 portsnap 移除改以 pkg 与 git 获取 ports 树、fwget 自动装固件包。 |
| V36.14.7.2 | 形态成熟的验收要件 | 家目录默认值从 /usr/home 到 /home 的迁移 | 要点块 CL-RM-499825 与 CL-RM-499826 记 pw 与 bsdinstall 默认家目录改 /home、terminfo 搜索路径纳入 /usr/local/share/terminfo。 |
| V36.14.7.3 | 成熟期的稳定刻度 | 14.x 的半年发行节奏与官方日期序列 | 要点块 CL-RM-499850 与 CL-RM-499851 记 Release Information 页 14.0 至 14.4 的发行日期序列。 |
| V36.14.8.1 | 目标重设的硬件成因 | bhyve 的 TPM 转发：命令转交物理 TPM 与 GPU 直通 | 要点块 CL-RM-499749 与 CL-RM-499750 记 bhyve 可选 TPM 转发与 GPU 直通仍在进行中。 |
| V36.14.8.2 | 目标重设的组织成因 | 14.0 公告的捐赠名单与发布工程团队列名 | 要点块 CL-RM-499914 与 CL-RM-499915 记 14.0 公告的企业与高校捐赠及发布工程团队按分工列名。 |
| V36.14.8.3 | 重设结果的具体落点 | OpenZFS 2.2 的 block cloning 与 wg(4) 重新集成 | 要点块 CL-RM-499874 与 CL-RM-499875 记 OpenZFS 2.2 的 block cloning 与 BLAKE3 校验、wg(4) 重新集成。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：8—18，均值 12.7
- 8—12 字 12/22（54.5%）；≥15 字 5/22（22.7%）；冒号副题 4/22；含“的” 21/22（95.5%）
