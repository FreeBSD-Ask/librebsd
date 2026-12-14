# -*- coding: utf-8 -*-
"""008-6 g6-b023 S4：fill_link + 例外台账 + 补证台账（V36 15.1.1／15.1.2）。"""
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
BATCH = "008-6-g6-b023-v36c15b-20261208"
STAMP = "2026-12-08T21:00:00"
PAIRS = [("SS-0006703", ["CL-RM-499651", "CL-RM-499652"]),
         ("SS-0006704", ["CL-RM-499653", "CL-RM-499654"])]

a = duckdb.connect(HA)
for uid, cids in PAIRS:
    assert a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0] == 0, uid
    for i, cid in enumerate(cids, 1):
        a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                     values (?,?,?,?,?,?,?)""",
                  [cid, uid, i, True, "fill_link_v0_20261207", BATCH, STAMP])
print(a.execute("select claim_id,target_uid,block_no from fill_link where batch=? order by target_uid,block_no", [BATCH]).fetchall())
a.close()

raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
updates = {"V36.15.1.1": "CL-RM-499651", "V36.15.1.2": "CL-RM-499653"}
done = {}
for i, ln in enumerate(lines):
    if not ln.startswith("V36.15."):
        continue
    cols = ln.split("\t")
    if cols[0] in updates:
        assert len(cols) == 10 and cols[4] == "open", (cols[0], len(cols), cols[4])
        cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:694", updates[cols[0]]
        lines[i] = "\t".join(cols)
        done[cols[0]] = True
assert set(done) == set(updates), done
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"
for sid in ("V36.15.1.1", "V36.15.1.2"):
    assert sid + "\t" not in sup
rows = [
    ["V36.15.1.1", "corpus_gap", "694", "CL-RM-499651", "academic_work", "secondary", "D1/L3",
     "supp-V36-b023", "supplemented", "15.1.1A：pkgbase 定义四要点（pkg／10.0／拆包／2015 启动）"],
    ["V36.15.1.1", "corpus_gap", "694", "CL-RM-499652", "academic_work", "secondary", "D1/L3",
     "supp-V36-b023", "supplemented", "15.1.1B：2019 年状态 Not yet but close、bsd.*.mk 缺陷"],
    ["V36.15.1.2", "corpus_gap", "694", "CL-RM-499653", "academic_work", "secondary", "D1/L3",
     "supp-V36-b023", "supplemented", "15.1.2A：元包／安装器组／更新自动装新包／多候选"],
    ["V36.15.1.2", "corpus_gap", "694", "CL-RM-499654", "academic_work", "secondary", "D1/L3",
     "supp-V36-b023", "supplemented", "15.1.2B：WITH／WITHOUT 与包元数据并存"],
]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 4、exceptions 2、supplement 4")
