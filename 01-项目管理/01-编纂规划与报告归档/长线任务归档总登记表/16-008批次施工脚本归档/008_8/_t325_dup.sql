ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);
WITH duph AS (SELECT quote_hash FROM g8.source_reconciliation_g8 WHERE quote_hash IS NOT NULL GROUP BY 1 HAVING count(*)>1)
SELECT sr.claim_id, sr.evidence_id, sr.quote_len, sr.diff_class, substr(c.claim_text,1,60) claim
FROM g8.source_reconciliation_g8 sr JOIN duph u ON u.quote_hash=sr.quote_hash
LEFT JOIN hc.claim c ON c.claim_id=sr.claim_id ORDER BY sr.claim_id;
SELECT criteria_ver, count(*) n FROM g8.doubt_review_008_g8 GROUP BY 1;
