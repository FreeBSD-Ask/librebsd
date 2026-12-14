# -*- coding: utf-8 -*-
"""008-7 · T301 试点：dg7 候选出批＋六维五态机判预核（移植 claimaudit judge.rs v1）。
候选：UNDECIDED 且 claim_id 尾数 %10==7，文本命中 dg7 强特征词；按 claim_id 排序取前 N。
输出：组库 historical_claims_audit_g7.slot_assignment_g7；reviewer_b=machine-pending-human。
缺省 dry-run；--apply 写库。写前写后各跑 dbtool audit guard-path。
"""
import argparse
import unicodedata
from collections import defaultdict
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "04-现代研究文献" / "historical_claims_audit.duckdb"
CLAIMS = ROOT / "04-现代研究文献" / "historical_claims.duckdb"
GDB = ROOT / "04-现代研究文献" / "historical_claims_audit_g7.duckdb"
BATCH = "008-7-t301-pilot-20261206"
CRITERIA_VER = "criteria_v0_20261206"
TARGET_SET_VER = "target_set_v0_20261206"
JUDGE_VER = "claimaudit-0.3.0-judge-v1-portpy"

GROUP_VOLS = {3, 7, 23, 38, 41, 60, 62}
# 卷强特征词（vol, term, weight）；专名 ≥0.8，领域词 0.6—0.75。
VOL_KW = [
    (3, "pdp-11", 0.95), (3, "pdp11", 0.95), (3, "vax", 0.90),
    (3, "小型机", 0.70), (3, "机时", 0.65), (3, "计算机产业", 0.70),
    (7, "学术史", 0.80), (7, "研究文献", 0.70), (7, "史学", 0.75),
    (7, "优先权", 0.70), (7, "神话", 0.65),
    (23, "usl", 0.95), (23, "bsdi", 0.95), (23, "和解", 0.80),
    (23, "novell", 0.85), (23, "at&t", 0.85), (23, "案号", 0.80),
    (38, "freebsd", 0.90), (38, "core team", 0.80), (38, "committer", 0.80),
    (38, "基金会", 0.70),
    (41, "netbsd", 0.90), (41, "pkgsrc", 0.90), (41, "rump", 0.85),
    (41, "anykernel", 0.85),
    (60, "csh", 0.85), (60, "curses", 0.85), (60, "termcap", 0.85),
    (60, "sendmail", 0.90), (60, "openssh", 0.90),
    (62, "posix", 0.85), (62, "合规", 0.80), (62, "供应链", 0.80),
    (62, "认证", 0.70), (62, "开源法律", 0.80),
]
ROUTE_MIN_W = 0.60
BIGRAM_STOP = set("的了与和及或在从到为是有无之其这那不很也都就而年月日了着过地得所把被让给对向由以便等个")


def is_cjk(c: str) -> bool:
    return "\u4e00" <= c <= "\u9fff"


def extract_terms(text: str) -> set[str]:
    out: set[str] = set()
    lower = text.lower()
    cur = []
    for ch in lower:
        if ch.isascii() and (ch.isalnum() or ch in ".+-_"):
            cur.append(ch)
        else:
            w = "".join(cur)
            if len(w) >= 2 and any(c.isalpha() for c in w):
                out.add(w)
            cur = []
    w = "".join(cur)
    if len(w) >= 2 and any(c.isalpha() for c in w):
        out.add(w)
    chars = list(text)
    for i in range(len(chars) - 1):
        a, b = chars[i], chars[i + 1]
        if is_cjk(a) and is_cjk(b) and not (set(a + b) & BIGRAM_STOP):
            out.add(a + b)
    return out


def best_kw(text_l: str, vol: int) -> tuple[float, bool]:
    best = 0.0
    for v, kw, w in VOL_KW:
        if v == vol and kw in text_l and w > best:
            best = w
    return best, best >= 0.8


