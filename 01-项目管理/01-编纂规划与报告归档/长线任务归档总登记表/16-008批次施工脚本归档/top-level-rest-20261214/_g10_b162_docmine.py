# -*- coding: utf-8 -*-
"""008-10 g10-b162：V14.6.4.6 DOC_MINE D1 落块（ref1575#25，CL-RM-498815）＋台账回填。"""
import glob
import duckdb

ROOT = r"D:\librebsd"
CLAIM_DB = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
SID = "V14.6.4.6"
REF, BLK, CID = "1575", "25", "CL-RM-498815"
BATCH = "t307-g10-b162"
BATCH_LABEL = "2026-12-12 008-10 补全批 B-18"
DATE = "2026-12-12"
BIB = ("McKusick M K. Twenty Years of Berkeley Unix: From AT&T-Owned to Freely Redistributable"
       "[M/OL]. Open Sources: Voices from the Open Source Revolution. Sebastopol: O'Reilly & Associates, 1999"
       "[2026-11-17]. http://www.oreilly.com/catalog/opensources/book/kirkmck.html.")

con = duckdb.connect(CLAIM_DB, read_only=True)
lv = con.execute("SELECT evidence_level FROM claim WHERE claim_id=?", [CID]).fetchone()[0]
con.close()
assert lv == "L4", lv

HEAD = "学术记载"
DISC = "以上为当事人一手记载，属过程性证据"
SUMMARY = ("McKusick 记 NetBSD 组之后数月 FreeBSD 组成立，章程只支持 PC 架构，"
           "并仿 Linux 追求更大、技术门槛更低的用户群。")

hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + r"\**\6.4.6-*.md", recursive=True)
assert len(hits) == 1, hits
TREE = hits[0]

block = (f"<!-- DOC_MINE: ref{REF}#{BLK} -->\n"
         f"**{HEAD}**（证据等级：{lv}，来源：`historical_claims.duckdb.claim.{CID}`；{BATCH_LABEL}）\n"
         f"\n"
         f"{SUMMARY}引文出处：{BIB}；引文按 {lv} 纪律：{DISC}，具体结论仍须回核原文与同期一手材料，不应单独引为定论。\n")

with open(TREE, encoding="utf-8", newline="") as f:
    src = f.read()
assert "status: skeleton" in src
assert "DOC_MINE" not in src
src = src.replace("status: skeleton", "status: filled", 1)
src = src.rstrip("\n") + "\n\n" + block + "\n"
with open(TREE, "w", encoding="utf-8", newline="\n") as f:
    f.write(src)

with open(EXC, encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
hdr = lines[0].split("\t")
ix = {n: i for i, n in enumerate(hdr)}
hits_n = 0
for k, ln in enumerate(lines):
    if not ln:
        continue
    c = ln.split("\t")
    if c[ix["subsection_id"]] == SID:
        assert c[ix["status"]] == "open", c[ix["status"]]
        c[ix["status"]] = "supplemented"
        c[ix["resolution_kind"]] = "doc_mine"
        c[ix["resolution_ref"]] = f"ref:{REF}"
        c[ix["resolution_claim_id"]] = CID
        c[ix["registered_date"]] = DATE
        lines[k] = "\t".join(c)
        hits_n += 1
assert hits_n == 1, hits_n
with open(EXC, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))

with open(SUP, encoding="utf-8", newline="") as f:
    sup = f.read()
if not sup.endswith("\n"):
    sup += "\n"
sup += (f"{SID}\tcorpus_gap\t{REF}\t{CID}\tacademic_work\tsecondary_authoritative\tD1\t{BATCH}\tsupplemented\t"
        f"ref{REF}#{BLK} McKusick《Twenty Years of Berkeley Unix》\n")
with open(SUP, "w", encoding="utf-8", newline="\n") as f:
    f.write(sup)
print("ok", TREE)
