# -*- coding: utf-8 -*-
"""只读：检索 GSoC 转化率/committer 相关 claim。"""
import duckdb

con = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)

print("=== 含 GSoC/Summer of Code 且含 committer/commit bit/developer 的 claim ===")
rows = con.execute("""
SELECT claim_id, evidence_level, SUBSTR(claim_text,1,300)
FROM claim
WHERE (claim_text ILIKE '%GSoC%' OR claim_text ILIKE '%Summer of Code%')
  AND (claim_text ILIKE '%committer%' OR claim_text ILIKE '%commit bit%'
       OR claim_text ILIKE '%developer%' OR claim_text ILIKE '%提交者%')
ORDER BY claim_id
""").fetchall()
for r in rows:
    print(r[0], "|", r[1], "|", r[2].replace("\n", " "))
print("count=", len(rows))
