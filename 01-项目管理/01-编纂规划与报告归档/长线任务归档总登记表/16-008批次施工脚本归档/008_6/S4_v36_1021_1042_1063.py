# -*- coding: utf-8 -*-
"""008-6 g6-b017 S4：fill_link + 例外台账 + 补证台账（V36 10.2.1／10.4.2／10.6.3）。"""
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
BATCH = "008-6-g6-b017-v36c10d-20261208"
STAMP = "2026-12-08T14:00:00"
PAIRS = [("SS-0006571", ["CL-RM-499626", "CL-RM-499627"]),
         ("SS-0006578", ["CL-RM-499628", "CL-RM-499629"]),
         ("SS-0006585", ["CL-RM-499630", "CL-RM-499631"])]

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
updates = {"V36.10.2.1": "CL-RM-499626", "V36.10.4.2": "CL-RM-499628", "V36.10.6.3": "CL-RM-499630"}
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
for sid in ("V36.10.2.1", "V36.10.4.2", "V36.10.6.3"):
    assert sid + "\t" not in sup
rows = [
    ["V36.10.2.1", "corpus_gap", "4091", "CL-RM-499626", "academic_work", "secondary", "D1/L3",
     "supp-V36-b017", "supplemented", "10.2.1A：byacc 引入（r235723）与 lex→flex（r250881）"],
    ["V36.10.2.1", "corpus_gap", "4091", "CL-RM-499627", "academic_work", "secondary", "D1/L3",
     "supp-V36-b017", "supplemented", "10.2.1B：BSD cpio 取代 GNU cpio，保留 gcpio"],
    ["V36.10.4.2", "corpus_gap", "4091", "CL-RM-499628", "academic_work", "secondary", "D1/L3",
     "supp-V36-b017", "supplemented", "10.4.2A：amd64 内核内存上限 1TB→4TB（r254466）"],
    ["V36.10.4.2", "corpus_gap", "4091", "CL-RM-499629", "academic_work", "secondary", "D1/L3",
     "supp-V36-b017", "supplemented", "10.4.2B：UFS 挂载态 growfs 扩容（r243246）"],
    ["V36.10.6.3", "corpus_gap", "4091", "CL-RM-499630", "academic_work", "secondary", "D1/L3",
     "supp-V36-b017", "supplemented", "10.6.3A：USB 音频参考设计 2.0 支持（r240609）"],
    ["V36.10.6.3", "corpus_gap", "4091", "CL-RM-499631", "academic_work", "secondary", "D1/L3",
     "supp-V36-b017", "supplemented", "10.6.3B：re／vr 大修、wpi 稳定性修复"],
]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 6、exceptions 3、supplement 6")
