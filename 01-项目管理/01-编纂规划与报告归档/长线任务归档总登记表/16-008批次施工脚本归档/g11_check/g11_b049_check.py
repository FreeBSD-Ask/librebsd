# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.7.10.1","信任链条：验签的层级"),
 ("V37.7.10.2","密钥轮换：签名信任的续期"),
 ("V37.7.10.3","元数据防篡改：仓库的完整性"),
 ("V37.7.10.4","供应链攻击：名录与攻击面"),
 ("V37.7.10.5","校验未过：拒绝与回退"),
 ("V37.8.1.1","承继与分化：BSD 用户空间源流"),
 ("V37.8.1.2","世代承接：工具集的替换"),
 ("V37.8.1.3","手册页与命令：命名的成规"),
 ("V37.8.1.4","稳定面：用户态接口的承诺"),
 ("V37.8.1.5","GNU 与 BSD：工具替代的分界"),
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
