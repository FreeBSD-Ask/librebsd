# -*- coding: utf-8 -*-
"""008-6 g6-b053 · V36 12.3.3 T318 填充（12.1 注记 ref 11513 ＋ 12.2 注记 ref 11514）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b053"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b053-008-6"
now = "2026-12-09 19:00:00"
SRC1 = "FreeBSD PROJECT. FreeBSD 12.1-RELEASE release notes[EB/OL].[2026-12-09]."
SRC2 = "FreeBSD PROJECT. FreeBSD 12.2-RELEASE release notes[EB/OL].[2026-12-09]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


REUSE = os.environ.get("LOCK_IDS")
if REUSE:
    cmin, cmax = [int(x) for x in REUSE.split(",")]
    print("reuse lock", cmin, cmax)
else:
    rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                        "--tag", TAG, "--session", SESSION, "--count", "2"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
    assert cmax - cmin == 1, (cmin, cmax)
    print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence where evidence_id like 'EV-SUP-%'").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 3)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
for i in range(2):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

b1, t1 = r.execute("select id, block_content from fulltext_blocks where reference_id='11513'").fetchone()
b2, t2 = r.execute("select id, block_content from fulltext_blocks where reference_id='11514'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t1, "The ctm(1) utility has been marked as deprecated", "[r343940]")
q2 = cut(t2, "The ubsec(4) driver has been marked as deprecated", "[r365542]")

EVS = [
    (evs[0], b1, "SRC-ref:11513", q1, "12.1 说明记：ctm(1) 与 timed(8) 标记弃用，且已在 FreeBSD 13.0 移除，各附提交号（r340444／r343940）。", 0.9),
    (evs[1], b2, "SRC-ref:11514", q2, "12.2 说明记：ubsec(4)、ufm(4)、apm(4) 三驱动标记弃用，将在 13.0 移除，各附提交号（r361044／r364431／r365542）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "12.1 说明记 ctm／timed 弃用且于 13.0 移除——退出清单含对象、动作、目标版次与提交号四项。", evs[0]),
    ("CL-RM-%d" % cmax, "12.2 说明记 ubsec／ufm／apm 等驱动标记弃用并预告 13.0 移除——预告字段把弃用与移除串成跨版次时间线。", evs[1]),
]
for ev, bid, src, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, src, "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2019-11-04" if src == "SRC-ref:11513" else "2020-10-20", "day", conf, now, now])
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P = [
    "12.3 讲历史架构的连续退出；12.3.3 问退出清单在史料里长什么样。12.1 与 12.2 的弃用条目给了清单的形态。",
    "引文 A（12.1）：ctm(1) 与 timed(8) 标记弃用，且已在 13.0 移除，各附提交号。",
    "引文 B（12.2）：ubsec(4)、ufm(4)、apm(4) 三个驱动标记弃用，将在 13.0 移除，同样各附提交号。",
    "清单的形态很清楚：对象、动作（弃用／移除）、目标版次（13.0）、提交号，四项俱全。",
    "thesis 说“清单以发行说明与提交记录留痕，构成可核查史料”——两条正是：说明给条目，提交号给追溯。",
    "但要分辨：这些条目是驱动与工具，不是“架构”。架构退出（如 MIPS）要到 13.0 才落地，12.x 记录的是前序与相邻项。",
    "所以本节应把“退出清单”写成两层：12.x 的条目层（弃用／预告）与 13.0 的完成层（移除）；thesis 的“清单”成立，但对象范围比“架构”宽。",
    "为什么清单要写到提交号？因为读者要能回查；只有版次号只能定位到发布，定位不到改动。",
    "预告别版次（will be removed in 13.0）是清单的关键字段：它把弃用与移除串成一条跨版次的时间线。",
    "与 12.3.1 的分工：12.3.1 记“逐轮推进”的节奏，本节记清单的史料形态（怎么留痕）。",
    "与 12.7.2 的分工：12.7.2 记 12.0 的驱动弃用清单（15 个网卡驱动），本节记 12.1／12.2 的条目与预告机制。",
    "与 12.8.x 的呼应：清单也是卸载对象的甄选记录；谁被列、谁被缓，读者可查。",
    "对研究者，这类条目可计数、可分类（工具／驱动／库），是研究“收缩”的一手材料。",
    "对用户，清单给出迁移窗口：看到 will be removed in 13.0，就知道要在 12.x 内换掉。",
    "限度：12.x 的清单不含架构条目；把工具／驱动清单直接当“架构退出”会误读。",
    "小结：12.x 的退出清单以“对象＋动作＋目标版次＋提交号”四项留痕，可逐条回查；它是前序记录，架构退出在 13.0 完成。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract, src):
    ref = "11513" if src == SRC1 else "11514"
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b053）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）\12.3-历史架构的连续退出（2018–2021）"
p = BASE + r"\12.3.3-退出清单的史料面貌.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: 12.3\nsubsection: 12.3.3\n"
      "thesis: 退出清单以发行说明与提交记录留痕，构成可核查史料。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b053 以 12.1／12.2 注记（ref 11513／11514，L3）填充；辨析条目为工具／驱动，架构退场在 13.0\n---\n")
s = (fm + "# 12.3.3 退出清单的史料面貌\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(b1, "CL-RM-%d" % cmin, "12.1 说明记：ctm／timed 弃用并已在 13.0 移除。", SRC1) + "\n"
     + block(b2, "CL-RM-%d" % cmax, "12.2 说明记：ubsec／ufm／apm 弃用、预告 13.0 移除。", SRC2) + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()