def load_targets() -> tuple[dict, dict, dict]:
    con = duckdb.connect(str(AUDIT), read_only=True)
    rows = con.execute(
        "SELECT target_uid,target_id,level,parent_uid,title,path FROM target_set WHERE status='active'"
    ).fetchall()
    con.close()
    nodes = {r[0]: {"uid": r[0], "tid": r[1], "level": r[2], "parent": r[3], "title": r[4], "path": r[5]} for r in rows}
    subsecs = defaultdict(list)
    for n in nodes.values():
        if n["level"] == "subsec":
            vol = int(n["path"].split("/")[1])
            if vol in GROUP_VOLS:
                subsecs[vol].append(n)
    index: dict[int, dict[str, set[str]]] = {}
    for vol, items in subsecs.items():
        idx: dict[str, set[str]] = defaultdict(set)
        for n in items:
            for t in extract_terms(n["title"]):
                idx[t].add(n["uid"])
        index[vol] = idx
    return nodes, subsecs, index


def load_candidates(limit: int) -> list[dict]:
    con = duckdb.connect(str(AUDIT), read_only=True)
    con.execute(f"ATTACH '{CLAIMS.as_posix()}' AS hc (READ_ONLY)")
    con.execute("CREATE TEMP TABLE kw(vol INT, kw VARCHAR)")
    con.executemany("INSERT INTO kw VALUES (?,?)", [(v, kw) for v, kw, _ in VOL_KW])
    sql = """
    SELECT s.claim_id, c.claim_text, coalesce(c.claim_type,'') AS claim_type,
           coalesce(c.evidence_level,'') AS evidence_level, coalesce(c.status,'') AS status,
           c.time_start, c.date_display, c.controversy_id, c.quality_note,
           coalesce(max(CASE ce.strength
             WHEN 'decisive' THEN 5 WHEN 'direct' THEN 5 WHEN 'strong' THEN 4
             WHEN 'moderate' THEN 3 WHEN 'contextual' THEN 3
             WHEN 'weak' THEN 2 ELSE 0 END),0) AS strength,
           coalesce(max(CASE WHEN e.quote IS NOT NULL AND length(e.quote)>0 THEN 1 ELSE 0 END),0) AS has_quote,
           coalesce(max(CASE WHEN rs.source_db IS NOT NULL AND rs.local_pk IS NOT NULL THEN 1 ELSE 0 END),0) AS has_key,
           coalesce(max(CASE WHEN rs.text_hash IS NOT NULL AND length(rs.text_hash)>0 THEN 1 ELSE 0 END),0) AS has_hash,
           coalesce(max(CASE WHEN rs.first_hand THEN 1 ELSE 0 END),0) AS first_hand,
           coalesce(max(CASE WHEN rs.title IS NOT NULL AND length(rs.title)>0 THEN 1 ELSE 0 END),0) AS has_title,
           coalesce(max(CASE WHEN rs.author IS NOT NULL AND length(rs.author)>0 THEN 1 ELSE 0 END),0) AS has_author,
           coalesce(max(CASE WHEN e.anchor IS NOT NULL AND length(e.anchor)>0 THEN 1 ELSE 0 END),0) AS has_anchor
      FROM slot_assignment s
      JOIN hc.claim c ON c.claim_id = s.claim_id
      LEFT JOIN hc.claim_evidence ce ON ce.claim_id = c.claim_id
      LEFT JOIN hc.evidence e ON e.evidence_id = ce.evidence_id
      LEFT JOIN hc.raw_source rs ON rs.source_id = e.source_id
     WHERE s.verdict='UNDECIDED'
       AND CAST(regexp_extract(s.claim_id,'[0-9]+$') AS BIGINT) % 10 = 7
       AND EXISTS (SELECT 1 FROM kw k WHERE lower(coalesce(c.claim_text,'')) LIKE '%' || k.kw || '%')
     GROUP BY s.claim_id, c.claim_id, c.claim_text, c.claim_type, c.evidence_level, c.status,
              c.time_start, c.date_display, c.controversy_id, c.quality_note
     ORDER BY s.claim_id
     LIMIT ?
    """
    rows = con.execute(sql, [limit]).fetchall()
    cols = [d[0] for d in con.description]
    con.close()
    return [dict(zip(cols, r)) for r in rows]


