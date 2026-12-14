# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.10.6.1","平台取向：服务器与移动"),
 ("V37.10.6.2","arm64 构建的固件与工具链"),
 ("V37.10.6.3","服务器级：NUMA 与拓扑的对接"),
 ("V37.10.6.4","一致性：缓存与同步原语"),
 ("V37.10.6.5","分级发布：Tier 与验证面"),
 ("V37.10.7.1","早期局面：开放指令集的吸引"),
 ("V37.10.7.2","移植进度：启动、内核与用户态"),
 ("V37.10.7.3","工程机会：准入降低与碎片化"),
 ("V37.10.7.4","碎片化应对：标准扩展与配置"),
 ("V37.10.7.5","生态门槛：工具链与软件生态"),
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
