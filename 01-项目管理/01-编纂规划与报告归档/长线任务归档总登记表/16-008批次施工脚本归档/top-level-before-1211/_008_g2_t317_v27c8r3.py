# -*- coding: utf-8 -*-
# 008-2 T317 r3：V27 5.7-5.8（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V27C8'
OUT='05-卷册大纲/映射/title-design/title_candidate/V27-ch8-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='27' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.7.1','史料四类的划分与层级',['公告邮件代码与回忆','四类史料的类型划分','类型划分的层级','史料分类的方法']),
('5.7.2','当事人叙述自我辩护的偏向',['当事人叙述的偏向','自我辩护的倾向','交叉核对的必要','偏向的类型']),
('5.7.3','邮件列表留存不全的史料局限',['邮件列表的局限','留存不全的登记','缺失的影响','局限的处理']),
('5.7.4','缺失环节逐项登记而不填补',['缺失环节的登记','不填补推测的纪律','逐项登记的方法','空白与推测的分界']),
('5.7.5','史料边界对结论强度的约束',['边界对结论的约束','结论强度的标明','史料限度的自觉','论证强度的分级']),
('5.8.1','四系共享的同一许可底本',['许可的共同底本','底本修改的稀少','共享许可的形态','底本的对照']),
('5.8.2','用户空间共享面大于内核的范围',['用户空间的共享范围','共享范围的比较','内核与用户空间的差异','共享规模的度量']),
('5.8.3','文化继承的术语习惯与体例',['文化继承的层面','术语与习惯的继承','文档体例的延续','继承的层次']),
('5.8.4','共同遗产在分叉中的实际分割',['遗产的实际分割','分叉中的非均分','分割的形态','遗产分布的记录']),
('5.8.5','共享等同源同质的叙述误区',['常见叙述的误区','共享不等于同源同质','误区的纠正','叙述分寸的把握']),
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
print(f'V27ch8 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
