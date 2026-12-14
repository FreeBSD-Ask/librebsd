"""V04 改题落账：首章先 T121 加 status_pre008＋置空，再 T311 落账并重签。

用法：python v04_land.py <candidate.tsv> <chapter> <batch>
首章自动补 status_pre008 列（存量 168 行；仅该章 status 置空），随后落账该章。
"""

import csv
import hashlib
import io
import os
import sys

ROOT = r"D:\librebsd"
TD = os.path.join(ROOT, "05-卷册大纲", "映射", "title-design")
LEDGER = os.path.join(TD, "V04.tsv")
OK = os.path.join(TD, "approved", "V04.title.ok")
APPR = os.path.join(TD, "approvals.tsv")
CAND = os.path.join(TD, "title_candidate", sys.argv[1])
CHAPTER = sys.argv[2]
BATCH = sys.argv[3]
CN = {"1": "第1章", "2": "第2章", "3": "第3章", "4": "第4章", "5": "第5章", "6": "第6章"}[CHAPTER]
COUNT = 168


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def read_kv(p):
    kv = {}
    for line in io.open(p, encoding="utf-8").read().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            kv[k] = v
    return kv


def sign(new_sha, note):
    prev = read_kv(OK)["ledger_sha256"]
    io.open(OK, "w", encoding="utf-8", newline="\n").write(
        "kind=title\nvol=V04\ntitle_count=%d\nledger_sha256=%s\n"
        "approved_by=ykla\napproved_at=2026-12-07\n"
        "note=%s（supersedes %s）\n" % (COUNT, new_sha, note, prev[:12])
    )
    with io.open(APPR, "a", encoding="utf-8", newline="\n") as f:
        f.write("title\tV04\t%d\t%s\tykla\t2026-12-07\t%s（supersedes %s）\n"
                % (COUNT, new_sha, note, prev[:12]))


raw = io.open(LEDGER, encoding="utf-8").read()
lines = raw.split("\n")
if lines and lines[-1] == "":
    lines.pop()
hdr = lines[0].split("\t")
base = ["subsection_id", "vol", "chapter", "section", "title", "thesis", "order",
        "source_count", "sources", "status"]
assert hdr[:10] == base, hdr
rows = [ln.split("\t") for ln in lines[1:]]
assert len(rows) == COUNT, len(rows)

if len(hdr) == 10:
    rows2 = []
    for c in rows:
        st = c[9]
        c2 = c + [st]
        if c[2] == CHAPTER:
            c2[9] = ""
        rows2.append(c2)
    rows = rows2
    hdr = base + ["status_pre008"]
    io.open(LEDGER, "w", encoding="utf-8", newline="\n").write(
        "\t".join(hdr) + "\n" + "\n".join("\t".join(c) for c in rows) + "\n")
    sign(sha(LEDGER), "008-5 T121 V04 整卷加 status_pre008 存原 final；%s status 置空待 T317" % CN)
    print("prep done", sha(LEDGER)[:12])

sel = {}
for r in csv.DictReader(io.open(CAND, encoding="utf-8"), delimiter="\t"):
    if r["selected"] == "1":
        assert r["subsection_id"] not in sel
        sel[r["subsection_id"]] = r["title"]
assert sel

changed = 0
for c in rows:
    if c[2] == CHAPTER:
        assert c[0] in sel, c[0]
        c[4] = sel[c[0]]
        c[9] = "final"
        changed += 1
assert changed == len(sel), (changed, len(sel))
io.open(LEDGER, "w", encoding="utf-8", newline="\n").write(
    "\t".join(hdr) + "\n" + "\n".join("\t".join(c) for c in rows) + "\n")
new_sha = sha(LEDGER)
sign(new_sha, "008-5 T311 %s %d 题落账（五候选 batch %s；status=final；status_pre008 存原 final）"
     % (CN, changed, BATCH))
print("landed", new_sha[:12], "changed", changed)