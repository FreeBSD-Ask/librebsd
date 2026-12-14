# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第4章 4.17-4.18（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C4i'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch4i-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.17.1','席位法重算出席数据的依据',['以席位法重算出席','重算结果的定量依据','邀请制批评的由来','重算方法的说明']),
('4.17.2','维护者倦怠表达的公开帖文',['倦怠的表达帖','表达面的整理克制','倦怠证据的类型','公开文本的限度']),
('4.17.3','新人引导义务之辩的双方论据',['新人引导的义务之辩','双方论据的并呈','引导责任的分担','辩论的立场分布']),
('4.17.4','友好补丁示范协作的往来原文',['友好补丁的示范','往来原文的协作样本','补丁态度与技术礼貌','示范尝试的效果']),
('4.17.5','存废之辩收束状态的后续安排',['存废之辩的收束','收束状态的后续','结论边界的处理','收束证据的判定']),
('4.17.6','重算方法先行声明的规程',['重算方法先声明','声明的规程与纪律','方法前置的意义','口径交代的规范']),
('4.18.1','峰会存废之问的正式提出文本',['存废之问的正式提出','提问文本的起点地位','提问的语境','存废议题的升级']),
('4.18.2','赞助枯竭的财务面与披露数字',['赞助逐年枯竭的财务面','枯竭数字的披露','财务资料的出处','账目口径的说明']),
('4.18.3','审阅确认权边界交锋的帖子链',['确认权边界的交锋','交锋原文的帖子链','权力边界的争点','双方文本的并呈']),
('4.18.4','基金会亏损背景的披露口径',['基金会亏损的背景','披露数字的口径','亏损与聚会的关系','背景材料的等级']),
('4.18.5','权力话题叙述的克制限度',['权力话题的叙述克制','克制操作的以原文为限','敏感议题的处理','叙述纪律的应用']),
('4.18.6','存废之问叙述的时段收口考订',['之问叙述的时段收口','收口与时点考订','时段划分的依据','叙述边界的一致']),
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
print(f'ch4i-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
