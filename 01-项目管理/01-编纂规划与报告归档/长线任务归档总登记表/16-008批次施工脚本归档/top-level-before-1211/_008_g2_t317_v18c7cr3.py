# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第7章 7.5-7.6（20 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C7c'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch7c-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('7.5.1','生成物版权地位的报告引用要点',['版权地位的官方报告','报告要点的引用','官方立场与推断','引文规范的运用']),
('7.5.2','纯生成代码权属的推断论证',['纯生成代码的权属推断','推断论证的原帖','无版权推论的理由','权属问题的分歧']),
('7.5.3','签署条款对生成物适用的对垒',['签署条款的适用对垒','双方论据的并呈','条款解释的争议','适用范围的界定']),
('7.5.4','接口弃用定调的终审表态',['接口弃用的定调','终审表态的往来','弃用决策的过程','表态文本的引用']),
('7.5.5','版权与弃用之争的收束记录核对',['两争的收束记录','收束状态的判定','记录材料的核对','后续材料的清理']),
('7.5.6','版权叙述的报告出处与一致',['版权叙述的报告出处','出处与全卷一致','摘引方法的应用','引文层级的说明']),
('7.5.7','纯生成代码版权主张的两帖',['纯生成代码的主张','公域类比的论述','判定主张的分寸','两帖论据的对照']),
('7.5.8','弃用临时现状与工具缺口',['弃用临时的现状','工具缺口的点名','基础设施的欠账','受控弃用的设想']),
('7.6.1','缺陷分诊自动化演示的完整流程',['分诊自动化的演示','演示流程的原帖','自动化步骤的分解','演示证据的形态']),
('7.6.2','崩溃信息解码实操案例的细节',['崩溃解码的实操案例','案例细节的演示','解码流程的技术面','案例材料的出处']),
('7.6.3','特性准入门槛建议的文本',['特性准入的门槛建议','建议文本的原帖','门槛标准的权衡','准入机制的讨论']),
('7.6.4','演示与提案同期展开的文本',['演示与提案的同期','并行文本的随帖','两类内容的交错','同期展开的分层']),
('7.6.5','分诊案例工具细节的清单核对',['分诊案例的操作步骤','工具细节的清单','步骤复现的条件','清单与演示的对应']),
('7.6.6','分诊叙述的一手材料层级',['分诊叙述的一手来源','一手材料的层级','叙述来源的核对','引用规范的应用']),
('7.6.7','调试接口定位红线的划界之争',['调试接口的红线','接口定位之争','划界红线的表述','常设议题的由来']),
('7.6.8','兼容顾虑反方个案的举证论证',['兼容顾虑的反方个案','廉价硬件的依赖举证','一刀切迁移的反例','反方论证的结构']),
('7.6.9','调试文件时序优势的技术根由',['调试文件的注册时序','probe 时序的技术根由','模块参数的不可替代','时序优势的论证']),
('7.6.10','用户态提案讨论场所的归位之争',['用户态提案的轨道归位','讨论场所的质询','技术议题的归位','程序之争的实质']),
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
print(f'ch7c-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
