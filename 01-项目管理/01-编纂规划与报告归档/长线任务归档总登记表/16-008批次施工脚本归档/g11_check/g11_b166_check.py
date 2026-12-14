# -*- coding: utf-8 -*-
"""g11-dg1-b166 自检：V55 4.1-4.2 选中题 vs 累计 77 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b166"
SEL = [
    ("V55.4.1.1", "载体地位：印刷刊时期分量"),
    ("V55.4.1.2", "转轨时点：数字化改造的节点"),
    ("V55.4.1.3", "终止时点：线上刊的停办"),
    ("V55.4.1.4", "两说并陈：改版时点分歧"),
    ("V55.4.1.5", "著录方式：刊号标识登记"),
    ("V55.4.2.1", "奖项页数：会议论文的荣誉"),
    ("V55.4.2.2", "兼容平台：网络映射实现的移植"),
    ("V55.4.2.3", "议程原型：会议议程中的方案"),
    ("V55.4.2.4", "统一命题：缓存共享的设想"),
    ("V55.4.2.5", "作者分布：跨系统原型的群体"),
    ("V55.4.2.6", "论文存取：会议开放获取机制"),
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
