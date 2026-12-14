# -*- coding: utf-8 -*-
"""008-6 g6-b105 · V54 4.5.2／4.5.3 达特茅斯提案附文与名单体例填充。

源：达特茅斯 1955 提案（已入库 ref 11610）之 block 1686505（附自述句）／1686510（Shannon 名单条）。
单节两块两 claim。取号、写 md、写库同一进程。
"""
import json
import os
import subprocess

import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
HA = ROOT + r"\04-现代研究文献\historical_claims_audit.duckdb"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V54.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V54.tsv"
B = (ROOT + r"\05-卷册大纲\第54卷-BSD 社区与相关领域人物志（1969–2026）"
     + r"\第4章-与 BSD 有可证接点的相关领域人物"
     + r"\4.5-学术与人工智能一代：McCarthy、Minsky、Perlis、Simon、Lick")
TAG = "008-6-g6-b105"
SESSION = "DESKTOP-M5P610N:main-b105"
BATCH = "supp-V54-b105-008-6"
FLBATCH = "008-6-g6-b105-v54dart-20261213"
STAMP = "2026-12-13T06:00:00"
now = "2026-12-13 06:00:00"
CITE = "MCCARTHY J, MINSKY M L, ROCHESTER N, SHANNON C E. A Proposal for the Dartmouth Summer Research Project on Artificial Intelligence[R]. 1955-08-31."
DISC = "引文按 L4 纪律：以上为当事人一手记载（提案四位发起人 1955 年原文），具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


REUSE = os.environ.get("LOCK_IDS")
if REUSE:
    cmin, cmax = [int(x) for x in REUSE.split(",")]
    print("reuse lock", cmin, cmax)
else:
    rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                        "--scope", "tag", "--tag", TAG, "--session", SESSION, "--count", "2"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
    assert cmax - cmin == 1, (cmin, cmax)
    print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)


def cut(bid, a, b):
    bc = r.execute("select block_content from fulltext_blocks where id=?", [bid]).fetchone()[0]
    i = bc.index(a)
    j = bc.index(b, i) + len(b)
    q = bc[i:j]
    assert q in bc and "\ufffd" not in q and "\u00ad" not in q
    return q


q1 = cut("1686505", "In addition to the above collectively formulated problems", "are attached.")
q2 = cut("1686510", "1. C. E. Shannon, Mathematician", "theory of Turing machines.")

c0, c1 = "CL-RM-%d" % cmin, "CL-RM-%d" % (cmin + 1)
evs = ["EV-SUP-099171", "EV-SUP-099172"]
BID1, BID2 = "1686505", "1686510"
EVS = [
    (evs[0], BID1, q1, "提案明言把四位发起人的个人研究陈述附在正文之后，学术身份由本人陈述写成。"),
    (evs[1], BID2, q2, "发起人名单以“姓名＋职务＋机构＋既有工作客观列举”列出四人，列名不带评价。"),
]
for ev, bid, q, fact in EVS:
    if c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0:
        c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
          evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
          values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                  [ev, "SRC-ref:11610", "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
                   "1955-08-31", "day", 0.95, now, now])
CLS = [
    (c0, "提案在正文问题清单之后附上四位发起人的个人研究陈述，学术身份由本人第一人称陈述写成，构成一类可引的一手材料。", evs[0]),
    (c1, "提案以“序号、姓名、职务、机构＋既有工作的客观列举”列出四位发起人，是陈述性列名、不带褒贬评价。", evs[1]),
]
WG = "引文逐字自原文；禁写成已然实现或必然到来"
for cid, txt, ev in CLS:
    if c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0:
        c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
          status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
          values (?,?,?,?,?,?,?,?,?,?,?)""",
                  [cid, txt, "FACT", "L4", WG, "supported", "supplement:" + BATCH,
                   "gate:audit_supplement_chain", now, now, "linked"])
        nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
        c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
                  [nid, cid, ev, "primary", now])
print("EV", evs, "claims", c0, c1)


def dblock(bid, cid, summary):
    return ("<!-- DOC_MINE: ref11610#" + bid + " -->\n"
            "**学术记载**（证据等级：L4，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-13 V54 外部文献补证批 b105）\n\n"
            + summary + "引文出处：" + CITE + "；" + DISC + "\n")


P1 = """# 4.5.2 提案文本的自陈体例

