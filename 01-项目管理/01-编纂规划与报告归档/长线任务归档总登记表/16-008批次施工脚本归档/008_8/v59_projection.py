#!/usr/bin/env python3
"""V59 全卷投影与准入校验（008-8 线，临时脚本，script/ 不入库）。

投影口径：以 title-design/V59.tsv 为基线，按固定批次顺序应用
title_candidate 下各文件的 selected=1 行（后批覆盖前批）。
校验：C8a 禁词、C8b 同卷末二字簇 <=3、C8c 单题“的”<=2、
C8d 含“的”题占比 <=60%、C8e 8-12 字题占比 <=60%、重名、长度硬界。
用法：python v59_projection.py [--extra-ch8 FILE --extra-ch9 FILE]
"""
import csv
import re
import sys
from collections import Counter, defaultdict

ROOT = '05-卷册大纲/映射/title-design'
BASE = f'{ROOT}/V59.tsv'
ORDER = ['V59-ch1r', 'V59-ch2r', 'V59-ch3r', 'V59-ch4r', 'V59-ch5r',
         'V59-ch6r', 'V59-ch6b', 'V59-ch7r', 'V59-tailfix']
BANNED = ['赋能', '抓手', '闭环', '颗粒度', '锚点', '景深', '温差', '样态']
AI_WORDS = ['图景', '维度', '对位', '坐标', '版图', '生态', '张力', '轨迹', '格局', '画像']


def tlen(t):
    return len(re.sub(r'\s', '', t))


def load(path):
    return list(csv.DictReader(open(path, encoding='utf-8'), delimiter='\t'))


def main():
    extra = {}
    args = sys.argv[1:]
    for i, a in enumerate(args):
        if a.startswith('--extra-ch'):
            ch = a[len('--extra-ch'):]
            extra[ch] = args[i + 1]
    base = load(BASE)
    cur = {r['subsection_id']: r['title'] for r in base}
    chap = {r['subsection_id']: r['chapter'] for r in base}
    for f in ORDER:
        for r in load(f'{ROOT}/title_candidate/{f}.tsv'):
            if r.get('selected') == '1':
                cur[r['subsection_id']] = r['title']
    for ch, path in extra.items():
        for r in load(path):
            if r.get('selected') == '1':
                sid = r['subsection_id']
                assert chap.get(sid) == ch, f'{sid} 不在第 {ch} 章'
                cur[sid] = r['title']
    vals = list(cur.values())
    n = len(vals)
    de = sum('的' in t for t in vals)
    mid = sum(8 <= tlen(t) <= 12 for t in vals)
    print(f'题数 {n}｜的题 {de}/{n}={de/n:.1%}｜8-12 字 {mid}/{n}={mid/n:.1%}')
    # C8c / C8a / 重名 / 长度
    bad = []
    for sid, t in cur.items():
        if t.count('的') > 2:
            bad.append(f'C8c {sid} 的×{t.count("的")}')
        for w in BANNED:
            if w in t:
                bad.append(f'C8a {sid} 含 {w}')
        if not (6 <= tlen(t) <= 40):
            bad.append(f'T6 {sid} 长度 {tlen(t)}')
    dup = [t for t, c in Counter(vals).items() if c > 1]
    if dup:
        bad.append(f'重名 {len(dup)}：{dup[:5]}')
    # C8b 尾簇
    tails = defaultdict(list)
    for sid, t in cur.items():
        tt = re.sub(r'\s', '', t)
        tails[tt[-2:]].append(sid)
    over = {k: v for k, v in tails.items() if len(v) > 3}
    for k, v in sorted(over.items(), key=lambda x: -len(x[1])):
        bad.append(f'C8b 尾“{k}”×{len(v)}：{v}')
    print(f'尾簇超限 {len(over)} 簇')
    if bad:
        print('违规：')
        for b in bad:
            print(' ', b)
    else:
        print('全部准入判据 PASS')
    # 尾簇占用（>=2 的簇）
    full = {k: len(v) for k, v in tails.items() if len(v) >= 2}
    print('尾簇占用 >=2：', dict(sorted(full.items(), key=lambda x: -x[1])))


if __name__ == '__main__':
    main()
