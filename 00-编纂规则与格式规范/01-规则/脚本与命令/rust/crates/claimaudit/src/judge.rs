//! T301 落位精判引擎（六维五态）v1：机器预核。
//!
//! 口径来源：`specs/008-claim-doubt-evidence-base/quality-rubric.md` v2.2（2026-12-21）与
//! `criteria_dict`（`criteria_v0_20261206`）。本引擎按 §5.4 承担“机判预核”部分：
//! FR-017／NFR-011 v3.2 单评口径——`reviewer_a` 记机判预核，`reviewer_b` 记
//! `single-review-<日期>`；关键批（首次／判据变更／抽检不合格）由主会话安排双人复核。
//!
//! 候选集（卷为不可分单元，本组只判本组卷）：
//!   1) v0 已归卷：`slot_assignment.verdict='NEEDS_COMPLETION'` 且卷属本组；
//!   2) v0 候选池：`verdict='UNDECIDED'` 且文本命中本组卷强特征词者。
//!
//! 未命中本组卷的候选不写行，留在主表待其归属组处理（不越组写）。
//!
//! 六维（整数 1—5）：T 主题／E 证据／A 准确／F 格式（五字段完整）／
//! P 溯源／L 可填充（唯一子节）。Q20 = 5T+5E+3A+3F+2P+2L（满分 100）。
//! 五态守序链：REJECTED > QUALIFIED > NEEDS_EVIDENCE > UNDECIDED > NEEDS_COMPLETION。
//! U-02（ykla 2026-12-06 定）：完整五字段方可 QUALIFIED；缺字段落补全队列。

use anyhow::{Context, Result, bail};
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet};
use std::path::{Path, PathBuf};

use crate::duck;

pub const JUDGE_VER: &str = "claimaudit-0.3.0-judge-v2";
pub const CRITERIA_VER: &str = "criteria_v0_20261206";
pub const TARGET_SET_VER: &str = "target_set_v0_20261206";

