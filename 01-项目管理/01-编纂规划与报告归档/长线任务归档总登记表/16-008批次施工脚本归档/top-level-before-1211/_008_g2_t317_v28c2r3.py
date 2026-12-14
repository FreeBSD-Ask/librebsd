# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 第2 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C2'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch2-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.3.1','首批安装的数名师生的经手',['首批安装的经手人','师生经手的记录','经手人姓名的散见','设备记录与回忆']),
('1.3.2','源码磁带与许可的取得手续',['磁带与许可的手续','厂商许可的取得','手续文件的时点价值','取得过程的复原']),
('1.3.3','授课者教学与维护的角色重叠',['授课者的实际职责','维护与教学的重叠','角色难以分离','职责的史料']),
('1.3.4','回忆对同一事件参与者记述不一',['记录中的模糊之处','参与者记述不一','模糊处的并列','回忆的可靠性']),
('1.3.5','名单三源重构的留痕方法',['经手人名单的重构','三源重构的路径','方法的留痕','名单复原的精度']),
('1.4.1','课程作业进入系统开发的耦合',['课程与项目的耦合','作业进入开发','耦合程度之高','教研关系的例外性']),
('1.4.2','教师参与深度差别的署名影响',['教师参与的差别','指导到编码的谱系','署名归属的影响','参与深度的证据']),
('1.4.3','讲义与实验手册留存的实况评估',['教学材料的留存','讲义与实验手册','可写范围的限制','留存实况的评估']),
('1.4.4','导师命题学生实现的合作形态',['师生合作的常见形态','命题与实现的分工','形态的稳定延续','合作模式的证据']),
('1.4.5','教学传统延续的课程与教材',['教学传统的延续','课程与教材的线索','项目结束后的延续','延续线索的可查']),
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
print(f'V28ch2 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
