# -*- coding: utf-8 -*-
"""g11-dg1-b041 候选自检（临时脚本，不入库）。"""
import csv
from collections import Counter
P = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"
SEL = [
 ("V37.6.7.1","构建、验证与公告：职责的三分"),
 ("V37.6.7.2","冻结、构建与签名：流水线的节点"),
 ("V37.6.7.3","轮值主持：发布经理的接续"),
 ("V37.6.7.4","版本、日期与范围：公告的三项"),
 ("V37.6.7.5","人员与硬件：发行节奏的压力"),
 ("V37.6.8.1","切出与冻结：发布分支的两步"),
 ("V37.6.8.2","阻断性修复：RC 阶段的准入"),
 ("V37.6.8.3","主、次、修正：版本号的三段"),
 ("V37.6.8.4","构建与升级：候选版的两类检查"),
 ("V37.6.8.5","支持周期：分支寿命的期限"),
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
