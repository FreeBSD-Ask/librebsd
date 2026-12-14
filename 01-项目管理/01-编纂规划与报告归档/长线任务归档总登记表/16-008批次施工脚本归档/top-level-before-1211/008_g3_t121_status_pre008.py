#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""008-3 T121 补齐：为七卷标题台账追加 status_pre008 列（存原 status），重签 title.ok，追 approvals 更正行。"""
import hashlib, io, re

TD = "05-卷册大纲/映射/title-design"
AP = TD + "/approvals.tsv"
VOLS = [("V21", "V21"), ("V22", "V22"), ("V56", "V56"), ("V16", "V16"), ("V10", "V10"), ("V08", "V08"), ("V64", "V64")]

for fname, apvol in VOLS:
    tsv = TD + "/" + fname + ".tsv"
    ok = TD + "/approved/" + fname + ".title.ok"
    raw = io.open(tsv, "r", encoding="utf-8", newline="").read()
    lines = raw.split("\n")
    if lines[0].endswith("\tstatus_pre008"):
        print(fname, "already has column, skip"); continue
    out = []
    for i, ln in enumerate(lines):
        if ln == "":
            continue
        if i == 0:
            out.append(ln + "\tstatus_pre008")
        else:
            p = ln.split("\t")
            if len(p) == 11:  # 已有
                out.append(ln); continue
            out.append(ln + "\t" + p[9])  # 原 status 存入
    new_raw = "\n".join(out) + "\n"
    io.open(tsv, "w", encoding="utf-8", newline="").write(new_raw)
    sha = hashlib.sha256(new_raw.encode("utf-8")).hexdigest()
    oktxt = io.open(ok, "r", encoding="utf-8").read()
    prev = re.search(r"^ledger_sha256=(\w+)", oktxt, re.M).group(1)
    count = re.search(r"^title_count=(\d+)", oktxt, re.M).group(1)
    t2 = re.sub(r"^ledger_sha256=.*$", "ledger_sha256=" + sha, oktxt, flags=re.M)
    io.open(ok, "w", encoding="utf-8", newline="").write(t2)
    note = "008-3 T121 补齐 status_pre008 列（存原 final，对齐 FR-030 与 008-5 V04 口径）；entries 不变（supersedes %s）" % prev[:12]
    a = io.open(AP, "r", encoding="utf-8").read()
    if not a.endswith("\n"):
        a += "\n"
    io.open(AP, "w", encoding="utf-8", newline="").write(a + "title\t%s\t%s\t%s\tykla\t2026-12-08\t%s\n" % (apvol, count, sha, note))
    print(fname, "OK rows", len(out) - 1, "sha", sha[:12])
