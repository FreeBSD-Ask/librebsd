# -*- coding: utf-8 -*-
"""008-10 g10-b191：V14 两题 DOC_MINE D2 落块（ref10912#url，CU-551 档案导引）＋台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
DATE = "2026-12-13"
BATCH = "t307-g10-b191"
BATCH_LABEL = "2026-12-13 008-10 补全批 B-47"
BIB = ("THE BANCROFT LIBRARY. Berkeley Software Distribution records, bulk 1974-2005（CU-551 档案导引）"
       "[EB/OL]. Online Archive of California, University of California[2026-11-17].")

TASKS = {
    "V14.2.4.6": dict(
        ref="10912", cid="CL-RM-497022", lv="L4", head="官方文档",
        disc="以上为直接来源记载，可作定论依据但仍应核对版本与上下文",
        fname="2.4.6-时点多源的对勘法.md",
        summary=("档案年表把 CSRG 发行时点与合同节奏对表："
                 "4.1BSD（1981-06）、4.2BSD（1983-08）、4.3BSD（1986-06）逐版发行。")),
    "V14.2.1.5": dict(
        ref="10912", cid="CL-RM-497335", lv="L4", head="官方文档",
        disc="以上为直接来源记载，可作定论依据但仍应核对版本与上下文",
        fname="2.1.5-档案层级与叙述精度.md",
        summary=("档案导引说明整理边界：CU-551 由 Josh Schneider 于 2006 年整理，"
                 "补记须与整理边界对读。")),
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
    assert "status: skeleton" in src, (sid, "not skeleton")
    assert "DOC_MINE" not in src, (sid, "already has block")
    src = src.replace("status: skeleton", "status: filled", 1)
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
        assert c[ix["status"]] == "open", (sid, c[ix["status"]])
        c[ix["status"]] = "supplemented"
        c[ix["resolution_kind"]] = "doc_mine"
        c[ix["resolution_ref"]] = f"ref:{TASKS[sid]['ref']}"
        c[ix["resolution_claim_id"]] = TASKS[sid]["cid"]
        c[ix["registered_date"]] = DATE
        lines[k] = "\t".join(c)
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
