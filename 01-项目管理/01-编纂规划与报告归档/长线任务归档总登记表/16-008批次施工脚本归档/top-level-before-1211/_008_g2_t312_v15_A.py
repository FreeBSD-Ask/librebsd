# -*- coding: utf-8 -*-
# 008-2 T312 Phase A：V15 标题落地——design/V15.tsv＋fragments＋树件 slug＋outline.txt 同步为新题
import os, glob, re

ROOT = '.'
V15DIR = '05-卷册大纲/第15卷-CSRG 的组织、档案、教育与学术扩散（1974–1995）'
TD = '05-卷册大纲/映射/title-design/V15.tsv'
DESIGN = '05-卷册大纲/映射/design/V15.tsv'
FRAG = '05-卷册大纲/映射/design/fragments/V15.tsv'
OUTLINE = '05-卷册大纲/目录/data/outline.txt'

# 1) 新题映射 key(1.1.1) -> title
newmap = {}
for i, ln in enumerate(open(TD, encoding='utf-8').read().split('\n')):
    if i == 0 or not ln: continue
    f = ln.split('\t')
    sid = f[0]            # V15.1.1.1
    if not sid.startswith('V15.'): continue
    key = sid[4:]         # 1.1.1
    newmap[key] = f[4]
assert len(newmap) == 114, len(newmap)
print('新题', len(newmap))

# 2) design/V15.tsv 标题同步
def sync_tsv_title(path, idcol, titlecol, keyfn, delim='\t'):
    raw = open(path, 'rb').read().decode('utf-8'); had = raw.endswith('\n')
    L = raw.split('\n')
    if L and L[-1] == '': L = L[:-1]
    h = L[0].split(delim)
    ic = h.index(idcol); itc = h.index(titlecol)
    n = 0
    for j in range(1, len(L)):
        f = L[j].split(delim)
        k = keyfn(f[ic])
        if k in newmap and f[itc] != newmap[k]:
            f[itc] = newmap[k]; n += 1
        L[j] = delim.join(f)
    res = '\n'.join(L) + ('\n' if had else '')
    open(path, 'wb').write(res.encode('utf-8'))
    return n
n_design = sync_tsv_title(DESIGN, 'subsection_id', 'title', lambda s: s[4:] if s.startswith('V15.') else s)
print('design/V15.tsv 改题', n_design)

# 3) fragments 标题同步（sub_no 形如 1.1.1）
def frag_key(s):
    return s.strip()
n_frag = sync_tsv_title(FRAG, 'sub_no', 'title', frag_key)
print('fragments/V15.tsv 改题', n_frag)

# 4) 树件 slug 重命名  M.N.P-old.md -> M.N.P-new.md
subre = re.compile(r'^(\d{1,3}\.\d{1,3}\.\d{1,4})-(.+)\.md$')
renamed = 0; misses = []
for dirpath, _, files in os.walk(V15DIR):
    for fn in files:
        m = subre.match(fn)
        if not m: continue
        key, old = m.group(1), m.group(2)
        if key not in newmap: continue
        newtitle = newmap[key]
        newfn = f'{key}-{newtitle}.md'
        if fn != newfn:
            src = os.path.join(dirpath, fn); dst = os.path.join(dirpath, newfn)
            if os.path.exists(dst):
                misses.append(('EXISTS', dst)); continue
            os.rename(src, dst); renamed += 1
print('树件重命名', renamed, 'miss', misses[:3] if misses else 'NONE')

# 5) outline.txt：仅在 V15 卷块内替换 小节行标题
lines = open(OUTLINE, 'rb').read().decode('utf-8').split('\n')
# 定位 V15 头 与 下一卷头
vstart = None; vend = None
for i, ln in enumerate(lines):
    if vstart is None and ln.startswith('# 第十五卷'):
        vstart = i
    elif vstart is not None and ln.startswith('# 第') and '卷' in ln and not ln.startswith('# 第十五卷'):
        vend = i; break
assert vstart is not None, 'V15 header not found'
if vend is None: vend = len(lines)
kre = re.compile(r'^(\s*-\s+)(\d{1,3}\.\d{1,3}\.\d{1,4})(\s+)(.+)$')
n_out = 0; out_keys = set()
for i in range(vstart, vend):
    m = kre.match(lines[i])
    if m:
        key = m.group(2)
        if key in newmap:
            out_keys.add(key)
            nt = newmap[key]
            if m.group(4) != nt:
                lines[i] = m.group(1) + key + m.group(3) + nt; n_out += 1
print('outline V15 块改题', n_out, '覆盖 key', len(out_keys), '/114')
missing_out = set(newmap) - out_keys
print('outline 未覆盖 key', sorted(missing_out)[:10] if missing_out else 'NONE')

open(OUTLINE, 'wb').write('\n'.join(lines).encode('utf-8'))

# 校验：三面标题一致（抽样）
print('--- 抽样 1.1.1 / 4.7.6 ---')
for key in ('1.1.1', '4.7.6'):
    print(key, 'new=', newmap[key])
print('bom/lf outline:', open(OUTLINE,'rb').read()[:3]==b'\xef\xbb\xbf', b'\r\n' in open(OUTLINE,'rb').read())