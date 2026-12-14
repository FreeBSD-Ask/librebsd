# -*- coding: utf-8 -*-
# 008-2 尾簇回收批 T3：把“口径”×13/“原文”×13 压回阈值内（每尾保留 3）
import hashlib
DIR='05-卷册大纲/映射/title-design'
TSV=DIR+'/V18.tsv'
NEW={
'V18.4.5.5':'设备规模量化效应的数据说明',
'V18.4.8.1':'评审者稀缺的数字呈现与限度',
'V18.4.10.4':'理事会选举量化观察的数据',
'V18.4.13.1':'自荐声明群像维度与全卷一致',
'V18.4.16.4':'席位重复占据的统计批评',
'V18.4.18.4':'基金会亏损背景的披露限度',
'V18.5.9.4':'选举结果同期披露的数字',
'V18.6.5.5':'实测叙述的数字引用',
'V18.6.17.2':'供应链攻击治理回响的限度',
'V18.7.14.2':'主列表负载的量化与统计',
'V18.4.17.4':'友好补丁示范协作的往来',
'V18.5.3.2':'反对冗余与失真的核心理由',
'V18.5.5.2':'公开真实链接底线的论证',
'V18.5.13.2':'报告者署名折叠的争议',
'V18.5.18.4':'激励方案当事设想的细节',
'V18.6.4.2':'选民资格条款论战的往来',
'V18.6.7.4':'折叠修复署名争议的论战',
'V18.6.11.4':'导出符号许可之辩的焦点',
'V18.7.7.2':'上游协作合同式批评',
'V18.7.14.3':'生成内容披露要求的提案',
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
