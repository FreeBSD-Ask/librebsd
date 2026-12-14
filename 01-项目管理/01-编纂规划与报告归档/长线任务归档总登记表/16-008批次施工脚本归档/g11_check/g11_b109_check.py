# -*- coding: utf-8 -*-
"""g11-dg1-b109 自检：V43 5.7 + 6.1 选中题 vs 累计 185 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b109"
SEL = [
    ("V43.7.1.1", "吉祥物命名：流传中的误会"),
    ("V43.7.1.2", "自我定位：无名者的公开声明"),
    ("V43.7.1.3", "别名使用：口语化称呼的场合"),
    ("V43.7.1.4", "追问来源：常见问法有哪几种"),
    ("V43.7.1.5", "图像版权：归属说明的措辞"),
    ("V43.7.2.1", "版本标记：首行惯例"),
    ("V43.7.2.2", "版权声明：排列次序的由来"),
    ("V43.7.2.3", "缩进字符：书写一致"),
    ("V43.7.2.4", "用法说明：手册体例"),
    ("V43.7.2.5", "单行注释：标记方式的选择"),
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
