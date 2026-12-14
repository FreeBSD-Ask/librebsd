# -*- coding: utf-8 -*-
# 008-2 T311：V15 第4章 42 选中题写入台账，重签 title.ok＋approvals（status=final）
import hashlib
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V15.tsv'; CAND=DIR+'/title_candidate/V15-ch4.tsv'
sel={}
for i,ln in enumerate(open(CAND,encoding='utf-8').read().split('\n')):
    if i==0 or not ln: continue
    f=ln.split('\t')
    if f[10]=='1': sel[f[1]]=f[3]
assert len(sel)==42,len(sel)
raw=open(TSV,'rb').read().decode('utf-8'); had=raw.endswith('\n')
L=raw.split('\n')
if L and L[-1]=='': L=L[:-1]
h=L[0].split('\t'); i_sid=h.index('subsection_id'); i_ch=h.index('chapter'); i_t=h.index('title'); i_st=h.index('status')
out=[]; done=set()
for ln in L[1:]:
    f=ln.split('\t')
    if f[i_ch]=='4' and f[i_sid] in sel:
        f[i_t]=sel[f[i_sid]]; f[i_st]='final'; done.add(f[i_sid])
    out.append('\t'.join(f))
assert done==set(sel),('未覆盖',set(sel)-done)
res='\t'.join(h)+'\n'+'\n'.join(out)
if had: res+='\n'
open(TSV,'wb').write(res.encode('utf-8'))
sha=hashlib.sha256(open(TSV,'rb').read()).hexdigest()
OLD='8f04b39682f9ff119207e4f77975080cc5c99c4f95f24db5638db645cf6fe9f2'
open(DIR+'/approved/V15.title.ok','wb').write(
 ('kind=title\nvol=V15\ntitle_count=114\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-07\n'%sha).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 第4章 42 题落账（五候选 batch R1b0082V15C4；title→选中题、status=final；status_pre008 不变；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V15','114',sha,'ykla','2026-12-07',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
print('新 sha256 =',sha)
b=open(TSV,'rb').read(); print('bytes',len(b),'bom' if b[:3]==b'\xef\xbb\xbf' else 'nobom','crlf' if b'\r\n' in b else 'lf')
# 整卷 C8 终值
import csv
from collections import Counter
rt=[r['title'] for r in csv.DictReader(open(TSV,encoding='utf-8'),delimiter='\t')]
a=sum(1 for t in rt if 8<=len(t)<=12); de=sum(1 for t in rt if '的' in t)
print(f'整卷 8-12 {a}/114={a/114*100:.1f}% ; 的 {de}/114={de/114*100:.1f}% ; 单题最大“的”',max(t.count("的") for t in rt))
c=Counter(t[-2:] for t in rt); print('尾簇>3:',{k:v for k,v in c.items() if v>3} or 'NONE','| 约束=',c.get('约束',0))
print('status 分布',Counter(r['status'] for r in csv.DictReader(open(TSV,encoding='utf-8'),delimiter='\t')))