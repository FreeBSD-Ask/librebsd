# -*- coding: utf-8 -*-
"""g11-dg1-b164 自检：V55 3.1-3.2 选中题 vs 累计 56 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b164"
SEL = [
    ("V55.3.1.1", "成员构成：编委会实际班子"),
    ("V55.3.1.2", "选题排期：年度内容计划编排"),
    ("V55.3.1.3", "发行转向：免费订阅制确立"),
    ("V55.3.1.4", "登记信息：出版方与首期时点"),
    ("V55.3.1.5", "机构来源：顾问名单构成"),
    ("V55.3.2.1", "条目形态：栏目档案组织"),
    ("V55.3.2.2", "报道结构：以版本发布为主体"),
    ("V55.3.2.3", "选题取向：文件系统预览"),
    ("V55.3.2.4", "报道口径：平台能力表述"),
    ("V55.3.2.5", "报道分布：分支版本的覆盖"),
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
