# -*- coding: utf-8 -*-
"""008-10 g10-b147：任务书 §五 台账追加 b147 行。"""
PATH = r"D:\librebsd\specs\008-claim-doubt-evidence-base\wave1\008-10-卷域综合组任务书.md"
ANCHOR = "| g10-b075 |"
NEW = ("| g10-b147 | 2026-12-11 | **补全批 B-3（T307 落块）**：V14 四题——4.3.1 加 Reno 信息包公告块（CL-RM-011946）；"
       "3.4.1／6.1.2／6.1.4 skeleton→filled（Net/1 公告 CL-RM-017661、Net/2 公告 CL-RM-011947×2）；例外台账三行 open→supplemented | "
       "V14 树件 4 件＋exceptions/V14.tsv 3 行 | md-bold-spacing 0／第二十四件 0／audit-outline-dup PASS／audit-anchor-pair-order PASS／"
       "第四十三件无本组 FAIL（628 为他线既有）；常备五项 PASS |")

with open(PATH, encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
hits = [i for i, ln in enumerate(lines) if ln.startswith(ANCHOR)]
assert len(hits) == 1, hits
i = hits[0]
assert lines[i + 1] == "", repr(lines[i + 1])
lines.insert(i + 1, NEW)
with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))
print("inserted after line", i + 1)
