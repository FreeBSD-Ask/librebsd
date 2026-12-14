# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.9.7.1","分配器设计：尺寸类与分区"),
 ("V37.9.7.2","碎片控制：尺寸类与回收"),
 ("V37.9.7.3","线程缓存：每核布局与锁竞争"),
 ("V37.9.7.4","分配统计：泄漏与热点"),
 ("V37.9.7.5","调优参数：环境变量与配置"),
 ("V37.9.8.1","描述符上限：内核参数的天花板"),
 ("V37.9.8.2","缓冲容量：带宽时延积的估算"),
 ("V37.9.8.3","调度参数：交互与吞吐的权衡"),
 ("V37.9.8.4","压测法：队列与内存瓶颈"),
 ("V37.9.8.5","调优限度：算法与架构之墙"),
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
