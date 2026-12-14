# -*- coding: utf-8 -*-
"""g11-dg1-b177 自检：V55 9.3-9.4 选中题 vs 累计 188 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b177"
SEL = [
    ("V55.9.3.1", "复核缺口：两书版次核对"),
    ("V55.9.3.2", "登记说明：专论缺位交代"),
    ("V55.9.3.3", "自我说明：官方白皮书的立场"),
    ("V55.9.3.4", "文体特征：参与者自述的写法"),
    ("V55.9.3.5", "取材分界：两类书写内容"),
    ("V55.9.4.1", "争议起点：实验干预缘起"),
    ("V55.9.4.2", "调查结论：知情同意程序"),
    ("V55.9.4.3", "样本计数：受访者规模的统计"),
    ("V55.9.4.4", "条文要点：平台准入指南"),
    ("V55.9.4.5", "咨询对象：伦理委员会的组成"),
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