/// 卷强特征词词典（按 domain_group 分组累积：g2 七卷、g10 八卷）。
/// w 为匹配权重：专名 ≥0.8，领域词 0.4—0.6；低于 `ROUTE_MIN_W` 不入路由。
/// 未列入的卷不能路由 UNDECIDED 候选池（`load_candidates` 会 bail），
/// 新增组须先补本卷词条；同词面跨组重叠由 008-12 合并复平衡（U-05）。
pub(crate) const VOL_KW: &[(u32, &str, f64)] = &[
    // V15 CSRG 组织、档案、教育与学术扩散
    (15, "csrg", 0.95),
    (15, "berkeley", 0.80),
    (15, "伯克利", 0.75),
    (15, "档案", 0.45),
    (15, "学术扩散", 0.55),
    // V18 Linux
    (18, "linux", 0.90),
    (18, "torvalds", 0.95),
    (18, "kernel", 0.70),
    (18, "minix", 0.60),
    (18, "gpl", 0.60),
    (18, "内核", 0.55),
    // V27 BSD 大分裂
    (27, "freebsd", 0.90),
    (27, "netbsd", 0.90),
    (27, "openbsd", 0.90),
    (27, "386bsd", 0.90),
    // 2026-12-21 ykla 批准：V27 分立主题窄路由——v0 已归卷二次路由只取分立词，BSD-OS 通用词不二次路由
    (27, "分裂", 0.60),
    (27, "fork", 0.55),
    // V28 分裂前人物志
    (28, "ritchie", 0.75),
    (28, "thompson", 0.75),
    (28, "mckusick", 0.75),
    (28, "人物", 0.55),
    (28, "csrg", 0.80),
    (28, "berkeley", 0.75),
    // V29 文化、社会与哲学
    (29, "文化", 0.55),
    (29, "哲学", 0.55),
    (29, "社会", 0.50),
    (29, "许可", 0.50),
    (29, "共同体", 0.50),
    // V31 技术专题史
    (31, "技术", 0.45),
    (31, "内核", 0.55),
    (31, "网络", 0.50),
    (31, "文件系统", 0.55),
    (31, "虚拟内存", 0.55),
    (31, "驱动", 0.50),
    // V63 BSD-Linux 关系史
    (63, "bsd/linux", 0.95),
    (63, "bsd-linux", 0.95),
    (63, "关系", 0.45),
    // ===== domain_group=10（008-10）：V14／V24／V26／V39／V42／V52／V61／V73 =====
    // V14 CSRG 后期发行、可移植性与源码独立化（1983—1992）
    (14, "csrg", 0.95),
    (14, "4.3bsd", 0.85),
    (14, "tahoe", 0.85),
    (14, "reno", 0.80),
    (14, "berkeley", 0.80),
    (14, "mckusick", 0.85),
    (14, "karels", 0.85),
    (14, "可移植", 0.50), // 泛词：POSIX 可移植性伪命中，降至阈值下
    (14, "源码独立", 0.80),
    // V24 4.4BSD 系列与源码独立：从 Alpha、Encumbered 到 Lite（1992—1995）
    (24, "4.4bsd", 0.95),
    (24, "4.4bsd-lite", 0.95),
    (24, "lite", 0.55),
    (24, "encumbered", 0.85),
    (24, "alpha", 0.55),
    (24, "csrg", 0.80),
    // V26 BSD 的早期变种与商业授权源流（1982—1995）
    (26, "bsdi", 0.90),
    (26, "bsd/os", 0.90),
    (26, "sunos", 0.80),
    (26, "ultrix", 0.85),
    (26, "osf/1", 0.85),
    (26, "mt xinu", 0.85),
    (26, "pc/ix", 0.80),
    (26, "venix", 0.80),
    (26, "商业授权", 0.80),
    (26, "变种", 0.65),
    // V39 FreeBSD 文化、社会与哲学（1993—2026）
    (39, "freebsd", 0.85),
    (39, "文化", 0.60),
    (39, "哲学", 0.60),
    (39, "社区", 0.55),
    (39, "共同体", 0.55),
    // V42 NetBSD 人物：可移植路线的参与者（1993—2026）
    (42, "netbsd", 0.90),
    (42, "人物", 0.65),
    (42, "matthew green", 0.90),
    (42, "christos zoulas", 0.90),
    (42, "charles hannum", 0.90),
    (42, "jason thornton", 0.90),
    // V52 FreeBSD／NetBSD／OpenBSD／DragonFly 技术发展横向比较（1993—2026）
    (52, "dragonfly", 0.90),
    (52, "横向", 0.55), // 泛词：鼠标/打印边距等伪命中，降至阈值下
    (52, "比较", 0.55),
    (52, "freebsd", 0.78),
    (52, "netbsd", 0.78),
    (52, "openbsd", 0.78),
    // V61 BSD 分支的安全工程：防线、漏洞与响应（1988—2026）
    (61, "openssh", 0.90),
    (61, "cve", 0.90),
    (61, "安全工程", 0.88),
    (61, "漏洞", 0.75),
    (61, "安全", 0.50), // 泛词：SMP/MP 安全等伪命中，降至阈值下
    (61, "exploit", 0.65),
    // V73 BSD 史学史：书写、记忆与争议（1980—2026）
    (73, "史学史", 0.95),
    (73, "编史", 0.85),
    (73, "史学", 0.75),
    (73, "记忆", 0.55),
    (73, "争议", 0.55),
    // ===== dg9（008-9 试点词表，2026-12-06 由引擎所有者并入）=====
    // V9 通往西部的帝国之路：从贝克莱到伯克利
    (9, "berkeley", 0.80),
    (9, "伯克利", 0.75),
    // V19 UNIX 战争：阵营、联盟与体系整合
    (19, "unix international", 0.90),
    (19, "osf", 0.85),
    (19, "unix wars", 0.85),
    (19, "unix 战争", 0.85),
    // V40 NetBSD 操作系统历史（v0 已归卷为主，此处兜底）
    (40, "netbsd", 0.90),
    // V45 OpenBSD 技术专题史
    (45, "openbsd", 0.90),
    // V67 自由／开源软件共同体的会议网络
    (67, "usenix", 0.90),
    (67, "conference", 0.60),
    (67, "会议", 0.55),
    // V70 BSD 会者定离的六十年
    (70, "bsdcon", 0.90),
    (70, "bsd conference", 0.90),
    // V72 BSD 法律实务：版权、专利、商标与诉讼
    (72, "copyright", 0.80),
    (72, "版权", 0.80),
    (72, "patent", 0.80),
    (72, "专利", 0.80),
    (72, "trademark", 0.80),
    (72, "商标", 0.80),
    (72, "lawsuit", 0.80),
    (72, "诉讼", 0.80),
    // ===== domain_group=6（008-6）：V02／V12／V17／V36／V51／V53／V54／V74 =====
    // V02 UNIX 的制度条件：法律与政策（1789—2026）——避与 V72 版权/专利/诉讼撞，取反垄断政策面
    (2, "同意令", 0.85),
    (2, "反垄断", 0.85),
    (2, "出口管制", 0.85),
    (2, "知识产权", 0.55),
    (2, "判例", 0.60),
    // V12 BSD 伊始与早期发行（1973—1981）
    (12, "1bsd", 0.90),
    (12, "2bsd", 0.90),
    (12, "3bsd", 0.90),
    (12, "bill joy", 0.85),
    // 不设裸 "joy"（0.65）：LIKE '%joy%' 会命中 Joyner／Joyce／enjoy／joystick／Joyent
    // 等姓氏与普通词，实测 V-012 177 条候选 159 条误路由（2026-12-07 g6-b005）。
    // V17 Minix 的世界（1987—1991）——minix 权重高于 V18 的 0.60，归本卷；torvalds 让 V18
    (17, "minix", 0.90),
    (17, "tanenbaum", 0.90),
    (17, "helsinki", 0.85),
    (17, "赫尔辛基", 0.85),
    (17, "芬兰", 0.70),
    // V36 从大教堂到集市：FreeBSD 历史（1993—2026）——freebsd 与 V27 同权，v0 已归卷为主，此处兜底
    (36, "freebsd", 0.90),
    (36, "jordan hubbard", 0.90),
    (36, "core team", 0.80),
    (36, "committer", 0.70),
    // V51 DragonFly BSD 文化、社会与哲学
    (51, "dragonfly", 0.90),
    (51, "dillon", 0.85),
    // V53 四系横向比较（文化、社会与哲学）
    (53, "横向比较", 0.85),
    (53, "四系", 0.75),
    // V54 BSD 社区与相关领域人物志
    (54, "人物志", 0.80),
    (54, "社区人物", 0.70),
    // V74 BSD 史学理论：认识、解释与反思（1980—2026）
    (74, "史学理论", 0.85),
    (74, "认识论", 0.85),
    (74, "史学史", 0.60),
    // ===== domain_group=3（008-3）：V8／V10／V16／V21／V22／V56／V64 =====
    // V8 UNIX 技术专题史（1969—1989）
    (8, "unix", 0.50),
    (8, "v6", 0.80),
    (8, "v7", 0.80),
    (8, "pdp-11", 0.85),
    (8, "research unix", 0.90),
    (8, "贝尔实验室", 0.75),
    (8, "管道", 0.55),
    (8, "troff", 0.80),
    // V10 ARPA／DARPA 与计算机研究制度（1957—2026）
    (10, "arpa", 0.90),
    (10, "darpa", 0.90),
    (10, "ipto", 0.90),
    (10, "licklider", 0.90),
    (10, "研究合同", 0.60),
    (10, "资助", 0.50),
    // V16 GNU 与自由软件运动（1970—2026）
    (16, "gnu", 0.95),
    (16, "stallman", 0.95),
    (16, "fsf", 0.90),
    (16, "gpl", 0.80),
    (16, "copyleft", 0.85),
    (16, "emacs", 0.85),
    (16, "gcc", 0.85),
    (16, "bash", 0.80),
    (16, "hurd", 0.85),
    (16, "自由软件", 0.80),
    (16, "四项自由", 0.85),
    // V21 386BSD：BSD UNIX 的现代化与分水岭（1991—2016）
    (21, "386bsd", 0.95),
    (21, "jolitz", 0.95),
    (21, "net/2", 0.90),
    (21, "patchkit", 0.90),
    (21, "release 2.0", 0.85),
    // V22 法律危机：USL 诉 BSDi 与发行冻结（1992—1994）
    // 不设裸 CJK 短词：CJK 特征词走子串匹配（无词边界可依），`冻结` 会命中
    // 「系统冻结」「发行冻结」「pkgsrc freeze」等全部技术性冻结，`和解`／`诉讼`
    // 同样跨卷泛用。实测 2026-12-25 w2g6-b001—b005：V-022 候选 2,964 条判
    // REJECTED 2,698 条（85.5%—100%），误路由几乎全由此三条引起。
    // 只留 ≥2 词专名或复合词。
    (22, "usl", 0.90),
    (22, "bsdi", 0.90),
    (22, "lawsuit", 0.85),
    (22, "novell", 0.75),
    (22, "regents", 0.80),
    (22, "injunction", 0.80),
    (22, "debevoise", 0.85),
    (22, "usl v. bsdi", 0.95),
    (22, "usl vs bsdi", 0.95),
    (22, "发行冻结", 0.80),
    (22, "初步禁令", 0.80),
    (22, "商业秘密", 0.70),
    // V56 BSD 技术的扩散与商业化（1975—2026）
    (56, "商业化", 0.60),
    (56, "licensee", 0.75),
    (56, "sunos", 0.80),
    (56, "bsd/os", 0.80),
    (56, "扩散", 0.50),
    // V64 BSD 分支的治理制度（1993—2026）
    (64, "core team", 0.85),
    (64, "committer", 0.75),
    (64, "治理", 0.55),
    (64, "章程", 0.65),
    (64, "选举", 0.60),
    (64, "bylaws", 0.80),
    (64, "governance", 0.75),
    // ===== domain_group=4（008-4）：V20／V30／V44／V47／V48／V66／V75 =====
    // V20 商业 UNIX 市场与标准化（1984—1998）
    (20, "system v", 0.80),
    (20, "svr4", 0.85),
    (20, "posix", 0.75),
    (20, "x/open", 0.80),
    (20, "unix international", 0.90),
    (20, "osf", 0.70),
    (20, "solaris", 0.70),
    (20, "sunos", 0.60),
    (20, "hp-ux", 0.80),
    (20, "aix", 0.80),
    (20, "irix", 0.80),
    (20, "商业 unix", 0.85),
    (20, "标准化", 0.55),
    // V30 BSD UNIX 学术史：CSRG 时代的研究文献与史学（1974—1995）
    (30, "csrg", 0.90),
    (30, "berkeley", 0.75),
    (30, "伯克利", 0.75),
    (30, "usenix", 0.70),
    (30, "4.3bsd", 0.85),
    (30, "4.4bsd", 0.85),
    (30, "学术", 0.50),
    (30, "研究文献", 0.60),
    (30, "论文", 0.45),
    // V44 OpenBSD 操作系统的历史（1995—2026）
    (44, "openbsd", 0.95),
    (44, "deraadt", 0.90),
    (44, "de raadt", 0.90),
    (44, "openbgpd", 0.85),
    (44, "openospfd", 0.85),
    (44, "pf.conf", 0.80),
    (44, "pf 规则", 0.70),
    (44, "ssh", 0.55),
    (44, "caldera", 0.70),
    // V47 OpenBSD 文化、社会与哲学（1995—2026）
    (47, "openbsd", 0.80),
    (47, "deraadt", 0.75),
    (47, "文化", 0.55),
    (47, "哲学", 0.60),
    (47, "社区", 0.50),
    (47, "邮件列表", 0.55),
    (47, "礼法", 0.65),
    (47, "hackathon", 0.70),
    // V48 DragonFly BSD 操作系统的历史（2003—2026）
    (48, "dragonfly", 0.95),
    (48, "dillon", 0.90),
    (48, "hammer", 0.85),
    (48, "lwkt", 0.90),
    (48, "vkernel", 0.90),
    (48, "dports", 0.80),
    // V66 BSD 社区的世界化：区域史（1980—2026）
    (66, "区域史", 0.70),
    (66, "世界化", 0.70),
    (66, "全球化", 0.60),
    (66, "社区", 0.55),
    (66, "日本", 0.55),
    (66, "俄罗斯", 0.55),
    (66, "中国", 0.50),
    (66, "巴西", 0.55),
    (66, "欧洲", 0.50),
    (66, "jkug", 0.80),
    // V75 BSD 史学：史料、方法与全球社区综合（1980—2026）
    (75, "史学", 0.85),
    (75, "方法论", 0.80),
    (75, "史料", 0.55),
    (75, "考据", 0.70),
    (75, "口述", 0.60),
    (75, "档案", 0.45),
    (75, "文献综述", 0.70),
    (75, "historiography", 0.85),
    // ===== domain_group=5（008-5）：V01／V04／V13／V25／V35／V50／V65／V68 =====
    // V01 自由与必然：从图灵机到 UNIX（1830s—1989）——可计算性/形式化前史
    (1, "图灵机", 0.85),
    (1, "可计算性", 0.85),
    (1, "哥德尔", 0.80),
    (1, "丘奇", 0.80),
    (1, "停机问题", 0.80),
    (1, "可判定性", 0.75),
    (1, "递归函数", 0.70),
    (1, "图灵", 0.70),
    (1, "eniac", 0.70),
    (1, "冯·诺依曼", 0.65),
    (1, "形式化", 0.60),
    // V04 UNIX 人物志：创造者、维护者与记录者（1962—1990）
    (4, "人物志", 0.75),
    (4, "mckusick", 0.70),
    (4, "麦库西克", 0.75),
    (4, "fabry", 0.65),
    // V13 从 4.1BSD 到 4.3BSD 的 CSRG 时代（1981—1986）
    (13, "csrg", 0.85),
    (13, "4.1bsd", 0.90),
    (13, "4.2bsd", 0.90),
    (13, "4.3bsd", 0.85),
    (13, "bostic", 0.70),
    (13, "tahoe", 0.70),
    // V25 4.4BSD-Lite2 与伯克利谢幕（1994—2005）
    (25, "4.4bsd-lite2", 0.90),
    (25, "lite2", 0.85),
    (25, "4.4bsd", 0.75),
    (25, "bsdi", 0.70),
    (25, "regents", 0.65),
    (25, "usl", 0.65),
    (25, "novell", 0.60),
    (25, "谢幕", 0.65),
    // V35 Linux 时代 BSD 与 UNIX 技术的归名（1991—2026）
    (35, "技术归名", 0.75),
    (35, "技术归属", 0.70),
    (35, "归名", 0.70),
    (35, "归名争议", 0.70),
    (35, "归功", 0.65),
    (35, "attribution", 0.65),
    (35, "attributed", 0.60),
    // V50 DragonFly BSD 人物志：小社区的成员与记录（2003—2026）
    (50, "dragonfly", 0.95),
    (50, "matthew dillon", 0.90),
    (50, "dillon", 0.85),
    (50, "hammer", 0.75),
    (50, "dports", 0.70),
    // V65 BSD 治理制度比较（1993—2026）
    (65, "治理", 0.70),
    (65, "governance", 0.75),
    (65, "bylaws", 0.80),
    (65, "章程", 0.70),
    (65, "core team", 0.80),
    (65, "committer", 0.65),
    (65, "行为准则", 0.75),
    (65, "code of conduct", 0.75),
    (65, "贡献者协议", 0.70),
    // V68 编程之夏：参与史、选拔机制与实习（2005—2026）
    (68, "gsoc", 0.95),
    (68, "编程之夏", 0.95),
    (68, "谷歌编程之夏", 0.90),
    (68, "google summer", 0.90),
    (68, "summer of code", 0.90),
    // ===== domain_group=1（008-11）：V05／V34／V37／V43／V46／V49／V55 =====
    // V05 UNIX 软件工程、哲学、叙事记忆与系统再思考（1969—1989）
    (5, "软件工程", 0.75),
    (5, "软件危机", 0.85),
    (5, "结构化编程", 0.80),
    (5, "叙事记忆", 0.80),
    (5, "unix 哲学", 0.80),
    (5, "sccs", 0.75),
    (5, "编程环境", 0.70),
    (5, "设计哲学", 0.70),
    (5, "软件工具", 0.65),
    // V34 GNU／Linux 与 BSD：来源、参照与判定（1987—2026）——linux／gnu 权重低于 V18／V16
    (34, "gnu/linux", 0.95),
    (34, "glibc", 0.90),
    (34, "systemd", 0.80),
    (34, "发行版", 0.75),
    (34, "debian", 0.75),
    (34, "posix", 0.75),
    (34, "开源", 0.60),
    (34, "linux", 0.55),
    (34, "gnu", 0.55),
    // V37 FreeBSD 技术专题史（1993—2026）
    (37, "freebsd", 0.95),
    (37, "bhyve", 0.90),
    (37, "capsicum", 0.90),
    (37, "jail", 0.85),
    (37, "geom", 0.85),
    (37, "kse", 0.85),
    (37, "devfs", 0.80),
    (37, "dtrace", 0.75),
    (37, "vfs", 0.75),
    (37, "内核模块", 0.70),
    (37, "网络栈", 0.70),
    (37, "调度器", 0.65),
    // V43 NetBSD 文化、社会与哲学：可移植项目的观念与惯例
    (43, "netbsd", 0.95),
    (43, "pkgsrc", 0.90),
    (43, "跨平台", 0.80),
    (43, "慈善", 0.80),
    (43, "多平台", 0.75),
    (43, "代码整洁", 0.75),
    (43, "学术传统", 0.70),
    (43, "基金会", 0.65),
    (43, "治理", 0.60),
    (43, "社区", 0.55),
    (43, "可移植", 0.55),
    // V46 OpenBSD 人物志：安全路线的维护者（1995—2026）
    (46, "openbsd", 0.95),
    (46, "deraadt", 0.90),
    (46, "pledge", 0.90),
    (46, "unveil", 0.90),
    (46, "provos", 0.85),
    (46, "espie", 0.80),
    (46, "tedu", 0.80),
    (46, "维护者", 0.55),
    // V49 DragonFly BSD 技术专题史（2003—2026）
    (49, "dragonfly", 0.95),
    (49, "hammer2", 0.95),
    (49, "lwkt", 0.95),
    (49, "vkernel", 0.95),
    (49, "轻量内核线程", 0.95),
    (49, "hammer", 0.90),
    (49, "虚拟内核", 0.90),
    (49, "dsched", 0.90),
    (49, "消息传递", 0.75),
    (49, "dillon", 0.70),
    // V55 当代 BSD 学术史：分裂后诸系的研究文献与史学（1993—2026）
    (55, "史学史", 0.90),
    (55, "historiography", 0.90),
    (55, "学术史", 0.85),
    (55, "口述史", 0.85),
    (55, "史料学", 0.85),
    (55, "研究文献", 0.80),
    (55, "二手文献", 0.80),
    (55, "学位论文", 0.75),
    (55, "peer review", 0.70),
    (55, "同行评议", 0.70),
    (55, "档案", 0.55),
    // ===== Wave 2 补全：16 个缺词条卷（2026-12-21 开工前清障） =====
    // V03 UNIX 的物质条件：机器、产业与机时
    (3, "pdp-11", 0.85),
    (3, "pdp11", 0.85),
    (3, "机时", 0.80),
    (3, "计算机产业", 0.80),
    (3, "产业", 0.60),
    // V06 UNIX 共同体、传播与教学
    (6, "教学", 0.75),
    (6, "课程", 0.65),
    (6, "unix 共同体", 0.85),
    (6, "传播", 0.60),
    // V07 UNIX 学术史
    (7, "学术史", 0.85),
    (7, "研究文献", 0.75),
    (7, "史学史", 0.85),
    (7, "unix v7", 0.80),
    (7, "unix v6", 0.80),
    // V11 DARPA 的资助机制与史料
    (11, "darpa", 0.95),
    (11, "arpa", 0.90),
    (11, "ipto", 0.90),
    (11, "资助", 0.70),
    (11, "拨款", 0.70),
    // V23 USL v. BSDi 的和解——不设裸 `和解`：CJK 子串匹配会跨卷命中
    // 「和解」以外的通用词面（2026-12-25 w2g6 实测），只留专名与复合词。
    (23, "usl", 0.90),
    (23, "settlement", 0.80),
    (23, "usl v. bsdi", 0.95),
    (23, "和解协议", 0.80),
    (23, "协议条款", 0.65),
    // V32 开源运动
    (32, "开源", 0.85),
    (32, "open source", 0.90),
    (32, "osi", 0.80),
    (32, "开源倡议", 0.90),
    (32, "esr", 0.75),
    // V33 开源运动对自由软件运动的遮蔽
    (33, "自由软件", 0.80),
    (33, "fsf", 0.85),
    (33, "stallman", 0.85),
    (33, "文化挪用", 0.85),
    (33, "gnu", 0.70),
    // V38 FreeBSD 人物志
    (38, "committer", 0.90),
    (38, "core team", 0.90),
    (38, "人物志", 0.80),
    (38, "维护者", 0.65),
    (38, "提交者", 0.75),
    // V41 NetBSD 技术专题史
    (41, "pkgsrc", 0.90),
    (41, "rump", 0.85),
    (41, "netbsd 技术", 0.90),
    (41, "sysinst", 0.80),
    (41, "netbsd", 0.70),
    // V57 BSD 的衍生与分叉
    (57, "分叉", 0.80),
    (57, "fork", 0.70),
    (57, "衍生", 0.60),
    (57, "派生", 0.65),
    (57, "分支", 0.60),
    // V58 macOS 历史
    (58, "macos", 0.95),
    (58, "mac os x", 0.95),
    (58, "darwin", 0.90),
    (58, "apple", 0.70),
    (58, "unix 认证", 0.85),
    // V59 BSD 许可证与法律
    (59, "许可证", 0.80),
    (59, "license", 0.85),
    (59, "版权", 0.60),
    (59, "bsd license", 0.90),
    (59, "法律", 0.60),
    // V60 BSD 软件作品史
    (60, "软件作品", 0.90),
    (60, "源码", 0.60),
    (60, "bsd 软件", 0.80),
    (60, "发行版", 0.60),
    (60, "代码史", 0.85),
    // V62 BSD 合规、标准与供应链
    (62, "合规", 0.85),
    (62, "供应链", 0.90),
    (62, "spdx", 0.90),
    (62, "compliance", 0.85),
    (62, "标准", 0.60),
    // V69 BSD 的传播载体与公众记忆
    (69, "公众记忆", 0.90),
    (69, "传播", 0.65),
    (69, "教材", 0.80),
    (69, "媒体", 0.60),
    (69, "记忆", 0.60),
    // V71 BSD 的隐性遗产与不可见性
    (71, "隐性遗产", 0.90),
    (71, "不可见", 0.85),
    (71, "遗产", 0.60),
    (71, "invisible", 0.85),
    (71, "invisibility", 0.85),
];

