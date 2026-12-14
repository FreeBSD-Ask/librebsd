# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.6.11.1","首个正式节点：2.0 的独立标志"),
 ("V37.6.11.2","点版本序列：修复与特性的节奏"),
 ("V37.6.11.3","内核、用户态与安装：发行包三件"),
 ("V37.6.11.4","邮件回传：早期用户的反馈环"),
 ("V37.6.11.5","接口变化：跃迁的兼容缺口"),
 ("V37.6.12.1","SMP 与驱动：技术债的两处"),
 ("V37.6.12.2","多处理器市场：SMP 滞后的压力"),
 ("V37.6.12.3","用户与开发者：批评的两源"),
 ("V37.6.12.4","影响面排序：缺陷修复的先后"),
 ("V37.6.12.5","工时与故障率：技术债的代理"),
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
