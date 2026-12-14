# -*- coding: utf-8 -*-
"""g11-dg1-b088 自检：17.3-17.4 选中题 vs 累计 790 题风格判据（幂等）。"""
import csv
from collections import Counter

P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
BATCH = "g11-dg1-b088"
SEL = [
    ("V37.17.3.1", "管理惯例：账户、日志与备份"),
    ("V37.17.3.2", "工具选型：BSD 与 GNU 变体"),
    ("V37.17.3.3", "账户维护：组、权限与家目录"),
    ("V37.17.3.4", "日志监控：轮转、检索与告警"),
    ("V37.17.3.5", "脚本疆界：可靠性与审计"),
    ("V37.17.4.1", "Web 部署：服务器与访问控制"),
    ("V37.17.4.2", "数据库选型：嵌入式与服务端"),
    ("V37.17.4.3", "服务器调优：连接、缓存与描述符"),
    ("V37.17.4.4", "动态页面：解释器与扩展"),
    ("V37.17.4.5", "备份实践：冷备、热备与异地"),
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
