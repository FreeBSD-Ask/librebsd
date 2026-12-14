# -*- coding: utf-8 -*-
"""g11-dg1-b141 自检：V49 5.5-5.6 选中题 vs 累计 140 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b141"
SEL = [
    ("V49.5.5.1", "同步渠道：两套移植树的对接"),
    ("V49.5.5.2", "差异管理：补丁集维护"),
    ("V49.5.5.3", "版本错位：两套移植树的节奏"),
    ("V49.5.5.4", "吸收流程：上游变更的处理"),
    ("V49.5.5.5", "维护责任：依赖关系划分"),
    ("V49.5.6.1", "接入过程：二进制包管理"),
    ("V49.5.6.2", "信任链条：仓库签名的约定"),
    ("V49.5.6.3", "元数据字段：包格式的设计"),
    ("V49.5.6.4", "交付体系：用户侧的实际影响"),
    ("V49.5.6.5", "演进走向：包管理后续"),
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
