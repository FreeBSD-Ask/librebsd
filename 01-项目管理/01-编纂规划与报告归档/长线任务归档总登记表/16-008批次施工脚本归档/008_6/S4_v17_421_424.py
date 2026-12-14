# -*- coding: utf-8 -*-
"""008-6 g6-b011 S4：fill_link + 例外台账 + 补证台账。"""
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V17.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V17.tsv"
BATCH = "008-6-g6-b011-v17c4b-20261208"
STAMP = "2026-12-08T00:00:00"
PAIRS = [
    ("SS-0003374", ["CL-RM-499590", "CL-RM-499591"]),
    ("SS-0003377", ["CL-RM-499592", "CL-RM-499593"]),
]

a = duckdb.connect(HA)
for uid, cids in PAIRS:
    assert a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0] == 0, uid
    for i, cid in enumerate(cids, 1):
        a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                     values (?,?,?,?,?,?,?)""",
                  [cid, uid, i, True, "fill_link_v0_20261207", BATCH, STAMP])
print(a.execute("select claim_id,target_uid,block_no from fill_link where batch=? order by target_uid,block_no", [BATCH]).fetchall())
a.close()

# 例外台账
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
updates = {"V17.4.2.1": "CL-RM-499590", "V17.4.2.4": "CL-RM-499592"}
done = {}
for i, ln in enumerate(lines):
    if not ln.startswith("V17.4.2."):
        continue
    cols = ln.split("\t")
    if cols[0] in updates:
        assert len(cols) == 10, (cols[0], len(cols))
        assert cols[4] == "open", (cols[0], cols[4])
        cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:822", updates[cols[0]]
        lines[i] = "\t".join(cols)
        done[cols[0]] = True
assert set(done) == set(updates), done
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

# 补证台账
sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"
assert "V17.4.2.1\t" not in sup and "V17.4.2.4\t" not in sup
rows = [
    ["V17.4.2.1", "corpus_gap", "822", "CL-RM-499590", "academic_work", "primary", "D1/L4",
     "supp-V17-b011", "supplemented", "4.2.1A：外祖父的 VIC-20（ref 822#162）"],
    ["V17.4.2.1", "corpus_gap", "822", "CL-RM-499591", "academic_work", "primary", "D1/L4",
     "supp-V17-b011", "supplemented", "4.2.1B：成长期仅三台机（ref 822#168）"],
    ["V17.4.2.4", "corpus_gap", "822", "CL-RM-499592", "academic_work", "primary", "D1/L4",
     "supp-V17-b011", "supplemented", "4.2.4A：1991-01-02 购机与分期（ref 822#237）"],
    ["V17.4.2.4", "corpus_gap", "822", "CL-RM-499593", "academic_work", "primary", "D1/L4",
     "supp-V17-b011", "supplemented", "4.2.4B：终端模拟与裸硬件起跑（ref 822#243）"],
]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 4、exceptions 2、supplement 4")