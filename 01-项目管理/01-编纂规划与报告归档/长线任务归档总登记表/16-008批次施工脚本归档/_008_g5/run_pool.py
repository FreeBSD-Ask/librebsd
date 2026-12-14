"""008-5 T301 候选池试点：UNDECIDED 切片 %10==5 命中 dg5 强词前 200 条，六维五态机判预核。

临时管线（script/，不入库）；评分器复用 008-9 judge_port.py（judge.rs v1 忠实移植），
运行时覆盖 VOL_KW 为 dg5 八卷词表。第二评审位固定 machine-pending-human。
"""

import csv
import json
import subprocess
import sys
from collections import Counter

sys.path.insert(0, "script/_008_g9")
import judge_port as jp  # noqa: E402

BASE = "script/_008_g5"
BATCH = "008-5-pool-b001"
OUT_DB = "04-现代研究文献/historical_claims_audit_g5.duckdb"
JUDGE_VER = "claimaudit-0.3.0-judge-v1-portydg5"

jp.VOL_KW = [
    (1, "图灵机", 0.85), (1, "可计算性", 0.80), (1, "巴贝奇", 0.85), (1, "差分机", 0.85),
    (1, "哥德尔", 0.80), (1, "希尔伯特", 0.75), (1, "丘奇", 0.75), (1, "香农", 0.75),
    (1, "算盘", 0.70), (1, "继电器", 0.65), (1, "晶体管", 0.60),
    (4, "ritchie", 0.85), (4, "thompson", 0.85), (4, "kernighan", 0.85), (4, "mckusick", 0.80),
    (4, "bill joy", 0.80), (4, "汤普森", 0.80), (4, "里奇", 0.80), (4, "柯尼汉", 0.80),
    (13, "csrg", 0.95), (13, "4.1bsd", 0.85), (13, "4.2bsd", 0.90), (13, "4.3bsd", 0.90),
    (13, "berkeley", 0.70), (13, "伯克利", 0.70), (13, "socket", 0.65),
    (25, "4.4bsd-lite2", 0.95), (25, "lite2", 0.90), (25, "伯克利谢幕", 0.85),
    (25, "4.4bsd", 0.70), (25, "csrg", 0.65),
    (35, "归名", 0.85), (35, "技术归名", 0.90), (35, "命名归属", 0.80),
    (35, "attribution", 0.75), (35, "冠名", 0.70),
    (50, "dragonfly", 0.80), (50, "dillon", 0.85), (50, "dfly", 0.80),
    (65, "治理", 0.70), (65, "governance", 0.80), (65, "制度比较", 0.85),
    (65, "理事会", 0.60), (65, "章程", 0.60), (65, "决策链", 0.65),
    (68, "google summer of code", 0.90), (68, "gsoc", 0.90), (68, "编程之夏", 0.90),
    (68, "summer of code", 0.85),
]
jp.JUDGE_VER = JUDGE_VER

rows = json.load(open(f"{BASE}/claims_g5_pool.json", encoding="utf-8"))
targets = []
with open(f"{BASE}/targets_g5_pool.tsv", encoding="utf-8") as fh:
    hdr = fh.readline().rstrip("\n").split("\t")
    for line in fh:
        v = line.rstrip("\n").split("\t")
        if len(v) < len(hdr):
            v += [""] * (len(hdr) - len(v))
        targets.append(dict(zip(hdr, v)))

group_vols = sorted({v for v, _, _ in jp.VOL_KW})
subsec_idx = jp.build_subsec_index(targets)
strength_map = {"decisive": 5, "direct": 5, "strong": 4, "moderate": 3,
                "contextual": 3, "weak": 2}

feats = {}
for r in rows:
    cid = r["claim_id"]
    f = feats.get(cid)
    if f is None:
        f = {
            "claim_id": cid, "stratum": r.get("stratum"), "cur_uid": r.get("v0_vol") or "",
            "vol": 0, "route_vol": r.get("route_vol"), "claim_text": r.get("claim_text") or "",
            "claim_type": r.get("claim_type") or "", "evidence_level": r.get("evidence_level") or "",
            "status": r.get("claim_status") or "", "time_start": r.get("time_start"),
            "date_display": r.get("date_display"), "controversy_id": r.get("controversy_id"),
            "quality_note": r.get("quality_note"), "strength": 0, "has_quote": False,
            "has_key": False, "has_hash": False, "first_hand": False, "has_title": False,
            "has_author": False, "has_anchor": False, "group_vols": group_vols,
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

scored = []
for cid in sorted(feats):
    f = feats[cid]
    f["vol"] = int(f["route_vol"]) if f["route_vol"] is not None else 0
    if f["vol"] == 0:
        continue
    s = jp.score_one(f)
    if s is None:
        continue
    s["stratum"] = f["stratum"]
    s["evidence_level"] = f["evidence_level"]
    scored.append(s)

cols = ["batch", "claim_id", "stratum", "vol", "target_uid", "match_score", "t", "e", "a",
        "f", "p", "l", "q20", "verdict", "reason_code", "best_subsec", "evidence_level"]
with open(f"{BASE}/scored_g5_pool.tsv", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\t".join(cols) + "\n")
    for s in scored:
        s["batch"] = BATCH
        fh.write("\t".join("" if s.get(c) is None else str(s.get(c)) for c in cols) + "\n")


def q(s):
    return "NULL" if s in ("", None) else "'" + str(s).replace("'", "''") + "'"


vals = []
for s in scored:
    vals.append("(" + ",".join([
        q(s["claim_id"]), q(s["target_uid"]), f'{float(s["match_score"]):.4f}',
        str(s["t"]), str(s["e"]), str(s["a"]), str(s["f"]), str(s["p"]), str(s["l"]),
        q(s["verdict"]), q(s["reason_code"]), q(jp.CRITERIA_VER), q(jp.TARGET_SET_VER),
        q(JUDGE_VER), q(BATCH), q("claimaudit-judge-v1-portydg5"),
        q("machine-pending-human"), "NULL", "current_timestamp",
    ]) + ")")

sql = ["BEGIN TRANSACTION;", f"DELETE FROM slot_assignment_g5 WHERE batch='{BATCH}';"]
if vals:
    sql.append(
        "INSERT INTO slot_assignment_g5 "
        "(claim_id,target_uid,match_score,t,e,a,f,p,l,verdict,reason_code,"
        "criteria_ver,target_set_ver,judge_ver,batch,reviewer_a,reviewer_b,adjudicator,judged_at) VALUES\n"
        + ",\n".join(vals) + ";")
sql.append("COMMIT;")
open(f"{BASE}/insert_g5_pool.sql", "w", encoding="utf-8", newline="\n").write("\n".join(sql) + "\n")

dist = Counter(s["verdict"] for s in scored)
vols = Counter(s["vol"] for s in scored)
print(json.dumps({
    "claims": len(scored),
    "verdict": dict(sorted(dist.items())),
    "vol": dict(sorted(vols.items())),
    "q20_avg": round(sum(int(s["q20"]) for s in scored) / max(len(scored), 1), 2),
}, ensure_ascii=False, indent=1))
