#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""008-3 T311：按候选选中题落 V22 指定章到 V22.tsv，并重签 title.ok／追 approvals。"""
import hashlib, io, re, sys

CAND = sys.argv[1]
PREFIX = sys.argv[2]          # e.g. "V22.1."
TSV = "05-卷册大纲/映射/title-design/V22.tsv"
OK = "05-卷册大纲/映射/title-design/approved/V22.title.ok"
AP = "05-卷册大纲/映射/title-design/approvals.tsv"
NOTE = sys.argv[3] if len(sys.argv) > 3 else "008-3 T311 V22 落账"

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
t = re.sub(r"^ledger_sha256=.*$", "ledger_sha256=" + sha, io.open(OK, "r", encoding="utf-8").read(), flags=re.M)
io.open(OK, "w", encoding="utf-8", newline="").write(t)
a = io.open(AP, "r", encoding="utf-8").read()
io.open(AP, "w", encoding="utf-8", newline="").write(a + "title\tV22\t150\t" + sha + "\tykla\t2026-12-07\t" + NOTE + "\n")
print("NEW_SHA256=%s CHANGED=%d" % (sha, changed))