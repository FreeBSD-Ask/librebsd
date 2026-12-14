# -*- coding: utf-8 -*-
"""008-10 g10-b158：V14.1.2.6 DOC_MINE D1 落块（ref10715#0，CL-RM-495594）＋台账回填。"""
import glob
import duckdb

ROOT = r"D:\librebsd"
CLAIM_DB = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
SID = "V14.1.2.6"
REF = "10715"
BLK = "0"
CID = "CL-RM-495594"
BATCH = "t307-g10-b158"
BATCH_LABEL = "2026-12-12 008-10 补全批 B-14"
DATE = "2026-12-12"

con = duckdb.connect(CLAIM_DB, read_only=True)
lv = con.execute("SELECT evidence_level FROM claim WHERE claim_id=?", [CID]).fetchone()[0]
con.close()
assert lv == "L3", lv

HEAD = "网页存档"
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词"
BIB = "TUHS Unix Archive. BSD distributions (UCB) directory index[EB/OL]. [2026-11-16]. https://www.tuhs.org/Archive/Distributions/UCB/."
SUMMARY = ("Unix 遗产学会的 UCB 发行目录逐版列示 1BSD、2BSD、3BSD、4BSD 以及 Net1、Net2 等目录，"
           "并给出各目录的更新时间，早期发行链条在档连续可查。")

hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + r"\**\1.2.6-*.md", recursive=True)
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

row = (f"{SID}\tcorpus_gap\t{REF}\t{CID}\tweb_archive\tprimary\tD1\t{BATCH}\tsupplemented\t"
       f"ref{REF}#{BLK} TUHS UCB 目录索引页")
with open(SUP, encoding="utf-8", newline="") as f:
    sup = f.read()
if not sup.endswith("\n"):
    sup += "\n"
sup += row + "\n"
with open(SUP, "w", encoding="utf-8", newline="\n") as f:
    f.write(sup)
print("ok", TREE)
