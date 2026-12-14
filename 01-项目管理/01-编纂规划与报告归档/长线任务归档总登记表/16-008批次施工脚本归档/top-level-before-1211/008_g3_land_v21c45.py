#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""008-3 T311：V21 第4章＋第5章从候选选中题替换 V21.tsv（幂等）。"""
import hashlib, io, sys
CAND = "05-卷册大纲/映射/title-design/title_candidate/V21-ch45.tsv"
TSV = "05-卷册大纲/映射/title-design/V21.tsv"
sel = {}
for l in io.open(CAND, "r", encoding="utf-8"):
    if l.startswith("target_uid") or not l.strip(): continue
    f = l.rstrip("\n").split("\t")
    if f[10] == "1": sel[f[1]] = f[3]
assert len(sel) == 18, len(sel)
with io.open(TSV, "r", encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
out = [lines[0]]; changed = 0
for ln in lines[1:]:
    if ln == "": continue
    p = ln.split("\t"); sid = p[0]
    if (sid.startswith("V21.4.") or sid.startswith("V21.5.")) and sid in sel:
        if p[4] != sel[sid]: p[4] = sel[sid]; changed += 1
    out.append("\t".join(p))
mism = [p[0] for p in (l.split("\t") for l in out[1:] if l.strip()) if (p[0].startswith("V21.4.") or p[0].startswith("V21.5.")) and p[4] != sel.get(p[0])]
if mism:
    print("ABORT mismatched:", mism); sys.exit(1)
new_raw = "\n".join(out) + "\n"
io.open(TSV, "w", encoding="utf-8", newline="").write(new_raw)
sha = hashlib.sha256(new_raw.encode("utf-8")).hexdigest()
print("NEW_SHA256=%s CHANGED=%d" % (sha, changed))
