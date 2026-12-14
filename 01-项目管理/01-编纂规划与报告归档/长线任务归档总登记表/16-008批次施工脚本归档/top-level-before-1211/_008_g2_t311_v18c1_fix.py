# -*- coding: utf-8 -*-
# 008-2 T311 订正：V18.1.3.4 B1 动词起首→改「渠道形态与反馈」；重签 title.ok＋approvals
import hashlib
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V18.tsv'; CAND=DIR+'/title_candidate/V18-ch1.tsv'
OLD='讨论组的发布渠道'; NEW='渠道形态与反馈'
# 候选件：翻转 selected
cw=open(CAND,encoding='utf-8').read().split('\n')
out=[cw[0]]
for ln in cw[1:]:
    if not ln: continue
    f=ln.split('\t')
    if f[1]=='V18.1.3.4':
        if f[3]==NEW: f[10]='1'
        elif f[3]==OLD: f[10]='0'
    out.append('\t'.join(f))
open(CAND,'wb').write(('\n'.join(out)+'\n').encode('utf-8'))
# V18.tsv 改 1.3.4
raw=open(TSV,'rb').read().decode('utf-8'); had=raw.endswith('\n')
L=raw.split('\n')
if L and L[-1]=='': L=L[:-1]
h=L[0].split('\t')
for j in range(1,len(L)):
    f=L[j].split('\t')
    if f[0]=='V18.1.3.4': f[4]=NEW; L[j]='\t'.join(f)
res='\n'.join(L)+('\n' if had else '')
open(TSV,'wb').write(res.encode('utf-8'))
sha=hashlib.sha256(open(TSV,'rb').read()).hexdigest()
OLD_SHA='a59fa012d514651d40872645ba02466f7f0be954a52d3ab5599cd4bee2ef8892'
open(DIR+'/approved/V18.title.ok','wb').write(
 ('kind=title\nvol=V18\ntitle_count=608\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-07\nsupersedes=%s\n'%(sha,OLD_SHA[:8])).encode('utf-8'))
# approvals：修正本批末行 sha（我不新增行，改上一行——上一行是本批 V18 行）
ap=DIR+'/approvals.tsv'; al=open(ap,'rb').read().decode('utf-8').rstrip('\n').split('\n')
for i in range(len(al)-1,-1,-1):
    if al[i].startswith('title\tV18\t') and 'V18C1' in al[i]:
        f=al[i].split('\t'); f[3]=sha
        f[6]='008-2 T311 V18 第1章 42 题落账（五候选 R1b0082V18C1；加 status_pre008；含 B1 订正 1.3.4→渠道形态与反馈；supersedes %s）'%OLD_SHA[:8]
        al[i]='\t'.join(f); break
open(ap,'wb').write(('\n'.join(al)+'\n').encode('utf-8'))
print('新 sha',sha,'1.3.4 =',NEW)
for ln in open(TSV,encoding='utf-8').read().split('\n'):
    if ln.startswith('V18.1.3.4\t'): print('V18.tsv 1.3.4 =',ln.split('\t')[4])