ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
WITH r AS (SELECT doubt_id FROM g8.doubt_review_008_g8),
u AS (SELECT id, outline_path p, resolution_status st, substr(doubt_text,1,70) t FROM d.doubts_to_resolve
      WHERE CAST(id AS VARCHAR) NOT IN (SELECT doubt_id FROM r)
        AND regexp_matches(coalesce(outline_path,''), '第(6|11|33|57|58|59|69|71)卷'))
SELECT st, p, count(*) n FROM u GROUP BY 1,2 ORDER BY 1,2 LIMIT 20;
SELECT id, st, substr(p,1,60) p, t FROM u WHERE st<>'resolved' LIMIT 6;
