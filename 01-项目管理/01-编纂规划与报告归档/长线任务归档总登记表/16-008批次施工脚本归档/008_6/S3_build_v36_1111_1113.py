# -*- coding: utf-8 -*-
"""008-6 g6-b024 · V36 11.1.1 / 11.1.3 T318 填充（2016 FreeBSD Journal ARM 专号，ref 1793）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b024-008-6"
now = "2026-12-08 22:00:00"
SRC = ("FreeBSD Journal[J]. 2016(5/6). （ARMv8 专号；WAFAA A. ARMv8 enabled as Tier 1 architecture: "
       "a collaborative development project）[2026-12-08].")
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(bi, a, b):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='1793' and block_index=?", [bi]).fetchone()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid, cid, abstract):
    return (f"<!-- DOC_MINE: ref1793#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-08 V36 补证批 b024）\n\n"
            f"{abstract}引文出处：{SRC}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 11\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("5", "FreeBSD support for the ARM architecture", "network infrastructure standpoint.")
b2, q2 = cut("12", "The Path to FreeBSD 11", "required of a Tier-1 architecture.")
b3, q3 = cut("3", "A Tier", "many years.")
b4, q4 = cut("15", "The driver was tested with 1, 10, and 40", "using 4 CPU cores.")

EVS = [
    ("EV-SUP-005620", b1, q1, "2016《FreeBSD Journal》记：ARM 支持历来是 grassroots affair；ARMv8 使 ARM 系统扩展到企业市场（服务器与网络基础设施）。", 0.9),
    ("EV-SUP-005621", b2, q2, "同刊记：当时正在准备把 FreeBSD/arm64 端口纳入即将发布的 11.0，补齐 Tier-1 架构所需属性。", 0.9),
    ("EV-SUP-005622", b3, q3, "同刊编者按给出 Tier-1 定义：自举（self-hosting）＋完整 Ports 第三方包集合；达 Tier-1 是重要里程碑。", 0.9),
    ("EV-SUP-005623", b4, q4, "同刊记 ThunderX 网络驱动经 1／10／40 Gbps 测试，4 核可饱和 10 Gbps 发送路径（iperf3，TCP 四线程）。", 0.9),
]
CLS = [
    ("CL-RM-499655", "2016 年《FreeBSD Journal》记 ARM 的 FreeBSD 支持历来是 grassroots affair，ARMv8 使 ARM 系统扩展到企业市场（服务器与网络两条线）——ARM 支持模式由社区自发转向厂商协作。", "EV-SUP-005620"),
    ("CL-RM-499656", "同刊记 FreeBSD/arm64 端口正为即将发布的 FreeBSD 11.0 做准备，补齐 Tier-1 架构所需属性——arm64 排进 11.0 发行目标。", "EV-SUP-005621"),
    ("CL-RM-499657", "2016 年《FreeBSD Journal》编者按给出 Tier-1 定义：能自举，且拥有完整 Ports 第三方包集合；达 Tier-1 是重要里程碑，代表多年承诺。", "EV-SUP-005622"),
    ("CL-RM-499658", "同刊记 ThunderX 网络驱动经 1、10、40 Gbps 测试，系统可用 4 个 CPU 核在发送路径饱和 10 Gbps——新架构的网络门槛以实测在案。", "EV-SUP-005623"),
]

for ev, bid, q, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:1793", f"block:references_fulltext:{bid}", q, "en", fact, "quote", "2016-06-01", "month", conf, now, now])
for cid, txt, ev in ([] if SKIP_S3 else CLS):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P1111 = [
    "2016 年 5／6 月号《FreeBSD Journal》的封面标题就是 ARMv8: A COLLABORATIVE PROJECT ENABLED AS TIER 1 ARCHITECTURE。编辑部的开篇把背景讲清楚：ARM 架构的 FreeBSD 支持历来是 grassroots affair，对大量嵌入式平台有效；ARMv8 发布后，ARM 系统扩展到企业市场，服务器与网络两条线都要。",
    "这段引文的信息量在 grassroots 到 enterprise 的转折：ARM 支持不是新事，但过去是爱好者与嵌入式社区推动；ARMv8 让它进入企业采购的视野，支持模式随之从社区自发转向厂商协作。",
    "第二段引文给出 11.0 的准备状态：The Path to FreeBSD 11——当时正在准备把 FreeBSD/arm64 端口纳入即将发布的 11.0，补齐 Tier-1 架构所需属性。这句话把“进入发行体系”写成一个进行中的工程，而不是既成事实。",
    "“即将发布”与“正在准备”两个措辞值得注意：2016 年 5／6 月号出版时，11.0 尚未发布（当年 10 月），文章写的是预期；研究 11.0 的 arm64 地位，须以最终发行注记与制品为准，不能把“准备”读成“已发行”。",
    "但“纳入 11.0”这一句本身是硬信息：目标版本明确，端口不是泛泛的“未来支持”，而是排进了下一个发行。这与 10.x 时期 arm64 只作为开发目标的状态不同。",
    "协作模式也写在文章里：FreeBSD Foundation、ARM Inc.、Cavium 共同出钱出人；ARM 在 FreeBSD 内部缺开发专长，靠合作补上。11.x 的架构扩张因此不是单靠社区，而是基金会与芯片商的组合。",
    "与 13.2 的关系需要辨析：2016 年这篇文章说 ARMv8 已 enabled as Tier 1，13.0 注记又说 arm64 promoted to Tier-1 for FreeBSD 13。两处说法冲突，本节只按 2016 年材料记“11.0 纳入”，不替 13.0 圆场；冲突记入 U-14。",
    "与 11.1.3 的分工：本节记“进入发行体系”的时间与协作背景，11.1.3 记“发行门槛”的技术条目（Tier-1 定义、测试、网络）。两节共用同一期 Journal，取文不同。",
    "发行件的证据也在同期文章里：release engineering 产出 AArch64 快照安装介质与虚拟机镜像，快照在 freebsd-snapshots 列表公告，路径含 11.0-CURRENT/aarch64。这些细节说明“进入发行体系”有制品支撑。",
    "限度：Journal 是基金会刊物，属行业文献而非官方发行注记；文章对 11.0 的时间判断是预期，最终以 11.0 注记为准。本节只按文章记“grassroots 到 enterprise、纳入 11.0、三方协作”三项事实。",
    "小结：AArch64 进入发行体系，在 2016 年的 Journal 里有三条：ARM 支持从社区走向企业、arm64 端口排进 11.0、基金会与 ARM／Cavium 协作。三条合起来，才是“进入”的实态；至于 Tier-1 的正式时点，见 11.1.3 与 U-14。",
    "为什么是 2016 年？ARMv8 服务器芯片（ThunderX）在 2014—2015 上市，ARM 需要操作系统伙伴，FreeBSD 需要企业市场。两边的时间窗在 2016 年对上，才有了这期专号与 11.0 的目标。",
    "文章里有一句值得记的自陈：ARM 在 FreeBSD 内部缺开发专长，有兴趣的人多，真正懂的人少。这句坦白解释了为什么必须三方协作——不是选择，而是能力缺口。",
    "基金会在这类合作中的角色也值得注意：它出钱、出人、做协调，但不拥有代码；代码仍进 FreeBSD 树。这种“基金会搭台、厂商出人”的模式，后来在 RISC-V 等架构上重复出现。",
    "对发行工程而言，新架构进入发行意味着构建、镜像、签名、公告四条流水线都要跑通；文章提到快照公告与镜像路径，正是这四条线的痕迹，虽然它没有逐条命名。",
    "研究 11.x 的架构史，还应把“纳入 11.0”与“Tier-1 正式时点”分开：纳入是排期，Tier-1 是分级；两者可能同年，也可能不同年。2016 年的文章把两者混在一句里，读者须自己拆开。",
    "版本节点上还有一个对照：据文章目标，11.0 是把 arm64 纳入正式发行的一步，而 10.x 的 arm64 只在开发分支；这条线为 13.x 的“核心平台”讨论提供了起点，也说明 13.0 的 promoted 说法若成立，只能是再分级而非首次进入。发行体系这一说法还包含支持承诺：进入发行意味着安全公告与勘误覆盖该架构；文章没有直接写这一层，但它列出的 RE 与安全官硬件，正是承诺的前提。",
]

P1113 = [
    "新架构要进发行体系，门槛是什么？2016 年 Journal 的编者按给了一个定义：Tier 1 架构须能自举（self-hosting），并拥有完整的 Ports 第三方包集合；达到 Tier 1 是重要里程碑，意味着多年承诺。",
    "这个定义把门槛拆成两条：自举（能自己构建自己）与包覆盖（Ports 能装齐）。前者是启动与工具链，后者是生态；两条都过，才算一级架构。thesis 所说“启动、网络与包支持”，在本节对应为自举与包覆盖，网络另由驱动条目支撑。",
    "第二段引文给出网络侧的证据：ThunderX 的网络驱动经 1、10、40 Gbps 连接测试，系统用 4 个 CPU 核可在发送路径饱和 10 Gbps，测试工具是 iperf3，TCP 四线程。",
    "为什么网络算门槛？企业市场买的是服务器与网络设备；没有可用的高速网络驱动，架构只能做开发板。文章把 1／10／40 Gbps 与 4 核饱和写进测试结果，等于把“网络支持”从“有驱动”提升到“有性能”。",
    "“自举”这一条也值得展开：self-hosting 意味着用该架构自己编译基本系统；交叉编译只能应急，长期维护必须自举。Tier-1 定义把它放在第一条，说明它是发行体系的底线。",
    "“完整 Ports 包集合”是第二条，也是最难的一条：包不是源码，要有人构建、测试、修 Port；一个架构的包覆盖到齐，意味着 ports 团队与提交者都投入了。这解释了 Tier-1 为何是“多年承诺”。",
    "文章还列了通往 11.0 的具体工作：文档更新、跑 FreeBSD 测试套件并修失败、为 release engineering 与安全官采购安装硬件、验证安装流程。这些条目正是门槛的操作化——每条都能验收。",
    "与 11.1.1 的分工：11.1.1 记进入发行体系的时间与协作，本节记门槛的定义与验收条目。两节合看，才能回答“为什么 11.0 是节点”：不是宣布，而是把 Tier-1 的属性逐条补齐。",
    "与 13.2 的冲突仍要记：若 2016 年已 enabled as Tier 1，13.0 的 promoted 就需另解（再确认？重新分级？）。本节只按 2016 年材料记门槛定义，不裁决时点；裁决留 U-14。",
    "限度：Journal 不给 Tier-1 的官方判据全文（那在平台政策文档里），也不给包覆盖的具体数字；本节只按文章记“自举、包覆盖”两条与“测试、硬件、安装验证”三项操作条目。",
    "小结：新架构的发行门槛，2016 年的 Journal 写作两条定义（自举、Ports 包覆盖）加三项验收（测试套件、RE 硬件、安装验证），网络侧另有 ThunderX 驱动的实测。四条合起来，正是 thesis 所说“启动、网络与包支持”的注记依据。",
    "把 Tier-1 的两条定义与三项验收并列，可以看到门槛不是一纸公告，而是一张检查表：自举、包覆盖、测试、硬件、安装。每项都能被 release engineering 复核，这是 FreeBSD 平台治理的特点。",
    "包覆盖这一条还有一层经济含义：Ports 由志愿者维护，某架构的包要齐，意味着要有足够多愿意为该架构构建的提交者；厂商赞助能补一时，长期仍要靠社区。",
    "网络测试的数字也值得细读：40 Gbps 连接测过，但只声称 10 Gbps 饱和；这说明文章区分“链路能力”与“实测吞吐”，没有把 40G 说成已达标。",
    "测试工具 iperf3 与四线程 TCP 是当时的标准做法；把它写进文章，等于给出可复现的验收条件——读者可以按同样参数复测。这种写法比“性能优异”有用得多。",
    "与 13.2.1 的关系需要再说一句：13.2.1 的 thesis 把 Tier-1 晋升归于 13.0，而 2016 年的材料说 11.0 已 enabled；在 U-14 裁定前，13.2.1 维持 skeleton，不用 2016 材料替它补证。",
    "把测试套件一条放大看：跑 suite 并修失败，是 Tier-1 验收里最耗时的部分；它要求架构维护者对所有失败分类、修复或标注。文章把它列为准备工作之一，说明“能启动”远不等于“可发行”。",
    "安装流程验证一条同样具体：介质要能在目标硬件上装完并启动；没有硬件，验证只能靠模拟。文章提到为 RE 采购硬件，正是为了让这一步可做。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第11章-FreeBSD 11.x：FreeBSD 离开传统 PC 的中心位置（2016–2018）/11.1-AArch64 进入正式发行体系与系统版图扩张/"
files = {
    BASE + "11.1.1-AArch64 进入发行体系.md": (
        fm("11.1.1", "11.1", "11.0 加入 64 位 ARM 支持，AArch64 进入正式发行体系。",
           "2026-12-08 g6-b024 以 2016《FreeBSD Journal》ARMv8 专号（ref 1793，L3）填充")
        + "# 11.1.1 AArch64 进入发行体系\n\n" + "\n\n".join(P1111) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block(b1, "CL-RM-499655", "2016 Journal 记：ARM 支持由 grassroots 走向企业市场（服务器与网络）。") + "\n"
        + block(b2, "CL-RM-499656", "同刊记：FreeBSD/arm64 端口正为 11.0 发布做准备、补齐 Tier-1 属性。") + "\n"),
    BASE + "11.1.3-新架构的发行门槛.md": (
        fm("11.1.3", "11.1", "新架构须具备启动、网络与包支持才可入发行体系。",
           "2026-12-08 g6-b024 以 2016《FreeBSD Journal》ARMv8 专号（ref 1793，L3）填充")
        + "# 11.1.3 新架构的发行门槛\n\n" + "\n\n".join(P1113) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block(b3, "CL-RM-499657", "同刊编者按：Tier-1 须自举＋完整 Ports 包集合，达 Tier-1 是里程碑。") + "\n"
        + block(b4, "CL-RM-499658", "同刊记：ThunderX 网络驱动 1／10／40 Gbps 实测，4 核饱和 10 Gbps。") + "\n"),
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