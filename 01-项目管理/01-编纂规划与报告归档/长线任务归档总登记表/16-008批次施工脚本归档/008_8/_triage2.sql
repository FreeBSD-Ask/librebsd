ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);
CREATE TEMP TABLE x AS
SELECT DISTINCT s.claim_id, c.evidence_level, coalesce(rs.source_db,'') sdb, coalesce(rs.local_pk,'') pk, c.claim_text
FROM g8.slot_assignment_g8 s JOIN hc.claim c USING (claim_id)
LEFT JOIN hc.claim_evidence ce ON ce.claim_id=s.claim_id
LEFT JOIN hc.evidence e ON e.evidence_id=ce.evidence_id
LEFT JOIN hc.raw_source rs ON rs.source_id=e.source_id
WHERE s.target_uid='V-006' AND c.status='supported';
COPY (SELECT claim_id, evidence_level, sdb, pk, replace(claim_text, chr(10), ' ') txt FROM x ORDER BY claim_id) TO 'script/008_8/triage_v006.tsv' (FORMAT CSV, DELIMITER '\t', HEADER);
