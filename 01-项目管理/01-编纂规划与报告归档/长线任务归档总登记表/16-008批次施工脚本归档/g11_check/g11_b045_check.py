# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.7.2.1","草创与集聚：Ports 集合的起点"),
 ("V37.7.2.2","Makefile 驱动：Port 的构建骨架"),
 ("V37.7.2.3","提交与审核：Port 入库的关口"),
 ("V37.7.2.4","镜像与分发：Ports 的传播网"),
 ("V37.7.2.5","规模曲线：Ports 树的扩张"),
 ("V37.7.3.1","Skeleton 模板：Port 的最小骨架"),
 ("V37.7.3.2","维护者字段：Port 的责任标记"),
 ("V37.7.3.3","依赖声明：语法里的三类"),
 ("V37.7.3.4","补丁目录：files 的组织法"),
 ("V37.7.3.5","变量继承：构建参数的传递"),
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
