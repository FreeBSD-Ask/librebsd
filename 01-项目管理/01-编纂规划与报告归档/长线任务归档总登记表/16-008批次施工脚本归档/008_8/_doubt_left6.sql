ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
CREATE TEMP TABLE u AS
SELECT id, coalesce(outline_path,'') p, resolution_status st
FROM d.doubts_to_resolve
WHERE CAST(id AS VARCHAR) NOT IN (SELECT doubt_id FROM g8.doubt_review_008_g8);
CREATE TEMP TABLE m AS
SELECT id, st, p,
  CASE WHEN lower(p) LIKE '%darpa 的资助机制%' THEN 'V-011'
       WHEN lower(p) LIKE '%macos 历史%' THEN 'V-058'
       WHEN p LIKE '%许可证哲学与法律分析%' OR p LIKE '%bsd 许可证、法律与合规%' THEN 'V-059'
       WHEN p LIKE '%开源运动%' THEN 'V-033'
       WHEN p LIKE '%传播载体与公众记忆%' THEN 'V-069'
       WHEN p LIKE '%隐性遗产%' THEN 'V-071'
       WHEN p LIKE '%unix 共同体%' THEN 'V-006'
       WHEN p LIKE '%衍生与分叉%' THEN 'V-057'
       ELSE 'UNMATCHED' END vol FROM u;
SELECT vol, st, count(*) n FROM m GROUP BY 1,2 ORDER BY 1,2;
