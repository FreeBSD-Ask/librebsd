# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V63 1.9（10 小节×5 候选→择优落账），重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V63C9'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V63.tsv'; OUT=DIR+'/title_candidate/V63-ch9-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='63' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.9.1','协议实现的多源参照',['规范与抓包样本','参照不等于共享','多份实现的分布','参照的证据']),
('1.9.2','接口边界的许可效力',['边界的明定','许可约束的内外','内核许可的界','边界的技术含义']),
('1.9.3','工具行为的兼容面',['输出格式的事实约定','命令行行为的兼容','约定维持的机制','统一实现的缺位']),
('1.9.4','共同实现的边界与共享',['规范与测试样本','代码各自持有','共享范围的判定','逐件判定的必要']),
('1.9.5','系统调用的 BSD 底色',['select 的履历标注','手册中的 BSD 首现','接口来源的写法','底色的可信度']),
('1.9.6','受限路径解析的源流',['Capsicum 的源头','openat2 的补丁脉络','逐环追溯的方法','O_BENEATH 的位置']),
('1.9.7','信号投递的文档并陈',['两系 kill(2) 的措辞','线程 ID 的争议','文档口径的并陈','实测记录的缺口']),
('1.9.8','强制访问的统一挂钩',['统一挂钩框架','强制访问的扩展','框架历史的论争','血统论的两说']),
('1.9.9','随机化实现的保守对标',['保守方案对标','碎片化的代价','性能权衡','RFC 讨论的语境']),
('1.9.10','随机化范围的实现细节',['随机化对象的清单','映射基址与栈','VDSO 页的范围','加固的实现手法']),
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
OLD='e58bddf2877a5247e1376243a1f0a144d3fef0ca63b7f78453cf85f227ca3c97'
assert open(DIR+'/approved/V63.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V63.title.ok','wb').write(
 ('kind=title\nvol=V63\ntitle_count=329\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-12\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V63 1.9 共 10 题落账（学 V01 语感批 R3b0082V63C9；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V63','329',sha,'ykla','2026-12-12',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/',len(L2))
print('尾簇',Counter(t[-2:] for t in sel.values()))
