# -*- coding: utf-8 -*-
# 008-2 T311：V15 第2章 18 选中题写入台账，重签 title.ok＋approvals（status 保持 final，status_pre008 保留）
import hashlib

TSV = '05-卷册大纲/映射/title-design/V15.tsv'
CAND = '05-卷册大纲/映射/title-design/title_candidate/V15-ch2.tsv'

# 1) 读选中映射
sel = {}
for i, ln in enumerate(open(CAND, encoding='utf-8').read().split('\n')):
    if i == 0 or not ln: continue
    f = ln.split('\t')
    if f[10] == '1':
        sel[f[1]] = f[3]
assert len(sel) == 18, len(sel)

# 2) 改 V15.tsv
raw = open(TSV, 'rb').read().decode('utf-8')
had_nl = raw.endswith('\n')
lines = raw.split('\n')
if lines and lines[-1] == '': lines = lines[:-1]
hdr = lines[0].split('\t')
i_sid = hdr.index('subsection_id'); i_ch = hdr.index('chapter')
i_title = hdr.index('title'); i_status = hdr.index('status')
out = []; done = set()
for ln in lines[1:]:
    f = ln.split('\t')
    if f[i_ch] == '2' and f[i_sid] in sel:
        f[i_title] = sel[f[i_sid]]
        f[i_status] = 'final'
        done.add(f[i_sid])
    out.append('\t'.join(f))
assert done == set(sel), ('未覆盖', set(sel)-done)

res = '\t'.join(hdr) + '\n' + '\n'.join(out)
if had_nl: res += '\n'
open(TSV, 'wb').write(res.encode('utf-8'))

# 3) 重签
tsv_b = open(TSV, 'rb').read()
sha = hashlib.sha256(tsv_b).hexdigest()
OLD = 'd4879fe465356b0132bab84870d6ddfca4ac635fab913ef94b68bc523a56a944'
DIR = '05-卷册大纲/映射/title-design'
ok = 'kind=title\nvol=V15\ntitle_count=114\nledger_sha256=%s\napproved_by=ykla\napproved_at=2026-12-07\n' % sha
open(DIR + '/approved/V15.title.ok', 'wb').write(ok.encode('utf-8'))

note = '008-2 T311 第2章 18 题落账（五候选 batch R1b0082V15C2；title→选中题、status=final；status_pre008 不变；supersedes %s）' % OLD[:8]
ap = DIR + '/approvals.tsv'
data = open(ap, 'rb').read()
if not data.endswith(b'\n'): data += b'\n'
row = '\t'.join(['title', 'V15', '114', sha, 'ykla', '2026-12-07', note])
data += (row + '\n').encode('utf-8')
open(ap, 'wb').write(data)
print('新 sha256 =', sha)
print('bytes', len(tsv_b), 'bom' if tsv_b[:3]==b'\xef\xbb\xbf' else 'nobom', 'crlf' if b'\r\n' in tsv_b else 'lf')
print('列数', len(hdr), '行数', len(out))