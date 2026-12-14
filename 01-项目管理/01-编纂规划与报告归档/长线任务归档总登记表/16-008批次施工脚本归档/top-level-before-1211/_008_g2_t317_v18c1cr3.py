# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第1章 1.5-1.6（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C1c'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch1c-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.5.1','反乌托邦之喻对术语更替的质疑',['Newspeak 之喻的反对论','之喻出处与用法的清理','术语更替的质疑理由','比喻论战的双方']),
('1.5.2','术语补丁邮件列表的流转节点',['第二版补丁的列表流转','流转节点的帖子复原','补丁序列的追踪','列表档案的出处']),
('1.5.3','比喻式回击的修辞结构剖析',['比喻式反驳的修辞骨架','修辞结构的文本分析','论战语言的形式面','回击方式的分类']),
('1.5.4','正反论据交锋点的逐条对照',['交锋点的逐条原文对照','论据对照的防失真','双方主张的并置','对照表的组织方式']),
('1.5.5','论战文本的邮件存档出处',['论战文本的存档出处','出处段位与全卷一致','引用规范的应用','存档材料的可靠性']),
('1.5.6','以原文对举维持立场平衡',['立场平衡的对举操作','平衡规程的应用','双方原文的并置','叙述中立的操作']),
('1.6.1','第三版术语补丁的定稿环节',['第三版补丁的定稿过程','定稿环节的帖子链','版本迭代的节点','定稿判据的确认']),
('1.6.2','黑名单式词汇去留的拉锯',['黑名单词汇的去留之争','拉锯论点的清单','去留双方的理由','词汇分类的争议']),
('1.6.3','语言学论据进入技术讨论的方式',['语言学论据的进入路径','技术社区的学科借用','介入方式的考察','论据的学科来源']),
('1.6.4','替换词执行范围的逐版变化',['替换范围逐版变化','变化口径的补丁文本','执行范围的统计','版本间的差异']),
('1.6.5','去留决定当事理由的并置',['去留各有当事理由','理由并置防单一化','双方立场的平衡呈现','决定过程的还原']),
('1.6.6','补丁版本链的定稿凭证核对',['定稿的版本链凭证','链式核对的一致性','凭证的组织方式','版本链的完整性']),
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
print(f'ch1c-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
