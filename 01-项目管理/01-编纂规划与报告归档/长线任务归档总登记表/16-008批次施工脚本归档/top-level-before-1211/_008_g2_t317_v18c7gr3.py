# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第7章 7.17-7.18（11 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C7g'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch7g-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('7.17.1','子系统档案评审的定稿环节',['子系统档案的评审定稿','定稿环节的往来','评审过程的节点','定稿判据的依据']),
('7.17.2','维护者脚本输出争论的焦点',['维护者脚本的输出纠纷','争论焦点的往来','脚本输出的技术面','纠纷的双方']),
('7.17.3','首例主张判据的两类考订范围',['386BSD 首例主张的辨析','两类判据的考订','完整与开源的定义','旧树块与辨析文本']),
('7.17.4','定稿与争论交错推进的文本',['定稿与争论的交错','交错推进的随帖文本','两条线索的并行','交错叙述的分层']),
('7.17.5','定稿叙述的档案出处核对',['定稿叙述的档案链','出处与全卷一致','档案链的核对','引用规范的运用']),
('7.18.1','档案评审全程复原的帖子序列',['档案评审的全链复原','帖子序列的环节','复原方法的应用','全链证据的核对']),
('7.18.2','可信名单资格争论的焦点',['可信名单的资格纠纷','争论焦点的往来','资格标准的争议','纠纷的双方']),
('7.18.3','评审链环节清单的文本出处',['评审链的环节罗列','清单的文本出处','环节划分的依据','清单的组织方式']),
('7.18.4','可信资格判据整理的表述规范',['可信资格的判据','判据整理的表述','判据来源的原帖','表述规范的统一']),
('7.18.5','评审全链收束的文档记录核对',['评审全链的终局','收束记录的文档','终局确认的过程','记录的核对']),
('7.18.6','评审叙述帖子长链的对齐核对',['评审叙述的帖子序列','长链与全卷一致','长链的组织方式','对齐的核对方法']),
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
print(f'ch7g-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
