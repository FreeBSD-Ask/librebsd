#!/usr/bin/env python3
"""导出 V75 指定章小节 ID 与现题（旧题，作五候选基线）。"""
import csv
import sys
from pathlib import Path

ROOT = Path(r"D:\librebsd")
TD = ROOT / "05-卷册大纲" / "映射" / "title-design"

ch = sys.argv[1]
rows = list(csv.DictReader(open(TD / "V75.tsv", encoding="utf-8"), delimiter="\t"))
sub = [r for r in rows if r["chapter"] == ch]
print("ch", ch, "subsecs", len(sub))
out = ROOT / "script" / "_008_g4_pilot" / f"V75_ch{ch}_subs.tsv"
with open(out, "w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["subsection_id", "old_title", "thesis"])
    for r in sub:
        w.writerow([r["subsection_id"], r["title"], r["thesis"]])
print("wrote", out)
for r in sub:
    print(r["subsection_id"], "::", r["title"])
