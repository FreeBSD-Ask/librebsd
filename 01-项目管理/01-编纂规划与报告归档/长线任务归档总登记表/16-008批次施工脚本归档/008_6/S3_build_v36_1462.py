# -*- coding: utf-8 -*-
"""008-6 g6-b048 · V36 14.6.2 T318 填充（FreeBSD 14.0-RELEASE 说明，ref 11502）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b048"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b048-008-6"
now = "2026-12-09 14:05:00"
SRC = "FreeBSD PROJECT. FreeBSD 14.0-RELEASE release notes[EB/OL].[2026-12-09]."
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

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='11502'").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut("The one-time password facility OPIE", "take care of this for the stock policies.")
q2 = cut("The obsolete iscsi_initiator(4) has been removed.", "several major releases ago.")

EVS = [
    (evs[0], q1, "14.0 说明记：OPIE（opie(4)）移出基本系统；仍要使用可安装 security/opie 端口，否则须清理 PAM 策略中的 pam_opie／pam_opieaccess，etcupdate 处理标准策略。", 0.9),
    (evs[1], q2, "同说明记：过时的 iscsi_initiator(4) 已移除，其替代 iscsi(4) 早在若干大版本前引入。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 说明记 OPIE 移出给替代（port）与清理指引（PAM）三步——替换以逐条清单推进，附迁移路径。", evs[0]),
    ("CL-RM-%d" % cmax, "同说明记 iscsi_initiator 移除时替代 iscsi 已存在多年——清单记的是“旧退新在”的替换关系。", evs[1]),
]
for ev, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11502", "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2023-11-20", "day", conf, now, now])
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
    "14.6 讲系统服务向更小、更专用的实现转变；14.6.2 问替换怎么推进。14.0 的注记给的不是总表，而是逐条移除与替代说明。",
    "引文 A：一次性口令设施 OPIE（opie(4)）移出基本系统；仍要使用就安装 security/opie 端口；否则从 PAM 策略里删掉 pam_opie 与 pam_opieaccess，etcupdate 会处理标准策略。",
    "这条不是简单删除：它给了三条信息——移出、替代（port）、清理指引（PAM）。三条合起来，才是一次可执行的替换。",
    "引文 B：过时的 iscsi_initiator(4) 被移除，其替代 iscsi(4) 早在若干大版本前引入。",
    "这条给了替换关系：旧件退场时，新件已存在多年。替换不是匆忙决定，而是有前置期的交接。",
    "thesis 说“替换以清单方式推进，清单每版更新并可复核”——注记正是清单：逐条列移除项，附替代与清理步骤。",
    "但原文没有“表”：没有一张汇总表把所有替换列在一起；“清单”是散在注记各节的条目。辨析：清单成立，“表”是归纳。",
    "为什么逐条而非总表？因为每条的对象与替代路径不同：库、驱动、服务、构建选项，替代物各异，汇总表反而难读。",
    "可复核性来自提交号：每条附 hash，读者能回溯到具体提交；这比总表更硬。",
    "替代路径的几种形态：转 port（OPIE）、新驱动替代旧驱动（iscsi）、无替代直接删（部分老驱动）。",
    "与 14.6.1 的分工：14.6.1 记小型化方向，本节记替换的推进方式（清单）。",
    "与 14.6.3 的分工：14.6.3 记边界重划（常驻组件更少），本节记清单机制。",
    "与 12.7.2 的呼应：12.x 的驱动弃用清单是同一手法的早期版本；14.x 把范围扩到服务与构建选项。",
    "对用户的影响：OPIE 用户要么装 port、要么改 PAM；注记把两条路都写了，迁移成本可见。",
    "对项目的影响：每次移除都要写替代与清理说明，文档负担增加；但换来的是可复核的账。",
    "限度：注记只列 14.0 这一版；清单的“每版更新”须跨版本比对，本节只给样例。",
    "小结：14.0 的替换以逐条清单推进——OPIE 转 port、iscsi_initiator 由 iscsi 替代；清单可复核（附提交号），但原文无汇总表。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref11502#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b048）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.6-系统服务向更小、更专用的实现转变"
p = BASE + r"\14.6.2-专用组件的替换表.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 14\nsection: 14.6\nsubsection: 14.6.2\n"
      "thesis: 替换以清单方式推进，清单每版更新并可复核。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b048 以 14.0 注记（ref 11502，L3）OPIE／iscsi 两条填充；辨析“清单”为散条、非汇总表\n---\n")
s = (fm + "# 14.6.2 专用组件的替换表\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：OPIE 移出，转 security/opie 端口并清理 PAM 策略。") + "\n"
     + block(bid, "CL-RM-%d" % cmax, "说明记：iscsi_initiator 移除，替代 iscsi 已存在多年。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()