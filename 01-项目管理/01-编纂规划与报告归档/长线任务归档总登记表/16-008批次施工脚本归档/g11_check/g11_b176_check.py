# -*- coding: utf-8 -*-
"""g11-dg1-b176 自检：V55 9.1-9.2 选中题 vs 累计 178 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b176"
SEL = [
    ("V55.9.1.1", "分期依据：教材版本的实际选取"),
    ("V55.9.1.2", "时段刻度：内核覆盖分段"),
    ("V55.9.1.3", "占比估算：发行版本的实际分量"),
    ("V55.9.1.4", "通行说法：对象四分沿袭"),
    ("V55.9.1.5", "取证约束：当代一词界定"),
    ("V55.9.2.1", "命名丧失：诉讼之后改名的过程"),
    ("V55.9.2.2", "持久影响：诉讼阴影延续"),
    ("V55.9.2.3", "分期自述：开发者本人的划分"),
    ("V55.9.2.4", "许可条款：自由再分发的条件"),
    ("V55.9.2.5", "研究稀少：独立学术成果的稀缺"),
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
