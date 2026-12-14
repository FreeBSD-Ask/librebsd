# -*- coding: utf-8 -*-
"""008-6 g6-b084 S4：fill_link + 例外台账 + 补证台账（V36 11.3.1／11.7.1）。"""
import re
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
B = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第11章-FreeBSD 11.x：FreeBSD 离开传统 PC 的中心位置（2016–2018）"
BATCH = "008-6-g6-b084-v36c11-20261211"
STAMP = "2026-12-11T16:00:00"

JOBS = [
    (B + "/11.3-UEFI 启动支持：自 10.1 引入至 11.x 成熟/11.3.1-UEFI 的引入步骤.md",
     "SS-0006601", "V36.11.3.1", ["ref:11498", "ref:11498"]),
    (B + "/11.7-11.x：FreeBSD 从 PC Unix 走向真正的通用多平台操作系统/11.7.1-多平台操作的成型.md",
     "SS-0006613", "V36.11.7.1", ["ref:11498", "ref:11498"]),
]

a = duckdb.connect(HA)
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"

for md, uid, key, refs in JOBS:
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
            cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", refs[0], cids[0]
            lines[i] = "\t".join(cols)
            done = True
            break
    assert done, key + " row missing"

    assert key + "\t" not in sup
    label = key.split(".")[-1]
    topic = md.split("-", 1)[-1].replace(".md", "")
    for j, cid in enumerate(cids):
        sup += "\t".join([key, "corpus_gap", refs[j].split(":")[1], cid, "academic_work", "primary", "D1/L3",
                          "supp-V36-b084", "supplemented",
                          "%s%s：%s" % (label, "AB"[j], topic)]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 4、exceptions 2、supplement 4")