# -*- coding: utf-8 -*-
"""g11-dg1-b175 自检：V55 8.3-8.4 选中题 vs 累计 168 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V55-ch1.tsv"
BATCH = "g11-dg1-b175"
SEL = [
    ("V55.8.3.1", "职责界定：安全组职权配置"),
    ("V55.8.3.2", "文本缺位：安全官职责章程文本"),
    ("V55.8.3.3", "归档载体：公告发布的渠道选择"),
    ("V55.8.3.4", "修补惯例：未证漏洞的处理"),
    ("V55.8.3.5", "差别所在：自有公告与正式章程"),
    ("V55.8.4.1", "适用条件：免税条款门槛"),
    ("V55.8.4.2", "公开程度：章程文本的披露"),
    ("V55.8.4.3", "两说并记：创立时点的分歧"),
    ("V55.8.4.4", "取得经过：商标权登记的过程"),
    ("V55.8.4.5", "代理职能：法律事务的外包"),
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
