# -*- coding: utf-8 -*-
"""008-6 g6-b032 · V36 11.6.1 T318 填充（2023 Journal 日本 PC-98 文，ref 1875）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b032-008-6"
now = "2026-12-09 05:00:00"
SRC = ("SATO H. FreeBSD in Japan: a trip down memory lane and today's reality[J]. "
       "FreeBSD Journal, 2023(May/June).[2026-12-09].")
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
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 V36 补证批 b032）\n\n"
            f"{abstract}引文出处：{SRC}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 11\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("102", "The differences between PC-9800 and IBM-PC/AT", "written.")
b2, q2 = cut("102", "Although it was \nactively maintained until 2010", "CD-ROM drive.")
b3, q3 = cut("102", "Before the 12.0-RELEASE in 2018", "removed.")

EVS = [
    ("EV-SUP-005652", b1, q1, "Sato 文记：PC-9800 与 IBM-PC/AT 的差异在引导阶段、内存布局、I/O 端口映射与设备；硬件相关例程写好后移植版维护容易。", 0.9),
    ("EV-SUP-005653", b2, q2, "同文记：pc98 积极维护至 2010，在 FreeBSD 引导器移除软盘支持时降为 Tier-2；多数型号不支持 CD-ROM 引导。", 0.9),
    ("EV-SUP-005654", b3, q3, "同文记：在 2018 年 12.0-RELEASE 之前，pc98 支持被移除。", 0.9),
]
CLS = [
    ("CL-RM-499687", "Sato 文记 PC-9800 与 IBM-PC/AT 的差异集中在引导阶段、内存布局、I/O 端口映射与设备，硬件例程写好后维护容易——pc98 的技术可维护性不低。", "EV-SUP-005652"),
    ("CL-RM-499688", "同文记 pc98 积极维护至 2010，在引导器移除软盘支持时降为 Tier-2，且多数型号不支持 CD-ROM 引导——降档由引导介质变化触发。", "EV-SUP-005653"),
    ("CL-RM-499689", "同文记 2018 年 12.0-RELEASE 之前 pc98 支持被移除——从降档到移除相隔数年，退出以版次节点为准。", "EV-SUP-005654"),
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

P = [
    "平台退出不是一次性决定，而是一条有触发点的长线。2023 年 Journal 的日本文章用 pc98 写了一例：PC-9800 与 IBM-PC/AT 的差异在引导阶段、内存布局、I/O 端口映射与设备；硬件相关例程写好之后，移植版维护并不难。",
    "引文 A 说明“技术可维护”不等于“值得维护”：差异明确、维护可行，但平台仍有生命周期。可维护性只是退出的前提之一，不是豁免。",
    "引文 B：尽管积极维护到 2010 年，它在 FreeBSD 从引导器移除软盘支持时降为 Tier-2；多数型号不支持从 CD-ROM 引导。触发点不是“用户少”，而是“引导介质变了”。",
    "这句把退出判据具体化：当平台依赖的介质或接口被基本系统放弃，平台就被动降档；降档不是惩罚，而是承诺随能力收缩。",
    "引文 C：2018 年 12.0-RELEASE 之前，支持被移除。从 Tier-2 到移除，又隔了数年；退出因此是“降档—等待—移除”的三段式，而不是突然宣布。",
    "thesis 说“退出以版次公告为准”，pc98 正是：降档与移除都落在版次节点（软盘支持移除、12.0 之前），可核对。",
    "与 15.7 的对照：15.0 退役 i386、armv6 与 32 位 powerpc，是同一机制的更大规模应用；先降档、再移除的节奏一致。",
    "与 11.1.x 的关系：11.x 章的主线是 arm64 进入；pc98 退出是同一时期的另一面——平台版图一边扩张、一边收缩。",
    "判据的公开化也值得说：文章写明触发点（软盘支持移除）与时间（2010 降档、2018 前移除），读者可复核；这比“因故停止支持”有用。",
    "限度：文章是日本社区视角的回顾，pc98 只是案例；其他平台的退出理由可能不同。本节只按文章记 pc98 的三段式，不推广为所有平台通则。",
    "小结：pc98 的退出是“技术差异可维护—引导介质变化触发降档—数年后移除”的三段式；退出以版次节点为准，判据公开可核。",
    "pc98 的案例还说明平台退出与代码删除不同步：降档后代码仍在树里，只是不再保证；移除才删代码。中间那段是给用户的迁移窗口。",
    "窗口期的长短由维护者判断：pc98 从 2010 降档到 2018 前移除，八年；15.0 的 32 位平台从 13.0 上调默认到 15.0 退役，约五年。窗口不是固定值。",
    "判据的公开化还有一层好处：用户可以据此规划。看到软盘引导被移除，pc98 用户就知道自己的平台进入倒计时；这比突然收到不再支持通知更可预期。",
    "从项目治理看，退出需要有人拍板：降档是分级调整，移除是删除代码；两者都要经过团队与版次流程。文章只写结果，过程可从版次节点反推。",
    "pc98 的日本特殊性也值得一提：它是日本市场特有的 PC 架构，支持它意味着额外的板级与设备驱动；当日本用户转向 IBM-PC/AT，维护成本与用户规模同时变化，退出因此顺理成章。",
    "与 11.6.2 及 11.6.3 的分工：11.6.1 记退出的三段式案例，11.6.2 记退出判据如何公开，11.6.3 记退出后的维护责任。本节只负责案例与节奏。",
    "退出还牵动文档与镜像：pc98 的安装文档、镜像与包在降档后逐步停更；用户能看到的支持首先从文档消失，然后才是代码。",
    "从 11.x 章的整体看，pc98 的退出与 arm64 的进入构成同一枚硬币的两面：平台版图的收缩与扩张同时发生，11.x 因此是换血而非单纯扩张；两条线并置，才看得出“离开传统 PC 中心位置”不是修辞，而是版图重排的实际过程；这一段史，正好落在 11.x 的窗口内。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第11章-FreeBSD 11.x：FreeBSD 离开传统 PC 的中心位置（2016–2018）/11.6-历史平台开始系统性退出/"
p = BASE + "11.6.1-历史平台的系统性退出.md"
s = (fm("11.6.1", "11.6", "旧平台按支持成本系统性退出，退出以版次公告为准。",
        "2026-12-09 g6-b032 以 2023《FreeBSD Journal》Sato 文（ref 1875，L3）填充")
     + "# 11.6.1 历史平台的系统性退出\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n" + qlines(q3) + "\n\n"
     + block(b1, "CL-RM-499687", "文章记：PC-9800 与 IBM-PC/AT 差异在引导、内存、I/O、设备，维护可行。") + "\n"
     + block(b2, "CL-RM-499688", "文章记：pc98 维护至 2010，软盘引导移除时降 Tier-2。") + "\n"
     + block(b3, "CL-RM-499689", "文章记：12.0-RELEASE 前 pc98 支持被移除。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", p.split("/")[-1], len(s))
if c is not None:
    c.close()
r.close()