# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.10.10.1","负载限定：场景与硬件"),
 ("V37.10.10.2","差异项：驱动与虚拟化"),
 ("V37.10.10.3","可比性：编译器与配置"),
 ("V37.10.10.4","回应：驱动与调度的改进"),
 ("V37.10.10.5","限度：史料与不确定的标注"),
 ("V37.10.11.1","退场：并发改造的收束"),
 ("V37.10.11.2","改造：文件系统脱离巨锁"),
 ("V37.10.11.3","清理：锁与全局变量的处置"),
 ("V37.10.11.4","依据：性能与维护成本的账"),
 ("V37.10.11.5","评价：第三方模块的覆盖"),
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
