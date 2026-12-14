ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
CREATE TEMP TABLE t AS
SELECT node_id, 'V'||lpad(vol_no,2,'0')||'.'||ch_no||'.'||split_part(sec_no,'.',1)||'.'||split_part(sec_no,'.',2) subid
FROM read_csv('05-卷册大纲/映射/targets.tsv', delim='\t', header=true, all_varchar=true) WHERE level='subsec';
SELECT t.subid, count(*) n FROM g8.slot_assignment_g8 s JOIN t ON t.node_id=s.target_uid
WHERE t.subid LIKE 'V06.%' GROUP BY 1 ORDER BY 2 DESC;
