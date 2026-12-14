# -*- coding: utf-8 -*-
"""008-10 g10-b212：V14 两题落块（3.7.4 ROW_MINE 128979；2.8.3 DOC_MINE ref1575#5）＋台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
DATE = "2026-12-13"
BATCH = "2026-12-12 008-10 补全批 B-58"
BIB = ("McKusick M K. Twenty Years of Berkeley Unix: From AT&T-Owned to Freely Redistributable"
       "[M/OL]. Open Sources: Voices from the Open Source Revolution. Sebastopol: O'Reilly & Associates, 1999"
       "[2026-11-17]. http://www.oreilly.com/catalog/opensources/book/kirkmck.html.")

TASKS = {
    "V14.3.6.3": dict(
        kind="doc", fname="3.6.3-用户团体的扩散角.md",
        ref="1575", blk="5", cid="CL-RM-498706", lv="L4", head="学术记载",
        disc="以上为当事人一手记载，属过程性证据",
        summary=("McKusick 记 2BSD 一年内近 75 盘磁带发出，发行由 Joy 单人组装并吸收用户反馈，"
                 "用户团体随之扩散。")),
    "V14.2.4.5": dict(
        kind="doc", fname="2.4.5-年表价目帖的互证.md",
        ref="1575", blk="10", cid="CL-RM-497596", lv="L4", head="学术记载",
        disc="以上为当事人一手记载，属过程性证据",
        summary=("McKusick 记 4BSD 九个月内发出近 150 套，许可按机构而非按机计，"
                 "全源分发约覆盖 500 台机器。")),
}


def block(t):
    if t["kind"] == "row":
        return ("<!-- ROW_MINE: {anchor} -->\n"
                "**{head}**（证据等级：{lv}，来源：`historical_claims.duckdb.claim.{cid}`；{batch}）\n"
                "\n"
                "{summary}引用时按 {lv} 纪律：{disc}，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。\n"
                ).format(batch=BATCH, **t)
    return ("<!-- DOC_MINE: ref{ref}#{blk} -->\n"
            "**{head}**（证据等级：{lv}，来源：`historical_claims.duckdb.claim.{cid}`；{batch}）\n"
            "\n"
            "{summary}引文出处：{bib}；引文按 {lv} 纪律：{disc}，具体结论仍须回核原文与同期一手材料，不应单独引为定论。\n"
            ).format(batch=BATCH, bib=BIB, **t)


paths = {}
for sid, t in TASKS.items():
    hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + "\\**\\" + t["fname"], recursive=True)
    assert len(hits) == 1, (sid, hits)
    paths[sid] = hits[0]

for sid, t in TASKS.items():
    p = paths[sid]
    with open(p, encoding="utf-8", newline="") as f:
        src = f.read()
    assert "status: skeleton" in src, (sid, "not skeleton")
    assert "ROW_MINE" not in src and "DOC_MINE" not in src, (sid, "already has block")
    src = src.replace("status: skeleton", "status: filled", 1)
    src = src.rstrip("\n") + "\n\n" + block(t) + "\n"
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
        t = TASKS[sid]
        c[ix["status"]] = "supplemented"
        c[ix["resolution_kind"]] = "row_mine" if t["kind"] == "row" else "doc_mine"
        c[ix["resolution_ref"]] = ("ROW_MINE:" + t["anchor"]) if t["kind"] == "row" else f"ref:{t['ref']}"
        c[ix["resolution_claim_id"]] = t["cid"]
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
    if t["kind"] == "doc":
        sup += (f"{sid}\tcorpus_gap\t{t['ref']}\t{t['cid']}\tacademic_work\tsecondary_authoritative\tD1\t"
                f"t307-g10-b212\tsupplemented\tref{t['ref']}#{t['blk']} McKusick《Twenty Years of Berkeley Unix》\n")
with open(SUP, "w", encoding="utf-8", newline="\n") as f:
    f.write(sup)
print("done", hit)