/// 路由下限：UNDECIDED 候选命中权重低于此值不入本组候选（留待归属组）。
const ROUTE_MIN_W: f64 = 0.60;

/// 子节标题二元组停用字（避免“的／与／年”等泛字造成假匹配）。
const BIGRAM_STOP: &str =
    "的了与和及或在从到为是有无之其这那不很也都就而年月日了着过地得所把被让给对向由以便等个";

/// `judge` 运行参数。
/// 表名后缀约定：`w2g{N}` → `{base}_w2g{N}`（Wave 2）；纯数字 → `{base}_g{N}`（旧组兼容）。
pub fn tbl(base: &str, suffix: &str) -> String {
    if let Some(rest) = suffix.strip_prefix("w2g") {
        format!("{base}_w2g{rest}")
    } else {
        format!("{base}_g{suffix}")
    }
}

pub struct JudgeCfg {
    pub root: PathBuf,
    pub group: u32,
    pub wave2: bool,
    pub batch: String,
    pub limit: usize,
    pub out_db: PathBuf,
    pub audit_db: PathBuf,
    pub claim_db: PathBuf,
    pub apply: bool,
    pub sample: usize,
    /// 组表后缀（缺省同 group；任务组号与 domain_group 号不同时显式指定）
    pub table_suffix: String,
    /// 显式候选快照路径；缺省自动探测 `script/_claimaudit_snapshots/<suffix>.duckdb`
    pub snapshot: Option<PathBuf>,
    /// 禁用候选快照，强制实时归卷 SQL
    pub no_snapshot: bool,
}

