# -*- coding: utf-8 -*-
"""g11-dg1-b097 自检：V43 3.3-3.4 选中题 vs 累计 70 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b097"
SEL = [
    ("V43.3.3.1", "主版本序号：发布计数口径"),
    ("V43.3.3.2", "点版本归并：系列的归属优先"),
    ("V43.3.3.3", "1.0 起点：平台清单与发行记录"),
    ("V43.3.3.4", "基线标注：4.4BSD Lite 与二版"),
    ("V43.3.3.5", "变更清单：CHANGES 的随版解释"),
    ("V43.3.4.1", "公告套语：敬请宣布的固定句式"),
    ("V43.3.4.2", "候选递次：编号与公开刻度"),
    ("V43.3.4.3", "审核转投：邮件组的中介角色"),
    ("V43.3.4.4", "二进制清单：架构与待完成移植"),
    ("V43.3.4.5", "全球镜像：公告的固定附项"),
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
