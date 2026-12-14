# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V29 5.6（5 小节×5 候选→择优落账），重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V29C20'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V29.tsv'; OUT=DIR+'/title_candidate/V29-ch20-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='29' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.6.1','后设概念的年代界限',['概念晚于史事的误用','倒投的界限所在','后设概念的使用分寸','年代错位的两种形态']),
('5.6.2','语汇年代的考证方法',['首次用例与语境互证','语汇断代的证据链','考证操作的具体步骤','年代判定的技术要点']),
('5.6.3','倒投的两类典型情形',['以开源释自由的误读','以社区释共同体的错位','语汇挪用的两种方式','概念置换的常见路径']),
('5.6.4','分期各用语汇的纪律',['引文从原文的规则','分期纪律的执行','语汇使用的年代边界','各期语汇的隔离原则']),
('5.6.5','分期纪律与话语挪用的分工',['本卷与后续卷的接口','话语挪用的后续处理','分工边界的划定','两卷职责的衔接']),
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
OLD='c26653ebe7fe40cf766fd534c42b463b5beb40714539e459190042307d73732a'
assert open(DIR+'/approved/V29.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V29.title.ok','wb').write(
 ('kind=title\nvol=V29\ntitle_count=275\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-11\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V29 5.6 共 5 题落账（学 V01 语感批 R3b0082V29C20；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V29','275',sha,'ykla','2026-12-11',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/5')
print('尾簇',Counter(t[-2:] for t in sel.values()))
