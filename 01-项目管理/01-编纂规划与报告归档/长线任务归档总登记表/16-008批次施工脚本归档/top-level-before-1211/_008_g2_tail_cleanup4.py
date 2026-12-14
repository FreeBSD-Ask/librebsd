# -*- coding: utf-8 -*-
# 008-2 尾簇回收批 T5：“说明”×13/“规范”×13 压回阈值内（每尾保留 3）
import hashlib
DIR='05-卷册大纲/映射/title-design'
TSV=DIR+'/V18.tsv'
NEW={
'V18.4.5.5':'设备规模量化效应的数据交代',
'V18.5.8.6':'构想叙述取舍的史料纪律',
'V18.5.11.4':'直白批评罕见性的历史语料',
'V18.5.14.5':'拣选方案技术细节的原始帖',
'V18.5.17.5':'投递之争时段收口的交代',
'V18.6.1.4':'议程公开征集的首发帖',
'V18.6.3.1':'聚会与会议议题征集的流程',
'V18.6.11.3':'计票工具的引入始末',
'V18.7.14.5':'负载统计口径限定的交代',
'V18.8.3.5':'耗时数字转引的基准测量',
'V18.5.5.6':'声明文本的存档出处',
'V18.5.10.5':'规则文本存档出处的全卷一致',
'V18.5.16.6':'成文叙述的存档出处',
'V18.6.6.6':'征文叙述的公告出处与层次',
'V18.6.9.6':'纪要叙述在档位置的确认',
'V18.6.10.6':'预案文本在档核实的出处',
'V18.7.1.6':'转抄文本在档位置的定位',
'V18.7.12.6':'动议叙述的存档凭据',
'V18.7.18.4':'可信资格判据整理的表述',
'V18.8.1.6':'保守口径官方原文的引证',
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
