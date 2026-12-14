# -*- coding: utf-8 -*-
"""g11-dg1-b083 自检：2.9-2.10 选中题 vs 累计 740 题风格判据。

口径：先剔除本批（g11-dg1-b083）行取既有基线，再把本批选中题并入累计——
无论 append 前后运行，结果一致（幂等）。
"""
import csv
from collections import Counter

P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
BATCH = "g11-dg1-b083"
SEL = [
    ("V37.2.9.1", "隧道接口：对端与端点"),
    ("V37.2.9.2", "虚拟接口：路由与策略"),
    ("V37.2.9.3", "握手模型：静态与临时密钥"),
    ("V37.2.9.4", "漫游支持：公钥与端点"),
    ("V37.2.9.5", "部署惯例：防火墙与 DNS"),
    ("V37.2.10.1", "事件机制：队列与过滤器"),
    ("V37.2.10.2", "注册语义：描述符与过滤器"),
    ("V37.2.10.3", "唤醒路径：就绪与聚合"),
    ("V37.2.10.4", "并发保护：锁粒度与强度"),
    ("V37.2.10.5", "机制划界：本体与应用面"),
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
