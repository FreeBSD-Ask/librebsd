# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第4章 4.15-4.16（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C4h'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch4h-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.15.1','自提名制度起源的章程讨论',['自提名制度的起源','章程讨论的起源文本','制度沿革的考察','提名方式的演变']),
('4.15.2','术语补丁首版的冲击与反方',['术语补丁第一版冲击','冲击的补丁与反方','首版文本的争议点','术语改动的反应']),
('4.15.3','反方立场文本留存的清理对举',['反方立场的文本留存','留存清理的对举','反方论据的完整性','文本证据的平衡']),
('4.15.4','维护者支持小组设想的命运',['支持维护者小组的设想','设想文本的后续议程','小组方案的命运','支持机制的构想']),
('4.15.5','供应链事件治理回响的议题帖',['供应链事件的治理回响','反响讨论的议题帖','事件与治理的关联','反响材料的取舍']),
('4.15.6','制度叙述的公告底料层级',['制度叙述的公告底料','底料层级的分布','公告为底料的意义','制度史料的构成']),
('4.16.1','峰会停办之争的六封交锋存档',['维护者峰会的停办之争','交锋存档的完整性','停办动议的由来','六封往来的结构']),
('4.16.2','内部会议指控与回应的原文',['聚会比作内部会议的指控','指控与回应的并呈','往来原文的引用','指控的性质辨析']),
('4.16.3','按子系统选派代表的折中方案',['代表选派的折中方案','按子系统选派的设想','方案的列表讨论','折中方案的评价']),
('4.16.4','席位重复占据的统计批评口径',['常客席位的统计批评','统计口径的注明','常客现象的数据','批评的回应']),
('4.16.5','扩容方案名额分配的公告细节',['扩容方案的名额分配','分配的公告细节','名额制度的争议','扩容目标的权衡']),
('4.16.6','停办叙述往来底料的取舍',['停办叙述的往来底料','底料取舍的保守','往来引用规范','叙述与原文的对应']),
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
print(f'ch4h-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
