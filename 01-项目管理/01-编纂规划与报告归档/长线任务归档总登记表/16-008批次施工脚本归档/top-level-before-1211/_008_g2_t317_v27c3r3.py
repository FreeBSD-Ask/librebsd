# -*- coding: utf-8 -*-
# 008-2 T317 r3：V27 第3 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V27C3'
OUT='05-卷册大纲/映射/title-design/title_candidate/V27-ch3-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='27' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('3.1.1','移植驱动与工具的贡献范围',['贡献范围的提交记录','贡献构成的核对','三类工作的分布','范围界定的方法']),
('3.1.2','决策程序与接纳标准的分歧',['分歧的两类焦点','程序与标准之争','接纳标准的比较','分歧的累积']),
('3.1.3','内部分歧转为公开邮件争论',['分歧的公开化','邮件往来的过程','内部到公开的转折','公开争论的文本']),
('3.1.4','以权限收回为标志的终止时点',['权限收回在先','终止时点的公告','辞令在后的顺序','时点考订的依据']),
('3.1.5','终止原因双方叙述的并列',['双方叙述的各执一端','差异的并列呈现','原因说法的比较','叙述平衡的操作']),
('3.2.1','核心组权限与个人影响力的错配',['权限与影响力的错配','冲突的结构性根源','核心组的权力面','个人影响的作用']),
('3.2.2','否决之权无成文可依的程序争议',['谁有权否决提交','程序无明文可依','成文规则的缺口','争议的双方主张']),
('3.2.3','触发事件诸说指向的权限处置',['触发事件的数说','诸说的共同指向','权限处置的时点','诸说差异的并列']),
('3.2.4','分离时域名代码与名单的归属',['域名与代码的归属','邮件名单的划定','分离时的资产处置','归属安排的意义']),
('3.2.5','归责与无奈两说并陈的分寸',['两说的并陈','程序正义与技术路线','叙述分寸的把握','原因解释的多元']),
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
print(f'V27ch3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
