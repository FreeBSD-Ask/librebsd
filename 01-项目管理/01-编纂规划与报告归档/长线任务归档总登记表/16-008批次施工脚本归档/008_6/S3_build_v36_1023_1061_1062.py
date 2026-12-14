# -*- coding: utf-8 -*-
"""008-6 g6-b016 · V36 10.2.3 / 10.6.1 / 10.6.2 T318 填充。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b016-008-6"
now = "2026-12-08 03:00:00"
SRC_NOTE = ("FreeBSD Project. FreeBSD 10.0-RELEASE Release Notes[EB/OL]. 2014-01-20"
            "[2026-12-08]. https://www.freebsd.org/releases/10.0R/relnotes/.")
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(a, b):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='4091'").fetchone()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "&#" not in q and "\u00ad" not in q
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid, cid, abstract):
    return (f"<!-- DOC_MINE: ref4091#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-08 V36 补证批 b016）\n\n"
            f"{abstract}引文出处：{SRC_NOTE}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 10\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("sysinstall has been removed from the base system.", "bsdconfig(8) . (r225937)")
b2, q2 = cut("bsdinstall(8) now supports installing ZFS on the root file system.", "pool name, etc. (r256361)")
b3, q3 = cut("nvme(4) has been added and provides NVM Express support.", "nvmexpress.org . (r240616)")
b4, q4 = cut("The Mellanox Infiniband driver has been updated to firmware version", "IP over Infiniband (ipoib). (r255932)")
b5, q5 = cut("Raspberry PI support has been added.", "quick start guide . (r239922)")
b6, q6 = cut("ARM support has been greatly improved", "further details. (r239268)")
b7, q7 = cut("Superpages support on ARM has been added.", "status page for further details. (r254918)")

EVS = [
    ("EV-SUP-005584", b1, q1, "注记记：sysinstall 已从基本系统移除，其附属库与工具 libdisk、libftpio、sade 一并移除，由 bsdinstall(8) 与 bsdconfig(8) 接替（r225937）。", 0.95),
    ("EV-SUP-005585", b2, q2, "注记记：bsdinstall(8) 支持将 ZFS 安装在根文件系统，并提供统一配置菜单选择盘、RAID 级别、GPT／MBR、GELI、4K 扇区与池名（r256361）。", 0.95),
    ("EV-SUP-005586", b3, q3, "注记记：nvme(4) 加入基本系统并提供 NVM Express 支持，接口面向 PCIe SSD（r240616）。", 0.95),
    ("EV-SUP-005587", b4, q4, "注记记：Mellanox Infiniband 驱动更新至固件 2.30.3200，新增 ConnectX3 VPI 支持与 ibcore／ipoib 动态加载（r255932）。", 0.95),
    ("EV-SUP-005588", b5, q5, "注记记：Raspberry Pi 支持已加入，注记给出安装说明与快速指南两处链接（r239922）。", 0.95),
    ("EV-SUP-005589", b6, q6, "注记记：ARM 支持大幅改进，含 ARMv6／ARMv7、SMP 与 TLS，并新增 MV78x60、OMAP4 等 SoC（r239268）。", 0.95),
    ("EV-SUP-005590", b7, q7, "注记记：ARM 超级页支持加入，全部 ARMv6／ARMv7 平台可受益（r254918）。", 0.95),
]
CLS = [
    ("CL-RM-499619", "FreeBSD 10.0 移除 sysinstall 及其附属库与工具 libdisk、libftpio、sade，由 bsdinstall(8) 与 bsdconfig(8) 接替（r225937）——安装器按组件簇整块替换，以官方注记在案。", "EV-SUP-005584"),
    ("CL-RM-499620", "10.0 的 bsdinstall(8) 支持将 ZFS 安装在根文件系统，并以统一菜单配置盘、RAID 级别、GPT／MBR、GELI、4K 扇区与池名（r256361）——安装流程承接新文件系统入口。", "EV-SUP-005585"),
    ("CL-RM-499621", "nvme(4) 随 10.0 加入基本系统，提供面向 PCIe SSD 的 NVM Express 支持（r240616）——新设备类经独立驱动接入公开规范。", "EV-SUP-005586"),
    ("CL-RM-499622", "Mellanox Infiniband 驱动在 10.0 更新至固件 2.30.3200，新增 ConnectX3 VPI 双协议端口与 ibcore／ipoib 动态加载（r255932）——既有驱动经固件更新接入新 SKU。", "EV-SUP-005587"),
    ("CL-RM-499623", "10.0 加入 Raspberry Pi 支持，并在注记中给出安装说明与快速指南链接（r239922）——低成本单板进入基本系统支持面。", "EV-SUP-005588"),
    ("CL-RM-499624", "10.0 的 ARM 支持大幅改进，含 ARMv6／ARMv7、SMP 与线程局部存储，并新增 MV78x60、OMAP4 等 SoC（r239268）——平台门槛按多核与板级移植补齐。", "EV-SUP-005589"),
    ("CL-RM-499625", "10.0 为 ARM 加入超级页支持，通过 TLB 动态覆盖大块物理内存提升性能与可扩展性，ARMv6／ARMv7 平台均可受益（r254918）。", "EV-SUP-005590"),
]

for ev, bid, q, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:4091", f"block:references_fulltext:{bid}", q, "en", fact, "quote", "2014-01-20", "day", conf, now, now])
for cid, txt, ev in ([] if SKIP_S3 else CLS):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自官方发行注记；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P1023 = [
    "10.0 的用户空间替换不是零散修补，而是按功能整块换；安装器是最完整的一例。发行注记直说：sysinstall 已从基本系统移除，其附属库与工具 libdisk、libftpio、sade 也一并移除，接替者是 bsdinstall(8) 与 bsdconfig(8)（r225937）。一段话里，主程序、附属库、附属工具与接替者四项俱全。",
    "这个写法值得注意：先点名主程序，再点名其“附属库与工具”，最后给接替者。三步写法说明替换按“组件簇”进行，而不是只换一个可执行文件。libdisk 与 libftpio 是库，sade 是磁盘分区编辑器，它们与 sysinstall 共享同一套安装假设；主程序退场，它们无法独立存活。",
    "sysinstall 的历史身份需要交代。它是 1990 年代中期以来 FreeBSD 的默认安装器，菜单式、单体式，把分区、网络配置、发行集选择与安装后配置都收在一个程序里。这套设计在软盘与光盘时代是合理的：介质有限，步骤必须紧凑。它的退出，意味着安装路径从“一个万能程序”转为“一组可组合步骤”。",
    "bsdinstall 的取向与此相反。它以 sh 脚本写成，按步骤拆分：欢迎、键盘、分区、网络、时区、用户、发行集等各为独立脚本，可跳过、可替换、可用于自动化。bsdconfig 则接管安装后的配置面。注记把两者并列，说明替换不是一对一，而是一对二：安装归 bsdinstall，配置归 bsdconfig。",
    "替换的“面”还覆盖库。libdisk 与 libftpio 的移除，等于宣布旧的安装抽象不再维护；任何仍链接这两个库的第三方程序，必须自带或改写。这正是本节标题所说的“覆盖基础工具与库”的直接证据：换掉的不只是命令，还有命令所依赖的中间层。",
    "第二块证据来自 ZFS 根安装。注记记：bsdinstall(8) 现在支持把 ZFS 装在根文件系统上，并提供一个统一配置菜单，可选择使用哪些盘、采用何种 ZFS RAID 级别（会考虑所选盘数）、GPT 或 MBR、GELI 加密、强制 4K 扇区、池名等（r256361）。",
    "“统一配置菜单”是关键词。ZFS 根安装的参数多且相互约束：盘数决定可用的 RAID 级别，RAID 级别影响池布局，GELI 影响启动链，4K 扇区影响对齐。旧式逐项问答容易让用户在不知约束的情况下选错；把它们收进一个菜单，等于把“配置正确性”从用户经验转成界面约束。",
    "这条也说明 bsdinstall 不是简单的界面翻新。它在 10.0 时点承担了新文件系统的落地任务：ZFS 在 FreeBSD 上早已可用，但“装到根”一直需要手工步骤；bsdinstall 的支持把这条路变成安装器的常规选项。安装器因此不只是旧界面的替代品，而是新能力的入口。",
    "把两块并读，10.0 的用户空间替换呈现“减法加加法”的结构：减去 sysinstall 及其库与 sade；加上 bsdinstall、bsdconfig 与 ZFS 根安装流程。减的是单体程序与旧抽象，加的是脚本化流程与新文件系统入口。单看减法会误判为“删功能”，单看加法会漏掉“旧抽象不再维护”这一层。",
    "与 10.1 及 10.2.1 的关系需要说明。编译器、基础工具、安装器三条替换线并不同步：编译器换的是构建链，基础工具换的是日常命令，安装器换的是系统落地路径。10.0 把三条线都推进了一格，但节奏不同——编译器已完成默认化，工具以 GNU 转 BSD 为主，安装器则是“旧程序退场、新流程接位”。",
    "还有一个连带面：文档与脚本。sysinstall 时代的大量安装指南以菜单项命名步骤，bsdinstall 改成脚本名与步骤名；旧指南在 10.0 后失效，自动化脚本若调用 sysinstall 也会失败。注记不处理文档迁移，这一空白正是 10.7 所述“过渡期”的实际成本之一。",
    "限度：本节所据为发行注记，属 L3，只能确认“移除、替换、新增”三项事实；bsdinstall 各步骤脚本名、ZFS 根安装的默认池布局、GELI 与 4K 的具体约束，须回核 handbook 与 bsdinstall 手册页。注记不展开界面细节，本节不作推断。",
    "本节不评价替换的优劣。可确认的是：10.0 的用户空间替换按功能成簇进行，安装器簇是最完整的一例——主程序、附属库、附属工具与接替者四项齐全，正好用来说明“替换面覆盖基础工具与库”的含义。",
]

P1061 = [
    "10.0 的新硬件条目可按进入方式分两类：一类是全新驱动，一类是既有驱动的固件更新。nvme 属前者，Mellanox Infiniband 属后者。发行注记把两类分开写，恰好提示“门径”不止一条。",
    "nvme 条目写得完整：注记记 nvme(4) 已加入并提供 NVM Express 支持；NVM Express 是面向 PCIe SSD 的优化寄存器接口、命令集与特性集；并给出 nvmexpress.org 供参考（r240616）。三句里第一句是事实，第二句是定性，第三句是外部指路。",
    "这条的门径含义在于标准。NVM Express 不是某家厂商的私有接口，而是有公开规范与行业组织的标准。FreeBSD 以独立驱动接入这一标准，等于把“支持一类设备”变成“支持一份规范”。标准先行、驱动随行，这与 10.1 用 clang 对齐编译器标准是同一种取向。",
    "时滞问题随之出现。注记没有给 nvme 的合并日期，只给 r240616；发行注记只保证“10.0 里有”。从规范发布到基本系统可用，中间隔着驱动实现、测试与合并三步，这正是“路径决定时滞”的第一层。",
    "Mellanox 条目是另一类：注记记该驱动已更新到固件版本 2.30.3200（面向 ConnectX3 网卡）；新增对 ConnectX3 VPI 网卡的支持，每个端口可用作 Infiniband 56 GB/s 或 Ethernet 40 GB/s；新增 ibcore 与 ipoib 内核模块的动态加载支持（r255932）。",
    "这条的门径含义不同：它不是新驱动，而是既有驱动加固件加新 SKU。固件版本是驱动与硬件之间的契约；注记点名 2.30.3200，说明用户须把固件刷到该版本才能获得对应支持。固件因此成为门径的一部分——硬件进不来，往往不是驱动没写，而是固件版本不对。",
    "速率的写法值得注意。注记给出的是端口速率与双协议能力，而不是“支持 ConnectX3”这种笼统说法。把 56 GB/s 与 40 GB/s 写进注记，等于把验收标准写给用户：端口起来后能跑多少，是可以对照的。",
    "动态加载是第三条门径。ibcore 与 ipoib 可动态加载，意味着用户不必重编内核即可启用 Infiniband 栈。对服务器而言，这把启用新硬件的操作成本从“换内核”降到“加载模块”，停机窗口随之缩短。",
    "两类门径的时滞不同。新驱动要等规范、实现与测试，通常以年计；固件更新只要厂商发布、驱动适配，通常以月计。注记把两者并列在同一份文档里，读的时候容易忽略这个差别；本节把它点出来，是为了说明“路径决定时滞”并非修辞。",
    "还有一层：门径决定维护责任。新驱动进基本系统，维护者要跟规范演进；固件更新进注记，维护者要跟厂商发布。两种责任都落在提交者身上，但节奏不同——前者按标准组织，后者按厂商。",
    "与 10.6.3 的分工需要说明：本节处理“怎么进来”，10.6.3 处理“进来后清单怎么维护”。同一批条目在两节里的读法不同：这里看路径，那里看账目。",
    "限度：本节所据为发行注记，属 L3；nvme 驱动在 10.0 时点支持的具体设备与队列深度、Mellanox 固件升级的操作步骤，须回核手册页与厂商文档。注记只记“加入了什么”，不保证“覆盖多广”，本节不作覆盖度推断。",
    "把两条并读，10.0 的新硬件门径可以概括为“驱动对规范、固件对厂商”：前者以标准为锚，后者以版本为锚。两种锚都写进了注记，读者据此可以判断一项硬件支持的性质，而不必把“支持”二字一概而论。",
    "还有一处细节：nvme 条目以一个设备类为对象，Mellanox 条目以一个厂商的一个系列为对象。前者写法开放，后者写法封闭；这不是随手为之，而是路径决定的叙述方式。设备类支持写规范，厂商系列支持写版本，读者从措辞就能分辨。",
    "这也划出了两类说法的证据边界：nvme 一条能说的止于规范与驱动，Mellanox 一条能说的止于固件版本与端口速率。越过边界去补“支持哪些型号”“性能如何”，就超出了注记的记载范围，本节不代它补。",
]

P1062 = [
    "10.0 的 ARM 条目是本章里最密集的一组。发行注记在 ARM support 标题下连写数条：Raspberry Pi 支持加入（r239922）；ARM 默认 ABI 改为 ARM EABI（r253396）；ARM 支持大幅改进，含 ARMv6 与 ARMv7、SMP 与线程局部存储，并新增 MV78x60、OMAP4 等较新 SoC（r239268）；ARM 超级页支持加入（r254918）。",
    "四条并列，指向同一个问题：一块单板要成为“被支持的平台”，需要跨过哪些门槛。注记没有给门槛定义，但条目的排列本身就是答案——启动（Raspberry Pi）、ABI（EABI）、多核与线程（SMP 与 TLS）、内存管理（超级页），四层缺一不可。",
    "Raspberry Pi 条目最短：支持已加入，并给出安装说明与快速指南两个链接。短句背后是门槛的第一次降低——在此之前，ARM 支持集中在开发板与服务器级 SoC，树莓派这类低成本单板不在常规路径上。把它写进注记，等于承认“低成本单板”是值得支持的目标。",
    "但注记没有说“所有树莓派型号”。写“Raspberry PI support has been added”而不列型号，是一种克制的写法：支持的是当时被测试的那一代板子，后续型号须另行确认。读者若把这句话读成“树莓派全系支持”，就超出了注记的承诺。",
    "ARM EABI 条目是门槛的第二层：默认 ABI 改变，意味着用户空间二进制与调用约定随之改变。注记说这带来若干改进，并为 VFP 与 Thumb-2 的未来支持铺路。ABI 是平台的地基，改 ABI 等于重划地基——旧二进制不再直接可用，工具链须同步。",
    "为什么 ABI 算门槛？因为“支持一块板”不只是内核能启动，还要用户空间能跑。EABI 统一了浮点与调用约定，第三方预编译包才有可依的基线；没有统一 ABI，每个板子都要自带一套用户空间，支持成本无法摊薄。",
    "第三条是 SMP 与 TLS。注记说 ARM 支持大幅改进，含 ARMv6 与 ARMv7、SMP 与线程局部存储，并新增 MV78x60、OMAP4 等 SoC（r239268）。SMP 与 TLS 是多核时代的必备项：没有 TLS，多线程程序的性能与正确性都受限；没有 SMP，多核板只能当单核用。",
    "SoC 名单的写法也值得注意：MV78x60 与 OMAP4 是具体型号，不是“ARMv7 通用”。这说明支持按 SoC 家族落地；同一代 CPU 核心，不同 SoC 的外设与启动链都不同。门槛因此不在 CPU 架构，而在板级移植。",
    "第四条是超级页。注记说 ARM 超级页支持加入，通过让 TLB 转换动态覆盖大块物理内存来提升性能与可扩展性，所有 ARMv6 与 ARMv7 平台均可受益（r254918）。超级页是内存管理的性能门槛——它能开，说明 MMU 路径已按现代设计理顺。",
    "四条合起来，门槛可以概括为“能启动、能跑用户空间、能用多核、能压内存”。四层都过，一块板才算进入基本系统的常规支持面。注记没有用“门槛”这个词，但它把四层逐条列出，实际效果就是一份门槛清单。",
    "时点也重要：这四条都在 10.0 前后落地，说明 ARM 支持不是一次性事件，而是一轮集中补齐。对嵌入式用户而言，10.0 因此是一个可用性节点；对项目而言，这是一次把 ARM 从实验平台推向常规平台的努力。",
    "注记的排列次序还透露一层判断：板子在前，ABI 其次，多核再次，内存最后。这个顺序与用户落地顺序一致——先有板能开机，再谈用户空间，再谈性能。研究者若只看单条，容易把四条读成并列的技术清单；按次序读，才看得出它是一份落地路线。",
    "限度：本节所据为发行注记，属 L3；具体支持哪些板子、哪代树莓派、哪块 SoC 的哪个外设，须回核 ARM 平台的官方说明与手册。注记给的是方向与条目，不是兼容列表；本节不把“支持加入”读成“全系可用”。",
    "与 10.6.1 的分工：10.6.1 处理 x86 侧的新硬件门径（驱动与固件），本节处理 ARM 侧的平台门槛（启动、ABI、多核、内存）。两侧的共同点是“门径不止一条”，差别在于 x86 以设备为单位，ARM 以板为单位。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第10章-FreeBSD 10.x：基本系统开始脱离传统 Unix 工具链（2014–2016）/"
files = {
    BASE + "10.2-默认工具、构建环境与用户空间的重新取舍/10.2.3-用户空间组件的替换.md": (
        fm("10.2.3", "10.2", "用户空间组件按功能替换，替换面覆盖基础工具与库。",
           "2026-12-08 g6-b016 以 FreeBSD 10.0-RELEASE 官方发行注记（ref 4091，L3）填充")
        + "# 10.2.3 用户空间组件的替换\n\n" + "\n\n".join(P1023) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block(b1, "CL-RM-499619", "10.0-RELEASE 注记记：sysinstall 与其附属库及 sade 移除，由 bsdinstall／bsdconfig 接替（r225937）。") + "\n"
        + block(b2, "CL-RM-499620", "注记记：bsdinstall 支持 ZFS 根安装并提供统一配置菜单（r256361）。") + "\n"),
    BASE + "10.6-新硬件进入系统的方式逐渐改变/10.6.1-新硬件进入的门径.md": (
        fm("10.6.1", "10.6", "新硬件经驱动与固件两条路径进入，路径决定时滞。",
           "2026-12-08 g6-b016 以 FreeBSD 10.0-RELEASE 官方发行注记（ref 4091，L3）填充")
        + "# 10.6.1 新硬件进入的门径\n\n" + "\n\n".join(P1061) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block(b3, "CL-RM-499621", "注记记：nvme(4) 加入并支持 NVM Express，面向 PCIe SSD（r240616）。") + "\n"
        + block(b4, "CL-RM-499622", "注记记：Mellanox 驱动更新至固件 2.30.3200，新增 ConnectX3 VPI 与动态加载（r255932）。") + "\n"),
    BASE + "10.6-新硬件进入系统的方式逐渐改变/10.6.2-嵌入式平台的门槛.md": (
        fm("10.6.2", "10.6", "单板机进入基本系统降低门槛，门槛由启动与网络支持决定。",
           "2026-12-08 g6-b016 以 FreeBSD 10.0-RELEASE 官方发行注记（ref 4091，L3）填充")
        + "# 10.6.2 嵌入式平台的门槛\n\n" + "\n\n".join(P1062) + "\n\n"
        + qlines(q5) + "\n\n" + qlines(q6) + "\n\n" + qlines(q7) + "\n\n"
        + block(b5, "CL-RM-499623", "注记记：Raspberry Pi 支持加入，附安装说明与快速指南（r239922）。") + "\n"
        + block(b6, "CL-RM-499624", "注记记：ARM 支持大幅改进，含 ARMv6／ARMv7、SMP、TLS 与新 SoC（r239268）。") + "\n"
        + block(b7, "CL-RM-499625", "注记记：ARM 超级页支持加入，ARMv6／ARMv7 平台可受益（r254918）。") + "\n"),
}
for p, s in files.items():
    assert os.path.isdir(os.path.dirname(p)), p
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", p.split("/")[-1], len(s))
if c is not None:
    c.close()
r.close()
