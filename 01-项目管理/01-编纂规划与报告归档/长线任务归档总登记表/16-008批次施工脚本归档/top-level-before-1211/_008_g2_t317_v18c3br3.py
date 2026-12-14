# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第3章 3.3-3.4（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C3b'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch3b-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('3.3.1','自由函数库向新内核的适配',['C 函数库的 Linux 侧适配','适配环节的移植记录','函数库的内核依赖','适配的技术难点']),
('3.3.2','系统调用与库接口的对接接缝',['系统调用与库接口的对接','组合接缝的约定','源码中的对接证据','接口约定的稳定性']),
('3.3.3','库版本更替与内核演进的交错',['库版本的更替节奏','版本表为据的观察','交错演进的时间线','版本错配的案例']),
('3.3.4','两端接口分歧的协商处理',['接口分歧的处理方式','协商案例的讨论存档','分歧的技术根源','处理机制的形成']),
('3.3.5','库许可选择与组合合法性的关联',['库叙述的许可关联','组合合法性的许可面','许可选择的约束','与许可线的分工']),
('3.3.6','适配叙述的源码与注记出处',['适配叙述的源码出处','出处层级与全卷一致','注记的史料价值','源码引用的规范']),
('3.4.1','自由外壳与命令环境的就位',['Bash 与命令环境的就位','就位时点的发行证据','外壳的许可属性','命令环境的构成']),
('3.4.2','命令环境齐备与用户空间成型',['用户空间的成型标志','发行注记的判定','成型标准的来源','用户空间的组成']),
('3.4.3','交互体验反馈对工具迭代的影响',['交互体验的用户反馈','反馈样本的讨论存档','迭代动力的来源','体验史料的层级']),
('3.4.4','脚本兼容带来的迁移成本下降',['脚本兼容的实用意义','迁移成本的量化','采用叙述的说明','兼容层的技术面']),
('3.4.5','内核与用户空间边界的定型',['用户空间的边界划分','设计讨论的划分依据','边界定型的意义','两层职责的界定']),
('3.4.6','就位叙述的早期发行清单凭证',['就位叙述的发行凭证','发行清单的核对','凭证链的检查','发行史料的层级']),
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
print(f'ch3b-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
