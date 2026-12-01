"""shard_fetch.py — 把宿主 fetch.jsonl 切成判读分片（供子代理并行）

用法：python shard_fetch.py <fetch.jsonl> <片数> <输出目录> <片名前缀>
输出：片名前缀_sNN.jsonl，每片约等量
"""
import pathlib
import json
import math
import os
import sys

def main(src, n, outdir, prefix):
    n = int(n)
    os.makedirs(outdir, exist_ok=True)
    rows = [l for l in pathlib.Path(src).open(encoding='utf-8').read().splitlines() if l.strip()]
    per = math.ceil(len(rows) / n)
    paths = []
    for i in range(n):
        chunk = rows[i * per:(i + 1) * per]
        if not chunk:
            continue
        p = os.path.join(outdir, '{}_s{}.jsonl')
        with pathlib.Path(p).open('w', encoding='utf-8') as fh:
            fh.write('\n'.join(chunk) + '\n')
        paths.append((p, len(chunk)))
    for p, c in paths:
        print('{}  {}')
    print('共 {} 块 → {} 片')
if __name__ == '__main__':
    main(*sys.argv[1:5])