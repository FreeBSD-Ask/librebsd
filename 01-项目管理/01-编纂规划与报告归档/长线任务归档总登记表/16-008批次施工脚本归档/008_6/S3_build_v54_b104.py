# -*- coding: utf-8 -*-
"""008-6 g6-b104 · V54 4.2.3《人月神话》FreeBSD Journal 评介填充。

源：2016_11_FreeBSD_Journal_38_Baldwin_Mythical_Man_Month_review.md → ref 11613（学术记载 L3）。
单节两块两 claim：概念完整性移用／第二系统效应。取号、写 md、写库同一进程。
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
     + r"\4.2-硬件与大型机一代：Olsen、Amdahl、Cray、Bell、Brooks")
TAG = "008-6-g6-b104"
SESSION = "DESKTOP-M5P610N:main-b104"
BATCH = "supp-V54-b104-008-6"
FLBATCH = "008-6-g6-b104-v54tmm-20261213"
STAMP = "2026-12-13T05:45:00"
now = "2026-12-13 05:45:00"
CITE = "BALDWIN J. The Mythical Man-Month and its relevance to the FreeBSD Project: Book review of The Mythical Man-Month by Frederick P. Brooks Jr.[M/OL]. FreeBSD Journal, 2016-11/12(38): 38-41."
DISC = "引文按 L3 纪律：以上为公开文献记载（FreeBSD Journal 书评），其中 Brooks 诸语为评介者转引，须标评介者观点，不与 Brooks 原文或 FreeBSD 官方记录混同。"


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

sid, pk = "SRC-ref:11613", "11613"
if c.execute("select count(*) from raw_source where source_id=?", [sid]).fetchone()[0] == 0:
    fp = ROOT + r"\04-现代研究文献\03-文献下载\06-html-snapshots\2016_11_FreeBSD_Journal_38_Baldwin_Mythical_Man_Month_review.md"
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
               "source_tier=primary;status=active", "2016", "year", "John Baldwin",
               False, True, False, "https://freebsdfoundation.org/wp-content/uploads/2016/12/Book-Review.pdf",
               "2026-12-13", "web_fetch_pdf", "active", now, now, "db_fulltext",
               "04-现代研究文献/03-文献下载/06-html-snapshots/2016_11_FreeBSD_Journal_38_Baldwin_Mythical_Man_Month_review.md",
               "content", th, 1, "2016-11-01", "2016-12-31", "unknown", "2016-11/12"])
    print("raw_source 写入", sid)
else:
    print("raw_source 已存在", sid)


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return q


_, t1 = r.execute("select id,block_content from fulltext_blocks where id='1686527'").fetchone()
_, t2 = r.execute("select id,block_content from fulltext_blocks where id='1686530'").fetchone()
q1 = cut(t1, "Chapter 4 highlights the importance of conceptual integrity", "consideration in system design.")
q2 = cut(t2, "Brooks states this system", "bloated system with poor conceptual integrity.")

m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence "
              "where regexp_matches(evidence_id,'^EV-SUP-[0-9]{6}$')").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 3)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
c0, c1 = "CL-RM-%d" % cmin, "CL-RM-%d" % (cmin + 1)
for cid in (c0, c1):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs, "claims", c0, c1)

EVS = [
    (evs[0], "1686527", q1, "评介以“概念完整性为系统设计首要考虑”移用：Brooks 命题经 Baldwin 对照 FreeBSD 现状（无正式系统级架构师、有非正式评审）。"),
    (evs[1], "1686530", q2, "评介以第二系统效应（“设计者所能设计的最危险系统”）移用，警示 FreeBSD 的膨胀倾向。"),
]
for ev, bid, q, fact in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, sid, "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2016-11-01", "month", 0.9, now, now])
CLS = [
    (c0, "John Baldwin 在 FreeBSD Journal 以书评逐章对照 Brooks 与 FreeBSD，把“概念完整性为系统设计首要考虑”这一命题移用于 FreeBSD。", evs[0]),
    (c1, "同一书评把“第二系统效应”（设计者所能设计的最危险系统）移用于 FreeBSD，警示其膨胀倾向。", evs[1]),
]
WG = "引文逐字自原文；禁写成已然实现或必然到来"
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", WG, "supported", "supplement:" + BATCH,
               "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])


def dblock(bid, cid, summary):
    return ("<!-- DOC_MINE: ref11613#" + bid + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-13 V54 外部文献补证批 b104）\n\n"
            + summary + "引文出处：" + CITE + "；" + DISC + "\n")


BODY = """# 4.2.3 《人月神话》在 FreeBSD 刊物上的评介

4.2.3 问：《人月神话》这一经典著作，是谁在 FreeBSD 的刊物上评介的，评介又把它的哪套方法论移用了过来。答案在 FreeBSD Journal 第 38 期（2016 年 11—12 月）的一篇书评里——评介人是 FreeBSD Journal 编辑委员会主席 John Baldwin，他以逐章对照的方式，把 Brooks 的命题一一点到 FreeBSD 的当下实践上。

引文 A 给出“概念完整性”这一命题的移用：

> Chapter 4 highlights the importance of conceptual integrity and offers a plan for achieving it in large systems. Brooks asserts that "conceptual integrity is the most important consideration in system design."

A 段是这则书评方法论移用的枢纽。Brooks 的命题是：概念完整性是系统设计的首要考虑，其达成要靠限制设计者的心智数目、把架构从实现中分离出来。Baldwin 紧接着把它落到 FreeBSD 的现状上——FreeBSD 并不在角色之间划出鲜明界限，也没有正式的系统级架构师；开发者之间非正式地互相求审，某些部分的评审对象虽被视为“事实上的架构师”，却无正式名分。这就是“移用”一词的确切含义：书评不是复述 Brooks，而是把 Brooks 的命题拿到 FreeBSD 里去对一对现状，指出其相合与不合。

