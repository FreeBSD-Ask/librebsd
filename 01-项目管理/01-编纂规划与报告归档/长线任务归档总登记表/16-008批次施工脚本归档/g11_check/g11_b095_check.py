# -*- coding: utf-8 -*-
"""g11-dg1-b095 自检：V43 2.4-2.5 选中题 vs 累计 50 题（第 2 章收官）。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b095"
SEL = [
    ("V43.2.4.1", "SMP 落地：长期目标与逐次推进"),
    ("V43.2.4.2", "线程调度：能力与内核绑定"),
    ("V43.2.4.3", "i386 的 SMP：与电源管理同步"),
    ("V43.2.4.4", "新移植的多核：自始支持"),
    ("V43.2.4.5", "SPARC 跟进：多核齐头并进"),
    ("V43.2.5.1", "部分实现：开发者拒收半成品"),
    ("V43.2.5.2", "质量表述：良好系统的基础"),
    ("V43.2.5.3", "特性优先：反面案例对照"),
    ("V43.2.5.4", "树内代码：多方累积的质量混杂"),
    ("V43.2.5.5", "风格工具：非权威与自我校正"),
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
