# -*- coding: utf-8 -*-
"""g11-dg1-b089 自检：17.5 选中题 vs 累计 795 题（V37 全量）风格判据（幂等）。"""
import csv
from collections import Counter

P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
BATCH = "g11-dg1-b089"
SEL = [
    ("V37.17.5.1", "散见归档：关键词与时间"),
    ("V37.17.5.2", "跨列表讨论：来源与语境"),
    ("V37.17.5.3", "问答线程：提问、回复与结论"),
    ("V37.17.5.4", "残片辨识：引用链与日期"),
    ("V37.17.5.5", "邮件编目：字段与索引"),
]
L = lambda t: sum(1 for c in t if not c.isspace())
rows = [r for r in csv.reader(open(P, encoding='utf-8'), delimiter='\t') if len(r) >= 13][1:]
prior = [r for r in rows if r[12] != BATCH]
latest = {}
for r in prior:
    if r[10] == '1':
        latest[r[1]] = r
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
seen = {r[3]: r[1] for r in sel_prior}
print('dups:', [(t, seen[t], s) for s, t in SEL if t in seen] or 'none')
print('max 的 per title:', max([r[3].count('的') for r in sel_prior] + [t.count('的') for _, t in SEL]))
lens = [L(r[3]) for r in sel_prior] + [L(t) for _, t in SEL]
print('len range:', min(lens), '-', max(lens))
all_tails = tails + new
print('tails >3:', {k: v for k, v in all_tails.items() if v > 3} or 'none')
