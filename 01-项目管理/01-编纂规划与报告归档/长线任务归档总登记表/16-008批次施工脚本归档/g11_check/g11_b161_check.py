# -*- coding: utf-8 -*-
"""g11-dg1-b161 自检：V55 1.3-1.4 选中题 vs 累计 24 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b161"
SEL = [
    ("V55.1.3.1", "时差缘起：欧洲线早于北美"),
    ("V55.1.3.2", "参会规模：首届年会的实际人数"),
    ("V55.1.3.3", "命名归属：会议机构身份"),
    ("V55.1.3.4", "宗旨表述：办会文本的字面"),
    ("V55.1.3.5", "合办关系：开发者峰会的共办机构"),
    ("V55.1.3.6", "技术取向：会议定位的明确选择"),
    ("V55.1.4.1", "引擎首检：静态分析系统"),
    ("V55.1.4.2", "两义之辨：比例口径的双重含义"),
    ("V55.1.4.3", "公开口径：缺陷密度的量化方式"),
    ("V55.1.4.4", "模型位置：能力流程中的环节"),
    ("V55.1.4.5", "收录去向：会议论文的归属"),
    ("V55.1.4.6", "委托形态：审计报告的委托关系"),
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
