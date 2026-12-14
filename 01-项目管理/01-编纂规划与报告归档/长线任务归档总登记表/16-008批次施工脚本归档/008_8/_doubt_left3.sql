ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
WITH r AS (SELECT doubt_id FROM g8.doubt_review_008_g8),
u AS (SELECT id, coalesce(outline_path,'') p, resolution_status st FROM d.doubts_to_resolve
      WHERE CAST(id AS VARCHAR) NOT IN (SELECT doubt_id FROM r))
SELECT st, count(*) n FROM u
WHERE lower(p) LIKE '%darpa%' OR lower(p) LIKE '%macos%' OR lower(p) LIKE '%mac os%'
   OR lower(p) LIKE '%许可证%' OR lower(p) LIKE '%开源运动%' OR lower(p) LIKE '%传播载体%'
   OR lower(p) LIKE '%隐性遗产%' OR lower(p) LIKE '%usenix%' OR lower(p) LIKE '%unix 共同体%'
   OR lower(p) LIKE '%衍生%与分叉%' OR lower(p) LIKE '%derivative%'
GROUP BY 1 ORDER BY 1;
SELECT id, st, substr(p,1,80) p FROM u
WHERE lower(p) LIKE '%darpa%' OR lower(p) LIKE '%macos%' OR lower(p) LIKE '%mac os%'
   OR lower(p) LIKE '%许可证%' OR lower(p) LIKE '%开源运动%' OR lower(p) LIKE '%传播载体%'
   OR lower(p) LIKE '%隐性遗产%' OR lower(p) LIKE '%usenix%' OR lower(p) LIKE '%unix 共同体%'
   OR lower(p) LIKE '%衍生%与分叉%' OR lower(p) LIKE '%derivative%'
LIMIT 8;
