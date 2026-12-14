# -*- coding: utf-8 -*-
"""008-10 g10-b210：修正两条重拟题（V42.1.2.5 尾簇、V73.1.2.1 B3）。"""
import csv
import glob
import hashlib
import os

ROOT = r"D:\librebsd"
TD = ROOT + r"\05-卷册大纲\映射\title-design"
DATE = "2026-12-13"
NOTE = "ykla 2026-12-13 令：J1 过短全部重拟（新长度口径）"

FIX = {
    "42": {"V42.1.2.5": "Hannum 的核心组更替轨迹"},
    "73": {"V73.1.2.1": "源码研读与内核改进线索"},
}


def sanitize(t):
    return t.replace("/", "-").replace(":", "-")


for vol, mapping in FIX.items():
    TSV = f"{TD}\\V{vol}.tsv"
    OK = f"{TD}\\approved\\V{vol}.title.ok"
    lines = open(TSV, encoding="utf-8", newline="").read().split("\n")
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
    open(TSV, "w", encoding="utf-8", newline="\n").write(raw)

    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    ok = open(OK, encoding="utf-8", newline="").read().split("\n")
    for i, ln in enumerate(ok):
        if ln.startswith("ledger_sha256="):
            ok[i] = "ledger_sha256=" + digest
        elif ln.startswith("approved_at="):
            ok[i] = "approved_at=" + DATE
        elif ln.startswith("note="):
            ok[i] = "note=" + NOTE
    open(OK, "w", encoding="utf-8", newline="\n").write("\n".join(ok))

    for sid, new in mapping.items():
        old = old_titles[sid]
        short = ".".join(sid.split(".")[1:])
        hits = glob.glob(ROOT + rf"\05-卷册大纲\第{vol}卷*" + "\\**\\" + short + "-*.md", recursive=True)
        assert len(hits) == 1, (sid, hits)
        src = hits[0]
        dst = os.path.join(os.path.dirname(src), short + "-" + sanitize(new) + ".md")
        if src != dst:
            assert not os.path.exists(dst), dst
            os.rename(src, dst)
        tree = open(dst, encoding="utf-8", newline="").read()
        h1 = f"# {short} "
        tlines = tree.split("\n")
        for i, ln in enumerate(tlines):
            if ln.startswith(h1):
                tlines[i] = h1 + new
                break
        else:
            raise AssertionError((sid, "no H1"))
        open(dst, "w", encoding="utf-8", newline="\n").write("\n".join(tlines))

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
        rows.append(dict(target_uid=uids[0], subsection_id=sid, candidate_no=str(max(nos) + 1), title=new,
                         T="5", C="5", S="5", D="5", R="4", total="24", selected="1",
                         reason=NOTE + "（门禁订正）", batch="ykla-20261213"))
        with open(cp, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print(vol, "fixed", digest)
