# -*- coding: utf-8 -*-
"""V17 4.2 · 在 ref 822 OCR 文本中寻找“可直引”长跨度（只读）。

判据（保守）：
- 不含 U+00AD（软连字符）；
- 不含 OCR 错字模式：0r、1ought、1ope、.niversity、eaching、nd the、199 1 等；
- 段内换行保留（引文按原文换行）；
- 单跨度长度 ≥ 180 字符。
"""
import duckdb
import re

c = duckdb.connect('04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb', read_only=True)

BAD_PATTERNS = [
    r'\b0r\b', r'1ought', r'1ope\b', r'\.niversity', r'each ing', r'eaching aid',
    r'\bnd\b', r'\bno\b the', r'199 1', r'1 5 ,000', r'1 9 91', r'18,000 FIM,',
    r'\btbe\b', r'\btbat\b', r'\bwitb\b', r'\bof\b\s\bthe\b\s\bthe\b',
    r'\s{2,}[a-z]', r'l ike', r'to\s\s', r'\bJ\b', r'\btho\b',
]
bad_re = re.compile('|'.join(BAD_PATTERNS))


def spans(text, min_len=180):
    parts = text.split('\u00ad')
    out = []
    for p in parts:
        p = p.strip('\n')
        if len(p) < min_len:
            continue
        # 再按句切成 2—4 句的窗口，保证“完整段落感”
        sents = re.split(r'(?<=[.!?"])\s+', p)
        for i in range(len(sents)):
            for j in range(i + 2, min(i + 5, len(sents) + 1)):
                w = ' '.join(sents[i:j])
                yield w
        yield p


blocks = ['136', '162', '168', '174', '208', '211', '215', '237', '243']
for bi in blocks:
    t = c.execute("select block_content from fulltext_blocks where reference_id='822' and block_index=?", [bi]).fetchone()[0]
    cands = []
    for w in spans(t):
        if bad_re.search(w):
            continue
        if len(w) >= 180:
            cands.append(w)
    cands.sort(key=len, reverse=True)
    print(f'===== 822#{bi}: 候选 {len(cands)} =====')
    for w in cands[:4]:
        print(f'  [{len(w)}] {w[:260]!r}')