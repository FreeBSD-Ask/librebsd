ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);
CREATE TEMP TABLE t AS
SELECT node_id, 'V'||lpad(vol_no,2,'0')||'.'||ch_no||'.'||split_part(sec_no,'.',1)||'.'||split_part(sec_no,'.',3) subid
FROM read_csv('05-卷册大纲/映射/targets.tsv', delim='\t', header=true, all_varchar=true) WHERE level='subsec';
SELECT 'qualified_rows' k, count(*) n FROM g8.slot_assignment_g8 WHERE verdict='QUALIFIED'
UNION ALL SELECT 'slot_status_supported', count(*) FROM g8.slot_assignment_g8 s JOIN hc.claim c USING (claim_id) WHERE c.status='supported'
UNION ALL SELECT 'slot_status_any', count(*) FROM g8.slot_assignment_g8;
SELECT c.status, count(*) n FROM g8.slot_assignment_g8 s JOIN hc.claim c USING (claim_id) GROUP BY 1;
