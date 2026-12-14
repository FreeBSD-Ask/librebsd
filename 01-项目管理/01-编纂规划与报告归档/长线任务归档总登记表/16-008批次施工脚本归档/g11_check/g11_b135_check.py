# -*- coding: utf-8 -*-
"""g11-dg1-b135 自检：V46 1.1-1.2 选中题 vs 累计 80 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b135"
SEL = [
    ("V49.3.3.1", "增量传输：主从同步的协议"),
    ("V49.3.3.2", "单元划分：复制机制的层次结构"),
    ("V49.3.3.3", "同步状态：写入冲突的处理策略"),
    ("V49.3.3.4", "集群设想：复制机制的位置"),
    ("V49.3.3.5", "恢复路径：同步中断之后"),
    ("V49.3.4.1", "切换时点：默认文件系统"),
    ("V49.3.4.2", "部署范围：一代的存储"),
    ("V49.3.4.3", "瓶颈表现：性能测量的实际代价"),
    ("V49.3.4.4", "运维经验：系统使用的实际门槛"),
    ("V49.3.4.5", "输入清单：限制的后续"),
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
