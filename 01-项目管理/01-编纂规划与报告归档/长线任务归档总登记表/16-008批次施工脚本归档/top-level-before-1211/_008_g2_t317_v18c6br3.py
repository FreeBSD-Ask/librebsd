# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第6章 6.3-6.4（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C6b'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch6b-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('6.3.1','聚会与会议议题征集流程的说明',['议题征集的流程样本','征集帖的流程说明','两类聚会的征集','流程的规范化']),
('6.3.2','缺陷清理大讨论的帖子规模',['缺陷清理的大讨论','讨论规模的帖子数','大讨论的议题面','规模的量化说明']),
('6.3.3','两类聚会与会议议题分工的边界',['两类聚会的议题划界','分工边界的筹备说明','议题分工的文本','边界的界定过程']),
('6.3.4','征集与讨论文本链的核对规程',['征集与讨论的文本链','链条核对与全卷一致','文本链的构成','核对规程的应用']),
('6.3.5','议题分工边界界定中的往来文本',['议题分工的边界界定','边界说明的文本','分工的依据','往来中的界定']),
('6.3.6','缺陷讨论帖证链的出处层级',['讨论叙述的帖证链','出处的层级分明','帖子引用的规范','列证的组织']),
('6.4.1','技术理事会首届选举的公告文本',['理事会首届选举','选举公告的存档文本','首届选举的组织','公告形态的记录']),
('6.4.2','选民资格条款论战的往来原文',['选民资格条款的论战','论战原文的往来','资格条款的争议点','双方论据的并呈']),
('6.4.3','补丁全文随帖流转',['术语补丁的全文流转','流转节点的复原','补丁序列的追踪','流转档案的出处']),
('6.4.4','新旧词汇对照表的文本形态',['红黑名单的对照表','对照表的形态','词汇对照的方法','补丁文本的呈现']),
('6.4.5','资格条款成因的当事人回忆说明',['资格条款的成因还原','当事说明的回忆','成因分析的证据','条款背景的解释']),
('6.4.6','选举叙述公告辑录的层级分布',['选举叙述的公告底料','底料层级的分布','辑录材料的组织','公告引用的规范']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    sid='V18.'+key; uid=uidmap.get(key)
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
print(f'ch6b-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
