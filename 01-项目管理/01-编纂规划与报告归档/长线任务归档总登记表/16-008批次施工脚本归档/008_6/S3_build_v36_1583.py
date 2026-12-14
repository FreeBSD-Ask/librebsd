# -*- coding: utf-8 -*-
"""008-6 g6-b029 · V36 15.8.3 T318 填充（2023 Journal 容器镜像文，ref 1982）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b029-008-6"
now = "2026-12-09 02:00:00"
SRC = "RABSON D. FreeBSD container images[J]. FreeBSD Journal, 2023(Nov/Dec).[2026-12-09]."
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(bi, a, b):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='1982' and block_index=?", [bi]).fetchone()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid, cid, abstract):
    return (f"<!-- DOC_MINE: ref1982#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 V36 补证批 b029）\n\n"
            f"{abstract}引文出处：{SRC}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 15\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("27", "While these images are useful", "are installed.")
b2, q2 = cut("28", "A larger issue is credibility", "images are trustworthy.")
b3, q3 = cut("28", "I plan to proto-", "ward.")

EVS = [
    ("EV-SUP-005641", b1, q1, "2023 文章记：这些镜像有用，但装哪些包是相当随意的选择（fairly arbitrary）。", 0.9),
    ("EV-SUP-005642", b2, q2, "同文记：更大问题是可信度——镜像放在作者个人仓库（docker.io／quay.io），用户没有理由相信其可信。", 0.9),
    ("EV-SUP-005643", b3, q3, "同文记：作者计划为 release 构建基础设施加原型，把容器镜像构建纳入既有 pkgbase 框架。", 0.9),
]
CLS = [
    ("CL-RM-499676", "2023 年《FreeBSD Journal》记镜像装哪些包是相当随意的选择——集合边界由镜像作者裁量，而非由发行版统一决定。", "EV-SUP-005643"),
    ("CL-RM-499677", "同文记镜像放在作者个人仓库，用户没有理由相信其可信——集合定义权下放后，背书责任出现缺口。", "EV-SUP-005642"),
    ("CL-RM-499678", "同文记作者计划把容器镜像构建纳入既有 pkgbase 框架与 release 基础设施——集合定义权部分向项目回流。", "EV-SUP-005643"),
]

for ev, bid, q, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:1982", f"block:references_fulltext:{bid}", q, "en", fact, "quote", "2023-11-01", "month", conf, now, now])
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
    "集合化不只是技术变化，它重新分配了职责。2023 年那篇容器镜像文把这一点写成三重自陈：镜像里的包选择是 fairly arbitrary；作者把镜像放在自己的 docker.io 与 quay.io 仓库；项目若要改变，应把镜像构建纳入 release 基础设施。",
    "引文 A（fairly arbitrary）：镜像有用，但装哪些包是相当随意的选择。这句承认了镜像作者的裁量权——集合的边界由他定，而不是由发行版定。",
    "裁量权转移就是职责转移：过去发行版决定装什么，现在镜像作者决定；作者可能是一个人、一个公司或一个社区，项目不再是唯一的集合定义者。",
    "引文 B（credibility）：更大的问题是可信度——镜像放在作者的个人仓库，潜在用户没有理由相信它可信；即便包来自 FreeBSD 仓库，镜像也不被项目签名或支持。",
    "这段把职责转移的代价写清楚：定义权下放，信任却没有下放；用户要信任一个个人仓库，成本比信任官方发行版高得多。集合化的组织含义，首先是一句“谁来背书”。",
    "引文 C（release infrastructure）：作者计划给 release 构建基础设施加原型，把容器镜像构建纳入既有 pkgbase 框架，以推动这件事。",
    "这句是“职责回流”的方向：个人镜像解决可用性，项目基础设施解决可信度；把镜像构建纳入 release，等于把集合定义权部分收回，但以包化的方式收回。",
    "thesis 说“职责部分转给包维护者”，2023 年的材料补了另一半：一部分转给镜像作者，一部分仍待项目收回。组织含义因此不是单向的，而是下放与回流的摆动。",
    "与 15.8.1 及 15.8.2 的分工：15.8.1 记概念（发行版转集合），15.8.2 记技术（三层管理面），本节记组织（谁定义、谁背书）。三层各有一节，合起来才是集合化的完整论述。",
    "与 15.1.x 的呼应：pkgbase 把 base 拆成包，包维护者的职责随之增加；镜像作者再在包之上做选择，职责链变成包维护者、镜像作者、用户。链越长，背书越难。",
    "限度：文章是个人实践报告，不是项目治理文件；作者的计划是否落地，须看后续 release 工程。本节只按文章记“任意选择、个人仓库、拟纳入 release”三项事实。",
    "小结：集合化的组织含义，在 2023 年的文章里有三条：镜像作者的裁量权、个人仓库的可信度缺口、把镜像构建纳入 release 的意向。职责部分下放、部分待收回，这就是超出技术层的部分。",
    "镜像作者的身份也影响职责分配：如果是个人，背书能力有限；如果是公司，背书可能带商业条件；如果是社区，背书需要治理结构。文章作者是个人，所以可信度问题最尖锐。",
    "把镜像构建纳入 release 的另一层意义是版本对齐：官方 release 有固定版本号与签名，镜像若由 release 工程产出，就能与包集合同版本、同签名。文章只提基础设施，这层对齐是本节按逻辑指出的。",
    "职责链变长还有一个副作用：问题定位变难。用户装了镜像，出问题要判断是包、镜像层还是镜像作者的配置；链上每一环都可能被指为责任方。",
    "从 15.1 到 15.8 的线索可以收束：pkgbase 把 base 拆成包（15.1），包化带来生命周期风险（15.2），升级与维护统一（15.3），发行版概念衰减（15.8.1），管理面三层（15.8.2），最后职责重分配（15.8.3）。六节其实是一条链，本节正处在链尾的职责分配端，并由此收束全链。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）/15.8-15.x：FreeBSD 从“发行版”走向“可管理的系统软件集合”/"
p = BASE + "15.8.3-集合化的组织含义.md"
s = (fm("15.8.3", "15.8", "集合化把发行职责部分转给包维护者，组织含义超出技术层。",
        "2026-12-09 g6-b029 以 2023《FreeBSD Journal》容器镜像文（ref 1982，L3）填充")
     + "# 15.8.3 集合化的组织含义\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n" + qlines(q3) + "\n\n"
     + block(b1, "CL-RM-499676", "文章记：镜像装哪些包是 fairly arbitrary 的选择。") + "\n"
     + block(b2, "CL-RM-499677", "文章记：镜像在个人仓库，用户没有理由相信其可信。") + "\n"
     + block(b3, "CL-RM-499678", "文章记：拟把镜像构建纳入 release 基础设施与 pkgbase 框架。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", p.split("/")[-1], len(s))
if c is not None:
    c.close()
r.close()