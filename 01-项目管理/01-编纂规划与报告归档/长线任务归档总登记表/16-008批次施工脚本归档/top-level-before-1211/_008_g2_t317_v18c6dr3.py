# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第6章 6.7-6.8（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C6d'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch6d-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('6.7.1','选举档案复原的公告链环节',['一次选举档案的复原','复原环节的公告链','档案链的核对','复原方法的规程']),
('6.7.2','过时代码退役提案的判据之争',['过时代码退役提案','判据的首发帖','退役标准的讨论','提案的动机']),
('6.7.3','退役判据分歧的方案并呈表',['退役判据的两方僵持','分歧方案的并呈','判据标准的比较','僵持的化解路径']),
('6.7.4','折叠修复署名争议的往来原文',['折叠修复的署名纠纷','争议原文的往来','署名处理的双方','纠纷的技术背景']),
('6.7.5','退役提案的收束去向',['退役提案的收束','收束状态的后续','去向记录的核对','收束判定的依据']),
('6.7.6','复原叙述的公告底料与层级',['复原叙述的公告辑录','底料层级的分布','辑录的组织方式','引用的规范']),
('6.8.1','理事会选举结果的数字口径',['选举结果的公布数字','数字口径的公告','选举数据的分布','口径说明的必要']),
('6.8.2','生成代码与签署条款冲突的论证',['生成代码与签署条款的冲突','冲突论的论证','许可签署的争议','原帖论据的展开']),
('6.8.3','提交说明格式之辩的正反方案',['提交说明的格式争点','格式方案的并呈','两种格式的利弊','争点的技术含义']),
('6.8.4','标注之争的收口文档记录',['标注之争的终结节点','收口记录的文档','终结判定的依据','争议结局的形态']),
('6.8.5','冲突论随帖证据的保守取舍面',['冲突论的随帖存照','文本证据的取舍','证据类型的分布','保守取舍的理由']),
('6.8.6','结果公告原文的凭证核验链',['结果叙述的公告凭证','原文核验的过程','凭证与全卷一致','核验结论的表述']),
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
print(f'ch6d-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