引文 B 给出第二系统效应这一命题的移用：

> Brooks states this system "is the most dangerous system a man ever designs." The result is a bloated system with poor conceptual integrity.

B 段移用的是 Brooks 关于第二系统的警示：第一个版本克制、第二个版本却把一切可想象的构件尽数加入，结果是一个臃肿、概念完整性受损的系统——Brooks 称之为“一个人所能设计的最危险的系统”。Baldwin 把它用作对 FreeBSD 的提醒：FreeBSD 并非完美的系统，某些部分确已显出这种倾向，而 FreeBSD 的开发者社区正是一个让开发者彼此提醒、避免重蹈此弊的地方。

辨析之一：这是书评体裁，不是二手转述，也不是 Brooks 原文。Baldwin 是评介者，他对 FreeBSD 现状的判断（如“FreeBSD is not a perfect system”）带有评论者个人的色彩；他转引的 Brooks 诸语（概念完整性、最危险的系统）则是 Brooks 的命题。引用时须把三层分清：Brooks 的命题、Baldwin 的转引、Baldwin 对 FreeBSD 的判断，不可混作一处。

辨析之二：与 4.1.2 的引证要求相承。4.1.2 立下的规矩是“接点须落到可引的已刊来源”，本节的 FreeBSD Journal 书评正是这样一个可引来源——它使 Brooks 这条“相关领域人物”线索，经由社区刊物与 FreeBSD 发生了一次有文本可依的相接。Brooks 本人与 BSD 本无直接史事，这一相接是“刊物评介”型的，而非“人物往来”型的。

辨析之三：书评还移用了 No Silver Bullet 的“本质／偶然”之分——软件之难多属本质（数据表示、算法、软件固有的复杂性），非工具所能根除；这把 Brooks 的方法论从“如何组织人”推进到“软件之难为何不可消除”，但本节只取“概念完整性”与“第二系统效应”两处，No Silver Bullet 属其延伸，不在此展开。

与 4.2.4 的分工：4.2.4 记硬件与系统架构师的人物线，本节记一本软件工程管理经典在 FreeBSD 刊物上的评介及其方法移用；一为人物，一为著作评介，两节各有所司。

限度：本节只据书评两处命题的移用，未通读其全部十九章逐章对照；书评对 FreeBSD 现状的判断是 2016 年 11—12 月的时点观察，其后 FreeBSD 的架构实践是否改变，本节不代其结论。

对本书的意义（编纂说明）：本节是一处“相关领域人物”经社区刊物接入 BSD 的可证接点。Brooks 的《人月神话》作为软件工程经典，其命题经 FreeBSD 社区刊物在 FreeBSD 内部被对照、被移用，这一移用本身即是有文本依据的一手记录，可作为“方法随刊物流动”的一个例证。

小结：《人月神话》由 John Baldwin 在 FreeBSD Journal 第 38 期以书评逐章评介，把“概念完整性为系统设计首要考虑”“第二系统效应为最危险的系统”等命题移用于 FreeBSD 现状；Brooks 与 BSD 本无直接往来，这则书评构成本节可证的那一处刊物评介型接点。

> Chapter 4 highlights the importance of conceptual integrity and offers a plan for achieving it in large systems. Brooks asserts that "conceptual integrity is the most important consideration in system design."

""" + dblock("1686527", c0, "书评把“概念完整性为系统设计首要考虑”移用于 FreeBSD：Brooks 命题对照 FreeBSD 现状（无正式系统级架构师）。") + "\n" + dblock("1686530", c1, "书评把“第二系统效应”（设计者所能设计的最危险的系统）移用于 FreeBSD，警示其膨胀倾向。") + "\n"

uid, key = "SS-0012313", "V54.4.2.3"
path = B + r"\4.2.3-《人月神话》在 FreeBSD 刊物上的评介.md"
thesis = "《人月神话》由 John Baldwin 在 FreeBSD Journal 评介，其方法论被移用于 FreeBSD。"
assert os.path.exists(path), path
fm = ("---\nstatus: filled\nvolume: 54\nchapter: 4\nsection: 4.2\nsubsection: 4.2.3\n"
      "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
      "section_note: |-\n  〔溯源：旧编号 05-V18 C348 §348.3〕\n"
      "  2026-12-13 g6-b104 以 FreeBSD Journal 第 38 期书评（ref 11613，清洁本，L3）填充；Brooks 诸语为评介者转引，须标\n---\n")
open(path, "w", encoding="utf-8", newline="\n").write(fm + BODY + "\n")
print("wrote", os.path.basename(path))

a = duckdb.connect(HA)
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"

n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
assert n == 0, (uid, n)
for i, cid in enumerate((c0, c1), 1):
    a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                 values (?,?,?,?,?,?,?)""", [cid, uid, i, True, "fill_link_v0_20261207", FLBATCH, STAMP])

done = False
for i, ln in enumerate(lines):
    cols = ln.split("\t")
    if cols[0] == key:
        assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
        cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:11613", c0
        lines[i] = "\t".join(cols)
        done = True
        break
assert done, key + " row missing"
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

for ref, ccid, bid in [("11613", c0, "1686527"), ("11613", c1, "1686530")]:
    sup += "\t".join([key, "corpus_gap", ref, ccid, "academic_work", "primary", "D2",
                      "supp-V54-b104", "supplemented",
                      "DOC_MINE ref%s#%s：%s" % (ref, bid, "4.2.3-《人月神话》在 FreeBSD 刊物上的评介")]) + "\n"
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
a.close()
c.close()
r.close()
print("b104 完成：1 节 filled、2 块、claim 2、fill_link 2、exceptions 1、supplement 2")