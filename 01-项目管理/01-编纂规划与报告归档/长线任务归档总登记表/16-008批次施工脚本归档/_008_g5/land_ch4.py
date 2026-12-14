"""V01 第 4 章 T311 落账：选中题写入 title-design 台账，重签 title.ok 与 approvals。

前序 sha 从 approved/V01.title.ok 读取（不手抄），title_count=370 由台账行数核对。
"""

import csv
import hashlib
import io
import os
import sys

ROOT = r"D:\librebsd"
TD = os.path.join(ROOT, "05-卷册大纲", "映射", "title-design")
LEDGER = os.path.join(TD, "V01.tsv")
CAND = os.path.join(TD, "title_candidate", sys.argv[1] if len(sys.argv) > 1 else "V01-ch4.tsv")
OK = os.path.join(TD, "approved", "V01.title.ok")
APPR = os.path.join(TD, "approvals.tsv")
CHAPTER = sys.argv[2] if len(sys.argv) > 2 else "4"
BATCH = sys.argv[3] if len(sys.argv) > 3 else "R8b0085V01C4"
CN = {"4": "第4章", "5": "第5章", "6": "第6章", "7": "第7章", "8": "第8章", "9": "第9章", "10": "第10章"}[CHAPTER]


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


prev = read_kv(OK)
assert prev["kind"] == "title" and prev["vol"] == "V01", prev
prev_sha = prev["ledger_sha256"]

raw = io.open(LEDGER, encoding="utf-8").read()
lines = raw.split("\n")
if lines and lines[-1] == "":
    lines.pop()
hdr = lines[0].split("\t")
want = ["subsection_id", "vol", "chapter", "section", "title", "thesis", "order",
        "source_count", "sources", "status", "status_pre008"]
assert hdr == want, hdr
rows = [ln.split("\t") for ln in lines[1:]]
assert len(rows) == 370, len(rows)
assert sum(1 for c in rows if c[2] == CHAPTER) > 0

sel = {}
for r in csv.DictReader(io.open(CAND, encoding="utf-8"), delimiter="\t"):
    if r["selected"] == "1":
        assert r["subsection_id"] not in sel
        sel[r["subsection_id"]] = r["title"]
assert len(sel) > 0, len(sel)

out = ["\t".join(hdr)]
changed = 0
for c in rows:
    if c[2] == CHAPTER:
        sid = c[0]
        if sid not in sel:
            raise SystemExit("missing candidate for " + sid)
        c[4] = sel[sid]
        c[9] = "final"
        changed += 1
    out.append("\t".join(c))
assert changed == len(sel), changed
io.open(LEDGER, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
new_sha = sha(LEDGER)
print("prev", prev_sha[:12], "->", new_sha[:12], "changed", changed)

io.open(OK, "w", encoding="utf-8", newline="\n").write(
    "kind=title\nvol=V01\ntitle_count=370\nledger_sha256=%s\n"
    "approved_by=ykla\napproved_at=2026-12-07\n"
    "note=008-5 T311 %s %d 题落账（五候选 batch %s；title→选中题、"
    "status=final；status_pre008 存原 final；supersedes %s）\n"
    % (new_sha, CN, changed, BATCH, prev_sha[:12])
)
with io.open(APPR, "a", encoding="utf-8", newline="\n") as f:
    f.write("title\tV01\t370\t%s\tykla\t2026-12-07\t"
            "008-5 T311 %s %d 题落账（五候选 batch %s；status=final；"
            "status_pre008 存原 final；supersedes %s）\n"
            % (new_sha, CN, changed, BATCH, prev_sha[:12]))
print("title.ok + approvals updated")