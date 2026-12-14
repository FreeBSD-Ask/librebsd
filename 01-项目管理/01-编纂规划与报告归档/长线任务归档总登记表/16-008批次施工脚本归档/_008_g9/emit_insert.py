"""把 scored_g9_pilot.tsv 生成为 slot_assignment_g9 的 INSERT SQL（试点批 t301-g9-pilot-20261206）。

写库前应已跑 dbtool audit guard-path；本脚本只生成 SQL，不直接写库。
"""

import csv

BATCH = "t301-g9-pilot-20261206"
JUDGE_VER = "claimaudit-0.3.0-judge-v1-portpy"
CRITERIA_VER = "criteria_v0_20261206"
TARGET_SET_VER = "target_set_v0_20261206"

rows = []
with open("script/_008_g9/scored_g9_pilot.tsv", encoding="utf-8") as fh:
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

with open("script/_008_g9/insert_g9_pilot.sql", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("-- 008-9 T301 试点写入（40 行）\n")
    fh.write("BEGIN TRANSACTION;\n")
    fh.write("DELETE FROM slot_assignment_g9 WHERE batch='" + BATCH + "';\n")
    fh.write(
        "INSERT INTO slot_assignment_g9 "
        "(claim_id,target_uid,match_score,t,e,a,f,p,l,verdict,reason_code,"
        "criteria_ver,target_set_ver,judge_ver,batch,reviewer_a,reviewer_b,adjudicator,judged_at) VALUES\n"
        + ",\n".join(vals) + ";\n"
    )
    fh.write("COMMIT;\n")
print(f"rows={len(vals)}")
