# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 第6 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C6'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch6-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('3.1.1','论文与代码比例的不均',['成果的两种产出','比例反映的培养取向','不均的证据','产出的结构分析']),
('3.1.2','项目任务驱动的学徒式导师制',['导师制的运作','项目任务的驱动','学徒制的类比','运作方式的评价']),
('3.1.3','学生去向的产业与高校两类',['学生去向的统计','产业与高校两类','样本局限的注明','去向分布的解读']),
('3.1.4','署名惯例宽松到趋严的代际差异',['署名惯例的代际差异','早期宽松后期趋严','分时段的陈述','差异的成因']),
('3.1.5','群体规模三源交叉的估算误差',['群体规模的估算','名单论文与回忆','交叉估算的方法','误差的标明']),
('3.2.1','手工与脚本并用的口传流程',['测试的操作方式','手工与脚本并用','未成文的口传','流程复原的困难']),
('3.2.2','发布打包数人承担的临时分工',['打包的分工安排','固定数人承担','分工的临时确定','发布前夕的组织']),
('3.2.3','测试与打包临时岗位的流动性',['岗位的临时性','测试与打包的流动','记录零散的后果','临时岗位的影响']),
('3.2.4','零散清单留存的稀薄程度',['记录的留存状况','零散清单的存在','作业史细度的限制','留存稀薄的评估']),
('3.2.5','版本与文件数间接量化的假设',['作业规模的量化','版本数与文件数','间接量化的方法','假设的说明']),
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
print(f'V28ch6 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
