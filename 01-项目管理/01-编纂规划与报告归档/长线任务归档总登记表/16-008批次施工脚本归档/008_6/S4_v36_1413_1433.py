# -*- coding: utf-8 -*-
"""008-6 g6-b055 S4：fill_link + 例外台账 + 补证台账（V36 14.1.3／14.3.3）。"""
import re
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
BASE = ("05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）"
        "/第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）")
BATCH = "008-6-g6-b055-v36c14-20261209"
STAMP = "2026-12-09T21:10:00"

JOBS = [
    (BASE + "/14.1-从多架构扩张转向有限而稳定的平台集合/14.1.3-扩张终止的制度标记.md",
     "SS-0006678", "V36.14.1.3", "ref:11502"),
    (BASE + "/14.3-历史平台退出不再影响主体系统连续性/14.3.3-退出的公告与缓冲.md",
     "SS-0006684", "V36.14.3.3", "ref:11502"),
]

a = duckdb.connect(HA)
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"

for md, uid, key, ref in JOBS:
    text = open(md, encoding="utf-8").read()
    cids = re.findall(r"historical_claims\.duckdb\.claim\.(CL-RM-\d+)", text)
    assert len(cids) == 2, (md, cids)
    n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
    assert n in (0, 2), (uid, n)
    if n == 0:
        for i, cid in enumerate(cids, 1):
            a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                         values (?,?,?,?,?,?,?)""",
                      [cid, uid, i, True, "fill_link_v0_20261207", BATCH, STAMP])
    print(md.split("/")[-1], a.execute("select claim_id,block_no from fill_link where batch=? and target_uid=? order by block_no",
                                       [BATCH, uid]).fetchall())

    done = False
    for i, ln in enumerate(lines):
        cols = ln.split("\t")
        if cols[0] == key:
            assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
            cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", ref, cids[0]
            lines[i] = "\t".join(cols)
            done = True
            break
    assert done, key + " row missing"

    assert key + "\t" not in sup
    label = key.split(".")[-1]
    topic = md.split("-", 1)[-1].replace(".md", "").split("/")[-1]
    for j, cid in enumerate(cids):
        sup += "\t".join([key, "corpus_gap", "11502", cid, "academic_work", "primary", "D1/L3",
                          "supp-V36-b055", "supplemented",
                          "%s%s：%s" % (label, "AB"[j], topic)]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 4、exceptions 2、supplement 4")