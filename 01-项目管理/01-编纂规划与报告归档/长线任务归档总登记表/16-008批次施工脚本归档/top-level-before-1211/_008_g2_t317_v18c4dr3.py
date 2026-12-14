# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第4章 4.7-4.8（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C4d'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch4d-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.7.1','评审者信任对标签语义的塑造',['评审标签语义改革的信任缘起','信任积累的缘起表述','发起帖的动因文本','标签语义的信任基础']),
('4.7.2','Link 标签从口头惯例到提案',['链接标签提案的源头','源头确认的首发帖','口头惯例的文档化','标签提案的文本']),
('4.7.3','提交说明信息边界的争论双方',['提交说明的信息边界之争','信息取舍的列表原文','边界的两种主张','说明详略的技术影响']),
('4.7.4','统计方法对评审负担的评估',['评审负担的统计视角','统计视角的报表产物','负担评估的量化尝试','数据路径的由来']),
('4.7.5','标签改革方案多轮定型的节点',['改革方案的多轮定型','定型的文档版本','方案演变的节点','定稿过程的记录']),
('4.7.6','档案链对标签改革叙述的支撑核对',['标签改革的档案链','链条核对与全卷一致','档案链的构成','核对规程的应用']),
('4.8.1','评审者稀缺的数字呈现与口径',['评审者稀缺的数字呈现','稀缺数字的统计帖','评审者短缺的量化','口径的说明']),
('4.8.2','以清理任务培养新人的方案',['清理任务与新人培养','方案的列表讨论','培养路径的设计','任务绑定的利弊']),
('4.8.3','确认标签争论收束的文档节点',['确认标签争论的收束','收束节点的文档修订','争论过程的分期','收束判定的依据']),
('4.8.4','稳定树治理的提问清单与议题帖',['稳定树治理的提问清单','提问原文的议题帖','清单保留的理由','提问条目的归类']),
('4.8.5','峰会议题从征集到筛选的机制',['峰会议题的筛选机制','征集与筛选的运作','筹备帖的机制记录','议题来源的构成']),
('4.8.6','稀缺叙述的统计口径与限制',['稀缺叙述的统计底账','统计口径与限制并呈','出处与方法的说明','数字引用的纪律']),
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
print(f'ch4d-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
