# -*- coding: utf-8 -*-
"""008-6 g6-b036 · V36 15.7.2 T318 填充（15.0 说明 + 13.0 说明，ref 3917／3912）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b036"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b036-008-6"
now = "2026-12-09 07:55:00"
SRC15 = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE release notes[EB/OL].[2026-12-09]."
SRC13 = "FreeBSD PROJECT. FreeBSD 13.0-RELEASE release notes[EB/OL].[2026-12-09]."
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
if REUSE == "LIVE":
    mc = c.execute("select max(CAST(SUBSTR(claim_id,7) AS INTEGER)) from claim where claim_id like 'CL-RM-%'").fetchone()[0]
    cmin, cmax = mc + 1, mc + 2
    print("live ids", cmin, cmax)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence where evidence_id like 'EV-SUP-%'").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 3)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
for i in range(2):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

b15, t15 = r.execute("select id, block_content from fulltext_blocks where reference_id='3917' and block_index=0").fetchone()
b13, t13 = r.execute("select id, block_content from fulltext_blocks where reference_id='3912' and block_index=0").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q
    return q


q1 = cut(t15, "The venerable 32-bit hardware platforms", "last supported 32-bit platform.")
q2 = cut(t13, "Removed support for version 5 of the 32-bit ARM architecture", "a TARGET_ARCH of armv7 .")

EVS = [
    (evs[0], q1, "15.0 说明记：i386／armv6／32 位 powerpc 三个 32 位平台退役；32 位应用支持由各自 64 位平台的兼容模式承担；armv7 为最后一个受支持的 32 位平台。", 0.9),
    (evs[1], q2, "13.0 说明记：移除 32 位 ARM v5 支持，TARGET=arm 构建默认改为 armv7。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "FreeBSD 15.0 退役 i386／armv6／32 位 powerpc，32 位应用转由 64 位平台兼容模式承担，armv7 是最后一个受支持的 32 位平台。", evs[0]),
    ("CL-RM-%d" % cmax, "FreeBSD 13.0 移除 ARMv5 并把 TARGET=arm 默认改为 armv7——32 位 ARM 的重心在 13.x 已由 v5 移到 v7。", evs[1]),
]
for ev, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:3917" if ev == evs[0] else "SRC-ref:3912",
               "block:references_fulltext:%s" % (b15 if ev == evs[0] else b13), q, "en", fact, "quote",
               "2025-11-27" if ev == evs[0] else "2021-04-13", "day", conf, now, now])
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
    "15.7.1 记了退出的名单；15.7.2 记名单上的例外——armv7 留了下来。名单与例外合看，才是“传统 32 位系统退出主体平台体系”的完整图景。",
    "引文 A 把三层事实写在一起：i386、armv6、32 位 powerpc 三个平台退役；32 位应用支持改由各自 64 位平台的兼容模式承担；armv7 是最后一个受支持的 32 位平台。",
    "这段先把“平台退役”与“应用兼容”分开：硬件平台退役，不等于 32 位代码不能跑——兼容模式留在 64 位平台上，跑的是二进制，不是平台。",
    "armv7 的例外不是临时起意。引文 B 来自 13.0 说明：移除 ARMv5 支持，TARGET=arm 的构建默认改为 armv7。13.x 时代，32 位 ARM 的重心已经从 v5 移到 v7。",
    "从 v5 到 v7 是一次代际替换，不是新增：同样是 32 位，指令集与板级支持换了代。15.0 留下 v7、退掉 v5 的后继者（armv6 也在退名单里），线索是连贯的。",
    "为什么留 armv7？公告没有给理由。可核的事实只有两条：它是最后一个受支持的 32 位平台；32 位应用可走兼容模式。理由（板级生态、嵌入式用户、维护成本）须另找材料，本节的限度在此。",
    "thesis 说“armv7 作为二级平台保留，例外以档位表说明”。逐句对：“保留”成立；“二级平台”与“档位表说明”在 15.0 公告里都找不到——公告只说 supported，不用 tier 一词。",
    "档位表（Tier-1／2／3）是另一套文档，2023 年 Ed Maste 的文章引过；15.0 的发行说明不引档位。把 supported 读成 Tier-2 是推断，不是引文。",
    "所以“例外以档位表说明”宜改述为“例外以发行说明的 supported 表述保留，档位归属须查档位表”。这是本节要标的差异，也是 thesis 与材料的唯一冲突点。",
    "与 15.7.1 的分工：15.7.1 记名单（谁退），本节记名单的边界（谁留、可核的理由到哪为止）。两节合看，退出与保留各有其账。",
    "与 15.7.3 的分工：15.7.3 记连带（包仓库、第三方软件），本节记平台本身的去留。平台决策在前，连带清理在后。",
    "与 13.6 的呼应：13.x 章已记历史架构进入最后支持阶段；armv7 在 13.0 是默认构建目标，到 15.0 成为最后的 32 位平台——同一条线，从中心退到边缘。",
    "“兼容模式”值得单说：它让 32 位应用在 64 位内核上跑，但不再是完整平台——没有 32 位内核、没有 32 位安装介质。用户拿到的是运行时，不是系统。",
    "这解释了“平台退役”与“应用兼容”为何能同时成立：退役的是平台承诺（安装、内核、包），保留的是 ABI 兼容（库与模拟）。两条承诺不在同一层。",
    "armv7 的例外还有一层：它保留下来的不只是 ABI，还有完整平台（内核、安装、包）。所以它不是“兼容模式的附庸”，而是唯一仍在平台承诺内的 32 位架构。",
    "对读者的提示：看到“某平台退役”，先问退役的是平台还是 ABI；两者混读，会高估或低估影响。armv7 正是两条线尚未完全分离的样本。",
    "历史位置：15.0 之后，FreeBSD 的主体平台全为 64 位；armv7 是唯一的 32 位遗留，且集中在少数板卡。32 位时代以一个例外收尾，而不是一刀切结束。",
    "限度：公告只有三句话，不含 armv7 的用户规模、维护者与支持期限；本节不补这些数字，也不把“最后一个”读成“永久”。",
    "小结：armv7 的例外是可核的——最后一个受支持的 32 位平台，且保有完整平台承诺；但“二级平台／档位表”是推断。thesis 宜改述为“armv7 以 supported 表述保留，档位归属另查档位表”。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ("3917" if src == SRC15 else "3912") + "#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b036）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）\15.7-传统 32 位系统退出主体平台体系"
p = BASE + r"\15.7.2-退出后的 armv7 例外.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 15\nsection: 15.7\nsubsection: 15.7.2\n"
      "thesis: armv7 作为二级平台保留，例外以档位表说明。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b036 以 15.0／13.0 发行说明（ref 3917／3912，L3）填充；辨析“二级平台／档位表”属推断\n---\n")
s = (fm + "# 15.7.2 退出后的 armv7 例外\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(b15, "CL-RM-%d" % cmin, "说明记：三平台退役，32 位应用走兼容模式，armv7 为最后受支持的 32 位平台。", SRC15) + "\n"
     + block(b13, "CL-RM-%d" % cmax, "13.0 说明记：移除 ARMv5，TARGET=arm 默认改 armv7。", SRC13) + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()