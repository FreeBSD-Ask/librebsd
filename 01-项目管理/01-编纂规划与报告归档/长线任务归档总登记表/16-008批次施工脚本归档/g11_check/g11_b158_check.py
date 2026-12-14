# -*- coding: utf-8 -*-
"""g11-dg1-b158 自检：V49 9.5-9.6 选中题 vs 累计 305 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b158"
SEL = [
    ("V49.9.5.1", "发布制品：系统快照的实际用法"),
    ("V49.9.5.2", "制品绑定：快照与构建的关联"),
    ("V49.9.5.3", "工程价值：快照回滚的能力"),
    ("V49.9.5.4", "运维成本：快照管理的开销"),
    ("V49.9.5.5", "推广条件：制品化的门槛"),
    ("V49.9.6.1", "组织办法：回归测试的实际实施"),
    ("V49.9.6.2", "自动化步骤：构建验证的流程"),
    ("V49.9.6.3", "测试覆盖：硬件兼容的广度"),
    ("V49.9.6.4", "资源配比：验证人力与时间的分配"),
    ("V49.9.6.5", "成效评估：测试实践结果"),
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
