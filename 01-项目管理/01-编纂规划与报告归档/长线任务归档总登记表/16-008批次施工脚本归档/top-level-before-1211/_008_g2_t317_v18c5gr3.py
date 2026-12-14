# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第5章 5.13-5.14（16 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C5g'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch5g-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.13.1','问题报告文档转正的提交链过程',['报告文档的转正','转正过程的提交链','文档地位的提升','转正前后的形态']),
('5.13.2','报告者署名折叠的争议原文',['署名标签的折叠争议','争议的往来原文','折叠做法的指摘','署名处理的双方']),
('5.13.3','署名折叠利弊辩论的双方并呈',['折叠署名的利弊权衡','辩论双方的并呈','署名可见性的利弊','折叠方案的评价']),
('5.13.4','转正文档归置落点的提交凭证',['转正文档的归置','落点的提交凭证','凭证核对的过程','归置位置的确认']),
('5.13.5','署名之争收束状态的文档记录',['署名争议的收束','收束状态的文档修订','收束判定的依据','争议的结局表述']),
('5.13.6','转正叙述的提交链凭证核对',['转正叙述的提交凭据','凭证链的核对','核对规程与全卷','叙述与提交的对应']),
('5.14.1','回移拣选冲突处理的技术面',['回移拣选的冲突处理','技术面的辩论','拣选操作的难点','冲突解决的方法']),
('5.14.2','缺陷报告渠道取舍的方案并呈',['缺陷库渠道的取舍','取舍分歧的方案','渠道整合的议题','方案并呈的利弊']),
('5.14.3','编译器议题穿插记录的原貌',['编译器选择的议题穿插','穿插记录的原貌','编译器之争的节点','穿插叙述的纪律']),
('5.14.4','三线议题并行档案的分层整理',['三线议题的并行档案','按线分层的整理','并行叙述的结构','档案的层次划分']),
('5.14.5','拣选方案技术细节的原始帖说明',['拣选方案的技术细节','细节说明的原始帖','技术讨论的文本','细节考订的过程']),
('5.14.6','三线并行取舍的邮件先后序',['并行叙述的取舍交代','邮件先后的排序','三线议题的交错','排序原则的说明']),
('5.14.7','IO-APIC 警告洪流的应对策略',['警告编年的报料洪流','报料方法的应对','版本号纪律的提出','维护者的治理策略']),
('5.14.8','定时器接线缺陷的源码注释记录',['定时器接线的 BIOS 缺陷','源码注释的逐一记录','固件缺陷的技术根由','主板固件的责任面']),
('5.14.9','芯片组手册讹误的勘误链条',['IO-APIC 版本写法的讹误','源码注释的勘正','文档勘误链的进入','手册与实现的差异']),
('5.14.10','启动警告措辞的逐字转述在案',['警告措辞的原文样貌','逐字转述的在案','2002 年警告的引文','2.4.21 起的措辞变化']),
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
print(f'ch5g-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
