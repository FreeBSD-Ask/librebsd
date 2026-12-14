# -*- coding: utf-8 -*-
"""g11-dg1-b162 自检：V55 2.1-2.2 选中题 vs 累计 35 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b162"
SEL = [
    ("V55.2.1.1", "改写比例：二版覆盖的实际区间"),
    ("V55.2.1.2", "作者身份：三位作者的项目领导"),
    ("V55.2.1.3", "错位之处：发行日与版权"),
    ("V55.2.1.4", "章节编排：内核结构教材"),
    ("V55.2.1.5", "作者资历：文件系统实现"),
    ("V55.2.1.6", "双重用途：工程参考与研究导引"),
    ("V55.2.2.1", "著录核对：题名与出版社信息"),
    ("V55.2.2.2", "学科归属：黑客文化研究"),
    ("V55.2.2.3", "对象界划：相邻文献的边界"),
    ("V55.2.2.4", "履历时段：作者的学术轨迹"),
    ("V55.2.2.5", "连续性判断：两本专著之间"),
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
