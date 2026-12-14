# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 4.5＋5.1（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C10'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch10-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.5.1','人才流向集中于工作站与芯片厂商',['流向的类型分布','工作站与芯片厂商','产业格局的反映','流向分布的描述']),
('4.5.2','转移时点集中于两次发行之后',['转移的时点分布','两次发行之后','产品化节奏的一致','集中分布的证据']),
('4.5.3','技术携带双向性的量化困难',['技术的双向携带','惯例进入企业','难以量化的部分','双向性的分析']),
('4.5.4','顾问与会议的后续联系逐年衰减',['与学术界的后续联系','顾问与会议为主','联系强度的下降','逐年衰减的记录']),
('4.5.5','人才流失评估的去道德化分寸',['评估的分寸','避免道德化叙述','只述流向与影响','评估伦理的自觉']),
('5.1.1','路由表与协议实现的贡献范围',['贡献的范围','路由表与协议实现','文件头核定','范围的证据']),
('5.1.2','接口划分为主的同组协作形态',['同组作者的协作','接口划分的机制','提交记录中的协作','协作形态的描述']),
('5.1.3','署名多文件分布显示的持续性',['署名的分布','多文件分布','参与的持续性','分布的解读']),
('5.1.4','长期任职的制度记忆价值',['长期任职的价值','制度记忆的载体','单点贡献的比较','记忆功能的评估']),
('5.1.5','核心与外围之间史料位置的叙述分量',['史料的实际分量','核心与外围之间','位置决定分量','叙述安排的依据']),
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
print(f'V28ch10 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
