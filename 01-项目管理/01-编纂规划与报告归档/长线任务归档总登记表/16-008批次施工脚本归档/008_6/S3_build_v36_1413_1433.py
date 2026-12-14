# -*- coding: utf-8 -*-
"""008-6 g6-b055 · V36 14.1.3／14.3.3 T318 填充（14.0 注记 ref 11502 EOL 与缓冲段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b055"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b055-008-6"
now = "2026-12-09 21:10:00"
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
                        "--tag", TAG, "--session", SESSION, "--count", "4"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
    assert cmax - cmin == 3, (cmin, cmax)
    print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence where evidence_id like 'EV-SUP-%'").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 5)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
for i in range(4):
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


q1 = cut("With the release of 14.0-RELEASE in November 2023,",
         "support for deprecated 32-bit platforms will end in November 2028.")
q2 = cut("The project may choose to alter this approach when FreeBSD 15.0 is released",
         "Any alterations will be driven by community feedback and committed efforts to support these platforms.")
q3 = cut("The FreeBSD stable/14 and earlier branches will retain existing 32-bit kernel and world support.",
         "as long as those branches are supported by the ports system.")
q4 = cut("With the current support schedule, stable/14 will reach end of life (EOL) 5 years after the release of FreeBSD 14.0-RELEASE.",
         "including source releases, pre-built packages, and support for building applications from ports.")

EVS = [
    (evs[0], "14.0 说明记：以 14.0 于 2023 年 11 月发行为起点，已弃用 32 位平台的支持将于 2028 年 11 月终止——终止时点由发行日期加五年推出。", 0.9),
    (evs[1], "14.0 说明记：项目可以在 15.0 发行时选择调整该办法，为弃用平台中的一个或多个延长某种程度的支持；任何调整将由社区反馈与实际投入驱动。", 0.9),
    (evs[2], "14.0 说明记：stable/14 及更早分支将保留既有 32 位内核与 world 支持，ports 系统亦保留为 32 位系统构建 port 与 package 的既有支持，只要这些分支仍受 ports 系统支持。", 0.9),
    (evs[3], "14.0 说明记：按现行支持时间表，stable/14 将在 14.0 发行五年后到达生命期结束（EOL）；该 EOL 将标志对弃用 32 位平台支持的终止，包括源码发行、预构建包与从 ports 构建应用的支持。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 说明记以发行日期加五年给出弃用 32 位平台支持的终止时点（2023 年 11 月至 2028 年 11 月）——扩张终止有明确的制度时间标记，而非模糊的“将来”。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "14.0 说明记保留在 15.0 发行时调整该办法的余地，调整由社区反馈与实际投入驱动——制度标记是“可复核的承诺”，不是不可更改的终局。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "14.0 说明记 stable/14 及更早分支保留既有 32 位内核、world 与 ports 支持——缓冲期由旧分支的支持窗口提供，退出因此不即刻切断旧平台。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "14.0 说明记 stable/14 的 EOL（14.0 发行五年后）标记弃用 32 位平台支持的终止，含源码、预构建包与 ports 构建——缓冲有终点，终点与分支 EOL 绑定。", evs[3]),
]
for idx, (ev, fact, conf) in enumerate(EVS):
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11502", "block:references_fulltext:%s" % bid,
               [q1, q2, q3, q4][idx], "en", fact, "quote", "2023-11-20", "day", conf, now, now])
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P1 = [
    "14.1 讲多架构扩张转向有限而稳定的平台集合；14.1.3 问扩张终止有没有制度标记。14.0 的说明给了一个日期。",
    "引文 A：以 14.0 于 2023 年 11 月发行为起点，已弃用 32 位平台的支持将于 2028 年 11 月终止。",
    "这是一条很典型的制度标记：终止时点不是“将来某时”，而是由发行日期加五年推出的具体年月。",
    "引文 B：项目可以在 15.0 发行时选择调整该办法，为弃用平台中的一个或多个延长某种程度的支持；任何调整由社区反馈与实际投入驱动。",
    "B 段说明这个标记不是不可更改的终局，而是一条带调整条款的承诺；制度性正体现在“可复核、可调整”两点。",
    "thesis 说“扩张终止以发行说明记录”——两段都支持：A 给时点，B 给调整程序，均以发行说明为载体。",
    "但要注意：发行说明是记录载体，不是决策机关。真正的决策在项目治理与社区讨论里，说明只是把它写成可引用的形式。",
    "为什么制度标记重要？因为它把“不再扩张”从一种氛围变成可检验的承诺：到 2028 年 11 月，支持是否真的终止，可以核对。",
    "五年这个数字也不是随意的：它与 FreeBSD 分支的支持周期传统一致，制度标记借用了既有的时间惯例。",
    "B 段的调整条款同样值得记：它保留了政策的弹性，避免把未来锁死；对读者，这意味着“终止”应读作“默认终止，除非另行公告”。",
    "与 14.1.1 的分工：14.1.1 记平台集合的边界（谁进出），本节记边界的制度形式（何时、以何程序生效）。",
    "与 14.1.2 的分工：14.1.2 记档位（支持强度），本节记期限（支持时长）；强度与时长是两个维度。",
    "与 14.3.3 的呼应：制度标记与缓冲期是一体两面——标记给终点，缓冲给路径。",
    "限度：两段均出自 14.0 说明，属项目自述；实际的执行情况要到 2028 年前后才能检验。",
    "小结：扩张终止的制度标记＝发行日期加五年的终止时点＋可调整条款；它把政策写成可核对的形式，但可核对不等于已兑现。",
]

P2 = [
    "14.3 讲历史平台退出不再影响主体系统连续性；14.3.3 问退出如何以公告加缓冲处置。14.0 说明把缓冲写得很具体。",
    "引文 A：stable/14 及更早分支将保留既有 32 位内核与 world 支持，ports 系统亦保留为 32 位系统构建 port 与 package 的既有支持，只要这些分支仍受 ports 系统支持。",
    "引文 B：按现行支持时间表，stable/14 将在 14.0 发行五年后到达生命期结束（EOL）；该 EOL 将标志对弃用 32 位平台支持的终止，包括源码发行、预构建包与从 ports 构建应用的支持。",
    "A 段给的是缓冲：旧分支保留 32 位支持，退出不是即刻切断；B 段给的是终点：缓冲随分支 EOL 一并结束。",
    "thesis 说“退出以公告加缓冲期处置，缓冲期由旧版支持窗口提供”——两段都支持，且把缓冲的载体写明了：stable 分支及其 ports。",
    "这里的分工很清晰：公告（何时终止）与缓冲（终止前怎么用旧分支）是两件事，说明里分开写。",
    "缓冲的结构是“分支继承”：用户的迁移路径不是留在原平台，而是留在原分支；分支 EOL 之后，平台支持才真正消失。",
    "这也解释了为什么 32 位支持能拖到 2028 年：不是项目在持续投入，而是旧分支的维护窗口自然延伸到那里。",
    "对用户，缓冲期的意义是可规划：知道 EOL 时点，就能安排迁移；对项目，缓冲期是免责声明：旧分支之外不再提供支持。",
    "A 段末尾的限定条件“只要这些分支仍受 ports 系统支持”也值得记：缓冲不是无条件的，ports 系统的政策可以提前结束它。",
    "B 段的“包括源码发行、预构建包与从 ports 构建应用”三项，把“支持终止”的覆盖面写全：不是只停二进制，源码与构建也一并停。",
    "与 14.1.3 的分工：14.1.3 记制度标记（终止时点），本节记缓冲机制（终止前的路径）。",
    "与 13.6.x 的呼应：MIPS 在 13-STABLE 的保留是同一机制的前例——旧分支承载缓冲，直到其生命期结束。",
    "与 14.3.1／14.3.2 的关系：解耦与连续性证据是机制层面，本节是公告与缓冲的操作层面。",
    "限度：两段只覆盖 32 位平台，其他平台（如 MIPS）的缓冲安排未在引文中给出；本节不推广到全部平台。",
    "小结：退出以公告给时点、以旧分支给缓冲；缓冲随分支 EOL 结束，终止覆盖面含源码、二进制与 ports 构建三条路径。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(cid, abstract):
    return ("<!-- DOC_MINE: ref11502#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b055）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）"


def write(path, sub, title, thesis, note, paras, qa, qb, ba, bb, ca, cb):
    p = path
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 14\nsection: " + sub.rsplit(".", 1)[0] + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + block(ca, ba) + "\n" + block(cb, bb) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


P1BASE = BASE + r"\14.1-从多架构扩张转向有限而稳定的平台集合"
P3BASE = BASE + r"\14.3-历史平台退出不再影响主体系统连续性"
assert os.path.isdir(P1BASE) and os.path.isdir(P3BASE), (P1BASE, P3BASE)

write(P1BASE + r"\14.1.3-扩张终止的制度标记.md", "14.1.3", "扩张终止的制度标记",
      "14.0 于 2023 年 11 月发行，扩张终止以发行说明记录。",
      "2026-12-09 g6-b055 以 14.0 注记（ref 11502，L3）填充；终止时点＋可调整条款构成制度形式",
      P1, q1, q2, "14.0 说明记：弃用 32 位平台支持将于 2028 年 11 月终止。",
      "14.0 说明记：项目可在 15.0 发行时调整该办法，由社区反馈与投入驱动。",
      "CL-RM-%d" % cmin, "CL-RM-%d" % (cmin + 1))
write(P3BASE + r"\14.3.3-退出的公告与缓冲.md", "14.3.3", "退出的公告与缓冲",
      "退出以公告加缓冲期处置，缓冲期由旧版支持窗口提供。",
      "2026-12-09 g6-b055 以 14.0 注记（ref 11502，L3）填充；缓冲＝旧分支继承，终点＝分支 EOL",
      P2, q3, q4, "14.0 说明记：stable/14 及更早分支保留 32 位内核、world 与 ports 支持。",
      "14.0 说明记：stable/14 的 EOL 标志弃用 32 位平台支持终止（源码／包／ports 构建）。",
      "CL-RM-%d" % (cmin + 2), "CL-RM-%d" % (cmin + 3))

c.close()
r.close()