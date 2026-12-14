# -*- coding: utf-8 -*-
"""g11-dg1-b121 自检：V46 1.1-1.2 选中题 vs 累计 75 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V46-ch1.tsv"
BATCH = "g11-dg1-b121"
SEL = [
    ("V46.3.1.1", "共管形态：维护名单构成面"),
    ("V46.3.1.2", "世代分段：协议锚定依据考"),
    ("V46.3.1.3", "自立起点：可移植树的发端"),
    ("V46.3.1.4", "商业采用：维护留任张力"),
    ("V46.3.1.5", "交接记录：稀疏处的成因"),
    ("V46.3.2.1", "组件维护：早期树内的分工"),
    ("V46.3.2.2", "作者署名：字符串函数的归属"),
    ("V46.3.2.3", "手册页：作者栏的体例"),
    ("V46.3.2.4", "长时段：组件维护持续性考"),
    ("V46.3.2.5", "替换惯例：安全修补路径选择"),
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
