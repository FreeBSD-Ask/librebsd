#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""008-3 T311 落账：V21 第2章 48 小节从候选 TSV 选中题替换 V21.tsv title 列。
只改 title（index 4）；status_pre008 保持原值；UTF-8 无 BOM，LF。
"""
import hashlib, io, sys

CAND = "05-卷册大纲/映射/title-design/title_candidate/V21-ch2.tsv"
TSV = "05-卷册大纲/映射/title-design/V21.tsv"
OK = "05-卷册大纲/映射/title-design/approved/V21.title.ok"
APPROVALS = "05-卷册大纲/映射/title-design/approvals.tsv"

# 读候选选中题
sel = {}
for l in io.open(CAND, "r", encoding="utf-8"):
    if l.startswith("target_uid") or not l.strip():
        continue
    f = l.rstrip("\n").split("\t")
    if f[10] == "1":
        sel[f[1]] = f[3]
assert len(sel) == 48, len(sel)

with io.open(TSV, "r", encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")

out = [lines[0]]
changed = 0
for ln in lines[1:]:
    if ln == "":
        continue
    p = ln.split("\t")
    sid = p[0]
    # 仅第2章
    if sid.startswith("V21.2.") and sid in sel:
        if p[4] == sel[sid]:
            print("WARN unchanged %s" % sid)
        p[4] = sel[sid]
        changed += 1
    out.append("\t".join(p))

if changed != 48:
    print("ABORT: expected 48, got %d" % changed)
    sys.exit(1)

new_raw = "\n".join(out) + "\n"
io.open(TSV, "w", encoding="utf-8", newline="").write(new_raw)
sha = hashlib.sha256(new_raw.encode("utf-8")).hexdigest()
print("NEW_SHA256=%s CHANGED=%d" % (sha, changed))
