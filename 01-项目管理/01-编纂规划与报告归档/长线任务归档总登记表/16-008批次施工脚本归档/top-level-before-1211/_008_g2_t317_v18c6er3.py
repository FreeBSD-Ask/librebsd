# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第6章 6.9-6.10（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C6e'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch6e-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('6.9.1','理事会纪要公开周期的记录',['纪要的公开周期','按期公开的节奏','发布记录的形态','公开制度的说明']),
('6.9.2','补丁第三版的流转节点',['术语补丁的第三版','流转节点的复原','补丁版本的序列','流转档案的出处']),
('6.9.3','业界对照的引入动机文本',['业界对照的引入动机','对照文本的原帖','引入做法的评价','动机的当事人表述']),
('6.9.4','缺席投票规则商榷的焦点',['缺席投票的规则商榷','辩论焦点的章程讨论','规则条文的争议','投票方式的比较']),
('6.9.5','选举资格裁量权限的纪要范围',['选举资格的裁量权限','TAB 纪要的记录范围','资格叙述的分线','裁量边界的讨论']),
('6.9.6','纪要叙述的在档位置规范',['纪要叙述的存档出处','在档位置的核对','出处与全卷一致','引用规范的应用']),
('6.10.1','组成名单的公告文本',['理事会名单的组成公告','名单文本的存档','理事会构成的记录','公告形态的说明']),
('6.10.2','纪要公开持续推动的往来',['纪要公开的推动者','推动过程的帖子往来','公开诉求的持续','推动者的论据']),
('6.10.3','继任预案连续性条款的文档依据',['继任预案的连续性条款','预案条款的文档','连续性保障的机制','预案设计的考虑']),
('6.10.4','主席人选确认的公告流程记录',['主席人选的确认流程','确认公告的存档','人选确认的步骤','流程记录的形态']),
('6.10.5','公开之辩收束状态的记录',['公开之辩的收束','收束状态的后续记录','辩论结局的判定','公开实践的定型']),
('6.10.6','预案文本在档核实的出处规范',['预案文本的在档核实','出处与全卷一致','核实方法的规程','文本引用的规范']),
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
print(f'ch6e-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
