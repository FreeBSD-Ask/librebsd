# -*- coding: utf-8 -*-
"""g11-dg1-b143 自检：V49 6.1-6.2 选中题 vs 累计 155 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b143"
SEL = [
    ("V49.6.1.1", "继承基线：网络协议栈的起点"),
    ("V49.6.1.2", "本地改动：协议实现的具体调整"),
    ("V49.6.1.3", "锁模型适配：网络协议栈的对接"),
    ("V49.6.1.4", "调优记录：网络性能数据"),
    ("V49.6.1.5", "长期维护：继承栈的策略"),
    ("V49.6.2.1", "移植路径：驱动来源的逐一梳理"),
    ("V49.6.2.2", "适配成本：内核接口分叉的负担"),
    ("V49.6.2.3", "引入用途：内核任务队列机制"),
    ("V49.6.2.4", "驱动同步：无线与总线网络"),
    ("V49.6.2.5", "版本滞后：驱动体系整体状态"),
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
