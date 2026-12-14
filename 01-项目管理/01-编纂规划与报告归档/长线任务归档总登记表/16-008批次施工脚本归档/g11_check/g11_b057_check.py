# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.9.9.1","路线分流：平台与许可的分野"),
 ("V37.9.9.2","DTrace 与 eBPF 的比照"),
 ("V37.9.9.3","perf 位置：Linux 生态的坐标"),
 ("V37.9.9.4","准入政策：能力与安全的平衡"),
 ("V37.9.9.5","跨系统移植：探针与权限适配"),
 ("V37.10.1.1","32 位基础：段页式与中断模型"),
 ("V37.10.1.2","地址构型：分段与分页两级"),
 ("V37.10.1.3","适配列表：芯片组与外设"),
 ("V37.10.1.4","构建默认：i386 的中心位"),
 ("V37.10.1.5","32 位极限：地址空间的天花板"),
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
