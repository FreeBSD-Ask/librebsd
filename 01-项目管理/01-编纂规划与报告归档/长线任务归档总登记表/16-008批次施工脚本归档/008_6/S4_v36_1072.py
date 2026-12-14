# -*- coding: utf-8 -*-
"""008-6 g6-b038 S4：fill_link + 例外台账 + 补证台账（V36 10.7.2）。"""
import re
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
MD = ("05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）"
      "/第10章-FreeBSD 10.x：基本系统开始脱离传统 Unix 工具链（2014–2016）"
      "/10.7-10.x：传统 BSD 用户空间开始结束其长期过渡期/10.7.2-过渡完成的验收步骤.md")
BATCH = "008-6-g6-b038-v36c10-20261209"
STAMP = "2026-12-09T08:35:00"
UID = "SS-0006587"

text = open(MD, encoding="utf-8").read()
cids = re.findall(r"historical_claims\.duckdb\.claim\.(CL-RM-\d+)", text)
assert len(cids) == 3, cids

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
    if cols[0] == "V36.10.7.2":
        assert len(cols) == 10 and cols[4] == "open", (len(cols), cols[4])
        cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:3910", cids[0]
        lines[i] = "\t".join(cols)
        done = True
        break
assert done, "V36.10.7.2 row missing"
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"
assert "V36.10.7.2\t" not in sup
notes = [
    "10.7.2A：clang 默认平台不再默认构建 GCC 与 GNU libstdc",
    "10.7.2B：pc98 等 clang 非默认平台仍默认构建 GCC 4.2.1 与 libstdc++",
    "10.7.2C：六个旧 pkg_* 工具移除，二进制包安装须用 pkg(7)",
]
rows = [["V36.10.7.2", "corpus_gap", "3910", c, "academic_work", "secondary", "D1/L3",
         "supp-V36-b038", "supplemented", n] for c, n in zip(cids, notes)]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 3、exceptions 1、supplement 3")