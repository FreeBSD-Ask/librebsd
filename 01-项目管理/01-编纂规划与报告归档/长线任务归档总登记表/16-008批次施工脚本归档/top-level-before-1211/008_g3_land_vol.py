#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""008-3 T311 通用落账：候选选中题落到 VOL.tsv title，重签 VOL.title.ok，追 approvals。
用法：python 008_g3_land_vol.py <候选tsv> <小节前缀 如 V56.1.> <卷号> <注>
"""
import hashlib, io, re, sys
CAND, PREFIX, VOL = sys.argv[1], sys.argv[2], sys.argv[3]
NOTE = sys.argv[4] if len(sys.argv) > 4 else "008-3 T311 落账"
TD = "05-卷册大纲/映射/title-design"
TSV = TD + "/V%s.tsv" % VOL
OK = TD + "/approved/V%s.title.ok" % VOL
AP = TD + "/approvals.tsv"

sel = {}
for l in io.open(CAND, "r", encoding="utf-8"):
    if l.startswith("target_uid") or not l.strip(): continue
    f = l.rstrip("\n").split("\t")
    if f[10] == "1": sel[f[1]] = f[3]

with io.open(TSV, "r", encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
out = [lines[0]]; changed = 0
for ln in lines[1:]:
    if ln == "": continue
    p = ln.split("\t"); sid = p[0]
    if sid.startswith(PREFIX) and sid in sel:
        if p[4] != sel[sid]:
            p[4] = sel[sid]; changed += 1
    out.append("\t".join(p))
mism = [p[0] for p in (l.split("\t") for l in out[1:] if l.strip()) if p[0].startswith(PREFIX) and p[4] != sel.get(p[0])]
if mism:
    print("ABORT mismatched:", mism); sys.exit(1)
raw = "\n".join(out) + "\n"
io.open(TSV, "w", encoding="utf-8", newline="").write(raw)
sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()
oktxt = io.open(OK, "r", encoding="utf-8").read()
m = re.search(r"^title_count=(\d+)", oktxt, re.M)
count = m.group(1) if m else str(len(sel))
t = re.sub(r"^ledger_sha256=.*$", "ledger_sha256=" + sha, oktxt, flags=re.M)
io.open(OK, "w", encoding="utf-8", newline="").write(t)
a = io.open(AP, "r", encoding="utf-8").read()
io.open(AP, "w", encoding="utf-8", newline="").write(a + "title\tV%s\t%s\t%s\tykla\t2026-12-07\t%s\n" % (VOL, count, sha, NOTE))
print("NEW_SHA256=%s CHANGED=%d COUNT=%s" % (sha, changed, count))