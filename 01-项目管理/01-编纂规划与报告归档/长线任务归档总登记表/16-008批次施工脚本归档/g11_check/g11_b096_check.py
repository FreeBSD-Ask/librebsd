# -*- coding: utf-8 -*-
"""g11-dg1-b096 自检：V43 3.1-3.2 选中题 vs 累计 60 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b096"
SEL = [
    ("V43.3.1.1", "互联网前提：名称与组织同源"),
    ("V43.3.1.2", "邮件协作：早于命名的起点"),
    ("V43.3.1.3", "Net 取名：协作条件致意"),
    ("V43.3.1.4", "BSD 字样：血缘公开承认"),
    ("V43.3.1.5", "四人创建：署名次序"),
    ("V43.3.2.1", "4.4BSD-Lite2：名义与实质源头"),
    ("V43.3.2.2", "386BSD 首移植：起点承接"),
    ("V43.3.2.3", "伯克利工具：可点算的遗产"),
    ("V43.3.2.4", "开发传统：持续继承"),
    ("V43.3.2.5", "基础迁移：血缘不断更新"),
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
print('len range:', min([L(r[3]) for r in sel_prior]+[L(t) for _,t in SEL]), '-', max([L(r[3]) for r in sel_prior]+[L(t) for _,t in SEL]))
print('tails >3:', {k:v for k,v in (tails+new).items() if v>3} or 'none')
