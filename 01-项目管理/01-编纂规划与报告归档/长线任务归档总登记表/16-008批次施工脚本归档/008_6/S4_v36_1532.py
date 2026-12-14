# -*- coding: utf-8 -*-
"""008-6 g6-b035 S4：fill_link + 例外台账 + 补证台账（V36 15.3.2）。"""
import re
import duckdb

HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V36.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V36.tsv"
MD = ("05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）"
      "/第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）"
      "/15.3-安装、升级与基本系统维护由新的模型重新统一/15.3.2-升级路径的包化改造.md")
BATCH = "008-6-g6-b035-v36c15-20261209"
STAMP = "2026-12-09T07:40:00"
UID = "SS-0006710"

text = open(MD, encoding="utf-8").read()
cids = re.findall(r"historical_claims\.duckdb\.claim\.(CL-RM-\d+)", text)
assert len(cids) == 4, cids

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
    if cols[0] == "V36.15.3.2":
        assert len(cols) == 10 and cols[4] == "open", (len(cols), cols[4])
        cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:3917", cids[0]
        lines[i] = "\t".join(cols)
        done = True
        break
assert done, "V36.15.3.2 row missing"
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"
assert "V36.15.3.2\t" not in sup
notes = [
    "15.3.2A：升级先备份；freebsd-update 发行件路径仍支持（快照↔RELEASE，未修改系统）",
    "15.3.2B：包化升级须先启用 FreeBSD-base 仓库并装 bootstrap 包",
    "15.3.2C：15.0 预发布用户不能直接用 pkg(8) 升级，须从源码树手工拷贝",
    "15.3.2D：从源码升级仍支持（编译 releng/15.0）",
]
rows = [[ "V36.15.3.2", "corpus_gap", "3917", c, "academic_work", "secondary", "D1/L3",
          "supp-V36-b035", "supplemented", n] for c, n in zip(cids, notes)]
sup += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("S4 完成：fill_link 4、exceptions 1、supplement 4")