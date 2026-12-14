# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.8.6.1","工具配套：编译器、调试器与跟踪器"),
 ("V37.8.6.2","调试器交替：两代工具的取舍"),
 ("V37.8.6.3","跟踪视图：truss 的调用序列"),
 ("V37.8.6.4","辅助脚本：维护成本与更新"),
 ("V37.8.6.5","调试工作流：符号、断点与转储"),
 ("V37.8.7.1","重复构建：哈希比对的验证"),
 ("V37.8.7.2","字节一致：路径与时间戳干扰"),
 ("V37.8.7.3","时间戳与路径：归一规则"),
 ("V37.8.7.4","工程收益：审计与供应链验证"),
 ("V37.8.7.5","周期起点：12.0 的锚定"),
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
