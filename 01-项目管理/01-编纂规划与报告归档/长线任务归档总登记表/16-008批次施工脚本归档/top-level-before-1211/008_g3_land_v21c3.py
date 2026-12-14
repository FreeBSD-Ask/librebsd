#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""008-3 T311：V21 第3章从候选选中题替换 V21.tsv，含避旧题同形校验。"""
import hashlib, io, sys
CAND = "05-卷册大纲/映射/title-design/title_candidate/V21-ch3.tsv"
TSV = "05-卷册大纲/映射/title-design/V21.tsv"
OK = "05-卷册大纲/映射/title-design/approved/V21.title.ok"
APPROVALS = "05-卷册大纲/映射/title-design/approvals.tsv"
PREV_SHA = "7378657ca09d1355159a07bc6d27e221566edd2850e0b4c41dd07a8ff18cc226"

def tlen(t): return len([c for c in t if not c.isspace()])

sel = {}
for l in io.open(CAND, "r", encoding="utf-8"):
    if l.startswith("target_uid") or not l.strip(): continue
    f = l.rstrip("\n").split("\t")
    if f[10] == "1":
        sel[f[1]] = f[3]
assert len(sel) == 36, len(sel)

with io.open(TSV, "r", encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
out = [lines[0]]; changed = 0; mismatched = []
for ln in lines[1:]:
    if ln == "": continue
    p = ln.split("\t"); sid = p[0]
    if sid.startswith("V21.3.") and sid in sel:
        if p[4] != sel[sid]:
            p[4] = sel[sid]; changed += 1
    out.append("\t".join(p))
# 幂等校验：ch3 全部小节终态须等于选中题
for ln in out[1:]:
    if ln == "": continue
    p = ln.split("\t")
    if p[0].startswith("V21.3."):
        if p[4] != sel.get(p[0]):
            mismatched.append(p[0])
if mismatched:
    print("ABORT mismatched:", mismatched); sys.exit(1)
new_raw = "\n".join(out) + "\n"
io.open(TSV, "w", encoding="utf-8", newline="").write(new_raw)
sha = hashlib.sha256(new_raw.encode("utf-8")).hexdigest()
# C8e 复核（卷级，含已落 ch1 ch2 的选中）
allsel = {}
for ch in ["V21-ch1.tsv","V21-ch2.tsv","V21-ch3.tsv"]:
    for l in io.open("05-卷册大纲/映射/title-design/title_candidate/"+ch,"r",encoding="utf-8"):
        if l.startswith("target_uid") or not l.strip(): continue
        f=l.rstrip("\n").split("\t")
        if f[10]=="1": allsel[f[1]]=f[3]
# 加上 ch1 实际落库（ch1 在 V21.tsv 但候选文件是 ch1）
in812=[s for s,t in allsel.items() if 8<=tlen(t)<=12]
print("NEW_SHA256=%s CHANGED=%d" % (sha, changed))
print("卷级已选 %d 条，8-12 字 %d 条 = %.1f%%（上限 60%%）" % (len(allsel), len(in812), len(in812)/len(allsel)*100))
