# -*- coding: utf-8 -*-
"""g11-dg1-b163 自检：V55 2.3-2.4 选中题 vs 累计 46 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b163"
SEL = [
    ("V55.2.3.1", "承接关系：前身报告到专著的转化"),
    ("V55.2.3.2", "引文缺口：无偿维护判断的出处"),
    ("V55.2.3.3", "归属之辨：资助形式列举的取舍"),
    ("V55.2.3.4", "取回阻断：作者任职自述"),
    ("V55.2.3.5", "实取缺口：出版方页面"),
    ("V55.2.4.1", "篇幅构成：第三版的出版"),
    ("V55.2.4.2", "读者定位：系统管理者的取向"),
    ("V55.2.4.3", "系列构成：作者同类著作"),
    ("V55.2.4.4", "写法取向：服务交付的实际环节"),
    ("V55.2.4.5", "覆盖清单：运维章节"),
    ("V55.2.4.6", "书目一侧：第二版的著录"),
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
