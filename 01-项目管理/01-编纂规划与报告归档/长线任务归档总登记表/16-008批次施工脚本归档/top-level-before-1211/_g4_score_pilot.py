#!/usr/bin/env python3
"""008-4 T301 试点：主会话第一遍评分（T/L 人工定，E/P/F/A 按 v2.1 机判代理）。

输入 claims_g4_pilot.json；输出 review_pass1.tsv。
"""
import json
import csv
from pathlib import Path

ROOT = Path(r"D:\librebsd")
PILOT = ROOT / "script" / "_008_g4_pilot"

# claim_id -> (target_uid, T, L)；T/L 为主会话语义判定，其余维度按锚点机判代理
DECISIONS = {
    "CL-21-01124": ("SS-0004095", 4, 4),
    "CL-21-02404": ("SS-0004144", 5, 5),
    "CL-RM-057514": ("SS-0004095", 3, 3),
    "CL-RM-059204": ("SS-0004124", 3, 3),
    "CL-RM-291544": ("SS-0004144", 3, 3),
    "CL-RM-425134": ("SS-0004104", 3, 3),
    "CL-RM-494914": ("SS-0005480", 5, 4),
    "CL-RM-047874": ("SS-0010722", 5, 5),
    "CL-RM-026634": ("SS-0016062", 4, 3),
    "CL-RM-062514": ("SS-0019189", 4, 3),
    "CL-13-032": ("SS-0009589", 4, 3),
    "CL-15-1626": ("SS-0009639", 4, 3),
    "CL-15-2477": ("SS-0009800", 4, 3),
    "CL-15-2612": ("SS-0010478", 5, 3),
    "CL-RM-001503": ("SS-0009846", 4, 4),
    "CL-RM-015601": ("SS-0009674", 5, 5),
    "CL-RM-054468": ("SS-0009617", 5, 5),
    "CL-RM-091348": ("SS-0009608", 3, 3),
    "CL-RM-091477": ("SS-0009625", 3, 3),
    "CL-RM-092360": ("SS-0009606", 4, 3),
    "CL-RM-094925": ("SS-0009611", 3, 3),
    "CL-RM-106647": ("SS-0009684", 3, 3),
    "CL-RM-107808": ("SS-0009613", 5, 3),
    "CL-RM-108518": ("SS-0009721", 5, 5),
    "CL-RM-372252": ("SS-0009851", 4, 3),
    "CL-RM-382604": ("SS-0009606", 5, 5),
    "CL-RM-388748": ("SS-0009803", 3, 3),
    "CL-RM-426184": ("SS-0009735", 4, 3),
    "CL-RM-475091": ("SS-0009605", 4, 4),
    "CL-RM-475220": ("SS-0009611", 3, 3),
    "CL-15-2798": ("SS-0010749", 5, 5),
    "CL-15-670": ("SS-0010742", 5, 4),
    "CL-RM-045635": ("SS-0010608", 4, 3),
    "CL-RM-093167": ("SS-0010618", 3, 3),
    "CL-RM-129964": ("SS-0010605", 4, 3),
    "CL-RM-239284": ("SS-0010735", 5, 4),
    "CL-RM-433892": ("SS-0010821", 3, 3),
    "CL-RM-494153": ("SS-0010652", 5, 4),
    "CL-RM-497532": ("SS-0010767", 3, 3),
    "CL-RM-497986": ("SS-0010603", 5, 4),
}

ANALYSIS_TYPES = {"INTERPRETATION", "COMPARISON", "CONTROVERSY", "CAUSAL_CLAIM",
                  "ORIGIN_CLAIM", "MOTIVATION", "FIRST_APPEARANCE"}


