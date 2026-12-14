# -*- coding: utf-8 -*-
"""g11-dg1-b094 自检：V43 2.2-2.3 选中题 vs 累计 40 题（含 C8d/C8e 天花板）。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b094"
SEL = [
    ("V43.2.2.1", "构建封装：统一入口与两条路径"),
    ("V43.2.2.2", "工具链自举：不依赖宿主"),
    ("V43.2.2.3", "原生与交叉：分工与内核"),
    ("V43.2.2.4", "落点约定：宿主与目标的组合目录"),
    ("V43.2.2.5", "框架说明：会议论文载体"),
    ("V43.2.3.1", "pkgsrc 定位：集中式包管理"),
    ("V43.2.3.2", "构建目标：自由软件的配置便利"),
    ("V43.2.3.3", "跨平台自举：技术前提"),
    ("V43.2.3.4", "双轨发行：源码与二进制"),
    ("V43.2.3.5", "季度分支：可预期的发布节奏"),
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
