# -*- coding: utf-8 -*-
"""g11-dg1-b115 自检：V46 1.1-1.2 选中题 vs 累计 20 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V46-ch1.tsv"
BATCH = "g11-dg1-b115"
SEL = [
    ("V46.1.3.1", "决断留痕：邮件文本所载之处"),
    ("V46.1.3.2", "审计范围：建制之初的声明"),
    ("V46.1.3.3", "发布节律：半年一版"),
    ("V46.1.3.4", "安全优先：自我定位的公开表述"),
    ("V46.1.3.5", "裁决依据：技术异议的优劣"),
    ("V46.1.4.1", "资助中断：反战言论的前后时序"),
    ("V46.1.4.2", "替代解释：资助中断的另说"),
    ("V46.1.4.3", "披露立场：外部争议缘起"),
    ("V46.1.4.4", "许可立场：公开辩论的争点所在"),
    ("V46.1.4.5", "两极记录：热爱与指摘之间"),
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
