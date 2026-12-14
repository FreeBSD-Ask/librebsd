# -*- coding: utf-8 -*-
"""008-6 g6-b103 · V54 4.4.3／4.4.4 Dartmouth 1955 提案（学科命名／模拟假设）外部文献填充。

源：1955_McCarthy_et_al_Dartmouth_AI_proposal.md → ref 11610（学术记载 L4 当事人一手）。
取号、写 md、写库同一进程。
"""
import hashlib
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
     + r"\4.4-学术与人工智能一代：McCarthy、Minsky、Perlis、Simon、Licklider")
TAG = "008-6-g6-b103"
SESSION = "DESKTOP-M5P610N:main-b103"
BATCH = "supp-V54-b103-008-6"
FLBATCH = "008-6-g6-b103-v54dart-20261213"
STAMP = "2026-12-13T05:30:00"
now = "2026-12-13 05:30:00"
CITE = "MCCARTHY J, MINSKY M L, ROCHESTER N, SHANNON C E. A Proposal for the Dartmouth Summer Research Project on Artificial Intelligence[R]. 1955-08-31."
DISC = "引文按 L4 纪律：以上为当事人一手记载（提案四位发起人 1955 年原文），具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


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

sid, pk = "SRC-ref:11610", "11610"
if c.execute("select count(*) from raw_source where source_id=?", [sid]).fetchone()[0] == 0:
    fp = ROOT + r"\04-现代研究文献\03-文献下载\06-html-snapshots\1955_McCarthy_et_al_Dartmouth_AI_proposal.md"
    fh = hashlib.sha256(open(fp, "rb").read()).hexdigest()
    ft_txt = r.execute("select content from fulltext where reference_id=?", [pk]).fetchone()[0]
    th = hashlib.sha256(ft_txt.encode()).hexdigest()
    title = r.execute("select title from reference where id=?", [pk]).fetchone()[0]
    c.execute("""insert into raw_source (source_id,namespace,source_db,source_table,local_pk,content_hash,
      title,source_type,carrier,source_layer,tier_basis,source_date,date_precision,author,
      first_hand,contemporary,retrospective,provenance_url,acquired_at,acquisition_method,
      legacy_status,created_at,updated_at,locator_kind,local_path,text_column,text_hash,revision,
      date_start,date_end,date_certainty,date_display)
      values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
              [sid, "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
               "references", pk, fh, title, "academic_work", "web", 2,
               "source_tier=primary;status=active", "1955", "year", "McCarthy J, Minsky M L, Rochester N, Shannon C E",
               True, True, False, "https://www-formal.stanford.edu/jmc/history/dartmouth/dartmouth.html",
               "2026-12-13", "web_fetch_clean_text", "active", now, now, "db_fulltext",
               "04-现代研究文献/03-文献下载/06-html-snapshots/1955_McCarthy_et_al_Dartmouth_AI_proposal.md",
               "content", th, 1, "1955-08-31", "1955-08-31", "day", "1955-08-31"])
    print("raw_source 写入", sid)
else:
    print("raw_source 已存在", sid)


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return q


_, t = (lambda: r.execute("select id,block_content from fulltext_blocks where id='1686488'").fetchone())()
q1 = cut(t, "We propose that a 2 month", "Hanover, New Hampshire.")
q2 = cut(t, "The study is to proceed on the basis of the conjecture", "machine can be made to simulate it.")

m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence "
              "where regexp_matches(evidence_id,'^EV-SUP-[0-9]{6}$')").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 3)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
c0, c1 = "CL-RM-%d" % cmin, "CL-RM-%d" % (cmin + 1)
for cid in (c0, c1):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs, "claims", c0, c1)

BID = "1686488"
EVS = [
    (evs[0], q1, "四位发起人以正式提案把 artificial intelligence 一词写进 1956 年达特茅斯暑期研究计划。"),
    (evs[1], q2, "提案以一条猜想为基点：智能的每一环节原则上皆可精确定义、从而可由机器模拟。"),
]
for ev, q, fact in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, sid, "block:references_fulltext:%s" % BID, q, "en", fact, "quote",
               "1955-08-31", "day", 0.95, now, now])
CLS = [
    (c0, "1956 年达特茅斯暑期研究计划以 artificial intelligence 命名，学科名称与研究议程同时落定。", evs[0]),
    (c1, "提案以“智能的每一环节皆可精确定义、从而可由机器模拟”为假设，同时保留现实限制。", evs[1]),
]
WG = "引文逐字自原文；禁写成已然实现或必然到来"
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L4", WG, "supported", "supplement:" + BATCH,
               "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])


def dblock(bid, cid, summary):
    return ("<!-- DOC_MINE: ref11610#" + bid + " -->\n"
            "**学术记载**（证据等级：L4，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-13 V54 外部文献补证批 b103）\n\n"
            + summary + "引文出处：" + CITE + "；" + DISC + "\n")


P1 = """# 4.4.3 学科命名的会议方案

4.4.3 问：人工智能这门学科的正式名称，是在哪、以什么形式定下来的。答案在 1955 年 8 月 31 日一份四页左右的提案里——四位发起人以正式的会议研究计划之名，把“artificial intelligence”一词写入文本；同一份提案还开列了七项研究议程，学科名称与研究议程在同一处落定。

引文 A 给出这一落定的文本：

> We propose that a 2 month, 10 man study of artificial intelligence be carried out during the summer of 1956 at Dartmouth College in Hanover, New Hampshire.

A 段的分量在“study of artificial intelligence”这一短语。它不是泛指一次讨论，而是把“人工智能”立为一个有对象、有期限（1956 年夏）、有人数（十人）、有地点（达特茅斯学院）的研究计划之名。命名与议程是一体的：名字既出，问题清单随之列出。

“研究议程”部分可逐条数出七项：自动计算机、计算机如何用语言、神经网、计算规模理论、自我改进、抽象、随机性与创造性。这七项正是当时四位发起人对“人工智能问题”的拆解，与 4.5.2 将记的“发起人名单的列名方式”互为表里——名单先列人，议程后列题。

辨析之一：“artificial intelligence”一词的“首次使用”是后人的追忆。发起者之一 McCarthy 在多年后回忆这份提案是该短语的首次使用；但“首次使用”属于后出记忆，提案本身只能证它在此被用作正式研究计划之名，不能独立证“史上第一次”。引用时须把此说标为后出回忆，不混为提案文本内的断言。

辨析之二：这是提案文本，不是执行记录。它能证“名称与议程如何落定”，不能证该计划后来是否照此开成、开多久、成果几何；1956 年暑期是否成行、是否达成，须另找一手材料，本节不代其结论。

辨析之三：与 4.4.1／4.4.2 的 Licklider 路线不同。Licklider 1960 谈的是“人机共生”——人与机器各担其职的远景；Dartmouth 1955 谈的是“机器模拟智能”的可能。同属计算传统里的“环境前提”，但一条走分工、一条走模拟，两条线索不可合并。

与 4.5.2 的分工：4.5.2 处理“发起人名单的列名方式”，本节处理学科名称与研究议程的落定；前者记列名体例，后者记内容。

与 4.5.4 的分工：4.5.4 解释“为何收录与 BSD 无直接往来者”，本节给提案原文；前者是收录口径，后者是史料本身。

限度：本节只据提案开篇一句与七项议程标题；提案所附四位发起人的个人研究陈述（Shannon、Minsky、Rochester、McCarthy 各一份）不在本节展开。引用时须带上“1955 年提案”的时点。

对本书的意义（编纂说明）：本节给出“人工智能”一词的正式文本起点；BSD 与 AI 学科的成形并无直接史事接点，本节属环境前提，交代计算传统里“机器能否模拟智能”这一问题如何被首次正式提出，不代 BSD 史作因果论证。

小结：人工智能的正式名称与七项研究议程，同载于 1955 年 8 月 31 日这份达特茅斯提案；它能证名称与议程的落定，不能证计划的实际执行与成效，后者须另证。

> We propose that a 2 month, 10 man study of artificial intelligence be carried out during the summer of 1956 at Dartmouth College in Hanover, New Hampshire.

""" + dblock("1686488", c0, "达特茅斯 1955 提案以 artificial intelligence 命名研究计划，学科名称与研究议程同时落定。") + "\n"

P2 = """# 4.4.4 模拟智能的可行边界

4.4.4 问：这份提案把“机器模拟智能”立在了什么假设上。答案在开篇的第二句——研究以一条猜想为基点：学习的任一环节、智能的任一特征，原则上都可精确定义，因而可由机器来模拟。这就是“可行边界”所立的假设：先假定智能可形式化，再谈由机器模拟。

引文 A 给出这一假设：

> The study is to proceed on the basis of the conjecture that every aspect of learning or any other feature of intelligence can in principle be so precisely described that a machine can be made to simulate it.

A 段有两个支点。一个是 in principle（原则上）——假设的是原则上能，不是现实已能；一个是 so precisely described（可精确定义）——把“机器能否模拟智能”转成一个“智能是否可精确描述”的问题。若智能可精确描述，则机器有被模拟的目标；这是整份提案的认识论前提。

辨析之一：提案并未只给假设，还当场承认现实的局限。在“自动计算机”一项里，发起者写道：现有计算机的速度与存储“也许不足以模拟人脑的许多高级功能”，但主要障碍“不是缺乏机器容量，而是我们写不出充分发挥现有机器能力的程序”。所以“可行边界”不是一味乐观：目标上肯定机器可被模拟，现状上保留“写不出程序”的短板。

辨析之二：“可行边界”因此有两层——一层是认识论的假设（智能可精确描述），一层是工程的现状（程序写不出来）。提案把两层并置，等于既立下假设，又划下现实的界；这正是“边界”二字的含义。

辨析之三：与 Licklider 的对照。Licklider 1960 设“人机共生”，是人与机器互补分工的远景；Dartmouth 1955 设“机器模拟智能”，是机器能否承接智能功能的假设。同属本节“环境前提”，但前者把机器当助手，后者把机器当可能的替代者；路径不同，须分开记。

与 4.5.4 的分工：4.5.4 解释收录无直接往来者的理由，本节给提案原文；前者是口径，后者是史料。

限度：提案只给假设与议程，不给“机器能否真做到”的技术路径与时间表。智能模拟是否达成，是后续 AI 史的另题，本节不代其结论；本节只记该假设如何在 1955 年被正式写下。

对本书的意义（编纂说明）：BSD 与 AI 模拟假设并无直接史事接点；本节作环境前提，交代“机器能否模拟智能”这一计算传统里的问题如何被首次正式提出，不把它写成 BSD 的技术主张。

小结：提案以“智能皆可精确定义、从而可由机器模拟”为假设，同时承认现状的局限；它立下了目标，也划下了边界，而边界的兑现与否须由后来的 AI 史另证。

> The study is to proceed on the basis of the conjecture that every aspect of learning or any other feature of intelligence can in principle be so precisely described that a machine can be made to simulate it.

""" + dblock("1686488", c1, "提案以“智能皆可精确定义、从而可由机器模拟”为假设，同时承认现状局限。") + "\n"

JOBS = [
    (B + r"\4.4.3-学科命名的会议方案.md", "4.4.3", c0, "SS-0012323", "V54.4.4.3",
     "1956 年暑期研究计划把人工智能写入正式提案，学科名称与研究议程同时落定。",
     P1, [("11610", c0, "1686488")]),
    (B + r"\4.4.4-模拟智能的可行边界.md", "4.4.4", c1, "SS-0012324", "V54.4.4.4",
     "提案以智能皆可精确描述、从而可由机器模拟为假设，同时保留现实限制。",
     P2, [("11610", c1, "1686488")]),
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
          "  2026-12-13 g6-b103 以达特茅斯 1955 提案（ref 11610，清洁本，L4 当事人一手）填充；署名原文可核\n---\n")
    open(path, "w", encoding="utf-8", newline="\n").write(fm + body + "\n")
    print("wrote", os.path.basename(path))

    n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
    assert n == 0, (uid, n)
    a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                 values (?,?,?,?,?,?,?)""",
              [cid, uid, 1, True, "fill_link_v0_20261207", FLBATCH, STAMP])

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
                          "supp-V54-b103", "supplemented", "DOC_MINE ref%s#%s：%s" % (ref, bid, path[len("05-卷册大纲/"):-3])]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
c.close()
r.close()
print("b103 完成：2 节 filled、2 块、claim 2、fill_link 2、exceptions 2、supplement 2")