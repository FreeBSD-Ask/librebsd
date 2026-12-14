# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V31 8.3（6 小节×5 候选→择优落账），重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V31C32'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V31.tsv'; OUT=DIR+'/title_candidate/V31-ch32-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='31' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('8.3.1','单一守护代多守护',['守护的设计立意','常驻进程的简化','立意的技术根源','单一入口的结构']),
('8.3.2','连接到达的按需启动',['服务判定与调用','按需模型的优点','调用的技术流程','规程的标准化']),
('8.3.3','配置字段的标准化',['字段逐项约定','服务描述的格式','配置的语言面','标准化的收益']),
('8.3.4','等待与不等待的两态',['套接字语义的区分','数据报与流服务','两态的工程含义','语义区分的判据']),
('8.3.5','内建服务的轻量化',['省去进程生成','轻量化的实现','内建与外部之别','性能的考量']),
('8.3.6','服务生态的枢纽角色',['枢纽地位的形成','生态依赖的结构','位置的史料','枢纽功能的评估']),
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
OLD='1760c26f71d2f9c9b8b58d876fd7c5a2031cfdde1cec75c63b6f166a0514d81a'
assert open(DIR+'/approved/V31.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V31.title.ok','wb').write(
 ('kind=title\nvol=V31\ntitle_count=204\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-12\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V31 8.3 共 6 题落账（学 V01 语感批 R3b0082V31C32；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V31','204',sha,'ykla','2026-12-12',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/',len(L2))
print('尾簇',Counter(t[-2:] for t in sel.values()))