/// 候选快照构建参数（T301 加速，2026-12-21 010 批决策 D-W2-04）。
pub struct SnapshotCfg {
    pub root: PathBuf,
    pub group: u32,
    pub wave2: bool,
    pub out: PathBuf,
    pub audit_db: PathBuf,
    pub claim_db: PathBuf,
    pub apply: bool,
}

/// 候选快照默认落点：`script/_claimaudit_snapshots/<表后缀>.duckdb`（可再生临时缓存）。
pub fn default_snapshot_path(root: &Path, table_suffix: &str) -> PathBuf {
    root.join("script")
        .join("_claimaudit_snapshots")
        .join(format!("{table_suffix}.duckdb"))
}

/// 单条判定结果。
struct Scored {
    claim_id: String,
    target_uid: String,
    vol: u32,
    match_score: f64,
    t: i32,
    e: i32,
    a: i32,
    f: i32,
    p: i32,
    l: i32,
    verdict: &'static str,
    reason_code: Option<&'static str>,
}

/// 一行的特征（由 SQL 聚合）。
struct Feat {
    claim_id: String,
    cur_uid: String,
    v0_verdict: String,
    claim_text: String,
    claim_type: String,
    evidence_level: String,
    status: String,
    time_start: Option<String>,
    date_display: Option<String>,
    controversy_id: Option<String>,
    quality_note: Option<String>,
    strength: i32, // 3 strong / 2 moderate / 1 weak / 0 none
    has_quote: bool,
    has_key: bool,
    has_hash: bool,
    first_hand: bool,
    has_title: bool,
    has_author: bool,
    has_anchor: bool,
}

pub fn run(cfg: &JudgeCfg) -> Result<()> {
    let (vols, vol_titles) = load_group_vols(&cfg.root, cfg.group, cfg.wave2)?;
    if vols.is_empty() {
        bail!("卷域划分中找不到 group={}", cfg.group);
    }
    eprintln!(
        "[judge] group={} 卷={:?} batch={} mode={}",
        cfg.group,
        vols,
        cfg.batch,
        if cfg.apply { "apply" } else { "dry-run" }
    );

    // 子节索引（本组卷的 active subsec，按 path 首段取卷）
    let subsecs = load_subsecs(&cfg.audit_db, &vols)?;
    let subsec_index = build_subsec_index(&subsecs);
    eprintln!(
        "[judge] 子节索引：{} 卷 / {} 子节",
        subsec_index.len(),
        subsecs.len()
    );

    // 候选取数：优先使用候选快照（一次归卷、逐批复用）；无快照回退实时归卷 SQL。
    let default_snap = default_snapshot_path(&cfg.root, &cfg.table_suffix);
    let snapshot_path = if cfg.no_snapshot {
        None
    } else if let Some(p) = &cfg.snapshot {
        if !p.is_file() {
            bail!(
                "候选快照不存在：{}；先跑 `claimaudit snapshot --wave2 --group {} --apply` 或改用 --no-snapshot",
                p.display(),
                cfg.group
            );
        }
        Some(p.clone())
    } else if default_snap.is_file() {
        Some(default_snap.clone())
    } else {
        eprintln!(
            "[judge] 未发现候选快照（{}）；回退实时归卷 SQL（可先跑 claimaudit snapshot --wave2 --group {} --apply 建快照）",
            default_snap.display(),
            cfg.group
        );
        None
    };
    let rows = match snapshot_path {
        Some(p) => {
            eprintln!("[judge] 使用候选快照：{}", p.display());
            load_candidates_from_snapshot(cfg, &p)?
        }
        None => load_candidates(cfg, &vols)?,
    };
    let total = rows.len();
    eprintln!("[judge] 候选 claim={total}（limit={}）", cfg.limit);

    // 断点续跑：读输出库已判 claim
    let done = if cfg.apply {
        load_done(&cfg.out_db, &cfg.table_suffix)?
    } else {
        HashSet::new()
    };
    if !done.is_empty() {
        eprintln!("[judge] 输出库已有 {} 条，跳过（续跑）", done.len());
    }

    // 逐条评分
    let mut scored: Vec<Scored> = Vec::with_capacity(total);
    let mut dist: BTreeMap<&str, u64> = BTreeMap::new();
    let mut per_vol: BTreeMap<u32, u64> = BTreeMap::new();
    let mut origin: BTreeMap<String, u64> = BTreeMap::new();
    let mut seen: HashSet<String> = HashSet::new();
    for row in &rows {
        let feat = parse_feat(row)?;
        if !seen.insert(feat.claim_id.clone()) || done.contains(&feat.claim_id) {
            continue;
        }
        let Some(s) = score_one(&feat, &vols, &vol_titles, &subsec_index) else {
            continue; // 不入本组（未达路由阈值）
        };
        *origin.entry(feat.v0_verdict.clone()).or_default() += 1;
        *dist.entry(s.verdict).or_default() += 1;
        *per_vol.entry(s.vol).or_default() += 1;
        scored.push(s);
        if scored.len() >= cfg.limit {
            break;
        }
    }

    eprintln!("[judge] 本轮判定 {} 条", scored.len());
    for (o, n) in &origin {
        eprintln!("  来源 {o}: {n}");
    }
    for (v, n) in &dist {
        eprintln!("  五态 {v}: {n}");
    }
    for (v, n) in &per_vol {
        let title = vol_titles.get(v).map(String::as_str).unwrap_or("");
        eprintln!("  卷 {v}（{title}）: {n}");
    }
    // 抽样留痕：逐条打印六维与五态，供人工复核口径（不影响写库）。
    for s in scored.iter().take(cfg.sample) {
        eprintln!(
            "  sample {} -> {} T{} E{} A{} F{} P{} L{} Q20={} verdict={} reason={:?}",
            s.claim_id,
            s.target_uid,
            s.t,
            s.e,
            s.a,
            s.f,
            s.p,
            s.l,
            5 * s.t + 5 * s.e + 3 * s.a + 3 * s.f + 2 * s.p + 2 * s.l,
            s.verdict,
            s.reason_code
        );
    }

    if !cfg.apply {
        eprintln!("[judge] dry-run；加 --apply 写本组输出库");
        return Ok(());
    }

    write_rows(cfg, &scored)?;
    Ok(())
}

/// 读 `卷域划分.tsv`（CSV：vol_no,vol_title,subsec_count,claim_count,domain_group），
/// 取指定 domain_group 的卷与题名。题名可能含逗号，故按“首列 + 中段 + 末三列”解析。
pub(crate) fn load_group_vols(
    root: &Path,
    group: u32,
    wave2: bool,
) -> Result<(Vec<u32>, BTreeMap<u32, String>)> {
    if wave2 {
        let path = root
            .join("05-卷册大纲")
            .join("映射")
            .join("卷域划分-wave2-20组.tsv");
        let text =
            std::fs::read_to_string(&path).with_context(|| format!("读不到 {}", path.display()))?;
        let want = format!("008-{group}");
        let mut vols = Vec::new();
        let mut titles = BTreeMap::new();
        for line in text.lines().skip(1) {
            let line = line.trim();
            if line.is_empty() {
                continue;
            }
            let f: Vec<&str> = line.split('\t').collect();
            if f.len() < 11 || f[0].trim() != want {
                continue;
            }
            let vol: u32 = f[1]
                .trim()
                .parse()
                .with_context(|| format!("卷号非法：{line}"))?;
            vols.push(vol);
            titles.insert(vol, f[2].trim().to_string());
        }
        vols.sort_unstable();
        return Ok((vols, titles));
    }
    let path = root.join("05-卷册大纲").join("映射").join("卷域划分.tsv");
    let text =
        std::fs::read_to_string(&path).with_context(|| format!("读不到 {}", path.display()))?;
    let mut vols = Vec::new();
    let mut titles = BTreeMap::new();
    for line in text.lines().skip(1) {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let f: Vec<&str> = line.split(',').collect();
        if f.len() < 5 {
            continue;
        }
        let n = f.len();
        let g: u32 = match f[n - 1].trim().parse() {
            Ok(v) => v,
            Err(_) => continue,
        };
        if g != group {
            continue;
        }
        let vol: u32 = f[0]
            .trim()
            .parse()
            .with_context(|| format!("卷号非法：{line}"))?;
        let title = f[1..n - 3].join(",");
        vols.push(vol);
        titles.insert(vol, title);
    }
    vols.sort_unstable();
    Ok((vols, titles))
}

/// 从 target_set 读本组卷的 active 子节：`path` 形如 `/18/1/1/1`，首段为卷号。
pub(crate) fn load_subsecs(audit_db: &Path, vols: &[u32]) -> Result<Vec<(String, u32, String)>> {
    let in_list = vols
        .iter()
        .map(|v| v.to_string())
        .collect::<Vec<_>>()
        .join(",");
    let sql = format!(
        "SELECT target_uid, path, title FROM target_set \
         WHERE level='subsec' AND status='active' \
           AND CAST(split_part(path,'/',2) AS INTEGER) IN ({in_list})"
    );
    let rows = duck::query_rows(audit_db, &sql)?;
    let mut out = Vec::with_capacity(rows.len());
    for r in &rows {
        let uid = r
            .get("target_uid")
            .and_then(Value::as_str)
            .unwrap_or("")
            .to_string();
        let path = r.get("path").and_then(Value::as_str).unwrap_or("");
        let title = r
            .get("title")
            .and_then(Value::as_str)
            .unwrap_or("")
            .to_string();
        let vol: u32 = path
            .split('/')
            .nth(1)
            .and_then(|s| s.parse().ok())
            .unwrap_or(0);
        if uid.is_empty() || vol == 0 {
            continue;
        }
        out.push((uid, vol, title));
    }
    Ok(out)
}

