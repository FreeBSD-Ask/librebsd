# -*- coding: utf-8 -*-
"""008-6 g6-b064 · V36 12.8.1／12.8.3 T318 填充（12.0 注记 ref 11499 移除与替代段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b064"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b064-008-6"
now = "2026-12-10 06:00:00"
SRC = "FreeBSD PROJECT. FreeBSD 12.0-RELEASE release notes[EB/OL].[2026-12-09]."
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
SKIP_DB = os.environ.get("SKIP_DB") == "1"
if not SKIP_DB:
    for i in range(4):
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


q1 = cut("The lmc(4) driver has been removed.", "[r333717]")
q2 = cut("Support for token-ring networks has been removed.", "[r332490] (Sponsored by DARPA, AFRL)")
q3 = cut("The asf(8) utility has been removed, as kgdb(1) now handles kernel module state internally.", "[r335222]")
q4 = cut("The jedec_ts(4) driver has been removed in 12.0-RELEASE, and its functionality replaced by jedec_dimm(4) .", "[r337033]")

EVS = [
    (evs[0], "12.0 说明记（Deprecated Drivers）：lmc(4)（r333144）、ixgb(4)（r333173）、nxge(4)（r333322）、vxge(4)（r333717）四个驱动已移除，各附赞助方。", 0.9),
    (evs[1], "12.0 说明记（Network Protocols）：token-ring 网络支持已移除（r331714），Arcnet 协议支持已移除（r332490），由 DARPA、AFRL 赞助。", 0.9),
    (evs[2], "12.0 说明记：asf(8) 工具已移除，因为 kgdb(1) 现已在内部处理内核模块状态（r335222）。", 0.9),
    (evs[3], "12.0 说明记：jedec_ts(4) 驱动自 12.0-RELEASE 移除，其功能由 jedec_dimm(4) 替代（r337033）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "12.0 说明记 lmc／ixgb／nxge／vxge 四驱动整批移除并各附提交号——卸载以主动清单形式执行，一次一版、逐项留痕。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "12.0 说明记 token-ring 与 Arcnet 两种协议支持被移除——卸载对象可上升至协议层，不只驱动；传统网络栈的整体退场以协议为单位计量。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "12.0 说明记 asf(8) 因 kgdb(1) 已接管内核模块状态而移除——卸载附理由，理由是“功能已被吸收”，替代路径由既有工具承担。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "12.0 说明记 jedec_ts(4) 移除且功能由 jedec_dimm(4) 替代——卸载写出替代件名称，替代路径成为移除条目的组成部分。", evs[3]),
]
if not SKIP_DB:
    for idx, (ev, fact, conf) in enumerate(EVS):
        c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
          evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
          values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                  [ev, "SRC-ref:11499", "block:references_fulltext:%s" % bid,
                   [q1, q2, q3, q4][idx], "en", fact, "quote", "2018-10-11", "day", conf, now, now])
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
    "12.8.1 问旧设计包袱如何主动卸载。12.0 说明的移除条目给了两种形态：驱动整批与协议整层。",
    "引文 A：lmc(4)、ixgb(4)、nxge(4)、vxge(4) 四个驱动已移除，各附提交号与赞助方。",
    "A 段是驱动层：四条并列、一次一版、逐项留痕；卸载不是“某天悄悄消失”，而是发行说明里的可核条目。",
    "引文 B：token-ring 网络支持已移除；Arcnet 协议支持已移除。",
    "B 段是协议层：卸载对象上升一整层，传统的网络栈整体退场；这类卸载的影响面比单个驱动大得多。",
    "thesis 说“旧设计以主动卸载方式退出，卸载先于新设计落地”——两段都支持“主动”，但是否“先于新设计”，引文未直接说明。",
    "这一点须辨析：lmc／ixgb／nxge／vxge 的移除没有附替代件，说明其硬件已无人使用；token-ring／Arcnet 亦然。卸载在这里是“因无对象而退出”，不是“被新设计替换而退出”。",
    "所以“卸载先于新设计”更适合描述另一类：先腾出位置，再有新实现。本节的证据只能证“主动清理”，不能证先后顺序。",
    "“主动”的判断依据是文本形态：条目式、附提交号、附赞助方；被动卸载往往不写条目，只在代码库中消失。",
    "驱动整批移除还有维护侧的意义：每个驱动都意味着持续的硬件适配与测试资源；移除即释放资源。",
    "协议层移除则更彻底：Arcnet 这类协议在现代网络中已无部署，保留它只剩历史负担。",
    "从史料学看，两类条目的分量不同：驱动条目可逐项计数，协议条目只能定性；研究卸载规模时须分开统计。",
    "与 12.8.2 的分工：12.8.2 甄选“卸谁”，本节记“卸的动作与形态”。",
    "与 12.8.3 的关系：本节的多项（驱动／协议）未附替代，恰好反衬 12.8.3 的“有替代”条目。",
    "限度：两段只覆盖 12.0 一个版本；12.x 全程的卸载清单须跨版汇总。",
    "小结：主动卸载的两种形态——驱动整批（4 项附提交号）与协议整层（token-ring／Arcnet）；证据只证“主动清理”，先后顺序须另证。",
]

P2 = [
    "12.8.3 问卸载后的替代方案。12.0 说明的两条把“替代”写进了移除条目本身。",
    "引文 A：asf(8) 工具已移除，因为 kgdb(1) 现已在内部处理内核模块状态。",
    "A 段是“功能被吸收”的替代：没有新工具，旧工具的功能并入既有工具；替代路径由 kgdb 承担。",
    "引文 B：jedec_ts(4) 驱动自 12.0-RELEASE 移除，其功能由 jedec_dimm(4) 替代。",
    "B 段是“新件替换”的替代：迁移路径明确到驱动名，用户知道该换用什么。",
    "thesis 说“卸载须给出替代路径，路径缺失者延后一轮”——两段都支持“给路径”，但“延后一轮”的处置本节无直接引文。",
    "这要辨析：说明中看不到“因为没替代所以延后”的记录；延后是制度推断，不是文本事实。",
    "两种替代形态的差别值得记：吸收式（asf→kgdb）不新增组件，维护面收窄；替换式（jedec_ts→jedec_dimm）以新件替旧件，维护面平移。",
    "吸收式对用户更友好：不必换用新名字，旧命令的入口消失但功能仍在；代价是发现路径要靠文档。",
    "替换式则要求用户主动适配：驱动名变了，内核配置要改；好处是责任清晰，新件有独立维护者。",
    "对照 12.8.1 的无替代移除（lmc／ixgb 等），可以看到“有替代／无替代”是卸载分类的核心维度：有替代者平滑，无替代者只能靠硬件淘汰自然退场。",
    "从史料看，替代路径的写法是条目质量的标志：写了替代件名的条目，可核性远高于只写“已移除”的条目。",
    "与 12.8.2 的呼应：甄选线（无人维护／无替代路径）中，“有替代”反而是可安全卸载的条件之一。",
    "与 12.2.3 的呼应：技术债清单里的 DRM 条目，其替代路径（kmod 包）正是本节所说的替换式。",
    "限度：两段只给替代关系，不含迁移工作量；替代是否真的等价，须以功能对比为准。",
    "小结：替代方案有两种形态——吸收式（asf→kgdb）与替换式（jedec_ts→jedec_dimm）；说明把替代写进移除条目，条目因此可核；“延后一轮”本节无据。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(cid, abstract):
    return ("<!-- DOC_MINE: ref11499#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b064）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）\12.8-旧设计包袱的主动卸载"


def write2(path, sub, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: 12.8\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("CL-RM-%d" % cmin, "12.0 说明记：lmc／ixgb／nxge／vxge 四驱动移除。"),
        block("CL-RM-%d" % (cmin + 1), "12.0 说明记：token-ring 与 Arcnet 协议支持移除。")]
blk2 = [block("CL-RM-%d" % (cmin + 2), "12.0 说明记：asf(8) 移除，kgdb(1) 已接管。"),
        block("CL-RM-%d" % (cmin + 3), "12.0 说明记：jedec_ts(4) 移除，jedec_dimm(4) 替代。")]

write2(BASE + r"\12.8.1-旧设计包袱的主动卸载.md", "12.8.1", "旧设计包袱的主动卸载",
       "旧设计以主动卸载方式退出，卸载先于新设计落地。",
       "2026-12-10 g6-b064 以 12.0 注记（ref 11499，L3）填充；证据只证主动清理，先后顺序须另证",
       P1, q1, q2, blk1)
write2(BASE + r"\12.8.3-卸载后的替代方案.md", "12.8.3", "卸载后的替代方案",
       "卸载须给出替代路径，路径缺失者延后一轮。",
       "2026-12-10 g6-b064 以 12.0 注记（ref 11499，L3）填充；吸收式／替换式两形态，“延后一轮”无文本依据",
       P2, q3, q4, blk2)

c.close()
r.close()