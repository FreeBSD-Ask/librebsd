# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.8.2.1","迁移决策：许可与自主的双重驱动"),
 ("V37.8.2.2","许可动因：GPLv3 与替换推力"),
 ("V37.8.2.3","移植成本：补丁与中断的规模"),
 ("V37.8.2.4","兼容缺口：GCC 扩展的依赖"),
 ("V37.8.2.5","时间线：迁移节点的串接"),
 ("V37.8.3.1","全链覆盖：编译器、链接器与调试器"),
 ("V37.8.3.2","运行库耦合：编译器版本的绑定"),
 ("V37.8.3.3","升级节奏：LLVM 版本的跟随"),
 ("V37.8.3.4","代码生成：后端与目标平台"),
 ("V37.8.3.5","自举循环：工具链构建自身"),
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
