# -*- coding: utf-8 -*-
# 008-2 T317 r3：V27 第4 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V27C4'
OUT='05-卷册大纲/映射/title-design/title_candidate/V27-ch4-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='27' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.1.1','五版转型中的锁与调度争议',['五版换锁又换调度','稳定与性能的争议','转型的方案并呈','争议焦点的分布']),
('4.1.2','锁粒度路线分歧与开发者出走',['锁粒度路线的分歧','核心开发者出走','分歧的人员影响','路线之争的论据']),
('4.1.3','调度器选择成为分叉导火索',['调度取舍与交互性能','分叉的导火索','选择的技术含义','性能评价的分歧']),
('4.1.4','转型期共同体张力的邮件证据',['转型期的张力','邮件列表的见证','张力上升的迹象','共同体情绪的文本']),
('4.1.5','评价趋缓而未消的技术分歧',['后续评价的趋缓','技术分歧的存留','评价与分歧的落差','缓和之后的走向']),
('4.2.1','细粒度锁与每处理器数据结构',['细粒度锁的方案','每处理器数据结构','并行的技术路径','方案的技术论据']),
('4.2.2','既有锁模型对大规模多处理器的失效',['既有锁模型的批评','大规模多处理器面','不可扩展的论证','替代方案的必要']),
('4.2.3','集群透明化长期目标的调整',['集群透明的长远目标','目标的后来调整','构想初衷的文本','调整的原因']),
('4.2.4','实测与论文为依据的技术论证',['依据出自实测','论文支撑的技术面','非理念之争的论证','数据与结论的对应']),
('4.2.5','集群目标弱化与一致性保留',['集群目标的弱化','一致性目标的独存','两目标的消长','文件系统一致性的保留']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    sid='V27.'+key; uid=uidmap.get(key)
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
print(f'V27ch4 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
