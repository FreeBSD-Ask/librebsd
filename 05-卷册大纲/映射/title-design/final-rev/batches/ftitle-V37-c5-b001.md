# 008-21 拟题批记 ftitle-V37-c5-b001（V37 第 5 章）

**批次**：`ftitle-V37-c5-b001`｜**卷**：V37｜**章**：第 5 章｜**题数**：55（保留 0／替换 55）
**来源**：`script/_tmp_title_stage/V37-c5.tsv`（子代理拟题，主代理逐项机检后合并）
**机检**：行数＝章定稿小节全集（含既有行）；`content_sha256` 逐件回算；候选数／首项＝选中／不与旧题同形／同节不重；长度 6—30（硬上限 40）；单题“的”≤2；无 C7 禁词与不可见字符；无直角引号。

## 一、替换清单（旧题→新题）

| 小节 | 旧题 | 新题 | 理由 |
| ---- | ---- | ---- | ---- |
| V37.5.1.1 | UNIX 权限模型的三元组 | 属主、属组与其他三档的短路求值链 | 块面 CL-RM-503462 与 CL-RM-503460 载 4.4BSD 书的三档检查次序与超级用户可改 UID/GID，导言述短路求值链与补充组 16 项上限，故以属主、属组与其他三档的判定链立题。 |
| V37.5.1.2 | 属主与组的权限位 | 命中即止与档内组合：九位的互斥分支 | 块面 CL-RM-503463 与 CL-RM-503464 载三档互斥分支与 UID/GID 自父进程继承，导言述命中即止与档内组合，故以九位互斥分支立题。 |
| V37.5.1.3 | setuid 的信任界线 | P_SUGID 置位与 setuid 进程降权后的审计留痕 | 块面 CL-RM-092680 与导言述 P_SUGID 置位后审计链不断与 execve 凭证重写，故以 setuid 进程降权后的审计留痕立题。 |
| V37.5.1.4 | DAC 检查的调用路线 | jail 内 root 无法提高 nice 优先级的特权界线 | 块面 CL-RM-092664 载 Certner 自述作者身份与 jail 内 root 无法提高优先级，导言述 priority 与 umask 可继承，故以 nice 优先级特权界线立题。 |
| V37.5.1.5 | 自主访问控制的局限 | 规模与信息流：DAC 的两处模型局限 | 块面 CL-RM-503466 与 CL-RM-503468 载 DAC 规模与信息流两处局限及 MAC 立项动机，故以两处模型局限立题。 |
| V37.5.2.1 | OpenBSM 的审计事件构型 | audit_event 的四元组与 audit_class 的掩码三元组 | 块面 CL-RM-494894 与 CL-RM-494895 载 audit_event 四元组与 audit_class 掩码三元组两层登记，故以两表联动立题。 |
| V37.5.2.2 | 审计日志的记录格式 | BSM 令牌流：header 与 trailer 包裹每条记录 | 块面 CL-RM-494932 与 CL-RM-494933 载 BSM 令牌流与承自 Solaris 的既成标准，导言述 header 与 trailer 包裹记录，故以令牌流立题。 |
| V37.5.2.3 | 内核审计的挂钩点 | dtaudit 在审计提交与 BSM 生成期间的捕获 | 块面 CL-RM-494934 与 CL-RM-494935 载 dtaudit 在审计提交与 BSM 生成期间的捕获及 auditpipe 实时侧，故以捕获立题。 |
| V37.5.2.4 | 审计策略的配置粒度 | audit_control 的 flags 六种前缀与四个策略位 | 块面 CL-RM-494936 与 CL-RM-494937 载 audit_control 的 flags 六种前缀与 auditon 四个策略位，故以前缀与策略位立题。 |
| V37.5.2.5 | 合规审计的工程含义 | audit -e 与 -n：留存判据与轮换动作的分离 | 块面 CL-RM-494970 与 CL-RM-494971 载 audit -e 与 -n 的留存轮换分离及 auditreduce 原始二进制输出，故以留存判据与轮换动作的分离立题。 |
| V37.5.3.1 | MAC Framework 的策略插槽 | struct label 的 slot 标识符与入口点向量 | 块面 CL-RM-503470 与 CL-RM-503469 载 struct label 的 slot 分配与解引用，导言述入口点向量为函数侧扩展点，故以两者立题。 |
| V37.5.3.2 | 强制访问控制的模块化 | 一策略一内核模块：抑制相互依赖的封装界限 | 块面 CL-RM-503473 与 CL-RM-503474 载一策略一内核模块以抑制相互依赖且策略特有事项封装于模块，故以完全封装立题。 |
| V37.5.3.3 | 策略组合的优先级 | 所有活动策略批准才通过的权利交集 | 块面 CL-RM-503476 与 CL-RM-503478 载组合算子硬编码并要求所有活动策略批准才通过，故以权利交集立题。 |
| V37.5.3.4 | MAC 与 DAC 的叠加 | 两次否决权：DAC 在前、MAC 增补在后的拒绝路径 | 块面 CL-RM-503480 与 CL-RM-503481 载同一组合模型合并原生 UNIX 访问控制模型与 MAC 模型，故以两次否决权的拒绝路径立题。 |
| V37.5.3.5 | TrustedBSD 的框架来源 | NAI 与 TrustedBSD 项目的 DARPA/SPAWAR 合同实现 | 块面 CL-RM-503483 与 CL-RM-503485 载 Network Associates Laboratories 与 TrustedBSD 项目实现及 DARPA/SPAWAR 合同，故以机构来源立题。 |
| V37.5.4.1 | Capsicum 的能力句柄 | fd 即不可伪造且可委托的权利令牌 | 块面 CL-RM-494874 载能力为不可伪造、可委托、必须出示的权威令牌且文件描述符被改造成能力，故以 fd 即能力立题。 |
| V37.5.4.2 | 能力模式的进程沙箱 | cap_enter 只切断命名空间、不收缩 fd 权利 | 块面 CL-RM-494876 载 cap_enter 进入后只余描述符操作与受限全局状态，导言述其不收缩 fd 权利，故以切断命名空间立题。 |
| V37.5.4.3 | 文件描述符的权利收缩 | CAP_FCNTL 的四个命令位与 CAP_IOCTL 的命令数组 | 块面 CL-RM-494878 与 CL-RM-494879 载 CAP_FCNTL 四个命令位与 CAP_IOCTL 命令数组白名单，故以两命令面立题。 |
| V37.5.4.4 | cap_enter 的边界语义 | shm_open 允许匿名对象而拒绝命名对象 | 块面 CL-RM-494891 载 shm_open 允许匿名对象但不允许命名对象，导言述三族受约束调用，故以匿名与命名对象之别立题。 |
| V37.5.4.5 | 能力模型的应用迁移 | cap_service_open 以具名服务替代全局资源直访 | 块面 CL-RM-494892 载 cap_service_open 以具名服务打开能力替代全局资源直访，故以服务通道立题。 |
| V37.5.5.1 | Jail 的安全设计前提 | jail 无自有内核、运行于宿主内核的共享前提 | 块面 CL-RM-503487 载 jail 无自有内核而运行在宿主内核上，故以共享内核前提立题。 |
| V37.5.5.2 | 越权路径的逐项封堵 | 三类 chroot 逃逸与首层目录追踪的封堵 | 块面 CL-RM-503492 与 CL-RM-503493 载三类 chroot 逃逸与首层目录追踪封堵，故以逐项封堵立题。 |
| V37.5.5.3 | 多租户隔离的可信度 | thin jail 的 NullFS：一份活动副本波及多个 jail | 块面 CL-RM-503533 载 thin jail 的 NullFS 共享基本系统活动副本使缺陷可同时波及多个 jail，故以活动副本立题。 |
| V37.5.5.4 | Jail 与 MAC 的配合 | mac_portacl 的 ACL：协议、端口与 uid/gid 的绑定约束 | 块面 CL-RM-503535 载 mac_portacl 以访问控制列表按协议、端口与 uid/gid 约束显式套接字绑定，故以绑定约束立题。 |
| V37.5.5.5 | 安全边界的审计证据 | ktrace 跟踪 sshd 的 dmp 与 /var/empty 的使用 | 块面 CL-RM-092714 载 Geraghty 用 ktrace 跟踪 sshd 确认 /var/empty 被使用，故以 ktrace 跟踪立题。 |
| V37.5.6.1 | GELI 的加密卷格式 | 元数据居 provider 末扇区以避开 GPT 备份分区表 | 块面 CL-RM-503539 载元数据置于 provider 末扇区以避开 GPT 分区表备份副本，故以末扇区布局立题。 |
| V37.5.6.2 | 密钥派生与主密钥 | 主密钥终生不变与两份独立加密副本 | 块面 CL-RM-503542 载主密钥终生不变且每份元数据最多两份独立加密副本，故以终生不变与两份副本立题。 |
| V37.5.6.3 | 启动解锁的口令链 | boot2 识别 GELI 并提示口令的 BIOS 解锁链 | 块面 CL-RM-503546 载 boot0 载入 gptzfsboot、boot1 转交 boot2、boot2 识别 GELI 并提示口令，故以 BIOS 解锁链立题。 |
| V37.5.6.4 | 磁盘加密的性能损耗 | 数据认证使 4096 字节扇区约 89% 容量可用 | 块面 CL-RM-503547 载 4096 字节扇区配 HMAC/SHA256 时约 89% 容量可用，故以数据认证的容量代价立题。 |
| V37.5.6.5 | 密钥托管的运维负荷 | kill 销毁全部主密钥副本且属单向操作 | 块面 CL-RM-503550 载 kill 销毁全部主密钥副本并强制分离且属单向操作，故以单向销毁立题。 |
| V37.5.7.1 | CHERI 的能力架构 | CHERI 的能力授权：加载、存储与取指均须经能力 | 块面 CL-RM-503555 载明加载、存储与取指三类内存访问均须经能力授权，CL-RM-503553 载 CHERI 扩展常规 ISA 以求细粒度内存保护与可扩展隔离，技术报告 UCAM-CL-TR-941 为出处。 |
| V37.5.7.2 | 指针完整性的硬件基础 | 1 位有效性标签与边界压缩的硬件前提 | 块面 CL-RM-503556 载能力带 1 位有效性标签且由硬件维护，CL-RM-503558 载边界压缩利用地址与边界的冗余，CL-RM-503557 载常规 DRAM 不支持能力标签，故以标签与边界压缩立题。 |
| V37.5.7.3 | 剑桥与 SRI 的研究脉络 | SRI International 与剑桥大学的 CHERI 联合项目 | 块面 CL-RM-503559 载 CHERI 为 SRI International 与剑桥大学的联合项目、自 2010 年起受多项 DARPA 计划资助，CL-RM-503561 致谢 CTSRD、MRC2 等团队，CL-RM-503562 载四要素协同设计。 |
| V37.5.7.4 | 混合能力模式的兼容 | 混合能力系统：放宽纯能力限制以容纳 ambient authority 的既有程序 | 块面 CL-RM-503100 载 2015 年论文自述 CHERI 为混合能力系统以兼容依赖 ambient authority 的程序，CL-RM-503101 载混合 ABI 用于对象内部而跨模块需 ABI wrapper，CL-RM-503102 载 CheriBSD 并存运行两类程序。 |
| V37.5.7.5 | 硬件路线的产业化门槛 | 约 2.4 万个 AArch64 包与 9 千个 CHERI 启用包 | 块面 CL-RM-503104 载已构建约 2.4 万个 AArch64 包与约 9 千个 CHERI 启用包，CL-RM-503103 载残余缺陷少而分散且运行时立即致错、2025 年论文指出仍需改码，CL-RM-503105 载采用取决于多个操作系统。 |
| V37.5.8.1 | CheriBSD 的原型定位 | CheriABI 从兼容层转为默认 ABI | 块面 CL-RM-503108 载 2020 年第二季度状态报告已将 CheriABI 纯能力进程环境从兼容层改为默认 ABI，CL-RM-503106 载 hybrid 与标准二进制经 freebsd64 兼容层运行，CL-RM-503107 载研究制品与产品双重身份。 |
| V37.5.8.2 | Morello 平台的移植 | Morello 与 CHERI-RISC-V 的 QEMU 模拟器开发与移植 | 块面 CL-RM-503112 载平台发布前 CheriBSD 与第三方软件依赖 Morello 与 CHERI-RISC-V 的 QEMU 模拟器开发移植，CL-RM-503111 载能力权限位与能力寄存器访问例程改动耗时最长，CL-RM-503110 载 Digital Security by Design 计划与 Neoverse N1 核心。 |
| V37.5.8.3 | 能力化内核的改造条目 | 能力化内核改造：能力协处理器初始化与标签维护 | 块面 CL-RM-503115 载 2015 年论文列出开机初始化能力协处理器、在虚拟内存操作中维护标签等混合化扩展，CL-RM-503114 载设备驱动含 DRM GPU 框架改用能力，CL-RM-503113 载用户指针注解与能力感知拷贝函数。 |
| V37.5.8.4 | 用户态软件的适配 | ports 与 Poudriere 不支持多 ABI 环境的主要问题 | 块面 CL-RM-503117 载内核支持多 ABI 而 ports 与 Poudriere 不支持多 ABI 环境且在 CHERI 语境下是主要问题，CL-RM-503116 载 CheriABI 与 hybrid 两套包集及浏览器例外，CL-RM-503118 载 autoreconf、cmake、meson、ninja 与 python 支持修改。 |
| V37.5.8.5 | 原型到产品的距离 | 技术接入计划参与方使用的 CheriBSD 发布与包 | 块面 CL-RM-503123 载 CheriBSD 的 release 与包已被技术接入计划（TAP）参与方使用，CL-RM-503120 载采用取决于多个操作系统且 CheriBSD 功能与活跃度领先，CL-RM-503121 载约 2.4 万个 AArch64 包与约 9 千个 CHERI 启用包。 |
| V37.5.9.1 | 安全机制的分层协同 | chroot 之上的 jail 与 capsicum(4) 的混合能力模型 | 块面 CL-RM-503125 载 jail 建在 chroot(2) 概念之上，CL-RM-503127 载 chroot 存在多种逃逸方式，CL-RM-503126 载 capsicum(4) 自述为融合能力与 UNIX 的混合能力系统模型，CL-RM-503124 载 MAC 各策略组合规则。 |
| V37.5.9.2 | 策略冲突的裁决例 | 拒绝优先的 MAC 组合规则与 sysctl 允许清单 | 块面 CL-RM-503128 载 MAC 组合要求所有策略批准否则按优先级报错而构成拒绝优先裁决，CL-RM-503129 载能力模式下约 60 个 sysctl 被显式标记允许，CL-RM-503130 载 cap_rights_limit(2) 收窄为 read/write 并拒绝 fchmod。 |
| V37.5.9.3 | 审计与隔离的接合 | jail 内审计会话状态与 zonename token 的 jail 标识 | 块面 CL-RM-503133 载 jailed 进程不支持 audit 系统调用但审计会话状态下会出现含 jail ID 或名称的 zonename token，CL-RM-503134 载 MAC 标签不在涉及 MAC 决策的记录中被审计，CL-RM-503135 载 auditpipe 队列满时丢弃记录。 |
| V37.5.9.4 | 默认配置的安全基线 | RACCT 默认不编译与 DTrace 挂钩默认编入 GENERIC | 块面 CL-RM-503565 载 9.0 的 RACCT 默认不编译不安装，CL-RM-503566 载 9.2 把 DTrace 挂钩默认编入 GENERIC，CL-RM-503564 载 9.1 把 jail 内挂载 devfs、nullfs 与 ZFS 做成默认关闭的参数，CL-RM-503563 载安装器加固项默认全关。 |
| V37.5.9.5 | 机制演进的路径依赖 | honor_sbrk 兼容开关与依赖 sbrk 区域的旧二进制 | 块面 CL-RM-503570 载 ASLR 保留 honor_sbrk 兼容开关为依赖旧 sbrk 区域的二进制留退路，CL-RM-503569 载 2017 年研究团队承认 Capsicum 收益只对愿意改码的应用作者成立，CL-RM-503568 载能力模式仅放行约六十个 sysctl 参数。 |
| V37.5.10.1 | libcasper 的特权服务拆分 | libcasper 首见于 10.3：Dawidek 实现与 Zaborski 新架构 | 块面 CL-RM-503574 载手册页记 libcasper 首见于 10.3、由 Dawidek 实现并由 Zaborski 完成新架构，CL-RM-503571 载 cap_channel_t 为调用方与服务实例间的通道，CL-RM-503572 载初始化时 fork 未沙箱服务守护进程并以 socket 相连。 |
| V37.5.10.2 | 能力服务的进程分离 | cap_sock 接入 kevent、poll 与 select 事件循环 | 块面 CL-RM-503578 载 cap_sock 暴露底层 socket 供 kevent、poll 与 select 使用，CL-RM-503575 载 cap_wrap 把 unix 域 socket 转为 cap_channel_t，CL-RM-503577 载 nvlh 字段未校验可致堆溢出且方向由沙箱进程指向守护进程。 |
| V37.5.10.3 | 特权操作的最小化 | cap_limit_set 以 nvlist 传入每服务自定限额 | 块面 CL-RM-503581 载 cap_limit_set 以 nvlist 传入每服务自定限额，CL-RM-503580 载 libcasper(3) 枚举基本系统服务清单并按功能切分而非提供通用代理，CL-RM-503579 载 cap_netdb 最初只实现 cap_getprotobyname 一个函数。 |
| V37.5.10.4 | 沙箱服务的接口约定 | 无能力模式内核上 caph_enter 的优雅降级 | 块面 CL-RM-503584 载 caph_enter 等在未编译能力模式的内核上返回成功以实现优雅降级，CL-RM-503583 载 capsicum_helpers 以内联函数收拢重复代码，CL-RM-503585 载 fileargs 以类似 open(2) 的接口提供命令行文件描述符。 |
| V37.5.10.5 | 库设计的兼容约束 | cap_init 单线程上下文与可重入而非线程安全的函数 | 块面 CL-RM-503586 载 cap_init 必须在单线程上下文调用而其余函数可重入但非线程安全，CL-RM-503587 载 cap_service_open 必须借助 cap_init 通道打开具名服务，CL-RM-503588 载 Capsicum 扩展而非替换 UNIX API，CL-RM-503589 载 fileargs 在 2018 年仍标为实验性。 |
| V37.5.11.1 | 9.x 系列的版本定位 | 9.0 公告自述的 stable/9 首版定位 | 块面 CL-RM-503590 载 9.0 公告自述为 stable/9 首个版本、改进自 stable/8 并加入许多新特性，CL-RM-503591 载 9.0 详细发布说明以 8.2-RELEASE 为比较基线，CL-RM-503592 载 9.3 发布说明沿用同一模板。 |
| V37.5.11.2 | 9.x 周期的工程语境 | auditdistd 的 TLS 与 Capsicum 接入构建 | 块面 CL-RM-503596 载 Watson 宣布 auditdistd 接入构建并使用 TLS 与 Capsicum，CL-RM-503594 载 9.3 把 Xen 硬件辅助虚拟化做成可加载模块 xenhvm.ko，CL-RM-503593 载 9.2 把 virtio 驱动加入 GENERIC，CL-RM-503595 载 9.0 内核加入两个 Capsicum 选项。 |
| V37.5.11.3 | 安全特性的落地节奏 | 9.0 发布说明把 Capsicum 列为首要亮点 | 块面 CL-RM-503597 载 9.0 发布说明将 Capsicum 列为首要亮点并随内核进入稳定线，CL-RM-503599 载 9.3 默认关闭硬件随机数生成器，CL-RM-503598 载 9.0 发布说明公告一节列出自上一版本以来修复的安全公告。 |
| V37.5.11.4 | 内核子系统的整合度 | hhook 与 khelp：pfil 泛化而来的通用内核钩子点 | 块面 CL-RM-503179 载 hhook 与 khelp 两个 KPI 把 pfil 框架泛化为通用内核钩子点并保持 ABI 允许运行期扩展，CL-RM-503183 载 2014 年集群内试验 Jenkins 与 bhyve 持续集成并测试 Kyua，CL-RM-503182 载访谈自述 BSD 代码并非带测试写成。 |
| V37.5.11.5 | 系列总览的史料基础 | 9.2 发布说明亮点条目后附的 SVN 修订号 | 块面 CL-RM-503186 载 9.2-RELEASE 发布说明亮点条目后附 SVN 修订号、条目可回溯到具体提交，CL-RM-503184 载 9.0 详细发布说明自述为 9.0-STABLE 开发线上基本系统变更的摘要。 |

## 二、保留旧题（KEEP）

| 小节 | 旧题 | 理由 |
| ---- | ---- | ---- |

## 三、披露（分布项，不凌驾语义）

- 题长（词数口径：CJK 每字 1、英文词每个 1，标点数字空格不计）：9—23，均值 14.7
- 8—12 字 10/55（18.2%）；≥15 字 29/55（52.7%）；冒号副题 13/55；含“的” 39/55（70.9%）
