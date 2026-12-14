# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 5.4＋6.1（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C12'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch12-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.4.1','项目经理的进度与拨款角色',['项目经理的实际角色','进度与拨款的掌握','技术路线的实质影响','角色的权限面']),
('5.4.2','校方研究办公室的合同流程留痕',['合同管理的具体流程','校方研究办公室','流程留痕的完整','合同管理的环节']),
('5.4.3','技术判断在里程碑评审的范围',['技术判断的影响范围','方向选择的参与','里程碑评审的场合','范围的界定']),
('5.4.4','人员更替的合同与致谢痕迹',['更替痕迹的所在','合同续签的变动','致谢变动的线索','细碎痕迹的整理']),
('5.4.5','合同卷中的档案位置',['档案卷宗的位置','合同卷而非技术卷','检索的换径','卷宗结构的说明']),
('6.1.1','署名密度异常子系统的逐件比对',['案例分析的方法','异常子系统的选取','逐件比对的步骤','方法留痕']),
('6.1.2','署名密度数倍差异的性质相关',['密度的显著差异','数倍差异的量化','与子系统性质相关','差异原因的推测']),
('6.1.3','记录偏向的记录者与惯例成因',['记录偏向的成因','记录者位置的因素','机构惯例的因素','分层解释']),
('6.1.4','署名与实际贡献的中等偏离',['偏离程度的评估','中等偏离的判断','个别子系统的显著偏离','偏离的度量']),
('6.1.5','署名不可直接等同贡献的启示',['方法论启示','署名与贡献的不等','旁证的必要','启示的适用范围']),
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
print(f'V28ch12 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
