# -*- coding: utf-8 -*-
"""g11-dg1-b090 自检：V43 1.1-1.2 选中题 vs 累计 10 题（含 C8d/C8e 天花板）。"""
import csv
from collections import Counter

P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b090"
SEL = [
    ("V43.1.1.1", "质量优先：取向确立"),
    ("V43.1.1.2", "架构独立：工程条件"),
    ("V43.1.1.3", "分叉诱因：补丁积压与上游壁垒"),
    ("V43.1.1.4", "路线分化：与 FreeBSD 的分野"),
    ("V43.1.1.5", "质量主张：文本出处与代码互证"),
    ("V43.1.2.1", "单源码树：多平台承诺"),
    ("V43.1.2.2", "硬件覆盖：平台清单的实际广度"),
    ("V43.1.2.3", "可移植性当作工程能力"),
    ("V43.1.2.4", "口号落差：供给面成本"),
    ("V43.1.2.5", "口号流传：措辞在文本中定型"),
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
print("C8d ceiling <=60%:", "PASS" if dt/n <= 0.60 else "FAIL")
print("C8e ceiling <=60%:", "PASS" if bt/n <= 0.60 else "FAIL")
seen = {r[3]: r[1] for r in sel_prior}
print('dups:', [(t, seen[t], s) for s, t in SEL if t in seen] or 'none')
print('max 的 per title:', max([r[3].count('的') for r in sel_prior] + [t.count('的') for _, t in SEL]))
lens = [L(r[3]) for r in sel_prior] + [L(t) for _, t in SEL]
print('len range:', min(lens), '-', max(lens))
all_tails = tails + new
print('tails >3:', {k: v for k, v in all_tails.items() if v > 3} or 'none')
