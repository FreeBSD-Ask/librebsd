# -*- coding: utf-8 -*-
"""008-6 g6-b013 · V17 4.1.1 / 4.1.5 T318 填充：S3 写库 + 生成正文。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)

BATCH = "supp-V17-b013-008-6"
now = "2026-12-08 22:40:00"
SRC_NOTE = ("Torvalds L, Diamond D. Just for Fun: The Story of an Accidental Revolutionary[M]. "
            "New York: HarperCollins, 2001. ISBN: 0-06-662072-6.")
DISC = ("以上为当事人一手记载，属过程性证据，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def blk(bi):
    return r.execute("select id, block_content from fulltext_blocks where reference_id='822' and block_index=?", [bi]).fetchone()


def cut(bi, a, b):
    bid, t = blk(bi)
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\u00ad" not in q, bi
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bi, cid, abstract):
    return (
        f"<!-- DOC_MINE: ref822#{bi} -->\n"
        f"**学术记载**（证据等级：L4，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-08 V17 补证批 b013）\n\n"
        f"{abstract}引文出处：{SRC_NOTE}；引文按 L4 纪律：{DISC}\n"
    )


def fm(sub, thesis, note):
    return ("---\nstatus: filled\nvolume: 17\nchapter: 4\nsection: 4.1\n"
            f"subsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("139", "I studied at", "in June 2000.)")
b2, q2 = cut("495", "I felt a bit uneasy about leaving school", "In the end, my feelings didn't even matter.")
b3, q3 = cut("139", "But that first year was a blur", "for a new game.")
b4, q4 = cut("139", "That will happen next year. All year.", "social services for a year.")
assert all(len(x) >= 180 for x in (q1, q2, q3, q4)), [len(x) for x in (q1, q2, q3, q4)]

EVS = [
    ("EV-SUP-005570", b1, q1, "托瓦兹记自己在大学读了八年，只取得硕士学位；并注明不把 2000 年 6 月校方授予的荣誉博士计入。", 0.9),
    ("EV-SUP-005571", b2, q2, "托瓦兹记未完成硕士即赴美实习感到不安，不愿被视为退学生，并提及外祖父（教授）的影响。", 0.85),
    ("EV-SUP-005572", b3, q3, "托瓦兹记大学第一年往返于讲座与卧室之间，卧室堆满书与计算机设备，读书与写程序在同一空间交替。", 0.9),
    ("EV-SUP-005573", b4, q4, "托瓦兹记芬兰男性须服兵役八个月或民役一年，他选择读完一年大学后再入伍。", 0.9),
]
CLS = [
    ("CL-RM-499598", "托瓦兹自 1988 年入学起在赫尔辛基大学共读八年，仅得硕士学位；2000 年 6 月的荣誉博士不计入——修业年限以当事人自述在案。", "EV-SUP-005570"),
    ("CL-RM-499599", "未完成硕士即赴美实习一事曾令托瓦兹不安，他不愿被视为退学生，并自述此念与教授外祖父的记忆有关——学位未竟的心理位置以自述在案。", "EV-SUP-005571"),
    ("CL-RM-499600", "托瓦兹记大学第一年是讲座与卧室之间的通勤，卧室堆满书与计算机设备，读书、写程序交替——学业与工程在同一生活空间并行。", "EV-SUP-005572"),
    ("CL-RM-499601", "芬兰男性须服兵役八个月或民役一年；托瓦兹选择先读完一年大学再入伍，使学制节奏出现错位——服役与学业的时序安排以自述在案。", "EV-SUP-005573"),
]

for ev, bid, q, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:822", f"block:references_fulltext:{bid}", q, "en", fact, "quote", None, None, conf, now, now])
for cid, txt, ev in ([] if SKIP_S3 else CLS):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L4", "引文逐字自 Just for Fun；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P411 = [
    "本节交代北欧学制的学位与年限框架，但史料来自当事人自述而非校方规程，因此只能给出“他个人如何走过这套学制”的轮廓。托瓦兹 1988 年进入赫尔辛基大学，自述在学共八年，最终只取得硕士学位；他特意补一句：不把 2000 年 6 月校方授予的荣誉博士算在内。这一句看似玩笑，实则把“学位”与“荣誉”分开，避免读者误把后来的荣誉当作学制内的成果。",
    "八年这个数字需要与芬兰学制的常规年限并置才有意义。按北欧通行结构，硕士阶段本不必耗时八年；他的八年并非制度要求，而是个人节奏与外部机会共同拉长的结果——其间有服兵役、有 Linux 项目的兴起、有赴美实习的插曲。本节因此不把八年写成“学制年限”，而写成“一个人的实际修业时长”，两者不是一回事。",
    "硕士学位论⽂的完成时点可作为年限的锚。自述记他是在一个长周末写完论文，赶在送妻子去医院分娩前几分钟交上去；女儿 Patricia 于 1996 年 12 月 5 日出生。把这两个时间点并置，可见“毕业”与“为人父”几乎是同一周的事——学制的终点不是仪式，而是被生活事件挤出来的一个时点。",
    "未完成硕士就先赴美实习，是他自己承认的犹疑之处。他记当时对“没读完硕士就离开学校”感到不安，不愿被视为退学生，并说这念头大概来自对教授外祖父的记忆。这段自述的价值在于它显示：学位对他不是纯粹的功能凭证，而带有家族与身份的重量；正因如此，他后来仍把论文写完。",
    "自述里“学分”只出现一次，且是用来说明第一年“修满了该修的学分”，此后不再以学分进度为叙述轴。这一细节本身就是史料特征：他对学制的记忆以事件为刻度（入学、服役、写论文、女儿出生），而不是以学期与学分累计为刻度。据此类叙述去复原“标准学制”会失真，但据以复原“他如何走过学制”则恰好够用。",
    "把八年摊开看，可辨认的段落大致是：入学与第一年（1988—1989）、服役（约一年）、返校后的课程年（1990 年秋有 C and Unix 课）、购机与写内核（1991）、赴美实习与论文（至 1996 年 12 月）。这些段落并非等长，也不按学制 calendar 排列，而是按事件密度分布；本节据此把“八年”理解为一个被事件填满的容器，而非一段连续的在校时间。",
    "与 4.1.5 的分工须说明：本节只及“学位—年限—论文”的制度侧，服役造成的时序错位归 4.1.5。两节共用同一批自述，但取段不同：本节取八年、论文与“不愿退学”的段落，4.1.5 取服役选择与第一年生活的段落，避免同一引文在两节重复。",
    "本节因此只把“八年”当作一个可核的自述数字，不作制度评价；若要判断这套学制是否低效，须先取得校方的年限统计与毕业率数据，那属于 4.1.6 的范围。",
    "若把本节与 4.1.6 合看，可见同一件事的两面：本节给出当事人对年限的记忆，4.1.6 给出校方对学制的记载；两者若有出入，应以后者校准前者，而不是反过来。这一优先次序适用于全卷的制度类小节，本节先行标出。",
    "限度：本节所述年限、论文时点与荣誉博士均出自回忆，属 L4 过程性证据；芬兰学制的正式年限（学士／硕士的法定学期数与学分要求）须以教育部或赫尔辛基大学校方文件为准，本节不作制度层面的断言。凡涉及“芬兰学制如何规定”的问题，留待 4.1.6 以校方资料处理。",
]

P415 = [
    "学程错位在本节有具体所指：芬兰男性公民须服兵役八个月或民役一年，多数人在高中毕业后随即入伍；托瓦兹却选择先读一年大学再服役。这一选择使他的学制节奏与同侪不同——别人的服役在入学前，他的服役插在学业中间。错位不是意外，而是他自己权衡后的安排。",
    "他给出的理由很朴素：先读一年大学再入伍“更说得通”。自述里没有更多解释，但从后文可以看出，这一年恰好是他把兴趣从课程转向机器的时段。错位因此具有双重效果：一方面学业被兵役打断，另一方面打断之前的这一年，正是工程兴趣成形的窗口。",
    "第一年的生活形态值得细写。他记那一年是讲座与卧室之间不断的电车通勤；卧室里堆满书与计算机设备，他躺着读科幻小说，扔到地上换物理教材，再起身坐到计算机前为新游戏写程序。学业与工程不被分隔在两个场所，而在同一张床与同一张桌子之间交替。这种空间上的重叠，是“工程窗口”能在学业缝隙里打开的物质条件。",
    "服役本身在自述中着墨不多，但制度面交代得清楚：芬兰给两条路——服兵役八个月，或民役一年；除非有强烈的宗教理由或其他重大理由，否则绕不过去。他觉得民役“不对劲”，于是选了兵役。这段交代把“错位”从个人偏好还原为制度约束下的选择：可选项只有两个，他只是调整了先后。",
    "把错位与工程窗口连起来看，可以得到一个克制的判断：兵役造成的空档并未中断他的技术积累，反而在时间上把“课程年”与“项目期”分开——先用一年确认兴趣，服役回来再进入课程与自学的深水区。这一节奏与 4.2.3／4.2.4 所述的课程与购机正好衔接，但本节只记时序，不据此推断因果。",
    "按自述顺序推算，服役插在入学后的第二年前后，早于 1990 年秋的“C and Unix”课程与 1991 年初的购机。这个先后很关键：它意味着他接触 Unix 与购置机器时，兵役已经结束，学业进入后半段。错位因此不是持续的干扰，而是一次性的时间挪移；挪移之后，学业与工程反而靠得更近。此项时序系据自述推算，精确年月须以入伍记录核对。",
    "另一面是心理节奏。第一年“修满学分”之后，自述承认此后再未重现那种规整；用他的说法，学业“急转直下”。把这句话与服役、与写内核并置，可见所谓“错位”同时是学业评价的下滑与技术投入的上升——两条曲线在同一时期反向而行。本节只记录这一反向，不把它解释为“因技术而废学业”的单向因果。",
    "与 4.1.1 的分工：4.1.1 处理学位与年限（八年、论文、荣誉博士），本节处理服役造成的时序与第一年的生活形态。两节引文取自不同段落，不重复引用；若读者要查“他为何读八年”，答案分散在 4.1.1 的论文时点与本节的服务时序两处。",
    "最后一点方法论提醒：以“错位”为题的叙述容易滑向传奇化，仿佛兵役反而促成了后来的项目。本节不取此说——可考的只有时序与空间形态，“反而促成”属于后见之明的因果倒装；把它写成就了两者都不真实。",
    "限度：服役时长（八个月／一年）与选择理由均出自回忆，属 L4 过程性证据；芬兰兵役法的具体条文与他的入伍、退伍日期须以官方记录核对。本节据自述立骨架，不把“八个月”当作法定精确值使用。",
]

BASE = ("05-卷册大纲/第17卷-Minix 的世界：一间教室、一位作者与一所大学（1987–1991）"
        "/第4章-芬兰大学制度与 Linus Torvalds/4.1-芬兰大学制度与赫尔辛基学制/")

files = {
    BASE + "4.1.1-芬兰大学的学制框架.md": (
        fm("4.1.1", "北欧学制的学位与年限框架，框架的说明供人物章铺陈。",
           "〔新增：152 号文 §五（2026-10-22 批）；2026-12-08 g6-b013 以 Just for Fun 原文（ref 822，L4）填充，题名以 title-design 真值“学位与修业年限”为准〕")
        + "# 4.1.1 芬兰大学的学制框架\n\n" + "\n\n".join(P411) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block("139", "CL-RM-499598", "托瓦兹记在大学共读八年、仅取得硕士学位，并注明不把 2000 年 6 月的荣誉博士计入。") + "\n"
        + block("495", "CL-RM-499599", "托瓦兹记未完成硕士即赴美实习时感到不安，不愿被视为退学生，并提及教授外祖父的影响。") + "\n"),
    BASE + "4.1.5-学制与个人节奏的错位.md": (
        fm("4.1.5", "服役与学业使学制节奏错位，错位处恰是工程起跑的窗口。",
           "〔新增：152 号文 §五（2026-10-22 批）；2026-12-08 g6-b013 以 Just for Fun 原文（ref 822，L4）填充，题名以 title-design 真值“学程错位与工程窗口”为准〕")
        + "# 4.1.5 学制与个人节奏的错位\n\n" + "\n\n".join(P415) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block("139", "CL-RM-499600", "托瓦兹记大学第一年往返于讲座与卧室，卧室堆满书与计算机设备，读书写程序交替。") + "\n"
        + block("139", "CL-RM-499601", "托瓦兹记芬兰男性须服兵役八个月或民役一年，他选择读完一年大学后再入伍。") + "\n"),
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