# -*- coding: utf-8 -*-
# 008-2 T311：V18 第2章 12 题落账，重签 title.ok＋approvals（status_pre008 已在）
import hashlib
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V18.tsv'; CAND=DIR+'/title_candidate/V18-ch2.tsv'
sel={}
for i,ln in enumerate(open(CAND,encoding='utf-8').read().split('\n')):
    if i==0 or not ln: continue
    f=ln.split('\t')
    if f[10]=='1': sel[f[1]]=f[3]
assert len(sel)==12,len(sel)
raw=open(TSV,'rb').read().decode('utf-8'); had=raw.endswith('\n')
L=raw.split('\n')
if L and L[-1]=='': L=L[:-1]
h=L[0].split('\t'); i_sid=h.index('subsection_id'); i_ch=h.index('chapter'); i_t=h.index('title'); i_st=h.index('status')
out=[]; done=set()
for ln in L[1:]:
    f=ln.split('\t')
    if f[i_ch]=='2' and f[i_sid] in sel:
        f[i_t]=sel[f[i_sid]]; f[i_st]='final'; done.add(f[i_sid])
    out.append('\t'.join(f))
assert done==set(sel),('未覆盖',set(sel)-done)
res='\t'.join(h)+'\n'+'\n'.join(out)
if had: res+='\n'
open(TSV,'wb').write(res.encode('utf-8'))
sha=hashlib.sha256(open(TSV,'rb').read()).hexdigest()
OLD='7a51a722670c559bdb3f4fea16e9b41213ac21fe856eed1ac1569b087d7720ee'
open(DIR+'/approved/V18.title.ok','wb').write(
 ('kind=title\nvol=V18\ntitle_count=608\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-07\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 V18 第2章 12 题落账（五候选 R1b0082V18C2；title→选中题、status=final；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V18','608',sha,'ykla','2026-12-07',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
print('新 sha',sha)
import csv
from collections import Counter
rt=[r['title'] for r in csv.DictReader(open(TSV,encoding='utf-8'),delimiter='\t')]
c=Counter(t[-2:] for t in rt)
print('整卷尾簇>3:',{k:v for k,v in c.items() if v>3} or 'NONE')