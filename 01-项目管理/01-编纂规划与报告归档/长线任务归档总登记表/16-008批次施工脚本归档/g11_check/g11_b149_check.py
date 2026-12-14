# -*- coding: utf-8 -*-
"""g11-dg1-b149 自检：V49 7.7-7.8 选中题 vs 累计 215 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b149"
SEL = [
    ("V49.7.7.1", "内核对照：用户态实验实现"),
    ("V49.7.7.2", "相似之处：微内核消息模型"),
    ("V49.7.7.3", "折衷之处：性能与隔离"),
    ("V49.7.7.4", "适用前提：比较框架的范围"),
    ("V49.7.7.5", "脉络定位：实验路线站位"),
    ("V49.7.8.1", "调试配置：内核工具的实际"),
    ("V49.7.8.2", "教学可行：课程用途的评估"),
    ("V49.7.8.3", "复用价值：实验平台的延续"),
    ("V49.7.8.4", "文本留存：调试经验的记录"),
    ("V49.7.8.5", "使用记录：教育与研究的实践"),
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
