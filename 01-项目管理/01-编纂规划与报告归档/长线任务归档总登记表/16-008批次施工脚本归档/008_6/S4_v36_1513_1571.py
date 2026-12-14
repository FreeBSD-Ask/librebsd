# -*- coding: utf-8 -*-
"""008-6 g6-b018 S4：fill_link + 例外台账 + 补证台账（V36 15.1.3／15.7.1）。"""
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
BATCH = "008-6-g6-b018-v36c15a-20261208"
STAMP = "2026-12-08T15:00:00"
PAIRS = [("SS-0006705", ["CL-RM-499632", "CL-RM-499633", "CL-RM-499634"]),
         ("SS-0006721", ["CL-RM-499635", "CL-RM-499636"])]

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
updates = {"V36.15.1.3": "CL-RM-499632", "V36.15.7.1": "CL-RM-499635"}
done = {}
for i, ln in enumerate(lines):
    if not ln.startswith("V36.15."):
        continue
    cols = ln.split("\t")
    if cols[0] in updates:
        assert len(cols) == 10 and cols[4] == "open", (cols[0], len(cols), cols[4])
        cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:3917", updates[cols[0]]
        lines[i] = "\t".join(cols)
        done[cols[0]] = True
assert set(done) == set(updates), done
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"
for sid in ("V36.15.1.3", "V36.15.7.1"):
    assert sid + "\t" not in sup
rows = [
    ["V36.15.1.3", "corpus_gap", "3917", "CL-RM-499632", "academic_work", "secondary", "D1/L3",
     "supp-V36-b018", "supplemented", "15.1.3A：FreeBSD-base 仓库定义进 /etc/pkg/FreeBSD.conf、默认禁（5d832135a971）"],
    ["V36.15.1.3", "corpus_gap", "3917", "CL-RM-499633", "academic_work", "secondary", "D1/L3",
     "supp-V36-b018", "supplemented", "15.1.3B：EN-23:19:pkgbase（14.0-RELEASE 版本号勘误）"],
    ["V36.15.1.3", "corpus_gap", "3917", "CL-RM-499634", "academic_work", "secondary", "D1/L3",
     "supp-V36-b018", "supplemented", "15.1.3C：freebsd-base(7) 手册页新增（e1632b827b1a）"],
    ["V36.15.7.1", "corpus_gap", "3917", "CL-RM-499635", "academic_work", "secondary", "D1/L3",
     "supp-V36-b018", "supplemented", "15.7.1A：i386／armv6／32 位 powerpc 退役，armv7 留存"],
    ["V36.15.7.1", "corpus_gap", "3912", "CL-RM-499636", "academic_work", "secondary", "D1/L3",
     "supp-V36-b018", "supplemented", "15.7.1B：13.0 移除 ARMv5、默认改 armv7（eb4977bd0fb2）"],
]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 5、exceptions 2、supplement 5")
