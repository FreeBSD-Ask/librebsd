ATTACH '05-卷册大纲/映射/mapping.duckdb' AS m (READ_ONLY);
CREATE TEMP TABLE sec AS
SELECT node_id, 'V-'||lpad(vol_no,3,'0') vol FROM read_csv('05-卷册大纲/映射/targets.tsv', delim='\t', header=true, all_varchar=true) WHERE level='sec';
SELECT split_part(m.source_relpath,'/',2) oldvol, s.vol, count(*) n
FROM m.mapping m JOIN sec s ON s.node_id=m.target_id
WHERE split_part(m.source_relpath,'/',2) LIKE '%macos%' OR split_part(m.source_relpath,'/',2) LIKE '%衍生%'
   OR split_part(m.source_relpath,'/',2) LIKE '%许可%' OR split_part(m.source_relpath,'/',2) LIKE '%开源%'
   OR split_part(m.source_relpath,'/',2) LIKE '%传播%' OR split_part(m.source_relpath,'/',2) LIKE '%隐性%'
   OR split_part(m.source_relpath,'/',2) LIKE '%共同体%' OR split_part(m.source_relpath,'/',2) LIKE '%沉默%'
GROUP BY 1,2 ORDER BY 1,3 DESC;
