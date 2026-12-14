# -*- coding: utf-8 -*-
"""g11-dg1-b091 自检：V43 1.3-1.4 选中题 vs 累计 20 题（含 C8d/C8e 天花板）。"""
import csv
from collections import Counter

P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b091"
SEL = [
    ("V43.1.3.1", "MI/MD 分层：职责归属"),
    ("V43.1.3.2", "测试义务：至少一个移植验证"),
    ("V43.1.3.3", "分层收益：向重点移植倾斜"),
    ("V43.1.3.4", "分层裁决：二级移植的代价"),
    ("V43.1.3.5", "三层体系：架构与社区判据"),
    ("V43.1.4.1", "正确性优先：不成立即非正解"),
    ("V43.1.4.2", "桌面体验：能用即可的界线"),
    ("V43.1.4.3", "长期维护：避免程序膨胀"),
    ("V43.1.4.4", "发布取舍：不可用即剔除降级"),
    ("V43.1.4.5", "目标次序：质量先于可移植性"),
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
print("C8d ceiling:", "PASS" if dt/n <= 0.60 else "FAIL")
print("C8e ceiling:", "PASS" if bt/n <= 0.60 else "FAIL")
seen = {r[3]: r[1] for r in sel_prior}
print('dups:', [(t, seen[t], s) for s, t in SEL if t in seen] or 'none')
print('max de/title:', max([r[3].count('的') for r in sel_prior] + [t.count('的') for _, t in SEL]))
lens = [L(r[3]) for r in sel_prior] + [L(t) for _, t in SEL]
print('len range:', min(lens), '-', max(lens))
all_tails = tails + new
print('tails >3:', {k: v for k, v in all_tails.items() if v > 3} or 'none')
