# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V29 9.7（5 小节×5 候选→择优落账），重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V29C43'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V29.tsv'; OUT=DIR+'/title_candidate/V29-ch43-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='29' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('9.7.1','讽刺手册与檄文',['讽刺的修辞策略','文本形态的分类','檄文式文章的笔法','批评文体的两个极端']),
('9.7.2','不一致、陷阱与文档缺失',['批评指向的三类问题','技术缺陷的清单','文档缺失的指责','问题指向的分布']),
('9.7.3','辩护方的回应策略',['承认缺陷的姿态','取舍论的辩护','回应的修辞','策略的成效']),
('9.7.4','批评的史料价值重估',['使用者体验的记录','价值的再评估','重估的理由','批评作为史料']),
('9.7.5','批评对象而非人身',['划界依据的说明','对事不对人的规范','划界的判据','依据的澄清']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel={}
for key,s,alts in D:
    sid='V29.'+key; uid=uidmap[key]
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
OLD='d09821839d4a89077ce682c29cee8118ca61af6f68d0ea45420f7a1e4caf643c'
assert open(DIR+'/approved/V29.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V29.title.ok','wb').write(
 ('kind=title\nvol=V29\ntitle_count=275\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-12\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V29 9.7 共 5 题落账（学 V01 语感批 R3b0082V29C43；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V29','275',sha,'ykla','2026-12-12',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/5')
print('尾簇',Counter(t[-2:] for t in sel.values()))
