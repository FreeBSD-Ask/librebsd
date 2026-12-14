# -*- coding: utf-8 -*-
# 008-2 T312 收口：写 land.ok（新 sha＋门禁行）、retitle-progress→landed、approvals 落盘行
import hashlib, os
DIR='05-卷册大纲/映射/title-design'
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()

title_sha=sha(DIR+'/V15.tsv')
c1=sha('05-卷册大纲/映射/design/V15-C1.tsv'); c2=sha('05-卷册大纲/映射/design/V15-C2.tsv')
di=sha('05-卷册大纲/映射/design/V15.tsv'); fr=sha('05-卷册大纲/映射/design/fragments/V15.tsv')

land=f"""kind=landing
vol=V15
title_count=114
ledger_sha256={title_sha}
scope=全 114 题（23 filled＋91 空骨架）；2026-12-07 ykla 全部批准整卷重拟并落盘
design_card=—
design_card_sha256=—
ledger_main=design/V15-C1.tsv
ledger_main_sha256={c1}
ledger_supp=design/V15-C2.tsv
ledger_supp_sha256={c2}
design_index=design/V15.tsv
design_index_sha256={di}
fragments=design/fragments/V15.tsv
fragments_sha256={fr}
blocks_total=114
blocks_landed=23
blocks_surplus=0
blocks_moved=91
blocks_compiled=0
blocks_deleted=0
gate=第三十八件 D1／D2 PASS；第三十九件 47 项 FAIL 0（整卷 C8d 47.4%／C8e 57.9%／B1 0）；L1–L19 PASS 19/19；第九件 B3 PASS（谊→传统避缺字）；装配 --check 无漂移；三套浏览器回归 PASS（visual 25／full_matrix 628／fullsize 27）；常备 6 件 PASS
note=008-2 卷域线主会话签发；4.7.3 因内嵌字体缺「谊」字改「协作传统」
approved_by=ykla
approved_at=2026-12-07
"""
open(DIR+'/approved/V15.land.ok','wb').write(land.encode('utf-8'))
print('land.ok 写盘 title_sha',title_sha[:12])

# retitle-progress：追加 V15 landed（若未登记）
rp='05-卷册大纲/映射/title-design/retitle-progress.tsv'
raw=open(rp,'rb').read().decode('utf-8')
if not any(ln.split('\t')[0]=='V15' for ln in raw.split('\n')[1:] if ln):
    if not raw.endswith('\n'): raw+='\n'
    raw+='\t'.join(['V15','landed','R1b0082V15','2026-12-07','008-2 四章 114 题全量重拟并落盘（title.ok＋land.ok）']) + '\n'
    open(rp,'wb').write(raw.encode('utf-8')); print('retitle-progress +V15 landed')
else:
    print('retitle-progress 已有 V15 行')

# approvals：落盘订正行（supersedes f54d3f83）
ap=DIR+'/approvals.tsv'; d=open(ap,'rb').read()
if not d.endswith(b'\n'): d+=b'\n'
note='T312 落盘订正（B3 缺字「谊」，4.7.3 协作情谊→协作传统；重签 title.ok／land.ok；supersedes f54d3f83）'
d+=('\t'.join(['title','V15','114',title_sha,'ykla','2026-12-07',note])+'\n').encode('utf-8')
open(ap,'wb').write(d)
print('approvals +落盘行',title_sha[:12])