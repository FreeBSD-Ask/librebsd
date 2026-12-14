# -*- coding: utf-8 -*-
"""008-6 g6-b079 S4：fill_link + 例外台账 + 补证台账（V36 15.5.3／14.2.2）。"""
import re
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
B = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）"
B15 = B + "/第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）/15.5-后量子密码进入基本系统的正式能力范围"
B14 = B + "/第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）/14.2-操作系统开始以超大规模多核机器为能力上限"
BATCH = "008-6-g6-b079-v36c15c14-20261210"
STAMP = "2026-12-10T21:00:00"

JOBS = [
    (B15 + "/15.5.3-密码迁移的长期性.md", "SS-0006717", "V36.15.5.3", ["ref:3917", "ref:3917"]),
    (B14 + "/14.2.2-超大核数的调度假设.md", "SS-0006680", "V36.14.2.2", ["ref:11502", "ref:11502"]),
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
                          "supp-V36-b079", "supplemented",
                          "%s%s：%s" % (label, "AB"[j], topic)]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 4、exceptions 2、supplement 4")