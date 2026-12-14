# -*- coding: utf-8 -*-
# 008-2 尾簇回收批 T2：把“核对”×17/“层级”×15 压回阈值内（每尾保留 3）
import hashlib
DIR='05-卷册大纲/映射/title-design'
TSV=DIR+'/V18.tsv'
NEW={
'V18.4.7.6':'档案链对标签改革叙述的支撑',
'V18.4.13.5':'争议处置结果与公告记录的对照',
'V18.5.13.6':'转正叙述的凭证链条',
'V18.6.12.6':'导出叙述提交凭证的验链',
'V18.6.17.4':'提名与异议往来的完整性',
'V18.7.3.6':'定稿叙述的提交印证',
'V18.7.4.5':'归档实践工具细节的清点',
'V18.7.5.5':'版权与弃用之争的收束梳理',
'V18.7.6.5':'分诊案例工具细节的盘点',
'V18.7.13.5':'分流之辩收束的后续考察',
'V18.7.15.5':'门槛之争收口的后续跟踪',
'V18.7.17.5':'定稿叙述的档案出处',
'V18.7.18.5':'评审全链收束的文档留痕',
'V18.7.18.6':'评审叙述帖子长链的对齐',
'V18.3.9.6':'组合层叙述的出处分层',
'V18.4.14.6':'复原叙述的帖子序列与出处',
'V18.4.15.6':'制度叙述的公告底料分层',
'V18.5.15.6':'议程叙述的存档线索',
'V18.6.6.6':'征文叙述公告出处的规范分层',
'V18.6.7.6':'复原叙述的公告底料层次',
'V18.6.15.6':'章程叙述的当事人文本层次',
'V18.7.4.6':'落地叙述当事人原文的位阶',
'V18.7.6.6':'分诊叙述的一手材料分级',
'V18.7.9.6':'推进叙述的当事人文本来源',
'V18.7.11.6':'实证叙述的用户亲历证言',
'V18.7.16.6':'准则叙述的当事人原话实录',
}
raw=open(TSV,'rb').read().decode('utf-8'); had=raw.endswith('\n')
L=raw.split('\n')
if L and L[-1]=='': L=L[:-1]
h=L[0].split('\t'); i_sid=h.index('subsection_id'); i_t=h.index('title')
done=set()
out=[L[0]]
for ln in L[1:]:
    f=ln.split('\t')
    if f[i_sid] in NEW:
        assert f[i_t]!=NEW[f[i_sid]]
        f[i_t]=NEW[f[i_sid]]; done.add(f[i_sid])
    out.append('\t'.join(f))
assert done==set(NEW),('未覆盖',set(NEW)-done)
res='\n'.join(out)+('\n' if had else '')
assert '\ufffd' not in res
open(TSV,'wb').write(res.encode('utf-8'))
sha=hashlib.sha256(res.encode('utf-8')).hexdigest()
print('改写',len(NEW),'新 sha',sha)
