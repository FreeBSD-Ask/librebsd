ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
CREATE TEMP TABLE u AS
SELECT id, coalesce(outline_path,'') p, resolution_status st
FROM d.doubts_to_resolve
WHERE CAST(id AS VARCHAR) NOT IN (SELECT doubt_id FROM g8.doubt_review_008_g8);
SELECT CASE WHEN p LIKE '%macos的bsd遗产%' THEN 'old12-macos遗产'
            WHEN p LIKE '%bsd衍生操作系统%' THEN 'old13-bsd衍生'
            WHEN p LIKE '%许可证哲学与法律分析%' THEN 'old15-许可证'
            WHEN p LIKE '%开源运动与合规治理%' THEN 'old16-开源合规'
            WHEN p LIKE '%dragonflybsd的历史%' THEN 'old11-dragonfly'
            WHEN p LIKE '%berkeley的岁月%' THEN 'old02-berkeley'
            ELSE 'other' END k, st, count(*) n
FROM u WHERE k<>'other' OR p LIKE '%dragonfly%' OR p LIKE '%berkeley%'
GROUP BY 1,2 ORDER BY 1,2;
