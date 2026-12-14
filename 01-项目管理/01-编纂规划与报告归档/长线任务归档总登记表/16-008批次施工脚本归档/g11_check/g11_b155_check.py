# -*- coding: utf-8 -*-
"""g11-dg1-b155 自检：V49 8.7-8.8 选中题 vs 累计 275 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b155"
SEL = [
    ("V49.8.7.1", "响应次序：安全公告处置顺序"),
    ("V49.8.7.2", "修复约束：漏洞处置的人力"),
    ("V49.8.7.3", "做法比对：安全实践与通行规范的差异"),
    ("V49.8.7.4", "优先级排序：资源约束的次第"),
    ("V49.8.7.5", "可见成果：安全工程产出"),
    ("V49.8.8.1", "早期节点：两个首发版本的间隔"),
    ("V49.8.8.2", "世代间隔：中期版本节律"),
    ("V49.8.8.3", "节奏间距：两代系列的对照"),
    ("V49.8.8.4", "收尾版本：最新系列收束的尾声"),
    ("V49.8.8.5", "补丁版本：相对于主版本"),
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
