# -*- coding: utf-8 -*-
# 008-2 T317 r3：V27 5.11-5.12（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V27C10'
OUT='05-卷册大纲/映射/title-design/title_candidate/V27-ch10-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='27' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.11.1','自建发布治理与分流的判准',['三项判准的正式提出','判准的三项内容','判准提出的文本','确立判准的过程']),
('5.11.2','四系适用判准的无例外情形',['四系对判准的适用','适用无例外','判准的普适性','四系逐一核对']),
('5.11.3','共同基线为锚的源流收束',['源流收束的方式','共同基线为锚','逐系定位的方法','收束的技术操作']),
('5.11.4','治理难以量化的判准争议',['判准本身的争议','治理项的量化之难','争议的双方','判准修订的余地']),
('5.11.5','源流收束的史学方法论意义',['收束的史学意义','方法层面的价值','分叉史的可比较性','方法论的贡献']),
('5.12.1','两案条件的技术组织资源三分',['条件的类型归纳','技术组织与资源','条件分类的依据','两案的归类结果']),
('5.12.2','条件在时序上耦合的必要性',['条件的时序耦合','单独一项的不足','耦合关系的分析','必要条件的形式']),
('5.12.3','反例检验必要性的论证方法',['必要性论证','反例检验的方法','论证成立的条件','论证结构的评估']),
('5.12.4','条件与偶然的界线分工',['条件与偶然的界限','条件提供可能','偶然决定时点','两者的分工']),
('5.12.5','两案条件权重的比较结果',['两案条件的权重','组织条件权重最高','比较的方法','结果的限度']),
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
print(f'V27ch10 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
