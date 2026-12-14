# -*- coding: utf-8 -*-
"""008-10 g10-b149：V14.4.5.2 DOC_MINE D1 落块（ref2711#3，CL-3-059）＋台账回填。"""
import duckdb

ROOT = r"D:\librebsd"
CLAIM_DB = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
TREE = (ROOT + r"\05-卷册大纲\第14卷-CSRG 后期发行、可移植性与源码独立化（1983–1992）"
        r"\第4章-4.3BSD-Reno：走向 4.4BSD 的中间发行（1990）"
        r"\4.5-Berkeley 外部参与者与 Reno 的开发网络\4.5.2-某校移植的脉络面.md")
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
SID = "V14.4.5.2"
REF = "2711"
BLK = "3"
CID = "CL-3-059"
BATCH = "t307-g10-b149"
BATCH_LABEL = "2026-12-11 008-10 补全批 B-5"
DATE = "2026-12-11"

con = duckdb.connect(CLAIM_DB, read_only=True)
lv = con.execute("SELECT evidence_level FROM claim WHERE claim_id=?", [CID]).fetchone()[0]
con.close()
assert lv == "L4", lv

HEAD = "学术记载"          # raw_source.source_type = academic_work -> §4.1
DISC = "以上为当事人一手记载，属过程性证据"  # L4 -> §4.2
BIB = "Rick Macklem. NFS Implementation Notes[EB/OL]. 1988."
SUMMARY = ("4.4BSD 的 NFS 实现以与 NFS 第二版协议（RFC1094）的其他实现互操作为目标，"
           "同时允许使用一种替代协议，期望在特定环境下提供更好性能；本文非正式讨论这些协议特性及其用法，"
           "并附实现概览与问题处理提示。")
block = (f"<!-- DOC_MINE: ref{REF}#{BLK} -->\n"
         f"**{HEAD}**（证据等级：{lv}，来源：`historical_claims.duckdb.claim.{CID}`；{BATCH_LABEL}）\n"
         f"\n"
         f"{SUMMARY}引文出处：{BIB}；引文按 {lv} 纪律：{DISC}，具体结论仍须回核原文与同期一手材料，不应单独引为定论。\n")

# 1) 树件：status skeleton -> filled，追加块
with open(TREE, encoding="utf-8", newline="") as f:
    src = f.read()
assert "status: skeleton" in src, "status not skeleton"
assert "DOC_MINE" not in src, "already has block"
src = src.replace("status: skeleton", "status: filled", 1)
if not src.endswith("\n"):
    src += "\n"
src = src.rstrip("\n") + "\n\n" + block
with open(TREE, "w", encoding="utf-8", newline="\n") as f:
    f.write(src)

# 2) exceptions 回填
with open(EXC, encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
hdr = lines[0].split("\t")
ix = {n: i for i, n in enumerate(hdr)}
hits = 0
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
        hits += 1
assert hits == 1, hits
with open(EXC, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))

# 3) supplement 台账
SUP_HDR = "subsection_id\tkind\tref_id\tclaim_id\tsource_type\ttier\tblock_type\tbatch\tstatus\tnote"
row = (f"{SID}\tcorpus_gap\t{REF}\t{CID}\tacademic_work\tprimary\tD1\t{BATCH}\tsupplemented\t"
       f"ref{REF}#{BLK} NFS Implementation Notes（SMM 06.nfs）")
try:
    with open(SUP, encoding="utf-8", newline="") as f:
        sup = f.read()
except FileNotFoundError:
    sup = SUP_HDR + "\n"
if not sup.endswith("\n"):
    sup += "\n"
sup += row + "\n"
with open(SUP, "w", encoding="utf-8", newline="\n") as f:
    f.write(sup)
print("ok", lv, TREE)
