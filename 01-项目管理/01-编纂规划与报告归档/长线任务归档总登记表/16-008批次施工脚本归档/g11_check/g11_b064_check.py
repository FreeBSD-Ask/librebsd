# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.11.2.1","格式纪律：缩进、命名与注释"),
 ("V37.11.2.2","自动检查：脚本拦偏差"),
 ("V37.11.2.3","来源：CSRG 的成文化"),
 ("V37.11.2.4","门限：提交前的拦截"),
 ("V37.11.2.5","裁决例：共识与邮件留痕"),
 ("V37.11.3.1","邮件评审：附件与逐行回复"),
 ("V37.11.3.2","上线：载体更替与流程重构"),
 ("V37.11.3.3","流转链：状态与合并闸口"),
 ("V37.11.3.4","归档法：平台与追溯"),
 ("V37.11.3.5","迁移开销：历史与权限"),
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
