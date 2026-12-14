"""008-5 组库双评位废除：ykla 2026-12-07 令“没有第二人工，废除”。

把本组已落 reviewer_b='machine-pending-human' 的行统一改为 'single-review-20261207'，
留痕单评口径；不改变任何五态结论与评分列。写库前 guard 已 PASS（449 行）。
"""

import duckdb

DB = "04-现代研究文献/historical_claims_audit_g5.duckdb"
TAG = "single-review-20261207"

con = duckdb.connect(DB)
before = con.execute(
    "select count(*) from slot_assignment_g5 where reviewer_b='machine-pending-human'"
).fetchone()[0]
con.execute(
    "update slot_assignment_g5 set reviewer_b=? where reviewer_b='machine-pending-human'",
    [TAG],
)
after = con.execute(
    "select reviewer_b, count(*) from slot_assignment_g5 group by 1 order by 1"
).fetchall()
print({"updated": before, "after": after})
con.close()