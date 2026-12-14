# -*- coding: utf-8 -*-
# 008-2 T311 r2：V18 第4章下 4.13-4.18（37 题）落账，重签 title.ok＋approvals
import hashlib
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V18.tsv'; CAND=DIR+'/title_candidate/V18-ch4c-r2.tsv'
sel={}
for i,ln in enumerate(open(CAND,encoding='utf-8').read().split('\n')):
    if i==0 or not ln: continue
    f=ln.split('\t')
    if f[10]=='1': sel[f[1]]=f[3]
assert len(sel)==37,len(sel)
raw=open(TSV,'rb').read().decode('utf-8'); had=raw.endswith('\n')
L=raw.split('\n')
if L and L[-1]=='': L=L[:-1]
h=L[0].split('\t'); i_sid=h.index('subsection_id'); i_ch=h.index('chapter'); i_sec=h.index('section'); i_t=h.index('title'); i_st=h.index('status')
out=[]; done=set()
for ln in L[1:]:
    f=ln.split('\t')
    if f[i_ch]=='4' and int(f[i_sec])>=13 and f[i_sid] in sel:
        f[i_t]=sel[f[i_sid]]; f[i_st]='final'; done.add(f[i_sid])
    out.append('\t'.join(f))
assert done==set(sel),('未覆盖',set(sel)-done)
res='\t'.join(h)+'\n'+'\n'.join(out)
if had: res+='\n'
open(TSV,'wb').write(res.encode('utf-8'))
sha=hashlib.sha256(open(TSV,'rb').read()).hexdigest()
OLD='147f35c677f81eb9e3312264e83bf332da82a081f95c47bcfb62f6b06b2317d0'
open(DIR+'/approved/V18.title.ok','wb').write(
 ('kind=title\nvol=V18\ntitle_count=608\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-08\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r2 V18 第4章下 4.13-4.18 共 37 题落账（新风格批 R2b0082V18C4c；第4章 113 全数完成；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V18','608',sha,'ykla','2026-12-08',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
print('新 sha',sha)
