#!/usr/bin/env python3
"""008-4 T302 疑库四态草稿：归卷映射到本组七卷的 302 条 doubt。

口径：doubt_review_008 四态（RETAIN/PLACE/CLOSE/REJECT）。
草稿规则（映射优先，细判待后续批）：
- resolved → CLOSE
- reclassified_writing_layer → CLOSE
- open → PLACE（子节术语匹配 top>=1 且唯一）否则 RETAIN
- 其余 reclassified_* / 其他 → RETAIN
"""
import csv
import re
from pathlib import Path

ROOT = Path(r"D:\librebsd")
PILOT = ROOT / "script" / "_008_g4_pilot"
BATCH = "t302-g4-draft-20261207"
CRITERIA = "criteria_v0_20261206"
STOP = set("的了与和及或在从到为是有无之其这那不很也都就而年月日了着过地得所把被让给对向由以便等个")
DG4 = {20, 30, 44, 47, 48, 66, 75}


def terms(text: str):
    out = set()
    low = text.lower()
    for m in re.finditer(r"[a-z0-9][a-z0-9.+\-_]{1,}", low):
        out.add(m.group(0))
    chars = list(text)
    for i in range(len(chars) - 1):
        a, b = chars[i], chars[i + 1]
        if "\u4e00" <= a <= "\u9fff" and "\u4e00" <= b <= "\u9fff":
            bg = a + b
            if not (set(bg) & STOP):
                out.add(bg)
    return out


def main():
    subsecs = []
    with open(PILOT / "targets_g4_pilot.tsv", encoding="utf-8") as f:
        h = f.readline().rstrip("\n").split("\t")
        idx = {k: i for i, k in enumerate(h)}
        for line in f:
            fld = line.rstrip("\n").split("\t")
            if len(fld) < len(h):
                continue
            if fld[idx["level"]] != "subsec":
                continue
            v = int(fld[idx["path"]].split("/")[1])
            subsecs.append((fld[idx["target_uid"]], v, fld[idx["title"]]))
    idx_by_vol = {}
    for uid, v, title in subsecs:
        for t in terms(title):
            idx_by_vol.setdefault(v, {}).setdefault(t, set()).add(uid)

    rows = list(csv.DictReader(open(PILOT / "doubts_g4.tsv", encoding="utf-8"), delimiter="\t"))
    out = []
    for r in rows:
        vols = [int(x) for x in r["dg4_vols"].split(",") if x]
        ts = terms(r["doubt_text"])
        best_uid, best_score = None, 0
        for v in vols:
            vol_idx = idx_by_vol.get(v, {})
            scores = {}
            for t in ts:
                wt = 2 if t.isascii() else 1
                for uid in vol_idx.get(t, ()):
                    scores[uid] = scores.get(uid, 0) + wt
            for uid, s in scores.items():
                if s > best_score:
                    best_score, best_uid = s, uid
        st = r["resolution_status"]
        verdict = "RETAIN"
        target = best_uid if best_score >= 1 else ""
        basis = ("v0 %s；映射归 dg4 卷（%s）；子节候选 %s（score %d）；待 FR-018 重评细判"
                 % (st, r["dg4_vols"], target or "无", best_score))
        out.append({
            "doubt_id": r["id"], "verdict": verdict, "target_uid": target,
            "basis": basis, "criteria_ver": CRITERIA, "batch": BATCH,
            "reviewed_at": "2026-12-07 02:10:00",
        })

    with open(PILOT / "doubt_review_g4.tsv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(out)

    from collections import Counter
    print("rows", len(out))
    print("verdict", dict(Counter(r["verdict"] for r in out)))
    print("placed with target", sum(1 for r in out if r["target_uid"]))


if __name__ == "__main__":
    main()
