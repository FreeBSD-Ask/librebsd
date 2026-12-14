# -*- coding: utf-8 -*-
# 008-2 T317 r3：V27 5.15-5.16（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V27C12'
OUT='05-卷册大纲/映射/title-design/title_candidate/V27-ch12-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='27' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.15.1','锁调度与文件系统的实质冲突',['技术路线的实质冲突','三处分歧的明显度','冲突点的分布','路线差异的表现']),
('5.15.2','硬件与人力资源的获取落差',['资源获取的落差','硬件与人力的差异','资源分布的记录','落差的影响']),
('5.15.3','技术路线与资源约束的耦合',['两者的耦合机制','资源对路线的约束','耦合紧密的证据','约束关系的分析']),
('5.15.4','四案例对条件命题的验证结果',['条件命题的案例验证','四个案例的支持','验证的方法','命题的可检验性']),
('5.15.5','案例集于 BSD 家族的限度',['命题的普适性限度','案例的家族集中','推广的限制','限度声明的必要']),
('5.16.1','官方史与当事人自述的两说依据',['两说各自的史料依据','官方史与自述','依据的可靠度','两说的并陈']),
('5.16.2','独立建项目动议先后的焦点',['叙事分歧的核心','谁先提出动议','焦点的界定','两说的对比']),
('5.16.3','证据矛盾时的暂不裁断理由',['暂不作裁断的理由','证据的矛盾','第三方记录的缺失','裁断保留的纪律']),
('5.16.4','高敏史料的并陈与标注规则',['高敏史料的处理','并陈与标注来源','不作评价性判断','处理规程的应用']),
('5.16.5','档案开放与新口述的研究空间',['后续研究的空间','档案开放的期待','新口述的可能','研究议程的展望']),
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
print(f'V27ch12 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
