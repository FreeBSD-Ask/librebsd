# -*- coding: utf-8 -*-
"""008-10 g10-b205：V24／V39 共 16 条 J1 过短题批量重拟落账（新长度口径）。"""
import csv
import glob
import hashlib
import os

ROOT = r"D:\librebsd"
TD = ROOT + r"\05-卷册大纲\映射\title-design"
DATE = "2026-12-13"
NOTE = "ykla 2026-12-13 令：J1 过短全部重拟（新长度口径）"

import sys
sys.path.insert(0, r"D:\librebsd\script")
from _v52_map import M52
M = {"52": M52}



def sanitize(t):
    return t.replace("/", "-").replace(":", "-")


for vol, mapping in M.items():
    TSV = f"{TD}\\V{vol}.tsv"
    OK = f"{TD}\\approved\\V{vol}.title.ok"
    with open(TSV, encoding="utf-8", newline="") as f:
        lines = f.read().split("\n")
    old_titles = {}
    hit = set()
    for i, ln in enumerate(lines):
        if not ln:
            continue
        c = ln.split("\t")
        if c[0] in mapping:
            old_titles[c[0]] = c[4]
            c[4] = mapping[c[0]]
            lines[i] = "\t".join(c)
            hit.add(c[0])
    assert hit == set(mapping), (vol, set(mapping) - hit)
    raw = "\n".join(lines)
    with open(TSV, "w", encoding="utf-8", newline="\n") as f:
        f.write(raw)

    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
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

    for sid, new in mapping.items():
        old = old_titles[sid]
        fn = sanitize(new)
        short = ".".join(sid.split(".")[1:])
        hits = glob.glob(ROOT + rf"\05-卷册大纲\第{vol}卷*" + "\\**\\" + short + "-*.md", recursive=True)
        assert len(hits) == 1, (sid, hits)
        src = hits[0]
        dst = os.path.join(os.path.dirname(src), short + "-" + fn + ".md")
        if src != dst:
            assert not os.path.exists(dst), dst
            os.rename(src, dst)
        p = dst
        with open(p, encoding="utf-8", newline="") as f:
            tree = f.read()
        h1 = f"# {short} "
        lines = tree.split("\n")
        for i, ln in enumerate(lines):
            if ln.startswith(h1):
                lines[i] = h1 + new
                break
        else:
            raise AssertionError((sid, "no H1"))
        tree = "\n".join(lines)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(tree)

    for sid, new in mapping.items():
        ch = sid.split(".")[1]
        cp = f"{TD}\\title_candidate\\V{vol}-ch{ch}.tsv"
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
    print(vol, "done", len(mapping), digest)
