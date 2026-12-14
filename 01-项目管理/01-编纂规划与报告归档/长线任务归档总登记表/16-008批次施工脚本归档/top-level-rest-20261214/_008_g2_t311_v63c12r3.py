# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V63 1.12（11 小节×5 候选→择优落账），第1章收官，重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V63C12'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V63.tsv'; OUT=DIR+'/title_candidate/V63-ch12-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='63' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.12.1','长期交汇的三条线索',['线索的并行','三线不并一','交汇研究的框架','线索的史料']),
('1.12.2','交汇的制度前提',['许可相容','构建可移植','维护有人的要点','制度先于技术']),
('1.12.3','反向流动的个案',['工具取用的去向','个案的史料','反向流动的证据','清单的可靠性']),
('1.12.4','关系史的叙述收束',['以关系为单位','单一主体的归属','跨系接点的留取','收束的方法']),
('1.12.5','双向同步的罕见记录',['求同与回移','同步开发的样本','两系协作的实况','协作的制度背景']),
('1.12.6','承袭从尝试到落地',['对标的两案','合入主线的过程','承袭的证据','尝试与落地的差']),
('1.12.7','Jail 补丁的接口争议',['接口层的质询','覆盖面的分歧','设计而非理念','补丁的争议点']),
('1.12.8','ZFS 调试的交叉验证',['代码相近的服务器','故障排查的对照','调试方法的意义','交叉验证的限度']),
('1.12.9','范围同步的 NetBSD 蓝本',['命名空间的参照','文件系统接口移植','蓝本的取用','移植的技术环节']),
('1.12.10','隔离语义的移植讨论',['完全隔离与迁移','原始讨论的重构','语义移植的难点','两案的分野']),
('1.12.11','两系安全议程的对话',['缓存侧信道的立论','procfs 加固差距','议程的共同性','对话的成果']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel={}
for key,s,alts in D:
    sid='V63.'+key; uid=uidmap[key]
    cands=[s]+alts
    assert len(set(cands))==5,key
    for no,(t,sc,rs) in enumerate(zip(cands,SC,RS),1):
        T,C,S,Dd,R=sc
        rows.append([uid,sid,str(no),t,str(T),str(C),str(S),str(Dd),str(R),str(sum(sc)),'1' if no==1 else '0',rs,BATCH])
    sel[sid]=s
h=['target_uid','subsection_id','candidate_no','title','T','C','S','D','R','total','selected','reason','batch']
open(OUT,'wb').write(('\t'.join(h)+'\n'+'\n'.join('\t'.join(r) for r in rows)+'\n').encode('utf-8'))
raw=open(TSV,'rb').read().decode('utf-8'); had=raw.endswith('\n')
L=raw.split('\n')
if L and L[-1]=='': L=L[:-1]
hh=L[0].split('\t'); i_sid=hh.index('subsection_id'); i_t=hh.index('title'); i_st=hh.index('status')
out=[]; done=set()
for ln in L[1:]:
    f=ln.split('\t')
    if f[i_sid] in sel:
        f[i_t]=sel[f[i_sid]]; f[i_st]='final'; done.add(f[i_sid])
    out.append('\t'.join(f))
assert done==set(sel),('未覆盖',set(sel)-done)
res='\t'.join(hh)+'\n'+'\n'.join(out)
if had: res+='\n'
open(TSV,'wb').write(res.encode('utf-8'))
sha=hashlib.sha256(open(TSV,'rb').read()).hexdigest()
OLD='db676904987948be7cacb46a128bb270ef3a5161953082277624f3e8c217167b'
assert open(DIR+'/approved/V63.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V63.title.ok','wb').write(
 ('kind=title\nvol=V63\ntitle_count=329\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-12\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V63 1.12 共 11 题落账（第1章收官；学 V01 语感批 R3b0082V63C12；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V63','329',sha,'ykla','2026-12-12',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/',len(L2))
print('尾簇',Counter(t[-2:] for t in sel.values()))
