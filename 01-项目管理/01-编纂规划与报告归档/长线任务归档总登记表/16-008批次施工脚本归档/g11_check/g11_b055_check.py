# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.9.5.1","ddb：内核内建调试台"),
 ("V37.9.5.2","kgdb：串口与网络的远程会话"),
 ("V37.9.5.3","崩溃现场：寄存器与内存保护"),
 ("V37.9.5.4","符号加载：按构建路径寻址"),
 ("V37.9.5.5","调试风险：绕过权限的后门"),
 ("V37.9.6.1","三层展开：资源、调用与排队"),
 ("V37.9.6.2","瓶颈定位：逐层排除法"),
 ("V37.9.6.3","基准设计：固定负载与硬件"),
 ("V37.9.6.4","负载模型：场景贴近与偏差"),
 ("V37.9.6.5","回归监测：测量与阈值告警"),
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
