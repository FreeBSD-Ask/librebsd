# -*- coding: utf-8 -*-
"""g11-dg1-b101 自检：V43 4.5-4.6 选中题 vs 累计 105 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b101"
SEL = [
    ("V43.4.5.1", "专项组名单：权限与职能对应"),
    ("V43.4.5.2", "包管理组：pkgsrc 事务"),
    ("V43.4.5.3", "发布工程组：项目内的常设职能"),
    ("V43.4.5.4", "稳定分支：维护分工制度化"),
    ("V43.4.5.5", "安全组：少数成员承担"),
    ("V43.4.6.1", "治理决议：档案化的书面轨迹"),
    ("V43.4.6.2", "委员会解散：日期与文号留痕"),
    ("V43.4.6.3", "核心组设立：决议可回溯"),
    ("V43.4.6.4", "通信委员会：先修订再解散"),
    ("V43.4.6.5", "包管理指导：决议成立条目"),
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
