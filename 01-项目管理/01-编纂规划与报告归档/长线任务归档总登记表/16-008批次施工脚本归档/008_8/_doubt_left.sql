ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
-- 未复核的疑点，按 outline_path 是否含 dg8 新卷号
WITH r AS (SELECT doubt_id FROM g8.doubt_review_008_g8),
u AS (SELECT id, coalesce(outline_path,'') p, resolution_status st FROM d.doubts_to_resolve
      WHERE CAST(id AS VARCHAR) NOT IN (SELECT doubt_id FROM r))
SELECT CASE WHEN regexp_matches(p, '第(6|11|33|57|58|59|69|71)卷') THEN 'dg8_vol_path'
            WHEN p LIKE '%第%卷%' THEN 'other_vol_path'
            WHEN p='' THEN 'no_path' ELSE 'non_vol_path' END k,
       st, count(*) n
FROM u GROUP BY 1,2 ORDER BY 1,2;
SELECT count(*) total_unreviewed FROM u;
