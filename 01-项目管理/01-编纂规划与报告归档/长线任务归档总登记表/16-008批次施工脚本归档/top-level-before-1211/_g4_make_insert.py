#!/usr/bin/env python3
"""008-4 T301 试点：把 review_pass1.tsv 转为 slot_assignment_g4 插入 SQL。

写库前经 dbtool audit guard-path；本脚本只产 SQL，不直接写库。
"""
import csv
from pathlib import Path

ROOT = Path(r"D:\librebsd")
PILOT = ROOT / "script" / "_008_g4_pilot"

BATCH = "t301-g4-pilot-20261206"
JUDGE_VER = "g4-pilot-main-v1"
REV_A = "g4-main-p1"
REV_B = "g4-main-p2"
CRITERIA = "criteria_v0_20261206"
TSET = "target_set_v0_20261206"
ADJ = {"CL-RM-001503", "CL-RM-475091", "CL-RM-093167", "CL-RM-433892",
       "CL-RM-494153", "CL-RM-497986"}


def q(s):
    return "'" + s.replace("'", "''") + "'"


def main():
    rows = list(csv.DictReader(open(PILOT / "review_pass1.tsv", encoding="utf-8"), delimiter="\t"))
    now = "2026-12-06 20:30:00"
    vals = []
    for r in rows:
        adj = q("g4-main-adj") if r["claim_id"] in ADJ else "NULL"
        vals.append(
            "(" + ",".join([
                q(r["claim_id"]), q(r["target_uid"]), r["match_score"],
                r["t"], r["e"], r["a"], r["f"], r["p"], r["l"],
                q(r["verdict"]), q(r["reason_code"]) if r["reason_code"] else "NULL",
                q(CRITERIA), q(TSET), q(JUDGE_VER), q(BATCH),
                q(REV_A), q(REV_B), adj, f"TIMESTAMP '{now}'",
            ]) + ")"
        )
    sql = f"""-- 008-4 T301 试点落库｜{BATCH}｜{len(rows)} 行
BEGIN TRANSACTION;
INSERT INTO slot_assignment_g4
(claim_id,target_uid,match_score,t,e,a,f,p,l,verdict,reason_code,
 criteria_ver,target_set_ver,judge_ver,batch,reviewer_a,reviewer_b,adjudicator,judged_at)
VALUES
{','.join(vals)};
COMMIT;
"""
    out = ROOT / "script" / "008_g4_insert_pilot.sql"
    out.write_text(sql, encoding="utf-8", newline="\n")
    print(out, len(rows))


if __name__ == "__main__":
    main()
