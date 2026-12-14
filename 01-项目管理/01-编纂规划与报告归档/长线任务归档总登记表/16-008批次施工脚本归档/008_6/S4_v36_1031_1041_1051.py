# -*- coding: utf-8 -*-
"""008-6 g6-b015 S4：fill_link + 例外台账 + 补证台账（V36 10.3.1／10.4.1／10.5.1）。"""
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
BATCH = "008-6-g6-b015-v36c10b-20261209"
STAMP = "2026-12-09T00:00:00"
PAIRS = [("SS-0006574", ["CL-RM-499606", "CL-RM-499607"]),
         ("SS-0006577", ["CL-RM-499608", "CL-RM-499609"]),
         ("SS-0006580", ["CL-RM-499610", "CL-RM-499611"])]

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
updates = {"V36.10.3.1": "CL-RM-499606", "V36.10.4.1": "CL-RM-499608", "V36.10.5.1": "CL-RM-499610"}
done = {}
for i, ln in enumerate(lines):
    if not ln.startswith("V36.10."):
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
for sid in ("V36.10.3.1", "V36.10.4.1", "V36.10.5.1"):
    assert sid + "\t" not in sup
rows = [
    ["V36.10.3.1", "corpus_gap", "4091", "CL-RM-499606", "academic_work", "secondary", "D1/L3",
     "supp-V36-b015", "supplemented", "10.3.1A：pkg 六工具移除、pkg(7) 成入口"],
    ["V36.10.3.1", "corpus_gap", "4091", "CL-RM-499607", "academic_work", "secondary", "D1/L3",
     "supp-V36-b015", "supplemented", "10.3.1B：pkg2ng 数据库转换（r257444）"],
    ["V36.10.4.1", "corpus_gap", "4091", "CL-RM-499608", "academic_work", "secondary", "D1/L3",
     "supp-V36-b015", "supplemented", "10.4.1A：bhyve 准入线（VT-x／EPT，r245652）"],
    ["V36.10.4.1", "corpus_gap", "4091", "CL-RM-499609", "academic_work", "secondary", "D1/L3",
     "supp-V36-b015", "supplemented", "10.4.1B：virtio 净室实现（r227652）"],
    ["V36.10.5.1", "corpus_gap", "4091", "CL-RM-499610", "academic_work", "secondary", "D1/L3",
     "supp-V36-b015", "supplemented", "10.5.1A：BIND 移出、unbound 导入"],
    ["V36.10.5.1", "corpus_gap", "4091", "CL-RM-499611", "academic_work", "secondary", "D1/L3",
     "supp-V36-b015", "supplemented", "10.5.1B：nslookup／dig 连带移出（r255949）"],
]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 6、exceptions 3、supplement 6")