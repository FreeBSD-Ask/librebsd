ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
CREATE TEMP TABLE ttl(kw VARCHAR, vol VARCHAR);
INSERT INTO ttl VALUES
 ('macos的bsd遗产','V-058'),('macOS 历史','V-058'),('许可证','V-059'),
 ('开源运动','V-033'),('传播载体','V-069'),('隐性遗产','V-071'),('UNIX 共同体','V-006'),('分叉','V-057'),
 ('darpa 的资助机制','V-011'),('DARPA 的资助机制','V-011');
SELECT m.marker_type, r.verdict, count(*) n
FROM d.non_doubt_markers m JOIN g8.doubt_review_008_g8 r ON r.doubt_id=CAST(m.id AS VARCHAR)
WHERE EXISTS (SELECT 1 FROM ttl t WHERE m.outline_path LIKE '%'||t.kw||'%')
GROUP BY 1,2 ORDER BY 1,2;
SELECT m.id, m.marker_type, r.verdict, r.target_uid, substr(m.marker_text,1,50) t
FROM d.non_doubt_markers m JOIN g8.doubt_review_008_g8 r ON r.doubt_id=CAST(m.id AS VARCHAR)
WHERE EXISTS (SELECT 1 FROM ttl t WHERE m.outline_path LIKE '%'||t.kw||'%') LIMIT 10;
