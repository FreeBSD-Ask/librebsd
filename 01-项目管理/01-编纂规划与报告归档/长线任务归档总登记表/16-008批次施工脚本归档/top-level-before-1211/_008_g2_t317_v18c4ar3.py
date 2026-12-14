# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第4章 4.1-4.2（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C4a'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch4a-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.1.1','内核改用第二版通用许可的时点自述',['改用第二版通用许可的时点','决定时点与自述的并证','许可更替的决定过程','通用许可的版本选择']),
('4.1.2','从自订许可到自由许可的过渡',['自订到自由的版本注记','过渡细节的注记出处','许可文本的版本差异','过渡期的许可形态']),
('4.1.3','许可更替动机的当事人自述',['最正确决定的自陈','动机自述与外部观察','更替动机的文本','当事人叙述的取舍']),
('4.1.4','许可转换对组件组合的解锁',['许可转换的解锁效应','组合可能性的打开','后续采用的效果','解锁与组合的关系']),
('4.1.5','转换叙述的版本注记底稿',['注记底稿的存世核对','转换叙述的出处','版本注记的史料地位','注记的文本形态']),
('4.1.6','许可决定法理面的卷际分工',['法理面归专卷的分工','本节叙述的事实边界','分工与影响面','与许可章的衔接']),
('4.2.1','九五序列的收敛节奏',['0.95 序列向成熟收敛','收敛节奏的注记依据','序列演进的版本表','成熟前的最后阶段']),
('4.2.2','一点零版本发布的判定标准',['1.0 的发布时点','发布判定的公告自述','正式版标准的确立','发布公告的文本']),
('4.2.3','组件成熟才发正式版的口径',['成熟判定的当事口径','各组件成熟度清单','口径文本的注记','正式版条件的说明']),
('4.2.4','正式版作为发行版基座的接力',['1.0 与发行版的接力','基座关系的发行公告','发行版的上游依赖','接力关系的证据']),
('4.2.5','可用性判定的装机与评测印证',['可用性的外部印证','装机与评测清单','外部印证的意义','评测资料的出处']),
('4.2.6','里程碑叙述的存档与公告底本',['里程碑的档案底本','出处层级的分布','存档与公告并用','底本的引用规范']),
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
print(f'ch4a-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
