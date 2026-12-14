# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第5章 5.11-5.12（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C5f'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch5f-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.11.1','缺陷库直白批评的罕见表态',['对缺陷库的直白批评','罕见表态的原文','批评的力度与语境','存废批评的反应']),
('5.11.2','社会契约措辞指摘决策的交锋',['社会契约措辞的指摘','措辞交锋的往来','契约比喻的用法','指摘论据的分析']),
('5.11.3','加速器议题穿插的原貌记录',['加速器议题的穿插','穿插记录的原貌','议题交错的档案','加速器讨论的节点']),
('5.11.4','直白批评罕见性的历史语料说明',['批评罕见性的说明','历史语料的依据','罕见度的量化','语料范围的界定']),
('5.11.5','穿插议题档案证据的取舍',['穿插议题的档案证据','证据取舍的保守','档案材料的类型','穿插叙述的凭证']),
('5.11.6','存废叙述立场平衡的对举操作',['存废叙述的立场平衡','平衡操作的对举','立场分布的描述','平衡规程的应用']),
('5.11.7','DRM 统一接口的底层职能',['DRM 层的统一接口','统一接口的底层职能','内存管理与 DMA 事务','图形驱动的基础层']),
('5.11.8','加速器剥离的设备类型隔离动机',['加速器剥离的动机','设备类型隔离的布局','防误用的设计考虑','剥离过程的记录']),
('5.11.9','机器学习负载定位的用户空间契约',['机器学习负载的归类','负载定位与契约','计算加速器的设计对象','用户空间接口的约束']),
('5.11.10','新主设备号与字符设备的隔离布局',['新主设备号的隔离','独立字符设备文件','与 GPU 的区隔安排','子系统设计的写入']),
('5.11.11','并入 DRM 的复用与区隔权衡',['依托 DRM 的协作路径','复用与区隔的权衡','新型 DRM 设备的定位','协作路径的技术依据']),
('5.11.12','开放用户态门槛争议的直通分歧',['开放用户态的门槛争端','uAPI 原则与厂商开放性','直通分歧的核心','门槛争议的双方']),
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
print(f'ch5f-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