/// 每卷的子节术语索引：term -> 子节 uid 集合。
pub(crate) type SubsecIndex = HashMap<u32, HashMap<String, BTreeSet<String>>>;

pub(crate) fn build_subsec_index(subsecs: &[(String, u32, String)]) -> SubsecIndex {
    let mut idx: SubsecIndex = HashMap::new();
    for (uid, vol, title) in subsecs {
        let terms = extract_terms(title);
        let vol_idx = idx.entry(*vol).or_default();
        for t in terms {
            vol_idx.entry(t).or_default().insert(uid.clone());
        }
    }
    idx
}

/// 候选归卷 TEMP 表构建 SQL（`slot_table` 为主库／ATTACH 别名限定后的 `slot_assignment`）。
///
/// 2026-12-21 ykla 批准两项路由增强（008-13 实测：V57 4 458 条全为泛词误命中、V19 666 条含
/// `osf` ⊂ `msdosfs` 子串误命中、V27／V45 零候选）：
/// ① `ctx` 上下文列——V57 泛词（分叉／fork／衍生／派生／分支）须同文含 BSD 家族词才命中；
/// ② `v0kw` 二次路由——v0 已归卷 `NEEDS_COMPLETION` 的 claim 若命中本组卷二次路由词亦入候选，
///    使 V27（大分裂，分立主题窄路由）与 V45（OpenBSD 技术专题，继承 V44 已归卷的 openbsd 文本）
///    不至于零候选；二次路由词表按 `k.vol IN (本组卷)` 限定，不越组。
fn candidate_cte_sql(vols: &[u32], slot_table: &str) -> String {
    let vol_uids = vols
        .iter()
        .map(|v| duck::quote_literal(&format!("V-{v:03}")))
        .collect::<Vec<_>>()
        .join(",");
    let vol_nums = vols
        .iter()
        .map(|v| v.to_string())
        .collect::<Vec<_>>()
        .join(",");
    let mut kw_values = String::new();
    for (vol, kw, w) in VOL_KW {
        if !kw_values.is_empty() {
            kw_values.push(',');
        }
        // V57 泛词加 BSD 上下文限定；其余词条 ctx 为空（无上下文要求）。
        let ctx = if *vol == 57 && matches!(*kw, "分叉" | "fork" | "衍生" | "派生" | "分支")
        {
            "bsd"
        } else {
            ""
        };
        kw_values.push_str(&format!(
            "({vol},{},{w},{})",
            duck::quote_literal(kw),
            duck::quote_literal(ctx)
        ));
    }
    if kw_values.is_empty() {
        // 本组卷无强特征词（如 008-6 八卷）：仍判 v0 已归卷 NEEDS_COMPLETION，
        // 仅候选池 UNDECIDED 不路由（哑行使 EXISTS 恒假，不越组）。待补特征词后复跑候选池。
        kw_values.push_str("(NULL,NULL,0,'')");
    }
    // v0 已归卷二次路由词表（仅 008-13 卷域有词条；`k.vol IN (本组卷)` 限定不越组）：
    // V27 分立主题窄路由（命中实测 56 条），V45 继承 V44 的 openbsd 已归卷文本（实测 5 739 条）。
    let mut v0kw_values = String::new();
    for (vol, kw, w) in [
        (27u32, "分家", 0.60f64),
        (27, "分立", 0.60),
        (27, "拆分", 0.60),
        (27, "分裂", 0.60),
        (45, "openbsd", 0.90),
    ] {
        if !v0kw_values.is_empty() {
            v0kw_values.push(',');
        }
        v0kw_values.push_str(&format!("({vol},{},{w},'')", duck::quote_literal(kw)));
    }
    if v0kw_values.is_empty() {
        v0kw_values.push_str("(NULL,NULL,0,'')");
    }
    format!(
        r#"
CREATE TEMP TABLE vkw(vol INT, kw VARCHAR, w DOUBLE, ctx VARCHAR);
INSERT INTO vkw VALUES {kw_values};
CREATE TEMP TABLE v0kw(vol INT, kw VARCHAR, w DOUBLE, ctx VARCHAR);
INSERT INTO v0kw VALUES {v0kw_values};
CREATE TEMP TABLE cand AS
  SELECT s.claim_id, s.target_uid AS cur_uid, s.verdict AS v0
  FROM {slot_table} s
  WHERE s.verdict='NEEDS_COMPLETION' AND s.target_uid IN ({vol_uids})
  UNION
  SELECT r.claim_id, 'V-' || printf('%03d', r.vol) AS cur_uid, 'NEEDS_COMPLETION' AS v0
  FROM (
    SELECT s.claim_id, k.vol,
           row_number() OVER (PARTITION BY s.claim_id ORDER BY k.w DESC, k.vol ASC) AS rn
    FROM {slot_table} s
    JOIN hc.claim c ON c.claim_id = s.claim_id
    JOIN v0kw k ON k.vol IN ({vol_nums}) AND k.w >= 0.60
               AND lower(coalesce(c.claim_text,'')) LIKE '%' || k.kw || '%'
               AND (k.ctx = '' OR lower(coalesce(c.claim_text,'')) LIKE '%' || k.ctx || '%')
    WHERE s.verdict='NEEDS_COMPLETION' AND s.target_uid NOT IN ({vol_uids})
  ) r
  WHERE r.rn = 1
  UNION
  SELECT r.claim_id, '' AS cur_uid, 'UNDECIDED' AS v0
  FROM (
    SELECT kh.claim_id, kh.vol,
           row_number() OVER (PARTITION BY kh.claim_id ORDER BY kh.mw DESC, kh.vol ASC) AS rn
    FROM (
      SELECT s.claim_id, k.vol, max(k.w) AS mw
      FROM {slot_table} s
      JOIN hc.claim c ON c.claim_id = s.claim_id
      JOIN vkw k ON k.w >= 0.60
                AND lower(coalesce(c.claim_text,'')) LIKE '%' || k.kw || '%'
                AND (k.ctx = '' OR lower(coalesce(c.claim_text,'')) LIKE '%' || k.ctx || '%')
      WHERE s.verdict='UNDECIDED'
      GROUP BY 1, 2
    ) kh
  ) r
  WHERE r.rn = 1 AND r.vol IN ({vol_nums});
"#
    )
}

/// 证据特征聚合 SELECT（从 TEMP 表 `cand` 取候选，JOIN `hc` 的 claim／evidence／raw_source）。
fn feature_select_sql() -> &'static str {
    r#"
SELECT
  c.claim_id, cand.cur_uid, cand.v0,
  coalesce(c.claim_text,'') AS claim_text,
  coalesce(c.claim_type,'') AS claim_type,
  coalesce(c.evidence_level,'') AS evidence_level,
  coalesce(c.status,'') AS status,
  c.time_start, c.date_display, c.controversy_id, c.quality_note,
  coalesce(max(CASE ce.strength
             WHEN 'decisive' THEN 5 WHEN 'direct' THEN 5 WHEN 'strong' THEN 4
             WHEN 'moderate' THEN 3 WHEN 'contextual' THEN 3
             WHEN 'weak' THEN 2 ELSE 0 END),0) AS strength,
  coalesce(max(CASE WHEN e.quote IS NOT NULL AND length(e.quote)>0 THEN 1 ELSE 0 END),0) AS has_quote,
  coalesce(max(CASE WHEN rs.source_db IS NOT NULL AND rs.local_pk IS NOT NULL THEN 1 ELSE 0 END),0) AS has_key,
  coalesce(max(CASE WHEN rs.text_hash IS NOT NULL AND length(rs.text_hash)>0 THEN 1 ELSE 0 END),0) AS has_hash,
  coalesce(max(CASE WHEN rs.first_hand THEN 1 ELSE 0 END),0) AS first_hand,
  coalesce(max(CASE WHEN rs.title IS NOT NULL AND length(rs.title)>0 THEN 1 ELSE 0 END),0) AS has_title,
  coalesce(max(CASE WHEN rs.author IS NOT NULL AND length(rs.author)>0 THEN 1 ELSE 0 END),0) AS has_author,
  coalesce(max(CASE WHEN e.anchor IS NOT NULL AND length(e.anchor)>0 THEN 1 ELSE 0 END),0) AS has_anchor
FROM cand
JOIN hc.claim c ON c.claim_id = cand.claim_id
LEFT JOIN hc.claim_evidence ce ON ce.claim_id = c.claim_id
LEFT JOIN hc.evidence e ON e.evidence_id = ce.evidence_id
LEFT JOIN hc.raw_source rs ON rs.source_id = e.source_id
GROUP BY c.claim_id, cand.cur_uid, cand.v0, c.claim_text, c.claim_type,
         c.evidence_level, c.status, c.time_start, c.date_display,
         c.controversy_id, c.quality_note
ORDER BY c.claim_id
"#
}

