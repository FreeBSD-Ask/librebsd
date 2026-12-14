# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V63 3.10（6 小节×5 候选→择优落账），重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V63C35'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V63.tsv'; OUT=DIR+'/title_candidate/V63-ch35-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='63' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('3.10.1','个人言论与项目立场',['归属的划界','激烈言辞的读法','身份与场合','言论分层的必要']),
('3.10.2','项目声明的分层引用',['个人与文件之别','效力范围的判据','声明的制度位置','互不替代的原则']),
('3.10.3','口述材料的立场偏移',['回忆的处境相关','与同时代文本对勘','偏移方向的推测','口述史的方法']),
('3.10.4','立场归属的判定',['三重证据法','身份场合与文本','存疑的处理','三证不全的后果']),
('3.10.5','创始人的实证论辩',['全量数据的引用','提案价值的否定','互见样本的典型性','实证立场的分量']),
('3.10.6','领域人物的侧写',['技术身份的参与','权威与张力','人物互见的层次','无线领域的出场']),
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
OLD='859bb244d52574bc39833f6740d8c93de62b128c84313b240a894460aae36ffb'
assert open(DIR+'/approved/V63.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V63.title.ok','wb').write(
 ('kind=title\nvol=V63\ntitle_count=329\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-13\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V63 3.10 共 6 题落账（学 V01 语感批 R3b0082V63C35；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V63','329',sha,'ykla','2026-12-13',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/',len(L2))
print('尾簇',Counter(t[-2:] for t in sel.values()))
