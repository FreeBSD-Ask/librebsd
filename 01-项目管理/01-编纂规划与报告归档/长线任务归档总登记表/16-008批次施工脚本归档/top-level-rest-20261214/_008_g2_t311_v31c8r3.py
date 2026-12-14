# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V31 3.1（6 小节×5 候选→择优落账），重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V31C8'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V31.tsv'; OUT=DIR+'/title_candidate/V31-ch8-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='31' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('3.1.1','缺引用位的分页难题',['无硬件引用位的困境','置换算法的依据缺失','难题的技术内容','约束下的设计空间']),
('3.1.2','可回收页的软件模拟',['引用位的软件替代','伯克利的解法','模拟方案的技术内容','解法的代价']),
('3.1.3','3BSD 的分页落地',['分页的引入时点','虚存的历史开端','落地过程的技术条件','版本与功能的对应']),
('3.1.4','交换到分页的转换',['按页调度的技术主线','从整体到按页','转换的实现要点','转换的工程代价']),
('3.1.5','负载控制的策略选择',['多道度的决定因素','置换算法的配套','策略选择的历史','控制与调度的衔接']),
('3.1.6','硬件缺口由软件补齐',['约束的史学意味','理解虚存的钥匙','软硬分工的启示','意味的双层解读']),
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
OLD='92e3857149ab8c03bca1e8e7d13f324746e06d782c8d581d831a9dc051d8c57d'
assert open(DIR+'/approved/V31.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V31.title.ok','wb').write(
 ('kind=title\nvol=V31\ntitle_count=204\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-12\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V31 3.1 共 6 题落账（学 V01 语感批 R3b0082V31C8；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V31','204',sha,'ykla','2026-12-12',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/',len(L2))
print('尾簇',Counter(t[-2:] for t in sel.values()))
