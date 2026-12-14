# -*- coding: utf-8 -*-
"""008-6 g6-b014 S4：fill_link + 例外台账 + 补证台账（V36 10.1.1／10.1.3）。"""
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
BATCH = "008-6-g6-b014-v36c10a-20261209"
STAMP = "2026-12-09T00:00:00"
PAIRS = [("SS-0006568", ["CL-RM-499602", "CL-RM-499603"]),
         ("SS-0006570", ["CL-RM-499604", "CL-RM-499605"])]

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
updates = {"V36.10.1.1": "CL-RM-499602", "V36.10.1.3": "CL-RM-499604"}
done = {}
for i, ln in enumerate(lines):
    if not ln.startswith("V36.10.1."):
        continue
    cols = ln.split("\t")
    if cols[0] in updates:
        assert len(cols) == 10 and cols[4] == "open", (cols[0], len(cols), cols[4])
        cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:4091", updates[cols[0]]
        lines[i] = "\t".join(cols)
        done[cols[0]] = True
assert set(done) == set(updates), done
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"
assert "V36.10.1.1\t" not in sup and "V36.10.1.3\t" not in sup
rows = [
    ["V36.10.1.1", "corpus_gap", "4091", "CL-RM-499602", "academic_work", "secondary", "D1/L3",
     "supp-V36-b014", "supplemented", "10.1.1A：clang 默认平台不再构建 GCC（10.0R relnotes）"],
    ["V36.10.1.1", "corpus_gap", "4091", "CL-RM-499603", "academic_work", "secondary", "D1/L3",
     "supp-V36-b014", "supplemented", "10.1.1B：pc98 等平台仍构建 GCC（r255321）"],
    ["V36.10.1.3", "corpus_gap", "4091", "CL-RM-499604", "academic_work", "secondary", "D1/L3",
     "supp-V36-b014", "supplemented", "10.1.3A：GNU patch／sort 由 BSD 版替代（r255191／r241511）"],
    ["V36.10.1.3", "corpus_gap", "4091", "CL-RM-499605", "academic_work", "secondary", "D1/L3",
     "supp-V36-b014", "supplemented", "10.1.3B：ar／ranlib／bc／dc 的 BSD 版替换"],
]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 4、exceptions 2、supplement 4")