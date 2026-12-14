# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.10.12.1","痕迹：补丁与邮件的散布"),
 ("V37.10.12.2","署名缺失：统计的偏向"),
 ("V37.10.12.3","长尾：驱动维护的稀薄段"),
 ("V37.10.12.4","偏差：提交口径与代提交"),
 ("V37.10.12.5","重建：邮件、致谢与版本注记"),
 ("V37.11.1.1","提交权限：分级与授予"),
 ("V37.11.1.2","指南：提交、评审与合并规范"),
 ("V37.11.1.3","体例表：摘要与理由"),
 ("V37.11.1.4","门限：变更影响面的分级"),
 ("V37.11.1.5","程序表：收回、申诉与审计"),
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
