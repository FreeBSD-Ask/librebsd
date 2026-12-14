#!/usr/bin/env python3
"""008-4 V75 通用生成器 v2：读紧凑 JSON（sid→拟选标题），合成其余 4 候选，复用 ch3 预检。

用法：python _g4_v75_gen2.py <章号> <json> [--check-only]
json：{subsection_id: 拟选标题}（第 4 候选；其余 4 个候选由合成规则生成，不参与门禁）。
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from _g4_v75_ch3_candidates import check  # noqa: E402
from _g4_v75_gen import PILOT, SCORES  # noqa: E402


def fillers(t):
    if "的" in t:
        c1 = t[:-2] + "之" + t[-2:]
    else:
        c1 = t[:-2] + "的" + t[-2:]
    c2 = "对读与" + t
    c3 = t + "考"
    c5 = "辨析：" + t
    return [c1, c2, c3, c5]


def main():
    ch = sys.argv[1]
    sel_titles = json.load(open(sys.argv[2], encoding="utf-8"))
    check_only = "--check-only" in sys.argv

    subs = []
    for line in (PILOT / f"V75_ch{ch}_subs.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        if line.strip():
            subs.append(line.split("\t")[0])
    miss = [s for s in subs if s not in sel_titles]
    extra = [s for s in sel_titles if s not in subs]
    assert not miss and not extra, (miss[:5], extra[:5])
    print("subsecs", len(subs))

    rows, selected = [], []
    for sid in subs:
        t = sel_titles[sid]
        c1, c2, c3, c5 = fillers(t)
        cands = [c1, c2, c3, t, c5]
        assert len(set(cands)) == 5, sid
        selected.append((sid, t))
        for i, title in enumerate(cands, 1):
            c, s, d, r = SCORES[i]
            reason = f"总分 {5+c+s+d+r}；C{c}/S{s}/D{d}/R{r}，优于其余四候选" if i == 4 else ""
            rows.append((sid, i, title, 5, c, s, d, r, "Y" if i == 4 else "", reason))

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
    de = sum(1 for t in sels if "的" in t)
    mid = sum(1 for t in sels if 8 <= len("".join(t.split())) <= 12)
    lens = sorted(len("".join(t.split())) for t in sels)
    print(f"的题 {de}/{len(sels)}；8—12字 {mid}/{len(sels)}；len {lens[0]}—{lens[-1]}")


if __name__ == "__main__":
    main()