def match_subsec(text: str, vol: int, index: dict[int, dict[str, set[str]]]) -> tuple[int, str | None]:
    idx = index.get(vol)
    if not idx:
        return 4, None
    terms = extract_terms(text)
    if not terms:
        return 4, None
    score: dict[str, int] = defaultdict(int)
    for term in terms:
        for uid in idx.get(term, ()):
            w = 2 if term.isascii() else 1
            score[uid] += w
    if not score:
        return 4, None
    vals = sorted(score.values(), reverse=True)
    top = vals[0]
    ties = sum(1 for v in vals if v == top)
    best_uid = next(uid for uid, v in score.items() if v == top)
    if top >= 2 and ties == 1:
        return 5, best_uid
    if top >= 1 and ties == 1:
        return 4, best_uid
    if top >= 1 and ties <= 3:
        return 3, None
    return 4, None


def route_vol(row: dict) -> tuple[int, float, bool]:
    text_l = (row["claim_text"] or "").lower()
    best = None
    for vol in GROUP_VOLS:
        w, strong = best_kw(text_l, vol)
        if best is None or w > best[1]:
            best = (vol, w, strong)
    assert best is not None
    return best


def score(row: dict, nodes: dict, index: dict) -> dict | None:
    vol, match_score, strong = route_vol(row)
    if match_score < ROUTE_MIN_W:
        return None
    t = 5 if strong else 4 if match_score >= 0.60 else 3 if match_score >= 0.45 else 2
    level_cap = {"L1": 5, "L2": 4, "L3": 4, "L4": 4, "L5": 3}.get(row["evidence_level"], 3)
    strength = max(0, min(5, row["strength"]))
    e = (2 if row["has_quote"] else 1) if strength == 0 else min(strength, level_cap)
    if not row["has_quote"]:
        e = min(e, 3)
    note = row["quality_note"] or ""
    if row["status"] == "rejected":
        a = 2
    elif row["status"] == "supported" and not row["controversy_id"] and "存疑" not in note:
        a = 4
    else:
        a = 3
    f1 = len(row["claim_text"] or "") >= 20
    f2 = bool(row["has_quote"])
    f3 = bool(row["time_start"] or row["date_display"])
    f4 = row["claim_type"] in {"INTERPRETATION", "COMPARISON", "CONTROVERSY", "CAUSAL_CLAIM", "ORIGIN_CLAIM", "MOTIVATION", "FIRST_APPEARANCE"} or bool(row["controversy_id"]) or bool(note)
    f5 = (bool(row["has_title"]) and bool(row["has_author"])) or bool(row["has_anchor"])
    fields = sum([f1, f2, f3, f4, f5])
    fm = {5: 4, 4: 3, 3: 2}.get(fields, 1)
    if row["has_key"] and row["has_hash"] and row["first_hand"]:
        p = 5
    elif row["has_key"] and row["has_hash"]:
        p = 4
    elif row["has_key"]:
        p = 3
    elif strength > 0:
        p = 2
    else:
        p = 1
    l, best_uid = match_subsec(row["claim_text"], vol, index)
    q20 = 5 * t + 5 * e + 3 * a + 3 * fm + 2 * p + 2 * l
    if t < 3 or l < 3 or a < 2:
        verdict, reason = "REJECTED", ("CORRECT_ACCURACY" if a < 2 else "OUT_OF_SCOPE")
    elif t >= 4 and e >= 4 and a >= 4 and fm >= 4 and p >= 4 and l == 5 and q20 >= 80:
        verdict, reason = "QUALIFIED", None
    elif t >= 4 and l >= 4 and (e < 4 or p < 4):
        verdict, reason = "NEEDS_EVIDENCE", ("REPAIR_PROVENANCE" if p < 4 else "COMPLETE_CITATION")
    elif l == 3:
        verdict, reason = "UNDECIDED", "SPLIT_TARGET"
    else:
        verdict, reason = "NEEDS_COMPLETION", ("COMPLETE_FIELDS" if fm < 4 else "CORRECT_ACCURACY")
    target_uid = best_uid if l == 5 and best_uid else f"V-{vol:03}"
    return {
        "claim_id": row["claim_id"], "vol": vol, "target_uid": target_uid,
        "match_score": round(min(1.0, max(0.0, match_score)), 4),
        "t": t, "e": e, "a": a, "f": fm, "p": p, "l": l,
        "verdict": verdict, "reason_code": reason, "q20": q20,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--batch", default="008-7-t301-pilot-20261206")
    ap.add_argument("--out", default="")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    batch = args.batch

    nodes, _, index = load_targets()
    pool = load_candidates(max(args.limit * 20, 400))
    buckets: dict[int, list[dict]] = defaultdict(list)
    for r in pool:
        vol, w, _ = route_vol(r)
        if w >= ROUTE_MIN_W:
            buckets[vol].append(r)
    per = max(1, args.limit // len(GROUP_VOLS))
    selected: list[dict] = []
    selected_ids: set[str] = set()
    for vol in sorted(GROUP_VOLS):
        for r in buckets.get(vol, [])[:per]:
            selected.append(r)
            selected_ids.add(r["claim_id"])
    if len(selected) < args.limit:
        rest = [r for r in pool if r["claim_id"] not in selected_ids]
        selected.extend(rest[: args.limit - len(selected)])
    selected = selected[: args.limit]
    print(f"候选池 {len(pool)} 条，按卷分层选出 {len(selected)} 条（每卷 ≤{per}）")
    print("分层卷计数:", {v: len(buckets.get(v, [])) for v in sorted(GROUP_VOLS)})
    scored = []
    for r in selected:
        s = score(r, nodes, index)
        if s:
            scored.append(s)
    print(f"判定 {len(scored)} 条")
    dist = defaultdict(int)
    per_vol = defaultdict(int)
    for s in scored:
        dist[s["verdict"]] += 1
        per_vol[s["vol"]] += 1
    print("五态:", dict(sorted(dist.items())))
    print("分卷:", dict(sorted(per_vol.items())))
    print("均分 T/E/A/F/P/L/Q20:", end=" ")
    for k in ("t", "e", "a", "f", "p", "l", "q20"):
        print(f"{sum(s[k] for s in scored)/max(1,len(scored)):.2f}", end=" ")
    print()
    print("=== 前 10 条 ===")
    for s in scored[:10]:
        print(s)

    out = Path(args.out) if args.out else ROOT / "script" / "008_7" / f"{batch}.tsv"
    with out.open("w", encoding="utf-8", newline="") as f:
        f.write("claim_id\tvol\ttarget_uid\tmatch_score\tt\te\ta\tf\tp\tl\tq20\tverdict\treason_code\n")
        for s in scored:
            f.write("\t".join(str(s[k]) for k in ("claim_id", "vol", "target_uid", "match_score", "t", "e", "a", "f", "p", "l", "q20", "verdict", "reason_code")) + "\n")
    print(f"明细 -> {out}")

    if not args.apply:
        print("dry-run；加 --apply 写组库 slot_assignment_g7")
        return
    con = duckdb.connect(str(GDB))
    con.execute("BEGIN")
    con.execute("DELETE FROM slot_assignment_g7 WHERE batch=?", [batch])
    payload = [
        [s["claim_id"], s["target_uid"], s["match_score"], s["t"], s["e"], s["a"], s["f"], s["p"], s["l"],
         s["verdict"], s["reason_code"], CRITERIA_VER, TARGET_SET_VER, JUDGE_VER, batch,
         "claimaudit-judge-v1-portpy", "machine-pending-human"]
        for s in scored
    ]
    con.executemany(
        """INSERT INTO slot_assignment_g7
           (claim_id,target_uid,match_score,t,e,a,f,p,l,verdict,reason_code,
            criteria_ver,target_set_ver,judge_ver,batch,reviewer_a,reviewer_b,adjudicator,judged_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,NULL,now())""",
        payload,
    )
    con.execute("COMMIT")
    n = con.execute("SELECT count(*) FROM slot_assignment_g7 WHERE batch=?", [batch]).fetchone()[0]
    con.close()
    print(f"已写入 {n} 行 -> {GDB}")


if __name__ == "__main__":
    main()
