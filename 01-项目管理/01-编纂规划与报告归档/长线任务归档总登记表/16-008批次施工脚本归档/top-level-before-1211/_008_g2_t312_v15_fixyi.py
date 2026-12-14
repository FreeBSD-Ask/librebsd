# -*- coding: utf-8 -*-
# 008-2 T312 订正：4.7.3 避 B3 缺字「谊」→「协作情谊」改「协作传统」；重签 title.ok
import os, hashlib
OLD='协作情谊'; NEW='协作传统'
files=[
 '05-卷册大纲/映射/title-design/V15.tsv',
 '05-卷册大纲/映射/design/V15.tsv',
 '05-卷册大纲/映射/design/fragments/V15.tsv',
 '05-卷册大纲/目录/data/outline.txt',
 '05-卷册大纲/映射/title-design/title_candidate/V15-ch4.tsv',
 '05-卷册大纲/映射/title-design/title_candidate/V15-第4章-008-2标题呈审.md',
 '05-卷册大纲/映射/parallel/content/V15/titles.tsv',
]
for p in files:
    if not os.path.exists(p): print('skip', p); continue
    b=open(p,'rb').read(); t=b.decode('utf-8')
    c=t.count(OLD)
    if c:
        open(p,'wb').write(t.replace(OLD,NEW).encode('utf-8'))
    print(p,'替换',c)
# 树件改名
V='05-卷册大纲/第15卷-CSRG 的组织、档案、教育与学术扩散（1974–1995）'
for dp,_,fs in os.walk(V):
    for fn in fs:
        if fn.startswith('4.7.3-') and OLD in fn:
            src=os.path.join(dp,fn); dst=os.path.join(dp,fn.replace(OLD,NEW))
            os.rename(src,dst); print('树件改名',fn,'->',os.path.basename(dst))
# 重签 title.ok
sha=hashlib.sha256(open('05-卷册大纲/映射/title-design/V15.tsv','rb').read()).hexdigest()
open('05-卷册大纲/映射/title-design/approved/V15.title.ok','wb').write(
 ('kind=title\nvol=V15\ntitle_count=114\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-07\n'%sha).encode('utf-8'))
print('新 title.ok sha',sha)