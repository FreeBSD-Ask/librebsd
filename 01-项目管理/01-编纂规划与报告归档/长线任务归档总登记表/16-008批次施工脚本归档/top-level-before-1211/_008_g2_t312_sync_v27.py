# -*- coding: utf-8 -*-
# 008-2 T312：V27 design 索引／fragments／C1-C5 的 title 列同步 V27.tsv，并重签 land.ok 的哈希字段
import hashlib, os
ROOT='05-卷册大纲'
TD=ROOT+'/映射/title-design'; DG=ROOT+'/映射/design'
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
tmap={}
for ln in open(TD+'/V27.tsv',encoding='utf-8').read().split('\n')[1:]:
    if not ln: continue
    f=ln.split('\t'); tmap[f[0]]=f[4]
print('题数',len(tmap))
def sync(path,idfn):
    raw=open(path,'rb').read().decode('utf-8'); had=raw.endswith('\n')
    lines=raw.split('\n')
    if had: lines=lines[:-1]
    h=lines[0].split('\t')
    if 'title' not in h:
        print(os.path.basename(path),'无 title 列，跳过'); return
    it=h.index('title'); n=0
    out=[lines[0]]
    for ln in lines[1:]:
        if not ln: continue
        f=ln.split('\t')
        sid=idfn(f)
        if sid in tmap and f[it]!=tmap[sid]:
            f[it]=tmap[sid]; n+=1
        out.append('\t'.join(f))
    open(path,'wb').write(('\n'.join(out)+('\n' if had else '')).encode('utf-8'))
    print(os.path.basename(path),'改',n)
sync(DG+'/V27.tsv', lambda f: f[0])
sync(DG+'/fragments/V27.tsv', lambda f: 'V%s.%s'%(f[0].zfill(2) if f[0].isdigit() else f[0], f[3]))
for c in ('V27-C1.tsv','V27-C2.tsv','V27-C3.tsv','V27-C4.tsv','V27-C5.tsv'):
    sync(DG+'/'+c, lambda f: f[4])
# 重签 land.ok 哈希字段
p=TD+'/approved/V27.land.ok'
lines=[l for l in open(p,encoding='utf-8').read().split('\n') if l]
upd={'ledger_sha256':sha(TD+'/V27.tsv'),
 'ledger_p1_sha256':sha(DG+'/V27-C1.tsv'),
 'ledger_p2_sha256':sha(DG+'/V27-C2.tsv'),
 'ledger_p3_sha256':sha(DG+'/V27-C3.tsv'),
 'ledger_p4_sha256':sha(DG+'/V27-C4.tsv'),
 'ledger_p5_sha256':sha(DG+'/V27-C5.tsv'),
 'design_index_sha256':sha(DG+'/V27.tsv'),
 'fragments_sha256':sha(DG+'/fragments/V27.tsv')}
out=[]
for l in lines:
    k=l.split('=',1)[0]
    if k in upd:
        out.append(k+'='+upd[k])
    else:
        out.append(l)
open(p,'wb').write(('\n'.join(out)+'\n').encode('utf-8'))
print('land.ok 重签完成: ledger',upd['ledger_sha256'][:8],'design',upd['design_index_sha256'][:8])
