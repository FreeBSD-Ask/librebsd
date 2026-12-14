# -*- coding: utf-8 -*-
# 008-2 T312：design 索引／fragments／C1-C4 的 title 列同步 V18.tsv，并重签 land.ok
import hashlib, os
ROOT='05-卷大纲'if False else '05-卷册大纲'
TD=ROOT+'/映射/title-design'; DG=ROOT+'/映射/design'
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
# 1) 新题映射
tmap={}
for ln in open(TD+'/V18.tsv',encoding='utf-8').read().split('\n')[1:]:
    if not ln: continue
    f=ln.split('\t'); tmap[f[0]]=f[4]
print('题数',len(tmap))
def sync(path,idfn):
    raw=open(path,'rb').read().decode('utf-8'); had=raw.endswith('\n')
    lines=raw.split('\n')
    if had: lines=lines[:-1]
    h=lines[0].split('\t'); it=h.index('title')
    n=0
    out=[lines[0]]
    for ln in lines[1:]:
        if not ln: continue
        f=ln.split('\t')
        sid=idfn(f)
        if sid in tmap and f[it]!=tmap[sid]:
            f[it]=tmap[sid]; n+=1
        out.append('\t'.join(f))
    res='\n'.join(out)+('\n' if had else '')
    open(path,'wb').write(res.encode('utf-8'))
    print(os.path.basename(path),'改',n,'sha',sha(path)[:8])
    return len(out)-1
sync(DG+'/V18.tsv', lambda f: f[0])
def frag_id(f):
    vol=f[0].zfill(2) if f[0].isdigit() else f[0]
    return 'V%s.%s'%(vol,f[3])
sync(DG+'/fragments/V18.tsv', frag_id)
for c in ('V18-C1.tsv','V18-C2.tsv','V18-C3.tsv','V18-C4.tsv'):
    sync(DG+'/'+c, lambda f: f[4])
# 2) 重签 land.ok
p=TD+'/approved/V18.land.ok'
kv={}
for ln in open(p,encoding='utf-8').read().split('\n'):
    if '=' in ln:
        k,v=ln.split('=',1); kv[k]=v
old_led=kv['ledger_sha256']
kv['ledger_sha256']=sha(TD+'/V18.tsv')
kv['design_index_sha256']=sha(DG+'/V18.tsv')
kv['fragments_sha256']=sha(DG+'/fragments/V18.tsv')
kv['ledger_main_sha256']=sha(DG+'/V18-C1.tsv')
kv['ledger_supp_sha256']=sha(DG+'/V18-C2.tsv')+'' if False else kv['ledger_supp_sha256']
order=['kind','vol','title_count','ledger_sha256','scope','design_card','design_card_sha256','ledger_main','ledger_main_sha256','ledger_supp','ledger_supp_sha256','design_index','design_index_sha256','fragments','fragments_sha256','blocks_total','blocks_landed','blocks_surplus','blocks_moved','blocks_compiled']
out=[]
for k in order:
    if k in kv: out.append(k+'='+kv[k])
open(p,'wb').write(('\n'.join(out)+'\n').encode('utf-8'))
print('land.ok 重签: ledger', kv['ledger_sha256'][:8], 'design', kv['design_index_sha256'][:8], 'frag', kv['fragments_sha256'][:8], 'main', kv['ledger_main_sha256'][:8], '(旧 ledger', old_led[:8]+')')
