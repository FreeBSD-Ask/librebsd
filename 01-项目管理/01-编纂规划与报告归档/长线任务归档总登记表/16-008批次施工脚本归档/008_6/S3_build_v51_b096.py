# -*- coding: utf-8 -*-
"""008-6 g6-b096 · V51 访谈料源开锁后 T318 填充（2.7.6／5.3.1／3.10.1）。

前置：b096 已为 ref11157（Slashdot 访谈引文卡）与 ref10251（OSNews 访谈全文）补
fulltext＋fulltext_blocks。块形按 V51 既有 b001／b002 口径：DOC_MINE refNNNN#url、
抬头“事后追述”（talk_interview 映射）、L4 纪律。
"""
import os
import re
import duckdb

ROOT = r"D:\librebsd"
HA = ROOT + r"\04-现代研究文献\historical_claims_audit.duckdb"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V51.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V51.tsv"
B = ROOT + r"\05-卷册大纲\第51卷-DragonFly BSD 文化、社会与哲学（2003–2026）"
BATCH = "008-6-g6-b096-v51doc-20261212"
STAMP = "2026-12-12T16:00:00"
DISC = "引文按 L4 纪律：以上为当事人一手记载，属过程性证据，具体结论仍须回核原文与同期一手材料，不得单独引为定论。"
CITE_SD = "SLASHDOT. IRC Forum with Matthew Dillon of DragonFly BSD[EB/OL]. (2003-10-03). https://bsd.slashdot.org/story/03/10/03/0158217/irc-forum-with-matthew-dillon-of-dragonfly-bsd [2026-12-12].；"
CITE_OSN = "LOLI E. Interview with Matthew Dillon of DragonFly BSD[EB/OL]. (2004-03-13). https://www.osnews.com/story/6338/interview-with-matthew-dillon-of-dragonfly-bsd/ [2026-12-12].；"


def dblock(ref, cid, summary, cite):
    return ("<!-- DOC_MINE: " + ref + "#url -->\n"
            "**事后追述**（证据等级：L4，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-12 V51 访谈补证批 b096）\n\n"
            + summary + "引文出处：" + cite + DISC + "\n")


JOBS = [
    # (path, sub, sec, title, thesis, note, blocks, uid, key, sup_rows)
    (B + r"\第2章-工程哲学的物质基础：内核重构与可扩展性实验\2.7-单一维护者领导下的工程哲学：权威、审查与决策风格\2.7.6-维护者经历的工程投影.md",
     "2.7.6", "2.7", "维护者经历的工程投影",
     "Dillon 的 FreeBSD 维护经历与 1990 年代互联网创业经验，构成其工程判断的背景。",
     "2026-12-12 g6-b096 以 2003 年 Slashdot IRC 访谈（ref11157，L4）填充；VM 与缓冲缓存修复的主推动者自述及摩擦叙述",
     [dblock("ref11157", "CL-RM-498101",
             "2003 年 10 月 Slashdot IRC 访谈中，Dillon 自述可被称为把虚拟机系统从 3.x 修到 4.x 以及缓冲缓存修复的主要推动者——FreeBSD 维护经历直接进入其工程判断的自我叙述。", CITE_SD),
      dblock("ref11157", "CL-RM-498092",
             "同访中 Dillon 自述这种重整造成了摩擦：无人愿意做必要的工作，而人人对做法都有意见——维护者经历的另一面是组织摩擦，工程判断由此带上协调成本的经验。", CITE_SD)],
     "SS-0011343", "V51.2.7.6", [("11157", "CL-RM-498101"), ("11157", "CL-RM-498092")]),
    (B + r"\第5章-争议、批评与自我反思：创新路线的长期影响\5.3-内部反思：维护资源与长期发展\5.3.1-贡献者规模的两种口径.md",
     "5.3.1", "5.3", "贡献者规模的两种口径",
     "访谈给出“一二十名常驻贡献者”，维基以“开发者基数较小”概括，官方手册只写“developed by many people”而不列人数。",
     "2026-12-12 g6-b096 以 2004 年 OSNews 访谈（ref10251，L4）填充；commit bit 与外围补丁集两口径、子系统分布自述",
     [dblock("ref10251", "CL-RM-497539",
             "2004 年 OSNews 访谈中，Dillon 称已发放 9 个 commit bit、另有十余人提交补丁集——提交者规模按“有提交权者”与“外围提交者”两种口径由当事人自述给出，合计约二十人。", CITE_OSN),
      dblock("ref10251", "CL-RM-497856",
             "同访中 Dillon 称开发者呈良好分布、各自聚焦不同子系统——“基数较小但分布良好”是当事人对贡献者结构的概括，与维基式外部概括互为对照。", CITE_OSN)],
     "SS-0011455", "V51.5.3.1", [("10251", "CL-RM-497539"), ("10251", "CL-RM-497856")]),
    (B + r"\第3章-共同体与治理文化：核心维护模式与小规模项目结构\3.10-小规模社区的维护压力与代际变化\3.10.1-提交者规模的量级.md",
     "3.10.1", "3.10", "提交者规模的量级",
     "dragonfly-src 按提交邮箱去重，2003—2026 年活跃提交者 10—46 人，峰值 2010 年 46 人（仓库实测）。",
     "2026-12-12 g6-b096 以 2004 年 OSNews 访谈（ref10251，L4）补一条当事人自述；量级主证为仓库实测",
     [dblock("ref10251", "CL-RM-494493",
             "2004 年 OSNews 访谈中，Dillon 称团队规模已接近其个人仍能维持的极限——提交者规模在当事人处表现为“可维持上限”这一问题意识，可与仓库实测的量级互证。", CITE_OSN)],
     "SS-0011397", "V51.3.10.1", [("10251", "CL-RM-494493")]),
]

a = duckdb.connect(HA)
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"

made = 0
for path, sub, sec, title, thesis, note, blocks, uid, key, sups in JOBS:
    assert os.path.exists(path), path
    fm = ("---\nstatus: filled\nvolume: 51\nchapter: " + sec.split(".")[0] + "\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = fm + "# " + sub + " " + title + "\n\n" + "\n".join(blocks) + "\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s))

    n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
    assert n == 0, (uid, n)
    cids = re.findall(r"historical_claims\.duckdb\.claim\.(CL-RM-\d+)", s)
    assert len(cids) == len(sups), (path, cids)
    for i, cid in enumerate(cids, 1):
        a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                     values (?,?,?,?,?,?,?)""",
                  [cid, uid, i, True, "fill_link_v0_20261207", BATCH, STAMP])
    made += len(cids)

    done = False
    for i, ln in enumerate(lines):
        cols = ln.split("\t")
        if cols[0] == key:
            assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
            cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:" + sups[0][0], cids[0]
            lines[i] = "\t".join(cols)
            done = True
            break
    assert done, key + " row missing"

    label = key.split(".")[-1]
    topic = path[len("05-卷册大纲/"):].replace(".md", "")
    for j, (ref, cid) in enumerate(sups):
        sup += "\t".join([key, "corpus_gap", ref, cid, "talk_interview", "secondary_authoritative", "D2",
                          "supp-V51-b096", "supplemented", "DOC_MINE ref%s#url %s：%s" % (ref, "AB"[j], topic)]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("b096 完成：3 节 filled、5 DOC_MINE 块、fill_link %d、exceptions 3、supplement 5" % made)