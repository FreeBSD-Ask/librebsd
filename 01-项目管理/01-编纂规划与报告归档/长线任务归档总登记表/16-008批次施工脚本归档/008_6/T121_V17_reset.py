# -*- coding: utf-8 -*-
"""008-6 · T121 V17 改题进度置空（整卷方案，title-design-reset.md §一）。
- 加 status_pre008 列（第 11 列）存原 status
- 第 4 章 12 行 status 置空；第 1—3 章 48 行保留 status=final
- UTF-8 无 BOM、LF；git 兜底，无旁路副本
"""
import csv

PATH = "05-卷册大纲/映射/title-design/V17.tsv"

with open(PATH, encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f, delimiter="\t"))

header, data = rows[0], rows[1:]
assert header == ["subsection_id","vol","chapter","section","title","thesis","order","source_count","sources","status"], header
assert len(data) == 60, len(data)

new_header = header + ["status_pre008"]
final = [new_header]
empty_n = keep_n = 0
for r in data:
    assert len(r) == 10, r
    chap = r[2]
    old_status = r[9]
    status_pre008 = old_status  # 保留原值可回退
    if chap == "4":             # 第 4 章本批作业范围 → status 置空
        r10 = ""
        empty_n += 1
    else:
        r10 = old_status
        keep_n += 1
    final.append(r[:9] + [r10, status_pre008])  # 11 列

with open(PATH, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerows(final)

print(f"表头列数={len(new_header)} 数据行={len(final)-1}")
print(f"第4章置空={empty_n} 保留={keep_n}")
