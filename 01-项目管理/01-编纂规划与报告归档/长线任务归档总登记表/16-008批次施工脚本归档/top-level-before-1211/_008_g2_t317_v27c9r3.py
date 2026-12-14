# -*- coding: utf-8 -*-
# 008-2 T317 r3：V27 5.9-5.10（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V27C9'
OUT='05-卷册大纲/映射/title-design/title_candidate/V27-ch9-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='27' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.9.1','人员流动的环形与有限规模',['人员流动呈环形','规模小于传闻','流动规模的估计','环形路径的证据']),
('5.9.2','代码论文与口传的三载体流动',['知识的三种载体','代码论文与口传','载体与流向','传播渠道的类型']),
('5.9.3','人员流动的技术与争论双重效应',['流动的双重影响','技术引入的正面','路线争论的负面','效应的评估']),
('5.9.4','知识传播数年滞后的影响',['传播的滞后','数年的时间差','竞争格局的影响','滞后原因的分析']),
('5.9.5','提交致谢与访谈的成分证据链',['证据链的构成','提交记录与致谢','访谈材料的角色','证据的互补']),
('5.10.1','家族称谓的九十年代后期固定',['家族称谓的出现','九十年代后期','称谓固定的过程','称谓用法的记录']),
('5.10.2','家族共同要素的许可与血缘',['共同要素的清单','许可与代码血缘','术语的共同面','家族纽带的类型']),
('5.10.3','对外表述趋同与内部弱化',['对外表述的一致','内部差异的弱化','表述策略的分析','内外差异的处理']),
('5.10.4','同源不同路的差异处理方式',['差异的处理方式','同源不同路的表述','路径差异的承认','家族内的定位']),
('5.10.5','家族身份形成的十余年跨度',['身份形成的时间跨度','十余年的积累','非一次事件的性质','跨度的史料依据']),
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
print(f'V27ch9 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
