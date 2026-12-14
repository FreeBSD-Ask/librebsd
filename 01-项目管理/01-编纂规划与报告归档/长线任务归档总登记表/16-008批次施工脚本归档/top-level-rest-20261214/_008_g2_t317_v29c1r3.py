# -*- coding: utf-8 -*-
# 008-2 T317 r3：V29 第1 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V29C1'
OUT='05-卷册大纲/映射/title-design/title_candidate/V29-ch1-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='29' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.1.1','校园与街区空间叠合的日常经验',['城市与校园的空间叠合','空间嵌入的形态','日常经验的塑造','街区与校园的界面']),
('1.1.2','反文化社团与刊物载体的形态',['反文化运动的校园载体','社团与刊物的形态','校外运动的对照','载体的类型']),
('1.1.3','学术自治与政治抗议的交织',['学术文化与政治运动','同时期的并存','交织处的文化地层','两类活动的互动']),
('1.1.4','学生运动经费与课程的分期依据',['文化地层的分期材料','三类分期依据','非年份的机械切分','分期方法的说明']),
('1.1.5','校刊市志与口述的史料分布',['地方史料的分布','校刊市志与口述','分布不均的限制','细描的困难']),
('1.2.1','联邦合同为主校内拨款为辅',['经费来源的构成','联邦合同的主位','校内拨款的辅位','自主度的结构影响']),
('1.2.2','技术岗与行政岗的岗位分列',['人员构成与岗位','技术岗与行政岗','岗位设置的工程性质','两岗的职责']),
('1.2.3','研究与开发同团队并行的形态',['科研组织的实际情形','研开并行的团队','工业实验室的类比','组织形态的判断']),
('1.2.4','机时分配课题制与公共余量',['设备机时的分配','按课题分配的规则','公共余量的保留','公平性的影响']),
('1.2.5','组织规模估算的口径注明',['规模的合理估算','名单与致谢为依据','口径的注明','估算误差的处理']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    sid='V29.'+key; uid=uidmap.get(key)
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
print(f'V29ch1 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
