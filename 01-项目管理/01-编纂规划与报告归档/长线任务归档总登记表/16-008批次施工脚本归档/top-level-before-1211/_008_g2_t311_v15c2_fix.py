# -*- coding: utf-8 -*-
# 008-2 T311 订正：V15.2.3.1 改名词短语（B1：如何决定→档案基座与记忆分辨率），重签
import hashlib
DIR = '05-卷册大纲/映射/title-design'
TSV = DIR + '/V15.tsv'
CAND = DIR + '/title_candidate/V15-ch2.tsv'
OLD_B1 = '基座厚薄如何决定记忆分辨率'
NEW = '档案基座与记忆分辨率'

# 1) 改 V15.tsv
raw = open(TSV,'rb').read().decode('utf-8'); had=raw.endswith('\n')
L=raw.split('\n')
if L and L[-1]=='': L=L[:-1]
hdr=L[0].split('\t'); i_sid=hdr.index('subsection_id'); i_t=hdr.index('title')
out=[]
for ln in L[1:]:
    f=ln.split('\t')
    if f[i_sid]=='V15.2.3.1': f[i_t]=NEW
    out.append('\t'.join(f))
res='\t'.join(hdr)+'\n'+'\n'.join(out)
if had: res+='\n'
open(TSV,'wb').write(res.encode('utf-8'))
sha=hashlib.sha256(open(TSV,'rb').read()).hexdigest()

# 2) 改候选件：2.3.1 选中位由 #1 转 #2
craw=open(CAND,encoding='utf-8').read().split('\n')
chead=craw[0]; cout=[chead]
for ln in craw[1:]:
    if not ln: continue
    f=ln.split('\t')
    if f[1]=='V15.2.3.1':
        if f[3]==NEW: f[10]='1'
        elif f[3]==OLD_B1: f[10]='0'
    cout.append('\t'.join(f))
open(CAND,'wb').write(('\n'.join(cout)+'\n').encode('utf-8'))

# 3) 重签 title.ok
open(DIR+'/approved/V15.title.ok','wb').write(
  ('kind=title\nvol=V15\ntitle_count=114\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-07\n'%sha).encode('utf-8'))

# 4) 修 approvals 末行（把刚追加的 ch2 行 sha/note 改为订正后，仅改不增行）
ap=DIR+'/approvals.tsv'
al=open(ap,'rb').read().decode('utf-8').rstrip('\n').split('\n')
# 找最后一条 V15 且含 R1b0082V15C2 的行
for i in range(len(al)-1,-1,-1):
    if al[i].startswith('title\tV15\t') and 'R1b0082V15C2' in al[i]:
        f=al[i].split('\t')
        f[3]=sha
        f[6]=('008-2 T311 第2章 18 题落账（五候选 batch R1b0082V15C2；含 B1 订正 2.3.1→%s；status=final；status_pre008 不变；supersedes d4879fe4）'%NEW)
        al[i]='\t'.join(f); break
open(ap,'wb').write(('\n'.join(al)+'\n').encode('utf-8'))

print('新 sha256 =', sha)
print('bom' if open(TSV,'rb').read()[:3]==b'\xef\xbb\xbf' else 'nobom')
# 复核 2.3.1
for ln in open(TSV,encoding='utf-8').read().split('\n'):
    if ln.startswith('V15.2.3.1\t'):
        print('2.3.1 =', ln.split('\t')[4])