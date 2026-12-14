# -*- coding: utf-8 -*-
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.6.13.1","提交与手册：名录的两处残片"),
 ("V37.6.13.2","未署名的测试与补丁：隐性投入"),
 ("V37.6.13.3","硬件世代与驱动失修：累积的缺口"),
 ("V37.6.13.4","退出与填补：维护者的空缺"),
 ("V37.6.13.5","邮件与提交：边缘岗位的痕迹"),
 ("V37.7.1.1","源码到手之后：安装的断点"),
 ("V37.7.1.2","编译传统：BSD 的源码惯性"),
 ("V37.7.1.3","来源与校验：二进制包的信任门槛"),
 ("V37.7.1.4","人工解析：依赖关系的难题"),
 ("V37.7.1.5","源码与二进制：两条安装路线"),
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
