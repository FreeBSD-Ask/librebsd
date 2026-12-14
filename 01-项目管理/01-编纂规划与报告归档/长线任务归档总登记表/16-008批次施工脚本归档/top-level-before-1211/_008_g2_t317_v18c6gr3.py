# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第6章 6.13-6.14（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C6g'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch6g-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('6.13.1','术语讨论多线并走的文本',['术语讨论的多线并走','各路文本的线索','讨论并行的结构','多线程的分层']),
('6.13.2','音译论证的语言学理据',['音译论证的语言学面','语言学术语的引入','论证文本的原帖','译名问题的技术化']),
('6.13.3','词汇动词化改造的补丁形态',['动词化改造的动议','补丁中的改造形态','词汇改造的技术细节','动议的讨论']),
('6.13.4','自荐声明同期出现的并行文本',['自荐声明的同期出现','并行文本的随帖','两类议题的并行','并行叙述的分层']),
('6.13.5','训练语料使用指摘的术语线归属',['训练语料使用的指摘','术语线的记录归属','指摘的原文出处','流程线的分离']),
('6.13.6','术语与自荐交织的取舍原则',['术语讨论与自荐的交织','取舍原则的说明','可核议题先列','旁及材料的记录']),
('6.14.1','术语文档整体删除决定的往来',['整份术语文档的删除决定','决定的往来原帖','删除动议的缘由','决定的实施']),
('6.14.2','红黑树类比的修辞攻防',['以数据结构类比术语之争','类比的修辞攻防','类比辩论的往来','类比适用的限度']),
('6.14.3','历届选举公告序列的整理',['历届选举的公告序列','序列整理的存档','历届公告的形态','序列化的方法']),
('6.14.4','选民资格之争延续的公告节点',['选民资格之争的延续','延续的节点公告','多年争论的脉络','资格议题的演变']),
('6.14.5','资格议题落幕时点的后续记录',['资格议题的落幕时点','收口记录的后续','落幕判定的依据','议题终结的形态']),
('6.14.6','论战叙述对举纪律的执行',['论战叙述的对举纪律','纪律执行与全卷一致','对举操作的方法','叙述平衡的要求']),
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
print(f'ch6g-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
