# -*- coding: utf-8 -*-
"""g11-dg1-b039 候选自检：尾簇、长度、的题、C8e 带宽（临时脚本，不入库）。"""
import csv
import sys
from collections import Counter

CAND = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"

SEL = [
    ("V37.6.3.1", "工具、库与用户态：三段推进的次序"),
    ("V37.6.3.2", "宿主编译器造新工具：自举的接替"),
    ("V37.6.3.3", "作业数与负载：并行的上限"),
    ("V37.6.3.4", "已编译对象的复用跨度"),
    ("V37.6.3.5", "安装树与运行测试：两道验收"),
    ("V37.6.4.1", "config 先行：内核构建的依赖序"),
    ("V37.6.4.2", "子系统为界：编译单元的划分"),
    ("V37.6.4.3", "从选项到源文件：三处对齐"),
    ("V37.6.4.4", "安装目录与旧核保留：回滚的退路"),
    ("V37.6.4.5", "失败目标清单：日志里的线索"),
]


def tlen(t: str) -> int:
    return sum(1 for c in t if not c.isspace())


rows = []
with open(CAND, encoding="utf-8", newline="") as f:
    r = csv.reader(f, delimiter="\t")
    header = next(r)
    for row in r:
        if len(row) < 11:
            continue
        rows.append(row)

sel_rows = [x for x in rows if x[10] == "1"]
print("candidate file rows:", len(rows), "selected:", len(sel_rows))

tails = Counter(x[3][-2:] for x in sel_rows)
print("top tails:", tails.most_common(15))

print("\n-- new selections --")
new_tails = Counter()
new_de = 0
new_band = 0
for sid, t in SEL:
    L = tlen(t)
    de = t.count("的")
    band = 8 <= L <= 12
    tail = t[-2:]
    new_tails[tail] += 1
    new_de += 1 if de else 0
    new_band += 1 if band else 0
    prior = tails.get(tail, 0)
    flag = " TAIL-OVER" if prior + new_tails[tail] > 3 else ""
    print(f"{sid} len={L:2d} de={de} band={band} tail={tail} prior={prior}{flag} | {t}")

n = len(sel_rows) + len(SEL)
de_total = sum(1 for x in sel_rows if "的" in x[3]) + new_de
band_total = sum(1 for x in sel_rows if 8 <= tlen(x[3]) <= 12) + new_band
print(f"\ncumulative n={n} 的题={de_total} ({de_total/n:.1%}) 8-12={band_total} ({band_total/n:.1%})")

# duplicate check
seen = {}
dup = []
for x in sel_rows:
    seen[x[3]] = x[1]
for sid, t in SEL:
    if t in seen:
        dup.append((t, seen[t], sid))
    seen[t] = sid
print("dups:", dup if dup else "none")
