# -*- coding: utf-8 -*-
"""g11-dg1-b042 候选自检（临时脚本，不入库）。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.6.9.1","定期构建：快照的自动生成"),
 ("V37.6.9.2","每周一版：快照的生成链"),
 ("V37.6.9.3","哈希与启动：快照的两道校验"),
 ("V37.6.9.4","中断与告警：构建失败的传导"),
 ("V37.6.9.5","接入口：持续集成的拉取面"),
 ("V37.6.10.1","分批迁移：CVS 档案的过渡"),
 ("V37.6.10.2","修订元数据：SVN 过渡期的保全"),
 ("V37.6.10.3","doc、src、ports：迁移的三批"),
 ("V37.6.10.4","作者与提交：历史的保全"),
 ("V37.6.10.5","一次工具、多处复用：迁移的条件"),
]
L=lambda t: sum(1 for c in t if not c.isspace())
rows=[r for r in csv.reader(open(P,encoding='utf-8'),delimiter='\t') if len(r)>=13][1:]
latest={}
for r in rows:
    if r[10]=='1': latest[r[1]]=r
sel=list(latest.values()); tails=Counter(''.join(r[3].split())[-2:] for r in sel)
new=Counter(); de=band=0
for sid,t in SEL:
    l=L(t); d=t.count('的'); b=8<=l<=12; tl=''.join(t.split())[-2:]
    new[tl]+=1; de+=1 if d else 0; band+=1 if b else 0
    flag=' TAIL-OVER' if tails.get(tl,0)+new[tl]>3 else ''
    print(f"{sid} len={l:2d} de={d} band={b} tail={tl} prior={tails.get(tl,0)}{flag} | {t}")
n=len(sel)+len(SEL)
dt=sum(1 for r in sel if '的' in r[3])+de; bt=sum(1 for r in sel if 8<=L(r[3])<=12)+band
print(f"cum n={n} de={dt}({dt/n:.1%}) band={bt}({bt/n:.1%})")
seen={r[3]:r[1] for r in sel}
print('dups:',[(t,seen[t],s) for s,t in SEL if t in seen] or 'none')
