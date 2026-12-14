# -*- coding: utf-8 -*-
"""g11-dg1-b148 自检：V49 7.5-7.6 选中题 vs 累计 205 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b148"
SEL = [
    ("V49.7.5.1", "平台定位：服务器与实验用途"),
    ("V49.7.5.2", "桌面支撑：实际可用的程度"),
    ("V49.7.5.3", "官方表述：定位陈述措辞"),
    ("V49.7.5.4", "差异所在：与通用发行版的分野"),
    ("V49.7.5.5", "收缩脉络：定位收缩的历史过程"),
    ("V49.7.6.1", "架构设想：虚拟内核设计"),
    ("V49.7.6.2", "启动步骤：用户态内核的加载"),
    ("V49.7.6.3", "调试便利：虚拟内核的观察"),
    ("V49.7.6.4", "退出原因：虚拟内核路线的终点"),
    ("V49.7.6.5", "代码留存：退出后代码的处置"),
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
