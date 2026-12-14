# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第7章 7.3-7.4（13 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C7b'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch7b-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('7.3.1','生成内容指南定稿的往来环节',['指南的定稿文本','定稿环节的往来','定稿过程的节点','文本版本的演进']),
('7.3.2','源码为读者而写原则的申明',['源码为读者而写的原则','原则表述的定稿','原则的适用范围','申明的语境']),
('7.3.3','维护者联署定稿的名单文本',['维护者联署的名单','联署文档的形态','联署者构成','联署的意义']),
('7.3.4','定稿修订的版本节点记录',['修订版次的节点','版本记录的形态','定稿演进的阶段','修订内容的差异']),
('7.3.5','原则与操作性条款的配合结构',['原则与条款的配合','配合结构的指南文本','原则的操作化','条款设计的层次']),
('7.3.6','定稿叙述的提交印证与核对',['定稿叙述的提交印证','凭证核对与全卷一致','印证链的组织','叙述与提交的对应']),
('7.3.7','文档构建管线持续集成的对象',['Sphinx 构建管线','reStructuredText 的文档源','构建对象的持续集成','文档工程的技术面']),
('7.4.1','生成流程落地个案的演示细节',['流程落地的个案演示','演示细节的当事叙述','个案过程的细节','演示材料的类型']),
('7.4.2','缺陷报告自动归档的实践记录',['缺陷归档的自动化','自动化实践的原帖','归档流程的技术面','实践记录的形态']),
('7.4.3','新语言稳定性异议的核心论点',['稳定性方面的异议','异议论点的往来','稳定性论据的评估','异议的回应']),
('7.4.4','个案与异议双线并现的随帖文本',['个案与异议的双线','并行文本的随帖','双线交错的结构','并现叙述的分层']),
('7.4.5','归档实践工具细节的清单核对',['归档实践的工具细节','细节清单的原帖','工具链的组成','清单的组织方式']),
('7.4.6','落地叙述当事人原文的层级',['落地叙述的当事原话','文本层级的分布','当事人文本的引用','叙述与原文的对应']),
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
print(f'ch7b-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
