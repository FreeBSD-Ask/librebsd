#!/usr/bin/env python3
"""008-4 T311 通用落账（任意 dg4 卷）：指定章标题 final＋status_pre008＋候选台账＋批准件重签。

用法：python _g4_apply_vol.py <卷号> <章号> <批号> <候选tsv>
候选 tsv 列：subsection_id,candidate_no,title,t,c,s,d,r,selected,reason
"""
import csv
import hashlib
import sys
from pathlib import Path

ROOT = Path(r"D:\librebsd")
TD = ROOT / "05-卷册大纲" / "映射" / "title-design"
PILOT = ROOT / "script" / "_008_g4_pilot"


def main():
    vol = sys.argv[1]
    chapter = sys.argv[2]
    batch = sys.argv[3]
    cand_file = sys.argv[4]
    vtsv = TD / f"V{vol}.tsv"

    uid = {}
    with open(PILOT / "dg4_all_uids.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            uid[r["target_id"].lstrip("V")] = r["target_uid"]

    cands = list(csv.DictReader(open(cand_file, encoding="utf-8"), delimiter="\t"))
    sel = {r["subsection_id"]: r["title"] for r in cands if r["selected"] == "Y"}
    assert len(sel) == len(cands) // 5, (len(sel), len(cands))

    rows = list(csv.DictReader(open(vtsv, encoding="utf-8"), delimiter="\t"))
    cols = list(rows[0].keys())
    if "status_pre008" not in cols:
        cols.append("status_pre008")
    n = 0
    for r in rows:
        if "status_pre008" not in r:
            r["status_pre008"] = r["status"]
        if r["chapter"] == chapter:
            assert r["subsection_id"] in sel, r["subsection_id"]
            r["title"] = sel[r["subsection_id"]]
            r["status"] = "final"
            n += 1
    print("applied", n)

    with open(vtsv, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    data = vtsv.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    print("sha", sha, "bytes", len(data))

    with open(TD / "title_candidate" / f"V{vol}-ch{chapter}.tsv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["target_uid", "subsection_id", "candidate_no", "title", "T", "C", "S", "D", "R",
                    "total", "selected", "reason", "batch"])
        for r in cands:
            total = sum(int(r[k]) for k in ("t", "c", "s", "d", "r"))
            w.writerow([uid[r["subsection_id"].lstrip("V")], r["subsection_id"], r["candidate_no"], r["title"],
                        r["t"], r["c"], r["s"], r["d"], r["r"], total,
                        "1" if r["selected"] == "Y" else "0", r["reason"], batch])

    note = (f"008-4 T311 V{vol} 第{chapter}章 {n} 题落账（五候选批 {batch}；status=final；"
            f"status_pre008 存原值）")
    with open(TD / "approvals.tsv", "a", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["title", f"V{vol}", str(len(rows)), sha, "ykla", "2026-12-07", note])
    (TD / "approved" / f"V{vol}.title.ok").write_text(
        f"kind=title\nvol=V{vol}\ntitle_count={len(rows)}\n"
        f"ledger_sha256={sha}\napproved_by=ykla\napproved_at=2026-12-07\nnote={note}\n",
        encoding="utf-8", newline="\n")
    print("done")


if __name__ == "__main__":
    main()
