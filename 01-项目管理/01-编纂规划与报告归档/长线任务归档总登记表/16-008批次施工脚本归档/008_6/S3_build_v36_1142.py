# -*- coding: utf-8 -*-
"""008-6 g6-b051 · V36 11.4.2 T318 填充（FreeBSD 11.0-RELEASE 说明，ref 11498）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b051"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b051-008-6"
now = "2026-12-09 17:05:00"
SRC = "FreeBSD PROJECT. FreeBSD 11.0-RELEASE release notes[EB/OL].[2026-12-09]."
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

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='11498'").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut("The VT kernel configuration file has been removed", "reboot the system.")
q2 = cut("The vt(4) driver has been updated", "kern.vt.kbd_* variants.")

EVS = [
    (evs[0], q1, "11.0 说明记：VT 内核配置文件移除，vt(4) 进 GENERIC；启用方式为 loader 提示符 set kern.vty=vt 或 loader.conf 加项后重启（r268045）。", 0.9),
    (evs[1], q2, "同说明记：vt(4) 更新，把位图化的 kern.vt.spclkeys 换成逐个 kern.vt.kbd_* 变量（r273178）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "11.0 说明记 VT 配置移除、vt(4) 进 GENERIC——输出侧的变化是默认化，非新驱动。", evs[0]),
    ("CL-RM-%d" % cmax, "同说明记 spclkeys 位图改为逐键 kbd_* 变量——输入侧的变化是接口细化，两侧各有结构性调整。", evs[1]),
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
    "11.4 讲现代控制台取代传统终端硬件假设；11.4.2 问替代件覆盖哪两侧。11.0 的注记给了输出侧与输入侧各一条。",
    "引文 A：VT 内核配置文件被移除，vt(4) 驱动进入 GENERIC；启用方式是在 loader 提示符执行 set kern.vty=vt，或在 loader.conf 加 kern.vty=vt 后重启。",
    "这是输出侧：控制台驱动从“可选配置”变成“默认在内核里”。变的不是驱动本身，而是它的默认位置。",
    "引文 B：vt(4) 驱动更新，把位图化的 kern.vt.spclkeys sysctl 换成逐个 kern.vt.kbd_* 变量。",
    "这是输入侧：键盘映射从一张位图换成逐键变量。输出与输入各有一处结构性变化。",
    "thesis 说“替换涉及输入与输出两侧”——两条正好对应，成立。",
    "但“替换面覆盖安装器”在两条引文里没有依据；安装器是否使用 vt(4) 须另证。辨析须标出这一点。",
    "为什么配置文件被移除？因为 vt 进 GENERIC 后，单独的内核配置没有意义；默认化减少了“装完没控制台”的风险。",
    "输入侧的变化更细：spclkeys 是位图式的特殊键表，kbd_* 是逐键变量；后者的可读性与可脚本化更好。",
    "两侧变化的性质不同：输出侧是默认化（位置变化），输入侧是接口细化（表达方式变化）。",
    "与 11.4.1 的分工：11.4.1 记终端假设退场（为什么换），本节记替代件的两侧（换了什么）。",
    "与 11.4.3 的分工：11.4.3 记图形与控制台衔接；本节只记控制台驱动自身。",
    "与 11.3.x 的呼应：UEFI 引导与 vt 控制台是同一代平台变化的两面；一个管启动，一个管显示。",
    "对用户的影响：默认就有 vt 控制台，装完即用；自定义键盘映射要改用 kbd_* 变量，旧脚本要改。",
    "对项目的影响：默认化减少配置分支，但也让 vt 的问题影响所有安装；测试面从“可选”变“必测”。",
    "限度：公告只有两条，不含安装器使用 vt 的说明与图形会话细节；本节不补。",
    "小结：11.0 的控制台替换在输出侧默认化（VT 配置移除、vt 进 GENERIC），在输入侧接口细化（spclkeys→kbd_*）；安装器一面无文本依据。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref11498#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b051）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第11章-FreeBSD 11.x：FreeBSD 离开传统 PC 的中心位置（2016–2018）\11.4-现代控制台取代传统终端硬件假设"
p = BASE + r"\11.4.2-控制台驱动的替代件.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 11\nsection: 11.4\nsubsection: 11.4.2\n"
      "thesis: 控制台驱动替换涉及输入与输出两侧，替换面覆盖安装器。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b051 以 11.0 注记（ref 11498，L3）输出＋输入两侧填充；辨析“覆盖安装器”无文本依据\n---\n")
s = (fm + "# 11.4.2 控制台驱动的替代件\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：VT 配置移除、vt(4) 进 GENERIC，经 loader 启用。") + "\n"
     + block(bid, "CL-RM-%d" % cmax, "说明记：spclkeys 位图改为逐键 kbd_* 变量。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()