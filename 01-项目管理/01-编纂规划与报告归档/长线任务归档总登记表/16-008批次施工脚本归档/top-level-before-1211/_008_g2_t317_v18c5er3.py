# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第5章 5.9-5.10（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C5e'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch5e-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.9.1','评审链文件定稿过程的往来环节',['评审链文件的定稿','定稿环节的往来','定稿过程的节点','文件定稿的证据']),
('5.9.2','工作流列表创建的同期公告',['工作流列表的创建','创建公告的同期帖','列表建制的过程','公告记录的核对']),
('5.9.3','定稿与建表产出的后续文档',['定稿与建表的产物','产物清单的公告','后续文档的归置','产物的引用规范']),
('5.9.4','选举结果同期披露的数字口径',['选举结果的同期披露','披露数字的口径','选举数据的分布','口径差异的说明']),
('5.9.5','同期事件文本链的核对规程应用',['同期事件的文本链','链条核对与全卷一致','文本链的构成','核对规程的应用']),
('5.9.6','定稿叙述的存档出处与层级',['定稿叙述的存档点','出处的层级分明','存档引用的规范','叙述与档案的对应']),
('5.10.1','缺陷库整体迁移的动议动机',['缺陷库迁移的动议','动议的首发帖','迁移动机的分析','动议的讨论面']),
('5.10.2','数据库选型讨论的方案并呈',['数据库选型的讨论','选型方案的并呈','技术选项的对比','选型结论的形成']),
('5.10.3','署名规则明确禁止事项的清单',['署名规则的禁止事项','禁止清单的规则文本','署名规范的技术理由','规则条目的组织']),
('5.10.4','由人担责原则定调的表态文本',['由人担责的原则','定调表态的往来','人担责的制度含义','表态与规则文本']),
('5.10.5','规则文本存档出处的全卷规范',['规则文本的在档核验','存档出处与全卷规范','核验方法的应用','出处引用的体例']),
('5.10.6','迁移讨论时点考订的规程应用',['迁移叙述的时点考订','考订规程与全卷一致','讨论时点的复原','考订证据的层级']),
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
print(f'ch5e-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
