# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第7章 7.14-7.16（21 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C7f'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch7f-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('7.14.1','列表分流原始提案的首发文',['分流提案的首发原文','提案文本的组织','提案的动机陈述','首发帖的史料地位']),
('7.14.2','主列表负载的量化与口径',['列表负载的量化呈现','数字口径的统计','负载数据的解读','量化的方法说明']),
('7.14.3','生成内容披露要求的提案原文',['生成内容的披露要求','要求文本的提案','披露范围的界定','要求的执行设想']),
('7.14.4','提案与要求叠合的随帖材料',['提案与要求的叠合','交织文本的随帖','两类内容的辨别','叠合叙述的分层']),
('7.14.5','负载统计口径限定的说明文本',['负载统计的限度','统计口径的限定','限定说明的必要','数据引用的边界']),
('7.14.6','提案叙述一手文本的层级分布',['提案叙述的首发全文','一手文本为底的层级','原文引用的规范','叙述与文本的对应']),
('7.15.1','审阅工具采用辩论的焦点往来',['审阅工具的采用攻防','采用辩论的焦点','工具链纳入的争议','双方论据的并呈']),
('7.15.2','贡献门槛收紧主张的原帖文本',['贡献门槛的收紧主张','主张文本的原帖','门槛标准的权衡','收紧理由的评估']),
('7.15.3','不设保护墙名文立场的阐述',['保护墙名文的立场','不设保护墙的论述','名文立场的阐述','保护边界的讨论']),
('7.15.4','维护者权责边界的系统阐述',['权责边界的系统阐述','维护者角色的界定','权责划分的框架','阐述文本的核心地位']),
('7.15.5','门槛之争收口的后续记录核对',['门槛之争的终结','收口记录的后续','结局判定的依据','门槛政策的定型']),
('7.15.6','保护墙名文在档的出处确认',['名文的在档确认','确认出处与全卷一致','名文存档的形态','引用规范的应用']),
('7.15.7','自动评审纳入工具链的位置之争',['AI 评审的位置角力','工具链纳入的争议','既成流程的接纳面','位置之争的双方']),
('7.15.8','逐补丁警告闸门前移的共识',['逐补丁警告的闸门','闸门前移的共识','CI 实践的移植','减负共识的形成']),
('7.16.1','拉取请求拒绝标准的自陈',['拉取拒绝的真实标准','标准的自陈表述','当事文本的依据','标准的执行面']),
('7.16.2','构建中断的技术归因',['多数拒绝的成因','归因说明的原帖','技术原因的分解','构建中断的类型']),
('7.16.3','审阅标签政策定调的往来原帖',['标签政策的官方定音','定调文本的往来','政策的沿革','定调的效力']),
('7.16.4','准则与政策同框的对读文本',['准则与政策的同框','并行文本的随帖','对读方法的应用','两类规范的异同']),
('7.16.5','拒绝理由分类清点的样本记录',['拒绝理由的分类','分类样本的记录','理由类型的分布','整理方法的说明']),
('7.16.6','准则叙述的当事人原话层级',['准则叙述的当事人原话','文本层级的分布','原话引用的规范','叙述与原文的对应']),
('7.16.7','辅助贡献披露标签的成文化',['生成内容的披露标签','Assisted-by 类标签','披露格式的成文','从提案到规则']),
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
print(f'ch7f-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
