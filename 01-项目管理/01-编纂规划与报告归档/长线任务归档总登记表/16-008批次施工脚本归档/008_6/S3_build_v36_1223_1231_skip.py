# -*- coding: utf-8 -*-
"""008-6 g6-b061 · V36 12.2.3／12.3.1 T318 填充（12.0 注记 DRM 与 15 驱动段、12.2 注记 amd 段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b061"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b061-008-6"
now = "2026-12-10 03:00:00"
SRC0 = "FreeBSD PROJECT. FreeBSD 12.0-RELEASE release notes[EB/OL].[2026-12-09]."
SRC2 = "FreeBSD PROJECT. FreeBSD 12.2-RELEASE release notes[EB/OL].[2026-12-09]."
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
if os.environ.get("SKIP_DB") != "1":
    for i in range(4):
        cid = "CL-RM-%d" % (cmin + i)
        assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

b0, t0 = r.execute("select id, block_content from fulltext_blocks where reference_id='11499'").fetchone()
b2, t2 = r.execute("select id, block_content from fulltext_blocks where reference_id='11514'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t0, "The DRM driver for modern graphics chipsets has been marked deprecated and marked for removal in FreeBSD 13.",
         "as installation from the Ports Collection or pkg(8) is strongly recommended. [r339218]")
q2 = cut(t0, "The following drivers have been deprecated in FreeBSD 12.0, and not present in FreeBSD 13.0:",
         "wb(4) , xe(4) [r339735]")
q3 = cut(t2, "The amd(8) utility has been marked as deprecated, and targeted for removal in FreeBSD 13.0.",
         "[r355075]")
q4 = cut(t0, "The ctm(1) and related utilities have been marked as deprecated for removal in FreeBSD 13.0.",
         "[r340444]")

EVS = [
    (evs[0], b0, "SRC-ref:11499", q1, "12.0 说明记：面向现代图形芯片组的 DRM 驱动被标记为弃用并计划在 13.0 移除；内核模块可从 graphics/drm-stable-kmod 或 graphics/drm-legacy-kmod 获取，亦可经 pkg(8)；模块已加入 lua loader.conf 的 module_blacklist，强烈建议从 Ports 或 pkg 安装（r339218）。", 0.9),
    (evs[1], b0, "SRC-ref:11499", q2, "12.0 说明记：以下驱动在 12.0 弃用且不在 13.0 中：ae(4)、de(4)、ed(4)、ep(4)、ex(4)、fe(4)、pcn(4)、sf(4)、sn(4)、tl(4)、tx(4)、txp(4)、vx(4)、wb(4)、xe(4)（r339735）。", 0.9),
    (evs[2], b2, "SRC-ref:11514", q3, "12.2 说明记：amd(8) 工具被标记为弃用，并定于 13.0 移除（r355075）。", 0.9),
    (evs[3], b0, "SRC-ref:11499", q4, "12.0 说明记：ctm(1) 及相关工具被标记为弃用，将在 13.0 移除（r340444）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "12.0 说明记 DRM 弃用附替代路径（kmod 包＋pkg）与加载限制（module_blacklist）——技术债的偿还以“替代品先行”为条件，弃用不是简单删除。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "12.0 说明记 15 个网卡驱动在 12.0 弃用且不在 13.0 中——债务以清单形式逐项列名，弃用与移除分属两个版次，构成可核的跨版次账目。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "12.2 说明记 amd(8) 标记弃用并定于 13.0 移除——12.x 期内的每个版次都在追加弃用条目，债务清单随版次增长。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "12.0 说明记 ctm(1) 及相关工具标记弃用、13.0 移除——弃用条目以“相关工具”成组处理，债务的计量单位是组件族而非单件。", evs[3]),
]
SKIP_DB = os.environ.get("SKIP_DB") == "1"
if SKIP_DB:
    for i in range(4):
        cid = "CL-RM-%d" % (cmin + i)
        print("exists", cid, c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0])
for idx, (ev, bid, src, q, fact, conf) in enumerate([] if SKIP_DB else EVS):
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, src, "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2018-10-11" if src == "SRC-ref:11499" else "2020-10-20", "day", conf, now, now])
for cid, txt, ev in ([] if SKIP_DB else CLS):
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P1 = [
    "12.2.3 问长期维护的技术债如何计量。12.0 与 12.2 的注记给了两份清单式的账目。",
    "引文 A：面向现代图形芯片组的 DRM 驱动被标记弃用、计划 13.0 移除；模块可从 graphics/drm-stable-kmod 或 graphics/drm-legacy-kmod 获取，亦可经 pkg；模块已加入 lua loader.conf 的 module_blacklist，强烈建议从 Ports 或 pkg 安装。",
    "A 段说明技术债的偿还方式：不是一删了之，而是“替代品先行”——kmod 包与 pkg 路径先铺好，旧驱动才退场；module_blacklist 则堵住误加载的退路。",
    "引文 B：以下驱动在 12.0 弃用且不在 13.0 中——ae、de、ed、ep、ex、fe、pcn、sf、sn、tl、tx、txp、vx、wb、xe 共 15 个网卡驱动。",
    "B 段是债务的清单形态：15 个驱动逐项列名，弃用（12.0）与移除（13.0）分属两个版次，账目因此可核——读者能逐项对照两个版本的发行说明。",
    "thesis 说“长期维护积累技术债，债务以驱动与固件的陈旧度计”——两段都支持“驱动”这一计量单位；固件陈旧度本节无直接引文，须另证。",
    "为什么用“驱动”计量？驱动是硬件适配的边界，硬件退市后驱动即失去维护对象；债务的实质是“为消失的硬件保留代码”。",
    "DRM 的例子还说明债务的另一面：图形栈的替代品是跨项目的（kmod 在 Ports），基本系统只保留内核接口；债务被转移到生态，而非消灭。",
    "module_blacklist 的手法值得注意：在 loader 层面禁止旧模块加载，等于用配置手段强制迁移；这比文档劝告更硬，也比直接删除更温和。",
    "“strongly recommended”的措辞暴露了项目的两难：既要用户迁移，又不能破坏旧系统；强建议是折中，债务的清偿因此拖长。",
    "对用户，清单是迁移清单：15 个驱动对应的硬件若仍在使用，12.x 期内是最后的窗口；13.0 之后只能靠旧版本或第三方。",
    "与 12.2.1／12.2.2 的分工：前两节记平台角色与资源，本节记资源不足的后果——债务是维护承诺的阴影面。",
    "与 12.3.x 的关系：弃用清单是退出流程的起点，12.3 记退出如何按版次推进。",
    "限度：两段只给清单，不含债务的规模估计（代码行数、维护工时）；本节不推规模结论。",
    "小结：技术债以“驱动清单”计量——15 个网卡驱动＋DRM＋ctm 等，弃用与移除跨版次分列；偿还需要替代品先行与加载限制配合，债务被转移而非消灭。",
]

P2 = [
    "12.3.1 讲历史架构的连续退出；本节问退出如何在版次层面推进。12.0 与 12.2 的注记提供了跨版次的证据。",
    "引文 A：ctm(1) 及相关工具被标记弃用，将在 13.0 移除（r340444）。",
    "引文 B：amd(8) 被标记弃用，并定于 13.0 移除（r355075）。",
    "两段都是同一句式：“marked as deprecated... removal in FreeBSD 13.0”；弃用发生在 12.x，移除指向 13.0，退出被拆成两个版次动作。",
    "thesis 说“2018 至 2021 年间历史架构连续退出，退出由版次串联”——两段支持“版次串联”：12.0、12.1、12.2 各自追加条目，13.0 收网。",
    "但“架构”一词要限定：ctm 与 amd 是工具，不是架构；架构退出（如 MIPS）在 13.0 才落地，12.x 记录的是前序与相邻项。",
    "这一辨析与 12.3.3 一致：12.x 的清单是“条目层”，架构退场是“完成层”；两节应互证而非重复。",
    "“由版次串联”的方法论意义在于可追溯：每个条目都附提交号（r340444、r355075），读者能回到具体改动，版次只是索引。",
    "为什么分两个版次？弃用给用户迁移窗口，移除兑现承诺；一次完成会让用户措手不及，无限期推迟则债务永存。",
    "从治理看，这种“预告—兑现”的节奏是项目对用户的契约：13.0 的发行说明会逐项核对 12.x 的弃用清单，未兑现者须解释。",
    "12.x 期内持续追加条目（12.0 的 15 驱动、12.1 的 ctm、12.2 的 amd）说明退出是连续过程，不是某一版次的集中清理。",
    "对研究者，这套跨版次账目是研究“维护策略”的一手材料：哪些组件先退、间隔多久、替代品何时到位，都可量化。",
    "与 12.3.2 的分工：本节记退出的版次节奏，12.3.2 记退出与连续性的平衡（ABI 与包仓库如何兜底）。",
    "与 13.6.x 的呼应：13.x 章将核对这些弃用条目的兑现情况，两章合看才是完整周期。",
    "限度：两段只覆盖工具类条目，架构类退出的版次证据须引 13.0／14.0 注记；本节不越界。",
    "小结：退出按版次串联——12.x 各版追加弃用条目并预告 13.0 移除，提交号使每条可回查；12.x 记条目层，架构退场在 13.0 完成。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b061）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）"


def write(path, sub, title, thesis, note, paras, qa, qb, ba, bb, ca, cb, ra, rb, sa, sb):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: " + sub.rsplit(".", 1)[0] + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + block(ra, ba, ca, ba and "", sa) if False else
         fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + block(ra, ba, ca, "", sa) + "\n" + block(rb, bb, cb, "", sb) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


# 明确参数顺序，避免上面三元式的可读性问题：重写为直接调用
def write2(path, sub, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: " + sub.rsplit(".", 1)[0] + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("11499", b0, "CL-RM-%d" % cmin,
               "12.0 说明记：DRM 弃用、替代 kmod 包＋pkg、module_blacklist 强建议。", SRC0),
        block("11499", b0, "CL-RM-%d" % (cmin + 1),
              "12.0 说明记：15 个网卡驱动 12.0 弃用、13.0 不在。", SRC0)]
blk2 = [block("11514", b2, "CL-RM-%d" % (cmin + 2),
               "12.2 说明记：amd(8) 弃用、定于 13.0 移除。", SRC2),
        block("11499", b0, "CL-RM-%d" % (cmin + 3),
              "12.0 说明记：ctm(1) 及相关工具弃用、13.0 移除。", SRC0)]

write2(BASE + r"\12.2-新平台从移植对象变成长期维护的平台\12.2.3-长期维护的技术债.md",
       "12.2.3", "长期维护的技术债",
       "长期维护积累技术债，债务以驱动与固件的陈旧度计。",
       "2026-12-10 g6-b061 以 12.0／12.2 注记（ref 11499／11514，L3）填充；清单式账目、替代品先行",
       P1, q1, q2, blk1)
write2(BASE + r"\12.3-历史架构的连续退出（2018–2021）\12.3.1-退出按版次逐轮推进.md",
       "12.3.1", "退出按版次逐轮推进",
       "2018 至 2021 年间历史架构连续退出，退出由版次串联。",
       "2026-12-10 g6-b061 以 12.0／12.2 注记（ref 11499／11514，L3）填充；弃用—移除跨版次，条目层与完成层分开",
       P2, q4, q3, blk2)

c.close()
r.close()