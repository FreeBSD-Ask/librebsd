# -*- coding: utf-8 -*-
"""g11-dg1-b104 自检：V43 5.3-5.4 选中题 vs 累计 135 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b104"
SEL = [
    ("V43.5.3.1", "外部扩散：条款症结所在"),
    ("V43.5.3.2", "雇主门槛：外部采用前置条件"),
    ("V43.5.3.3", "使用踪迹：自愿登记的具体做法"),
    ("V43.5.3.4", "镜像跟进：上游删改如何同步"),
    ("V43.5.3.5", "三条款代码：兼容保留"),
    ("V43.5.4.1", "二条款转向：表决年份"),
    ("V43.5.4.2", "推荐许可：各方的统一步调"),
    ("V43.5.4.3", "存量代码：批量改写"),
    ("V43.5.4.4", "背书条款：弃用理由"),
    ("V43.5.4.5", "新许可：优先适用范围"),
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
