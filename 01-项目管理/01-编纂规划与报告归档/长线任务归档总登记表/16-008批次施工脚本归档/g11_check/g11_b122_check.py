# -*- coding: utf-8 -*-
"""g11-dg1-b122 自检：V46 1.1-1.2 选中题 vs 累计 85 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V46-ch1.tsv"
BATCH = "g11-dg1-b122"
SEL = [
    ("V46.3.3.1", "共同基座：消息传递接口"),
    ("V46.3.3.2", "并行推进：路由守护进程"),
    ("V46.3.3.3", "历史层累：接口配置工具的堆叠"),
    ("V46.3.3.4", "补丁成本：跨分支移植的代价"),
    ("V46.3.3.5", "轮换与留任：作者群的更替"),
    ("V46.3.4.1", "自建动机：时间服务的起点"),
    ("V46.3.4.2", "首次发布：路由守护进程的亮相"),
    ("V46.3.4.3", "跨分支采用：时间服务的扩散"),
    ("V46.3.4.4", "守护进程复用：权限分离的实现"),
    ("V46.3.4.5", "逐年补齐：路由能力的积累"),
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
