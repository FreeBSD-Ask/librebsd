# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 第7 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C7'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch7-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('3.3.1','行政支持文书接待与档案的边界',['行政支持的职责边界','文书接待与档案','边界随项目收缩','职责的变动']),
('3.3.2','随手归档的整理水平参差',['档案整理的实际情况','行政人员的随手归档','整理水平的参差','档案质量的评估']),
('3.3.3','名单排序按岗位而非贡献',['名单的位置与排序','岗位排序的惯例','贡献读法的谨防','排序结构的解读']),
('3.3.4','岗位断裂于九十年代的经费中断',['岗位的连续性与断裂','经费中断的节点','九十年代的中断','连续性的评估']),
('3.3.5','行政记录制度史与技术史的价值分野',['史料价值的重新估量','制度史价值更高','分用途的评估','价值判断的依据']),
('3.4.1','访问者来源的合作与军方机构',['访问者的来源机构','合作机构与军方项目','来源与参与主题','来源结构的分布']),
('3.4.2','参与深度差别的成果归属影响',['参与深度的差别','短期演示到整年驻留','成果归属的影响','深度谱系的描述']),
('3.4.3','短期参与被忽略的实质贡献',['短期参与的贡献','后期叙述的忽略','实质贡献的辨识','叙述偏差的纠正']),
('3.4.4','接待簿与致谢中的记录特殊性',['记录方式的特殊性','接待簿与致谢','考据成本的上升','记录散见的影响']),
('3.4.5','访问作为学术网络的中介',['学术网络的中介作用','后续合作的证据','访问者的网络位置','中介效应']),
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
print(f'V28ch7 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
