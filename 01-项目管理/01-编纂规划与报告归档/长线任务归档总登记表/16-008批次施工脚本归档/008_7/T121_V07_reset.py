# -*- coding: utf-8 -*-
"""008-7 · T121 V07 改题进度置空（第 10 章本批作业面）。
- 加 status_pre008 列（第 11 列）存原 status
- 第 10 章 20 行 status 置空；其余卷保持
- UTF-8 无 BOM、LF；git 兜底，无旁路副本
对齐 008-6 既有做法（V17）。
"""
import csv

PATH = "05-卷册大纲/映射/title-design/V07.tsv"

with open(PATH, encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f, delimiter="\t"))

header, data = rows[0], rows[1:]
assert header == ["subsection_id","vol","chapter","section","title","thesis","order","source_count","sources","status"], header

new_header = header + ["status_pre008"]
final = [new_header]
empty_n = keep_n = 0
for r in data:
    assert len(r) == 10, r
    old_status = r[9]
    if r[2] == "10":
        r10 = ""
        empty_n += 1
    else:
        r10 = old_status
        keep_n += 1
    final.append(r[:9] + [r10, old_status])

with open(PATH, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerows(final)

print(f"表头列数={len(new_header)} 数据行={len(final)-1} 第10章置空={empty_n} 保留={keep_n}")
