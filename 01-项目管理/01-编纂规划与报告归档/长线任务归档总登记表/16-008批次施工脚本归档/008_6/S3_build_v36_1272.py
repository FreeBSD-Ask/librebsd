# -*- coding: utf-8 -*-
"""008-6 g6-b043 · V36 12.7.2 T318 填充（FreeBSD 12.0-RELEASE 说明，ref 11499）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b043"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b043-008-6"
now = "2026-12-09 11:55:00"
SRC = "FreeBSD PROJECT. FreeBSD 12.0-RELEASE release notes[EB/OL].[2026-12-09]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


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

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='11499'").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut("The following drivers have been deprecated in FreeBSD 12.0", "[r339735]")
q2 = cut("xlint and the ability to build lint libraries", "has been removed.")

EVS = [
    (evs[0], q1, "12.0 说明记：15 个网络驱动在 12.0 弃用、13.0 不再存在（ae／de／ed／ep／ex／fe／pcn／sf／sn／tl／tx／txp／vx／wb／xe，r339735）。", 0.9),
    (evs[1], q2, "同说明记：xlint 与构建 lint 库／lint 源码的能力已移除。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "12.0 说明列 15 个网络驱动弃用并预告 13.0 移除——减轻包袱的驱动侧手法是“弃用跨版、到期移除”。", evs[0]),
    ("CL-RM-%d" % cmax, "同说明记 xlint 与 lint 构建能力移除——接口侧同样以删除旧工具与旧格式减轻包袱。", evs[1]),
]
for ev, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11499", "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2018-12-11", "day", conf, now, now])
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
    "12.7 说 FreeBSD 的历史兼容包袱在 12.x 明显减轻；12.7.2 问的是用什么手法减轻。12.0 的注记给了两份清单：一份驱动，一份接口。",
    "引文 A：15 个网络驱动在 12.0 弃用、13.0 不再存在——ae、de、ed、ep、ex、fe、pcn、sf、sn、tl、tx、txp、vx、wb、xe，附提交号。",
    "这份清单本身就是“手法”：先弃用、后移除，跨一个版本窗口；公告把两步写在同一句里，读者能据此规划迁移。",
    "名单里的驱动多是老式以太网卡（de／ed／ep／ex／fe 等），对应 1990 年代硬件；移除等于承认这些硬件不再有维护价值。",
    "引文 B：xlint 与构建 lint 库／lint 源码的能力被移除。这是接口一侧的例子：旧工具与旧格式一起退场。",
    "两段合看，手法是“清驱动＋清接口”：驱动侧按硬件代数，接口侧按工具链老化。两条线都走弃用—移除的两段式。",
    "thesis 说“减轻手段以移除陈旧驱动与旧接口为主”——两条正好对应，方向成立。",
    "但“为主”是量词判断，公告只给样例；15 个驱动加 1 个接口不足以证明“为主”。辨析须标：方向有据，占比无据。",
    "弃用—移除的两段式值得单说：12.0 弃用、13.0 移除，给用户一个版本窗口；这与 11.6 的“降档—等待—移除”同构，只是对象从平台换成驱动。",
    "驱动名单的选取也有判据：无人维护、无替代硬件、代码阻碍重构，三者居其一即可弃用；公告不写理由，只列名单。",
    "与 12.7.1 的分工：12.7.1 记包袱减轻的计量（以移除清单计量）；本节记减轻的手法（清驱动、清接口）。",
    "与 12.7.3 的分工：12.7.3 记取舍线（不得破坏 ABI）；本节记手法本身。手法与边界，两节各写一面。",
    "与 12.8 的呼应：12.8 讲旧设计包袱的主动卸载；12.7.2 的清驱动是同一逻辑在硬件支持层的应用。",
    "对用户的影响：用老网卡的用户在 12.x 就要换硬件或留在旧版本；清单公开，可提前判断，不必等移除当天才发现。",
    "对项目的影响：每移除一批驱动，测试矩阵就缩小一格；这是“减轻包袱”的直接收益，也是取舍线的另一面。",
    "限度：公告只列 12.0 这一批，不含 12.1／12.2 的增量；“为主”的判断须做全 12.x 清单统计，本节不代做。",
    "小结：12.x 的减轻手法是“驱动按代数清、接口按老化清”，以弃用—移除两段式推进；方向成立，“为主”缺占比证据。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref11499#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b043）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）\12.7-12.x：FreeBSD 的历史兼容包袱开始明显减轻"
p = BASE + r"\12.7.2-减轻包袱的具体手法.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: 12.7\nsubsection: 12.7.2\n"
      "thesis: 减轻手段以移除陈旧驱动与旧接口为主。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b043 以 12.0 注记（ref 11499，L3）两清单填充；辨析“为主”缺占比证据\n---\n")
s = (fm + "# 12.7.2 减轻包袱的具体手法\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：15 个网络驱动 12.0 弃用、13.0 移除（r339735）。") + "\n"
     + block(bid, "CL-RM-%d" % cmax, "说明记：xlint 与 lint 构建能力已移除。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()