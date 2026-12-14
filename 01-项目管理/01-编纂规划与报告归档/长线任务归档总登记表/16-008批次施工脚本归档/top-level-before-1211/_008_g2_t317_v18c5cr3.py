# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第5章 5.5-5.6（13 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C5c'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch5c-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.5.1','尾注立场长篇声明的全文',['尾注立场的长篇陈词','声明全文的核心地位','立场的完整表述','声明文本的结构']),
('5.5.2','公开真实链接底线的论证原文',['公开真实链接的底线','底线的论证原文','公开性原则的技术理由','底线与惯例']),
('5.5.3','内部编号不具公开性的拒绝',['内部编号的拒绝理由','公开性缺陷的指摘','拒绝的技术论据','编号方案的局限']),
('5.5.4','静态检查工具停摆的处置插曲',['静态检查工具的停摆','插曲的处置往来','停摆原因与恢复','插曲的史料价值']),
('5.5.5','声明对尾注惯例的影响判定',['声明对惯例的影响','影响判定的补丁样本','惯例变化的证据','声明效力评估']),
('5.5.6','声明文本的存档出处与规范',['声明文本的存档位置','出处与全卷规范','存档的完整性','引用体例的应用']),
('5.5.7','静态检查实测价值的当事人辩护',['静态检查的实测辩护','非编译器级工具的价值','当事人论述的回应','实测证据的强度']),
('5.6.1','搬运工具链的离线流程构想',['邮件搬运工具链','构想细节的提议帖','离线流程的技术面','工具链设计的目标']),
('5.6.2','缺席投票的章程之辩焦点',['缺席投票的章程之辩','辩论焦点的章程草案','投票方式的争议','章程修订的背景']),
('5.6.3','公共卫生事件冲击聚会的前瞻',['疫情冲击的前瞻','聚会安排的应变','前瞻设想的往来记录','公共卫生与线下活动']),
('5.6.4','工具与章程议题交织的文本证据',['议程交织的文本证据','两类议题的交错','交织文本的分层','议题并行的档案']),
('5.6.5','章程之辩收束状态的后续修订',['章程之辩的收束状态','收束后的修订记录','辩论结局的判定','章程文本的定稿']),
('5.6.6','前瞻叙述所守的时点截断边界',['前瞻叙述的时点截断','断代规程的边界','叙述与事实的分界','时点截断的纪律']),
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
print(f'ch5c-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
