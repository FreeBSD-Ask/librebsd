# -*- coding: utf-8 -*-
"""g11-dg1-b171 自检：V55 6.3-6.4 选中题 vs 累计 128 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b171"
SEL = [
    ("V55.6.3.1", "资助来源：剑桥项目经费构成"),
    ("V55.6.3.2", "硬件平台：企业合作硬件配置"),
    ("V55.6.3.3", "回流路径：成果进入产品线"),
    ("V55.6.3.4", "赞助维护：企业资助维护"),
    ("V55.6.3.5", "联合赞助：存储厂商参与"),
    ("V55.6.3.6", "机构角色：日本非营利的定位"),
    ("V55.6.4.1", "首届地点：欧洲会议早期会址"),
    ("V55.6.4.2", "主办场地：北美会议的会址"),
    ("V55.6.4.3", "主席所属：亚洲会议的机构"),
    ("V55.6.4.4", "所属缺载：程序委员会名单"),
    ("V55.6.4.5", "上位机构：三线会议的缺位"),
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
