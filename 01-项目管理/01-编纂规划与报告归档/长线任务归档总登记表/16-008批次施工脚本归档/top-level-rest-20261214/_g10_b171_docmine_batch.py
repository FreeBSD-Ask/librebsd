# -*- coding: utf-8 -*-
"""008-10 g10-b171：V14 两题 DOC_MINE D1 落块（ref1575#10 4BSD 时点、#20 Net/1 契机）＋台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
BATCH = "t307-g10-b171"
BATCH_LABEL = "2026-12-12 008-10 补全批 B-27"
DATE = "2026-12-12"
BIB = ("McKusick M K. Twenty Years of Berkeley Unix: From AT&T-Owned to Freely Redistributable"
       "[M/OL]. Open Sources: Voices from the Open Source Revolution. Sebastopol: O'Reilly & Associates, 1999"
       "[2026-11-17]. http://www.oreilly.com/catalog/opensources/book/kirkmck.html.")

TASKS = {
    "V14.2.4.1": dict(
        fname="2.4.1-发行时点的档案标注.md", ref="1575", blk="10", cid="CL-RM-498543",
        lv="L4", head="学术记载", disc="以上为当事人一手记载，属过程性证据",
        summary=("McKusick 记 1980 年 10 月 4BSD 发行，为含 Pascal 编译器、Franz Lisp 与增强邮件系统的打磨版，"
                 "发行时点在案。")),
    "V14.3.2.1": dict(
        fname="3.2.1-再发行契机的费用源.md", ref="1575", blk="20", cid="CL-RM-496250",
        lv="L2", head="学术记载", disc="以上为背景性材料或学术二手，应与一手交叉验证",
        summary=("McKusick 记厂商不满逐台二进制授权费，请求 Berkeley 拆出网络代码与工具并以无须 AT&T 源码许可的条款提供，"
                 "1989 年 6 月以 Net/1 发行；条款宽松、无审计提成。")),
}

for sid, t in TASKS.items():
    hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + "\\**\\" + t["fname"], recursive=True)
    assert len(hits) == 1, (sid, hits)
    p = hits[0]
    block = (f"<!-- DOC_MINE: ref{t['ref']}#{t['blk']} -->\n"
             f"**{t['head']}**（证据等级：{t['lv']}，来源：`historical_claims.duckdb.claim.{t['cid']}`；{BATCH_LABEL}）\n"
             f"\n"
             f"{t['summary']}引文出处：{BIB}；引文按 {t['lv']} 纪律：{t['disc']}，具体结论仍须回核原文与同期一手材料，不应单独引为定论。\n")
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
    sup += (f"{sid}\tcorpus_gap\t{t['ref']}\t{t['cid']}\tacademic_work\tsecondary_authoritative\tD1\t{BATCH}\tsupplemented\t"
            f"ref{t['ref']}#{t['blk']} McKusick《Twenty Years of Berkeley Unix》\n")
with open(SUP, "w", encoding="utf-8", newline="\n") as f:
    f.write(sup)
print("done", hit)
