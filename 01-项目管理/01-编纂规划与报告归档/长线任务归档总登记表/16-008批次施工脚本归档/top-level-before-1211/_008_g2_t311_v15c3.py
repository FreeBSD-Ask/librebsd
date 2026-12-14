# -*- coding: utf-8 -*-
# 008-2 T311：V15 第3章 36 选中题写入台账，重签 title.ok＋approvals（status=final，status_pre008 保留）
import hashlib
DIR='05-卷册大纲/映射/title-design'
TSV=DIR+'/V15.tsv'; CAND=DIR+'/title_candidate/V15-ch3.tsv'

sel={}
for i,ln in enumerate(open(CAND,encoding='utf-8').read().split('\n')):
    if i==0 or not ln: continue
    f=ln.split('\t')
    if f[10]=='1': sel[f[1]]=f[3]
assert len(sel)==36,len(sel)

raw=open(TSV,'rb').read().decode('utf-8'); had=raw.endswith('\n')
L=raw.split('\n')
if L and L[-1]=='': L=L[:-1]
h=L[0].split('\t'); i_sid=h.index('subsection_id'); i_ch=h.index('chapter'); i_t=h.index('title'); i_st=h.index('status')
out=[]; done=set()
for ln in L[1:]:
    f=ln.split('\t')
    if f[i_ch]=='3' and f[i_sid] in sel:
        f[i_t]=sel[f[i_sid]]; f[i_st]='final'; done.add(f[i_sid])
    out.append('\t'.join(f))
assert done==set(sel),('未覆盖',set(sel)-done)
res='\t'.join(h)+'\n'+'\n'.join(out)
if had: res+='\n'
open(TSV,'wb').write(res.encode('utf-8'))

sha=hashlib.sha256(open(TSV,'rb').read()).hexdigest()
OLD='a743b136c8202f6bc53d552a12e713062f02f00c1956d585492d0a6778e36dc1'
open(DIR+'/approved/V15.title.ok','wb').write(
 ('kind=title\nvol=V15\ntitle_count=114\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-07\n'%sha).encode('utf-8'))
ap=DIR+'/approvals.tsv'
d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 第3章 36 题落账（五候选 batch R1b0082V15C3；title→选中题、status=final；status_pre008 不变；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V15','114',sha,'ykla','2026-12-07',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
print('新 sha256 =',sha)
b=open(TSV,'rb').read()
print('bytes',len(b),'bom' if b[:3]==b'\xef\xbb\xbf' else 'nobom','crlf' if b'\r\n' in b else 'lf')
# 尾簇全卷核对
from collections import Counter
titles=[l.split('\t')[4] for l in res.split('\n')[1:] if l]
c=Counter(t[-2:] for t in titles)
print('尾簇>3:',{k:v for k,v in c.items() if v>3} or 'NONE','| 约束=',c.get('约束',0))