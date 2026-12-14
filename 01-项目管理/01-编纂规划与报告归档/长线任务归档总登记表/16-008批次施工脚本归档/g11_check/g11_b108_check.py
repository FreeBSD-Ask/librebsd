# -*- coding: utf-8 -*-
"""g11-dg1-b108 自检：V43 5.7 + 6.1 选中题 vs 累计 175 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b108"
SEL = [
    ("V43.6.4.1", "降级阈值：半年失修的时间界线"),
    ("V43.6.4.2", "清退规则：修复期限的算法"),
    ("V43.6.4.3", "降级通知：收件人约定"),
    ("V43.6.4.4", "连带负担：内核与工具链的耦合"),
    ("V43.6.4.5", "鼓励条款：顺手维护的余地"),
    ("V43.6.5.1", "变更摘要：公开留存的渠道"),
    ("V43.6.5.2", "订阅渠道：逐条变更的推送"),
    ("V43.6.5.3", "格式并行：信息分发的路径"),
    ("V43.6.5.4", "面向新手：形象的自我设定"),
    ("V43.6.5.5", "稳定印象：正式发行的分量"),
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
