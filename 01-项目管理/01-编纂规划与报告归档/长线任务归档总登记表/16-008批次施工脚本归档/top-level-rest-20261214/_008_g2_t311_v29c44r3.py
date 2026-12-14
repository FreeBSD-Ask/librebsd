# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V29 9.8（5 小节×5 候选→择优落账），V29 全卷收官，重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V29C44'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V29.tsv'; OUT=DIR+'/title_candidate/V29-ch44-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='29' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('9.8.1','工程美学而非艺术美学',['学科位置的两端','工程取向的定位','位置辨析的理由','美学参照的选取']),
('9.8.2','框架多而实证少',['研究现状的评估','实证不足的缺口','框架的增殖','现状的结构性失衡']),
('9.8.3','描述而非评价的定位',['描述性工具的边界','评价功能的缺位','适用性的两层判断','框架适用的限度']),
('9.8.4','同一框架与不同例证',['跨卷分工的规则','例证分配的办法','框架共享的好处','分工口径的说明']),
('9.8.5','框架不构成论证',['参照使用的分寸','分寸的把握方式','引用的限度','论证与框架之别']),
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
OLD='bb722702e26522c1fc0c0c45093b141facc657a9fe084a36e8f9a5de9dc2d0aa'
assert open(DIR+'/approved/V29.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V29.title.ok','wb').write(
 ('kind=title\nvol=V29\ntitle_count=275\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-12\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V29 9.8 共 5 题落账（V29 全卷收官；学 V01 语感批 R3b0082V29C44；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V29','275',sha,'ykla','2026-12-12',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/5')
print('尾簇',Counter(t[-2:] for t in sel.values()))
