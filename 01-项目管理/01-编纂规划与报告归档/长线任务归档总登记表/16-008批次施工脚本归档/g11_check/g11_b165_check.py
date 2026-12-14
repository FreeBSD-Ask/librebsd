# -*- coding: utf-8 -*-
"""g11-dg1-b165 自检：V55 3.3-3.4 选中题 vs 累计 66 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b165"
SEL = [
    ("V55.3.3.1", "文体形式：季报转载的编排惯例"),
    ("V55.3.3.2", "条目计数：官方报告条目的统计"),
    ("V55.3.3.3", "规则变更：投稿期限调整的幅度"),
    ("V55.3.3.4", "检索入口：主题查找的实际方式"),
    ("V55.3.3.5", "署名格式：转载文本的标注"),
    ("V55.3.4.1", "并列呈现：预算与损益表"),
    ("V55.3.4.2", "身份声明：非营利的自我定位"),
    ("V55.3.4.3", "法人属性：境外基金会的归属"),
    ("V55.3.4.4", "叙述体例：活动清单的编排"),
    ("V55.3.4.5", "披露口径：募捐总额的公开"),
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