4.5.2 问：这份提案除了正文的问题清单，是否还附了什么，让四位发起人以自己的话陈述各自的学术身份与研究打算。答案是有，而且是以明文写出的：提案在正文之后，把四位发起人各自的陈述附上。

引文 A 给出这一附文的明文：

> In addition to the above collectively formulated problems for study, we have asked the individuals taking part to describe what they will work on. Statements by the four originators of the project are attached.

A 段的关键在后半句“Statements by the four originators of the project are attached”。所附的不是编辑代写的传记，而是四位发起人（Shannon、Minsky、Rochester、McCarthy）本人的陈述：每人以第一人称说明自己拟研究什么、此前有何积累。学术身份因此是由本人写成的，而非由他人转述或评定。

辨析之一：这类“附自述”的体例，使提案本身构成一类可引的一手材料。它不是关于发起人的二手介绍，而是发起人对自己学术身份与研究计划的直接陈述；引用时可直接回到本人原话，不必经第三方转手。这与本书“经验优先、当事人一手史料优先”的方法底色相合——在文献体例层面，就把身份陈述交给本人。

辨析之二：须把两层分清。提案有“正文的问题清单”与“所附的四位自述”两层；本节取的是后者。附自述里的具体研究题目（如 Shannon 拟把信息论用于计算机械与脑模型、Minsky 拟设计可按试错训练的学习机）不在本节展开，引用时须标明引的是附文、不是正文。

辨析之三：与 4.5.3 的分工。4.5.3 记发起人名单的列名方式（对外如何列名），本节记提案附自述的体例（对内如何自陈）；一为名单体例，一为附文体例，两节各记一制。

与 4.5.4 的分工：4.5.4 解释“为何收录与 BSD 无直接往来者”，本节记提案的附文体例本身；前者是收录口径，后者是史料体例。

限度：本节只据“附自述”一句与随后的发起人名单；四位自述的全文内容不在本节展开，引用时须区分提案正文与所附自述两层。

对本书的意义（编纂说明）：本节示范了人物条目如何立——把一个人的身份与打算交给本人陈述，是“经验优先”在文献采择上的体现；它也提示，凡可得的当事人自陈，应优先于他人代述。

小结：提案在正文问题清单之后附上四位发起人的个人研究陈述，学术身份由本人第一人称写成；这一附文体例使提案构成一类可引的一手材料，与名单列名之制（见 4.5.3）分属两节。

> In addition to the above collectively formulated problems for study, we have asked the individuals taking part to describe what they will work on. Statements by the four originators of the project are attached.

""" + dblock(BID1, c0, "提案明言把四位发起人的个人研究陈述附在正文之后，学术身份由本人陈述写成。") + "\n"

P2 = """# 4.5.3 发起人名单的列名方式

4.5.3 问：提案如何列出四位发起人，列名带不带褒贬评价。答案是以“序号、姓名、职务、机构＋既有工作的客观列举”列出四人，只陈述、不评价。

引文 A 给出第一条（Shannon）的列名样本：

> 1. C. E. Shannon, Mathematician, Bell Telephone Laboratories. Shannon developed the statistical theory of information, the application of propositional calculus to switching circuits, and has results on the efficient synthesis of switching circuits, the design of machines that learn, cryptography, and the theory of Turing machines.

A 段的格式可以逐项拆开：序号“1”、姓名“C. E. Shannon”、职务“Mathematician”、机构“Bell Telephone Laboratories”，其后是一句对其既有工作的客观罗列（developed…、has results on…）。这是一条陈述性的列举——它说明 Shannon“做过什么”，却不判断他“做得多好”，列名不带评价。

