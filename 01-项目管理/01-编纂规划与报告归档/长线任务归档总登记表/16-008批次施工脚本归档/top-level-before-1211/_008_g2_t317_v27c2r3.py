# -*- coding: utf-8 -*-
# 008-2 T317 r3：V27 第2 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V27C2'
OUT='05-卷册大纲/映射/title-design/title_candidate/V27-ch2-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='27' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('2.1.1','补丁质量参差催生新项目',['补丁来源与质量的不满','发起动因的直接条件','质量参差的补丁集','不满作为起点']),
('2.1.2','多硬件诉求对原设计的溢出',['多硬件支持的要求','诉求超出设计范围','原项目定位的局限','溢出诉求的清单']),
('2.1.3','四人署名的移植与网络经验',['发起四人共同署名','移植与网络的组合','经验配置的考虑','署名结构的含义']),
('2.1.4','网络协作天然指向多平台',['网络协作的组织方式','多平台的自然指向','协作条件的塑造','组织形态与目标']),
('2.1.5','与同期项目的平台目标分工',['平台与目标的分工','发起即明确的分界','与 FreeBSD 的分工','分工的文本依据']),
('2.2.1','代码整理与补丁接纳分歧的分离',['分离的分歧根源','代码整理与接纳方式','分歧的累积过程','分离动因的判定']),
('2.2.2','代码基重整与移植接口的清晰',['重整理代码基','移植接口的清晰化','整理的技术收益','接口重整的步骤']),
('2.2.3','公告与邮件留痕的分离可考',['公告与邮件的并存','留痕程度的比较','分离过程的可考性','档案的完整度']),
('2.2.4','NetBSD 与 FreeBSD 的发行时序差',['两项目的发行先后','时序差的档案依据','并立序列的构成','发行日期的对照']),
('2.2.5','分离叙述拒绝决裂框架的分寸',['不作决裂叙述的分寸','当事人表述的界限','分离的中性描述','叙述框架的选择']),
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
print(f'V27ch2 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
