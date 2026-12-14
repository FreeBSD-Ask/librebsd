# -*- coding: utf-8 -*-
"""008-6 g6-b041 · V36 11.5.1 T318 填充（FreeBSD 11.0-RELEASE 说明，ref 11498）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b041"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b041-008-6"
now = "2026-12-09 10:55:00"
SRC = "FreeBSD PROJECT. FreeBSD 11.0-RELEASE release notes[EB/OL].[2026-12-09]."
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

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='11498'").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut("The iwm(4) driver has been imported from OpenBSD", "(r286441)")
q2 = cut("The wireless network stack has been modified", "(Sponsored by Netflix, Nginx, Inc.)")

EVS = [
    (evs[0], q1, "11.0 说明记：iwm(4) 驱动自 OpenBSD 导入，支持 Intel 3160／7260／7265 无线芯片组（r286441）。", 0.9),
    (evs[1], q2, "同说明记：无线网络栈改为默认不显示物理无线设备，须以 sysctl net.wlan.devices 查看（r287197，Netflix／Nginx 赞助）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "FreeBSD 11.0 导入 iwm(4) 驱动支持 Intel 3160／7260／7265 无线芯片组——无线扩面的驱动一侧。", evs[0]),
    ("CL-RM-%d" % cmax, "同说明记无线栈默认不再显示物理无线设备、改由 net.wlan.devices 查询——扩面同时伴随栈接口收紧。", evs[1]),
]
for ev, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11498", "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2016-10-10", "day", conf, now, now])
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
    "11.5 讲图形、无线与现代设备逐渐进入基本系统的预期；11.5.1 问无线扩面的进程。11.0 的注记给了驱动与协议栈各一条事实。",
    "引文 A：iwm(4) 驱动自 OpenBSD 导入，支持 Intel 3160／7260／7265 无线芯片组，附提交号。",
    "这是驱动面的扩面：新芯片组进树。iwm 来自 OpenBSD，说明跨 BSD 移植仍是无线扩面的常用路径。",
    "引文 B：无线网络栈改为默认不再显示物理无线设备，要看设备须查 sysctl net.wlan.devices，同样附提交号与赞助方。",
    "这条不是加功能，而是改接口：默认隐藏设备，查询方式换成 sysctl。扩面与收紧在同一年发生。",
    "thesis 说“扩面覆盖驱动与协议栈”——两条正好各占一面：A 是驱动，B 是协议栈行为。方向成立。",
    "但 B 的性质要说清：它是栈的默认行为调整，不是能力扩张。把它算进“扩面”，须限定为“协议栈的可见性与查询接口变化”。",
    "为什么改默认？无线设备名（wlan0 等）与物理设备（iwm0 等）并存，默认全列容易混淆；改为按需查询，界面更干净。",
    "这是 FreeBSD 无线栈的结构使然：物理驱动与 wlan(4) 虚拟接口分层；默认隐藏物理设备，等于默认只呈现虚拟接口。",
    "与 11.5.2 的分工：11.5.2 记图形栈期望提升，本节记无线驱动与栈行为；两节合看才是“现代设备进入预期”的两面。",
    "与 11.5.3 的分工：11.5.3 记设备接入顺序（按驱动成熟度），本节记无线这一类的具体扩面。",
    "与 11.2.x 的衔接：新架构与新设备都要求启动与设备模型跟上；arm64 属架构面，无线属设备面，两条线在 11.x 并行。",
    "驱动来源也值得记：iwm 从 OpenBSD 导入，说明 BSD 家族内的代码流动仍在；这与 11.x 多平台通用化的方向一致。",
    "芯片组名单的局限也要说：3160／7260／7265 是 2013—2015 年间的 Intel 无线芯片；公告只列这三款，不代表全部 Intel 设备可用。",
    "对读者的提示：看“支持扩展”，要分驱动（新硬件）、栈（行为与接口）、工具（查询方式）三层；三层变化的性质不同。",
    "限度：公告只有两条，不含驱动质量、吞吐与稳定性数据；本节不把“支持”读成“可用性达标”。",
    "小结：11.0 的无线扩面是“新驱动进树＋栈默认收紧＋查询接口更换”；thesis 的“覆盖驱动与协议栈”成立，但协议栈一面是接口变化而非能力扩张。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref11498#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b041）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第11章-FreeBSD 11.x：FreeBSD 离开传统 PC 的中心位置（2016–2018）\11.5-图形、无线与现代设备逐渐进入基本系统预期"
p = BASE + r"\11.5.1-无线支持的扩面进程.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 11\nsection: 11.5\nsubsection: 11.5.1\n"
      "thesis: 无线网络支持在 11.0 扩展，扩面覆盖驱动与协议栈。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b041 以 11.0 注记（ref 11498，L3）驱动＋栈两条填充；辨析栈一面为接口收紧\n---\n")
s = (fm + "# 11.5.1 无线支持的扩面进程\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：iwm(4) 自 OpenBSD 导入，支持 Intel 三款无线芯片组。") + "\n"
     + block(bid, "CL-RM-%d" % cmax, "说明记：无线栈默认隐藏物理设备，改用 net.wlan.devices 查询。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()