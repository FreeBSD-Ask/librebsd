# -*- coding: utf-8 -*-
"""g11-dg1-b118 自检：V46 1.1-1.2 选中题 vs 累计 50 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V46-ch1.tsv"
BATCH = "g11-dg1-b118"
SEL = [
    ("V46.2.2.1", "实现替换：旧版协议退场"),
    ("V46.2.2.2", "单体整合：新协议并入主线之路"),
    ("V46.2.2.3", "服务端：文件传输子系统的落地"),
    ("V46.2.2.4", "复核分工：协议改动的把关环节"),
    ("V46.2.2.5", "署名延续：维护者的版本线记录"),
    ("V46.2.3.1", "可移植分支：发端与动因"),
    ("V46.2.3.2", "线路切分：核心线与移植线"),
    ("V46.2.3.3", "客户端工具：补位的范围"),
    ("V46.2.3.4", "规模限定：开发团队编制"),
    ("V46.2.3.5", "代际迁移：密钥算法的更替"),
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
