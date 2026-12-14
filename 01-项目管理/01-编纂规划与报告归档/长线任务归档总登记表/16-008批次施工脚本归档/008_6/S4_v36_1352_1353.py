# -*- coding: utf-8 -*-
"""008-6 g6-b021 S4：fill_link + 例外台账 + 补证台账（V36 13.5.2／13.5.3）。"""
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
BATCH = "008-6-g6-b021-v36c13c-20261208"
STAMP = "2026-12-08T18:00:00"
PAIRS = [("SS-0006662", ["CL-RM-499647", "CL-RM-499648"]),
         ("SS-0006663", ["CL-RM-499649", "CL-RM-499650"])]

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
updates = {"V36.13.5.2": "CL-RM-499647", "V36.13.5.3": "CL-RM-499649"}
done = {}
for i, ln in enumerate(lines):
    if not ln.startswith("V36.13."):
        continue
    cols = ln.split("\t")
    if cols[0] in updates:
        assert len(cols) == 10 and cols[4] == "open", (cols[0], len(cols), cols[4])
        cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:3912", updates[cols[0]]
        lines[i] = "\t".join(cols)
        done[cols[0]] = True
assert set(done) == set(updates), done
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"
for sid in ("V36.13.5.2", "V36.13.5.3"):
    assert sid + "\t" not in sup
rows = [
    ["V36.13.5.2", "corpus_gap", "3912", "CL-RM-499647", "academic_work", "secondary", "D1/L3",
     "supp-V36-b021", "supplemented", "13.5.2A：全 powerpc 转 LLVM、32 位改 Secure-PLT"],
    ["V36.13.5.2", "corpus_gap", "3912", "CL-RM-499648", "academic_work", "secondary", "D1/L3",
     "supp-V36-b021", "supplemented", "13.5.2B：powerpc64le 端口引入（b75abea4d087）"],
    ["V36.13.5.3", "corpus_gap", "3912", "CL-RM-499649", "academic_work", "secondary", "D1/L3",
     "supp-V36-b021", "supplemented", "13.5.3A：i686 收益与 i486 编译器缺陷"],
    ["V36.13.5.3", "corpus_gap", "3912", "CL-RM-499650", "academic_work", "secondary", "D1/L3",
     "supp-V36-b021", "supplemented", "13.5.3B：i386 CPUTYPE 上调预计为最后一次"],
]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 4、exceptions 2、supplement 4")
