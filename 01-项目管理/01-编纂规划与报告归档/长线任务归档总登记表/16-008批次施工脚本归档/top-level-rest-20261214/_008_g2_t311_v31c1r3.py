# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V31 1.1（6 小节×5 候选→择优落账），重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V31C1'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V31.tsv'; OUT=DIR+'/title_candidate/V31-ch1-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='31' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.1.1','内核结构的三次重组',['三段演化的结构史','从单体内核到分层','结构演化的分期','PDP-11 到 Lite2 的跨度']),
('1.1.2','地址空间与内存的上限',['早期内核的物质条件','单体内核的组织方式','小型机的技术条件','约束如何塑造结构']),
('1.1.3','VAX 移植与 3BSD 的分野',['移植带来的结构转折','3BSD 的发行地位','VAX 时代的技术起点','分野的证据']),
('1.1.4','网络栈与 sockets 的并入',['4.2BSD 的功能跃迁','跃迁的技术内容','功能扩张的代价','节点意义']),
('1.1.5','Lite 化与代码清源',['重写与去原始代码','清源对结构的影响','Lite 化的推进','定型的标志']),
('1.1.6','结构演化的可考证据',['发行物与档案的互证','每步的可考性','证据的来源分布','分层演化的凭证']),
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
OLD='5231d835e017e73caf0400bf4eed3de99245b9a23eddffa77e206387f0df2227'
assert open(DIR+'/approved/V31.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V31.title.ok','wb').write(
 ('kind=title\nvol=V31\ntitle_count=204\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-12\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V31 1.1 共 6 题落账（学 V01 语感批 R3b0082V31C1；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V31','204',sha,'ykla','2026-12-12',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/',len(L2))
print('尾簇',Counter(t[-2:] for t in sel.values()))
