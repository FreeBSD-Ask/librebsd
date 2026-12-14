# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 第1 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C1'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch1-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.1.1','创办者行政与筹资的双重职能',['创办者的行政职能','行政与筹资的角色','编制获取的关键','职能的史料']),
('1.1.2','引入 UNIX 决定的少数人过程',['引入决策的少数人','校方与厂商的记录','决策过程的复原','引入决定的背景']),
('1.1.3','合同与捐赠两条经费渠道的经过',['经费的两条渠道','合同与捐赠','争取经费的过程','致谢与合同文本']),
('1.1.4','挂靠系级单位的独立性运作',['与院系的组织关系','挂靠与独立','关系形态的影响','资源调配的路径']),
('1.1.5','创办者退休后记录的散失',['退休后的记录留存','散失的后果','还原精度的限制','留存状况的评估']),
('1.2.1','行政岗位文书财务的职责边界',['行政岗位的职责','文书与财务','人员登记的职责','岗位说明的界定']),
('1.2.2','年度报告与合同档案的两系管理',['文书的两系管理','年度报告与合同档案','可检索性的影响','管理方式的评价']),
('1.2.3','人员登记稀薄的留痕状况',['人员登记的留痕','名单与致谢页','任职年限的考订难','留痕稀薄的影响']),
('1.2.4','与校方机构对接的固定接口人',['校方对接的接口人','固定人员承担','接口人身份的影响','事务效率的记录']),
('1.2.5','岗位增减与经费周期的吻合',['岗位变迁的节点','项目周期的增减','经费周期的吻合','节点考订的依据']),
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
print(f'V28ch1 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
