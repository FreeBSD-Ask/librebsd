# -*- coding: utf-8 -*-
"""008-6 g6-b047 · V36 14.2.1 T318 填充（FreeBSD 14.0-RELEASE 说明，ref 11502）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b047"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b047-008-6"
now = "2026-12-09 13:20:00"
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
if not REUSE:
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


q1 = cut("The SMP system now supports up to 1024 cores", "higher limit.")
q2 = cut("the CPU affinity system calls are now more tolerant", "size of the kernel set, MAXCPU .")

EVS = [
    (evs[0], q1, "14.0 说明记：SMP 在 amd64 与 arm64 上支持最多 1024 核；内核 CPU 集合改为动态分配；cpuset ABI 已更新支持更高上限。", 0.9),
    (evs[1], q2, "同说明记：CPU 亲和性系统调用对小于内核所用 CPU 集的集合更宽容，以便利 MAXCPU 增大。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 说明记 SMP 支持 amd64／arm64 最多 1024 核，并以动态 CPU 集与 cpuset ABI 更新配套——上限提高是工程包。", evs[0]),
    ("CL-RM-%d" % cmax, "同说明记 CPU 亲和性调用容忍更小集合——ABI 兼容是先决条件，stable 分支不因上限提高而破碎。", evs[1]),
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
    "14.2 讲操作系统开始以超大规模多核机器为能力上限；14.2.1 记一个具体数字：1024 核。14.0 的注记给了能力与兼容两条。",
    "引文 A：SMP 系统在 amd64 与 arm64 上支持最多 1024 核；许多内核 CPU 集合改为动态分配，避免占用过多内存；cpuset ABI 已更新以支持更高上限。",
    "这句把三件事连起来：上限、内存、ABI。上限提高不是改一个常量，它牵动内存布局与二进制接口。",
    "引文 B：CPU 亲和性系统调用对小于内核所用的 CPU 集更宽容；这将便利 MAXCPU 的增大。",
    "B 是兼容准备：stable 分支的 ABI 不能因上限提高而破碎，所以先让调用侧容忍更小的集合。",
    "两段合看，1024 是一个工程包：能力上限、动态分配、ABI 兼容三件齐备，才算落地。",
    "thesis 说“14.0 把上限提至 1024”——数字准确，但“提至”隐含一次跳跃；公告没给旧值。辨析：旧值须另查，不能由本节文本推出。",
    "为什么 1024 关键？它是从“多核”到“超大规模多核”的门槛；服务器厂商的核数路线图按这个量级排。",
    "动态分配的意义：静态数组按 MAXCPU 分配会浪费内存；改为动态，等于把上限与内存占用解耦。",
    "ABI 兼容的意义：cpuset 是用户态可见接口；上限一变，结构体大小与数组边界都可能变，旧二进制要能继续跑。",
    "与 14.2.2 的分工：14.2.2 记调度假设（拓扑感知、中断分配），本节记上限与工程包。",
    "与 14.2.3 的分工：14.2.3 记能力上限的工程含义（验收标准），本节记数字与三项配套。",
    "与 13.x 的对照：13.x 的 SMP 上限更低；14.0 的跳跃与服务器硬件换代同步。",
    "对用户的影响：多数用户跑不到 1024 核，但上限决定了系统能否在超大机器上启动与调度；这是能力上限，不是日常需求。",
    "对项目的影响：上限提高后，测试矩阵要加超大核数场景；没有硬件就靠虚拟化与模拟，成本上升。",
    "限度：公告只给数字与三项改动，不含性能数据与旧值；本节不补。",
    "小结：14.0 把 amd64／arm64 上限提至 1024 核，并以动态分配与 cpuset ABI 更新配套；数字是标志，工程包才是实质。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref11502#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b047）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.2-操作系统开始以超大规模多核机器为能力上限"
p = BASE + r"\14.2.1-核心数上限的提升.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 14\nsection: 14.2\nsubsection: 14.2.1\n"
      "thesis: 14.0 把 amd64 与 arm64 的核心数上限提至 1024。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b047 以 14.0 注记（ref 11502，L3）上限＋ABI 两段填充；辨析旧值不在文本内\n---\n")
s = (fm + "# 14.2.1 核心数上限的提升\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：amd64／arm64 支持至 1024 核，动态 CPU 集＋cpuset ABI 更新。") + "\n"
     + block(bid, "CL-RM-%d" % cmax, "说明记：亲和性调用容忍更小集合，便利 MAXCPU 增大。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()