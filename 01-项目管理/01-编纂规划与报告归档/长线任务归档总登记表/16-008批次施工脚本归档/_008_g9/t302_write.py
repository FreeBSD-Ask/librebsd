"""008-9 T302 单评四态写入（v0 规则，2026-12-07 ykla 废除第二人工后）。

输入：t302_candidates_g9.tsv（391 候选，旧卷先验＋文本证据）＋ doubts_to_resolve 状态。
四态规则（单评、可复算，明确记为机器单评 v0，ykla 可覆盖）：
  - resolution_status='open'                         → RETAIN（仍开放，保留）
  - resolution_status='resolved' 且 outline_revision_applied 非空 → PLACE（已落位）
  - resolution_status='resolved' 且未应用修订          → CLOSE（已解决、无需改纲）
  - resolution_status LIKE 'reclassified_%'           → REJECT（已改判，不属疑点）
target_uid：PLACE／RETAIN 填候选 target_uid（落位必填；RETAIN 也记录宿主）；
CLOSE／REJECT 留空。basis 记“规则＋候选分”。
输出：insert_doubt_review_g9.sql；写库前后各跑 guard-path。
"""

import csv
import duckdb

BASE = "script/_008_g9"
GROUP_DB = "04-现代研究文献/historical_claims_audit_g9.duckdb"
DOUBT_DB = "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"
BATCH = "t302-g9-20261207"
CRITERIA_VER = "criteria_v0_20261206"


def verdict_of(status, applied):
    if status == "open":
        return "RETAIN", "open-keep"
    if status == "resolved":
        return ("PLACE", "resolved-applied") if applied else ("CLOSE", "resolved-no-outline-change")
    if status and status.startswith("reclassified_"):
        return "REJECT", status
    return "REJECT", "unknown-status"


def main():
    cand = list(csv.DictReader(open(f"{BASE}/t302_candidates_g9.tsv", encoding="utf-8"), delimiter="\t"))
    cand = [c for c in cand if c["verdict"] == "CANDIDATE"]
    con = duckdb.connect(DOUBT_DB, read_only=True)
    rows = con.execute(
        "SELECT id, resolution_status, coalesce(outline_revision_applied,'') FROM doubts_to_resolve"
    ).fetchall()
    con.close()
    meta = {r[0]: (r[1], r[2].strip() != "") for r in rows}

    def q(s):
        return "NULL" if s in ("", None) else "'" + str(s).replace("'", "''") + "'"

    vals = []
    tally = {}
    for c in cand:
        did = c["doubt_id"]
        status, applied = meta.get(did, ("", False))
        verdict, rule = verdict_of(status, applied)
        target = c["target_uid"] if verdict in ("PLACE", "RETAIN") else ""
        if verdict == "PLACE" and not target:
            verdict, rule = "RETAIN", "place-without-target"
        basis = f"single-review-v0:{rule};score={c['top_score']};old_vol={c['old_vol'] or 'none'}"
        vals.append("(" + ",".join([
            q(did), q(verdict), q(target), q(basis), q(CRITERIA_VER), q(BATCH), "current_timestamp",
        ]) + ")")
        tally[verdict] = tally.get(verdict, 0) + 1

    with open(f"{BASE}/insert_doubt_review_g9.sql", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"-- 008-9 T302 单评四态写入（{len(vals)} 行）\n")
        fh.write("BEGIN TRANSACTION;\n")
        fh.write(f"DELETE FROM doubt_review_008_g9 WHERE batch='{BATCH}';\n")
        fh.write(
            "INSERT OR REPLACE INTO doubt_review_008_g9 "
            "(doubt_id,verdict,target_uid,basis,criteria_ver,batch,reviewed_at) VALUES\n"
            + ",\n".join(vals) + ";\n"
        )
        fh.write("COMMIT;\n")
    print("rows", len(vals), "tally", tally)


if __name__ == "__main__":
    main()