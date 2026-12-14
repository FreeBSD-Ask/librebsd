# -*- coding: utf-8 -*-
"""g11-dg1-b126 自检：V46 1.1-1.2 选中题 vs 累计 125 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V46-ch1.tsv"
BATCH = "g11-dg1-b126"
SEL = [
    ("V46.5.2.1", "封闭现状：厂商文档的可获得性"),
    ("V46.5.2.2", "取舍争论：二进制对象"),
    ("V46.5.2.3", "分层处理：固件许可证的取舍"),
    ("V46.5.2.4", "厂商名单：文档缺失者"),
    ("V46.5.2.5", "替代路径：开放文档的补位"),
    ("V46.5.3.1", "成文化：列表规则确立的经过"),
    ("V46.5.3.2", "处置链：审核与退回"),
    ("V46.5.3.3", "分层处理：争执记录"),
    ("V46.5.3.4", "维持机制：议题边界的守护"),
    ("V46.5.3.5", "取证限度：摩擦事件"),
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
