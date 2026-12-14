# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 第8 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C8'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch8-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.1.1','集体实现的作者性',['实现的集体性质','单一作者叙述的失真','集体协作的证据','作者性的辨析']),
('4.1.2','名单考订的文件头与致谢交叉',['作者名单的考订','文件头与致谢','交叉考订的过程','逐文件登记']),
('4.1.3','函件与合同中的机构合作痕迹',['机构合作的痕迹','函件与合同','军方与厂商的双重参与','合作证据的类型']),
('4.1.4','署名顺序贡献与资历的混合惯例',['署名顺序的惯例','贡献与资历混合','未成文的规则','惯例的史料']),
('4.1.5','接口与驱动处贡献边界的模糊',['贡献边界的模糊','接口与驱动的交界','并列署名的处理','模糊地带的范围']),
('4.2.1','早期源码整理与归档的奠基',['档案整理的早期工作','源码整理与归档','为后续重写奠基','工作的意义']),
('4.2.2','重写工程统筹的人员进度验收',['重写工程的统筹','统筹范围的构成','人员与进度','验收的角色']),
('4.2.3','诉讼中材料准备与证言的角色',['诉讼中的实际作用','材料准备与证言','文书与回忆的记载','角色的两面']),
('4.2.4','后期职业转向的公共可见度起伏',['后期职业的转向','产业与出版的路径','可见度先升后降','转向的轨迹']),
('4.2.5','自述与他人回忆的出入并列',['记录与叙述的差异','自述与他人回忆','细节的出入','并列的处理']),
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
print(f'V28ch8 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
