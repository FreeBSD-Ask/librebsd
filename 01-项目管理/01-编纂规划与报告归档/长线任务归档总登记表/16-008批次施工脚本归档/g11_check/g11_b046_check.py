# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.7.4.1","从经验到条文：手册的成文"),
 ("V37.7.4.2","署名与责任：维护者职责的界定"),
 ("V37.7.4.3","导师与学徒：提交者准入的路径"),
 ("V37.7.4.4","无偿投入：规模的估算难题"),
 ("V37.7.4.5","倦怠与轮替：制度的回应"),
 ("V37.7.5.1","清单与元数据：pkg_install 的记录"),
 ("V37.7.5.2","安装脚本：执行序的约定"),
 ("V37.7.5.3","本地状态：包数据库的记录"),
 ("V37.7.5.4","卸载与升级：回滚的余地"),
 ("V37.7.5.5","终点与接替：旧包体系的退场"),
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