/// 实时候选查询：内存 DuckDB ATTACH audit／claim（只读），不取得任何库写锁。
/// 与旧实现（主库打开 audit_db）语义逐行等价，供无快照回退与快照构建共用。
fn load_candidates(cfg: &JudgeCfg, vols: &[u32]) -> Result<Vec<Value>> {
    let sql = format!(
        "ATTACH {audit} AS aud (READ_ONLY);\nATTACH {claim} AS hc (READ_ONLY);\n{cte}\n{feat}\n",
        audit = duck::quote_literal(&cfg.audit_db.to_string_lossy()),
        claim = duck::quote_literal(&cfg.claim_db.to_string_lossy()),
        cte = candidate_cte_sql(vols, "aud.slot_assignment"),
        feat = feature_select_sql(),
    );
    duck::query_rows_memory_script(&sql)
}

/// 候选快照读取：校验组别与来源新鲜度后整表读出（小文件，毫秒—亚秒级）。
fn load_candidates_from_snapshot(cfg: &JudgeCfg, snap: &Path) -> Result<Vec<Value>> {
    let meta = duck::query_rows(snap, "SELECT * FROM snapshot_meta LIMIT 1")?;
    let Some(m) = meta.first() else {
        bail!("候选快照缺 snapshot_meta：{}", snap.display());
    };
    let sg = m.get("group_no").and_then(Value::as_i64).unwrap_or(-1);
    let sw = m
        .get("is_wave2")
        .map(|v| v.as_bool().unwrap_or_else(|| v.as_i64().unwrap_or(0) != 0))
        .unwrap_or(false);
    if sg != cfg.group as i64 || sw != cfg.wave2 {
        bail!(
            "候选快照与目标组不匹配（快照 group={} wave2={}；本次 group={} wave2={}）：{}",
            sg,
            sw,
            cfg.group,
            cfg.wave2,
            snap.display()
        );
    }
    if let Ok(sm) = std::fs::metadata(snap).and_then(|m| m.modified()) {
        for (label, p) in [("claim_db", &cfg.claim_db), ("audit_db", &cfg.audit_db)] {
            if let Ok(mm) = std::fs::metadata(p).and_then(|m| m.modified()) {
                if mm > sm {
                    eprintln!(
                        "[judge] 警告：{label} mtime 晚于候选快照；若全库归卷已变，先重跑 `claimaudit snapshot --wave2 --group {} --apply`",
                        cfg.group
                    );
                }
            }
        }
    }
    duck::query_rows(snap, "SELECT * FROM candidates ORDER BY claim_id")
}

fn fs_mtime_secs(p: &Path) -> u64 {
    std::fs::metadata(p)
        .and_then(|m| m.modified())
        .ok()
        .and_then(|t| t.duration_since(std::time::UNIX_EPOCH).ok())
        .map(|d| d.as_secs())
        .unwrap_or(0)
}

/// 构建候选快照（T301 加速）：一次归卷 SQL 落 `<out>`（表 `candidates`＋`snapshot_meta`），
/// 后续各批判定直接读快照，避免每批重扫 1.2 GB claim 库。`--apply` 才写盘。
pub fn build_snapshot(cfg: &SnapshotCfg) -> Result<()> {
    let (vols, _titles) = load_group_vols(&cfg.root, cfg.group, cfg.wave2)?;
    if vols.is_empty() {
        bail!("卷域划分中找不到 group={}", cfg.group);
    }
    if !cfg.apply {
        eprintln!(
            "[snapshot] dry-run；将构建 group={} 卷={:?} 的候选快照 -> {}",
            cfg.group,
            vols,
            cfg.out.display()
        );
        eprintln!("[snapshot] dry-run 不写盘；加 --apply 落盘（首建约 30 秒，后续批次毫秒级读取）");
        return Ok(());
    }
    if let Some(parent) = cfg.out.parent() {
        std::fs::create_dir_all(parent)
            .with_context(|| format!("建快照目录失败：{}", parent.display()))?;
    }
    let tmp = cfg.out.with_extension("duckdb.tmp");
    let _ = std::fs::remove_file(&tmp);
    let claim_mtime = fs_mtime_secs(&cfg.claim_db);
    let audit_mtime = fs_mtime_secs(&cfg.audit_db);
    let vols_lit = duck::quote_literal(
        &vols
            .iter()
            .map(|v| v.to_string())
            .collect::<Vec<_>>()
            .join(","),
    );
    let wave_int = if cfg.wave2 { 1 } else { 0 };
    let sql = format!(
        "ATTACH {audit} AS aud (READ_ONLY);\nATTACH {claim} AS hc (READ_ONLY);\nATTACH {snap} AS snap;\n{cte}\n\
         CREATE TABLE snap.candidates AS {feat};\n\
         CREATE TABLE snap.snapshot_meta AS SELECT {group} AS group_no, {wave_int} AS is_wave2, {vols_lit} AS vols, count(*) AS candidate_count, strftime(current_timestamp, '%Y-%m-%dT%H:%M:%S') AS built_at, {claim_mtime} AS claim_db_mtime, {audit_mtime} AS audit_db_mtime FROM snap.candidates;\n\
         DETACH snap;\n",
        audit = duck::quote_literal(&cfg.audit_db.to_string_lossy()),
        claim = duck::quote_literal(&cfg.claim_db.to_string_lossy()),
        snap = duck::quote_literal(&tmp.to_string_lossy()),
        cte = candidate_cte_sql(&vols, "aud.slot_assignment"),
        feat = feature_select_sql(),
        group = cfg.group,
        wave_int = wave_int,
        vols_lit = vols_lit,
        claim_mtime = claim_mtime,
        audit_mtime = audit_mtime,
    );
    if let Err(e) = duck::run_sql_memory(&sql) {
        let _ = std::fs::remove_file(&tmp);
        return Err(e);
    }
    if cfg.out.exists() {
        std::fs::remove_file(&cfg.out)
            .with_context(|| format!("移除旧快照失败：{}", cfg.out.display()))?;
    }
    std::fs::rename(&tmp, &cfg.out)
        .with_context(|| format!("收尾候选快照失败：{}", cfg.out.display()))?;
    eprintln!(
        "[snapshot] 已写出候选快照 -> {}（group={} 卷={:?}；源库 mtime claim={} audit={}）",
        cfg.out.display(),
        cfg.group,
        vols,
        claim_mtime,
        audit_mtime
    );
    Ok(())
}

fn parse_feat(r: &Value) -> Result<Feat> {
    let s = |k: &str| r.get(k).and_then(Value::as_str).map(str::to_string);
    // SQL 聚合把布尔以 0/1 整数输出，故 bool 与整数两种形态都接受。
    let b = |k: &str| {
        r.get(k)
            .map(|v| v.as_bool().unwrap_or_else(|| v.as_i64().unwrap_or(0) != 0))
            .unwrap_or(false)
    };
    let i = |k: &str| r.get(k).and_then(Value::as_i64).unwrap_or(0) as i32;
    Ok(Feat {
        claim_id: s("claim_id").context("缺 claim_id")?,
        cur_uid: s("cur_uid").unwrap_or_default(),
        v0_verdict: s("v0").unwrap_or_default(),
        claim_text: s("claim_text").unwrap_or_default(),
        claim_type: s("claim_type").unwrap_or_default(),
        evidence_level: s("evidence_level").unwrap_or_default(),
        status: s("status").unwrap_or_default(),
        time_start: s("time_start"),
        date_display: s("date_display"),
        controversy_id: s("controversy_id"),
        quality_note: s("quality_note"),
        strength: i("strength"),
        has_quote: b("has_quote"),
        has_key: b("has_key"),
        has_hash: b("has_hash"),
        first_hand: b("first_hand"),
        has_title: b("has_title"),
        has_author: b("has_author"),
        has_anchor: b("has_anchor"),
    })
}

/// 六维评分＋五态判定。返回 None 表示不入本组（候选池未达路由阈值）。
/// T 主题相符：强特征词只证卷属；主题相关须有子节标题术语重合。
fn t_from_signals(strong: bool, topic_hit: bool, match_score: f64) -> i32 {
    if strong && topic_hit {
        5
    } else if strong || topic_hit {
        4
    } else if match_score >= 0.45 {
        3
    } else {
        2
    }
}

/// E 的等级上限：L1 一手原件 5；L4 当事人一手 4；其余二手 3。
fn level_cap(level: &str) -> i32 {
    match level {
        "L1" => 5,
        "L4" => 4,
        _ => 3,
    }
}

/// L 卷级口径（U-13）：主题相关 4，弱相关 3，不相关 1。
fn l_volume_level(t: i32) -> i32 {
    if t >= 4 {
        4
    } else if t == 3 {
        3
    } else {
        1
    }
}

