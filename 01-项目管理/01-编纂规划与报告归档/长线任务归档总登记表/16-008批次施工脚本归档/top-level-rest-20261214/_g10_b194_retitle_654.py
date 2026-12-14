# -*- coding: utf-8 -*-
"""008-10 g10-b194：V14.6.5.4 改题落账（ykla 2026-12-13 指定）四件套。"""
import csv
import hashlib
import os

ROOT = r"D:\librebsd"
TSV = ROOT + r"\05-卷册大纲\映射\title-design\V14.tsv"
OK = ROOT + r"\05-卷册大纲\映射\title-design\approved\V14.title.ok"
CAND = ROOT + r"\05-卷册大纲\映射\title-design\title_candidate\V14-ch6.tsv"
TREE_DIR = (ROOT + r"\05-卷册大纲\第14卷-CSRG 后期发行、可移植性与源码独立化（1983–1992）"
            r"\第6章-Net／2 的发行、传播与历史定位\6.5-Net／2 与同期自由软件操作系统的源码传播比较")
OLD_FILE = TREE_DIR + r"\6.5.4-快慢差异的规模相关.md"
NEW_FILE = TREE_DIR + r"\6.5.4-社区规模如何影响开发节奏.md"
SID = "V14.6.5.4"
NEW_TITLE = "社区规模如何影响开发节奏"
OLD_TITLE = "快慢差异的规模相关"

# 1) title-design/V14.tsv：仅替换该行 title 字段
with open(TSV, encoding="utf-8", newline="") as f:
    raw = f.read()
lines = raw.split("\n")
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

# 2) title.ok 重签
digest = hashlib.sha256(new_raw.encode("utf-8")).hexdigest()
with open(OK, encoding="utf-8", newline="") as f:
    ok = f.read()
ok_lines = []
for ln in ok.split("\n"):
    if ln.startswith("ledger_sha256="):
        ln = "ledger_sha256=" + digest
    elif ln.startswith("approved_at="):
        ln = "approved_at=2026-12-13"
    elif ln.startswith("note="):
        ln = "note=008-10 单题改题（V14.6.5.4，ykla 2026-12-13 指定题名）"
    ok_lines.append(ln)
with open(OK, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(ok_lines))

# 3) 树件改名＋H1
assert os.path.exists(OLD_FILE), OLD_FILE
assert not os.path.exists(NEW_FILE), NEW_FILE
os.rename(OLD_FILE, NEW_FILE)
with open(NEW_FILE, encoding="utf-8", newline="") as f:
    tree = f.read()
assert "# 6.5.4 " + OLD_TITLE in tree
tree = tree.replace("# 6.5.4 " + OLD_TITLE, "# 6.5.4 " + NEW_TITLE, 1)
with open(NEW_FILE, "w", encoding="utf-8", newline="\n") as f:
    f.write(tree)

# 4) 候选表：旧选中行 selected=0，新增 candidate_no=6
rows = list(csv.DictReader(open(CAND, encoding="utf-8", newline=""), delimiter="\t"))
fieldnames = list(rows[0].keys())
nos = [int(r["candidate_no"]) for r in rows if r["subsection_id"] == SID]
new_no = max(nos) + 1
for r in rows:
    if r["subsection_id"] == SID and r["selected"] == "1":
        r["selected"] = "0"
uid = next(r["target_uid"] for r in rows if r["subsection_id"] == SID)
rows.append(dict(target_uid=uid, subsection_id=SID, candidate_no=str(new_no), title=NEW_TITLE,
                 T="5", C="5", S="5", D="5", R="4", total="24", selected="1",
                 reason="ykla 2026-12-13 指定题名", batch="ykla-20261213"))
with open(CAND, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print("ok", digest)
