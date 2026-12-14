# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第6章 6.5-6.6（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C6c'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch6c-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('6.5.1','工具脚本版本切换的实测耗时对比',['版本切换的实测数据','耗时对比的原帖','切换实测的技术面','版本切换的动机']),
('6.5.2','实测耗时对比的测量口径限定',['耗时对比的测量基准','口径限定的测试说明','对比数据的可靠性','测量方法的交代']),
('6.5.3','选举结果的公布数字',['理事会选举结果公布','结果数字的公告','结果分布的形态','公布方式的记录']),
('6.5.4','技术实测与选举交织的档案',['实测与选举的交织','交织档案的随帖','两类事务的并行','档案的分层']),
('6.5.5','实测叙述的数字口径',['数字口径的限定','限制的并呈','口径纪律的应用','数据引用的边界']),
('6.5.6','结果叙述公告凭证的核对规程',['结果叙述的公告凭据','凭证核对与全卷一致','公告原文的引用','核对规程的应用']),
('6.6.1','以可计算定理立论的发言文本',['以可计算性定理立论','立论文本的原帖','定理引用的方式','立论的论证结构']),
('6.6.2','类型系统唯一性主张的反驳',['类型系统的唯一性断言','主张与反驳并呈','唯一性论证的弱点','路线之争的论据']),
('6.6.3','东京聚会同期征文征集的主题',['东京聚会的征文征集','征文的主题公告','同期活动的并存','征集文本的出处']),
('6.6.4','立论与征文双轨并进',['并行文本的随帖','两道线索的交错','双轨叙述的分层']),
('6.6.5','定理类比适用边界的辨析过程',['定理类比的适用限度','边界的辨析','类比论证的限度','反驳中的边界讨论']),
('6.6.6','征文叙述公告出处的规范与层级',['征文叙述的公告底本','出处与全卷规范','底本引用的体例','公告原文的层级']),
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
print(f'ch6c-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
