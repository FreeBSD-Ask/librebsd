# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.7.8.1","批量构建：Poudriere 产能"),
 ("V37.7.8.2","Jail 隔离：构建环境的围栏"),
 ("V37.7.8.3","失败日志：构建中断定位"),
 ("V37.7.8.4","多版本并行：构建产能叠加"),
 ("V37.7.8.5","包农场：运维规模的底线"),
 ("V37.7.9.1","组件化：pkgbase 设想"),
 ("V37.7.9.2","拆包范围：基本系统切分"),
 ("V37.7.9.3","默认界线：可选安装的取舍"),
 ("V37.7.9.4","升级路径：重构的章法"),
 ("V37.7.9.5","职责分担：两套体系的接缝"),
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
