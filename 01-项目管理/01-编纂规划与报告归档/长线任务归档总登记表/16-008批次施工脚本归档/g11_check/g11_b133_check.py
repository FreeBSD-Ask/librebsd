# -*- coding: utf-8 -*-
"""g11-dg1-b133 自检：V46 1.1-1.2 选中题 vs 累计 60 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b133"
SEL = [
    ("V49.2.5.1", "负载均衡：多核下的分配节奏"),
    ("V49.2.5.2", "选择逻辑：用户线程调度的依据"),
    ("V49.2.5.3", "缓存亲和：处理器局部性"),
    ("V49.2.5.4", "延迟调参：调度实测数据"),
    ("V49.2.5.5", "收益边界：多核优化的"),
    ("V49.2.6.1", "落地范围：节点感知调度"),
    ("V49.2.6.2", "限度实现：内存局部策略"),
    ("V49.2.6.3", "技术障碍：未落地提案的阻碍"),
    ("V49.2.6.4", "硬件可得：节点支持"),
    ("V49.2.6.5", "路线影响：提案搁置"),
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
