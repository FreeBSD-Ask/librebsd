# -*- coding: utf-8 -*-
"""g11-dg1-b102 自检：V43 4.7-4.8 选中题 vs 累计 115 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b102"
SEL = [
    ("V43.4.7.1", "指南署名：作者归属与致谢记录"),
    ("V43.4.7.2", "作者名单：组内位置可核"),
    ("V43.4.7.3", "论文线索：包集合的旁证材料"),
    ("V43.4.7.4", "成员交集：发布工程"),
    ("V43.4.7.5", "跨组痕迹：人物身份的两处任职"),
    ("V43.4.8.1", "网页组成员：构成与轮替"),
    ("V43.4.8.2", "网页内容：更新与贡献方式"),
    ("V43.4.8.3", "反馈渠道：对外接口与转交路径"),
    ("V43.4.8.4", "跨组协作：角色重叠与分工边界"),
    ("V43.4.8.5", "开发者文档：公开取向与边界"),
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
