# -*- coding: utf-8 -*-
"""g11-dg1-b172 自检：V55 7.1-7.2 选中题 vs 累计 138 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b172"
SEL = [
    ("V55.7.1.1", "金额分层：赞助档位级差划分"),
    ("V55.7.1.2", "权益构成：档位权益配置"),
    ("V55.7.1.3", "名称变动：档位称谓历年沿革"),
    ("V55.7.1.4", "衔接机制：赞助与项目的对接"),
    ("V55.7.1.5", "对接安排：企业伙伴的联络人"),
    ("V55.7.2.1", "决策权属：关键事项的安排"),
    ("V55.7.2.2", "治理协议：资助方的书面约定"),
    ("V55.7.2.3", "评价分歧：公私资助之争"),
    ("V55.7.2.4", "三重动机：公共资助缘由"),
    ("V55.7.2.5", "对象限度：个案移植的尺度"),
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
