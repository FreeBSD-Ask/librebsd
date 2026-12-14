# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.9.3.1","动态插桩：内核与用户态通观"),
 ("V37.9.3.2","提供者构型：探针的子系统分层"),
 ("V37.9.3.3","D 语言：核内脚本的执行面"),
 ("V37.9.3.4","内核追踪：越权读取的防线"),
 ("V37.9.3.5","移植史：Solaris 源流"),
 ("V37.9.4.1","硬件计数：低开销的事件采集"),
 ("V37.9.4.2","采样模式：pmcstat 的热点图"),
 ("V37.9.4.3","事件分类：流水线、缓存与分支"),
 ("V37.9.4.4","计数器复用：有限资源的调度"),
 ("V37.9.4.5","数据校准：频率与采样偏差"),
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
