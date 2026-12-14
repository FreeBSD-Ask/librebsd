ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);
SELECT DISTINCT c.claim_id, rs.source_db, rs.local_pk, c.evidence_level, substr(c.claim_text,1,50) txt
FROM g8.slot_assignment_g8 s
JOIN hc.claim c USING (claim_id)
JOIN hc.claim_evidence ce ON ce.claim_id=c.claim_id
JOIN hc.evidence e ON e.evidence_id=ce.evidence_id
JOIN hc.raw_source rs ON rs.source_id=e.source_id
WHERE s.target_uid='V-006' AND rs.source_db='usenet_mail' AND c.status='supported'
ORDER BY c.claim_id LIMIT 25;
