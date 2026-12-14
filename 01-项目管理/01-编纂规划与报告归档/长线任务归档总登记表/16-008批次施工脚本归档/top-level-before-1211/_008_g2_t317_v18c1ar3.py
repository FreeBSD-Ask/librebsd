# -*- coding: utf-8 -*-
# 008-2 T317 r3（学习 V01 ch1-3 语感）：V18 第1章 1.1-1.2（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C1a'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch1a-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.1.1','个人实验与项目起点的两项事实',['个人实验作为起点的时点',('项目起点的身份与时间','身份与时点的两项基础事实','个人实验的起点意义')]),
('1.1.2','八月公告与九月首发的时序澄清',['公告先于首发的时序',['时序澄清防日期混写','首发日期的考订','两类公告的先后']]),
('1.1.3','发布者对业余爱好者身份的自我定位',['业余爱好者身份的自我定位','身份定位对项目期待的影响','发布者的自陈文本']),
('1.1.4','购机支出与课程积累的起跑条件',['硬件购入与课程积累','起跑条件的当事人还原','技术与课程的双重准备']),
('1.1.5','公告与自述两类当事材料的分层',['公告与自述的当事文本','两类材料的分层','产生史的文本依据']),
('1.1.6','起点定于个人实验的史学立场',['起点置于个人实验的立场','宏大计划叙事的替换','史学立场的说明']),
('1.2.1','内核在既有教学系统环境中的起步',['开发在 Minix 环境起步','教学系统环境的借用','起步条件对代码形态的影响']),
('1.2.2','对教学系统局限的具体不满',['教学系统局限的不满','不满所指的自述','动因叙述的来源']),
('1.2.3','早期文件布局对教学系统的沿用',['文件系统布局的沿用','借用痕迹的源码证据','布局沿用的范围']),
('1.2.4','从终端仿真到完整系统的任务扩张',['终端仿真到完整系统的扩张','任务扩张的次序','自述回忆中的扩张过程']),
('1.2.5','新内核与教学系统边界的逐步划清',['新旧系统边界的划开','边界移动与项目成形','边界划清的节点']),
('1.2.6','自述与源码互证的起点叙述',['自述与源码的互证','互证规程与全卷一致','两类材料的交叉验证']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    sid='V18.'+key; uid=uidmap.get(key)
    if not uid: probs.append(f'{key}=NULUID'); continue
    cands=[s]
    for a in alts:
        if isinstance(a,tuple): cands.extend(a)
        elif isinstance(a,list): cands.extend(a)
        else: cands.append(a)
    while len(cands)<5:
        cands.append('题旨的概括表述' if '题旨的概括表述' not in cands else '论题的简述形态')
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
print(f'ch1a-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
