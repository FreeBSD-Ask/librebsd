# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第3章 3.1-3.2（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C3a'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch3a-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('3.1.1','内核进入自由软件环境的许可前提',['许可先行的进入方式','既有自由软件环境的格局','内核进入的许可条件','许可线的衔接']),
('3.1.2','自由组件齐备而内核缺位的并置',['组件齐备的临界状态','齐备与缺位的并置','自由组件的成熟度','补足内核的意义']),
('3.1.3','内核与环境磨合的胶水工作',['磨合期的胶水工作','胶水记录的列表往来','适配工作的技术面','磨合过程的复原']),
('3.1.4','组合可行性由早期用户验证',['组合可行性的最初验证','早期用户的采用记录','验证证据的形态','试验规模的范围']),
('3.1.5','进入叙述与许可章的衔接',['进入叙述的许可前提','前提说明的卷际衔接','许可章节的对应','叙述分工的边界']),
('3.1.6','组合本体与工具链的卷际分工',['组合叙事的卷际分工','本体归本卷的划分','工具链他卷的范围','分工叙述的边界']),
('3.2.1','GCC 作为内核开发工具前提的地位',['自由编译器的工具前提','编译器地位的判定','依赖关系的证据','开发工具链的构成']),
('3.2.2','编译器方言扩展的使用清单',['方言扩展的使用清单','源码中的扩展依赖','方言使用的统计','清单的逐项清点']),
('3.2.3','内联汇编承担的机器适配',['内联汇编与机器适配','适配层的源码组织','汇编代码的架构面','适配的技术细节']),
('3.2.4','编译器升级带来的兼容代价',['升级的兼容代价','代价案例的历史讨论','代码改造的负担','兼容性维护的成本']),
('3.2.5','工具依赖锁定效应的开发面评估',['工具依赖的锁定效应','锁定效应的评估范围','依赖路径的单一化','锁定问题的对策']),
('3.2.6','工具叙述的版本记录凭证',['版本记录的凭证作用','凭证选取与全卷一致','工具史料的层级','版本出处的核对']),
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
print(f'ch3a-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
