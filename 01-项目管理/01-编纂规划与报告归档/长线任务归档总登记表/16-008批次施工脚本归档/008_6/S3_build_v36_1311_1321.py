# -*- coding: utf-8 -*-
"""008-6 g6-b030 · V36 13.1.1 / 13.2.1 T318 填充（2023 Journal Ed Maste 文，ref 1875）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b030-008-6"
now = "2026-12-09 03:00:00"
SRC = ("MASTE E. AArch64: bringing a new FreeBSD architecture to Tier-1[J]. FreeBSD Journal, "
       "2023(May/June).[2026-12-09].")
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(bi, a, b):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='1875' and block_index=?", [bi]).fetchone()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid, cid, abstract):
    return (f"<!-- DOC_MINE: ref1875#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 V36 补证批 b030）\n\n"
            f"{abstract}引文出处：{SRC}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 13\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("134", "The 64-bit Arm architecture", "how we got here.")
b2, q2 = cut("139", "arm64 was available as a Tier-2", "to build.")
b3, q3 = cut("134", "Tier-1 references fully-supported", "experimental \narchitectures.")
b4, q4 = cut("134", "The documented Tier-1 status refers primarily", "across updates.")

EVS = [
    ("EV-SUP-005644", b1, q1, "Ed Maste 文记：AArch64（arm64）于 2021 年获 Tier-1 地位。", 0.9),
    ("EV-SUP-005645", b2, q2, "同文记：arm64 曾以 Tier-2 架构存在，社区试验并修缮构建失败的 ports。", 0.9),
    ("EV-SUP-005646", b3, q3, "同文记：支持分三层——Tier-1 完全支持，Tier-2 开发或小众，Tier-3 实验。", 0.9),
    ("EV-SUP-005647", b4, q4, "同文记：Tier-1 指项目对该架构的保证——发行制品、预编译包、安全团队支持、跨更新向后兼容。", 0.9),
]
CLS = [
    ("CL-RM-499679", "Ed Maste 2023 年文记 AArch64（arm64）于 2021 年获 Tier-1 地位——13.0 时代完成一级平台晋升。", "EV-SUP-005644"),
    ("CL-RM-499680", "同文记 arm64 曾以 Tier-2 架构存在，社区试验并修缮构建失败的 ports——晋升前有明确的 Tier-2 阶段。", "EV-SUP-005645"),
    ("CL-RM-499681", "同文记 FreeBSD 支持分三层：Tier-1 完全支持、Tier-2 开发或小众、Tier-3 实验——分层由官方文档固定。", "EV-SUP-005646"),
    ("CL-RM-499682", "同文记 Tier-1 指项目对该架构的保证：发行制品、预编译包、安全团队支持、跨更新向后兼容——档位是承诺而非评级。", "EV-SUP-005647"),
]

for ev, bid, q, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:1875", f"block:references_fulltext:{bid}", q, "en", fact, "quote", "2023-05-01", "month", conf, now, now])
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

P1321 = [
    "13.2.1 的核心事实，2023 年 Ed Maste 的文章用一句写出：AArch64（arm64）于 2021 年获 Tier-1 地位。2021 对应 13.0 的发行周期，所以 thesis 说“13.0 把 64 位 ARM 升为一级平台”，在时点上是成立的。",
    "这句话也解开了 2016 年那期 Journal 留下的疑问。2016 年的封面写 enabled as Tier 1，说的是项目目标与早期努力；2023 年的回顾才给出正式时点——2021。两者不矛盾，前者是进行时，后者是完成时。",
    "晋升之前有明确的 Tier-2 阶段。文章记：arm64 曾以 Tier-2 架构存在，社区成员试验并发现构建失败的 ports，逐个修复或按需排除。这段说明 Tier-2 不是“二等公民”，而是晋升前的试验场。",
    "Tier-2 的工作量值得记：ports 树有 3 万多个第三方软件包，其中不少有架构相关特性；arm64 要晋升，先要让关键包能构建。修缮工作由社区与关键开发者承担，文章点名 Mark Linimon。",
    "晋升不是宣布，而是补齐。文章后文列出工具链（LLD 链接器）、ports 与包集合、各团队同意、硬件生态四项；每一项都要时间。2021 这个年份，是四项都过关的年份。",
    "与 11.1.x 的衔接：11.1.1 记 11.0 纳入 arm64（当时是 Tier-2），本节记 2021 晋升 Tier-1。两节合看，arm64 的发行史分两段：先进入发行，再升为一级。",
    "与 11.1.3 的对照：11.1.3 引的 2016 年 Journal 给了 Tier-1 的定义（自举＋包集合），本节引的 2023 年文章给了时点（2021）。定义与年表互补，缺一不可。",
    "与 13.1.1 的分工：13.1.1 记三层体系本身（Tier-1／2／3 的定义与保证），本节记 arm64 这一案例的晋升年表。体系与个案，两节各写一面。",
    "U-14 的处置：2016 年与 2023 年的说法冲突，本批以 2023 年回顾文为准，13.2.1 的 thesis 不改；U-14 可标“已解”。这一裁决的依据是文章明确写 obtained Tier-1 status in 2021，且与 13.0 发行周期一致。",
    "限度：文章是基金会技术主管的回顾，不是官方公告；正式声明由 core team 作出（文章亦记此点）。本节只按文章记“2021 获 Tier-1”与“11.0／Tier-2 阶段”两项事实，不替官方补公告原文。",
    "小结：AArch64 升为核心平台，在 2023 年的回顾文里有两条：2021 年获 Tier-1、此前以 Tier-2 存在并修缮 ports。13.0 的 thesis 与时点相符，2016 年的 enabled 是进行时而非完成时。",
    "为什么晋升要四年（2016 目标到 2021 正式）？文章的四项条件给出答案：工具链、ports、团队、硬件，每一项都不是一年能补齐的。",
    "工具链一项最典型：LLD 链接器在 2016 年底才成为系统链接器，arm64 是第一个用 LLD 的架构；没有它，Tier-1 的完整工具链就不成立。",
    "包集合一项需要硬件：Tier-1 要求按周构建包，基金会为此购买 Ampere 服务器；没有构建能力，预编译包的承诺就是空话。",
    "团队同意一项最容易被忽略：ports、包管理、安全、release engineering、core 五个团队都要点头；core 还要作正式声明。晋升因此是组织动作，不只是技术动作。",
    "硬件生态一项是隐性的：中端开发机长期缺位，SoftIron OverDrive 1000 停产后更紧；直到树莓派 4、Ampere Altra 等出现，价位谱才补齐。这一层解释了为什么是 2021 而非更早。",
    "与 13.2.2 的衔接：13.2.2 记能力对等（ISO、linux ABI），本节记地位晋升（Tier-1）；两节合看，arm64 的核心平台既有制度承认，也有能力支撑。",
    "ports 修缮的规模也可以量化：文章说 3 万多个包，架构相关特性普遍；arm64 从 Tier-2 到 Tier-1，等于把这 3 万个包的构建状态逐一确认。这是晋升最重的一项。",
    "安全团队的支持一项容易被低估：Tier-1 要求对安全公告提供源码与二进制更新；arm64 要进 Tier-1，安全团队就得为它维护勘误流程。这是长期承诺，不是一次性工作。",
    "core 的正式声明是最后一步：技术与组织条件都齐后，由 core 宣布平台为 Tier-1。文章把这一步写在团队段落末尾，说明宣布是结果而非起点。这也解释了为什么 2016 年的 enabled 与 2021 年的 obtained 可以并存：前者是工程目标，后者是组织完成，两者相隔五年，正好是补齐四项条件的时间，也是 arm64 从工程目标走到制度地位的实际耗时，整整五年之久，无法压缩。",
]

P1311 = [
    "13.1 讲多架构的分层，2023 年的文章给了最清楚的三层定义：FreeBSD 支持分三层——Tier-1 是完全支持的架构，Tier-2 是开发中或小众的架构，Tier-3 是实验性架构。",
    "这三层不是性能评级，而是支持承诺的档位。文章紧接着说：Tier-1 指项目对该架构的保证，包括生成发行制品、提供预编译包、安全团队支持、以及跨更新的向后兼容目标。",
    "“保证”二字是关键：Tier-1 的承诺是双向的——项目承诺资源，架构承诺稳定；Tier-2 与 Tier-3 没有这些承诺，所以可以“开发中”或“实验”。分层由官方文档固定，不随口头表态变动。",
    "分层的判据也写在文章里：Tier-1 隐含硬件可用性——项目不明确要求平台广泛可得，但实践中 Tier-1 需要多种价位的硬件存在；因为 FreeBSD 靠社区与厂商共同维护硬件支持。",
    "还有一条是自举：Tier-1 平台要能自己构建内核、C 运行时、用户态工具与其余基本系统。自举是底线，没有它，平台只能靠交叉编译续命。",
    "把判据合看，分层不是“谁更重要”，而是“谁被承诺”：发行制品、预编译包、安全支持、向后兼容四项保证，加上硬件与自举两项前提，构成 Tier-1 的实际内容。",
    "与 13.1.2 的分工：13.1.1 记三层体系与判据，13.1.2 记判据如何合成与档位如何微调；本节先立框架，下一节再谈调整。",
    "与 13.2.1 的分工：13.2.1 记 arm64 晋升的个案，本节记体系本身。个案证明体系在运作，体系解释个案为何需要那么多年。",
    "与 11.1.3 的呼应：11.1.3 引 2016 年文章给的定义（自举＋完整 Ports 包集合），本节引 2023 年文章给的三层与四项保证；两处定义互为补充，2016 年偏重“包”，2023 年偏重“承诺”。",
    "限度：文章引的是 committers-guide 的平台分级页，但未逐条抄录判据；本节只按文章记“三层定义”与“四项保证＋两项前提”，不把文章转述当成政策全文。",
    "小结：多架构的稳定分层，在 2023 年的文章里有两条：三层定义（完全支持／开发或小众／实验）与 Tier-1 的四项保证（制品、包、安全、兼容）加两项前提（硬件、自举）。分层由官方文档固定，档位即承诺。",
    "三层体系的规模效应也值得说：Tier-1 架构越少，承诺越集中；越多，资源越分散。13.x 的稳定分层，本质是给承诺定量——哪些架构值得全资源，哪些只给开发资源。",
    "Tier-2 的定位是开发中或小众，这句话给两类平台留了位置：正在晋升的（arm64 当年）与长期小众的（如某些嵌入式）。同一个档位，两种命运，判据在维护者而非标签。",
    "Tier-3 的实验则是明确的不承诺：可以存在，但不保证制品与安全支持。把实验性写进分级，等于给探索留了合法空间，也把风险讲清楚。",
    "文章引的 committers-guide 分级页本身是公开文档，这一点重要：档位不是内部口径，而是对外承诺。用户可以据此判断某架构能否用于生产。",
    "与 15.7 的对照：15.0 退役 32 位平台，正是分级体系运作的结果——Tier-2 的维护成本超过收益，档位下调直至退出。13.1 的分层与 15.7 的退役是一条线的两端。",
    "分层还影响文档与测试：Tier-1 的文档要随发行更新，Tier-2 可以滞后；测试覆盖也按档位分配。这些工程后果不在文章里，但由承诺一词可推。",
    "档位表的固定还有一个副作用：晋升与降级都要走文档修订，不能私下改。这使分层成为可追溯的治理记录，而不是维护者的口头共识。",
    "对读者而言，读架构史要先问当时是几级：同一架构在不同版本的档位可能不同，功能与承诺也随之不同；这一点在读旧文时尤须留意。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第13章-FreeBSD 13.x：现代 FreeBSD 的基本轮廓定型（2021–2023）/"
files = {
    BASE + "13.1-多架构体系从扩张进入稳定分层/13.1.1-多架构的稳定分层.md": (
        fm("13.1.1", "13.1", "13.x 把多架构从扩张转入稳定分层，分层由档位表固定。",
           "2026-12-09 g6-b030 以 2023《FreeBSD Journal》Ed Maste 文（ref 1875，L3）填充")
        + "# 13.1.1 多架构的稳定分层\n\n" + "\n\n".join(P1311) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block(b3, "CL-RM-499681", "文章记：三层为 Tier-1 完全支持／Tier-2 开发或小众／Tier-3 实验。") + "\n"
        + block(b4, "CL-RM-499682", "文章记：Tier-1 的保证含发行制品、预编译包、安全支持、向后兼容。") + "\n"),
    BASE + "13.2-AArch64 从新加入的平台成为核心系统平台/13.2.1-AArch64 升为核心平台.md": (
        fm("13.2.1", "13.2", "13.0 把 64 位 ARM 升为一级平台，核心平台由此更替。",
           "2026-12-09 g6-b030 以 2023《FreeBSD Journal》Ed Maste 文（ref 1875，L3）填充；U-14 据此定谳")
        + "# 13.2.1 AArch64 升为核心平台\n\n" + "\n\n".join(P1321) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block(b1, "CL-RM-499679", "文章记：AArch64 于 2021 年获 Tier-1 地位。") + "\n"
        + block(b2, "CL-RM-499680", "文章记：arm64 曾为 Tier-2，社区试验并修缮 ports。") + "\n"),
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