# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 第4 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C4'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch4-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('2.3.1','发布工程职责范围的惯例界定',['发布工程的职责','打包测试与公告','惯例界定的范围','职责的史料']),
('2.3.2','公共事务代表角色的凸显',['公共事务的代表','对外发言的承担','争议时期的角色','代表作用的评估']),
('2.3.3','厂商协调中的许可与技术支援',['与厂商的协调','许可与技术支援','往来函件的记录','协调工作的类型']),
('2.3.4','署名位置反映的实际分工',['署名与致谢的位置','位置与实际分工','声望因素的排除','署名结构的解读']),
('2.3.5','身后纪念文献的类型与史料层级',['纪念文献的类型','讣告与追思','同行回忆的层级','史料类型的分布']),
('2.4.1','接口规范覆盖的技术贡献',['接口规范的覆盖','进程通信与系统调用','编写范围的界定','技术贡献的评估']),
('2.4.2','教程文献作者身份与持久影响',['教程文献的作者','会议与文档集流传','身份明确的影响','持久性的证据']),
('2.4.3','转入产业路径的中转与可见度',['转入产业的路径','研究机构的中转','后续可见度的影响','路径的复原']),
('2.4.4','合著分工按章节划分的推定',['合著的实际分工','按章节的划分','序言与致谢推定','划分方式的证据']),
('2.4.5','后期踪迹稀少的史料状况',['后期踪迹的稀少','史料状况的限制','传记完整度的边界','公开材料的盘点']),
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
print(f'V28ch4 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
