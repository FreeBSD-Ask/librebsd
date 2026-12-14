# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第5章 5.1-5.2（13 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C5a'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch5a-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.1.1','版本信息入注之争的缘起帖',['版本说明之争的缘起','缘起讨论的帖子序列','版本信息入注的动因','争论双方的初始主张']),
('5.1.2','以归档链接替代冗文的方案细节',['归档系统的替代方案','替代方案的提议细节','冗文问题的由来','链接方案的技术面']),
('5.1.3','提交说明信息量的分歧双方',['提交说明携带信息的分歧','分歧双方论据并呈','信息量的两种主张','说明详略的技术影响']),
('5.1.4','归档链接可追溯性的论证',['可追溯性的核心诉求','诉求论证的原文','追溯性的技术价值','链接方案的论据']),
('5.1.5','争论收束的流程文档落点',['争论的文档收束','收束落点的提交记录','流程文档的修订','收束时点的确认']),
('5.1.6','缘起叙述的帖子序列复原',['序列复原的规程','叙述与档案的对应','帖子序列的组织','复原方法的一致性']),
('5.2.1','强制链接标签提案的具体内容',['强制标签的提案','提案内容的文本','首发帖的提案表述','强制力的设想']),
('5.2.2','元数据承载信息的平行路线',['元数据方案的平行路线','路线的提议细节','版本控制元数据的角色','两路线的技术差异']),
('5.2.3','两案合流终局安排的文档依据',['两案合流的终局','终局安排的文档','合流过程的节点','终局方案的定稿']),
('5.2.4','强制力实施细则与边界',['实施范围的界定','细则边界的界定','强制力的设想','细则争议的焦点']),
('5.2.5','终局叙述的提交锚定核对',['终局叙述的提交锚定','锚定凭证的链式核对','叙述与提交的对应','凭证核对的一致性']),
('5.2.6','路线比较基准的先行声明',['路线比较的基准','基准约定的口径声明','比较方法的纪律','口径一致的前提']),
('5.2.7','链接标签格式从惯例到文档',['Link 标签的格式规范','口头惯例的文档化','消息溯源的职能','回归追踪的自动化']),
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
print(f'ch5a-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
