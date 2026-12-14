# -*- coding: utf-8 -*-
"""g11-dg1-b170 自检：V55 6.1-6.2 选中题 vs 累计 117 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b170"
SEL = [
    ("V55.6.1.1", "法人形式：创立登记的形态"),
    ("V55.6.1.2", "会址迁转：文献记载轨迹"),
    ("V55.6.1.3", "用途划分：资助研究方向"),
    ("V55.6.1.4", "资助项目：会议与作坊的清单"),
    ("V55.6.1.5", "委托项目：首个委托立项"),
    ("V55.6.2.1", "注册地：法人章程的记载"),
    ("V55.6.2.2", "选举程序：董事会的产生方式"),
    ("V55.6.2.3", "执行委员会：设立的依据与权责"),
    ("V55.6.2.4", "年度序列：财务报告的发布节奏"),
    ("V55.6.2.5", "筹款渠道：募捐资金的来源"),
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
