# -*- coding: utf-8 -*-
"""g11-dg1-b100 自检：V43 4.3-4.4 选中题 vs 累计 95 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b100"
SEL = [
    ("V43.4.3.1", "董事会选举：程序先于人事"),
    ("V43.4.3.2", "章程宗旨：项目价值写入法人"),
    ("V43.4.3.3", "章程修正：活跃成员表决"),
    ("V43.4.3.4", "成员除籍：书面告知与答复期"),
    ("V43.4.3.5", "投票资格：以活跃定义为门槛"),
    ("V43.4.4.1", "七成五门槛：价值条款近乎刚性"),
    ("V43.4.4.2", "简单多数：程序条款更易调整"),
    ("V43.4.4.3", "表决告知：提前三十日与电子方式"),
    ("V43.4.4.4", "选举授权：章程细则另定"),
    ("V43.4.4.5", "任期轮替：最近当选年公开"),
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
