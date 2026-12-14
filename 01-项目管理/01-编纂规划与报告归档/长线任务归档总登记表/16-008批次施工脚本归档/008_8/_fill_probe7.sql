ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);
SELECT coalesce(rs.source_db,'(none)') sdb, c.status, count(DISTINCT s.claim_id) n
FROM g8.slot_assignment_g8 s JOIN hc.claim c USING (claim_id)
LEFT JOIN hc.claim_evidence ce ON ce.claim_id=s.claim_id
LEFT JOIN hc.evidence e ON e.evidence_id=ce.evidence_id
LEFT JOIN hc.raw_source rs ON rs.source_id=e.source_id
WHERE s.target_uid='V-006' GROUP BY 1,2 ORDER BY 3 DESC;
