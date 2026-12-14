# -*- coding: utf-8 -*-
"""008-10 g10-b167：V14.2.10.1 DOC_MINE D2 落块（ref10784#url，CL-RM-495734）＋台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
SID = "V14.2.10.1"
REF, BLK, CID, LV = "10784", "url", "CL-RM-495734", "L4"
BATCH = "t307-g10-b167"
BATCH_LABEL = "2026-12-12 008-10 补全批 B-23"
DATE = "2026-12-12"
BIB = ("McKusick M K. Twenty Years of Berkeley Unix: From AT&T-Owned to Freely Redistributable"
       "[EB/OL]//DiBona C, Ockman S, Stone M. Open Sources. O'Reilly, 1999[2026-11-16].")
HEAD = "学术记载"
DISC = "以上为当事人一手记载，属过程性证据"
SUMMARY = ("McKusick 记 4.2BSD 发行后十八个月内签发逾一千份站点许可，出货量超过此前 Berkeley 全部发行之和；"
           "站点许可的广度与发行收入并见。")

hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + r"\**\2.10.1-*.md", recursive=True)
assert len(hits) == 1, hits
TREE = hits[0]
block = (f"<!-- DOC_MINE: ref{REF}#{BLK} -->\n"
         f"**{HEAD}**（证据等级：{LV}，来源：`historical_claims.duckdb.claim.{CID}`；{BATCH_LABEL}）\n"
         f"\n"
         f"{SUMMARY}引文出处：{BIB}；访问日 {DATE}。引文按 {LV} 纪律：{DISC}，"
         f"具体结论仍须回核原文与同期一手材料，不应单独引为定论。\n")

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
sup += (f"{SID}\tcorpus_gap\t{REF}\t{CID}\tacademic_work\tprimary\tD2\t{BATCH}\tsupplemented\t"
        f"ref{REF}#url McKusick 镜像文本（无全文块，D2）\n")
with open(SUP, "w", encoding="utf-8", newline="\n") as f:
    f.write(sup)
print("ok", TREE)
