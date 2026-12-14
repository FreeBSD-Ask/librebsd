# -*- coding: utf-8 -*-
"""008-6 g6-b019 S4：fill_link + 例外台账 + 补证台账（V36 13.2.2／13.2.3／13.5.1）。"""
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
BATCH = "008-6-g6-b019-v36c13a-20261208"
STAMP = "2026-12-08T16:00:00"
PAIRS = [("SS-0006653", ["CL-RM-499637", "CL-RM-499638"]),
         ("SS-0006654", ["CL-RM-499639", "CL-RM-499640"]),
         ("SS-0006661", ["CL-RM-499641", "CL-RM-499642"])]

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
updates = {"V36.13.2.2": "CL-RM-499637", "V36.13.2.3": "CL-RM-499639", "V36.13.5.1": "CL-RM-499641"}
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
for sid in ("V36.13.2.2", "V36.13.2.3", "V36.13.5.1"):
    assert sid + "\t" not in sup
rows = [
    ["V36.13.2.2", "corpus_gap", "3912", "CL-RM-499637", "academic_work", "secondary", "D1/L3",
     "supp-V36-b019", "supplemented", "13.2.2A：arm64 ISO 安装镜像与 Rock64／RockPro64 SD 配置"],
    ["V36.13.2.2", "corpus_gap", "3912", "CL-RM-499638", "academic_work", "secondary", "D1/L3",
     "supp-V36-b019", "supplemented", "13.2.2B：linux(4) ABI 兼容层默认启用（6659d8e7c26）"],
    ["V36.13.2.3", "corpus_gap", "3912", "CL-RM-499639", "academic_work", "secondary", "D1/L3",
     "supp-V36-b019", "supplemented", "13.2.3A：arm64 pmap ASID 支持（50e3ab6bcf8c）"],
    ["V36.13.2.3", "corpus_gap", "3912", "CL-RM-499640", "academic_work", "secondary", "D1/L3",
     "supp-V36-b019", "supplemented", "13.2.3B：arm64 gdb(4) 内核调试器（bbfa199cbc16）"],
    ["V36.13.5.1", "corpus_gap", "3912", "CL-RM-499641", "academic_work", "secondary", "D1/L3",
     "supp-V36-b019", "supplemented", "13.5.1A：LLVM 全套升至 11.0.1（39b7445e15cd）"],
    ["V36.13.5.1", "corpus_gap", "3912", "CL-RM-499642", "academic_work", "secondary", "D1/L3",
     "supp-V36-b019", "supplemented", "13.5.1B：移除 binutils 2.17 与 GCC 4.2.1（0ad202f312f6 等）"],
]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 6、exceptions 3、supplement 6")
