# -*- coding: utf-8 -*-
"""g11-dg1-b167 自检：V55 4.3-4.4 选中题 vs 累计 87 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b167"
SEL = [
    ("V55.4.3.1", "比较篇目：同期内核研究构成"),
    ("V55.4.3.2", "内核分野：单片与微内核之争"),
    ("V55.4.3.3", "地域所属：作者机构地域"),
    ("V55.4.3.4", "教材来源：引用文献来源"),
    ("V55.4.3.5", "取证边界：专题刊物的范围"),
    ("V55.4.4.1", "取证空白：中文专题库缺口"),
    ("V55.4.4.2", "提交时点：预印本的议题"),
    ("V55.4.4.3", "核验余地：预印本对象的确认"),
    ("V55.4.4.4", "流传路径：中文译本的传播"),
    ("V55.4.4.5", "回溯著录：开源文集的可查"),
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
