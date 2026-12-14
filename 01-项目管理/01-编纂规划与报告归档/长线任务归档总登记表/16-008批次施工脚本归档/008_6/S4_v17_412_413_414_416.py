# -*- coding: utf-8 -*-
"""008-6 g6-b093 S4：fill_link + 例外台账 + 补证台账（V17 4.1.2／4.1.3／4.1.4／4.1.6）。"""
import re
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V17.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V17.tsv"
B = "05-卷册大纲/第17卷-Minix 的世界：一间教室、一位作者与一所大学（1987–1991）/第4章-芬兰大学制度与 Linus Torvalds/4.1-芬兰大学制度与赫尔辛基学制"
BATCH = "008-6-g6-b093-v17c4-20261212"
STAMP = "2026-12-12T13:40:00"

JOBS = [
    (B + "/4.1.2-赫尔辛基大学的计算机教育.md", "SS-0003369", "V17.4.1.2", ["ref:11570", "ref:11570"]),
    (B + "/4.1.3-从主机教学到新机引进.md", "SS-0003370", "V17.4.1.3", ["ref:11577", "ref:11577"]),
    (B + "/4.1.4-学生资助与购机可能.md", "SS-0003371", "V17.4.1.4", ["ref:11571", "ref:11572"]),
    (B + "/4.1.6-学制叙述的校方出处.md", "SS-0003373", "V17.4.1.6", ["ref:11577", "ref:11572"]),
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
    topic = md[len("05-卷册大纲/"):].replace(".md", "")
    for j, cid in enumerate(cids):
        sup += "\t".join([key, "corpus_gap", refs[j].split(":")[1], cid, "academic_work", "primary", "D2/L3",
                          "supp-V17-b093", "supplemented", "%s%s：%s" % (label, "AB"[j], topic)]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 8、exceptions 4、supplement 8")
