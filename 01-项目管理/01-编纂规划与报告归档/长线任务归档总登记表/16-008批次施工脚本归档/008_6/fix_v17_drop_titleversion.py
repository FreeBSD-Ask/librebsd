# -*- coding: utf-8 -*-
"""008-6 · 修正 V17.tsv：移除 title_version 列（第三十九件仅认 status_pre008 扩展），保留 status_pre008。"""
import csv, hashlib
TSV = "05-卷册大纲/映射/title-design/V17.tsv"
with open(TSV, encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f, delimiter="\t"))
hdr, data = rows[0], rows[1:]
assert hdr == ["subsection_id","vol","chapter","section","title","thesis","order","source_count","sources","status","status_pre008","title_version"], hdr
new_hdr = hdr[:-1]
out = [new_hdr] + [r[:-1] for r in data]
with open(TSV, "w", encoding="utf-8", newline="") as f:
    csv.writer(f, delimiter="\t", lineterminator="\n").writerows(out)
print("新表头:", new_hdr)
print("新 sha256:", hashlib.sha256(open(TSV,"rb").read()).hexdigest())
