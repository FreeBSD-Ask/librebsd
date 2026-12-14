# -*- coding: utf-8 -*-
"""g11-dg1-b128 自检：V46 1.1-1.2 选中题 vs 累计 10 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b128"
SEL = [
    ("V49.1.1.1", "调度与锁：分叉前的内核基础"),
    ("V49.1.1.2", "扩展压力：多处理器时代的前夜"),
    ("V49.1.1.3", "公开批评：内核路线分歧"),
    ("V49.1.1.4", "分叉决策：技术理由与人事摩擦"),
    ("V49.1.1.5", "物质起点：代码库的继承"),
    ("V49.1.2.1", "设计目标：轻量线程的取舍原则"),
    ("V49.1.2.2", "内核栈压缩：轻量线程代价"),
    ("V49.1.2.3", "消息传递：优于共享内存之证"),
    ("V49.1.2.4", "响应延迟：单核扩展权衡"),
    ("V49.1.2.5", "线程模型：两套实现间差异"),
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
