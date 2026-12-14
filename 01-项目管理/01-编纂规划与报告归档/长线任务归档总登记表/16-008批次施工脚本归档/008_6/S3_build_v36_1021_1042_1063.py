# -*- coding: utf-8 -*-
"""008-6 g6-b017 · V36 10.2.1 / 10.4.2 / 10.6.3 T318 填充。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b017-008-6"
now = "2026-12-08 14:00:00"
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
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-08 V36 补证批 b017）\n\n"
            f"{abstract}引文出处：{SRC_NOTE}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 10\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("Berkeley yacc (byacc) has been imported", "flex 2.5.37. (r250881)")
b2, q2 = cut("BSD-licensed version of cpio(1)", "still installed as gcpio .")
b3, q3 = cut("The maximum amount of memory the FreeBSD kernel can address", "from 1TB to 4TB. (r254466)")
b4, q4 = cut("UFS filesystems can now be enlarged", "without interruption of service. (r243246)")
b5, q5 = cut("Support for version 2.0 of the USB Audio reference design", "wider dynamic range. (r240609)")
b6, q6 = cut("The re(4) driver has been overhauled", "number of stability fixes.")

EVS = [
    ("EV-SUP-005591", b1, q1, "注记记：Berkeley yacc（byacc）自 invisible island 引入，带来 bison 兼容性并保留与旧版 yacc(1) 的完全向后兼容（r235723）；lex(1) 由 flex 2.5.37 取代（r250881）。", 0.95),
    ("EV-SUP-005592", b2, q2, "注记记：基于 libarchive(3) 的 BSD 许可 cpio(1) 取代 GNU cpio，GNU cpio 仍以 gcpio 名字安装。", 0.95),
    ("EV-SUP-005593", b3, q3, "注记记：amd64 内核可寻址内存上限由 1TB 提高到 4TB（r254466）。", 0.95),
    ("EV-SUP-005594", b4, q4, "注记记：UFS 可在挂载读写状态下用 growfs(8) 扩容，注记明言对虚拟机特别有用（r243246）。", 0.95),
    ("EV-SUP-005595", b5, q5, "注记记：USB 音频参考设计 2.0 版支持加入，新设备应支持更高带宽、采样率与动态范围（r240609）。", 0.95),
    ("EV-SUP-005596", b6, q6, "注记记：re(4) 大修并新增 WOL；vr(4) 大修并可在所有架构工作；wpi(4) 更新稳定性修复。", 0.95),
]
CLS = [
    ("CL-RM-499626", "FreeBSD 10.0 引入 Berkeley yacc（byacc），带来 bison 兼容并保留旧 yacc 的完全向后兼容（r235723）；lex(1) 由 flex 2.5.37 取代（r250881）——解析器生成器在构建系统内重新排位。", "EV-SUP-005591"),
    ("CL-RM-499627", "10.0 以基于 libarchive(3) 的 BSD 许可 cpio(1) 取代 GNU cpio，同时把 GNU cpio 以 gcpio 名字保留安装——默认工具替换保留兼容退路。", "EV-SUP-005592"),
    ("CL-RM-499628", "10.0 把 amd64 内核可寻址内存上限从 1TB 提高到 4TB（r254466）——宿主可分配内存的天花板随之抬高。", "EV-SUP-005593"),
    ("CL-RM-499629", "10.0 的 UFS 可在挂载读写状态下用 growfs(8) 扩容，注记明言对虚拟机特别有用、可不中断服务加盘（r243246）——宿主存储密度可在线调整。", "EV-SUP-005594"),
    ("CL-RM-499630", "10.0 加入 USB 音频参考设计 2.0 版支持，新设备应具备更高带宽、采样率与动态范围（r240609）——既有类别按新规范升级。", "EV-SUP-005595"),
    ("CL-RM-499631", "10.0 对 re(4)、vr(4)、wpi(4) 做维护性更新：re(4) 大修并加 WOL，vr(4) 大修并支持所有架构，wpi(4) 修稳定性——硬件清单的维护动作以结果入注记。", "EV-SUP-005596"),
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

P1021 = [
    "10.0 对默认工具做了一轮排位：不是简单删除，而是把某些工具换成 BSD 版或从别的项目引入，并把这些选择写进构建系统。发行注记在 Userland Changes 下连列条目，byacc、flex、bmake、cpio 等都在其中；本节取 byacc、flex 与 cpio 三条。",
    "第一组是解析器生成器。注记记：Berkeley yacc（byacc）已从 invisible island 引入，为 yacc(1) 带来 bison 兼容性，同时保留与旧版 yacc(1) 的完全向后兼容（r235723）；lex(1) 由 flex 2.5.37 取代（r250881）。两条相邻，讲的是同一件事的两半。",
    "这两个工具是构建系统的基础件：yacc 与 lex 生成语法分析与词法分析代码，几乎所有带解析器的程序都依赖它们。把它们换掉，等于换掉构建链的一节；受影响的不只是单个命令，而是所有在树内构建这类程序的路径。",
    "byacc 的写法值得细读。注记强调两点：bison 兼容性与完全向后兼容。前者让习惯 GNU bison 的代码能编译，后者让旧 yacc 语法不被破坏。取舍在这里很清楚：换实现，但不换接口；兼容性写在注记里，等于承诺给所有依赖方。",
    "lex 换 flex 是另一条线。注记只给一句“lex(1) has been replaced by flex 2.5.37”，没有解释理由；从结果看，基本系统不再自带 lex 的原实现，而由 flex 承担同名命令。版本号写进注记，说明这一条按具体版本验收。",
    "为什么这算“重新排位”而不是“替换”？因为 yacc 与 lex 在构建系统里有固定位置：Makefile 调用它们，生成 .c 文件。换实现后，命令名与调用方式不变，变的是代码来源、许可与维护者。排位调整的是“谁来提供这一节”，不是“这一节是否存在”。",
    "第二组是默认用户工具。注记记：基于 libarchive(3) 的 BSD 许可 cpio(1) 取代了 GNU cpio；同时注明 GNU cpio 仍以 gcpio 的名字安装。这一条没有给 r 号，写法却把“许可与维护成本”的权衡写得最直白。",
    "写法直白在哪里？主命令换成 BSD 版，旧 GNU 版不删除，改名 gcpio 保留。前者回应许可，后者回应兼容；两条同时满足，代价是基本系统里多一个二进制。注记用一句话承认这个代价，没有把它藏起来。",
    "“写入构建系统”还有一层：cpio 被安装流程使用，替换它意味着安装介质与安装脚本也要跟着验证。注记不写验证细节，但“still installed as gcpio”这句说明项目知道有人依赖旧行为，才留了退路。",
    "把这些条目合看，10.0 的默认工具排位遵循一条共同规则：接口不动、实现可换、旧版留退路（能留则留）。byacc 保 yacc 兼容、flex 顶 lex 名、cpio 留 gcpio——三种做法不同，规则相同。",
    "与 10.1.3 的分工：10.1.3 处理 GNU patch、sort、ar、ranlib、bc、dc 的替换账，本节处理构建系统的解析器生成器与 cpio 这一组；两节都属工具替换，但本节强调“写进构建系统”的那一面。",
    "限度：注记未给 byacc 与 flex 的许可文本，也未给 cpio 替换的提交号；这些须回核源码树与提交记录。本节只按注记记“换了什么、保留了什么”，不评价性能与兼容性的实际差异。",
    "排位的长期效果要到 10.7 与 10.8 才看得清：当默认工具链整体从 GNU 系转向 BSD 系，构建系统的自举就不再依赖外部 GNU 工具。本节只记 10.0 这一步，不做整体结论。",
    "byacc 的引入还有一层治理含义：yacc 是 AT&T 时代的工具，接口早已稳定；换一个实现，风险主要在边缘语法。注记用完全向后兼容来描述，说明项目把边缘语法当作验收重点——兼容不是笼统承诺，而是逐条可比。",
    "cpio 的 gcpio 保留还改变了文档写法：手册页与命令查找会出现两个名字，用户须知道 gcpio 指旧版。注记把这一点写明，等于把兼容代价转成可查询的事实，而不是留给用户自己发现。",
    "flex 与 byacc 的组合也提示：解析器生成器的替换不必成对。yacc 侧保留旧名换实现，lex 侧连实现带名字一起换；两种做法并存，说明排位是按工具逐个决定的，不是整套打包。",
]

P1042 = [
    "10.0 的宿主能力不只有 bhyve 这条准入线，还有资源分配的两项具体安排：内核可寻址内存上限从 1TB 提到 4TB（r254466），以及 UFS 可在挂载读写状态下用 growfs 扩容（r243246）。前者决定单机上限，后者决定运行中调整的能力。",
    "内存上限一条写得极简：amd64 内核可寻址的最大内存量从 1TB 增加到 4TB。它属内核变化，不是虚拟化专条，但对宿主角色意义直接——宿主能管理的内存上限，决定它能承载多少客户机、每台给多少。",
    "为什么 4TB 与宿主有关？bhyve 客户机的内存来自宿主；宿主内核能寻址多少，是资源分配的天花板。10.0 把天花板抬高四倍，等于把单机可分配的客户机内存总量抬高四倍。注记没有把两条写在一起，本节把它们并读。",
    "growfs 一条更具体：注记记 UFS 文件系统现在可以在挂载读写状态下用 growfs(8) 扩容，并明确说这对虚拟机特别有用，可以在不中断服务的情况下增加硬盘空间（r243246）。",
    "“不中断服务”是关键词。宿主的存储往往给客户机用；扩容若须卸载或停机，密度与可用性都受损。能在挂载状态下扩容，等于把加盘从停机操作变成在线操作。注记把“especially useful for virtual machines”写进正文，目标场景不言自明。",
    "两条合看，资源分配的两个面向各有落点：内存上限决定密度上限，在线扩容决定密度调整的代价。注记没有用“密度”这个词，但两条都在为密度服务；本节把它们放在一起，是为了让“分配策略影响密度”有具体所指。",
    "与 10.4.1 的分工：10.4.1 记准入线（CPU 特性与 virtio 配套），本节记资源分配（内存上限与存储扩容）；10.4.3 记虚拟化与容器的分工。三节共用同一份注记，取句不同。",
    "还有一层限定：内存上限条目带 amd64 标记，说明 4TB 是平台相关能力，不是全架构统一。读者若把它当成“FreeBSD 10.0 全平台支持 4TB”，就超出了注记的范围。本节保留这个限定，不代原文放大。",
    "growfs 条目没有写版本限制，但“mounted read-write”是硬条件：只读挂载或未挂载的情形不在注记承诺内。这类条件在资源分配里很重要——能不能在线扩，取决于文件系统当时的状态。",
    "从制度角度看，资源分配不是一组参数，而是一组默认值与边界：内核给多少、文件系统能扩多大、扩容要不要停机。10.0 把两条边界各推了一步，宿主角色的可行性随之提高。",
    "限度：注记只记两条能力，未给 4TB 的实际测试配置，也未给 growfs 的底层限制（如 UFS2 与 soft updates 的组合）；这些须回核手册页。本节不作性能与容量的外推。",
    "与 10.6 的关系需要点明：内存与存储属硬件资源，10.6 处理新硬件如何进入系统；本节处理已有资源如何分配给宿主与客户机。两者一为“进来”，一为“分配”，合起来才是宿主角色的完整图景。",
    "小结：宿主角色要求资源分配可隔离，10.0 的两条安排分别抬高上限、降低调整成本；这就是“分配策略影响密度”在注记层面的具体形态。",
    "4TB 这一条还牵出一个老问题：32 位与 64 位平台的差异。注记只标 amd64，说明上限提升依赖 64 位地址空间，i386 侧的实际上限不受益。宿主角色在 10.0 时点因此仍是 64 位平台的事，这一点在部署选型时比数字本身更重要。",
    "growfs 的在线扩容还有操作顺序的要求：先扩分区或卷，再扩文件系统；注记只讲文件系统一层，未讲分区层。读者若把“可在线扩”理解成“任何情形都能扩”，就漏掉了前置条件。",
    "把两条放回 10.0 的版本背景：这是 FreeBSD 转向 64 位为主的时期，内存上限与在线扩容同时出现并非巧合——宿主角色要成立，硬件与文件系统两侧都要跟上。",
]

P1063 = [
    "10.0 的硬件条目不全是新增支持，还有一大类是维护动作：驱动重写、稳定性修复、新规范跟进。发行注记把它们分列在 Multimedia Support 与 Network Interface Support 下，读法与前两节不同——这里看的是谁在维护、维护到什么程度。",
    "USB 音频一条属跟进规范：注记记 USB 音频参考设计 2.0 版的支持已加入；新设备应支持更高带宽、更高采样率与更宽动态范围（r240609）。它不是新驱动，而是既有类别升级到新版本；写法用“should support”，把期望写给设备厂商。",
    "re(4) 与 vr(4) 一段是维护账的典型：注记记 re(4) 已大修以修复多处问题，并新增 Wake On LAN 支持；vr(4) 也已大修，且现在可在所有架构上工作；wpi(4) 更新了多处稳定性修复。三段并列，都是维护动作。",
    "这段的写法值得注意：用词是“大修”“修复”“稳定性”，不是“新增”。维护责任在这里表现为持续投入，而不是一次性支持。对用户而言，这类条目不如新驱动醒目，但对长期可用性更关键。",
    "“所有架构”四个字对 vr(4) 是实质变化：驱动从限定架构走到全架构，意味着维护者要面对不同平台的差异。责任随平台扩散——这正是本节标题所指，也是 10.6.2 所述板级移植的另一面。",
    "wpi(4) 的稳定性修复没有列具体问题，注记只给结论。这种写法在发行注记里常见：维护动作以结果记，不以过程记。研究者若要追过程，须回查提交记录；注记此处未给 r 号，本节不代补。",
    "维护责任的承担者是谁？注记不写人名，只写驱动名。这提示一种分工：基本系统的硬件清单按驱动组织，每个驱动背后有维护者；清单的准确性由维护者保证，而不是由某个中央团队逐条核对。",
    "与前两节的分工：10.6.1 记新硬件怎么进来（驱动与固件两条路径），10.6.2 记 ARM 平台门槛，本节记既有硬件的维护账。三节合起来，才构成硬件清单的完整生命周期：进入、门槛、维护。",
    "维护责任的扩散还有平台维度：ARM 侧的驱动维护与 x86 侧不同，同一份清单要覆盖多个平台，维护者须按平台分工。注记里的 amd64 与 i386 标记就是这种分工的痕迹；读的时候不能把这些标记当作装饰。",
    "对读者的提示：读发行注记的硬件段，不能只看“新增”条目；大修与稳定性修复同样是硬件清单的一部分，且更能说明维护是否持续。本节的选材因此偏向后者，而不是再列一批新驱动。",
    "限度：注记不给维护者名单，也不给各驱动的支持期限；这些须回核源码树的维护者文件与各驱动的提交历史。本节只按注记记“做了什么维护”，不评价维护质量，也不推断某驱动是否仍在维护。",
    "与 10.7 的衔接：工具替换的过渡期有终点，硬件维护没有终点——清单随硬件演进持续更新。10.x 结束的是用户空间的过渡，不是硬件维护的责任；这一点常被“过渡完成”的叙述掩盖。",
    "小结：硬件清单的维护责任落在驱动维护者身上，随平台扩散而分散；10.0 的条目把这种分散状态记录在案，读者据此可以判断一项支持是“新进”还是“在维护”。",
    "USB 音频这一条还说明了“参考设计”的性质：它由 USB 规范组织发布，不是某家厂商的私有方案；FreeBSD 跟进 2.0 版，等于承诺按公开规范支持一类设备。这与 10.6.1 的 nvme 一条同一逻辑：以规范为单位，而不是以型号为单位。",
    "re(4) 的 WOL 支持是一个小而具体的功能：它要求驱动在低功耗状态下保持监听。把它写进注记，说明维护不只是修缺陷，也包括补功能；两者混在同一段里，正是维护账的常态。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第10章-FreeBSD 10.x：基本系统开始脱离传统 Unix 工具链（2014–2016）/"
files = {
    BASE + "10.2-默认工具、构建环境与用户空间的重新取舍/10.2.1-默认工具的重新排位.md": (
        fm("10.2.1", "10.2", "默认工具在许可与维护成本之间重新取舍，取舍写入构建系统。",
           "2026-12-08 g6-b017 以 FreeBSD 10.0-RELEASE 官方发行注记（ref 4091，L3）填充")
        + "# 10.2.1 默认工具的重新排位\n\n" + "\n\n".join(P1021) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block(b1, "CL-RM-499626", "注记记：byacc 引入并保 yacc 兼容（r235723），lex 由 flex 2.5.37 取代（r250881）。") + "\n"
        + block(b2, "CL-RM-499627", "注记记：BSD 许可 cpio 取代 GNU cpio，GNU cpio 保留为 gcpio。") + "\n"),
    BASE + "10.4-虚拟机宿主能力改变 FreeBSD 的运行角色/10.4.2-宿主角色的资源分配.md": (
        fm("10.4.2", "10.4", "宿主角色要求资源分配可隔离，分配策略影响密度。",
           "2026-12-08 g6-b017 以 FreeBSD 10.0-RELEASE 官方发行注记（ref 4091，L3）填充")
        + "# 10.4.2 宿主角色的资源分配\n\n" + "\n\n".join(P1042) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block(b3, "CL-RM-499628", "注记记：amd64 内核可寻址内存上限 1TB→4TB（r254466）。") + "\n"
        + block(b4, "CL-RM-499629", "注记记：UFS 可在挂载读写下 growfs 扩容，对虚拟机特别有用（r243246）。") + "\n"),
    BASE + "10.6-新硬件进入系统的方式逐渐改变/10.6.3-硬件清单的维护责任.md": (
        fm("10.6.3", "10.6", "硬件清单由驱动维护者承担，责任随平台扩散。",
           "2026-12-08 g6-b017 以 FreeBSD 10.0-RELEASE 官方发行注记（ref 4091，L3）填充")
        + "# 10.6.3 硬件清单的维护责任\n\n" + "\n\n".join(P1063) + "\n\n"
        + qlines(q5) + "\n\n" + qlines(q6) + "\n\n"
        + block(b5, "CL-RM-499630", "注记记：USB 音频参考设计 2.0 支持加入（r240609）。") + "\n"
        + block(b6, "CL-RM-499631", "注记记：re(4)／vr(4) 大修、wpi(4) 稳定性修复——维护性更新入注记。") + "\n"),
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
