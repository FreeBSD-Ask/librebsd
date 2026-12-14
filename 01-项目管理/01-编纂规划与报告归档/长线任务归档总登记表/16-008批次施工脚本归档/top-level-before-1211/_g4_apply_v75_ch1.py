#!/usr/bin/env python3
"""008-4 T311 落账：V75 第 1 章 35 题改题 final＋status_pre008＋候选台账＋批准件。

前置：ykla 2026-12-07 “没有第二人工，废除。继续，其他批准”——单评确认、V75 样本获批。
只改 V75 本卷台账与 V75 批准件；不动树、不动装配产物。
"""
import csv
import hashlib
from pathlib import Path

ROOT = Path(r"D:\librebsd")
TD = ROOT / "05-卷册大纲" / "映射" / "title-design"
PILOT = ROOT / "script" / "_008_g4_pilot"
BATCH = "R1b0084V75C1"

# target_uid map
uid = {}
with open(PILOT / "v75_ch1_uids.tsv", encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        uid[r["target_id"]] = r["target_uid"]

# selected titles
sel = {}
cands = list(csv.DictReader(open(PILOT / "V75_ch1_candidates.tsv", encoding="utf-8"), delimiter="\t"))
for r in cands:
    if r["selected"] == "Y":
        sel[r["subsection_id"]] = r["title"]
assert len(sel) == 35, len(sel)

# 1) V75.tsv：加 status_pre008，改第 1 章题
rows = list(csv.DictReader(open(TD / "V75.tsv", encoding="utf-8"), delimiter="\t"))
assert len(rows) == 579
for r in rows:
    r["status_pre008"] = r["status"]
    if r["chapter"] == "1":
        assert r["subsection_id"] in sel, r["subsection_id"]
        r["title"] = sel[r["subsection_id"]]
        r["status"] = "final"

cols = ["subsection_id", "vol", "chapter", "section", "title", "thesis", "order",
        "source_count", "sources", "status", "status_pre008"]
with open(TD / "V75.tsv", "w", encoding="utf-8", newline="\n") as f:
    w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n",
                       extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)

data = (TD / "V75.tsv").read_bytes()
sha = hashlib.sha256(data).hexdigest()
print("V75.tsv sha", sha, "bytes", len(data))

# 2) 候选台账
with open(TD / "title_candidate" / "V75-ch1.tsv", "w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["target_uid", "subsection_id", "candidate_no", "title", "T", "C", "S", "D", "R",
                "total", "selected", "reason", "batch"])
    for r in cands:
        total = sum(int(r[k]) for k in ("t", "c", "s", "d", "r"))
        w.writerow([uid[r["subsection_id"].lstrip("V")], r["subsection_id"], r["candidate_no"], r["title"],
                    r["t"], r["c"], r["s"], r["d"], r["r"], total,
                    "1" if r["selected"] == "Y" else "0", r["reason"], BATCH])

# 3) approvals.tsv（append-only）
note = ("008-4 T311 V75 第1章 35 题落账（五候选样本获批；status=final；"
        "status_pre008 存原 final；supersedes 469d5ad4）")
with open(TD / "approvals.tsv", "a", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["title", "V75", "579", sha, "ykla", "2026-12-07", note])

# 4) approved/V75.title.ok
(TD / "approved" / "V75.title.ok").write_text(
    "kind=title\nvol=V75\ntitle_count=579\n"
    f"ledger_sha256={sha}\napproved_by=ykla\napproved_at=2026-12-07\nnote={note}\n",
    encoding="utf-8", newline="\n")
print("done")