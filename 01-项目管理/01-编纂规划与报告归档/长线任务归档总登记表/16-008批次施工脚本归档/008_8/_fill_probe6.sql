ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);
CREATE TEMP TABLE t AS
SELECT node_id, 'V'||lpad(vol_no,2,'0')||'.'||ch_no||'.'||split_part(sec_no,'.',1)||'.'||split_part(sec_no,'.',3) subid
FROM read_csv('05-卷册大纲/映射/targets.tsv', delim='\t', header=true, all_varchar=true) WHERE level='subsec';
SELECT t.subid, s.claim_id, c.status, c.evidence_level,
       coalesce(rs.source_db,'') sdb, coalesce(rs.local_pk,'') pk,
       substr(c.claim_text,1,44) txt
FROM g8.slot_assignment_g8 s JOIN t ON t.node_id=s.target_uid JOIN hc.claim c USING (claim_id)
LEFT JOIN hc.claim_evidence ce ON ce.claim_id=s.claim_id
LEFT JOIN hc.evidence e ON e.evidence_id=ce.evidence_id
LEFT JOIN hc.raw_source rs ON rs.source_id=e.source_id
WHERE t.subid LIKE 'V06.%' ORDER BY 1,2;
