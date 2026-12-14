# -*- coding: utf-8 -*-
"""g11-dg1-b154 自检：V49 8.5-8.6 选中题 vs 累计 265 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b154"
SEL = [
    ("V49.8.5.1", "平衡所在：实验与稳定两端"),
    ("V49.8.5.2", "人手约束：路线可支配资源"),
    ("V49.8.5.3", "接续机制：长期维护的编制"),
    ("V49.8.5.4", "沉淀形态：实验成果的去向"),
    ("V49.8.5.5", "取舍实例：维护压力下的抉择"),
    ("V49.8.6.1", "演进分期：二十余年四阶段"),
    ("V49.8.6.2", "评估口径：技术成就的分量"),
    ("V49.8.6.3", "未竟清单：事项的完整罗列"),
    ("V49.8.6.4", "分工方式：评价与编年的配合"),
    ("V49.8.6.5", "史料支撑：总体评价依据"),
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
