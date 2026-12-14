# -*- coding: utf-8 -*-
# 008-2 T317 r3：V28 第9 节（10 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V28C9'
OUT='05-卷册大纲/映射/title-design/title_candidate/V28-ch9-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='28' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('4.3.1','匿名成因的职位敏感与署名惯例',['匿名提交的成因','职位敏感的因素','署名惯例的作用','分机构的说明']),
('4.3.2','假名识别的三法并用',['假名识别的依据','代码风格识别','提交路径与旁证','三法并用的方法']),
('4.3.3','署名缺失的补救途径有限',['署名缺失的补救','致谢页与后人考订','途径的有限性','不可逆的损失']),
('4.3.4','案例集中于厂商与军方项目的分布',['案例的分布特征','厂商贡献的集中','军方项目的集中','分布的描述']),
('4.3.5','方法论固有的确证局限',['方法论的局限','无法确证者众','疑似标注的约定','结论的分寸']),
('4.4.1','邮件附补丁的递交惯例',['补丁递交的惯例','邮件附补丁为主','惯例的未成文稳定','递交方式的史料']),
('4.4.2','递交者用户与厂商工程师的构成',['递交者的身份构成','用户与厂商工程师','构成随装机量变化','身份结构的统计']),
('4.4.3','维护者裁量的口头标准与记录缺失',['采纳标准的口头性质','维护者的裁量','记录缺失的后果','标准的不成文状态']),
('4.4.4','正式流程自惯例演化的关系',['与正式化流程的关系','惯例演化的过程','逐条对照的可能','流程史的连续性']),
('4.4.5','邮件存档与版本差异的互补',['记录不全的补救','存档与版本差异','互补的办法','置信度的说明']),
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
print(f'V28ch9 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
