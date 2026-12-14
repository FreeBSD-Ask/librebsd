# -*- coding: utf-8 -*-
"""g11-dg1-b169 自检：V55 5.3-5.4 选中题 vs 累计 107 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b169"
SEL = [
    ("V55.5.3.1", "规模压力：共同体规模扩张的负担"),
    ("V55.5.3.2", "门禁定位：维护者角色边界"),
    ("V55.5.3.3", "代际叙述：访谈中的世代差异"),
    ("V55.5.3.4", "取证边界：口述史料的限度"),
    ("V55.5.3.5", "更替过程：节目主持人的轮换"),
    ("V55.5.4.1", "效应衡量：多重提交者模型验证"),
    ("V55.5.4.2", "网络方法：候选人筛选的量化"),
    ("V55.5.4.3", "适用上限：代理指标的限度"),
    ("V55.5.4.4", "首例自述：规模研究的起点"),
    ("V55.5.4.5", "适用限度：对象移植的边界"),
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
