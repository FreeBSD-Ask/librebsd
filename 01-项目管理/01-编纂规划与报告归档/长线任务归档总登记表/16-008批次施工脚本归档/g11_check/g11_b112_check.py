# -*- coding: utf-8 -*-
"""g11-dg1-b112 自检：V43 5.7 + 6.1 选中题 vs 累计 215 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b112"
SEL = [
    ("V43.8.5.1", "通用性依赖：移植硬件的选择"),
    ("V43.8.5.2", "品类分布：平台构成的统计口径"),
    ("V43.8.5.3", "同架构二进制：共享件的做法"),
    ("V43.8.5.4", "端序分支：维护负担"),
    ("V43.8.5.5", "体量代价：移植清单"),
    ("V43.8.6.1", "自动化检查：覆盖面的宽窄之分"),
    ("V43.8.6.2", "双扫描器：质量维持的机制"),
    ("V43.8.6.3", "三组分工：安全事务的归口划分"),
    ("V43.8.6.4", "一致性主张：边界检验的方法"),
    ("V43.8.6.5", "规模压力：缓解手段"),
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
