# -*- coding: utf-8 -*-
"""g11-dg1-b087 自检：17.1-17.2 选中题 vs 累计 780 题风格判据（幂等）。"""
import csv
from collections import Counter

P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
BATCH = "g11-dg1-b087"
SEL = [
    ("V37.17.1.1", "Ports 树：检索与构建"),
    ("V37.17.1.2", "依赖解析：安装与顺序"),
    ("V37.17.1.3", "构建中断：依赖、补丁与编译器"),
    ("V37.17.1.4", "软件源：版本与镜像"),
    ("V37.17.1.5", "升级经验：冲突与回退"),
    ("V37.17.2.1", "桌面兼容：库版本与图形接口"),
    ("V37.17.2.2", "X11 故障：显卡、字体与输入"),
    ("V37.17.2.3", "图形驱动：芯片与内核模块"),
    ("V37.17.2.4", "桌面环境：资源与工具集"),
    ("V37.17.2.5", "字体输入：中文可用性"),
]
L = lambda t: sum(1 for c in t if not c.isspace())
rows = [r for r in csv.reader(open(P, encoding='utf-8'), delimiter='\t') if len(r) >= 13][1:]
prior = [r for r in rows if r[12] != BATCH]
latest = {}
for r in prior:
    if r[10] == '1':
        latest[r[1]] = r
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
seen = {r[3]: r[1] for r in sel_prior}
print('dups:', [(t, seen[t], s) for s, t in SEL if t in seen] or 'none')
print('max 的 per title:', max([r[3].count('的') for r in sel_prior] + [t.count('的') for _, t in SEL]))
lens = [L(r[3]) for r in sel_prior] + [L(t) for _, t in SEL]
print('len range:', min(lens), '-', max(lens))
all_tails = tails + new
print('tails >3:', {k: v for k, v in all_tails.items() if v > 3} or 'none')
