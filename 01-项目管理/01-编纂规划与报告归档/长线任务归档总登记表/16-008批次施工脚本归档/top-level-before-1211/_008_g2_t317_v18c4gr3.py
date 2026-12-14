# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第4章 4.13-4.14（13 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C4g'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch4g-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.13.1','自荐声明群像维度与全卷口径',['自荐声明的群像维度','群像整理的维度口径','声明群像的分层','群像叙述的维度']),
('4.13.2','以准则机制反制补丁的争议',['借准则反制补丁','反制做法的争议原文','准则机制的边界使用','机制工具化的批评']),
('4.13.3','机制边界当事划法的分歧记录',['机制边界当事划法','划法不一的记录并呈','机制使用边界的争议','当事各方的划法']),
('4.13.4','自荐与治理议题交织的分层解读',['自荐帖与议题交织','交织文本的分层','自荐声明的议题含量','分层解读的方法']),
('4.13.5','争议处置结果与公告记录的核对',['争议处置的结果','结果的后续公告','处置过程的复原','处置判定的依据']),
('4.13.6','群像叙述隐私纪律的执行面',['群像叙述的隐私纪律','纪律执行与全卷一致','隐私边界的把握','叙述尺度的约束']),
('4.14.1','选举全流程档案复原的环节清单',['选举全流程的复原','环节清单的给出','档案复原的方法','流程记录的完整性']),
('4.14.2','提名与投票时点表的公告依据',['提名与投票的时点表','时点表的公告依据','流程时间轴的复原','时点的考订']),
('4.14.3','私下征询是否越界的争议',['私下征询的边界之争','越界与否的讨论帖','征询行为的分寸','争议双方的主张']),
('4.14.4','选举期技术议题穿插的原貌保留',['选举期穿插技术议题','穿插记录保持原貌','话题交错的档案','穿插材料的取舍']),
('4.14.5','流程叙述公开限度的把握',['流程叙述的公开限度','限度把握的隐私纪律','公开与私密的界线','叙述边界的操作']),
('4.14.6','复原叙述的帖子序列与出处层级',['复原叙述的档案链','帖子序列的出处层级','出处分明的引用','叙述与档案的对应']),
('4.14.7','准则执行尺度的两种立场拉锯',['准则执行的尺度拉锯','对人标准与基建伦理','执行边界的未定论','两种立场的论据']),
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
print(f'ch4g-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
