# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.10.8.1","接点：固件表与命名空间"),
 ("V37.10.8.2","道途：固件表与驱动匹配"),
 ("V37.10.8.3","切换链：上下文与流程"),
 ("V37.10.8.4","短板：固件差异与驱动缺口"),
 ("V37.10.8.5","兼容表：差异记录与变通"),
 ("V37.10.9.1","移植状况：厂商驱动与图形可用性"),
 ("V37.10.9.2","依赖：内核模式设置与显存"),
 ("V37.10.9.3","驱动供给：固件与许可门槛"),
 ("V37.10.9.4","许可限制：再分发与安装体验"),
 ("V37.10.9.5","差距：桌面可用与主流平台"),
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
