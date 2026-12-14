# -*- coding: utf-8 -*-
"""008-6 g6-b012 · V17 4.2.3 / 4.2.5 T318 填充：S3 写库 + 生成正文。"""
import duckdb
import os
SKIP_S3 = os.environ.get("SKIP_S3") == "1"

HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)

BATCH = "supp-V17-b012-008-6"
now = "2026-12-08 21:30:00"
SRC = "SRC-ref:822"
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
        f"**学术记载**（证据等级：L4，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-08 V17 补证批 b012）\n\n"
        f"{abstract}引文出处：{SRC_NOTE}；引文按 L4 纪律：{DISC}\n"
    )


def fm(sub, thesis, note):
    return ("---\nstatus: filled\nvolume: 17\nchapter: 4\nsection: 4.2\n"
            f"subsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


# ---------- 切段 ----------
b1, q1 = cut("215", "we had a VAX running VMS.", "was a way of testing the waters of Unix.")
b2, q2 = cut("218", "The University of Helsinki sprang for a sixteen-user license", "so it wasn't really a problem.")
b3, q3 = cut("108", "At times we lived with my dad and his girlfriend", "we didn't have a lot of money.")
b4, q4 = cut("130", "In the case of Norssen High School", "tell jokes in Latin")
assert all(len(x) >= 200 for x in (q1, q2, q3, q4)), [len(x) for x in (q1, q2, q3, q4)]

EVS = [
    ("EV-SUP-005566", b1, q1, None, None,
     "托瓦兹记 1990 年秋学年起赫尔辛基大学首度提供 Unix；此前首年教学机为 VAX/VMS，学校另购 MicroVAX 跑 Ultrix 作为过渡。", 0.9),
    ("EV-SUP-005567", b2, q2, None, None,
     "托瓦兹记学校为 MicroVAX 购十六用户许可，故“C and Unix”课程限三十二人；授课教师亦是 Unix 新手。", 0.9),
    ("EV-SUP-005568", b3, q3, None, None,
     "托瓦兹记父母离异后他与妹妹 Sara 轮流与父母同住，家庭经济拮据。", 0.9),
    ("EV-SUP-005569", b4, q4, None, None,
     "托瓦兹记芬兰中学不分重点班、每校有特色科目，Norssen 高中的特色是拉丁语。", 0.9),
]
CLS = [
    ("CL-RM-499594", "1990 年秋学年起赫尔辛基大学首度提供 Unix；作者首年所用教学机为 VAX/VMS，学校另购 MicroVAX 运行 Ultrix 作为过渡——教学机型的更替以当事人自述在案。", "EV-SUP-005566"),
    ("CL-RM-499595", "赫尔辛基大学为 MicroVAX 只购十六用户许可，“C and Unix”课程因此限三十二人；授课教师同为 Unix 新手，课程边教边编——首门系统课程的规模与形态以自述在案。", "EV-SUP-005567"),
    ("CL-RM-499596", "父母离异后，托瓦兹与妹妹 Sara 轮流与父母同住，家庭经济拮据——家庭结构与其物质处境以当事人自述在案。", "EV-SUP-005568"),
    ("CL-RM-499597", "芬兰中学不分重点班，各校设特色科目；Norssen 高中的特色是拉丁语，作者称拉丁语比学芬兰语与英语更有趣——母语与语言教育的环境以自述在案。", "EV-SUP-005569"),
]

for ev, bid, q, ed, ep, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, SRC, f"block:references_fulltext:{bid}", q, "en", fact, "quote", ed, ep, conf, now, now])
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

