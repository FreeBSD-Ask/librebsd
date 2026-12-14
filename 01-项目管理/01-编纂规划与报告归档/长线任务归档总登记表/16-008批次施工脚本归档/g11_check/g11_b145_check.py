# -*- coding: utf-8 -*-
"""g11-dg1-b145 自检：V49 6.5-6.6 选中题 vs 累计 175 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b145"
SEL = [
    ("V49.6.5.1", "启动支持：固件接口的落地程度"),
    ("V49.6.5.2", "位宽取舍：64 位专属路线的权衡"),
    ("V49.6.5.3", "安装适配：部署工具的缺口"),
    ("V49.6.5.4", "兼容限度：新平台固件的范围"),
    ("V49.6.5.5", "验证手段：硬件兼容实测"),
    ("V49.6.6.1", "清单维护：支持硬件目录"),
    ("V49.6.6.2", "规模约束：驱动覆盖上限"),
    ("V49.6.6.3", "清单收缩：硬件淘汰的节奏"),
    ("V49.6.6.4", "反馈采集：用户硬件的渠道"),
    ("V49.6.6.5", "承诺含义：支持范围的实际"),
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
