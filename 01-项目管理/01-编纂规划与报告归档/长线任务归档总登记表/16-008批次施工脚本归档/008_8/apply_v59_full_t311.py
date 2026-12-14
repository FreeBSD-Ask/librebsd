#!/usr/bin/env python3
"""V59 T311 整卷落账（008-8 线，临时脚本）。

只应用整卷重设计文件集合（ch1r..ch9r＋tailfix）的 selected 行，
按固定顺序覆盖；不应用早期收敛轮（conv／len）候选。只改 title 列。
"""
import csv
import hashlib
import io

ROOT = '05-卷册大纲/映射/title-design'
VOL = f'{ROOT}/V59.tsv'
ORDER = ['V59-ch1r', 'V59-ch2r', 'V59-ch3r', 'V59-ch4r', 'V59-ch5r',
         'V59-ch6r', 'V59-ch6b', 'V59-ch7r', 'V59-ch8r', 'V59-ch9r', 'V59-tailfix']


def main():
    sel = {}
    for f in ORDER:
        with open(f'{ROOT}/title_candidate/{f}.tsv', encoding='utf-8') as fh:
            for r in csv.DictReader(fh, delimiter='\t'):
                if r.get('selected') == '1':
                    sel[r['subsection_id']] = r['title']
    lines = io.open(VOL, encoding='utf-8').read().split('\n')
    assert lines[0].split('\t')[4] == 'title'
    changed = kept = 0
    out = [lines[0]]
    for line in lines[1:]:
        if not line.strip():
            out.append(line)
            continue
        f = line.split('\t')
        new = sel.get(f[0])
        if new is not None and new != f[4]:
            f[4] = new
            changed += 1
        elif new is not None:
            kept += 1
        out.append('\t'.join(f))
    data = '\n'.join(out)
    io.open(VOL, 'w', encoding='utf-8', newline='\n').write(data)
    print('selected', len(sel), 'changed', changed, 'kept', kept)
    print('sha256', hashlib.sha256(data.encode('utf-8')).hexdigest())


if __name__ == '__main__':
    main()