辨析之一：其余三条同体。Minsky 条列其“已造神经网学习机、著有《Neural Nets and the Brain Model Problem》博士论文”；Rochester 条列其“雷达与计算机械各七年、与另一工程师共同设计 IBM 701”；McCarthy 条列其“图灵机、计算机速度、脑模型与环境的关系、机器用语言”诸问。四条并列同体，皆以“姓名＋职务＋机构＋事实列举”出之，无褒无贬。

辨析之二：与 4.5.2 的分工。4.5.2 记提案“附自述”的体例（对内自陈），本节记“列名单”的体例（对外列名）；名单在前、附文在后，两者共同构成提案的署名部分，但一为列名之制、一为附文之制，须分开记。

辨析之三：与 4.1.5 的收录审慎同调。4.1.5 立“收录以能否找到独立可靠来源为门槛，不以知名度定去留”；本节所示“列名不带评价”与之相合——列名只给事实坐标，把价值判断留给读者与后文，不在署名处先行裁断。

限度：本节只据第一条（Shannon）为列名样本；四条全读可证同体，但本节不逐条抄录全部名单，引用时须回原文核对。

对本书的意义（编纂说明）：这种“列名不带评价”的体例，是人物志在署名与列名处区分“事实陈述”与“价值判断”的一个文本范例；它提示收录人物时，先给可核的事实坐标，评价留到辨析段。

小结：提案以“序号、姓名、职务、机构＋既有工作客观列举”列出四位发起人是陈述性列名、不带褒贬评价；这一列名之制与 4.5.2 的附文之制分属两节，共同构成提案的署名部分。

> 1. C. E. Shannon, Mathematician, Bell Telephone Laboratories. Shannon developed the statistical theory of information, the application of propositional calculus to switching circuits, and has results on the efficient synthesis of switching circuits, the design of machines that learn, cryptography, and the theory of Turing machines.

""" + dblock(BID2, c1, "发起人名单以“姓名＋职务＋机构＋既有工作客观列举”列出四人，列名不带评价。") + "\n"

JOBS = [
    (B + r"\4.5.2-提案文本的自陈体例.md", "4.5.2", c0, "SS-0012327", "V54.4.5.2",
     "提案附四位发起人自述，学术身份由本人陈述写成，构成一类可引的一手材料。",
     P1, [("11610", c0, "1686505")]),
    (B + r"\4.5.3-发起人名单的列名方式.md", "4.5.3", c1, "SS-0012328", "V54.4.5.3",
     "提案以发起人名单引出四位署名者，列名不带评价。",
     P2, [("11610", c1, "1686510")]),
]

a = duckdb.connect(HA)
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"

for path, sub, cid, uid, key, thesis, body, sups in JOBS:
    assert os.path.exists(path), path
    fm = ("---\nstatus: filled\nvolume: 54\nchapter: 4\nsection: 4.4\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
          "section_note: |-\n  〔溯源：旧编号 05-V18 C348 §348.3〕\n"
          "  2026-12-13 g6-b105 以达特茅斯 1955 提案（ref 11610，清洁本，L4 当事人一手）填充；署名原文可核\n---\n")
    open(path, "w", encoding="utf-8", newline="\n").write(fm + body + "\n")
    print("wrote", os.path.basename(path))

    n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
    assert n == 0, (uid, n)
    a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                 values (?,?,?,?,?,?,?)""", [cid, uid, 1, True, "fill_link_v0_20261207", FLBATCH, STAMP])

    done = False
    for i, ln in enumerate(lines):
        cols = ln.split("\t")
        if cols[0] == key:
            assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
            cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:" + sups[0][0], cid
            lines[i] = "\t".join(cols)
            done = True
            break
    assert done, key + " row missing"

    for ref, ccid, bid in sups:
        sup += "\t".join([key, "corpus_gap", ref, ccid, "academic_work", "primary", "D2",
                          "supp-V54-b105", "supplemented",
                          "DOC_MINE ref%s#%s：%s" % (ref, bid, path[len("05-卷册大纲/"):-3])]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
c.close()
r.close()
print("b105 完成：2 节 filled、2 块、claim 2、fill_link 2、exceptions 2、supplement 2")