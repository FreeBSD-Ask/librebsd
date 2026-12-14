"""打印 V68 某章替换前的尾簇余量（3 - 剔除本章旧题后的计数）。
用法：python tail_room.py <vol> <chapter>
"""
import collections
import csv
import io
import os
import sys

ROOT = r"D:\librebsd"
TD = os.path.join(ROOT, "05-卷册大纲", "映射", "title-design")
VOL = sys.argv[1]
CH = int(sys.argv[2])

rows = []
with io.open(os.path.join(TD, VOL + ".tsv"), encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        rows.append(r)

base = collections.Counter()
chap = collections.Counter()
for r in rows:
    t = r["title"].replace(" ", "")
    if len(t) < 2:
        continue
    tail = t[-2:]
    if int(r["chapter"]) == CH:
        chap[tail] += 1
    else:
        base[tail] += 1

room = {k: 3 - v for k, v in base.items()}
print("== base(非本章)已有尾簇，余量 ==")
for k, v in sorted(base.items(), key=lambda x: -x[1]):
    if v >= 2:
        print(f"{k}\tbase={v}\troom={3-v}")

print("\n== 本章旧题尾簇（替换后释放） ==")
for k, v in sorted(chap.items(), key=lambda x: -x[1]):
    print(f"{k}\tchap={v}")

print(f"\n合计余量池: {sum(max(0, r) for r in room.values())}（不含 base=0 的新尾）")