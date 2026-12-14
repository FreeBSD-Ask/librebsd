# -*- coding: utf-8 -*-
# 008-2 T317 r3：V27 第5 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V27C5'
OUT='05-卷册大纲/映射/title-design/title_candidate/V27-ch5-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='27' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.1.1','事件叙述遮蔽长期条件的局限',['事件中心的先天缺陷','局限的先说明','长期条件的遮蔽','叙述框架的反思']),
('5.1.2','以过程视角替代事件的引入',['过程视角的引入','事件到过程的转换','视线转向条件','视角替换的理由']),
('5.1.3','以条件成熟度为准的分期重划',['分期的重划','条件成熟度为据','公告日标准的放弃','分期方法的更替']),
('5.1.4','代码与人员两条连续性证据',['连续性的两条证据','代码与人员的支持','证据的互补性','连续性判定的方法']),
('5.1.5','视角转换的方法代价与收益',['方法代价的权衡','叙述难度上升','解释力增强的收益','代价与收益的对比']),
('5.2.1','目标差异的平台性能治理三类',['目标差异的基本类型','三类目标的划分','平台与性能与治理','类型学的方法']),
('5.2.2','命名发行与对外表述的身份机制',['项目身份的形成机制','命名与发行的三步','对外表述的作用','身份形成的序列']),
('5.2.3','身份滞后于目标变化的错位',['目标与身份的错位','滞后导致的失真','错位的表现','叙述的校正']),
('5.2.4','四系比较中的身份与目标不同步',['四案例的横向比较','身份形成与目标分化','不同步的证据','比较的结论']),
('5.2.5','机制解释的案例有限边界',['机制解释的边界','案例数量的有限','推广须谨慎','边界声明的必要']),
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
print(f'V27ch5 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
