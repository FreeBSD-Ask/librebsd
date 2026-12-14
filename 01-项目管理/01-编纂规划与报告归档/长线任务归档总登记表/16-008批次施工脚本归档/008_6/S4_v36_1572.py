# -*- coding: utf-8 -*-
"""008-6 g6-b036 S4：fill_link + 例外台账 + 补证台账（V36 15.7.2）。"""
import re
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
MD = ("05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）"
      "/第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）"
      "/15.7-传统 32 位系统退出主体平台体系/15.7.2-退出后的 armv7 例外.md")
BATCH = "008-6-g6-b036-v36c15-20261209"
STAMP = "2026-12-09T07:55:00"
UID = "SS-0006722"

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
    if cols[0] == "V36.15.7.2":
        assert len(cols) == 10 and cols[4] == "open", (len(cols), cols[4])
        cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:3917", cids[0]
        lines[i] = "\t".join(cols)
        done = True
        break
assert done, "V36.15.7.2 row missing"
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"
assert "V36.15.7.2\t" not in sup
rows = [
    ["V36.15.7.2", "corpus_gap", "3917", cids[0], "academic_work", "secondary", "D1/L3",
     "supp-V36-b036", "supplemented", "15.7.2A：i386／armv6／32 位 powerpc 退役，32 位应用走兼容模式，armv7 为最后受支持 32 位平台"],
    ["V36.15.7.2", "corpus_gap", "3912", cids[1], "academic_work", "secondary", "D1/L3",
     "supp-V36-b036", "supplemented", "15.7.2B：13.0 移除 ARMv5，TARGET=arm 默认改 armv7"],
]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 2、exceptions 1、supplement 2")