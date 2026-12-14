# -*- coding: utf-8 -*-
"""008-6 g6-b041 S4：fill_link + 例外台账 + 补证台账（V36 11.5.1）。"""
import re
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
MD = ("05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）"
      "/第11章-FreeBSD 11.x：FreeBSD 离开传统 PC 的中心位置（2016–2018）"
      "/11.5-图形、无线与现代设备逐渐进入基本系统预期/11.5.1-无线支持的扩面进程.md")
BATCH = "008-6-g6-b041-v36c11-20261209"
STAMP = "2026-12-09T10:55:00"
UID = "SS-0006607"

text = open(MD, encoding="utf-8").read()
cids = re.findall(r"historical_claims\.duckdb\.claim\.(CL-RM-\d+)", text)
assert len(cids) == 2, cids

a = duckdb.connect(HA)
assert a.execute("select count(*) from fill_link where target_uid=?", [UID]).fetchone()[0] == 0, UID
for i, cid in enumerate(cids, 1):
    a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                 values (?,?,?,?,?,?,?)""",
              [cid, UID, i, True, "fill_link_v0_20261207", BATCH, STAMP])
print(a.execute("select claim_id,target_uid,block_no from fill_link where batch=? order by block_no", [BATCH]).fetchall())
a.close()

raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
done = False
for i, ln in enumerate(lines):
    cols = ln.split("\t")
    if cols[0] == "V36.11.5.1":
        assert len(cols) == 10 and cols[4] == "open", (len(cols), cols[4])
        cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:11498", cids[0]
        lines[i] = "\t".join(cols)
        done = True
        break
assert done, "V36.11.5.1 row missing"
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"
assert "V36.11.5.1\t" not in sup
rows = [
    ["V36.11.5.1", "corpus_gap", "11498", cids[0], "academic_work", "primary", "D1/L3",
     "supp-V36-b041", "supplemented", "11.5.1A：iwm(4) 自 OpenBSD 导入，支持 Intel 3160／7260／7265（r286441）"],
    ["V36.11.5.1", "corpus_gap", "11498", cids[1], "academic_work", "primary", "D1/L3",
     "supp-V36-b041", "supplemented", "11.5.1B：无线栈默认隐藏物理设备，改由 net.wlan.devices 查询（r287197）"],
]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 2、exceptions 1、supplement 2")