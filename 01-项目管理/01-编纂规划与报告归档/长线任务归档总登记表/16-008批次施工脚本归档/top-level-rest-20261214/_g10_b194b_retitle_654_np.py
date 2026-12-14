# -*- coding: utf-8 -*-
"""008-10 g10-b194 修正：V14.6.5.4 题名改名词短语形（B1 下限），四件套同步。"""
import csv
import hashlib
import os

ROOT = r"D:\librebsd"
TSV = ROOT + r"\05-卷册大纲\映射\title-design\V14.tsv"
OK = ROOT + r"\05-卷册大纲\映射\title-design\approved\V14.title.ok"
CAND = ROOT + r"\05-卷册大纲\映射\title-design\title_candidate\V14-ch6.tsv"
TREE_DIR = (ROOT + r"\05-卷册大纲\第14卷-CSRG 后期发行、可移植性与源码独立化（1983–1992）"
            r"\第6章-Net／2 的发行、传播与历史定位\6.5-Net／2 与同期自由软件操作系统的源码传播比较")
OLD_TITLE = "社区规模如何影响开发节奏"
NEW_TITLE = "社区规模对开发节奏的影响"
SID = "V14.6.5.4"

with open(TSV, encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
hits = 0
for i, ln in enumerate(lines):
    if not ln:
        continue
    c = ln.split("\t")
    if c[0] == SID:
        assert c[4] == OLD_TITLE, c[4]
        c[4] = NEW_TITLE
        lines[i] = "\t".join(c)
        hits += 1
assert hits == 1, hits
new_raw = "\n".join(lines)
with open(TSV, "w", encoding="utf-8", newline="\n") as f:
    f.write(new_raw)

digest = hashlib.sha256(new_raw.encode("utf-8")).hexdigest()
with open(OK, encoding="utf-8", newline="") as f:
    ok = f.read().split("\n")
for i, ln in enumerate(ok):
    if ln.startswith("ledger_sha256="):
        ok[i] = "ledger_sha256=" + digest
    elif ln.startswith("approved_at="):
        ok[i] = "approved_at=2026-12-13"
    elif ln.startswith("note="):
        ok[i] = "note=008-10 单题改题（V14.6.5.4，ykla 2026-12-13 指定语义；B1 名词短语下限改形）"
with open(OK, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(ok))

old_file = TREE_DIR + "\\6.5.4-" + OLD_TITLE + ".md"
new_file = TREE_DIR + "\\6.5.4-" + NEW_TITLE + ".md"
assert os.path.exists(old_file) and not os.path.exists(new_file)
os.rename(old_file, new_file)
with open(new_file, encoding="utf-8", newline="") as f:
    tree = f.read()
assert "# 6.5.4 " + OLD_TITLE in tree
tree = tree.replace("# 6.5.4 " + OLD_TITLE, "# 6.5.4 " + NEW_TITLE, 1)
with open(new_file, "w", encoding="utf-8", newline="\n") as f:
    f.write(tree)

rows = list(csv.DictReader(open(CAND, encoding="utf-8", newline=""), delimiter="\t"))
fieldnames = list(rows[0].keys())
for r in rows:
    if r["subsection_id"] == SID and r["selected"] == "1":
        r["selected"] = "0"
        r["reason"] = "呈审选中但 B1 名词短语下限不过，改形"
nos = [int(r["candidate_no"]) for r in rows if r["subsection_id"] == SID]
uid = next(r["target_uid"] for r in rows if r["subsection_id"] == SID)
rows.append(dict(target_uid=uid, subsection_id=SID, candidate_no=str(max(nos) + 1), title=NEW_TITLE,
                 T="5", C="5", S="5", D="5", R="4", total="24", selected="1",
                 reason="ykla 指定语义的名词短语形（B1 合规）", batch="ykla-20261213"))
with open(CAND, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print("ok", digest)
