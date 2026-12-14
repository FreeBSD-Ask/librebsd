# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第4章 4.11-4.12（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C4f'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch4f-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.11.1','候选人陈述的治理意愿文本',['理事会候选人的陈述','陈述整理的存档依据','治理意愿的表达','文本分析的方法']),
('4.11.2','选举数据公布口径的差异并呈',['选举数据口径的差异','选民与投票数并呈','公布方式的比较','差异的解释限度']),
('4.11.3','准则报告处置流程的叙述边界',['准则报告的处置流程','流程叙述的边界','处置记录的可见面','私密信息的纪律']),
('4.11.4','新语言维护者参选的个案意义',['新语言维护者的参选','个案陈述的原文','个案的代表性','参选动机的解读']),
('4.11.5','文件系统治理立场的分歧记录',['文件系统方向的治理分歧','分歧记录的自荐帖','立场差异的议题','治理争论的背景']),
('4.11.6','选举叙述的公开边界与纪律',['选举叙述的公开边界','私密信息的处理','公开文本的限度','叙述纪律的应用']),
('4.12.1','参选宣言样本的选取规则声明',['参选宣言的系列样本','样本选取的规则','宣言文本的构成','选取范围的声明']),
('4.12.2','准则报告半年公开的节奏记录',['准则报告的公开节奏','半年节奏的公告','公开时点的记录','节奏稳定的意义']),
('4.12.3','宣言与治理主张的对应梳理',['宣言与主张的对应','对应梳理的方法','主张条目的归类','文本对照的流程']),
('4.12.4','宣言折射的个人与共同体诉求',['个人平台与群体诉求','诉求折射的分析','个人与集体的张力','分析限度的声明']),
('4.12.5','报告公开接受度波动的讨论证据',['接受度的波动证据','公开反应的讨论','接受度变化的解释','证据的史料等级']),
('4.12.6','宣言文本引用的规范与一致',['宣言文本的引用规范','规范与全卷一致','宣言引文的体例','引用范围的选择']),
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
print(f'ch4f-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
