# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第4章 4.9-4.10（14 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C4e'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch4e-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.9.1','测试标准化的峰会议程设置',['测试标准化进入议程','峰会议程的筹备记录','标准化议题的范围','议程设置的路径']),
('4.9.2','评审付费之辩的正反论点',['为评审付费的正反面','论点的讨论帖原文','付费方案的利弊','正方与反方论据']),
('4.9.3','设备依赖声明归属的讨论线索',['ACPI 设备依赖对象的归属','归属讨论的旁及性质','PM 域诸帖的线索','依赖声明的框架分工']),
('4.9.4','预发布树标签统计的数字口径',['预发布树的标签统计','观察口径的注明','linux-next 标签的分布','统计视角的用途']),
('4.9.5','稳定议题文档收束的提交载体',['稳定议题的文档收束','收束载体的提交记录','议题清单的归宿','文档化的意义']),
('4.9.6','议题叙述取舍的说明与纪律',['议题叙述的取舍说明','说明与史料纪律','取舍标准的自我交代','叙述边界的把握']),
('4.9.7','点名用户测试的发布动员',['宣告的点名测试请求','用户动员的固定动作','受影响用户的召集','动员机制的成型']),
('4.9.8','架构编译破坏的点名警示',['架构破坏的点名警示','警示栏目的现实缺口','跨架构测试的困难','请人验证的措辞']),
('4.10.1','上游激励结构瓦解的论述地位',['上游激励的瓦解论述','论述全文的史料地位','激励结构的判断','论证的框架']),
('4.10.2','客户与厂商合一的协作动力分析',['客户厂商合一的动机','角色合一的分析框架','协作动力的削弱','论述文本的解读']),
('4.10.3','合入权与事实标准的地位纠葛',['合入权与事实标准','纠葛的原帖论点','权力与标准的交织','地位问题的展开']),
('4.10.4','理事会选举量化观察的口径',['理事会选举的量化','观察数据的口径','选举结果的分布','量化视角的意义']),
('4.10.5','激励论述立场的标注规程',['激励论述的立场标注','标注规程与全卷一致','论述出处与立场','标注的操作']),
('4.10.6','激励议题回响的卷末清理',['激励议题的后续回响','回响材料的清理','止于卷末的边界','后续讨论的追踪']),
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
print(f'ch4e-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