fn score_one(
    f: &Feat,
    vols: &[u32],
    vol_titles: &BTreeMap<u32, String>,
    subsec_index: &SubsecIndex,
) -> Option<Scored> {
    let text_l = f.claim_text.to_lowercase();

    // 1) 定卷：已归卷沿用；候选池按强特征词加权取最高。
    let (vol, match_score, strong) = if !f.cur_uid.is_empty() {
        let vol = vol_of_uid(&f.cur_uid).filter(|v| vols.contains(v))?;
        let (w, kw_hit) = best_kw(&text_l, vol);
        (vol, w.max(0.30), kw_hit)
    } else {
        let mut best: Option<(u32, f64, bool)> = None;
        for &v in vols {
            let (w, kw_hit) = best_kw(&text_l, v);
            if best.as_ref().is_none_or(|b| w > b.1) {
                best = Some((v, w, kw_hit));
            }
        }
        let (v, w, kw_hit) = best?;
        if w < ROUTE_MIN_W {
            return None; // 不入本组
        }
        (v, w, kw_hit)
    };
    let _ = vol_titles;

    // 2) T 主题相符：强特征词只证卷属，主题相关须有子节标题术语重合
    let (sub_l, best_subsec) = match_subsec(&f.claim_text, vol, subsec_index);
    let topic_hit = sub_l >= 5 || (sub_l == 4 && best_subsec.is_some());
    let t = t_from_signals(strong, topic_hit, match_score);

    // 3) E 证据充分：强度 × 等级上限 × 引文门
    let lcap = level_cap(&f.evidence_level);
    let strength_score = f.strength.clamp(0, 5); // SQL 已折算为 0—5
    let mut e = if strength_score == 0 {
        if f.has_quote { 2 } else { 1 }
    } else {
        strength_score.min(lcap)
    };
    if !f.has_quote || !f.has_hash {
        e = e.min(3);
    }

    // 4) A 史实准确：以既有复核状态为代理（机器不能判真伪，故标注预核）
    let a = if f.status == "rejected" {
        2
    } else if f.status == "supported" && f.controversy_id.is_none() && !has_doubt(&f.quality_note) {
        4
    } else {
        3
    };

    // 5) F 格式合规（U-02：完整五字段方可 ≥4）
    let f1_text = f.claim_text.chars().count() >= 20;
    let f2_evidence = f.has_quote;
    let f3_context = f.time_start.is_some() || f.date_display.is_some();
    let f4_analysis = matches!(
        f.claim_type.as_str(),
        "INTERPRETATION"
            | "COMPARISON"
            | "CONTROVERSY"
            | "CAUSAL_CLAIM"
            | "ORIGIN_CLAIM"
            | "MOTIVATION"
            | "FIRST_APPEARANCE"
    ) || f.controversy_id.is_some()
        || f.quality_note.is_some();
    let f5_citation = (f.has_title && f.has_author) || f.has_anchor;
    let fields = [f1_text, f2_evidence, f3_context, f4_analysis, f5_citation]
        .iter()
        .filter(|b| **b)
        .count();
    let fm = match fields {
        5 => 4, // 五字段齐备；术语微差留待校对，不拔高到 5
        4 => 3,
        3 => 2,
        _ => 1,
    };

    // 6) P 溯源完整
    let p = if f.has_key && f.has_hash && f.first_hand {
        5
    } else if f.has_key && f.has_hash {
        4
    } else if f.has_key {
        3
    } else if f.strength > 0 {
        2
    } else {
        1
    };

    // 7) L 可填充：T301 落点已定卷级（U-13），L 按卷级口径，不由子节重合抬分
    let l = l_volume_level(t);

    // 8) 五态守序链（quality-rubric §四）
    let q20 = 5 * t + 5 * e + 3 * a + 3 * fm + 2 * p + 2 * l;
    let (verdict, reason) = if t < 3 || l < 3 || a < 2 {
        (
            "REJECTED",
            Some(if a < 2 {
                "CORRECT_ACCURACY"
            } else {
                "OUT_OF_SCOPE"
            }),
        )
    } else if t >= 4 && e >= 4 && a >= 4 && fm >= 4 && p >= 4 && l == 5 && q20 >= 80 {
        ("QUALIFIED", None)
    } else if t >= 4 && l >= 4 && (e < 4 || p < 4) {
        (
            "NEEDS_EVIDENCE",
            Some(if p < 4 {
                "REPAIR_PROVENANCE"
            } else {
                "COMPLETE_CITATION"
            }),
        )
    } else if l == 3 {
        ("UNDECIDED", Some("SPLIT_TARGET"))
    } else {
        let rc = if fm < 4 {
            "COMPLETE_FIELDS"
        } else if a < 4 {
            "CORRECT_ACCURACY"
        } else {
            "COMPLETE_FIELDS"
        };
        ("NEEDS_COMPLETION", Some(rc))
    };

    // U-13（2026-12-07 实测）：机器子节匹配（二元组重合）误判率高，落点一律卷级；
    // best_subsec 仅作 T 的主题相关信号，子节落位留 T317 人工复核后再细化。
    let target_uid = format!("V-{vol:03}");

    Some(Scored {
        claim_id: f.claim_id.clone(),
        target_uid,
        vol,
        match_score: match_score.clamp(0.0, 1.0),
        t,
        e,
        a,
        f: fm,
        p,
        l,
        verdict,
        reason_code: reason,
    })
}

fn has_doubt(note: &Option<String>) -> bool {
    note.as_deref().map(|s| s.contains("存疑")).unwrap_or(false)
}

/// 卷号解析：`V-018` -> 18。
fn vol_of_uid(uid: &str) -> Option<u32> {
    uid.strip_prefix("V-").and_then(|s| s.parse().ok())
}

/// 词条否定上下文（只收已实证的误命中；保守生效：文本含否定短语即整词不计）。
/// 例：V72 的“版权”不应由启动日志的“版权信息／版权行／版权输出”触发。
const KW_NEGATIVES: &[(u32, &str, &[&str])] = &[(72, "版权", &["版权信息", "版权行", "版权输出"])];

/// 特征词命中：ASCII 词按词边界匹配（前后不得接 ASCII 字母或下划线；数字、标点、
/// 空白与 CJK 均视为边界），非 ASCII（CJK）词保持子串匹配（无词边界可依）。
/// 2026-12-21 008-15 抽检修：`sysinst` 曾命中 `sysinstall`、`rump` 曾命中 `Trumpet`。
fn kw_hit(text_l: &str, kw: &str) -> bool {
    if !kw.is_ascii() {
        return text_l.contains(kw);
    }
    let bytes = text_l.as_bytes();
    let mut start = 0;
    while let Some(rel) = text_l[start..].find(kw) {
        let i = start + rel;
        let before_ok = i == 0 || !is_word_byte(bytes[i - 1]);
        let end = i + kw.len();
        let after_ok = end >= bytes.len() || !is_word_byte(bytes[end]);
        if before_ok && after_ok {
            return true;
        }
        start = i + 1;
    }
    false
}

fn is_word_byte(b: u8) -> bool {
    b.is_ascii_alphabetic() || b == b'_'
}

/// 某卷最强特征词命中：返回 (最高权重, 是否专名级 ≥0.8)。
fn best_kw(text_l: &str, vol: u32) -> (f64, bool) {
    let mut best = 0.0f64;
    for (v, kw, w) in VOL_KW {
        if *v != vol || *w <= best {
            continue;
        }
        if !kw_hit(text_l, kw) {
            continue;
        }
        if KW_NEGATIVES
            .iter()
            .any(|(nv, nk, negs)| nv == v && nk == kw && negs.iter().any(|n| text_l.contains(n)))
        {
            continue;
        }
        best = *w;
    }
    (best, best >= 0.8)
}

/// 子节匹配：以 claim 术语与子节标题术语的重合计分，返回 (L 值, 最优子节 uid)。
pub(crate) fn match_subsec(text: &str, vol: u32, idx: &SubsecIndex) -> (i32, Option<String>) {
    let Some(vol_idx) = idx.get(&vol) else {
        return (4, None);
    };
    let terms = extract_terms(text);
    if terms.is_empty() {
        return (4, None);
    }
    let mut score: HashMap<&str, i32> = HashMap::new();
    for term in &terms {
        if let Some(uids) = vol_idx.get(term) {
            let w = if term.is_ascii() { 2 } else { 1 };
            for uid in uids {
                *score.entry(uid.as_str()).or_default() += w;
            }
        }
    }
    if score.is_empty() {
        return (4, None); // 定卷但未定子节
    }
    let mut vals: Vec<i32> = score.values().copied().collect();
    vals.sort_unstable_by(|a, b| b.cmp(a));
    let top = vals[0];
    let ties = vals.iter().filter(|v| **v == top).count();
    let best_uid = score
        .iter()
        .find(|(_, v)| **v == top)
        .map(|(k, _)| (*k).to_string());
    if top >= 2 && ties == 1 {
        (5, best_uid)
    } else if top >= 1 && ties == 1 {
        (4, best_uid)
    } else if top >= 1 && ties <= 3 {
        (3, None)
    } else {
        (4, None)
    }
}

/// 术语抽取：ASCII 词（长度≥2，权重高）+ 中文二元组（过滤停用字）。
pub(crate) fn extract_terms(text: &str) -> BTreeSet<String> {
    let mut out = BTreeSet::new();
    let lower = text.to_lowercase();
    // ASCII 词
    let mut cur = String::new();
    for ch in lower.chars() {
        if ch.is_ascii_alphanumeric() || ch == '.' || ch == '+' || ch == '-' || ch == '_' {
            cur.push(ch);
        } else {
            if cur.len() >= 2 && cur.chars().any(|c| c.is_ascii_alphabetic()) {
                out.insert(cur.clone());
            }
            cur.clear();
        }
    }
    if cur.len() >= 2 && cur.chars().any(|c| c.is_ascii_alphabetic()) {
        out.insert(cur);
    }
    // 中文二元组
    let chars: Vec<char> = text.chars().collect();
    for i in 0..chars.len().saturating_sub(1) {
        let a = chars[i];
        let b = chars[i + 1];
        if is_cjk(a) && is_cjk(b) {
            let bg: String = [a, b].iter().collect();
            if !bg.chars().any(|c| BIGRAM_STOP.contains(c)) {
                out.insert(bg);
            }
        }
    }
    out
}

