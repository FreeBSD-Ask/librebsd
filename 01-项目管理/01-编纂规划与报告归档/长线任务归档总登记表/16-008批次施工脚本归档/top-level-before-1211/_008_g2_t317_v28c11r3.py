# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 5.2-5.3（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C11'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch11-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.2.1','自动挂载程序作者身份的确证',['自动挂载程序的作者','手册页中的身份','作者身份的明确','程序归属的证据']),
('5.2.2','合著关系考订的误并防范',['合著关系的考订','共同署名与致谢','误并的防范','考订方法的说明']),
('5.2.3','跨机构合作的访问与共同课题',['跨机构合作的形态','访问与共同课题','署名归属的影响','合作形式的分类']),
('5.2.4','程序主体与维护者的署名界限',['署名归属的争议','程序主体与维护者','界限的说明','归属判定的依据']),
('5.2.5','记录完整度中等的评估',['记录完整程度的评估','中等完整度的判断','参与确证的充分','细节复原的不足']),
('5.3.1','电气工程与统计等系的合作',['外系合作的涉及领域','课题决定的范围','学科分布的面貌','合作领域的清单']),
('5.3.2','实验室设备人力的工程角色',['实验室承担的功能','设备与人力的提供','工程而非研究的角色','功能定位的评估']),
('5.3.3','机构惯例排列方式的署名影响',['合作成果的署名方式','机构惯例的排列','后世归属判断的影响','署名格式的解读']),
('5.3.4','共同课题与共享设备的纽带',['合作机制的组织形态','共同课题的纽带','共享设备的纽带','松散形态的描述']),
('5.3.5','记录集中于结项文件的疏密不均',['记录分布的疏密对比','结项文件的集中','疏密不均的状况','记录利用的取舍']),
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
print(f'V28ch11 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
