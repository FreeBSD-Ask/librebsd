# -*- coding: utf-8 -*-
"""008-6 g6-b083 修订：11.6.3 误用 499951，改插 499954/499955＋EV 873/874，并重写 md 两块。"""
import re
import duckdb

ROOT = r"D:\librebsd"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
now = "2026-12-11 15:00:00"
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"
SRC1 = "FreeBSD PROJECT. FreeBSD Project Platforms page[EB/OL].[2026-12-09]."
B = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第11章-FreeBSD 11.x：FreeBSD 离开传统 PC 的中心位置（2016–2018）\11.6-历史平台开始系统性退出\11.6.3-退出后的维护责任.md"

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
bid, t1 = r.execute("select id, block_content from fulltext_blocks where reference_id='3920'").fetchone()


def cut(t, a, b):
    i = t.index(a); j = t.index(b, i) + len(b); q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


qa = cut(t1, "These platforms were supported by older versions of FreeBSD.",
         "PC98 pc98 11.4")
qb = cut(t1, "These platforms were supported by older versions of FreeBSD.",
         "Last Supported Release Alpha alpha 6.4")

cmin, cmax = 499954, 499955
for cid in ("CL-RM-%d" % cmin, "CL-RM-%d" % cmax):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
evs = ["EV-SUP-005873", "EV-SUP-005874"]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e

EVS = [
    (evs[0], bid, "SRC-ref:3920", qa, "Platforms 页 Unsupported 表：Alpha 末版 6.4、PC98 末版 11.4，逐平台标最后支持版即责任行止点。", 0.9),
    (evs[1], bid, "SRC-ref:3920", qb, "Platforms 页 Unsupported 表头与 Alpha 6.4 行：以“Last Supported Release”列登记末版，维护责任止于该版。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "Platforms 页 Unsupported 表以末版登记责任边界（Alpha 6.4、PC98 11.4）——列即支持终点，遗留用户自行其是。", evs[0]),
    ("CL-RM-%d" % cmax, "Platforms 页 Unsupported 表头“Last Supported Release”把支持终点写成可查列——维护责任终止有书面记账。", evs[1]),
]
for ev, b, src, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, src, "block:references_fulltext:%s" % b, q, "en", fact, "quote", "2026-05-08", "day", conf, now, now])
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:supp-V36-b083-008-6", "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

# 重写 11.6.3 md：保留 frontmatter+标题+正文，替换引文块段
t = open(B, encoding="utf-8").read()
head = t.split("<!-- DOC_MINE")[0].rstrip("\n")


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(cid, abstract):
    return ("<!-- DOC_MINE: ref3920#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-11 V36 补证批 b083）\n\n"
            + abstract + "引文出处：" + SRC1 + "；引文按 L3 纪律：" + DISC + "\n")


# 取原正文（第一个 > 之前的分析段）
body = head
# 重新拼接：frontmatter+标题+正文 P3 已在 head 里到 “> ” 引文前
# head 目前以正文最后一段结束（到 “本节到此为止。”）。引文在其后，已 split 掉。
s = (body + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
     + "\n".join([block("CL-RM-%d" % cmin, "Platforms 页 Unsupported 表：末版登记（Alpha 6.4、PC98 11.4）。"),
                  block("CL-RM-%d" % cmax, "Platforms 页 Unsupported 表头“Last Supported Release”列即责任终点。")]) + "\n")
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(B, "w", encoding="utf-8", newline="\n").write(s)
print("11.6.3 重写 CJK", len(re.findall(r"[一-鿿]", s)), "引用", re.findall(r"claim\.(CL-RM-\d+)", s))
c.close(); r.close()
