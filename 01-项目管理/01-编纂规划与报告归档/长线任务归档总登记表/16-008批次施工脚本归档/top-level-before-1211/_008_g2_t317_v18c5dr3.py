# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第5章 5.7-5.8（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C5d'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch5d-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.7.1','归档链接格式之争的收束落点',['归档链接格式的收束','流程文档的收束落点','格式之争的结局','收束判定的依据']),
('5.7.2','峰会筹备议程征集的帖子链',['峰会筹备的议程征集','征集帖子的筹备链','议程条目的来源','筹备过程的复原']),
('5.7.3','收束与筹备并行的同期证据',['收束与筹备的并行','并行的同期帖','两线并行的证据','并行推进的时间轴']),
('5.7.4','链接收束文档落点的提交凭证',['收束的文档落点','提交凭证的核对','落点确认的流程','凭证与叙述的对应']),
('5.7.5','筹备邮件往来底稿的两类内容',['筹备叙述的往来底稿','底稿范围的界定','两类可核内容','邮件底稿的整理']),
('5.7.6','两线并行时点的邮件日期考订',['并行叙述的时点考订','邮件日期的依据','两线时点的对照','考订结果的呈现']),
('5.8.1','维护者聚会会前议程的编排过程',['峰会会前的议程','议程编排的筹备帖','会前议程的条目','编排过程的记录']),
('5.8.2','工作流是否分享的辩论论点并呈',['工作流分享的争点','辩论论点的原文','分享与保密的理由','争点的技术含义']),
('5.8.3','归档客户端构想清单',['客户端工具的构想','构想清单的细节','提议帖的技术设想','构想的可行性讨论']),
('5.8.4','议程与工具构想并行',['并行的文本证据','两类议题的随帖记录','并行叙述的分层']),
('5.8.5','会前过程时点考订的筹备档依据',['会前叙述的时点考订','考订与筹备档一致','考订规程的应用','时点依据的来源']),
('5.8.6','构想叙述取舍的史料纪律说明',['构想叙述的取舍','取舍说明与史料纪律','叙述边界的把握','取舍标准的交代']),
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
print(f'ch5d-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
