# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V63 8.1（5 小节×5 候选→择优落账），重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V63C67'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V63.tsv'; OUT=DIR+'/title_candidate/V63-ch67-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='63' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('8.1.1','实验性方案的自述',['博客文本的第一手性','趣味取向的明示','自述的可核性','定位的措辞']),
('8.1.2','职责界定的立论',['PID 1 的特殊职责','问题域的限定','初始化系统的界定','界定的历史语境']),
('8.1.3','启动迟缓的问题化',['传统系统的迟缓指控','速度问题的提出','当事人文本的动因','问题化的过程']),
('8.1.4','先行替代方案的背景',['非首倡的定位','先行方案的多家采纳','关系的史料判定','承继而非起点']),
('8.1.5','一手文本构成的年表',['三类节点的选取','发帖与采纳日','默认切换日','年表的核验']),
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
OLD='ed47833eb5a65ed45f3aa2d7890a5d3fce16abcbd8a771e1e89dd812787cc360'
assert open(DIR+'/approved/V63.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V63.title.ok','wb').write(
 ('kind=title\nvol=V63\ntitle_count=329\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-13\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V63 8.1 共 5 题落账（学 V01 语感批 R3b0082V63C67；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V63','329',sha,'ykla','2026-12-13',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/',len(L2))
print('尾簇',Counter(t[-2:] for t in sel.values()))
