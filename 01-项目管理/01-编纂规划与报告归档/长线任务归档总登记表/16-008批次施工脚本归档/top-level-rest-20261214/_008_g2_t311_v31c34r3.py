# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V31 8.5（6 小节×5 候选→择优落账），V31 全卷收官，重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V31C34'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V31.tsv'; OUT=DIR+'/title_candidate/V31-ch34-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='31' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('8.5.1','Ingres 的关系数据库奠基',['关系理论的工程化','数据库传统的源头','奠基的技术内容','Ingres 的史料']),
('8.5.2','POSTGRES 的八年计划',['八年推进的节奏','计划性的来源','POSTGRES 的目标','长期项目的组织']),
('8.5.3','对象关系的概念突破',['对象关系的融合','突破的技术含义','概念的先声','与关系模型的接续']),
('8.5.4','Berkeley DB 的无束缚重写',['摆脱 AT&T 束缚','重立的动因','重写的范围','两人协作的分工']),
('8.5.5','4.4BSD 的收录节点',['首发与收录','收录的时间线','版本史的位置','收录的意义']),
('8.5.6','PostgreSQL 分驻的说明',['更名后的谱系','分驻的史料理由','交代的边界','作品史卷的分流']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel={}
for key,s,alts in D:
    sid='V31.'+key; uid=uidmap[key]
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
OLD='2638a606f9f01e9e2096926edc8c59727bdb86a76a47fa98b2a06bc69f1ea000'
assert open(DIR+'/approved/V31.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V31.title.ok','wb').write(
 ('kind=title\nvol=V31\ntitle_count=204\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-12\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V31 8.5 共 6 题落账（V31 全卷收官；学 V01 语感批 R3b0082V31C34；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V31','204',sha,'ykla','2026-12-12',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/',len(L2))
print('尾簇',Counter(t[-2:] for t in sel.values()))
