# -*- coding: utf-8 -*-
# 008-2 修正：V63.7.7.3 题名 U+FFFD → 留（可确证缺字，按红线5恢复原字），重签 title.ok＋approvals
import hashlib
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V63.tsv'
raw=open(TSV,'rb').read().decode('utf-8')
bad='不可证部分的\ufffd\ufffd\ufffd白'
assert bad in raw, '未找到坏串'
raw=raw.replace(bad,'不可证部分的留白')
assert '\ufffd' not in raw
open(TSV,'wb').write(raw.encode('utf-8'))
sha=hashlib.sha256(open(TSV,'rb').read()).hexdigest()
p=DIR+'/approved/V63.title.ok'
kv=dict(l.split('=',1) for l in open(p,encoding='utf-8').read().split('\n') if '=' in l)
OLD=kv['ledger_sha256']
kv['ledger_sha256']=sha; kv['supersedes']=OLD[:8]; kv['approved_at']='2026-12-13'
order=['kind','vol','title_count','ledger_sha256','approved_by','approved_at','supersedes']
open(p,'wb').write(('\n'.join(k+'='+kv[k] for k in order)+'\n').encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 修正 V63.7.7.3 题名 U+FFFD→留（红线5 可确证缺字恢复原字；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V63','329',sha,'ykla','2026-12-13',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
print('fixed sha',sha)
