# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V31 5.3（6 小节×5 候选→择优落账），重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V31C17'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V31.tsv'; OUT=DIR+'/title_candidate/V31-ch17-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='31' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('5.3.1','残余暴露面的局限',['当前目录的例外','文件系统暴露的残余','局限的技术清单','起点问题的提出']),
('5.3.2','提权与逃逸的风险',['逃逸路径的分析','提权的技术条件','讨论主线的内容','风险的史例']),
('5.3.3','与多用户惯例的张力',['共享惯例的冲突','隔离与协作的矛盾','张力的表现','惯例的调整']),
('5.3.4','按窗口登记的局限',['窗口口径的纪律','逐项登记的方法','不外推的约束','登记表的范围']),
('5.3.5','容器化前夜的议题',['前夜材料的意义','过渡期的讨论','与容器时代的接续','议题的历史价值']),
('5.3.6','边界议题的移交',['分驻的说明','议题移交的边界','移交的史料','移交的理由']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel={}
for key,s,alts in D:
    sid='V31.'+key; uid=uidmap[key]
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
OLD='b36ca07c235fa1656bcb99289109348e88545ba9341e5d7a221d7bba32703de5'
assert open(DIR+'/approved/V31.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V31.title.ok','wb').write(
 ('kind=title\nvol=V31\ntitle_count=204\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-12\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V31 5.3 共 6 题落账（学 V01 语感批 R3b0082V31C17；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V31','204',sha,'ykla','2026-12-12',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/',len(L2))
print('尾簇',Counter(t[-2:] for t in sel.values()))
