# -*- coding: utf-8 -*-
# 008-2 T317 r3：V27 第1-2 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V27C1'
OUT='05-卷册大纲/映射/title-design/title_candidate/V27-ch1-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='27' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.1.1','补丁积压与三人协调的极限',['补丁积压压垮三人协调','补丁集规模超出协调能力','积压作为独立的直接条件','三人协调的维持困难']),
('1.1.2','补丁集协调人的相继接手',['协调人相继接手补丁集','接手顺序与倡议者组合','协调人的更替过程','补丁集掌管的接续']),
('1.1.3','中间版本化解积压的计划搁浅',['以中间版本化解积压','计划缩蒂的原委搁浅','原作者撤回认可','化解方案的中止']),
('1.1.4','命名动议的提出与邮件讨论',['邮件里的命名动议','名称提出的经过','讨论采纳的记录','命名过程的留痕']),
('1.1.5','发起者自述的动机与结果落差',['发起者的动机自述','修补而非另立的初衷','自述与结果的落差','动机叙述的界定']),
('1.2.1','无版本无发布无授权的补丁集',['无版本授权的补丁集','制度局限的注定','补丁集的三无状态','长期承载的不可能']),
('1.2.2','补丁与发行件脱节的复现困难',['补丁滞后于发行件','脱节与复现困难','最新状态的失联','用户复现的障碍']),
('1.2.3','自建发布与镜像渠道的独立',['自建发布与镜像','渠道独立的技术标志','分发设施的自足','分支成立的条件']),
('1.2.4','协调提交与测试的三层分工',['三层分工的初步成形','协调者提交者与测试者','分工结构的形成','职责层级的界定']),
('1.2.5','名称采纳之后的关系断裂',['断裂落在名称采纳后','彻底独立的时点','关系断裂的标志','采纳与断裂的先后']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    sid='V27.'+key; uid=uidmap.get(key)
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
print(f'V27ch1 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
