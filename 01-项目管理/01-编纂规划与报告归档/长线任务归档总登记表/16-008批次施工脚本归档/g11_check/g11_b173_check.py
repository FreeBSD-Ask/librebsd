# -*- coding: utf-8 -*-
"""g11-dg1-b173 自检：V55 7.3-7.4 选中题 vs 累计 148 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b173"
SEL = [
    ("V55.7.3.1", "起步时点：首年参与记录"),
    ("V55.7.3.2", "参与届数：连续记录整理"),
    ("V55.7.3.3", "名额流程：申请与审定的年度安排"),
    ("V55.7.3.4", "取证阻断：分支参与区间的空白"),
    ("V55.7.3.5", "记录空缺：第二管道参与的缺载"),
    ("V55.7.4.1", "披露义务：免税申报表的公开"),
    ("V55.7.4.2", "收支数字：年度三项的核心"),
    ("V55.7.4.3", "结构比例：收入来源的分布"),
    ("V55.7.4.4", "薪酬口径：高管报酬的披露"),
    ("V55.7.4.5", "账目分别：内部账与公开主证"),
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
