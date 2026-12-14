# -*- coding: utf-8 -*-
"""008-6 g6-b012 S4：fill_link + 例外台账 + 补证台账（4.2.3／4.2.5）。"""
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V17.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V17.tsv"
BATCH = "008-6-g6-b012-v17c4c-20261208"
STAMP = "2026-12-08T00:00:00"
PAIRS = [("SS-0003376", ["CL-RM-499594", "CL-RM-499595"]),
         ("SS-0003378", ["CL-RM-499596", "CL-RM-499597"])]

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
updates = {"V17.4.2.3": "CL-RM-499594", "V17.4.2.5": "CL-RM-499596"}
done = {}
for i, ln in enumerate(lines):
    if not ln.startswith("V17.4.2."):
        continue
    cols = ln.split("\t")
    if cols[0] in updates:
        assert len(cols) == 10 and cols[4] == "open", (cols[0], len(cols), cols[4])
        cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:822", updates[cols[0]]
        lines[i] = "\t".join(cols)
        done[cols[0]] = True
assert set(done) == set(updates), done
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"
assert "V17.4.2.3\t" not in sup and "V17.4.2.5\t" not in sup
rows = [
    ["V17.4.2.3", "corpus_gap", "822", "CL-RM-499594", "academic_work", "primary", "D1/L4",
     "supp-V17-b012", "supplemented", "4.2.3A：1990 秋 Unix 到位与 VMS→Ultrix（ref 822#215）"],
    ["V17.4.2.3", "corpus_gap", "822", "CL-RM-499595", "academic_work", "primary", "D1/L4",
     "supp-V17-b012", "supplemented", "4.2.3B：十六用户许可与三十二人课堂（ref 822#218）"],
    ["V17.4.2.5", "corpus_gap", "822", "CL-RM-499596", "academic_work", "primary", "D1/L4",
     "supp-V17-b012", "supplemented", "4.2.5A：轮流居住与经济拮据（ref 822#108）"],
    ["V17.4.2.5", "corpus_gap", "822", "CL-RM-499597", "academic_work", "primary", "D1/L4",
     "supp-V17-b012", "supplemented", "4.2.5B：芬兰中学特色科目与拉丁语（ref 822#130）"],
]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 4、exceptions 2、supplement 4")