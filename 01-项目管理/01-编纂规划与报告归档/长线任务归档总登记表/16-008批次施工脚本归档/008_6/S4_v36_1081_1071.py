# -*- coding: utf-8 -*-
"""008-6 g6-b080 S4：fill_link + 例外台账 + 补证台账（V36 10.8.1／10.7.1）。"""
import re
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
B = ("05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）"
     "/第10章-FreeBSD 10.x：基本系统开始脱离传统 Unix 工具链（2014–2016）")
BATCH = "008-6-g6-b080-v36c10-20261211"
STAMP = "2026-12-11T09:00:00"

JOBS = [
    (B + "/10.8-GNU 组件替换与许可证构成的改变/10.8.1-许可构成的改写过程.md",
     "SS-0006589", "V36.10.8.1", ["ref:3910", "ref:3910"]),
    (B + "/10.7-10.x：传统 BSD 用户空间开始结束其长期过渡期/10.7.1-长期过渡的工具替换终点.md",
     "SS-0006586", "V36.10.7.1", ["ref:3910", "ref:3910"]),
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
                          "supp-V36-b080", "supplemented",
                          "%s%s：%s" % (label, "AB"[j], topic)]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 4、exceptions 2、supplement 4")