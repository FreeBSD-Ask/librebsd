# -*- coding: utf-8 -*-
"""008-6 g6-b016 S4：fill_link + 例外台账 + 补证台账（V36 10.2.3／10.6.1／10.6.2）。"""
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
BATCH = "008-6-g6-b016-v36c10c-20261209"
STAMP = "2026-12-09T03:00:00"
PAIRS = [("SS-0006573", ["CL-RM-499619", "CL-RM-499620"]),
         ("SS-0006583", ["CL-RM-499621", "CL-RM-499622"]),
         ("SS-0006584", ["CL-RM-499623", "CL-RM-499624", "CL-RM-499625"])]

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
updates = {"V36.10.2.3": "CL-RM-499619", "V36.10.6.1": "CL-RM-499621", "V36.10.6.2": "CL-RM-499623"}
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
for sid in ("V36.10.2.3", "V36.10.6.1", "V36.10.6.2"):
    assert sid + "\t" not in sup
rows = [
    ["V36.10.2.3", "corpus_gap", "4091", "CL-RM-499619", "academic_work", "secondary", "D1/L3",
     "supp-V36-b016", "supplemented", "10.2.3A：sysinstall 及 libdisk／libftpio／sade 移除（r225937）"],
    ["V36.10.2.3", "corpus_gap", "4091", "CL-RM-499620", "academic_work", "secondary", "D1/L3",
     "supp-V36-b016", "supplemented", "10.2.3B：bsdinstall ZFS 根安装与统一菜单（r256361）"],
    ["V36.10.6.1", "corpus_gap", "4091", "CL-RM-499621", "academic_work", "secondary", "D1/L3",
     "supp-V36-b016", "supplemented", "10.6.1A：nvme(4) 加入、面向 PCIe SSD（r240616）"],
    ["V36.10.6.1", "corpus_gap", "4091", "CL-RM-499622", "academic_work", "secondary", "D1/L3",
     "supp-V36-b016", "supplemented", "10.6.1B：Mellanox 固件 2.30.3200 与 ConnectX3 VPI（r255932）"],
    ["V36.10.6.2", "corpus_gap", "4091", "CL-RM-499623", "academic_work", "secondary", "D1/L3",
     "supp-V36-b016", "supplemented", "10.6.2A：Raspberry Pi 支持加入（r239922）"],
    ["V36.10.6.2", "corpus_gap", "4091", "CL-RM-499624", "academic_work", "secondary", "D1/L3",
     "supp-V36-b016", "supplemented", "10.6.2B：ARMv6／ARMv7、SMP、TLS 与新 SoC（r239268）"],
    ["V36.10.6.2", "corpus_gap", "4091", "CL-RM-499625", "academic_work", "secondary", "D1/L3",
     "supp-V36-b016", "supplemented", "10.6.2C：ARM 超级页支持（r254918）"],
]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 7、exceptions 3、supplement 7")
