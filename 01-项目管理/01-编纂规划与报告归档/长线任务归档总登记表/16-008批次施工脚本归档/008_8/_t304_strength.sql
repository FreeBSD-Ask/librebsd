ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
ATTACH '05-卷册大纲/映射/mapping.duckdb' AS m (READ_ONLY);
CREATE TEMP TABLE sec AS
SELECT node_id, 'V-'||lpad(vol_no,3,'0') vol FROM read_csv('05-卷册大纲/映射/targets.tsv', delim='\t', header=true, all_varchar=true) WHERE level='sec';
CREATE TEMP TABLE mm AS
SELECT regexp_extract(source_relpath, '第[0-9]+章-(.+?)/', 1) chslug, s.vol
FROM m.mapping m JOIN sec s ON s.node_id=m.target_id
WHERE m.target_id IS NOT NULL AND m.target_id<>'' AND regexp_matches(source_relpath, '第[0-9]+章-');
CREATE TEMP TABLE vl AS SELECT chslug, vol, count(*) n FROM mm GROUP BY 1,2;
CREATE TEMP TABLE tot AS SELECT chslug, sum(n) tn FROM vl GROUP BY 1;
CREATE TEMP TABLE best AS SELECT v.chslug, v.vol, v.n, v.n/t.tn share FROM vl v JOIN tot t USING (chslug)
QUALIFY row_number() OVER (PARTITION BY v.chslug ORDER BY v.n DESC)=1;
CREATE TEMP TABLE rr AS
SELECT r.doubt_id, r.target_uid, regexp_extract(t.outline_path, '第[0-9]+章-(.+?)/', 1) chslug
FROM g8.doubt_review_008_g8 r JOIN d.doubts_to_resolve t ON CAST(t.id AS VARCHAR)=r.doubt_id;
SELECT CASE WHEN b.vol IS NULL THEN 'no_mapping'
            WHEN rr.target_uid=b.vol THEN 'agree'
            WHEN b.n>=3 AND b.share>=0.8 THEN 'disagree_decisive'
            ELSE 'disagree_weak' END k, count(*) n
FROM rr LEFT JOIN best b USING (chslug) GROUP BY 1 ORDER BY 1;
SELECT rr.chslug, rr.target_uid mine, b.vol mapping, b.n, round(b.share,2) share, count(*) rows
FROM rr JOIN best b USING (chslug) WHERE rr.target_uid<>b.vol GROUP BY 1,2,3,4,5 ORDER BY share DESC LIMIT 25;
