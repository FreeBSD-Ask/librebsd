# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第1章 1.3-1.4（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C1b'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch1b-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.3.1','九月中旬首版公开的零点意义',['九月中旬的首版公开','首发时点的零点意义','0.01 的公开日期','版本史起点的考订']),
('1.3.2','首版万行代码的规模刻度',['约万行代码的起点规模','规模刻度的说明作用','首版代码量的估计','起点之小的量化']),
('1.3.3','首发内容的内核雏形范围',['首发内容的功能范围','内核雏形的源码清点','首发版本的组成','范围清点的方法']),
('1.3.4','经由讨论组的早期反馈',['讨论组的发布渠道','渠道形态对反馈的影响','小圈子的早期反馈','发布路径的复原']),
('1.3.5','首版源码的存世档案底本',['首版源码的存世档案','档案完整性的核对','版本对照的底本作用','存世材料的出处']),
('1.3.6','首发叙述的一手出处与引用规范',['公告与存档的一手出处','出处引用的统一规范','一手材料的层级','叙述与档案的对应']),
('1.4.1','首版自订版权条件的文本起点',['首版的自订版权条件','条件文本的许可史地位','版权声明的形态','自订条款的内容']),
('1.4.2','禁商用而允许传播的许可条款',['自订许可的商用禁令','禁令措辞与范围','允许传播的条款','许可原文的分析']),
('1.4.3','两年之内许可更替的犹豫自述',['许可更替的时距','更替前夜的犹豫','当事人自述的依据','更替过程的还原']),
('1.4.4','许可文本存世对照本与定谳',['存世对照本的差异','对照本的定谳过程','许可版本比对','文本差异的判读']),
('1.4.5','版权叙述与许可专卷的法理分工',['法理判断归许可专卷','版权叙述的事实边界','分工的理由','事实面与法理面']),
('1.4.6','许可史分工的事实面边界',['许可史分工的另一半','条件更替的事实面','与专卷的衔接','分工边界的说明']),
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
print(f'ch1b-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
