# -*- coding: utf-8 -*-
# 008-2 T311 r3：V27 2.1-2.2（10 题）落账，重签 title.ok＋approvals
import hashlib
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V27.tsv'; CAND=DIR+'/title_candidate/V27-ch2-r3.tsv'
sel={}
for i,ln in enumerate(open(CAND,encoding='utf-8').read().split('\n')):
    if i==0 or not ln: continue
    f=ln.split('\t')
    if f[10]=='1': sel[f[1]]=f[3]
assert len(sel)==10,len(sel)
raw=open(TSV,'rb').read().decode('utf-8'); had=raw.endswith('\n')
L=raw.split('\n')
if L and L[-1]=='': L=L[:-1]
h=L[0].split('\t'); i_sid=h.index('subsection_id'); i_ch=h.index('chapter'); i_sec=h.index('section'); i_t=h.index('title')
i_st=h.index('status') if 'status' in h else None
out=[]; done=set()
for ln in L[1:]:
    f=ln.split('\t')
    if f[i_ch]=='2' and int(f[i_sec])<=2:
        if f[i_sid] in sel:
            f[i_t]=sel[f[i_sid]]
            if i_st is not None: f[i_st]='final'
            done.add(f[i_sid])
    out.append('\t'.join(f))
assert done==set(sel),('未覆盖',set(sel)-done)
res='\t'.join(h)+'\n'+'\n'.join(out)
if had: res+='\n'
open(TSV,'wb').write(res.encode('utf-8'))
sha=hashlib.sha256(open(TSV,'rb').read()).hexdigest()
OLD='67dd43b73e4a2b9632b1f9b389217c648887e2afc7067cee799235da46fa06e2'
open(DIR+'/approved/V27.title.ok','wb').write(
 ('kind=title\nvol=V27\ntitle_count=235\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-09\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V27 2.1-2.2 共 10 题落账（学 V01 ch1-3 语感批 R3b0082V27C2；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V27','235',sha,'ykla','2026-12-09',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
print('新 sha',sha)
