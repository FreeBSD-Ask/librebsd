# -*- coding: utf-8 -*-
"""g11-dg1-b111 自检：V43 5.7 + 6.1 选中题 vs 累计 205 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V43-ch1.tsv"
BATCH = "g11-dg1-b111"
SEL = [
    ("V43.8.3.1", "章节指路：指南内的互引"),
    ("V43.8.3.2", "发布构建：指路章节的编排"),
    ("V43.8.3.3", "系统升级：指路章节的位置"),
    ("V43.8.3.4", "配置更新：指路章节的安排"),
    ("V43.8.3.5", "分支标记：选取提醒的由来"),
    ("V43.8.4.1", "吉祥物形象：官方站页的陈列"),
    ("V43.8.4.2", "商用陈列：图像使用的渠道"),
    ("V43.8.4.3", "展示归档：事件图片的留存清单"),
    ("V43.8.4.4", "商标声明：条款模板的来源"),
    ("V43.8.4.5", "版权行：逐年更新的执行流程"),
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
