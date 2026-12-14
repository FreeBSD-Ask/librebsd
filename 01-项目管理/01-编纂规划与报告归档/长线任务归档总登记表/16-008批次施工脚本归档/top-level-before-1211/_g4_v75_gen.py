#!/usr/bin/env python3
"""008-4 V75 通用五候选生成器：读 JSON（sid→5 题），复用 ch3 预检，出候选 tsv。

用法：python _g4_v75_gen.py <章号> <json> [--check-only]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from _g4_v75_ch3_candidates import check  # noqa: E402

import csv  # noqa: E402

ROOT = Path(r"D:\librebsd")
PILOT = ROOT / "script" / "_008_g4_pilot"
SCORES = {1: (5, 4, 4, 5), 2: (4, 4, 4, 5), 3: (4, 3, 4, 4), 4: (5, 5, 5, 5), 5: (4, 4, 4, 4)}


def main():
    ch = sys.argv[1]
    data = json.load(open(sys.argv[2], encoding="utf-8"))
    check_only = "--check-only" in sys.argv

    subs = []
    for line in (PILOT / f"V75_ch{ch}_subs.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        if line.strip():
            subs.append(line.split("\t")[0])
    miss = [s for s in subs if s not in data]
    extra = [s for s in data if s not in subs]
    assert not miss and not extra, (miss[:5], extra[:5])
    print("subsecs", len(subs))

    rows, selected = [], []
    for sid in subs:
        cands = data[sid]
        assert len(cands) == 5, sid
        assert len(set(cands)) == 5, sid
        best = max(range(1, 6), key=lambda i: (20 if i == 4 else 0, SCORES[i][3], -i))
        selected.append((sid, cands[best - 1]))
        for i, title in enumerate(cands, 1):
            c, s, d, r = SCORES[i]
            reason = f"总分 {5+c+s+d+r}；C{c}/S{s}/D{d}/R{r}，优于其余四候选" if i == best else ""
            rows.append((sid, i, title, 5, c, s, d, r, "Y" if i == best else "", reason))

    problems = check(selected)
    if problems:
        print(f"\n预检 FAIL {len(problems)} 条：")
        for p in problems:
            print("  " + p)
        sys.exit(1)
    print("预检 PASS（尾簇／查重／B/C 系列／D3）")

    if not check_only:
        out = PILOT / f"V75_ch{ch}_candidates.tsv"
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["subsection_id", "candidate_no", "title", "t", "c", "s", "d", "r",
                        "selected", "reason"])
            for row in rows:
                w.writerow(row)
        print("wrote", out)

    sels = [t for _, t in selected]
    conde = sum(1 for t in sels if "的" in t)
    mid = sum(1 for t in sels if 8 <= len("".join(t.split())) <= 12)
    lens = sorted(len("".join(t.split())) for t in sels)
    print(f"的题 {conde}/{len(sels)}；8—12字 {mid}/{len(sels)}；len {lens[0]}—{lens[-1]}")


if __name__ == "__main__":
    main()
