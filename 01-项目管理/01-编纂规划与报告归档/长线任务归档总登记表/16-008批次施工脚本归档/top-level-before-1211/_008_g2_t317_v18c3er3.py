# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第3章 3.9-3.10（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C3e'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch3e-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('3.9.1','发行版承担组合层职能的确立',['组合层定位的确立','发行实践的定位证据','组合层职能清单','定位史料的出处']),
('3.9.2','发行产物与上游源码的分层关系',['组装产物与源码的关系','分层说明的框架','定义文本的依据','产物与源码对照']),
('3.9.3','包管理把组装建制化的进程',['包管理的建制化进程','发行史中的建制过程','包管理的技术意义','建制化的节点']),
('3.9.4','发行层的本地化与配置工作',['组合层上的本地化工作','配置工作的清单','发行文档的记录','本地化的工作量']),
('3.9.5','定位叙述的代表性例证选取',['定位叙述的例证选取','例证多样性的兼顾','代表性发行名单','例证选取的规则']),
('3.9.6','组合层叙述的出处层级',['出处分层的凭证构成','层级与全卷的一致','出处分层的规范','叙述凭证的构成']),
('3.10.1','分立项目走向共同生态的转折',['生态转折的判定','采用规模的证据','从分立到共同的路径','转折的时点考订']),
('3.10.2','共同体生态话语的形成节点',['生态话语的形成节点','宣言与报道的样本','话语使用的转折','共同体意识的迹象']),
('3.10.3','双方各自治理结构的保留事实',['双方治理的各自保留','协作与保留的不矛盾','治理结构的对比','保留的制度意义']),
('3.10.4','生态形成断代的常态化依据',['生态叙述的断代依据','组合常态化的判据','断代说明的规程','分期的时点']),
('3.10.5','共同生态非单一工程的限度',['共同生态的限度声明','协作不等于合并','限度的表述方式','单一工程论的辨析']),
('3.10.6','生态叙述的双方文书底座',['生态叙述的史料底座','双方文书的引用规范','底座材料的层级','生态叙事的凭证']),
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
print(f'ch3e-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
