# -*- coding: utf-8 -*-
"""008-6 g6-b052 · V36 12.1.3 T318 填充（12.3 注记 ref 11515 ＋ 12.1 注记 ref 11513）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b052"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b052-008-6"
now = "2026-12-09 18:20:00"
SRC3 = "FreeBSD PROJECT. FreeBSD 12.3-RELEASE release notes[EB/OL].[2026-12-09]."
SRC1 = "FreeBSD PROJECT. FreeBSD 12.1-RELEASE release notes[EB/OL].[2026-12-09]."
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

b3, t3 = r.execute("select id, block_content from fulltext_blocks where reference_id='11515'").fetchone()
b1, t1 = r.execute("select id, block_content from fulltext_blocks where reference_id='11513'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t3, "For example, i486 does not have 64-bit atomics", "This change does not affect the FreeBSD 12.x series of releases.")
q2 = cut(t1, "As result of converting mps(4) to use atomic_swap_64", "[r352761]")

EVS = [
    (evs[0], b3, "SRC-ref:11515", q1, "12.3 说明记：i486 无 64 位原子操作（内核可模拟、用户态不能）；32 位 amd64 库自始为 i686；多数 32 位测试由开发者在 64 位硬件上用 lib32 与 COMPAT_FREEBSD32 完成；此为 i386 默认 CPUTYPE 的最后一次上调。", 0.9),
    (evs[1], b1, "SRC-ref:11513", q2, "12.1 说明记：mps(4) 改用 atomic_swap_64 后，在 32 位 powerpc 与 mips 上被禁用（r352761）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "12.3 说明记 32 位测试主要在 64 位硬件以 lib32＋COMPAT_FREEBSD32 完成，且 i386 默认 CPUTYPE 为最后一次上调——32 位由主体转为兼容目标，测试资源随之迁移。", evs[0]),
    ("CL-RM-%d" % cmax, "12.1 说明记 mps(4) 用 atomic_swap_64 后在 32 位 powerpc／mips 禁用——新代码按 64 位假设写，32 位平台以功能裁剪承受角色转换。", evs[1]),
]
for ev, bid, src, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, src, "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2021-12-07" if src == "SRC-ref:11515" else "2019-11-04", "day", conf, now, now])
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
    "12.1 讲 64 位系统逐渐成为主要运行环境；12.1.3 问 32 位的角色如何转换。12.3 的注记有一段把逻辑写透：32 位测试主要在 64 位硬件上做。",
    "引文 A（12.3）：变更理由——i486 没有 64 位原子操作，内核可以模拟、用户态不能；32 位 amd64 库自始就是 i686；多数 32 位测试由开发者在 64 位硬件上用 lib32 与 COMPAT_FREEBSD32 完成。",
    "这段把“兼容目标”写实：32 位不再是独立运行环境，而是 64 位系统上的库与兼容层。",
    "引文 B（12.1）：因 mps(4) 改用 atomic_swap_64，该驱动在 32 位 powerpc 与 mips 上被禁用。",
    "这条是角色转换的技术表现：新代码按 64 位假设写，32 位平台失去功能，而不是失去位宽。",
    "thesis 说“32 位由主体转为兼容目标”——两段都支持：测试资源搬走（A）、功能按 32 位裁剪（B）。",
    "“角色转换改变测试资源分配”也成立：测试从 32 位硬件转到 lib32；但这是开发实践，不是公告承诺，措辞要限定。",
    "引文 A 的末尾还有一句：这是 i386 默认 CPUTYPE 的最后一次上调；说明 32 位不再作为性能目标演进。",
    "引文 B 的机制值得说：atomic_swap_64 是 64 位原语，32 位平台要么模拟、要么禁用驱动；驱动选择禁用。",
    "两种做法的差别：库层可以模拟（i486 原子操作），驱动层不愿背模拟成本；分工按层次定。",
    "与 12.1.1 的分工：12.1.1 记 64 位成为主要环境，本节记 32 位角色如何转（测试与功能两侧）。",
    "与 12.3.x 的分工：12.3.x 记架构退出清单，本节记未退出但降级的 32 位。",
    "与 13.4.x 的呼应：13.x 章继续这一过程（32 位与主体分离），12.x 是起点。",
    "对用户的影响：32 位应用仍可跑（lib32），但新硬件与驱动不再为 32 位优化；预期要调低。",
    "对项目的影响：测试从 32 位硬件转向 64 位上的 lib32，成本下降，覆盖面也变窄。",
    "限度：两段都出自 12.x 注记的具体变更说明，不含 32 位用户规模；本节不推规模结论。",
    "小结：12.x 的 32 位角色转换由两件事写成——测试搬到 64 位＋lib32，功能按 64 位原语裁剪；主体与兼容的分界由此清楚。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract, src):
    ref = "11515" if src == SRC3 else "11513"
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b052）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）\12.1-64 位系统逐渐成为 FreeBSD 的主要运行环境"
p = BASE + r"\12.1.3-32 位角色的转换.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: 12.1\nsubsection: 12.1.3\n"
      "thesis: 32 位由主体转为兼容目标，角色转换改变测试资源分配。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b052 以 12.3／12.1 注记（ref 11515／11513，L3）填充；测试实践与功能裁剪两侧\n---\n")
s = (fm + "# 12.1.3 32 位角色的转换\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(b3, "CL-RM-%d" % cmin, "12.3 说明记：32 位测试靠 64 位硬件＋lib32，i386 CPUTYPE 最后上调。", SRC3) + "\n"
     + block(b1, "CL-RM-%d" % cmax, "12.1 说明记：mps(4) 用 atomic_swap_64 后在 32 位 powerpc／mips 禁用。", SRC1) + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()