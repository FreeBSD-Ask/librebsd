# -*- coding: utf-8 -*-
"""g11-dg1-b168 自检：V55 5.1-5.2 选中题 vs 累计 97 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b168"
SEL = [
    ("V55.5.1.1", "载体更替：访谈两代形态"),
    ("V55.5.1.2", "检索结果：口述史目录的收录"),
    ("V55.5.1.3", "议题跨度：访谈覆盖范围"),
    ("V55.5.1.4", "栏目构成：播客节目编排"),
    ("V55.5.1.5", "回溯起点：开发者访谈的源头"),
    ("V55.5.2.1", "入职时点：首任雇员的记录"),
    ("V55.5.2.2", "身份登记：创始成员记载"),
    ("V55.5.2.3", "过渡阶段：志愿董事会的定位"),
    ("V55.5.2.4", "持续任期：执行董事的年限"),
    ("V55.5.2.5", "分工序列：技术职员编制的分布"),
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
