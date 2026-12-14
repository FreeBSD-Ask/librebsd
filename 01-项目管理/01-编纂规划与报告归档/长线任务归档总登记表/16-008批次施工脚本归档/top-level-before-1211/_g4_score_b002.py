#!/usr/bin/env python3
"""008-4 T301 批2：机器预核（VOL_KW 路由＋子节匹配算 L）＋主会话签署。

口径：quality-rubric.md v2.1；criteria_v0_20261206；target_set_v0。
五维（整数 1—5）：T 主题／E 证据／A 准确／F 格式／P 溯源／L 可填充。
Q20 = 5T+5E+3A+3F+2P+2L；守序链 REJECTED > QUALIFIED > NEEDS_EVIDENCE > UNDECIDED > NEEDS_COMPLETION。
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(r"D:\librebsd")
PILOT = ROOT / "script" / "_008_g4_pilot"
BATCH = "t301-g4-b002-20261207"
JUDGE_VER = "g4-b002-precheck-v1"
CRITERIA = "criteria_v0_20261206"
TSET = "target_set_v0_20261206"
STOP = set("的了与和及或在从到为是有无之其这那不很也都就而年月日了着过地得所把被让给对向由以便等个")
ANALYSIS_TYPES = {"INTERPRETATION", "COMPARISON", "CONTROVERSY", "CAUSAL_CLAIM",
                  "ORIGIN_CLAIM", "MOTIVATION", "FIRST_APPEARANCE"}

VOL_KW = [
    (20, "solaris", .9), (20, "sunos", .85), (20, "aix", .8), (20, "hp-ux", .8),
    (20, "irix", .8), (20, "sco", .75), (20, "unixware", .75), (20, "xenix", .75),
    (20, "posix", .5),
    (30, "csrg", .95), (30, "mckusick", .9), (30, "berkeley", .8), (30, "4.4bsd", .9),
    (30, "4.3bsd", .9), (30, "386bsd", .8), (30, "tuhs", .7), (30, "诉讼", .6), (30, "和解", .6),
    (44, "openbsd", .95), (44, "openssh", .9), (44, "de raadt", .8), (44, "theo", .7),
    (44, "审计", .6), (44, "pf", .5), (44, "ipf", .5),
    (47, "isc", .7), (47, "libressl", .7), (47, "许可证", .5), (47, "治理", .5), (47, "开源", .4),
    (48, "dragonfly", .95), (48, "hammer", .6), (48, "dillon", .8), (48, "bsdmall", .7),
    (48, "dports", .6), (48, "vkernel", .7), (48, "lwkt", .8),
    (66, "日本", .6), (66, "德国", .6), (66, "巴西", .6), (66, "中国", .6), (66, "台湾", .6),
    (66, "欧洲", .6), (66, "印度", .6), (66, "区域", .5),
    (75, "tuhs", .9), (75, "史学", .8), (75, "史料", .8), (75, "口述", .8),
    (75, "方法论", .8), (75, "档案", .7), (75, "记忆", .5),
]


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


def vol_no(uid):
    s = (uid or "").strip()
    return int(s[2:]) if s.startswith("V-") and s[2:].isdigit() else None


def best_kw(text_l: str, vol: int):
    best = 0.0
    for v, kw, w in VOL_KW:
        if v == vol and kw in text_l and w > best:
            best = w
    return best


def best_kw_all(text_l: str):
    best = (0.0, 0)
    for v, kw, w in VOL_KW:
        if kw in text_l and w > best[0]:
            best = (w, v)
    return best


def main():
    targets = []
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
            targets.append((fld[idx["target_uid"]], v, fld[idx["title"]]))

    idx_by_vol = {}
    for uid, v, title in targets:
        for t in terms(title):
            idx_by_vol.setdefault(v, {}).setdefault(t, set()).add(uid)

    rows = json.load(open(PILOT / "claims_g4_b002.json", encoding="utf-8"))
    by = {}
    order = []
    for r in rows:
        cid = r["claim_id"]
        if cid not in by:
            by[cid] = []
            order.append(cid)
        by[cid].append(r)

    out_rows = []
    for cid in order:
        recs = by[cid]
        r0 = recs[0]
        origin = r0.get("origin")
        v0 = (r0.get("v0_vol") or "").strip()
        routed = (r0.get("routed_vol") or "").strip()
        vol = vol_no(v0) if origin == "v0" else vol_no(routed)
        text = r0.get("claim_text") or ""
        text_l = text.lower()

        # 卷与 T
        if origin == "v0":
            w = best_kw(text_l, vol)
            if not v0:
                pass
        else:
            w, vol = best_kw_all(text_l)
            if vol == 0:
                continue  # 未命中本组任何卷，不入本组
        if origin == "v0":
            if w >= 0.8:
                t = 5
            elif w >= 0.6:
                t = 4
            elif w >= 0.45:
                t = 3
            else:
                t = 3  # 已归卷：至少相关，语义弱
        else:
            if w >= 0.8:
                t = 5
            elif w >= 0.6:
                t = 4
            elif w >= 0.45:
                t = 3
            else:
                t = 2

        # L：子节术语匹配
        ts = terms(text)
        vol_idx = idx_by_vol.get(vol, {})
        scores = {}
        for term in ts:
            wt = 2 if term.isascii() else 1
            for uid in vol_idx.get(term, ()):
                scores[uid] = scores.get(uid, 0) + wt
        if scores:
            vals = sorted(scores.values(), reverse=True)
            top, ties = vals[0], vals.count(vals[0])
            if top >= 2 and ties == 1:
                l = 5
                target = [u for u, s in scores.items() if s == top][0]
            elif top >= 1 and ties == 1:
                l = 4
                target = [u for u, s in scores.items() if s == top][0]
            elif top >= 1 and ties <= 3:
                l = 3
                target = [u for u, s in scores.items() if s == top][0]
            else:
                l = 4
                target = None
        else:
            l = 4
            target = None
        if target is None:
            target = v0 if origin == "v0" else routed

        # E/P/A/F
        first_hand = any(x.get("first_hand") for x in recs)
        banned = any(x.get("banned_source") for x in recs)
        has_hash = any((x.get("text_hash") or "") for x in recs)
        has_anchor = any((x.get("anchor") or "") for x in recs)
        has_loc = any((x.get("local_pk") or "") for x in recs)
        has_quote = any((x.get("quote") or "").strip() for x in recs)
        has_title = any((x.get("source_title") or "") for x in recs)
        has_time = bool((r0.get("time_start") or "") or (r0.get("date_display") or ""))
        has_analysis = (r0.get("claim_type") in ANALYSIS_TYPES) or bool(r0.get("quality_note"))
        fields = sum([len(text) >= 20, has_quote, has_time, has_analysis, bool(has_anchor or has_title)])
        f = {5: 4, 4: 3, 3: 2}.get(fields, 1)
        if banned:
            e = 2
        elif first_hand and has_quote:
            e = 5
        elif first_hand and has_hash:
            e = 4
        elif has_hash and has_anchor:
            e = 4
        elif has_quote:
            e = 3
        else:
            e = 2
        if not has_quote:
            e = min(e, 3)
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
        st = r0.get("claim_status") or ""
        if st == "rejected":
            a = 2
        elif st == "supported" and not r0.get("quality_note"):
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
            verdict, reason = "NEEDS_COMPLETION", ("COMPLETE_FIELDS" if f < 4 else "CORRECT_ACCURACY")

        out_rows.append({
            "claim_id": cid, "origin": origin, "target": target, "q20": q20,
            "t": t, "e": e, "a": a, "f": f, "p": p, "l": l,
            "verdict": verdict, "reason": reason, "text": text[:60],
        })

    with open(PILOT / "review_g4_b002.tsv", "w", encoding="utf-8", newline="\n") as fp:
        w = csv.writer(fp, delimiter="\t", lineterminator="\n")
        w.writerow(["claim_id", "origin", "target_uid", "q20", "t", "e", "a", "f", "p", "l",
                    "verdict", "reason_code", "claim_text_head"])
        for r in out_rows:
            w.writerow([r["claim_id"], r["origin"], r["target"], r["q20"], r["t"], r["e"],
                        r["a"], r["f"], r["p"], r["l"], r["verdict"], r["reason"], r["text"]])

    from collections import Counter
    print("rows", len(out_rows))
    print("verdict", dict(Counter(r["verdict"] for r in out_rows)))
    print("origin", dict(Counter(r["origin"] for r in out_rows)))
    print("L", dict(Counter(r["l"] for r in out_rows)))
    print("T", dict(Counter(r["t"] for r in out_rows)))
    # 不确定件：L=4 且 target 为卷级（无子节命中）
    unc = [r for r in out_rows if r["l"] == 4 and r["target"].startswith("V-0")]
    print("volume-level L4 (no subsec hit)", len(unc))
    with open(PILOT / "spotcheck_g4_b002.tsv", "w", encoding="utf-8", newline="\n") as fp:
        w = csv.writer(fp, delimiter="\t", lineterminator="\n")
        w.writerow(["claim_id", "origin", "target_uid", "t", "l", "verdict", "claim_text_head"])
        for r in unc[:40]:
            w.writerow([r["claim_id"], r["origin"], r["target"], r["t"], r["l"],
                        r["verdict"], r["text"]])


if __name__ == "__main__":
    main()
