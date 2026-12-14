# -*- coding: utf-8 -*-
"""只读：查 claim 库中含 gone on / past GSoC / funnel 的 claim，以及 ref 10112 相关。"""
import duckdb

con = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)
print("=== claim_text ILIKE gone on / past GSoC ===")
for r in con.execute("""
SELECT claim_id, evidence_level, SUBSTR(claim_text,1,260)
FROM claim
WHERE claim_text ILIKE '%gone on%' OR claim_text ILIKE '%past GSoC%'
   OR claim_text ILIKE '%become FreeBSD developers%' OR claim_text ILIKE '%有效通道%'
ORDER BY claim_id
""").fetchall():
    print(r[0], "|", r[1], "|", r[2].replace("\n", " "))

print()
print("=== evidence.source_id LIKE '%10112%' ===")
for r in con.execute("""
SELECT e.evidence_id, e.source_id, e.anchor, SUBSTR(e.quote,1,300), ce.claim_id
FROM evidence e LEFT JOIN claim_evidence ce ON ce.evidence_id=e.evidence_id
WHERE e.source_id LIKE '%10112%'
ORDER BY e.evidence_id
""").fetchall():
    print(r)

print()
print("=== raw_source 中含 freebsd.org/projects/summerofcode 的源 ===")
for r in con.execute("""
SELECT source_id, source_type, title, provenance_url FROM raw_source
WHERE provenance_url ILIKE '%summerofcode%' OR provenance_url ILIKE '%/projects/summer%'
ORDER BY source_id
""").fetchall():
    print(r)
con.close()
