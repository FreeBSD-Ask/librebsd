# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.10.2.1","平台兴衰：Alpha 的起落"),
 ("V37.10.2.2","嵌入式承接：MIPS 的窄域"),
 ("V37.10.2.3","移植前提：固件与编译器"),
 ("V37.10.2.4","维护开销：硬件稀缺的成本"),
 ("V37.10.2.5","退役模式：降级、停建与移除"),
 ("V37.10.3.1","支持决策：厂商合作与预期"),
 ("V37.10.3.2","移植难度：显式并行的门槛"),
 ("V37.10.3.3","指令集差异：编译器与例程适配"),
 ("V37.10.3.4","退出前夜：构建与驱动的投入"),
 ("V37.10.3.5","退出公告：生效版本与迁移"),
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
