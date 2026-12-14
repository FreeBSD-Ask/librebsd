# -*- coding: utf-8 -*-
"""008-10 g10-b148：任务书 §五 台账追加 b148 行。"""
PATH = r"D:\librebsd\specs\008-claim-doubt-evidence-base\wave1\008-10-卷域综合组任务书.md"
ANCHOR = "| g10-b147 |"
NEW = ("| g10-b148 | 2026-12-11 | **补全批 B-4（T307 落块）**：V14 三题 skeleton→filled——4.7.1 实验性质声明（CL-RM-011946）；"
       "6.1.3 价格介质公告数（CL-RM-011947）；2.5.1 Tahoe 版本构成（CL-RM-011934）；例外台账三行 open→supplemented | "
       "V14 树件 3 件＋exceptions/V14.tsv 3 行 | md-bold-spacing 0／第二十四件 0／audit-outline-dup PASS／audit-anchor-pair-order PASS／"
       "第四十三件无本组 FAIL；常备五项 PASS |")

with open(PATH, encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
hits = [i for i, ln in enumerate(lines) if ln.startswith(ANCHOR)]
assert len(hits) == 1, hits
i = hits[0]
lines.insert(i + 1, NEW)
with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))
print("inserted after line", i + 1)
