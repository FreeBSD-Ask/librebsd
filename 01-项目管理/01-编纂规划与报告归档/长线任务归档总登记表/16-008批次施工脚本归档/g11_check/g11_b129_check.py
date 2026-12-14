# -*- coding: utf-8 -*-
"""g11-dg1-b129 自检：V46 1.1-1.2 选中题 vs 累计 20 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b129"
SEL = [
    ("V49.1.3.1", "轻量化路径：内核线程的实现"),
    ("V49.1.3.2", "投递约定：消息队列"),
    ("V49.1.3.3", "分派与回收：线程间消息"),
    ("V49.1.3.4", "消息驱动：阻塞与唤醒的形态"),
    ("V49.1.3.5", "性能边界：消息传递机制"),
    ("V49.1.4.1", "串行化单位：令牌机制的引入"),
    ("V49.1.4.2", "共享并置：软令牌与共享模式"),
    ("V49.1.4.3", "分层配合：自旋锁与令牌"),
    ("V49.1.4.4", "锁粒度细化：争用缓解"),
    ("V49.1.4.5", "验证负担：多处理器下的同步"),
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
