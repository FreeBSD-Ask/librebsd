# -*- coding: utf-8 -*-
# 008-2 T311：V18 第1章 42 题落账；加 status_pre008 列；重签 title.ok＋approvals
import hashlib
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V18.tsv'; CAND=DIR+'/title_candidate/V18-ch1.tsv'
sel={}
for i,ln in enumerate(open(CAND,encoding='utf-8').read().split('\n')):
    if i==0 or not ln: continue
    f=ln.split('\t')
    if f[10]=='1': sel[f[1]]=f[3]
assert len(sel)==42,len(sel)

raw=open(TSV,'rb').read().decode('utf-8'); had=raw.endswith('\n')
L=raw.split('\n')
if L and L[-1]=='': L=L[:-1]
h=L[0].split('\t')
add_col = 'status_pre008' not in h
if add_col: h=h+['status_pre008']
i_sid=h.index('subsection_id'); i_ch=h.index('chapter'); i_t=h.index('title'); i_st=h.index('status'); i_pre=h.index('status_pre008')
out=[]; done=set()
for ln in L[1:]:
    f=ln.split('\t')
    if add_col: f=f+[f[i_st]]                 # status_pre008 = 原 status
    if f[i_ch]=='1' and f[i_sid] in sel:
        f[i_t]=sel[f[i_sid]]; f[i_st]='final'; done.add(f[i_sid])
    out.append('\t'.join(f))
assert done==set(sel),('未覆盖',set(sel)-done)
res='\t'.join(h)+'\n'+'\n'.join(out)
if had: res+='\n'
open(TSV,'wb').write(res.encode('utf-8'))
sha=hashlib.sha256(open(TSV,'rb').read()).hexdigest()
OLD='a59fa012d514651d40872645ba02466f7f0be954a52d3ab5599cd4bee2ef8892'
open(DIR+'/approved/V18.title.ok','wb').write(
 ('kind=title\nvol=V18\ntitle_count=608\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-07\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 V18 第1章 42 题落账（五候选 batch R1b0082V18C1；加 status_pre008 列全 608 行存原值；title→选中题、status=final；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V18','608',sha,'ykla','2026-12-07',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
print('新 sha256 =',sha)
b=open(TSV,'rb').read(); print('bytes',len(b),'bom' if b[:3]==b'\xef\xbb\xbf' else 'nobom','crlf' if b'\r\n' in b else 'lf','cols',len(h),'rows',len(out))
# 抽样
for ln in res.split('\n'):
    if ln.startswith('V18.1.1.1\t') or ln.startswith('V18.2.1.1\t'):
        ff=ln.split('\t'); print(ff[0],'|',ff[4],'| st=',ff[i_st],'| pre=',ff[i_pre])