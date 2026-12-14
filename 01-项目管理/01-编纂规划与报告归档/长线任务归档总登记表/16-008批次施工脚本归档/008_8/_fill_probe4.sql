ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);
CREATE TEMP TABLE t AS
SELECT node_id, 'V'||lpad(vol_no,2,'0')||'.'||ch_no||'.'||split_part(sec_no,'.',1)||'.'||split_part(sec_no,'.',3) subid
FROM read_csv('05-卷册大纲/映射/targets.tsv', delim='\t', header=true, all_varchar=true) WHERE level='subsec';
CREATE TEMP TABLE x AS
SELECT s.claim_id, t.subid, c.status, c.evidence_level, coalesce(rs.source_db,'') sdb, coalesce(rs.local_pk,'') pk, coalesce(rs.locator_kind,'') lk
FROM g8.slot_assignment_g8 s
LEFT JOIN t ON t.node_id=s.target_uid
LEFT JOIN hc.claim c USING (claim_id)
LEFT JOIN hc.claim_evidence ce ON ce.claim_id=s.claim_id
LEFT JOIN hc.evidence e ON e.evidence_id=ce.evidence_id
LEFT JOIN hc.raw_source rs ON rs.source_id=e.source_id;
SELECT 'v06_named_subsections_claims' k, count(*) n FROM x WHERE subid LIKE 'V06.%'
UNION ALL SELECT 'vol006_claims', count(*) FROM x WHERE subid IS NULL AND claim_id IN (SELECT s.claim_id FROM g8.slot_assignment_g8 s WHERE s.target_uid='V-006')
UNION ALL SELECT 'mail_sourced', count(*) FROM x WHERE sdb <> '';
SELECT sdb, count(*) n FROM x WHERE sdb<>'' GROUP BY 1 ORDER BY 2 DESC LIMIT 8;
