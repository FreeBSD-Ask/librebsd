# -*- coding: utf-8 -*-
"""008-10 g10-b169：V14 两题 DOC_MINE D1 落块（ref1575#5 2.11BSD、#16 厂商选择）＋台账回填。"""
import glob
import duckdb

ROOT = r"D:\librebsd"
CLAIM_DB = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
BATCH = "t307-g10-b169"
BATCH_LABEL = "2026-12-12 008-10 补全批 B-25"
DATE = "2026-12-12"
BIB = ("McKusick M K. Twenty Years of Berkeley Unix: From AT&T-Owned to Freely Redistributable"
       "[M/OL]. Open Sources: Voices from the Open Source Revolution. Sebastopol: O'Reilly & Associates, 1999"
       "[2026-11-17]. http://www.oreilly.com/catalog/opensources/book/kirkmck.html.")

TASKS = {
    "V14.1.10.5": dict(
        fname="1.10.5-去向判定止于卷末.md", ref="1575", blk="5", cid="CL-RM-498579",
        summary=("McKusick 记 2.11BSD 末版为完整系统，在世界各处数百台 PDP-11 上仍在运行。"),
        tree_done=True),
    "V14.2.10.3": dict(
        fname="2.10.3-工作站兴起的权重变.md", ref="1575", blk="16", cid="CL-RM-498967",
        summary=("McKusick 记多数 UNIX 厂商发行 4.2BSD 系统而非 AT&T 商业 System V，"
                 "因 System V 既无网络也无伯克利快速文件系统；BSD 的商业主导只维持数年。")),
}

con = duckdb.connect(CLAIM_DB, read_only=True)
for sid, t in TASKS.items():
    lv = con.execute("SELECT evidence_level FROM claim WHERE claim_id=?", [t["cid"]]).fetchone()[0]
    assert lv == "L4", (sid, lv)
    t["lv"] = lv
con.close()

HEAD = "学术记载"
DISC = "以上为当事人一手记载，属过程性证据"

for sid, t in TASKS.items():
    if t.get("tree_done"):
        continue
    hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + "\\**\\" + t["fname"], recursive=True)
    assert len(hits) == 1, (sid, hits)
    p = hits[0]
    block = (f"<!-- DOC_MINE: ref{t['ref']}#{t['blk']} -->\n"
             f"**{HEAD}**（证据等级：{t['lv']}，来源：`historical_claims.duckdb.claim.{t['cid']}`；{BATCH_LABEL}）\n"
             f"\n"
             f"{t['summary']}引文出处：{BIB}；引文按 {t['lv']} 纪律：{DISC}，具体结论仍须回核原文与同期一手材料，不应单独引为定论。\n")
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
    sup += (f"{sid}\tcorpus_gap\t{t['ref']}\t{t['cid']}\tacademic_work\tsecondary_authoritative\tD1\t{BATCH}\tsupplemented\t"
            f"ref{t['ref']}#{t['blk']} McKusick《Twenty Years of Berkeley Unix》\n")
with open(SUP, "w", encoding="utf-8", newline="\n") as f:
    f.write(sup)
print("done", hit)
