ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
ATTACH '05-卷册大纲/映射/mapping.duckdb' AS m (READ_ONLY);
CREATE TEMP TABLE sec AS
SELECT node_id, 'V-'||lpad(vol_no,3,'0') vol FROM read_csv('05-卷册大纲/映射/targets.tsv', delim='\t', header=true, all_varchar=true) WHERE level='sec';
CREATE TEMP TABLE rev AS
SELECT r.doubt_id, r.target_uid, r.batch, t.outline_path
FROM g8.doubt_review_008_g8 r JOIN d.doubts_to_resolve t ON CAST(t.id AS VARCHAR)=r.doubt_id
WHERE r.batch='t302-g8-b001-20261207';
SELECT count(*) reviewed_b001 FROM rev;
-- 以“卷内相对路径”尾段做 join：mapping.source_relpath 去掉“旧大纲-20261023/第NN卷-xxx/”前缀
CREATE TEMP TABLE mm AS
SELECT source_relpath, split_part(source_relpath,'/',2) oldvol,
       substr(source_relpath, length(split_part(source_relpath,'/',1)) + length(split_part(source_relpath,'/',2)) + 3) relp,
       target_id FROM m.mapping WHERE target_id IS NOT NULL AND target_id<>'';
SELECT count(*) mapping_rows_with_target FROM mm;
-- rev.outline_path 形如 05-卷册大纲/第12卷-xxx/... ；取其卷后相对
CREATE TEMP TABLE rr AS
SELECT doubt_id, target_uid,
  substr(outline_path, length(split_part(outline_path,'/',1)) + length(split_part(outline_path,'/',2)) + 3) relp,
  split_part(outline_path,'/',2) oldvol FROM rev;
SELECT count(*) joinable FROM rr JOIN mm USING (relp);
SELECT oldvol, count(*) n FROM rr GROUP BY 1;
