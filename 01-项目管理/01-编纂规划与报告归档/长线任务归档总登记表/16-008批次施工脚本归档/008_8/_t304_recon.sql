ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
ATTACH '05-卷册大纲/映射/mapping.duckdb' AS m (READ_ONLY);
CREATE TEMP TABLE sec AS
SELECT node_id, 'V-'||lpad(vol_no,3,'0') vol FROM read_csv('05-卷册大纲/映射/targets.tsv', delim='\t', header=true, all_varchar=true) WHERE level='sec';
CREATE TEMP TABLE mm AS
SELECT regexp_extract(source_relpath, '第[0-9]+章-(.+?)/', 1) chslug, s.vol
FROM m.mapping m JOIN sec s ON s.node_id=m.target_id
WHERE m.target_id IS NOT NULL AND m.target_id<>'' AND regexp_matches(source_relpath, '第[0-9]+章-');
CREATE TEMP TABLE rr AS
SELECT r.doubt_id, r.target_uid, regexp_extract(t.outline_path, '第[0-9]+章-(.+?)/', 1) chslug
FROM g8.doubt_review_008_g8 r JOIN d.doubts_to_resolve t ON CAST(t.id AS VARCHAR)=r.doubt_id;
SELECT 'reviewed' k, count(*) n FROM rr;
SELECT 'with_chslug' k, count(*) n FROM rr WHERE chslug<>'';
CREATE TEMP TABLE vl AS
SELECT chslug, vol, count(*) n FROM mm GROUP BY 1,2;
CREATE TEMP TABLE best AS
SELECT chslug, arg_max(vol, n) vol FROM vl GROUP BY 1;
SELECT 'joinable' k, count(*) n FROM rr JOIN best USING (chslug);
SELECT 'agree' k, count(*) n FROM rr JOIN best USING (chslug) WHERE rr.target_uid=best.vol;
SELECT 'disagree' k, count(*) n FROM rr JOIN best USING (chslug) WHERE rr.target_uid<>best.vol;
SELECT rr.target_uid mine, b.vol mapping, count(*) n FROM rr JOIN best b USING (chslug) WHERE rr.target_uid<>b.vol GROUP BY 1,2 ORDER BY 3 DESC LIMIT 20;
