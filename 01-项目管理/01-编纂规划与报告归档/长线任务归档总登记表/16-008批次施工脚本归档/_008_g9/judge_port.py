"""008-9 T301 试点评分器：claimaudit judge.rs v1 的忠实 Python 移植（仅试点期临时管线）。

用途：dg9 七卷当前无 VOL_KW 词条，共享 Rust 引擎 judge 子命令对 dg9 直接 bail；
本脚本按 judge.rs（claimaudit-0.3.0-judge-v1）逐函数移植，对 `claims_g9_pilot.json`
做六维五态机判预核，输出 `scored_g9_pilot.tsv` 与汇总。第二评审位固定
`machine-pending-human`（不得以机判冒充人工签署，FR-017／NFR-011）。

输入：script/_008_g9/claims_g9_pilot.json（试点出批）、targets_g9_pilot.tsv（dg9 目标集）
输出：scored_g9_pilot.tsv、scored_g9_pilot_summary.json
"""

import json
from collections import Counter, defaultdict

BIGRAM_STOP = set("的了与和及或在从到为是有无之其这那不很也都就而年月日了着过地得所把被让给对向由以便等个")
ROUTE_MIN_W = 0.60
JUDGE_VER = "claimaudit-0.3.0-judge-v1-portpy"
CRITERIA_VER = "criteria_v0_20261206"
TARGET_SET_VER = "target_set_v0_20261206"
BATCH = "t301-g9-pilot-20261206"

# dg9 七卷强特征词（与 pilot_export.sql 的 kw 表同口径；引擎 VOL_KW 未含 dg9，待协同补录）
VOL_KW = [
    (40, "netbsd", 0.90),
    (45, "openbsd", 0.90),
    (9, "berkeley", 0.80), (9, "伯克利", 0.80),
    (19, "unix international", 0.75), (19, "osf", 0.60),
    (19, "unix wars", 0.80), (19, "unix 战争", 0.80),
    (67, "usenix", 0.80), (67, "conference", 0.55), (67, "会议", 0.50),
    (70, "bsdcon", 0.85), (70, "bsd conference", 0.75),
    (72, "copyright", 0.70), (72, "版权", 0.70), (72, "patent", 0.70), (72, "专利", 0.70),
    (72, "trademark", 0.70), (72, "商标", 0.70), (72, "lawsuit", 0.60), (72, "诉讼", 0.60),
]


def is_cjk(ch):
    return "\u4e00" <= ch <= "\u9fff"


def extract_terms(text):
    out = set()
    lower = text.lower()
    cur = []
    for ch in lower:
        if ch.isascii() and (ch.isalnum() or ch in ".+-_"):
            cur.append(ch)
        else:
            s = "".join(cur)
            if len(s) >= 2 and any(c.isascii() and c.isalpha() for c in s):
                out.add(s)
            cur = []
    s = "".join(cur)
    if len(s) >= 2 and any(c.isascii() and c.isalpha() for c in s):
        out.add(s)
    chars = list(text)
    for i in range(len(chars) - 1):
        a, b = chars[i], chars[i + 1]
        if is_cjk(a) and is_cjk(b):
            bg = a + b
            if not any(c in BIGRAM_STOP for c in bg):
                out.add(bg)
    return out


def build_subsec_index(targets):
    idx = defaultdict(lambda: defaultdict(set))  # vol -> term -> set(uid)
    for t in targets:
        if t["level"] != "subsec":
            continue
        path = t.get("path") or ""
        parts = path.split("/")
        if len(parts) < 2:
            continue
        try:
            vol = int(parts[1])
        except ValueError:
            continue
        uid = t.get("target_uid") or ""
        if not uid:
            continue
        for term in extract_terms(t.get("title") or ""):
            idx[vol][term].add(uid)
    return idx


def best_kw(text_l, vol):
    best = 0.0
    for v, kw, w in VOL_KW:
        if v == vol and kw in text_l and w > best:
            best = w
    return best, best >= 0.8


def match_subsec(text, vol, idx):
    vol_idx = idx.get(vol)
    if not vol_idx:
        return 4, None
    terms = extract_terms(text)
    if not terms:
        return 4, None
    score = defaultdict(int)
    for term in terms:
        uids = vol_idx.get(term)
        if not uids:
            continue
        w = 2 if term.isascii() else 1
        for uid in uids:
            score[uid] += w
    if not score:
        return 4, None
    vals = sorted(score.values(), reverse=True)
    top = vals[0]
    ties = sum(1 for v in vals if v == top)
    best_uid = None
    for uid, v in score.items():
        if v == top:
            best_uid = uid
            break
    if top >= 2 and ties == 1:
        return 5, best_uid
    if top >= 1 and ties == 1:
        return 4, best_uid
    if top >= 1 and ties <= 3:
        return 3, None
    return 4, None


