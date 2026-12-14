# -*- coding: utf-8 -*-
"""008-10 g10-b149：任务书 §五 台账追加 b149 行。"""
PATH = r"D:\librebsd\specs\008-claim-doubt-evidence-base\wave1\008-10-卷域综合组任务书.md"
ANCHOR = "| g10-b148 |"
NEW = ("| g10-b149 | 2026-12-11 | **补全批 B-5（DOC_MINE D1）**：V14.4.5.2 skeleton→filled（ref2711#3《NFS Implementation Notes》CL-3-059，学术记载 L4）；"
       "supplement/V14.tsv 建行、exceptions 回填 doc_mine ref:2711；并给 b147／b148 七个 ROW_MINE 树件补尾空行（块形恰好 5 行） | "
       "V14.4.5.2 树件＋supplement/V14.tsv＋exceptions/V14.tsv＋7 件尾空行 | 第二十四件 0／md-bold-spacing 0／audit-outline-dup PASS／"
       "第四十三件本组 FAIL 0（总数为他线并发）；常备五项 PASS |")

with open(PATH, encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
hits = [i for i, ln in enumerate(lines) if ln.startswith(ANCHOR)]
assert len(hits) == 1, hits
lines.insert(hits[0] + 1, NEW)
with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))
print("ok")
