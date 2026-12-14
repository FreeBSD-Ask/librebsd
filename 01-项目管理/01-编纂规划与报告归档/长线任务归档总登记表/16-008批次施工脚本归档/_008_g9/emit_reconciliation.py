"""把 reconciliation_g9_pilot.tsv（差异行）生成为 source_reconciliation_g9 的 INSERT SQL。

写库前应跑 dbtool audit guard-path；本脚本只生成 SQL，不直接写库。
"""

import csv

BATCH = "t301-g9-pilot-20261206"
CRITERIA_VER = "criteria_v0_20261206"

rows = []
with open("script/_008_g9/reconciliation_g9_pilot.tsv", encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        rows.append(r)


def q(s):
    return "NULL" if s in ("", None) else "'" + str(s).replace("'", "''") + "'"


vals = []
for r in rows:
    vals.append("(" + ",".join([
        q(r["claim_id"]), q(r["evidence_id"]), q(r["source_id"]),
        q(r["locator_kind"]), q(r["quote_hash"]), q(r["source_hash"]),
        q(r["hash_match"]) if r["hash_match"] in ("true", "false", "NULL") else q(""),
        q(r["diff_class"]), r["quote_len"], q(CRITERIA_VER), q(BATCH),
        "current_timestamp",
    ]) + ")")

with open("script/_008_g9/insert_reconciliation_g9_pilot.sql", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("-- 008-9 T303 试点差异行写入（" + str(len(vals)) + " 行）\n")
    fh.write("BEGIN TRANSACTION;\n")
    fh.write(f"DELETE FROM source_reconciliation_g9 WHERE batch='{BATCH}';\n")
    fh.write(
        "INSERT INTO source_reconciliation_g9 "
        "(claim_id,evidence_id,source_id,locator_kind,quote_hash,source_hash,"
        "hash_match,diff_class,quote_len,criteria_ver,batch,checked_at) VALUES\n"
        + ",\n".join(vals) + ";\n"
    )
    fh.write("COMMIT;\n")
print(f"rows={len(vals)}")
