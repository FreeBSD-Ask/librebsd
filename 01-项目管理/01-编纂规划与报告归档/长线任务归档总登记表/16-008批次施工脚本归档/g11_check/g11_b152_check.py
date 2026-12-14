# -*- coding: utf-8 -*-
"""g11-dg1-b152 自检：V49 8.1-8.2 选中题 vs 累计 245 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b152"
SEL = [
    ("V49.8.1.1", "合法性论辩：分叉公开争论"),
    ("V49.8.1.2", "共同体异议：外部内核界的回应"),
    ("V49.8.1.3", "回应手段：代码成果的分量"),
    ("V49.8.1.4", "横向比较：另一次分裂的路径"),
    ("V49.8.1.5", "确立标志：独立路线起点"),
    ("V49.8.2.1", "当代回声：消息传递设计"),
    ("V49.8.2.2", "再评价：内核对象的抽象"),
    ("V49.8.2.3", "架构对照：与通行内核的分野"),
    ("V49.8.2.4", "接受程度：技术主张的处境"),
    ("V49.8.2.5", "史料依据：设计主张支撑"),
]
L = lambda t: sum(1 for c in t if not c.isspace())
rows = [r for r in csv.reader(open(P, encoding='utf-8'), delimiter='\t') if len(r) >= 13][1:]
prior = [r for r in rows if r[12] != BATCH]
latest = {}
for r in prior:
    if r[10] == '1': latest[r[1]] = r
sel_prior = list(latest.values())
tails = Counter(''.join(r[3].split())[-2:] for r in sel_prior)
new = Counter(); de = band = 0
for sid, t in SEL:
    l = L(t); d = t.count('的'); b = 8 <= l <= 12; tl = ''.join(t.split())[-2:]
    new[tl] += 1; de += 1 if d else 0; band += 1 if b else 0
    flag = ' TAIL-OVER' if tails.get(tl, 0) + new[tl] > 3 else ''
    print(f"{sid} len={l:2d} de={d} band={b} tail={tl} prior={tails.get(tl,0)}{flag} | {t}")
n = len(sel_prior) + len(SEL)
dt = sum(1 for r in sel_prior if '的' in r[3]) + de
bt = sum(1 for r in sel_prior if 8 <= L(r[3]) <= 12) + band
print(f"cum n={n} de={dt}({dt/n:.1%}) band={bt}({bt/n:.1%})")
print("C8d:", "PASS" if dt/n<=0.60 else "FAIL", "| C8e:", "PASS" if bt/n<=0.60 else "FAIL")
seen = {r[3]: r[1] for r in sel_prior}
print('dups:', [(t, seen[t], s) for s, t in SEL if t in seen] or 'none')
print('max de/title:', max([r[3].count('的') for r in sel_prior]+[t.count('的') for _,t in SEL]))
print('tails >3:', {k:v for k,v in (tails+new).items() if v>3} or 'none')
