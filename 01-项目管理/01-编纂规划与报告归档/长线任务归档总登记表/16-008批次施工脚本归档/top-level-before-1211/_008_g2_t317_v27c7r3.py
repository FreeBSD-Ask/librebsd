# -*- coding: utf-8 -*-
# 008-2 T317 r3：V27 5.5-5.6（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V27C7'
OUT='05-卷册大纲/映射/title-design/title_candidate/V27-ch7-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='27' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.5.1','四系关系演变的阶段序列划分',['关系演变的三段序列','阶段划分的判据','关系史的阶段论','序列的史料']),
('5.5.2','合作与对立交替的非单向演进',['合作与对立的交替','非单向演进的证据','交替的模式','关系波动的描述']),
('5.5.3','人员往来的关系缓和中介',['人员往来作为中介','缓和机制的分析','中介作用的证据','人际渠道的意义']),
('5.5.4','外部竞争与技术趋同的驱动',['关系变化的驱动因素','外部竞争的作用','技术趋同的拉力','驱动类型的划分']),
('5.5.5','邮件与会议记录的史料不均',['关系叙述的史料基础','基础的均衡问题','两类史料的互补','叙述的证据安排']),
('5.6.1','生态位许可与市场的三维度设定',['比较维度的设定','三维度的选取','维度设定的理由','生态位许可与市场']),
('5.6.2','生态位差异的九十年代定型',['生态位的差异','九十年代末的定型','差异形成的过程','定型时点的依据']),
('5.6.3','许可策略对商业采用的决定',['许可策略的长期后果','商业采用的范围','策略与采用的关系','许可差异的影响']),
('5.6.4','市场路径分野与正面竞争稀少',['市场路径的分野','正面竞争的稀少','分野的彻底性','两类系统的定位']),
('5.6.5','比较结论限于差异描述的分寸',['结论的分寸把握','不作优劣判断','差异描述的界限','比较伦理的考虑']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    sid='V27.'+key; uid=uidmap.get(key)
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
print(f'V27ch7 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