# ---------- 4.2.3 正文 ----------
P423 = [
    "首门系统课程在本节指 1990 年秋的“C and Unix”课程，它的意义不在于课程表上多了一门课，而在于赫尔辛基大学第一次把 Unix 放进了教学环境。此前他的首年课程用的是 VAX/VMS：托瓦兹对它的评语是难用、工具少、不易连上当时跑在 Unix 上的互联网，连查一个文件多大都不便。学校后来另购 MicroVAX 跑 DEC 的 Ultrix，作为向 Unix 过渡的试探。教学机型的这一段更替，是理解“首门系统课程为何在此时出现”的前提。",
    "课程的规模被硬件许可直接限定。学校为 MicroVAX 只买了十六个用户的许可，于是“C and Unix”课限三十二人入学——自述里给出的算法是十六人白天用、十六人夜间用。这个数字把“课程”从教学大纲还原为一份资源分配方案：能上机的人数不是由选课意愿决定，而是由机器许可决定。对后来写系统的人来说，这种稀缺恰好强化了“自己弄一台机器”的动机。",
    "课程形态也值得记录。授课教师本人也是 Unix 新手，开课前即坦承这一点；他读书只比学生快一章，而学生常常一次跳读三章，于是提问变成了“考老师读到没有”的游戏。托瓦兹说整门课是“边教边编”，但第一小时就让人看清 Unix 背后有一以贯之的哲学，其余部分只是细节。这段描述的价值在于它保留了课程的不完备：系统的初遇不是经由成熟教材的顺次讲授，而是师生同时摸索。",
    "教材是另一条线索。他自述在暑期即购入 Tanenbaum 的《Operating Systems: Design and Implementation》，希望抢跑；书中讨论的 Minix 是一个小型的 Unix 克隆，作为教学工具写成。读完导论、理解了 Unix 哲学与能力之后，他决定弄一台能跑 Unix 的机器。于是课程、教材、机器三者在这一个暑假串成一线：课程给出场景，教材给出模型，机器给出试验场。",
    "需要区分的是“课程”与“自学”的边界。自述里，课程提供的是许可、上机时间与一位同样在学的教师；真正的系统知识来自教材与在机器上的试验。这一分工解释了他后来为何能在课程之外迅速转入内核层面的工作——课程给的是入口，不是全部。本节因此把“首门系统课程”定位为入口事件，而不把它写成知识来源的全部。",
    "与 4.2.4 的分工须说明：本节止于课程与教材，购机与自写程序归 4.2.4。两节时间相邻（1990 年秋课程、1991 年初购机），但证据面不同：本节取课程与教材的自述，4.2.4 取购机金额、配置与终端模拟工程的自述。",
    "三十二人的限额还有一层含义：它把同侪限定在一个很小的圈子里。同一门课的同学、同一位边学边教的老师、同一台十六用户的 MicroVAX，构成他 1990 年秋的全部系统经验来源。这种“小而紧密”的环境与后来通过新闻组结识的分布式同侪形成对照，两者之间的过渡，正好发生在购机前后。",
    "这条线索还解释了“首门课程”与“首台机器”的先后。课程在前（1990 年秋），机器在后（1991 年 1 月），中间隔着他在暑期读完整本教材、以及用 Sinclair QL 拨号连校内 Unix 的几个月。也就是说，他先以“借用他人机器”的方式把课学完，再以“自有机器”的方式把学分之外的东西做下去。这一先后顺序是理解 4.2.4 的钥匙：购机不是课程的前置条件，而是课程之后的分岔。",
    "最后是限度。课程人数、许可数与教师情形均出自当事人多年后的回忆，属 L4 过程性证据；若需精确的课程档案（开课学期、选课名单、设备清单），应另取赫尔辛基大学校方文档核对。本节据自述立骨架，不把回忆中的数字当作教务记录使用。",
]

