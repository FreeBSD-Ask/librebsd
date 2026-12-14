"""V06 第 1 章候选代入后的 C8b／C8d／C8e 投影自检（只读）。

读 title-design/V06.tsv 全卷 70 题，把第 1 章 20 题替换为 title_candidate/V06-ch1.tsv
的 selected 行，逐项计算：
- C8d：含“的”题占比 ≤60%
- C8e：8—12 字题占比 ≤60%
- C8b：同卷结尾二字簇 ≤3（未注册簇）
"""

import csv
from collections import Counter

VOL = "05-卷册大纲/映射/title-design/V06.tsv"
CAND = "05-卷册大纲/映射/title-design/title_candidate/V06-ch1.tsv"


def main():
    sel = {}
    with open(CAND, encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["selected"] == "1":
                sel[r["subsection_id"]] = r["title"]
    titles = []
    with open(VOL, encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            t = sel.get(r["subsection_id"], r["title"])
            titles.append((r["subsection_id"], t))

    n = len(titles)
    de = sum(1 for _, t in titles if "的" in t)
    band = sum(1 for _, t in titles if 8 <= len(t) <= 12)
    tails = Counter(t[-2:] for _, t in titles)
    print(f"total {n} | 的题 {de}/{n} = {de / n:.1%} (≤60%) | 8-12字 {band}/{n} = {band / n:.1%} (≤60%)")
    over = {k: v for k, v in tails.items() if v > 3}
    print("尾簇超限:", over if over else "无")
    print("尾簇 ≥2:", {k: v for k, v in tails.items() if v >= 2})
    lens = sorted(len(t) for _, t in titles)
    print("长度 min/median/max:", lens[0], lens[len(lens) // 2], lens[-1])
    # 单题“的”≤2（C8c）
    bad = [(s, t) for s, t in titles if t.count("的") > 2]
    print("C8c 超限:", bad if bad else "无")


if __name__ == "__main__":
    main()
