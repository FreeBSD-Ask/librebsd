# -*- coding: utf-8 -*-
"""008-10 g10-b192：V14 两题 DOC_MINE D2 落块（ref10912#url）＋台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
DATE = "2026-12-13"
BATCH = "t307-g10-b192"
BATCH_LABEL = "2026-12-13 008-10 补全批 B-48"
BIB = ("THE BANCROFT LIBRARY. Berkeley Software Distribution records, bulk 1974-2005（CU-551 档案导引）"
       "[EB/OL]. Online Archive of California, University of California[2026-11-17].")

TASKS = {
    "V14.6.5.4": dict(
        ref="10912", cid="CL-RM-497029", lv="L4", head="官方文档",
        disc="以上为直接来源记载，可作定论依据但仍应核对版本与上下文",
        fname="6.5.4-快慢差异的规模相关.md",
        summary=("档案年表记 AT&T 商业化 UNIX 后，UC Berkeley 成为非商业 UNIX 研究中心。")),
    "V14.2.2.6": dict(
        ref="10912", cid="CL-RM-497314", lv="L4", head="官方文档",
        disc="以上为直接来源记载，可作定论依据但仍应核对版本与上下文",
        fname="2.2.6-出版档案的佐证面.md", allow_filled=True,
        summary=("CU-551 内藏载完整发行版的光盘套装，光盘时代的发行件形态可核。")),
}

for sid, t in TASKS.items():
    hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + "\\**\\" + t["fname"], recursive=True)
    assert len(hits) == 1, (sid, hits)
    p = hits[0]
    block = (f"<!-- DOC_MINE: ref{t['ref']}#url -->\n"
             f"**{t['head']}**（证据等级：{t['lv']}，来源：`historical_claims.duckdb.claim.{t['cid']}`；{BATCH_LABEL}）\n"
             f"\n"
             f"{t['summary']}引文出处：{BIB}；访问日 {DATE}。引文按 {t['lv']} 纪律：{t['disc']}，"
             f"具体结论仍须回核原文与同期一手材料，不应单独引为定论。\n")
    with open(p, encoding="utf-8", newline="") as f:
        src = f.read()
    if t.get("allow_filled"):
        assert "status: filled" in src, (sid, "not filled")
    else:
        assert "status: skeleton" in src, (sid, "not skeleton")
        src = src.replace("status: skeleton", "status: filled", 1)
    assert "DOC_MINE" not in src, (sid, "already has DOC_MINE")
    src = src.rstrip("\n") + "\n\n" + block + "\n"
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(src)

with open(EXC, encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
hdr = lines[0].split("\t")
ix = {n: i for i, n in enumerate(hdr)}
hit = {k: 0 for k in TASKS}
for k, ln in enumerate(lines):
    if not ln:
        continue
    c = ln.split("\t")
    sid = c[ix["subsection_id"]]
    if sid in TASKS:
        if c[ix["status"]] == "open":
            c[ix["status"]] = "supplemented"
            c[ix["resolution_kind"]] = "doc_mine"
            c[ix["resolution_ref"]] = f"ref:{TASKS[sid]['ref']}"
            c[ix["resolution_claim_id"]] = TASKS[sid]["cid"]
            c[ix["registered_date"]] = DATE
            lines[k] = "\t".join(c)
            hit[sid] += 1
        elif c[ix["status"]] == "supplemented":
            hit[sid] += 1
assert all(v == 1 for v in hit.values()), hit
with open(EXC, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))

with open(SUP, encoding="utf-8", newline="") as f:
    sup = f.read()
if not sup.endswith("\n"):
    sup += "\n"
for sid, t in TASKS.items():
    sup += (f"{sid}\tcorpus_gap\t{t['ref']}\t{t['cid']}\tofficial_doc\tprimary\tD2\t{BATCH}\tsupplemented\t"
            f"ref{t['ref']}#url CU-551 档案导引（无全文块）\n")
with open(SUP, "w", encoding="utf-8", newline="\n") as f:
    f.write(sup)
print("done", hit)