# ---------- 4.2.5 正文 ----------
P425 = [
    "家庭与母语环境是本节的两条线索，它们在同一段自述里交织。托瓦兹记父母离异后，他与妹妹 Sara 有时随父亲与女友住，有时 Sara 随父亲而他随母亲，有时两人都随母亲；他补了一句意味深长的话：瑞典语里没有“dysfunctional family”（失能家庭）的对应说法。这句语言学的旁注，恰好说明家庭形态与语言环境在他这里是同一件事。",
    "经济处境是家庭线索的物质面。自述说离婚之后家里钱不宽裕；他最鲜明的记忆之一，是母亲不得不在手头特别紧时，把唯一的一笔投资——赫尔辛基电话公司的一股股票——拿去典当。他记得有一次陪母亲去当铺，觉得难为情。这段记忆之所以值得写入物质条件，是因为它给出了“购机”一节的经济背景：后来那台分期付款的 386，并不是在一个宽裕家庭里顺手买的。",
    "母语环境要分两层看。其一是家庭语言：他家属芬兰瑞典族，瑞典语是母语环境的一部分，这解释了他为何在赫尔辛基大学计算机主修里遇到“全系只有另一个瑞典语学生”的情形（该情形归 4.2.1 与 4.1 节处理）。其二是学校语言：芬兰中学不分重点班，每所学校设一门特色科目；他所在的 Norssen 高中特色是拉丁语，他称拉丁语比学芬兰语与英语更有趣。",
    "语言与技术的关联不宜夸大，但也不必抹去。他自述英语长期是“典型的芬兰式英语”，是妹妹 Sara 常拿他的英语开玩笑，才逼得他改进；母亲也会取笑他。这条线索说明：后来用英语写邮件、发公告、参与国际协作的能力，不是天赋，而是家庭内部的日常纠正练出来的。把它写进“母语环境”，比单列一节“英语学习”更贴近史料。",
    "需要守住的分寸是：本节只处理“家庭结构与语言环境如何被当事人记住”，不据此推断性格或成就的因果。自述提供的是一组可点验的事实——轮流居住、经济拮据、瑞典语家庭、拉丁语特色校、英语被纠正——而不是一套解释模型。把这些事实排好，比给它们安一个“因此他成为…”的因果链更符合史料。",
    "家庭线索的另一端是父亲：购机时是父亲帮他把机器运回家（详见 4.2.4），更早买 Sinclair QL 时他也向父亲借过钱。这些零散记载表明，家庭在他的技术路径上不只是背景，而是具体的资源来源——尽管自述从不把它写成“支持”，只写成一件件做过的事。",
    "还有一层：语言在这里也是记忆的容器。他提到瑞典语里没有“失能家庭”这个说法，语气不是抱怨，而是观察——一种语言缺少某个词，意味着那套社会分类不以此组织。把这句话放回家庭叙述，就能看出他谈家庭时用的是语言学者的眼光：先看词有没有，再看事如何被说。这种对“表述—概念”关系的敏感，与后来在技术讨论里反复辨析用词的习惯，隐隐相通，但本节只记线索，不作因果断言。",
    "与 4.1 节的分工：4.1 讲制度（学制、课程、资助），本节讲家庭与语言；两者在“他如何进入大学”上交汇，但证据面不同，本节不重复学制叙述。与 4.2.1 的分工：4.2.1 立早年行迹骨架（机器序列与地理坐标），本节补家庭结构与语言环境这一层。",
    "限度说明：家庭细节与语言经历均出自多年后的回忆，属 L4 过程性证据；涉及具体年份、住址与学校名称者，若要作精确编年，应另取户籍、校方或传记材料核对。本节据自述立骨架，凡自述未及者留白。",
]

BASE = ("05-卷册大纲/第17卷-Minix 的世界：一间教室、一位作者与一所大学（1987–1991）"
        "/第4章-芬兰大学制度与 Linus Torvalds/4.2-Linus Torvalds 生平行迹/")

files = {
    BASE + "4.2.3-首门课程与系统初遇.md": (
        fm("4.2.3", "首门系统课程带来初遇，初遇的记述见本人回忆。",
           "〔新增：152 号文 §五（2026-10-22 批）；2026-12-08 g6-b012 以 Just for Fun 原文（ref 822，L4）填充，题名以 title-design 真值“首门系统课程”为准〕")
        + "# 4.2.3 首门课程与系统初遇\n\n" + "\n\n".join(P423) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block("215", "CL-RM-499594", "托瓦兹记 1990 年秋学年起赫尔辛基大学首度提供 Unix；此前首年教学机为 VAX/VMS 跑 VMS，学校另购 MicroVAX 跑 Ultrix。") + "\n"
        + block("218", "CL-RM-499595", "学校为 MicroVAX 只购十六用户许可，“C and Unix”课程因此限三十二人；授课教师亦为 Unix 新手。") + "\n"),
    BASE + "4.2.5-家庭与母语环境的影响.md": (
        fm("4.2.5", "家庭与双语环境的影响有痕可循，影响的评估保持克制。",
           "〔新增：152 号文 §五（2026-10-22 批）；2026-12-08 g6-b012 以 Just for Fun 原文（ref 822，L4）填充，题名以 title-design 真值“家庭与母语环境”为准〕")
        + "# 4.2.5 家庭与母语环境的影响\n\n" + "\n\n".join(P425) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block("108", "CL-RM-499596", "托瓦兹记父母离异后他与妹妹 Sara 轮流与父母同住，家庭经济拮据，母亲曾典当唯一股票。") + "\n"
        + block("130", "CL-RM-499597", "托瓦兹记芬兰中学不分重点班、每校设特色科目，Norssen 高中的特色是拉丁语。") + "\n"),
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