fn is_cjk(c: char) -> bool {
    ('\u{4e00}'..='\u{9fff}').contains(&c)
}

/// 读输出库已判 claim_id（断点续跑）。
fn load_done(out_db: &Path, table_suffix: &str) -> Result<HashSet<String>> {
    if !out_db.exists() {
        return Ok(HashSet::new());
    }
    let table = tbl("slot_assignment", table_suffix);
    let sql = format!("SELECT claim_id FROM \"{table}\"");
    match duck::query_rows(out_db, &sql) {
        Ok(rows) => Ok(rows
            .iter()
            .filter_map(|r| {
                r.get("claim_id")
                    .and_then(Value::as_str)
                    .map(str::to_string)
            })
            .collect()),
        Err(_) => Ok(HashSet::new()), // 表尚未建
    }
}

/// 写本组输出库：建表（同主表结构，表名加 `_g{N}`）＋按批插入。
fn write_rows(cfg: &JudgeCfg, rows: &[Scored]) -> Result<()> {
    let out_db = &cfg.out_db;
    let table = tbl("slot_assignment", &cfg.table_suffix);
    let ddl = format!(
        r#"
CREATE TABLE IF NOT EXISTS "{table}" (
  claim_id        VARCHAR NOT NULL,
  target_uid      VARCHAR NOT NULL,
  match_score     DECIMAL(5,4) NOT NULL CHECK (match_score BETWEEN 0 AND 1),
  t               INTEGER NOT NULL CHECK (t BETWEEN 0 AND 5),
  e               INTEGER NOT NULL CHECK (e BETWEEN 0 AND 5),
  a               INTEGER NOT NULL CHECK (a BETWEEN 0 AND 5),
  f               INTEGER NOT NULL CHECK (f BETWEEN 0 AND 5),
  p               INTEGER NOT NULL CHECK (p BETWEEN 0 AND 5),
  l               INTEGER NOT NULL CHECK (l BETWEEN 0 AND 5),
  verdict         VARCHAR NOT NULL CHECK (verdict IN ('QUALIFIED','NEEDS_EVIDENCE','NEEDS_COMPLETION','UNDECIDED','REJECTED')),
  reason_code     VARCHAR,
  criteria_ver    VARCHAR NOT NULL,
  target_set_ver  VARCHAR NOT NULL,
  judge_ver       VARCHAR NOT NULL,
  batch           VARCHAR NOT NULL,
  reviewer_a      VARCHAR NOT NULL,
  reviewer_b      VARCHAR NOT NULL,
  adjudicator     VARCHAR,
  judged_at       TIMESTAMP NOT NULL,
  PRIMARY KEY (claim_id, target_uid, batch)
);
CREATE INDEX IF NOT EXISTS idx_{table}_verdict ON "{table}" (verdict);
CREATE INDEX IF NOT EXISTS idx_{table}_target  ON "{table}" (target_uid);
"#
    );
    duck::run_sql_db(out_db, &ddl)?;
    if rows.is_empty() {
        eprintln!("[judge] 建表完成，本轮无行可写 -> {}", out_db.display());
        return Ok(());
    }

    let now = chrono::Local::now().format("%Y-%m-%d %H:%M:%S").to_string();
    let mut values = String::new();
    for r in rows {
        if !values.is_empty() {
            values.push(',');
        }
        values.push_str(&format!(
            "({},{},{:.4},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{})",
            duck::quote_literal(&r.claim_id),
            duck::quote_literal(&r.target_uid),
            r.match_score,
            r.t,
            r.e,
            r.a,
            r.f,
            r.p,
            r.l,
            duck::quote_literal(r.verdict),
            r.reason_code
                .map(duck::quote_literal)
                .unwrap_or_else(|| "NULL".into()),
            duck::quote_literal(CRITERIA_VER),
            duck::quote_literal(TARGET_SET_VER),
            duck::quote_literal(JUDGE_VER),
            duck::quote_literal(&cfg.batch),
            duck::quote_literal("claimaudit-judge-v1"),
            duck::quote_literal(&format!(
                "single-review-{}",
                chrono::Local::now().format("%Y-%m-%d")
            )),
            "NULL",
            duck::quote_literal(&now),
        ));
    }
    let sql = format!(
        "INSERT OR REPLACE INTO \"{table}\" \
         (claim_id,target_uid,match_score,t,e,a,f,p,l,verdict,reason_code,\
          criteria_ver,target_set_ver,judge_ver,batch,reviewer_a,reviewer_b,adjudicator,judged_at) \
         VALUES {values};"
    );
    duck::run_sql_db(out_db, &sql)?;
    eprintln!(
        "[judge] 写入 {table} {} 行 -> {}",
        rows.len(),
        out_db.display()
    );
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn vol_uid_parse() {
        assert_eq!(vol_of_uid("V-018"), Some(18));
        assert_eq!(vol_of_uid(""), None);
        assert_eq!(vol_of_uid("SS-1"), None);
    }

    #[test]
    fn terms_ascii_and_cjk() {
        let t = extract_terms("FreeBSD 4.4BSD 的分裂与 Torvalds");
        assert!(t.contains("freebsd"));
        assert!(t.contains("4.4bsd"));
        assert!(t.contains("torvalds"));
        assert!(t.contains("分裂"));
    }

    #[test]
    fn group_csv_with_comma_title() {
        // 题名含逗号时仍按末三列解析
        let line = "1,自由与必然, 从图灵机到 UNIX,370,0,5";
        let f: Vec<&str> = line.split(',').collect();
        let n = f.len();
        assert_eq!(f[n - 1], "5");
        assert_eq!(f[1..n - 3].join(","), "自由与必然, 从图灵机到 UNIX");
    }

    #[test]
    fn topic_gate_needs_subsec_signal() {
        // 仅强特征词（无子节术语重合）不给 5
        assert_eq!(t_from_signals(true, false, 0.8), 4);
        assert_eq!(t_from_signals(true, true, 0.8), 5);
        assert_eq!(t_from_signals(false, true, 0.3), 4);
        assert_eq!(t_from_signals(false, false, 0.5), 3);
        assert_eq!(t_from_signals(false, false, 0.2), 2);
    }

    #[test]
    fn evidence_level_caps() {
        assert_eq!(level_cap("L1"), 5);
        assert_eq!(level_cap("L4"), 4);
        assert_eq!(level_cap("L3"), 3);
        assert_eq!(level_cap("L2"), 3);
        assert_eq!(level_cap(""), 3);
    }

    #[test]
    fn l_at_volume_level() {
        // U-13：落点卷级，L 不再由子节重合抬到 5
        assert_eq!(l_volume_level(5), 4);
        assert_eq!(l_volume_level(4), 4);
        assert_eq!(l_volume_level(3), 3);
        assert_eq!(l_volume_level(2), 1);
    }

    #[test]
    fn snapshot_default_path_under_script() {
        let p = default_snapshot_path(Path::new("repo"), "w2g3");
        assert!(
            p.ends_with(
                Path::new("script")
                    .join("_claimaudit_snapshots")
                    .join("w2g3.duckdb")
            )
        );
    }

    #[test]
    fn kw_boundary_blocks_substring_collisions() {
        // 008-15 抽检实证：sysinst 命中 sysinstall、rump 命中 Trumpet 属误路由
        assert!(!kw_hit("misc/535 sysinstall 会移除默认路由", "sysinst"));
        assert!(!kw_hit("拨入系统跑 trumpet 正常", "rump"));
        assert!(kw_hit("sysinst 交互式安装", "sysinst"));
        assert!(kw_hit("rump kernel 的可移植组件", "rump"));
        // 数字与标点算边界；CJK 词保持子串
        assert!(kw_hit("minix3 的调度器", "minix"));
        assert!(kw_hit("版权法的历史", "版权"));
        assert!(kw_hit("4.4bsd-lite 发行", "4.4bsd"));
    }

    #[test]
    fn kw_negatives_skip_boot_log_copyright() {
        // 启动日志的“版权输出”不是 V72 法律实务
        let boot = "启动停在 kernel entry 与版权输出之后";
        assert!(kw_hit(boot, "版权"));
        assert!(best_kw(boot, 72).0 < 0.8);
        // 真正的版权法律文本仍命中
        assert!(best_kw("版权法修订与侵权诉讼", 72).0 >= 0.8);
    }

    #[test]
    fn no_bare_cjk_words_route_v22_or_v23() {
        // 2026-12-25 w2g6：V-022 候选 85.5%—100% 判 REJECTED，根因是
        // `冻结`/`和解`/`诉讼` 走 CJK 子串匹配，命中全部技术性冻结与跨卷词面。
        // 三条裸 CJK 词已删，技术性冻结不得再把 claim 拉进 V-022/V-023。
        for t in [
            "SMP 内核在 buildworld 时整机冻结",
            "ports 层冻结期禁止提交",
            "C++ 委员会承诺功能冻结",
            "双方达成和解并修改协议条款",
        ] {
            assert!(best_kw(t, 22).0 < 0.7, "V-022 误命中: {t}");
            assert!(best_kw(t, 23).0 < 0.7, "V-023 误命中: {t}");
        }
        // 专名与复合词仍应命中（best_kw 入参须小写，与调用侧一致）
        assert!(best_kw("usl 起诉 bsdi", 22).0 >= 0.9);
        assert!(best_kw("debevoise 法官裁定", 22).0 >= 0.8);
        assert!(best_kw("发行冻结波及客户", 22).0 >= 0.8);
        assert!(best_kw("和解协议条款公开", 23).0 >= 0.8);
    }
}
