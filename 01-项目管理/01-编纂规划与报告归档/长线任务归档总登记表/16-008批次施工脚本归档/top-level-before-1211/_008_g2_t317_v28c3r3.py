# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 第3 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C3'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch3-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('2.1.1','内核重写的一人主导身份',['内核重写的作者','一人主导的完成','文档与回忆的一致','作者身份的证据']),
('2.1.2','编辑与命令解释器的多重作者性',['工具程序的多作者','多人增补的形态','作者性的多重状态','增补者的分布']),
('2.1.3','离开伯克利与创业的同步节点',['离开的时间节点','与创业的同步','机构年表的核定','节点的考订']),
('2.1.4','创业与学术之间不截然的分界',['创业与学术的分界','顾问身份的维系','分界的不截然','两栖角色的记录']),
('2.1.5','署名争议少见存在的史料',['署名争议的少见','争议存在的证据','邮件与致谢页','史料状况的评估']),
('2.2.1','文件系统论文的四人合署',['论文的写作分工','四人合署的结构','致谢与回忆的痕迹','合署的史料价值']),
('2.2.2','记录者角色十余年的形成过程',['记录者角色的形成','非一开始即定','十余年的跨度','角色的逐渐确立']),
('2.2.3','学位论文与系统设计的互为证据',['学位论文与系统设计','两者互为证据','论文的史料地位','设计对象的界定']),
('2.2.4','会议文献与发行史的产出曲线',['会议文献的持续产出','产出与发行节奏','曲线吻合的证据','文献序列的整理']),
('2.2.5','后期档案整理与捐赠的史料贡献',['后期档案的整理','捐赠的贡献','可检索性的提升','史料层面而非技术层面']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    sid='V28.'+key; uid=uidmap.get(key)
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
print(f'V28ch3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
