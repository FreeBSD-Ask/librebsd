# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V63 3.11（5 小节×5 候选→择优落账），重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V63C36'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V63.tsv'; OUT=DIR+'/title_candidate/V63-ch36-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='63' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('3.11.1','当时语境的重建',['硬件代际与产业格局','语境的抽离效应','重建的方法','1992 年的技术条件']),
('3.11.2','事后叙述的选择性',['胜者之言','历史记忆的筛选','略去的论据','选择性的机制']),
('3.11.3','纪念文本的叙事倾向',['转折点叙事的构造','档案校分寸','纪念性写作','倾向与史实进度']),
('3.11.4','档案对叙述的校验',['增删之处的测量','逐帖对读的方法','对照的操作','校验的限度']),
('3.11.5','治理论战的修辞',['固化姿态的引用','谱系式援引的用法','快速迭代的反面教材','修辞的效力']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel={}
for key,s,alts in D:
    sid='V63.'+key; uid=uidmap[key]
    cands=[s]+alts
    assert len(set(cands))==5,key
    for no,(t,sc,rs) in enumerate(zip(cands,SC,RS),1):
        T,C,S,Dd,R=sc
        rows.append([uid,sid,str(no),t,str(T),str(C),str(S),str(Dd),str(R),str(sum(sc)),'1' if no==1 else '0',rs,BATCH])
    sel[sid]=s
h=['target_uid','subsection_id','candidate_no','title','T','C','S','D','R','total','selected','reason','batch']
open(OUT,'wb').write(('\t'.join(h)+'\n'+'\n'.join('\t'.join(r) for r in rows)+'\n').encode('utf-8'))
raw=open(TSV,'rb').read().decode('utf-8'); had=raw.endswith('\n')
L=raw.split('\n')
if L and L[-1]=='': L=L[:-1]
hh=L[0].split('\t'); i_sid=hh.index('subsection_id'); i_t=hh.index('title'); i_st=hh.index('status')
out=[]; done=set()
for ln in L[1:]:
    f=ln.split('\t')
    if f[i_sid] in sel:
        f[i_t]=sel[f[i_sid]]; f[i_st]='final'; done.add(f[i_sid])
    out.append('\t'.join(f))
assert done==set(sel),('未覆盖',set(sel)-done)
res='\t'.join(hh)+'\n'+'\n'.join(out)
if had: res+='\n'
open(TSV,'wb').write(res.encode('utf-8'))
sha=hashlib.sha256(open(TSV,'rb').read()).hexdigest()
OLD='bf1817b0831b3533ba00ce4f8ec9030da1859e04f04ddb01525bd3a0af242148'
assert open(DIR+'/approved/V63.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V63.title.ok','wb').write(
 ('kind=title\nvol=V63\ntitle_count=329\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-13\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V63 3.11 共 5 题落账（学 V01 语感批 R3b0082V63C36；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V63','329',sha,'ykla','2026-12-13',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/',len(L2))
print('尾簇',Counter(t[-2:] for t in sel.values()))
