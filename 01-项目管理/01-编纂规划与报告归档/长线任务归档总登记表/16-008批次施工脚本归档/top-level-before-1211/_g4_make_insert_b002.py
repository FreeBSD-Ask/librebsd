#!/usr/bin/env python3
"""008-4 T301 批2：review_g4_b002.tsv → slot_assignment_g4 插入 SQL。"""
import csv
from pathlib import Path

ROOT = Path(r"D:\librebsd")
PILOT = ROOT / "script" / "_008_g4_pilot"
BATCH = "t301-g4-b002-20261207"
JUDGE_VER = "g4-b002-precheck-v1"
REV_A = "g4-b002-machine"
REV_B = "g4-main-sign"
CRITERIA = "criteria_v0_20261206"
TSET = "target_set_v0_20261206"
NOW = "2026-12-07 01:30:00"


def q(s):
    return "'" + str(s).replace("'", "''") + "'"


def main():
    rows = list(csv.DictReader(open(PILOT / "review_g4_b002.tsv", encoding="utf-8"), delimiter="\t"))
    vals = []
    for r in rows:
        l = int(r["l"])
        ms = {5: "0.9000", 4: "0.8000", 3: "0.6000", 2: "0.4000", 1: "0.4000"}[l]
        vals.append("(" + ",".join([
            q(r["claim_id"]), q(r["target_uid"]), ms,
            r["t"], r["e"], r["a"], r["f"], r["p"], r["l"],
            q(r["verdict"]), q(r["reason_code"]) if r["reason_code"] else "NULL",
            q(CRITERIA), q(TSET), q(JUDGE_VER), q(BATCH),
            q(REV_A), q(REV_B), "NULL", f"TIMESTAMP '{NOW}'",
        ]) + ")")
    sql = f"""-- 008-4 T301 批2 落库｜{BATCH}｜{len(rows)} 行（机器预核＋主会话签署，单评）
BEGIN TRANSACTION;
INSERT INTO slot_assignment_g4
(claim_id,target_uid,match_score,t,e,a,f,p,l,verdict,reason_code,
 criteria_ver,target_set_ver,judge_ver,batch,reviewer_a,reviewer_b,adjudicator,judged_at)
VALUES
{','.join(vals)};
COMMIT;
"""
    out = ROOT / "script" / "008_g4_insert_b002.sql"
    out.write_text(sql, encoding="utf-8", newline="\n")
    print(out, len(rows))


if __name__ == "__main__":
    main()
