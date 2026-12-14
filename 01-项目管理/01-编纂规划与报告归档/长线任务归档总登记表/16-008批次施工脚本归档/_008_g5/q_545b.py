# -*- coding: utf-8 -*-
"""只读：查 claim 库中 commit bit / new developers / 新人 相关 claim。"""
import duckdb

con = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)
for label, pat in [
    ("commit bit", "%commit bit%"),
    ("new developers", "%new developers%"),
    ("new contributors", "%new contributors%"),
    ("fresh blood", "%fresh blood%"),
    ("core team", "%core team%"),
]:
    print("=" * 15, label)
    rows = con.execute("""
        SELECT claim_id, evidence_level, SUBSTR(claim_text,1,220)
        FROM claim WHERE claim_text ILIKE ?
        ORDER BY claim_id LIMIT 10
    """, [pat]).fetchall()
    for r in rows:
        print(r[0], "|", r[1], "|", r[2].replace("\n", " "))
    print("count=", len(rows))
con.close()