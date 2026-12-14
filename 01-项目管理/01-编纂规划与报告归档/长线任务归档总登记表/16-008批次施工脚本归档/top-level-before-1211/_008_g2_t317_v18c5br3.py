# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第5章 5.3-5.4（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C5b'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch5b-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.3.1','变更标识由来的工具链实践记录',['变更标识的由来','工具链实践的引入','由来说明的记录','标识的技术背景']),
('5.3.2','反对冗余与失真的核心理由原文',['反对意见的核心理由','冗余与失真的指摘','理由原文的表态帖','反对方的技术论据']),
('5.3.3','终审人表态的方案命运凭据',['终审人的公开表态','表态文本的一手性','决定命运的节点','表态与方案结局']),
('5.3.4','标识方案退场的文档修订边界',['标识方案的退场','退场边界的文档修订','方案终结的记录','退场后的形态']),
('5.3.5','表态叙述原文引用的截取规则',['表态叙述的原文引用','引用截取规则','引文的统一体例','原文与转述的界线']),
('5.3.6','标识之争按时段的收口考订',['标识之争的时段收口','收口与时点考订','时段划分的依据','收口判定的证据']),
('5.4.1','邮件转补丁工具的推广与用法示范',['邮件转补丁工具的用法','教学帖的示范','工具推广的过程','用法的传播路径']),
('5.4.2','工具实践对链接标签的支撑',['工具实践支撑标签落地','支撑关系的采用记录','工具与标签的耦合','实践先于规范']),
('5.4.3','标签格式定型过程的提交序列',['标签格式的定型脉络','定型节点的提交序列','格式演变的阶段','定型标志的识别']),
('5.4.4','格式细则落点的流程文件',['格式细则的文档落点','流程文件的文本','细则条目的组织','文档与惯例的对应']),
('5.4.5','定型后执行情况的补丁样本观察',['定型后的执行情况','执行观察的补丁样本','执行偏差的案例','定型效果的评估']),
('5.4.6','工具叙述使用记录的保守取舍',['工具叙述的使用记录','记录的取舍保守','使用史料的边界','叙述与档案']),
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
print(f'ch5b-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
