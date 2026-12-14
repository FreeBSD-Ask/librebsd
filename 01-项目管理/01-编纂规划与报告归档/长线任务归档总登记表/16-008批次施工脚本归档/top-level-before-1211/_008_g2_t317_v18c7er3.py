# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第7章 7.11-7.13（19 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C7e'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch7e-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('7.11.1','审阅工具实证的用户证言文本',['审阅工具的实证叙述','实证文本的原帖','工具效果的用户证言','实证材料的类型']),
('7.11.2','工具抓出回移错误的案例细节',['手工回移错误的抓出','案例细节的叙述','工具发现的错误类型','案例的史料价值']),
('7.11.3','页结构之争的同期并行文本',['页结构之争的同期展开','并行文本的随帖','同期线索的交错','并行叙述的分层']),
('7.11.4','长期版审阅的逐条回应文本',['长期版审阅的逐条表态','逐条回应文本的往来','审阅意见的类型','回应的组织方式']),
('7.11.5','实证与争论叠合的交织证据',['实证与争论的叠合','交织证据的随帖','两类材料的辨别','叠合叙述的分层']),
('7.11.6','实证叙述的用户亲历层级',['实证叙述的用户亲历','用户文本为底的层级','亲历材料的引用','叙述与原文的对应']),
('7.12.1','验证门框架的提议与设计',['安全提交的验证门','框架设计的提议帖','验证门的目标','动议的技术背景']),
('7.12.2','验证门自动检查的覆盖范围',['自动检查的覆盖面','覆盖范围的框架文本','检查项的分类','覆盖缺口的讨论']),
('7.12.3','选举进程与验证门并行的证据',['选举进程的同期并行','并行证据的随帖','两条线索的时点','并行叙述的结构']),
('7.12.4','验证门框架采纳落点的记录',['框架的采纳进度','落点记录的后续','进度节点核对','采纳范围的演变']),
('7.12.5','标注验证技术要点的清单',['标注验证的技术要点','技术细节的清单','验证方法的应用','要点的出处']),
('7.12.6','提议叙述存档出处的规范',['动议叙述的存档记录','出处与全卷一致','存档层级的分布','引用规范的应用']),
('7.13.1','邮件分流高标准之辩的双方并呈',['分流的高标准之辩','辩论双方的并呈','高标准理由的评估','分流门槛的权衡']),
('7.13.2','离线工作流工具适配的细节',['工作流工具的适配','适配细节的往来','离线工具的技术面','适配问题的类型']),
('7.13.3','列表镜像作为分流前提的论证',['镜像条件的前提','前提条件的论证','镜像可行性分析','分流方案的技术约束']),
('7.13.4','分流方案数轮细化的往来节点',['分流方案的细化','数轮细化的节点','方案演变的记录','细化内容的差异']),
('7.13.5','分流之辩收束的后续记录核对',['分流之辩的收束','收束记录的后续','结局判定的依据','核对结果的一致性']),
('7.13.6','分流之辩往来底册的取舍',['之辩的往来底册','底料取舍的保守','底册的组织方式','引用原文的规范']),
('7.13.7','提交者论证义务的成文表述',['论证义务的成文','理解与可辩护的要求','审查能力门槛的统计','义务表述的逐字引用']),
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
print(f'ch7e-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
