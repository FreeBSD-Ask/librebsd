# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.8.4.1","链接器换代：LLD 接管链接"),
 ("V37.8.4.2","链接脚本：兼容待取项"),
 ("V37.8.4.3","符号解析：性能缺口与规模"),
 ("V37.8.4.4","静态与动态：两条链接进路"),
 ("V37.8.4.5","退役时点：GNU ld 的退场"),
 ("V37.8.5.1","bmake 语法：BSD make 的规则写法"),
 ("V37.8.5.2","规则传统：隐含规则的承继"),
 ("V37.8.5.3","并行作业：.WAIT 与依赖控制"),
 ("V37.8.5.4","变量展开：解析期的求值"),
 ("V37.8.5.5","移植性：构建系统的跨平台"),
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
