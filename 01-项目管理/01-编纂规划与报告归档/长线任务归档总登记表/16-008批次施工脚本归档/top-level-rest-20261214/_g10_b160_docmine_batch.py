# -*- coding: utf-8 -*-
"""008-10 g10-b160：V14 两题 DOC_MINE D1 落块（ref1575#20，Net/1 发行与许可）＋台账回填。"""
import glob
import duckdb

ROOT = r"D:\librebsd"
CLAIM_DB = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
REF = "1575"
BLK = "20"
BATCH = "t307-g10-b160"
BATCH_LABEL = "2026-12-12 008-10 补全批 B-16"
DATE = "2026-12-12"
BIB = ("McKusick M K. Twenty Years of Berkeley Unix: From AT&T-Owned to Freely Redistributable"
       "[M/OL]. Open Sources: Voices from the Open Source Revolution. Sebastopol: O'Reilly & Associates, 1999"
       "[2026-11-17]. http://www.oreilly.com/catalog/opensources/book/kirkmck.html.")

TASKS = {
    "V14.3.5.3": dict(
        fname="3.5.3-磁带与网络的并行发行.md", cid="CL-RM-497316",
        summary=("McKusick 记 Net/1：Berkeley 对磁带收 1000 美元，但任何人可从已获者处自由取得；"
                 "发行后不久若干大站点放上匿名 FTP，数百组织仍购买拷贝以资助后续开发。")),
    "V14.3.5.4": dict(
        fname="3.5.4-许可文本的多版本.md", cid="CL-RM-497317",
        summary=("同一记述列 Net/1 许可：被许可方可修改或原样、以源码或二进制发布，无需向 Berkeley 报账或付版税；"
                 "仅须保留源文件版权声明，并在产品文档注明含加州大学及其贡献者代码。")),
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
    hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + "\\**\\" + t["fname"], recursive=True)
    assert len(hits) == 1, (sid, hits)
    p = hits[0]
    block = (f"<!-- DOC_MINE: ref{REF}#{BLK} -->\n"
             f"**{HEAD}**（证据等级：{t['lv']}，来源：`historical_claims.duckdb.claim.{t['cid']}`；{BATCH_LABEL}）\n"
             f"\n"
             f"{t['summary']}引文出处：{BIB}；引文按 {t['lv']} 纪律：{DISC}，具体结论仍须回核原文与同期一手材料，不应单独引为定论。\n")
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
        c[ix["resolution_ref"]] = f"ref:{REF}"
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
    sup += (f"{sid}\tcorpus_gap\t{REF}\t{t['cid']}\tacademic_work\tsecondary_authoritative\tD1\t{BATCH}\tsupplemented\t"
            f"ref{REF}#{BLK} McKusick《Twenty Years of Berkeley Unix》\n")
with open(SUP, "w", encoding="utf-8", newline="\n") as f:
    f.write(sup)
print("done", hit)