def score_one(feat):
    text_l = feat["claim_text"].lower()
    cur_uid = feat["cur_uid"]
    vol = feat["vol"]
    strong = False
    if cur_uid:
        w, strong = best_kw(text_l, vol)
        match_score = max(w, 0.30)
    else:
        best = None
        for v in feat["group_vols"]:
            w, kw_hit = best_kw(text_l, v)
            if best is None or w > best[1]:
                best = (v, w, kw_hit)
        if best is None:
            return None
        vol, w, strong = best
        if w < ROUTE_MIN_W:
            return None
        match_score = w
    match_score = min(max(match_score, 0.0), 1.0)

    # T
    if strong:
        t = 5
    elif match_score >= 0.60:
        t = 4
    elif match_score >= 0.45:
        t = 3
    else:
        t = 2

    # E
    level_cap = {"L1": 5, "L2": 4, "L3": 4, "L4": 4, "L5": 3}.get(feat["evidence_level"], 3)
    strength_score = min(max(feat["strength"], 0), 5)
    if strength_score == 0:
        e = 2 if feat["has_quote"] else 1
    else:
        e = min(strength_score, level_cap)
    if not feat["has_quote"]:
        e = min(e, 3)

    # A
    if feat["status"] == "rejected":
        a = 2
    elif (feat["status"] == "supported" and feat["controversy_id"] is None
          and not (feat["quality_note"] and "存疑" in feat["quality_note"])):
        a = 4
    else:
        a = 3

    # F
    f1_text = len(feat["claim_text"]) >= 20
    f2_evidence = feat["has_quote"]
    f3_context = feat["time_start"] is not None or feat["date_display"] is not None
    f4_analysis = feat["claim_type"] in (
        "INTERPRETATION", "COMPARISON", "CONTROVERSY", "CAUSAL_CLAIM",
        "ORIGIN_CLAIM", "MOTIVATION", "FIRST_APPEARANCE",
    ) or feat["controversy_id"] is not None or feat["quality_note"] is not None
    f5_citation = (feat["has_title"] and feat["has_author"]) or feat["has_anchor"]
    fields = sum(1 for x in (f1_text, f2_evidence, f3_context, f4_analysis, f5_citation) if x)
    fm = {5: 4, 4: 3, 3: 2}.get(fields, 1)

    # P
    if feat["has_key"] and feat["has_hash"] and feat["first_hand"]:
        p = 5
    elif feat["has_key"] and feat["has_hash"]:
        p = 4
    elif feat["has_key"]:
        p = 3
    elif feat["strength"] > 0:
        p = 2
    else:
        p = 1

    # L
    l, best_subsec = match_subsec(feat["claim_text"], vol, feat["subsec_index"])

    # 五态守序链
    q20 = 5 * t + 5 * e + 3 * a + 3 * fm + 2 * p + 2 * l
    reason = None
    if t < 3 or l < 3 or a < 2:
        verdict = "REJECTED"
        reason = "CORRECT_ACCURACY" if a < 2 else "OUT_OF_SCOPE"
    elif t >= 4 and e >= 4 and a >= 4 and fm >= 4 and p >= 4 and l == 5 and q20 >= 80:
        verdict = "QUALIFIED"
    elif t >= 4 and l >= 4 and (e < 4 or p < 4):
        verdict = "NEEDS_EVIDENCE"
        reason = "REPAIR_PROVENANCE" if p < 4 else "COMPLETE_CITATION"
    elif l == 3:
        verdict = "UNDECIDED"
        reason = "SPLIT_TARGET"
    else:
        verdict = "NEEDS_COMPLETION"
        reason = "COMPLETE_FIELDS" if fm < 4 else ("COMPLETE_FIELDS" if a < 4 else "COMPLETE_FIELDS")

    if l == 5 and best_subsec:
        target_uid = best_subsec
    elif cur_uid:
        target_uid = cur_uid
    else:
        target_uid = f"V-{vol:03}"

    return {
        "claim_id": feat["claim_id"],
        "target_uid": target_uid,
        "vol": vol,
        "match_score": round(match_score, 4),
        "t": t, "e": e, "a": a, "f": fm, "p": p, "l": l,
        "q20": q20,
        "verdict": verdict,
        "reason_code": reason,
        "best_subsec": best_subsec,
    }
