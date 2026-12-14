# -*- coding: utf-8 -*-
"""008-10 g10-b204：V14 十六条 J1 过短题批量重拟落账（新长度口径）。"""
import csv
import glob
import hashlib
import os

ROOT = r"D:\librebsd"
TSV = ROOT + r"\05-卷册大纲\映射\title-design\V14.tsv"
OK = ROOT + r"\05-卷册大纲\映射\title-design\approved\V14.title.ok"
CAND_DIR = ROOT + r"\05-卷册大纲\映射\title-design\title_candidate"
DATE = "2026-12-13"
NOTE = "ykla 2026-12-13 令：J1 过短全部重拟（新长度口径）"

M = {
    "V14.1.2.1": "2.9BSD 于 1983 年定版的时点",
    "V14.1.3.4": "2.9.1BSD 修订版的发行间隔",
    "V14.1.4.5": "两位维护者的分工与运作",
    "V14.1.5.1": "2.10BSD 于 1987 年定版的节点",
    "V14.1.6.1": "2.10.1BSD 末版的修订节点",
    "V14.1.6.2": "末版修订的维护性质",
    "V14.1.9.1": "2.11BSD 于 1992 年发行的定位",
    "V14.1.9.3": "末版功能的守成与取舍",
    "V14.3.7.1": "Net/1 在发行序列上的邻接点",
    "V14.3.9.2": "1989 节点年的断代意义",
    "V14.4.3.2": "OSI 回应所涉的标准面",
    "V14.4.3.3": "NFS 并入的致谢与出处",
    "V14.4.3.4": "POSIX 设施转化的程度",
    "V14.4.4.2": "Tahoe 遗产在后续版的承接",
    "V14.4.4.3": "Reno 过渡发行的机制",
    "V14.5.7.2": "Reno 溯源的占比证据",
}

with open(TSV, encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
old_titles = {}
hit = set()
for i, ln in enumerate(lines):
    if not ln:
        continue
    c = ln.split("\t")
    sid = c[0]
    if sid in M:
        old_titles[sid] = c[4]
        c[4] = M[sid]
        lines[i] = "\t".join(c)
        hit.add(sid)
assert hit == set(M), set(M) - hit
new_raw = "\n".join(lines)
with open(TSV, "w", encoding="utf-8", newline="\n") as f:
    f.write(new_raw)

digest = hashlib.sha256(new_raw.encode("utf-8")).hexdigest()
with open(OK, encoding="utf-8", newline="") as f:
    ok = f.read().split("\n")
for i, ln in enumerate(ok):
    if ln.startswith("ledger_sha256="):
        ok[i] = "ledger_sha256=" + digest
    elif ln.startswith("approved_at="):
        ok[i] = "approved_at=" + DATE
    elif ln.startswith("note="):
        ok[i] = "note=" + NOTE
with open(OK, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(ok))

renamed = 0
for sid, new in M.items():
    old = old_titles[sid]
    hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + "\\**\\" + "*-" + old + ".md", recursive=True)
    assert len(hits) == 1, (sid, old, hits)
    src = hits[0]
    dst = src[: -len(old) - 3] + new + ".md"
    assert not os.path.exists(dst), dst
    os.rename(src, dst)
    with open(dst, encoding="utf-8", newline="") as f:
        tree = f.read()
    assert "# " + old in tree, (sid, old)
    tree = tree.replace("# " + old, "# " + new, 1)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(tree)
    renamed += 1

cand_hit = 0
for sid, new in M.items():
    ch = sid.split(".")[1]
    cp = f"{CAND_DIR}\\V14-ch{ch}.tsv"
    if not os.path.exists(cp):
        continue
    rows = list(csv.DictReader(open(cp, encoding="utf-8", newline=""), delimiter="\t"))
    fieldnames = list(rows[0].keys())
    for r in rows:
        if r["subsection_id"] == sid and r["selected"] == "1":
            r["selected"] = "0"
    nos = [int(r["candidate_no"]) for r in rows if r["subsection_id"] == sid]
    uids = [r["target_uid"] for r in rows if r["subsection_id"] == sid]
    if not uids:
        continue
    rows.append(dict(target_uid=uids[0], subsection_id=sid, candidate_no=str(max(nos) + 1), title=new,
                     T="5", C="5", S="5", D="5", R="4", total="24", selected="1",
                     reason=NOTE, batch="ykla-20261213"))
    with open(cp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    cand_hit += 1
print("renamed", renamed, "candidates", cand_hit, "sha", digest)
