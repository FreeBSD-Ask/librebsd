# -*- coding: utf-8 -*-
"""g11-dg1-b156 自检：V49 9.1-9.2 选中题 vs 累计 285 题。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V49-ch1.tsv"
BATCH = "g11-dg1-b156"
SEL = [
    ("V49.9.1.1", "版本控制转换：仓库迁移工程"),
    ("V49.9.1.2", "迁移损失：提交历史的断点"),
    ("V49.9.1.3", "规程重建：转换之后的流程"),
    ("V49.9.1.4", "史料痕迹：转换时点的凭证"),
    ("V49.9.1.5", "长远效应：版本控制转换的余波"),
    ("V49.9.2.1", "评审环节：提交邮件流转通道"),
    ("V49.9.2.2", "提交权限：授予与收回的规则"),
    ("V49.9.2.3", "评审强度：实际执行的松紧"),
    ("V49.9.2.4", "风格纪律：代码规范执行"),
    ("V49.9.2.5", "协作规模：人际结构密度"),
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
