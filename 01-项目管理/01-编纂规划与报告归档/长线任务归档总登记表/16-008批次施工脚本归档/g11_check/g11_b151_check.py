# -*- coding: utf-8 -*-
"""g11-dg1-b151 自检：V49 3.7-3.8（补批） 选中题 vs 累计 235 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b151"
SEL = [
    ("V49.3.7.1", "结构对照：三者元数据的比较"),
    ("V49.3.7.2", "校验自愈：能力上的差异"),
    ("V49.3.7.3", "快照语义：三方异同"),
    ("V49.3.7.4", "可维护性：复杂度与权衡"),
    ("V49.3.7.5", "比较结论：对照路线的实际意义"),
    ("V49.3.8.1", "技术沉积：两代文件系统的遗产"),
    ("V49.3.8.2", "后继引用：后续项目采用"),
    ("V49.3.8.3", "理念扩散：历史保留的传播"),
    ("V49.3.8.4", "史料限度：遗产评价的可行幅度"),
    ("V49.3.8.5", "分工所在：编年与设计史的衔接"),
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
