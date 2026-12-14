ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
WITH r AS (SELECT doubt_id FROM g8.doubt_review_008_g8),
u AS (SELECT id, coalesce(outline_path,'') p, resolution_status st FROM d.doubts_to_resolve
      WHERE CAST(id AS VARCHAR) NOT IN (SELECT doubt_id FROM r)),
m AS (SELECT id, st, p,
  CASE WHEN lower(p) LIKE '%darpa%' THEN 'V-011'
       WHEN lower(p) LIKE '%macos%' OR lower(p) LIKE '%mac os%' THEN 'V-058'
       WHEN p LIKE '%许可证%' THEN 'V-059'
       WHEN p LIKE '%开源运动%' THEN 'V-033'
       WHEN p LIKE '%传播载体%' THEN 'V-069'
       WHEN p LIKE '%隐性遗产%' THEN 'V-071'
       WHEN p LIKE '%usenix%' OR p LIKE '%unix 共同体%' THEN 'V-006'
       WHEN p LIKE '%衍生%分叉%' THEN 'V-057'
       ELSE 'UNMATCHED' END vol
FROM u)
SELECT vol, st, count(*) n FROM m WHERE vol<>'UNMATCHED' GROUP BY 1,2 ORDER BY 1,2;
SELECT 'unmatched' k, count(*) n FROM m WHERE vol='UNMATCHED';
