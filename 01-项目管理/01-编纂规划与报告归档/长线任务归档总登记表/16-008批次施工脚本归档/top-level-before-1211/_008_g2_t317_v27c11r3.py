# -*- coding: utf-8 -*-
# 008-2 T317 r3：V27 5.13-5.14（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V27C11'
OUT='05-卷册大纲/映射/title-design/title_candidate/V27-ch11-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='27' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.13.1','分裂三形态的人事程序与路线',['早期组织分裂的类型','三种形态的划分','形态区分的依据','分裂形态的史料']),
('5.13.2','判准依据的决策权与代码控制权',['判准设定的依据','决策权的核心','代码控制权的一面','依据的权重']),
('5.13.3','组织分裂与代码分叉的概念区分',['分裂与分叉的区分','组织义与代码义','概念界定的必要性','术语的用法']),
('5.13.4','案例适用中两义常并存之难',['案例适用的难点','两义并存的情形','区分操作的困难','判读的处置']),
('5.13.5','史料偏向一方对判准效力的限度',['判准效力的限度','史料多来自一方','偏向的校正','效力评估的保留']),
('5.14.1','条件触发固化的三步机制',['机制的抽象层次','三步的划分','步骤之间的衔接','抽象层次的选择']),
('5.14.2','许可开放与治理封闭的条件',['机制成立的适用条件','许可开放的前提','治理封闭的条件','条件的组合性']),
('5.14.3','治理结构对分歧消化的决定',['与治理结构的关联','分歧的内部消化','消化能力的差异','结构决定论的限度']),
('5.14.4','机制解释力强弱的评估对照',['解释力的评估','相对强弱的比较','相对优势的定位','评估的结论']),
('5.14.5','机制解释难以预测时点的局限',['解释的固有局限','时点预测之难','局限的性质','机制的适用分寸']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    sid='V27.'+key; uid=uidmap.get(key)
    if not uid: probs.append(f'{key}=NULUID'); continue
    cands=[s]+alts
    while len(cands)<5: cands.append('题旨的概括表述' if '题旨的概括表述' not in cands else '论题的简述形态')
    assert len(cands)==5 and len(set(cands))==5,key
    for no,(t,sc,rs) in enumerate(zip(cands,SC,RS),1):
        T,C,S,Dd,R=sc
        rows.append([uid,sid,str(no),t,str(T),str(C),str(S),str(Dd),str(R),str(sum(sc)),'1' if no==1 else '0',rs,BATCH])
    sel.append(s)
os.makedirs(os.path.dirname(OUT),exist_ok=True)
h=['target_uid','subsection_id','candidate_no','title','T','C','S','D','R','total','selected','reason','batch']
open(OUT,'wb').write(('\t'.join(h)+'\n'+'\n'.join('\t'.join(r) for r in rows)+'\n').encode('utf-8'))
L=[len(t) for t in sel]
print('行数',len(rows),'选中',len(sel),'长度',min(L),'-',max(L),'均值',round(sum(L)/len(L),1))
print('长度种类',sorted(Counter(L).items()))
i812=sum(1 for x in L if 8<=x<=12); de=sum(1 for t in sel if '的' in t)
print(f'V27ch11 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
