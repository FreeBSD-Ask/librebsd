# -*- coding: utf-8 -*-
# 008-2 T121+T311：V15 第1章置空准备＋写入选中题，重签 approvals（修正版：跳过表头）
import hashlib

TSV = '05-卷册大纲/映射/title-design/V15.tsv'
SEL = {
 'V15.1.1.1':'学术与工程并行的编制结构','V15.1.1.2':'挂名主任与实权',
 'V15.1.1.3':'预算年度循环与发行时点约束','V15.1.1.4':'系主任挂名与小组实权',
 'V15.1.1.5':'年度报告与致谢名单的并读方法','V15.1.1.6':'学术小组与研发部门之间',
 'V15.1.2.1':'合同目标与学术兴趣之间的权衡','V15.1.2.2':'许可依赖与自主',
 'V15.1.2.3':'自有版本与发行常态化','V15.1.2.4':'学术与实用并重的淘汰尺度',
 'V15.1.2.5':'路线演进的阶段与界面','V15.1.2.6':'当事说明与叙述',
 'V15.1.3.1':'直接成本的列支构成','V15.1.3.2':'间接成本的校内摊提规则与比例',
 'V15.1.3.3':'助研金与学业工程绑定','V15.1.3.4':'职员薪酬与队伍稳定',
 'V15.1.3.5':'结算方式的联邦合同通则来源','V15.1.3.6':'合同与工资册的史料精度',
}

raw = open(TSV, 'rb').read().decode('utf-8')
had_trailing_nl = raw.endswith('\n')
lines = raw.split('\n')
if lines and lines[-1] == '':
    lines = lines[:-1]
header = lines[0].split('\t')
data = lines[1:]

new_header = header + ['status_pre008']
out_rows = []
ch1_done = set()
for ln in data:
    f = ln.split('\t')
    f.append(f[header.index('status')])            # status_pre008 = 原 status
    sid = f[0]; chapter = f[2]
    if chapter == '1' and sid in SEL:
        f[header.index('title')] = SEL[sid]
        f[header.index('status')] = 'final'
        ch1_done.add(sid)
    out_rows.append('\t'.join(f))

res = '\t'.join(new_header) + '\n' + '\n'.join(out_rows)
if had_trailing_nl:
    res += '\n'
open(TSV, 'wb').write(res.encode('utf-8'))

print('第1章置题', len(ch1_done), '/', len(SEL))
missing = set(SEL) - ch1_done
if missing: print('WARNING 未置题:', missing)
data_b = open(TSV,'rb').read()
print('新 sha256 =', hashlib.sha256(data_b).hexdigest())
print('bytes', len(data_b), 'bom' if data_b[:3]==b'\xef\xbb\xbf' else 'nobom', 'crlf' if b'\r\n' in data_b else 'lf')
print('列数检查:', sorted(set(open(TSV,encoding='utf-8').read().split('\n')[0].split('\t').__len__() for _ in [0]) or 'ok'))
