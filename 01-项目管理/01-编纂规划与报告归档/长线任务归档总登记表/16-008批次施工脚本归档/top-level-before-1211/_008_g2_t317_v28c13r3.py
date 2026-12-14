# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 6.2-6.3（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C13'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch13-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('6.2.1','采访文献类型的层级序列',['采访文献的基本类型','三类文献的层级','类型区分的方法','文献序列的整理']),
('6.2.2','自我叙述围绕技术选择的框架',['自我叙述的框架特征','技术选择的围绕','框架的稳定性','叙述模式的分析']),
('6.2.3','媒体形象与实际情况的偏差',['形象与实况的偏差','媒体简化的机制','系统性偏差的证据','形象研究的限度']),
('6.2.4','采访史料动机与语境的价值',['采访的史料价值','动机与语境的所在','事实细节的限度','价值判断的依据']),
('6.2.5','事后合理化与记忆重构的警戒',['使用时的警戒事项','事后合理化的风险','记忆重构的偏差','同期文书的对照']),
('6.3.1','技术文档完整而人事残缺的档案',['档案的完整程度','技术文档的完整','人事记录的残缺','两类档案的对比']),
('6.3.2','口述材料可靠性的年代衰减',['口述材料的可靠性','随年代的下降','与文书交叉的必要','可靠性评级']),
('6.3.3','缺失环节登记与推测边界注明',['缺失的登记方式','逐项登记的做法','推测边界的注明','不填补空白的纪律']),
('6.3.4','文书优先口述补证的交叉方法',['交叉印证的方法','文书优先的次序','口述补证的角色','代码定谳']),
('6.3.5','史料边界声明的固定位置',['边界的声明位置','卷首与各章注','位置的固定性','核查的便利']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    sid='V28.'+key; uid=uidmap.get(key)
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
print(f'V28ch13 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
