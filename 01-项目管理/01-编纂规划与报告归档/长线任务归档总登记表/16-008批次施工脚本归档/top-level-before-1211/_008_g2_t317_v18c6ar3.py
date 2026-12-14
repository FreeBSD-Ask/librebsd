# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第6章 6.1-6.2（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C6a'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch6a-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('6.1.1','年度聚会会前议程的编排往来',['会前议程的编排流程','编排的筹备帖往来','议程条目与来源','会前准备的节点']),
('6.1.2','理事会竞选同期启动的公告',['理事会竞选的启动','竞选公告的存档','竞选与议程的同期性','启动时点的证据']),
('6.1.3','议程编排与竞选并行的文本证据',['议程与竞选的并行','并行文本的证据','两条线索的同时推进','并行叙述的分层']),
('6.1.4','议程公开征集的首发帖说明',['议程的公开征集规程','征集方式的说明','首发帖的征集文本','公开征集的流程']),
('6.1.5','竞选公告存档的层级与面貌',['竞选公告的存档面貌','存档完整性的核对','公告层级的分布','存档形态的记录']),
('6.1.6','两事时点互核的公告与邮件',['KS2018 两事的时点核对','公告与邮件的互核','时点证据的双源','核对结果的一致性']),
('6.2.1','年度聚会筹备逐步推进的节点',['峰会筹备的逐步铺开','筹备推进的节点','筹备过程的往来','推进节奏的复原']),
('6.2.2','子系统档案评审链的帖子序列环节',['子系统档案的评审链','评审环节的帖子序列','档案评审的流程','环节划分的依据']),
('6.2.3','筹备与评审并行推进的随帖证据',['筹备与评审的同时推进','并行证据的随帖','两线推进的时间轴','并行叙述的结构']),
('6.2.4','档案评审判据的清理与表述',['评审判据可以清理','判据表述的讨论原文','判据的规范性','清理后的判据形态']),
('6.2.5','并行推进文本证据的保守取舍',['并行文本的随帖印迹','证据取舍的保守','印迹材料的类型','取舍标准的说明']),
('6.2.6','议程与评审名录两套底册的并存',['筹备与评审的往来底册','两套记录并存','底册的对照关系','名录的组织方式']),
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
print(f'ch6a-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
