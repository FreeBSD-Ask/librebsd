# -*- coding: utf-8 -*-
# 008-2 T317 r2：V18 第7章上 7.1-7.3（20 小节）×5（新风格）
import os, csv
from collections import Counter
BATCH='R2b0082V18C7a'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch7a-r2.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('7.1.1','生成内容指南全文的转抄存档',['指南全文的转抄底本','转抄文本的出处','全文存档的组织','转抄体例的说明']),
('7.1.2','工具披露条款的指南原文位置',['工具披露的条款清单','指南原文的条款文本','披露要求的范围','工具使用的规范']),
('7.1.3','维护者处置权保留的条款表述',['维护者处置权的保留','保留表述的条款','处置权的边界','条款语义的分析']),
('7.1.4','页缓存结构演进的同期论战',['页结构演进的论战','同期讨论的往来','结构演进的技术面','论战与指南的交织']),
('7.1.5','指南与结构议题的杂糅文本',['指南与议题的杂糅','杂糅文本的随帖','两类内容的交织','分层阅读的必要']),
('7.1.6','转抄文本的在档位置与规范',['转抄文本的出处','出处与全卷规范','在档位置的核对','引用体例的应用']),
('7.2.1','生成内容政策讨论的方案并呈',['内容政策的议程走向','政策讨论的方案','讨论面宽的证据','政策选项的对比']),
('7.2.2','高端内存退役的路线图分段',['高端内存的退役路线图','路线分段的内容','退役提议的原帖','阶段划分的依据']),
('7.2.3','配置项分阶段删除的次序细节',['分阶段删除的次序','配置项的分类','删除顺序的细节','路线图的阶段表']),
('7.2.4','政策与路线同期展开的文本',['政策与路线的并行','并行文本的随帖','两条线索的交错','并行叙述的分层']),
('7.2.5','路线图类别细分的配置清单',['路线图的类别细分','细分配置的清单','类别划分的方法','原帖清单的组织']),
('7.2.6','政策讨论时点的考订规程应用',['政策讨论的时点核对','考订规程与全卷一致','时点证据的来源','核对结果的记录']),
('7.2.7','对象缓存与统一接口的分层互补',['对象缓存的适用分界','统一接口的设想','分层互补的关系','指南口径的技术含义']),
('7.3.1','生成内容指南定稿的往来环节',['指南文本的定稿环节','定稿往来的记录','定稿过程的节点','文本版本的演进']),
('7.3.2','源码为读者而写的原则申明',['源码为读者而写的原则','原则表述的定稿','原则的适用范围','申明的语境']),
('7.3.3','维护者联署定稿的名单',['维护者联署的名单','联署文档的形态','联署者构成','联署的意义']),
('7.3.4','定稿历经修订的版本节点',['修订版次的节点','版本记录的形态','定稿演进的阶段','修订内容的差异']),
('7.3.5','原则与操作性条款的配合结构',['原则与条款的配合','配合结构的指南文本','原则的操作化','条款设计的层次']),
('7.3.6','定稿叙述的提交印证与核对',['定稿叙述的提交印证','凭证核对与全卷一致','印证链的组织','叙述与提交的对应']),
('7.3.7','文档构建管线的持续集成',['Sphinx 构建管线','reStructuredText 的文档源','构建对象的持续集成','文档工程的技术面']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    if isinstance(s,list): s,alts=s[0],s[1:]
    sid='V18.'+key; uid=uidmap.get(key)
    if not uid: probs.append(f'{key}=NULUID'); continue
    cands=[s]+list(alts)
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
print(f'ch7a 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
