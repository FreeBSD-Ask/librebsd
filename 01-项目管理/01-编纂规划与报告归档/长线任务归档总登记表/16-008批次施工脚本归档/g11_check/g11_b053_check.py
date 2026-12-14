# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.9.1.1","调试工具链：两代工具传承"),
 ("V37.9.1.2","printf 调试：可见性的窄窗"),
 ("V37.9.1.3","崩溃转储：核心文件的读法"),
 ("V37.9.1.4","符号表：可读性与调试粒度"),
 ("V37.9.1.5","接口层次：ptrace 与传统"),
 ("V37.9.2.1","ktrace 记录：系统调用的轨迹"),
 ("V37.9.2.2","实时观察：truss 的跟踪面"),
 ("V37.9.2.3","跟踪缓冲：开关项与容量"),
 ("V37.9.2.4","调用参数：解读法与陷阱"),
 ("V37.9.2.5","跟踪开销：测量的口径"),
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
