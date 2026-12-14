"""把 scored_g8_pilot.tsv 生成为 slot_assignment_g8 的 INSERT SQL（试点批 t301-g8-pilot-20261206）。

写库前应已跑 dbtool audit guard-path；本脚本只生成 SQL，不直接写库。
"""

import csv
import sys

BATCH_DEFAULT = "t301-g8-pilot-20261206"
BATCH = sys.argv[2] if len(sys.argv) > 2 else BATCH_DEFAULT
SCORED = sys.argv[1] if len(sys.argv) > 1 else "script/008_8/scored_g8_pilot.tsv"
JUDGE_VER = "claimaudit-0.3.0-judge-v1-portpy"
CRITERIA_VER = "criteria_v0_20261206"
TARGET_SET_VER = "target_set_v0_20261206"

rows = []
with open(SCORED, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        rows.append(r)


def q(s):
    return "'" + str(s).replace("'", "''") + "'"


vals = []
for r in rows:
    reason = "NULL" if not r["reason_code"] else q(r["reason_code"])
    vals.append(
        "(" + ",".join([
            q(r["claim_id"]), q(r["target_uid"]), r["match_score"],
            r["t"], r["e"], r["a"], r["f"], r["p"], r["l"],
            q(r["verdict"]), reason,
            q(CRITERIA_VER), q(TARGET_SET_VER), q(JUDGE_VER), q(BATCH),
            q("claimaudit-judge-v1-portpy"), q("machine-pending-human"), "NULL",
            "current_timestamp",
        ]) + ")"
    )

OUT = "script/008_8/insert_g8_" + BATCH.split("-")[2] + ".sql"
with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(f"-- 008-8 T301 写入（{len(vals)} 行）｜批 {BATCH}\n")
    fh.write("BEGIN TRANSACTION;\n")
    fh.write("DELETE FROM slot_assignment_g8 WHERE batch='" + BATCH + "';\n")
    fh.write(
        "INSERT INTO slot_assignment_g8 "
        "(claim_id,target_uid,match_score,t,e,a,f,p,l,verdict,reason_code,"
        "criteria_ver,target_set_ver,judge_ver,batch,reviewer_a,reviewer_b,adjudicator,judged_at) VALUES\n"
        + ",\n".join(vals) + ";\n"
    )
    fh.write("COMMIT;\n")
print(f"rows={len(vals)}")
