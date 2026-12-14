# -*- coding: utf-8 -*-
"""g11-dg1-b140 自检：V49 5.3-5.4 选中题 vs 累计 130 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b140"
SEL = [
    ("V49.5.3.1", "引入时点：软件包体系的理由"),
    ("V49.5.3.2", "跨平台规范：包描述的约定"),
    ("V49.5.3.3", "适配层次：外部包体系的移植"),
    ("V49.5.3.4", "可获得范围：第三方包"),
    ("V49.5.3.5", "依赖风险：外部包体系的约束"),
    ("V49.5.4.1", "启动动因：移植树形成"),
    ("V49.5.4.2", "转向决策：从包体系到移植树"),
    ("V49.5.4.3", "组织结构：移植树的维护"),
    ("V49.5.4.4", "基础设施：构建流程的准备"),
    ("V49.5.4.5", "跟进节奏：形成期版本"),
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
