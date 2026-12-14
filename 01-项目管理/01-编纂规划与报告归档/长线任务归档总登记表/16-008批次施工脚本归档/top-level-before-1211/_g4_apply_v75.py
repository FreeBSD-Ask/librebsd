#!/usr/bin/env python3
"""008-4 T311 落账（通用章）：V75 指定章标题 final＋候选台账＋批准件重签。

用法：python _g4_apply_v75.py <章号> <批号> <候选tsv>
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
    chapter = sys.argv[1]
    batch = sys.argv[2]
    cand_file = sys.argv[3]

    # uid map
    uid = {}
    with open(PILOT / "v75_all_uids.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            uid[r["target_id"].lstrip("V")] = r["target_uid"]
    # 若 ch2 的 uid 未导出，重新导出
    if not uid:
        raise SystemExit("no uid map")

    cands = list(csv.DictReader(open(cand_file, encoding="utf-8"), delimiter="\t"))
    sel = {r["subsection_id"]: r["title"] for r in cands if r["selected"] == "Y"}
    assert len(sel) == len(cands) // 5, (len(sel), len(cands))

    rows = list(csv.DictReader(open(TD / "V75.tsv", encoding="utf-8"), delimiter="\t"))
    assert "status_pre008" in rows[0], "V75 尚无 status_pre008 列"
    n = 0
    for r in rows:
        if r["chapter"] == chapter:
            assert r["subsection_id"] in sel, r["subsection_id"]
            r["title"] = sel[r["subsection_id"]]
            r["status"] = "final"
            n += 1
    print("applied", n)

    cols = ["subsection_id", "vol", "chapter", "section", "title", "thesis", "order",
            "source_count", "sources", "status", "status_pre008"]
    with open(TD / "V75.tsv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    sha = hashlib.sha256((TD / "V75.tsv").read_bytes()).hexdigest()
    print("sha", sha, "bytes", len((TD / "V75.tsv").read_bytes()))

    # 候选台账
    with open(TD / "title_candidate" / f"V75-ch{chapter}.tsv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["target_uid", "subsection_id", "candidate_no", "title", "T", "C", "S", "D", "R",
                    "total", "selected", "reason", "batch"])
        for r in cands:
            total = sum(int(r[k]) for k in ("t", "c", "s", "d", "r"))
            w.writerow([uid[r["subsection_id"].lstrip("V")], r["subsection_id"], r["candidate_no"], r["title"],
                        r["t"], r["c"], r["s"], r["d"], r["r"], total,
                        "1" if r["selected"] == "Y" else "0", r["reason"], batch])

    # approvals（append-only）
    note = (f"008-4 T311 V75 第{chapter}章 {n} 题落账（五候选批 {batch}；status=final；"
            f"status_pre008 存原 final；supersedes 见 ok 文件）")
    with open(TD / "approvals.tsv", "a", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["title", "V75", "579", sha, "ykla", "2026-12-07", note])
    (TD / "approved" / "V75.title.ok").write_text(
        "kind=title\nvol=V75\ntitle_count=579\n"
        f"ledger_sha256={sha}\napproved_by=ykla\napproved_at=2026-12-07\nnote={note}\n",
        encoding="utf-8", newline="\n")
    print("done")


if __name__ == "__main__":
    main()