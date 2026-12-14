# -*- coding: utf-8 -*-
"""g11-dg1-b144 自检：V49 6.3-6.4 选中题 vs 累计 165 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b144"
SEL = [
    ("V49.6.3.1", "驱动覆盖：存储控制器支持范围"),
    ("V49.6.3.2", "适配现状：存储接口与阵列"),
    ("V49.6.3.3", "配合方式：存储栈与版本化存储"),
    ("V49.6.3.4", "跟进速度：新接口标准的落地"),
    ("V49.6.3.5", "取舍依据：支持范围的分寸"),
    ("V49.6.4.1", "移植路线：图形子系统的转向"),
    ("V49.6.4.2", "复用代价：外部图形码的引入"),
    ("V49.6.4.3", "代际覆盖：图形芯片支持的跨度"),
    ("V49.6.4.4", "启用条件：硬件加速前提"),
    ("V49.6.4.5", "清理处置：旧驱动去留"),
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
