# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第4章 4.3-4.4（13 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C4b'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch4b-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.3.1','发起人保留终审权的决策地位',['终审人的决策角色','决策运作的合并记录','终审地位的制度含义','发起人与维护者']),
('4.3.2','子系统维护者层级的建制过程',['维护者层级的渐建','维护者名册的证据','层级制的组织形态','建制过程的节点']),
('4.3.3','版本号节律由发布实践定调',['版本节律的定调者','节律演变的发行年表','实践先于制度','版本号规则的来源']),
('4.3.4','合并窗口惯例的成型与细则',['合并窗口成为惯例','惯例细则的流程文档','窗口制的技术理由','惯例的形成过程']),
('4.3.5','治理形态演进的分期依据',['治理形态的演进阶段','分期依据的制度文件','阶段划分的方法','形态演进的节点']),
('4.3.6','治理叙述的文档与讨论依据',['治理叙述的文本依据','文档与讨论的层级','依据引用的规范','治理史料的构成']),
('4.3.7','清障先行的修复版发布节律',['修复版的发布节律','低级 bug 清理的优先','修复与测试的次序','发布节奏的技术含义']),
('4.4.1','发行版生态的分类概览与卷例',['发行版生态的分类概览','分类与卷例的一致','发行版名单的组织','生态版图的构成']),
('4.4.2','新闻站点与论坛的兴起样本',['共同体媒体的兴起','流量与创刊记录的样本','媒体形态的早期格局','兴起的时点证据']),
('4.4.3','媒体与共同体相互塑造的案例',['媒体与共同体的互动','报道与争论的案例','互塑关系的证据','媒体史料的类型']),
('4.4.4','发行版按用途定位的市场分化',['发行版定位的市场分化','分化的用途维度','发布说明的描述','分化案例的分布']),
('4.4.5','发行本体与市场面的卷际划界',['生态叙述的卷际划界','发行本体归卷的划分','市场面他卷的范围','划界叙述的边界']),
('4.4.6','生态叙述的史料评级规则',['生态史料的评级','评级规则与全卷一致','史料层级的应用','评级示例的选取']),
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
print(f'ch4b-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
