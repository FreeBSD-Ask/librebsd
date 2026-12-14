# -*- coding: utf-8 -*-
"""g11-dg1-b146 自检：V49 7.1-7.2 选中题 vs 累计 185 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b146"
SEL = [
    ("V49.7.1.1", "引入阶段：外部虚拟机监视器的支持"),
    ("V49.7.1.2", "适配工作：半虚拟化改造"),
    ("V49.7.1.3", "资源投入：虚拟化路线的分量"),
    ("V49.7.1.4", "延续状况：虚拟化支持存续"),
    ("V49.7.1.5", "实际产出：虚拟化探索的成果"),
    ("V49.7.2.1", "移植来源：外部虚拟机监控的引入"),
    ("V49.7.2.2", "实现层次：虚拟机监控接口"),
    ("V49.7.2.3", "性能表现：硬件虚拟化的实测"),
    ("V49.7.2.4", "方案并置：两套虚拟化路径"),
    ("V49.7.2.5", "维护归属：移植部件的责任"),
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