def main():
    rows = json.load(open(PILOT / "claims_g4_pilot.json", encoding="utf-8"))
    by = {}
    order = []
    for r in rows:
        cid = r["claim_id"]
        if cid not in by:
            by[cid] = []
            order.append(cid)
        by[cid].append(r)

    titles = {}
    with open(PILOT / "targets_g4_pilot.tsv", encoding="utf-8") as f:
        h = f.readline().rstrip("\n").split("\t")
        for line in f:
            fld = line.rstrip("\n").split("\t")
            if len(fld) < len(h):
                continue
            titles[fld[h.index("target_uid")]] = fld[h.index("title")]

    out = []
    for cid in order:
        recs = by[cid]
        r0 = recs[0]
        uid, t, l = DECISIONS[cid]
        first_hand = any(x.get("first_hand") for x in recs)
        banned = any(x.get("banned_source") for x in recs)
        has_hash = any((x.get("text_hash") or "") for x in recs)
        has_anchor = any((x.get("anchor") or "") for x in recs)
        has_loc = any((x.get("local_pk") or "") for x in recs)
        has_quote = any((x.get("quote") or "").strip() for x in recs)
        has_title_author = any((x.get("source_title") or "") and (x.get("author") or x.get("source_title")) for x in recs)
        has_time = bool((r0.get("time_start") or "") or (r0.get("date_display") or ""))
        has_analysis = (r0.get("claim_type") in ANALYSIS_TYPES) or bool(r0.get("controversy_id")) or bool(r0.get("quality_note"))
        text_ok = len(r0.get("claim_text") or "") >= 20
        has_citation = bool(has_anchor or has_title_author)

        # E
        if banned:
            e = 2
        elif first_hand and has_hash and has_anchor and has_quote:
            e = 5
        elif first_hand and has_quote:
            e = 4
        elif has_hash and has_anchor:
            e = 4
        elif has_quote:
            e = 3
        else:
            e = 2
        if not has_quote:
            e = min(e, 3)

        # P
        if has_loc and has_hash and first_hand:
            p = 5
        elif has_loc and has_hash:
            p = 4
        elif has_hash or has_anchor:
            p = 3
        elif has_quote:
            p = 2
        else:
            p = 1

        # F
        fields = sum([text_ok, has_quote, has_time, has_analysis, has_citation])
        f = {5: 4, 4: 3, 3: 2}.get(fields, 1)

        # A
        st = r0.get("claim_status") or ""
        if st == "rejected":
            a = 2
        elif st == "supported" and not (r0.get("controversy_id") or r0.get("quality_note")):
            a = 4
        else:
            a = 3

        q20 = 5 * t + 5 * e + 3 * a + 3 * f + 2 * p + 2 * l
        if a < 2:
            verdict, reason = "REJECTED", "CORRECT_ACCURACY"
        elif t >= 4 and e >= 4 and a >= 4 and f >= 4 and p >= 4 and l == 5 and q20 >= 80:
            verdict, reason = "QUALIFIED", ""
        elif t >= 4 and l >= 4 and (e < 4 or p < 4):
            verdict, reason = "NEEDS_EVIDENCE", ("REPAIR_PROVENANCE" if p < 4 else "COMPLETE_CITATION")
        elif l == 3:
            verdict, reason = "UNDECIDED", "SPLIT_TARGET"
        else:
            verdict, reason = "NEEDS_COMPLETION", ("COMPLETE_FIELDS" if f < 4 else ("CORRECT_ACCURACY" if a < 4 else "COMPLETE_FIELDS"))

        out.append((
            cid, uid, {5: "0.9000", 4: "0.8000", 3: "0.6000", 2: "0.4000", 1: "0.4000"}[l], t, e, a, f, p, l, verdict, reason,
            titles.get(uid, "")[:40],
        ))

    with open(PILOT / "review_pass1.tsv", "w", encoding="utf-8", newline="\n") as fp:
        w = csv.writer(fp, delimiter="\t", lineterminator="\n")
        w.writerow(["claim_id", "target_uid", "match_score", "t", "e", "a", "f", "p", "l",
                    "verdict", "reason_code", "target_title"])
        for row in out:
            w.writerow(row)

    from collections import Counter
    print("rows", len(out))
    print("verdict", dict(Counter(r[9] for r in out)))
    print("T", dict(Counter(r[3] for r in out)))
    print("L", dict(Counter(r[8] for r in out)))
    print("match_score", dict(Counter(r[2] for r in out)))


if __name__ == "__main__":
    main()
