"""通用卷改题落账：python vol_land.py <vol> <cand.tsv> <chapter> <batch>。

首章自动补 status_pre008 列（存原 status、该章 status 置空＝T121），随后落账该章。
"""

import csv
import hashlib
import io
import os
import sys

ROOT = r"D:\librebsd"
TD = os.path.join(ROOT, "05-卷册大纲", "映射", "title-design")
VOL = sys.argv[1]
CAND = sys.argv[2]
CHAPTER = sys.argv[3]
BATCH = sys.argv[4]
CN = {"1": "第1章", "2": "第2章", "3": "第3章", "4": "第4章", "5": "第5章", "6": "第6章",
      "7": "第7章", "8": "第8章", "9": "第9章", "10": "第10章", "11": "第11章", "12": "第12章",
      "13": "第13章", "14": "第14章", "15": "第15章", "16": "第16章", "17": "第17章"}[CHAPTER]
LEDGER = os.path.join(TD, VOL + ".tsv")
OK = os.path.join(TD, "approved", VOL + ".title.ok")
APPR = os.path.join(TD, "approvals.tsv")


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


def load():
    lines = io.open(LEDGER, encoding="utf-8").read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    hdr = lines[0].split("\t")
    rows = [ln.split("\t") for ln in lines[1:]]
    return hdr, rows


def save(hdr, rows):
    io.open(LEDGER, "w", encoding="utf-8", newline="\n").write(
        "\t".join(hdr) + "\n" + "\n".join("\t".join(c) for c in rows) + "\n")


def sign(new_sha, note):
    prev = read_kv(OK)["ledger_sha256"]
    io.open(OK, "w", encoding="utf-8", newline="\n").write(
        "kind=title\nvol=%s\ntitle_count=%d\nledger_sha256=%s\n"
        "approved_by=ykla\napproved_at=2026-12-07\nnote=%s（supersedes %s）\n"
        % (VOL, COUNT, new_sha, note, prev[:12]))
    with io.open(APPR, "a", encoding="utf-8", newline="\n") as f:
        f.write("title\t%s\t%d\t%s\tykla\t2026-12-07\t%s（supersedes %s）\n"
                % (VOL, COUNT, new_sha, note, prev[:12]))


hdr, rows = load()
COUNT = len(rows)
assert rows, "empty ledger"

if len(hdr) == 10:
    rows2 = []
    for c in rows:
        assert len(c) == 10, c[0]
        st = c[9]
        c2 = c + [st]
        if c[2] == CHAPTER:
            c2[9] = ""
        rows2.append(c2)
    hdr = hdr[:10] + ["status_pre008"]
    save(hdr, rows2)
    sign(sha(LEDGER), "008-5 T121 %s 整卷加 status_pre008 存原 final；%s status 置空待 T317" % (VOL, CN))
    print("prep done", sha(LEDGER)[:12])
    hdr, rows = load()

assert len(hdr) == 11 and hdr[-1] == "status_pre008", hdr

sel = {}
for r in csv.DictReader(io.open(os.path.join(TD, "title_candidate", CAND), encoding="utf-8"), delimiter="\t"):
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
save(hdr, rows)
new_sha = sha(LEDGER)
sign(new_sha, "008-5 T311 %s %s %d 题落账（五候选 batch %s；status=final；status_pre008 存原 final）"
     % (VOL, CN, changed, BATCH))
print("landed", new_sha[:12], "changed", changed)
