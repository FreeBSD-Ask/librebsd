#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""008-3 T311 落账：V21 第1章 12 小节替换新题（ykla 2026-12-07 批准样本）。
只改 title 列（第 5 列，index 4），其余列逐字保留；UTF-8 无 BOM，LF。
"""
import hashlib
import io
import sys

TSV = "05-卷册大纲/映射/title-design/V21.tsv"
OK = "05-卷册大纲/映射/title-design/approved/V21.title.ok"
APPROVALS = "05-卷册大纲/映射/title-design/approvals.tsv"

NEW = {
    "V21.1.1.1": "逐月刊载节奏与篇目结构",
    "V21.1.1.2": "源码级教学的复现路径",
    "V21.1.1.3": "分步移植的工程叙事",
    "V21.1.1.4": "连载篇目与发行件逐篇对读",
    "V21.1.1.5": "公开写作与工程进度的相互印证",
    "V21.1.1.6": "逐月刊出与读者共同体的聚集",
    "V21.1.2.1": "移植知识教学化组织",
    "V21.1.2.2": "0.0 发布前的读者动员",
    "V21.1.2.3": "386BSD 的跨洋知名度",
    "V21.1.2.4": "纸媒与网络：磁盘镜像双渠道",
    "V21.1.2.5": "传播与发布互为条件",
    "V21.1.2.6": "开源移植确立的技术写作范式",
}

with io.open(TSV, "r", encoding="utf-8", newline="") as f:
    raw = f.read()

lines = raw.split("\n")
header = lines[0]
out = [header]
changed = 0
for ln in lines[1:]:
    if ln == "" :
        continue
    parts = ln.split("\t")
    sid = parts[0]
    if sid in NEW:
        old = parts[4]
        if old == NEW[sid]:
            print("WARN unchanged %s: %s" % (sid, old))
        parts[4] = NEW[sid]
        changed += 1
        print("SET %s: %s -> %s" % (sid, old, NEW[sid]))
    out.append("\t".join(parts))

if changed != 12:
    print("ABORT: expected 12 changes, got %d" % changed)
    sys.exit(1)

new_raw = "\n".join(out) + "\n"
with io.open(TSV, "w", encoding="utf-8", newline="") as f:
    f.write(new_raw)

sha = hashlib.sha256(new_raw.encode("utf-8")).hexdigest()
print("NEW_SHA256=%s" % sha)
print("CHANGED=%d" % changed)
