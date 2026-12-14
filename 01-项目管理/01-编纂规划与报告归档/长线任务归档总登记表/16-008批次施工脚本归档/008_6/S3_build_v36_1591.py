# -*- coding: utf-8 -*-
"""008-6 g6-b037 · V36 15.9.1 T318 填充（FreeBSD 15.0-RELEASE 说明，ref 3917）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b037"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b037-008-6"
now = "2026-12-09 08:15:00"
SRC = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE release notes[EB/OL].[2026-12-09]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


REUSE = os.environ.get("LOCK_IDS")
if REUSE == "LIVE":
    cmin = cmax = None
elif REUSE:
    cmin, cmax = [int(x) for x in REUSE.split(",")]
    print("reuse lock", cmin, cmax)
else:
    rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                        "--tag", TAG, "--session", SESSION, "--count", "3"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
    assert cmax - cmin == 2, (cmin, cmax)
    print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
if REUSE == "LIVE":
    mc = c.execute("select max(CAST(SUBSTR(claim_id,7) AS INTEGER)) from claim where claim_id like 'CL-RM-%'").fetchone()[0]
    cmin, cmax = mc + 1, mc + 3
    print("live ids", cmin, cmax)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence where evidence_id like 'EV-SUP-%'").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 4)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
for i in range(3):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='3917' and block_index=0").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q
    return q


q1 = cut("fdisk(8) has been deprecated in favor of gpart(8)", "to migrate to gpart(8) .")
q2 = cut("Deprecation notice for syscons(4) has been added.", "in one or two major release cycles.")
q3 = cut("The shar utility has been removed.", "sysutils/freebsd-shar .")

EVS = [
    (evs[0], q1, "15.0 说明记：fdisk(8) 因让位于 gpart(8) 已弃用甚久但未移除，运行会显示迁移警告。", 0.9),
    (evs[1], q2, "同说明记：syscons(4) 已加弃用公告（不兼容 UEFI、不支持 UTF-8、受 Giant 锁约束），移除无具体时间表，Giant 支持预计在一两个大版本周期内消失。", 0.9),
    (evs[2], q3, "同说明记：shar 工具已从基本系统移除，以 sysutils/freebsd-shar 端口续存。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "15.0 说明记 fdisk(8) 长期弃用而未移除、仅提示迁移——弃用不等于退场，边界可停在警告档。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "同说明记 syscons(4) 弃用但无移除时间表，时点取决于 Giant 锁退役——退场时程挂在依赖项而非版次。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "同说明记 shar 已移除、以 port 续存——退场可转由 Ports 承接，基本系统边界因此可缩而功能不断。", evs[2]),
]
for ev, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:3917", "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2025-11-27", "day", conf, now, now])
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
    "15.9 讲基本系统边界的重划，第一小节要问的是：重划是一次性的“退场”，还是分档推进的过程？15.0 的说明给了三个样本，恰好覆盖三种档位。",
    "样本一（引文 A）：fdisk(8) 因让位于 gpart(8) 已弃用甚久，但一直没有移除；运行它会显示警告，提示用户迁移。这是“弃用但不退场”的档位。",
    "这一档的含义是：边界已经画出（新工具替代旧工具），但旧工具仍在树里。弃用公告是承诺的方向，不是承诺的日期。",
    "样本二（引文 B）：syscons(4) 被加上弃用公告，理由写得很具体——不兼容 UEFI、不支持 UTF-8、受 Giant 锁约束；移除没有具体时间表，只给出依赖条件：Giant 锁支持预计在一两个大版本周期内消失。",
    "这是“弃用且定时程，但时程挂在依赖项上”的档位。它说明边界调整的节奏不由版次直接决定，而由旧代码所依赖的机制何时退役决定。",
    "样本三（引文 C）：shar 工具已被移除，但以 sysutils/freebsd-shar 端口续存。这是“退场并转移承接”的档位——基本系统缩小，功能不断。",
    "三档并列，thesis“调整以发行集退场为标志”就显得只覆盖了第三档。fdisk 与 syscons 都还在树里，边界已动、退场未完成。",
    "所以本节要标的差异是：边界重划以“弃用—警告—移除或转 port”的多档状态推进，退场只是其中一档，且往往是最晚的一档。建议 thesis 改述为“调整以弃用、警告、移除的多档状态推进，退场为末档”（待批）。",
    "三档的判据也能读出来：fdisk 的替代品成熟（gpart 长期可用），所以停在警告；syscons 的替代受硬件与锁机制牵制，所以时程不定；shar 的功能可完整由 port 承接，所以直接移除。",
    "反面看，退场需要三个条件同时具备：替代品可用、依赖机制可退役、功能有承接处。缺一条，就只能停在弃用或警告档。",
    "与 15.8 的呼应：集合化把发行版拆成可管理的包集合，shar 转 port 正是这条逻辑的末端——基本系统不再承担所有工具，只承担必须随系统走的工具。",
    "与 15.1.x 的呼应：pkgbase 让 base 可拆包，未来类似的“退场”可以以包的形式转移，而不必每次都在基本系统里删代码；15.0 的 shar 是这条路的先例。",
    "与 15.9.2 的分工：15.9.2 记判据与时程（维护成本、用户影响、发行周期），本节记状态机——同一个边界的三种档位。判据解释为什么停在哪一档，状态机描述停的样子。",
    "与 15.9.3 的分工：15.9.3 记结果未定；本节记已发生的三档事实。已定与未定，两节各写一面。",
    "syscons 的样本还说明“技术理由”可以写得很细：UEFI 兼容、UTF-8、Giant 锁，三条都是可核的工程约束，而不是“过时了”这种笼统说法。判据公开，用户才能预期。",
    "fdisk 的样本则说明“长期弃用”是一种稳定状态：既不给期限，也不移除，只在运行时提醒。对用户而言，这比突然移除更可预期；对项目而言，这保留了回退余地。",
    "对读者的提示：看到“deprecated”，先问它停在哪个档——只警告、有依赖条件、还是已转 port；三档的工程量与风险完全不同。",
    "限度：公告只给三个样本，且 syscons 的时程是“预计”而非承诺；本节不把三档读成普遍阶段论，只按 15.0 的文本记三种状态。",
    "小结：15.0 的边界重划以三档推进——fdisk 弃用未移、syscons 弃用待依赖退役、shar 移除转 port。thesis 的“以发行集退场为标志”只及末档，宜改述为多档状态推进。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref3917#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b037）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）\15.9-基本系统边界的重新划定与反复调整"
p = BASE + r"\15.9.1-边界重划的反复性.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 15\nsection: 15.9\nsubsection: 15.9.1\n"
      "thesis: 基本系统边界在 15.x 反复调整，调整以发行集退场为标志。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b037 以 15.0 说明（ref 3917，L3）三样本填充；辨析“退场为标志”只及末档\n---\n")
s = (fm + "# 15.9.1 边界重划的反复性\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n" + qlines(q3) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：fdisk 弃用甚久未移除，仅提示迁移。") + "\n"
     + block(bid, "CL-RM-%d" % (cmin + 1), "说明记：syscons 弃用无时间表，时程挂在 Giant 锁退役。") + "\n"
     + block(bid, "CL-RM-%d" % (cmin + 2), "说明记：shar 已移除，以 port 续存。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()