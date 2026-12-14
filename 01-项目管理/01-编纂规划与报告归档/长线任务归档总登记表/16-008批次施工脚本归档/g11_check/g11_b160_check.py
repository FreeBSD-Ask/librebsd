# -*- coding: utf-8 -*-
"""g11-dg1-b160 自检：V55 1.1-1.2 选中题 vs 累计 12 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b160"
SEL = [
    ("V55.1.1.1", "作者结构：剑桥与研究中心"),
    ("V55.1.1.2", "版本迭代：报告与指令集规范"),
    ("V55.1.1.3", "共同设计：能力与软硬协同"),
    ("V55.1.1.4", "论证作用：形式化验证的长期"),
    ("V55.1.1.5", "软件栈改写：能力系统的范围"),
    ("V55.1.1.6", "架构扩展：论文群与实验平台"),
    ("V55.1.2.1", "条目体例：季度报告的项目"),
    ("V55.1.2.2", "人力记述：雇员与外协人员"),
    ("V55.1.2.3", "季度统计：项目与提交"),
    ("V55.1.2.4", "分布态势：提交中的赞助标识"),
    ("V55.1.2.5", "公开范围：预算摘要与损益"),
    ("V55.1.2.6", "披露深度：单一项目的预算"),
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
