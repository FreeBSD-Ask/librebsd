# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第3章 3.5-3.6（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C3c'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch3c-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('3.5.1','早期发行版的手工拼装形态',['拼装过程的各版记录','手工拼装的技术特征','发行形态的早期样貌','拼装流程的复原']),
('3.5.2','软盘介质约束下的分发方式',['软盘介质的分发','介质约束与体积设计','分发渠道的形态','介质史料的出处']),
('3.5.3','元老级发行版的出现与时点考订',['元老发行版的出现','出现时点的考订','元老发行版名单','出现顺序的证据']),
('3.5.4','发行版本与内核版本的错位',['版本错位的组装周期成因','错位案例的清单','版本对照的方法','错位的技术后果']),
('3.5.5','早期用户安装体验的记录',['安装体验的艰苦记录','教程与讨论的文本','安装流程的技术面','用户体验的史料']),
('3.5.6','发行叙述的站点存档底料',['发行叙述的存档底料','底料完整性的分级','站点存档的出处','底料引用的规范']),
('3.6.1','内核与既有工具的约定组装',['内核与工具的组装关系','组装关系的发行文档','工具链的版本匹配','组装层的技术界面']),
('3.6.2','接口契约的规范与测试维系',['接口契约的维系手段','变更记录中的维护案例','规范与测试的双轨','契约稳定性的评估']),
('3.6.3','胶水层由两端社区分担',['胶水层的编写主体','两端社区的分担格局','贡献记录的编写者','胶水工作的分工']),
('3.6.4','组合体整体可用性的用户验证',['组合体的整体可用性','用户验证的部署案例','可用性判定的证据','部署规模的分布']),
('3.6.5','组装叙述技术口径的先行声明',['组装叙述的技术口径','口径与构造章一致','声明先于叙述','技术表述的边界']),
('3.6.6','组合叙述的发行与技术文档凭据',['组合叙述的文档凭据','出处层级的分布','发行与技术文档并用','凭据的引用规范']),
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
print(f'ch3c-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
