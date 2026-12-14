# -*- coding: utf-8 -*-
"""g11-dg1-b099 自检：V43 4.1-4.2 选中题 vs 累计 85 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b099"
SEL = [
    ("V43.4.1.1", "创始成员：投入时长与角色自述"),
    ("V43.4.1.2", "贡献者分组：开发者与核心组"),
    ("V43.4.1.3", "前期遗产：伯克利血缘致谢"),
    ("V43.4.1.4", "隐性贡献：组籍之外的持续投入"),
    ("V43.4.1.5", "集体语气：与名单对读的自述"),
    ("V43.4.2.1", "技术管理：职能以技术为限"),
    ("V43.4.2.2", "方向设定：项目议程的集体职责"),
    ("V43.4.2.3", "核心名单：构成可逐年核对"),
    ("V43.4.2.4", "分层裁定：用户输入与组织授权"),
    ("V43.4.2.5", "委员会：董事会设立的授权来源"),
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
