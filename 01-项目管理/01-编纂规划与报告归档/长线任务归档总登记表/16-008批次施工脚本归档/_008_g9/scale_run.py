"""008-9 T301 放量：全量 dg9 候选机判预核，分批（≤2000/批）写 slot_assignment_g9。

输入：script/_008_g9/claims_g9_scale.json、targets_g9_scale.tsv
输出：scored_g9_scale.tsv、scored_g9_scale_summary.json、insert_g9_scale.sql
规则：复用 judge_port.py（judge.rs v1 忠实移植）；跳过试点批已判 40 条，避免重复判定。
"""

import json
import sys
from collections import Counter, defaultdict

sys.path.insert(0, "script/_008_g9")
import judge_port as jp  # noqa: E402

BASE = "script/_008_g9"
BATCH_PREFIX = "t301-g9-20261206"
CRITERIA_VER = jp.CRITERIA_VER
TARGET_SET_VER = jp.TARGET_SET_VER
JUDGE_VER = jp.JUDGE_VER
BATCH_SIZE = 2000


def load_pilot_ids():
    with open(f"{BASE}/pilot_claim_ids.txt", encoding="utf-8") as fh:
        return {x.strip() for x in fh if x.strip()}


def main():
    pilot = load_pilot_ids()
    with open(f"{BASE}/claims_g9_scale.json", encoding="utf-8") as fh:
        rows = json.load(fh)
    targets = []
    with open(f"{BASE}/targets_g9_scale.tsv", encoding="utf-8") as fh:
        header = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            vals = line.rstrip("\n").split("\t")
            if len(vals) < len(header):
                vals += [""] * (len(header) - len(vals))
            targets.append(dict(zip(header, vals)))

    group_vols = sorted({v for v, _, _ in jp.VOL_KW})
    subsec_idx = jp.build_subsec_index(targets)
    strength_map = {"decisive": 5, "direct": 5, "strong": 4, "moderate": 3,
                    "contextual": 3, "weak": 2}

    feats = {}
    for r in rows:
        cid = r["claim_id"]
        if cid in pilot:
            continue
        f = feats.get(cid)
        if f is None:
            f = {
                "claim_id": cid,
                "stratum": r.get("stratum"),
                "cur_uid": r.get("v0_vol") or "",
                "vol": 0,
                "route_vol": r.get("route_vol"),
                "claim_text": r.get("claim_text") or "",
                "claim_type": r.get("claim_type") or "",
                "evidence_level": r.get("evidence_level") or "",
                "status": r.get("claim_status") or "",
                "time_start": r.get("time_start"),
                "date_display": r.get("date_display"),
                "controversy_id": r.get("controversy_id"),
                "quality_note": r.get("quality_note"),
                "strength": 0,
                "has_quote": False,
                "has_key": False,
                "has_hash": False,
                "first_hand": False,
                "has_title": False,
                "has_author": False,
                "has_anchor": False,
                "group_vols": group_vols,
                "subsec_index": subsec_idx,
            }
            feats[cid] = f
        f["strength"] = max(f["strength"], strength_map.get(r.get("ce_strength") or "", 0))
        f["has_quote"] = f["has_quote"] or bool(r.get("quote"))
        f["has_key"] = f["has_key"] or bool(r.get("source_db") and r.get("local_pk"))
        f["has_hash"] = f["has_hash"] or bool(r.get("text_hash"))
        f["first_hand"] = f["first_hand"] or (r.get("first_hand") is True or r.get("first_hand") == 1)
        f["has_title"] = f["has_title"] or bool(r.get("source_title"))
        f["has_author"] = f["has_author"] or bool(r.get("source_author"))
        f["has_anchor"] = f["has_anchor"] or bool(r.get("anchor"))

    for cid, f in feats.items():
        if f["cur_uid"]:
            f["vol"] = int(f["cur_uid"].split("-")[1])
        else:
            f["vol"] = int(f["route_vol"]) if f["route_vol"] is not None else 0

    scored = []
    skipped = 0
    for cid in sorted(feats):
        f = feats[cid]
        if f["vol"] == 0:
            skipped += 1
            continue
        s = jp.score_one(f)
        if s is None:
            skipped += 1
            continue
        s["stratum"] = f["stratum"]
        s["evidence_level"] = f["evidence_level"]
        s["claim_status"] = f["status"]
        scored.append(s)

    # 分批：按 stratum 分（V-040 在前、pool 在后），每批 ≤2000
    scored.sort(key=lambda s: (s["stratum"] != "V-040", s["claim_id"]))
    for i, s in enumerate(scored):
        s["batch"] = f"{BATCH_PREFIX}-b{i // BATCH_SIZE + 1:03d}"

    cols = ["batch", "claim_id", "stratum", "vol", "target_uid", "match_score", "t", "e", "a", "f", "p", "l",
            "q20", "verdict", "reason_code", "best_subsec", "evidence_level", "claim_status"]
    with open(f"{BASE}/scored_g9_scale.tsv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(cols) + "\n")
        for s in scored:
            fh.write("\t".join("" if s.get(c) is None else str(s.get(c)) for c in cols) + "\n")


def q(s):
    return "NULL" if s in ("", None) else "'" + str(s).replace("'", "''") + "'"


def emit_sql(scored):
    by_batch = defaultdict(list)
    for s in scored:
        by_batch[s["batch"]].append(s)
    parts = ["-- 008-9 T301 放量写入（分批 ≤2000）\n"]
    for batch in sorted(by_batch):
        rows = by_batch[batch]
        vals = []
        for s in rows:
            vals.append("(" + ",".join([
                q(s["claim_id"]), q(s["target_uid"]), f'{float(s["match_score"]):.4f}',
                str(s["t"]), str(s["e"]), str(s["a"]), str(s["f"]), str(s["p"]), str(s["l"]),
                q(s["verdict"]), q(s["reason_code"]), q(CRITERIA_VER), q(TARGET_SET_VER),
                q(JUDGE_VER), q(batch), q("claimaudit-judge-v1-portpy"),
                q("machine-pending-human"), "NULL", "current_timestamp",
            ]) + ")")
        parts.append("BEGIN TRANSACTION;\n")
        parts.append(f"DELETE FROM slot_assignment_g9 WHERE batch='{batch}';\n")
        parts.append(
            "INSERT INTO slot_assignment_g9 "
            "(claim_id,target_uid,match_score,t,e,a,f,p,l,verdict,reason_code,"
            "criteria_ver,target_set_ver,judge_ver,batch,reviewer_a,reviewer_b,adjudicator,judged_at) VALUES\n"
            + ",\n".join(vals) + ";\n"
        )
        parts.append("COMMIT;\n")
    with open(f"{BASE}/insert_g9_scale.sql", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join(parts))
    return {b: len(v) for b, v in sorted(by_batch.items())}


if __name__ == "__main__":
    main()
    # 重新读回以生成 SQL 与汇总（main 内已写 TSV）
    import csv
    scored = list(csv.DictReader(open(f"{BASE}/scored_g9_scale.tsv", encoding="utf-8"), delimiter="\t"))
    batches = emit_sql(scored)
    dist = Counter(s["verdict"] for s in scored)
    per_vol = Counter(s["vol"] for s in scored)
    summary = {
        "batch_prefix": BATCH_PREFIX,
        "judge_ver": JUDGE_VER,
        "total_scored": len(scored),
        "batches": batches,
        "verdict_dist": dict(sorted(dist.items())),
        "per_vol": {k: v for k, v in sorted(per_vol.items(), key=lambda kv: int(kv[0]))},
        "q20_avg": round(sum(int(s["q20"]) for s in scored) / max(len(scored), 1), 2),
        "qualified": sum(1 for s in scored if s["verdict"] == "QUALIFIED"),
        "rejected": sum(1 for s in scored if s["verdict"] == "REJECTED"),
    }
    json.dump(summary, open(f"{BASE}/scored_g9_scale_summary.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
