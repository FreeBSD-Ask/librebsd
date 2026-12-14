# -*- coding: utf-8 -*-
# 008-2 T311 r3：V18 第4章 4.15-4.18（24 题）落账，重签 title.ok＋approvals
import hashlib
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V18.tsv'
sel={}
for CAND in [DIR+'/title_candidate/V18-ch4h-r3.tsv',DIR+'/title_candidate/V18-ch4i-r3.tsv']:
    for i,ln in enumerate(open(CAND,encoding='utf-8').read().split('\n')):
        if i==0 or not ln: continue
        f=ln.split('\t')
        if f[10]=='1': sel[f[1]]=f[3]
assert len(sel)==24,len(sel)
raw=open(TSV,'rb').read().decode('utf-8'); had=raw.endswith('\n')
L=raw.split('\n')
if L and L[-1]=='': L=L[:-1]
h=L[0].split('\t'); i_sid=h.index('subsection_id'); i_ch=h.index('chapter'); i_sec=h.index('section'); i_t=h.index('title'); i_st=h.index('status')
out=[]; done=set()
for ln in L[1:]:
    f=ln.split('\t')
    if f[i_ch]=='4' and int(f[i_sec])>=15 and f[i_sid] in sel:
        f[i_t]=sel[f[i_sid]]; f[i_st]='final'; done.add(f[i_sid])
    out.append('\t'.join(f))
assert done==set(sel),('未覆盖',set(sel)-done)
res='\t'.join(h)+'\n'+'\n'.join(out)
if had: res+='\n'
open(TSV,'wb').write(res.encode('utf-8'))
sha=hashlib.sha256(open(TSV,'rb').read()).hexdigest()
OLD=[l.split('=',1)[1] for l in open(DIR+'/approved/V18.title.ok',encoding='utf-8').read().split('\n') if l.startswith('ledger_sha256=')][0]
open(DIR+'/approved/V18.title.ok','wb').write(
 ('kind=title\nvol=V18\ntitle_count=608\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-08\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V18 第4章 4.15-4.18 共 24 题落账（学 V01 ch1-3 语感批 R3b0082V18C4h／C4i；第4章 113 全数完成；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V18','608',sha,'ykla','2026-12-08',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
print('新 sha',sha)
