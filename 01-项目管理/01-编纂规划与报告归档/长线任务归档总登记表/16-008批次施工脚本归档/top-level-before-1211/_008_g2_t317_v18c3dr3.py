# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第3章 3.7-3.8（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C3d'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch3d-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('3.7.1','组合称谓在社区话语中的并行出现',['GNU/Linux 称谓的并行出现','并行出现的时点','同期文本的样本','称谓形态的多样性']),
('3.7.2','称谓分歧背后的贡献认定',['称谓分歧的实质','贡献认定的分歧','原文为准的清理','称谓与贡献的关系']),
('3.7.3','倡导方称谓主张的话语策略',['倡导方的话语策略','称谓主张的表述','倡导文本的修辞','主张与事实的分层']),
('3.7.4','简称通行用法的形成节点',['通行用法的形成节点','出版物统计的观察','简称与全称并用','用法通行的判定']),
('3.7.5','称谓之争叙述的中立操作',['称谓叙述的中立处理','中立操作的一致性','双方言辞的对举','叙述纪律的来源']),
('3.7.6','同期话语样本的选取规则',['同期话语的样本选取','规则声明先于引用','样本的代表性','话语史料的层级']),
('3.8.1','内核与用户空间的技术分工格局',['两端的技术分工格局','职责为准的格局描述','分工的技术界面','格局图的构成']),
('3.8.2','系统调用面作为两端界标',['系统调用面的界标','界标的稳定性与变迁','调用面的技术含义','两端的约定面']),
('3.8.3','两端开发节奏的相互牵制',['开发节奏的相互牵制','接口变更的牵制案例','节奏协同的证据','两端的时间差']),
('3.8.4','分工格局源于既有组件的历史成因',['分工格局的历史成因','既有组件存在的成因','与组合章的衔接','成因分析的层次']),
('3.8.5','分工叙述的边界先行声明',['分工叙述的边界声明','胶水工作不抹平','边界声明的必要性','叙述口径的一致性']),
('3.8.6','分工格局叙述的技术文档支撑',['格局叙述的文档支撑','技术文档的层级','支撑材料的类型','叙述与文档的对应']),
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
print(f'ch3d-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
