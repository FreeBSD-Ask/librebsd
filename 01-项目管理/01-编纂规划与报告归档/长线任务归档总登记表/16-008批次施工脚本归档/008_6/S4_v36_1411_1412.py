# -*- coding: utf-8 -*-
"""008-6 g6-b054 S4：fill_link + 例外台账 + 补证台账（V36 14.1.1／14.1.2）。"""
import re
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
BASE = ("05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）"
        "/第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）"
        "/14.1-从多架构扩张转向有限而稳定的平台集合/")
BATCH = "008-6-g6-b054-v36c14-20261209"
STAMP = "2026-12-09T20:05:00"

JOBS = [
    ("14.1.1-平台集合的收敛上限.md", "SS-0006676", "V36.14.1.1", ["ref:11502", "ref:11502"]),
    ("14.1.2-收敛后的支持档位.md", "SS-0006677", "V36.14.1.2", ["ref:11502", "ref:11502"]),
]

a = duckdb.connect(HA)
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"

for md, uid, key, refs in JOBS:
    text = open(BASE + md, encoding="utf-8").read()
    cids = re.findall(r"historical_claims\.duckdb\.claim\.(CL-RM-\d+)", text)
    assert len(cids) == 2, (md, cids)
    assert a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0] in (0, 2), uid
    if a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0] == 0:
        for i, cid in enumerate(cids, 1):
            a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                         values (?,?,?,?,?,?,?)""",
                      [cid, uid, i, True, "fill_link_v0_20261207", BATCH, STAMP])
    else:
        print(md, "fill_link 已存在，跳过")
    print(md, a.execute("select claim_id,block_no from fill_link where batch=? and target_uid=? order by block_no",
                        [BATCH, uid]).fetchall())

    done = False
    for i, ln in enumerate(lines):
        cols = ln.split("\t")
        if cols[0] == key:
            assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
            cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", refs[0], cids[0]
            lines[i] = "\t".join(cols)
            done = True
            break
    assert done, key + " row missing"

    assert key + "\t" not in sup
    label = key.split(".")[-1]
    topic = md.split("-", 1)[1].replace(".md", "")
    blocks = ["A", "B"]
    for j, cid in enumerate(cids):
        sup += "\t".join([key, "corpus_gap", "11502", cid, "academic_work", "primary", "D1/L3",
                          "supp-V36-b054", "supplemented",
                          "%s%s：%s" % (label, blocks[j], topic)]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 4、exceptions 2、supplement 4")