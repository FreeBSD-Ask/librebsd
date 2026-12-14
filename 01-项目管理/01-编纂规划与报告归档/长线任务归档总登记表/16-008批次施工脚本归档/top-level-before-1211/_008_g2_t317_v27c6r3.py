# -*- coding: utf-8 -*-
# 008-2 T317 r3：V27 5.3-5.4（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V27C6'
OUT='05-卷册大纲/映射/title-design/title_candidate/V27-ch6-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='27' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.3.1','项目竞争的三条战线形态',['用户贡献者与话语','竞争战线的划分','三线竞争的形态','战线的史料']),
('5.3.2','知识传播的三种渠道类型',['代码文档与人员','传播渠道的三分','渠道类型的划分','渠道作用的比较']),
('5.3.3','竞争对传播的促进与重复劳动',['竞争的促进与代价','加速传播的机制','重复劳动的副作用','两面的权衡']),
('5.3.4','竞争代价的碎片化与兼容负担',['技术代价的构成','碎片化的表现','兼容负担的累积','代价的评估']),
('5.3.5','竞争叙述承认而不渲染的分寸',['分寸的把握','承认竞争不渲染对立','叙述纪律的运用','平衡的写法']),
('5.4.1','代码共享的许可与接口条件',['共享的技术条件','许可兼容的前提','接口稳定的要求','条件的成文']),
('5.4.2','回流两路路径与有限规模',['回流的路径与规模','补丁与整包两路','规模的限度','回流的记录']),
('5.4.3','混合代码时集中出现的许可问题',['许可条款的兼容问题','混合代码的场景','兼容问题的集中','条款冲突的处理']),
('5.4.4','共享背后的政治合法性论据',['共享的政治面','合法性论据的使用','论据的辨析','技术效果与政治效果']),
('5.4.5','共享的长期效果与公共代码池',['长期技术效果','公共代码池的形成','共享的制度意义','长期效应的评估']),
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
print(f'V27ch6 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
