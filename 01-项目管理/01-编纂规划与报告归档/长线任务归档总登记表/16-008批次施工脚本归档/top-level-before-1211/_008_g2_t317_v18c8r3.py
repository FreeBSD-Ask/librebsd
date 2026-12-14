# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第8章（22 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C8'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch8-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('8.1.1','内核以 C 语言写就的官方事实',['内核语言的官方声明','C 语言事实的文档依据','语言事实的出处','官方口径的表述']),
('8.1.2','方言与标准口径的官方定本文档',['方言口径的官方声明','方言与标准的定本','口径声明的文本','编译器方言的边界']),
('8.1.3','语言保守主义的传统成因',['保守主义的传统成因','工程文化的分析','成因解释的证据','保守倾向的由来']),
('8.1.4','新语言进入内核的准入门槛构成',['新语言的准入门槛','门槛构成的准入实践','准入条件的清单','门槛设定的理由']),
('8.1.5','保守与演进长期拉扯的争论表现',['保守与演进的拉扯','拉扯表现的争论','两种倾向的张力','演进节奏的控制']),
('8.1.6','保守口径官方原文的出处规范',['保守叙述的官方原文','出处与全卷一致','原文引用的规范','口径的史料层级']),
('8.2.1','新语言接纳结果的陈述',['接纳结果的陈述','结果的提交与文档','结果面的记录','接纳历程的概况']),
('8.2.2','组件导入许可标注的审阅往来',['许可标注的审阅意见','意见往来的审阅链','标注格式的规范','许可审查的环节']),
('8.2.3','新语言承载生态面的组件清单',['生态面的承载规模','组件文档的清单','生态构成的分类','规模的量化说明']),
('8.2.4','争论过程史归专卷的分工',['过程史的分卷分工','本节分工的结果面','专卷叙述的范围','分工的边界说明']),
('8.2.5','结果叙述的提交存照核对',['结果叙述的凭证','提交存照的核对','凭证与全卷一致','叙述与提交的对应']),
('8.2.6','生态叙述分工的界定说明',['生态叙述的分工','分界说明的文本','叙述范围的一致性','分工的规程']),
('8.2.7','内存安全论据的量化结构',['内存安全论证的结构','缺陷类别的归类','C 语言边角行为的论据','可枚举结构的价值']),
('8.2.8','维护者吸纳渐进的扩展策略设计',['渐进参与的扩展策略','吸纳过程的渐进性','政策文档的依据','可持续性的考虑']),
('8.2.9','政策文档渐进路线的集体门槛',['政策文档的渐进路线','集体门槛的机制','可持续机制的依赖','个别强推的不可持续']),
('8.2.10','界线划分中担责的辨析',['界线划分的担责','不可控入口的责任','维护者被动担责的问题','担责之辩的贯穿']),
('8.3.1','用户态语言生态格局的构成',['用户态语言的生态','生态构成的发行实践','语言类型的分布','生态格局的描述']),
('8.3.2','发行打包语言策略的取舍规则',['打包体系的语言策略','策略取舍的打包规则','发行实践的记录','语言选择的标准']),
('8.3.3','脚本语言工具链的版本实践',['脚本工具链的版本','版本实践的记录','工具依赖的形成','实践的原帖依据']),
('8.3.4','版本实测数字的旁及记录',['版本实测的旁及','主述在 6.5 节的分工','数字的转引','旁及记录的范围']),
('8.3.5','耗时数字转引的基准口径说明',['耗时对比的转引','6.5 节测量为基准','转引口径的说明','数字引用的纪律']),
('8.3.6','生态叙述的发行文书依据',['生态叙述的发行文书','文书与全卷一致','发行史料的层级','叙述与文书对应']),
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
print(f'ch8-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
