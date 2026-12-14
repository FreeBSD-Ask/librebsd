# -*- coding: utf-8 -*-
"""g11-dg1-b065 自检：对 V37-ch1.tsv 全卷累计做 C8b/C8c/C8d/C8e/T1/T6/C2 判据。

latest 取每 subsection 的 selected=1 最新行，避免 append 后重复计数。
"""
import io
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, "05-卷册大纲", "映射", "title-design",
                   "title_candidate", "V37-ch1.tsv")

W = re.compile(r"\s")


def nw(s):
    return len(W.sub("", s or ""))


def main():
    rows = []
    with io.open(TSV, encoding="utf-8") as f:
        header = f.readline()
        for line in f:
            c = line.rstrip("\n").split("\t")
            if len(c) >= 13:
                rows.append(c)
    # latest selected per subsection
    latest = {}
    for c in rows:
        if c[10] == "1":
            latest[c[1]] = c[3]
    n = len(latest)
    titles = list(latest.values())
    de = sum(1 for t in titles if "的" in t)
    band = sum(1 for t in titles if 8 <= nw(t) <= 12)
    # C8c 单题「的」≤2
    c8c_bad = [t for t in titles if t.count("的") > 2]
    # C8b 尾簇：去空白取末二字，同卷同尾簇≤3
    tails = Counter()
    tail_over = []
    for t in titles:
        s = W.sub("", t)
        tail = s[-2:] if len(s) >= 2 else s
        tails[tail] += 1
        if tails[tail] > 3 and tail not in tail_over:
            tail_over.append(tail)
    # T6 长度 6-30
    t6_bad = [t for t in titles if not (6 <= nw(t) <= 30)]
    # C2 直角引号
    c2_bad = [t for t in titles if any(ch in t for ch in "\u300c\u300d\u300e\u300f")]
    # T1 名词短语：粗判——不以常见动词/助词起头，且非空
    verblike = ("的", "了", "着", "把", "被", "从", "对", "于", "在", "与", "和")
    t1_bad = [t for t in titles if not W.sub("", t) or W.sub("", t)[0] in "的了着"]
    # 重复题
    dup = [t for t, k in Counter(titles).items() if k > 1]
    # 长度区间
    lens = sorted(nw(t) for t in titles)

    print("cum n=%d de=%d(%.1f%%) band=%d(%.1f%%)" % (
        n, de, 100.0 * de / n, band, 100.0 * band / n))
    print("len min=%d max=%d" % (lens[0], lens[-1]))
    print("C8c bad=%d %s" % (len(c8c_bad), c8c_bad[:3]))
    print("TAIL-OVER=%s" % tail_over)
    print("dups=%s" % dup[:5])
    print("T6 bad=%d T1 bad=%d C2 bad=%d" % (len(t6_bad), len(t1_bad), len(c2_bad)))
    if tail_over:
        for tail in tail_over:
            print("  tail %s -> %d" % (tail, tails[tail]))


if __name__ == "__main__":
    main()