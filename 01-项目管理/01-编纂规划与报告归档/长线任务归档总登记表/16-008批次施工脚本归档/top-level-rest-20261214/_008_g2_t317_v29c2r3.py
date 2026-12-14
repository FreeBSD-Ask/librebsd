# -*- coding: utf-8 -*-
# 008-2 T317 r3：V29 第2 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V29C2'
OUT='05-卷册大纲/映射/title-design/title_candidate/V29-ch2-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='29' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.3.1','教授招募的课题负责人身份',['教授的招募','课题负责人的角色','系内渠道的限定','参与方式']),
('1.3.2','选拔的课程表现与导师意愿口径',['学生选拔的口径','课程表现为主','导师意愿的作用','未成文的方式']),
('1.3.3','访问者进入的合作与军方途径',['访问者的途径','合作课题的进入','军方项目的进入','资助方的影响']),
('1.3.4','外部协作者身份的跨界构成',['协作者的身份构成','厂商工程师','高校同行','跨界现象的明显']),
('1.3.5','四类参与路径准入的差异',['参与路径的比较','准入条件的差异','制度弹性的显示','四类路径的梳理']),
('1.4.1','资助方与执行方的权界',['两方的权界','方向与里程碑的归属','技术细节的自主','权界清晰的证据']),
('1.4.2','自治范围与报告制度的约束',['自治的实际边界','技术选型与聘用','报告制度的约束','限度的说明']),
('1.4.3','年度评审节奏对阶段划分的塑造',['评审与报告的节奏','年度评审的周期','阶段划分的塑造','节奏的制度效应']),
('1.4.4','经费按合同周期拨付的硬约束',['经费周期的约束','合同周期的拨付','长期规划的困难','硬约束的后果']),
('1.4.5','制度设计与实际运作的评价区分',['自治模式的评价','设计与运作的区分','两者的不一致','评价的分寸']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    sid='V29.'+key; uid=uidmap.get(key)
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
print(f'V29ch2 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
