# -*- coding: utf-8 -*-
"""008-10 g10-b164：V14.2.1.1 DOC_MINE D1 落块（ref1575#7，CL-RM-498334）＋台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
SID = "V14.2.1.1"
REF, BLK, CID, LV = "1575", "7", "CL-RM-498334", "L4"
BATCH = "t307-g10-b164"
BATCH_LABEL = "2026-12-12 008-10 补全批 B-20"
DATE = "2026-12-12"
BIB = ("McKusick M K. Twenty Years of Berkeley Unix: From AT&T-Owned to Freely Redistributable"
       "[M/OL]. Open Sources: Voices from the Open Source Revolution. Sebastopol: O'Reilly & Associates, 1999"
       "[2026-11-17]. http://www.oreilly.com/catalog/opensources/book/kirkmck.html.")

HEAD = "学术记载"
DISC = "以上为当事人一手记载，属过程性证据"
SUMMARY = ("McKusick 记 VAX 将使 16 位 PDP-11 过时，并把 2BSD 软件移植到 VAX；"
           "1979 年底完整发行组成，含虚存内核、标准 32/V 工具与 2BSD 增补。")

hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + r"\**\2.1.1-*.md", recursive=True)
assert len(hits) == 1, hits
TREE = hits[0]

block = (f"<!-- DOC_MINE: ref{REF}#{BLK} -->\n"
         f"**{HEAD}**（证据等级：{LV}，来源：`historical_claims.duckdb.claim.{CID}`；{BATCH_LABEL}）\n"
         f"\n"
         f"{SUMMARY}引文出处：{BIB}；引文按 {LV} 纪律：{DISC}，具体结论仍须回核原文与同期一手材料，不应单独引为定论。\n")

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
