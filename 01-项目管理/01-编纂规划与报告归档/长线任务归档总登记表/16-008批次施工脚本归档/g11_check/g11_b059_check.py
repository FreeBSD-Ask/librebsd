# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.10.4.1","迁移阻力：兼容模式的分量"),
 ("V37.10.4.2","兼容层：独立运行的 32 位型"),
 ("V37.10.4.3","地址空间：64 位的扩展幅度"),
 ("V37.10.4.4","构建目标：amd64 的主流地位"),
 ("V37.10.4.5","迁移道途：库兼容与重编译"),
 ("V37.10.5.1","工程道途：板级支持起步"),
 ("V37.10.5.2","主板名录：板级代码的限界"),
 ("V37.10.5.3","配套件：工具链与根文件系统"),
 ("V37.10.5.4","设备树：硬件拓扑的接入"),
 ("V37.10.5.5","低功耗：电源与唤醒源的对接"),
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
