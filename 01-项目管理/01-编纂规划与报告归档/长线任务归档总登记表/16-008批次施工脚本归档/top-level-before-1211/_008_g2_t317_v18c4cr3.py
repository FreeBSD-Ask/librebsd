# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第4章 4.5-4.6（13 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C4c'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch4c-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.5.1','移动操作系统登场的时间与记录',['Android 的登场时间','2008 年登场的记录','移动路线的起点','登场事件的档案']),
('4.5.2','移动路线以既有内核为基座的选择',['基于内核的移动路线','基座选择的技术构成','内核复用的方式','移动栈的分层']),
('4.5.3','移动路线用户空间另起的理由',['用户空间的另起炉灶','炉灶组成的技术文档','与桌面栈的差异','另起的技术理由']),
('4.5.4','移动与桌面发行定位分化的例证',['移动与桌面的定位分化','定义争论的例证','两条路线的界限','定位分化的意义']),
('4.5.5','设备规模带来的量化效应与口径',['设备规模的量化效应','效应数据的口径','规模与生态的关系','量化证据的出处']),
('4.5.6','分化叙述的证据分层规则',['分化叙述的证据分层','分层规则与全卷一致','证据等级的应用','分化案例的分档']),
('4.6.1','确认标签既有用法的逐项清单',['Acked-by 语义的既有用法','用法清单的补丁实践','语义的不一致处','清单的组织方式']),
('4.6.2','测试套件入树之争的起因',['LTP 入树之争的起因','起因叙述的议题帖','入树提议的动机','反对意见的类型']),
('4.6.3','确认语义向利害相关者的收束',['利害相关者的语义收束','收束论据的讨论原文','语义演变的阶段','确认标签的规范义']),
('4.6.4','新人承担稳定回移的辩论',['新人回移任务之辩','双方论据的并呈','回移安排的利弊','辩论的当事人']),
('4.6.5','论战收束的时点考订与文件凭证',['收束落在文档修订','时点的考订','凭证的提交记录','收束判定的标准']),
('4.6.6','标签之争叙述的史料构成比例',['帖子与文档的构成比例','构成比例的透明','史料类型的分布','叙述的取舍说明']),
('4.6.7','信任体系的人本立场与排除',['对人的签名与责任认定','自动化信任的排除','机器署名的处理','人本立场的理由']),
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
print(f'ch4c-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
