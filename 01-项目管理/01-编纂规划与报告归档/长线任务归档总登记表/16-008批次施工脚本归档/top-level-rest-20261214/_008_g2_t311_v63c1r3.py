# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V63 1.1（9 小节×5 候选→择优落账），V63 开卷，重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V63C1'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V63.tsv'; OUT=DIR+'/title_candidate/V63-ch1-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='63' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.1.1','OpenSSH 的移植与维护',['志愿者的移植工作','安全审计的产物','长期维护的形态','跨系分叉的背景']),
('1.1.2','抓包工具的跨系流通',['tcpdump 的起源','诊断手段的共用','解析能力的演化','工具的史料']),
('1.1.3','守护进程的依赖剥离',['依赖剥离的工序','可移植性的代价','进入前置工序','改造的技术清单']),
('1.1.4','移植前的许可障碍',['平台与商用限制','许可障碍的解开','两种许可的张力','许可史的考证']),
('1.1.5','寄存器偏移的勘正',['偏移值的文献依据','提交凭据的判读','勘正的可信度','未取回的对照']),
('1.1.6','SCSI 工具链的跨系传承',['工具链的多平台声明','CAM 与 SCSI 两系','对比的呈现','移植的史料']),
('1.1.7','权利模型的搬移尝试',['结构体的整体搬入','未合入的记录','能力模型的一手材料','尝试的工程价值']),
('1.1.8','操作集合的收缩',['jail 的语义引入','沙箱的操作集合','语义的逐项对应','沙箱的边界']),
('1.1.9','BSD 源流的亲历记载',['特权提升的履历','用户态项目的源流','亲历者的记载','起点年代的考订']),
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
OLD='eff79d4f507011f001557a8435ddcfe6d901a49b932b98ca0ca30a9af0615db2'
assert open(DIR+'/approved/V63.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V63.title.ok','wb').write(
 ('kind=title\nvol=V63\ntitle_count=329\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-12\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V63 1.1 共 9 题落账（学 V01 语感批 R3b0082V63C1；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V63','329',sha,'ykla','2026-12-12',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/',len(L2))
print('尾簇',Counter(t[-2:] for t in sel.values()))
