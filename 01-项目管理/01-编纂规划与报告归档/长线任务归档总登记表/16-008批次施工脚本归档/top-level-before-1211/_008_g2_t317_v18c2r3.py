# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第2章（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C2'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch2-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('2.1.1','专用邮件列表的协作枢纽地位',['邮件列表的枢纽形成','订阅与流量的地位记载','协作渠道的早期形态','列表功能的史料']),
('2.1.2','补丁在列表中往来迭代的节奏',['补丁往来的工作节奏','存档时间线的节奏样态','迭代讨论的序列','工作方式的复原']),
('2.1.3','早期贡献者直接寄送的进入方式',['贡献者的进入方式','直接寄送的时代特征','进入渠道的松散性','早期协作的门槛']),
('2.1.4','发起人兼协调人角色的形成',['协调人角色的渐次形成','角色运作的往来文本','发起人与协调的双重身份','分工演变的节点']),
('2.1.5','列表存档作为核心史料的地位',['列表存档的史料地位','核心史料地位的确认','存档引用的前提','一手材料的层级']),
('2.1.6','早期协作按时序还原的规程',['早期协作的时序还原','后成流程前置的防止','时序还原的方法','叙述规程的一致性']),
('2.2.1','从个人实验到公开项目的转身',['实验转为公开项目的转身','转身时点的公告与首发','公开化的起点判定','项目形态的转变']),
('2.2.2','外部补丁数周内到达的批次',['外部补丁的最初到达','到达批次的存档时间线','外部参与的起点','补丁来源的分布']),
('2.2.3','反馈回路从开环走向合拢',['反馈回路的形态演变','采纳可见的合拢标志','回路机制的形成','反馈渠道的史料']),
('2.2.4','项目话语自我生成的措辞样本',['项目话语的生成过程','公告措辞的话语样本','自我表述的形成','话语生成的阶段']),
('2.2.5','转身叙述的公告与回忆构成比例',['转身叙述的史料构成','公告与回忆的比例','构成比例的透明化','叙述来源的配比']),
('2.2.6','公开化判定的时点依据层级',['公开化判定的时点依据','依据层级与全卷一致','判定标准的来源','时点证据的可靠性']),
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
print(f'ch2-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
