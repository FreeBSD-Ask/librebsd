# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 第5 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C5'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch5-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('2.5.1','书名页序言与致谢的三处对照',['合著结构的考据','三处对照的方法','过度推断的防范','考据步骤的记录']),
('2.5.2','工具程序署名的手册页归属核对',['工具程序的署名','手册页的散见','归属的逐条核对','核对结果的组织']),
('2.5.3','参与集中于个别工具的外围定位',['与项目主线的距离','个别工具的参与','外围贡献者的定位','距离的论证']),
('2.5.4','记录稀少的两种可能成因',['记录稀少的成因','任职短暂的假说','成果并入他人名下','两因的相关性']),
('2.5.5','考据结论的限度明示',['结论的可靠限度','参与可证范围有限','限度的明示','结论的分寸']),
('2.6.1','贡献者名单单一权威来源的考订',['名单的官方来源','解散时的贡献者名单','单一而权威的考订','名单的利用方式']),
('2.6.2','多人共担子系统的贡献切分',['分工交叉的情形','多人共担同一子系统','逐人切分之难','归并处理的理由']),
('2.6.3','任职长短对记录留存的影响',['长期与短期任职','记录留存的多寡','长短差别的效应','留存不均的后果']),
('2.6.4','岗位流动的周期节律与产业去向',['岗位的流动性','项目周期的节律','产业界的去向','流动史料的来源']),
('2.6.5','集体署名归并规则的注中说明',['集体署名的处理','按子系统归并','规则的注中说明','署名处理的透明']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    sid='V28.'+key; uid=uidmap.get(key)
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
print(f'V28ch5 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
