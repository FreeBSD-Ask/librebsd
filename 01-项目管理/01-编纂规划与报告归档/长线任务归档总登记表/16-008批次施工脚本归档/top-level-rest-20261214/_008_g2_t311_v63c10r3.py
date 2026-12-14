# -*- coding: utf-8 -*-
# 008-2 T317+T311 r3：V63 1.10（11 小节×5 候选→择优落账），重签 title.ok＋approvals
import hashlib, csv
from collections import Counter
BATCH='R3b0082V63C10'
DIR='05-卷册大纲/映射/title-design'; TSV=DIR+'/V63.tsv'; OUT=DIR+'/title_candidate/V63-ch10-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='63' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('1.10.1','两种实现的成本分道',['维护成本与许可义务','两条路径的分岔','派生与重写的选择','路径选择的史料']),
('1.10.2','代码同源的技术凭据',['版权头的读法','派生声明的证据','文件本身的证据','项目宣言的不足']),
('1.10.3','接口相似与代码同源',['规范趋同的识别','派生证据的必要','混同的后果','抄袭与承袭之别']),
('1.10.4','共享代码的登记做法',['contrib 目录的做法','来源注记的格式','外来与自研的分辨','登记的可追溯性']),
('1.10.5','进程描述符的功能比照',['兼容层的方案','进程描述符特性','差距的补齐','新调用的设计参照']),
('1.10.6','提权约束的源头',['securelevel 的起点','4.4BSD 的机制','追溯的证据','安全历史的争议']),
('1.10.7','最小授权的设计范式',['未列出即不可用','能力模型的语法','最小授权的来源','范式的适用面']),
('1.10.8','兼容基准的定调',['套接字选项的对齐','不可擅改的基准','定调的过程','BSD 语义的权威']),
('1.10.9','页回收的对照未命中',['脏页清洗的优先级','未命中的检索面','实现差异的证据','文档记录的空白']),
('1.10.10','隐藏标志的归属争辩',['VFS 抽象的反例','派生文件系统的共识','归属的主张','争辩的史料']),
('1.10.11','兼容规则的先例纳入',['ABI 破例的纳入','先例与规则','峰会语境','兼容治理的议程']),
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
OLD='721cc2dd35711142ea0a490f357579973965a756203b4fe76e65408b554753c1'
assert open(DIR+'/approved/V63.title.ok',encoding='utf-8').read().split('ledger_sha256=')[1].split('\n')[0]==OLD
open(DIR+'/approved/V63.title.ok','wb').write(
 ('kind=title\nvol=V63\ntitle_count=329\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-12\nsupersedes=%s\n'%(sha,OLD[:8])).encode('utf-8'))
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='008-2 T311 r3 V63 1.10 共 11 题落账（学 V01 语感批 R3b0082V63C10；supersedes %s）'%OLD[:8]
d+=('\t'.join(['title','V63','329',sha,'ykla','2026-12-12',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
L2=[len(t) for t in sel.values()]
print('新 sha',sha,'长度',sorted(L2),'8-12',sum(1 for x in L2 if 8<=x<=12),'/',len(L2))
print('尾簇',Counter(t[-2:] for t in sel.values()))
