# -*- coding: utf-8 -*-
"""只读：查 claim 库中「新 committer／维护者缺口／招募」相关 claim。"""
import duckdb

con = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)
qs = [
    ("committer need", "committer%need% OR need%committer%"),
    ("no new committers", "committer%shortage% OR shortage%committer% OR %new committers%"),
    ("maintainer", "%maintainer%"),
    ("recruit", "%recruit%"),
]
for label, pat in qs:
    print("=" * 15, label)
    rows = con.execute("""
        SELECT claim_id, evidence_level, SUBSTR(claim_text,1,200)
        FROM claim WHERE claim_text ILIKE ?
        ORDER BY claim_id LIMIT 12
    """, [pat]).fetchall()
    for r in rows:
        print(r[0], "|", r[1], "|", r[2].replace("\n", " "))
    print("count=", len(rows))
con.close()