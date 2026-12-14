ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
CREATE TEMP TABLE dg AS
SELECT id FROM d.doubts_to_resolve WHERE
   outline_path LIKE '%macos的bsd遗产%' OR outline_path LIKE '%macOS 历史%'
OR outline_path LIKE '%许可证哲学与法律分析%' OR outline_path LIKE '%BSD 许可证、法律与合规%'
OR outline_path LIKE '%开源运动%' OR outline_path LIKE '%传播载体与公众记忆%'
OR outline_path LIKE '%隐性遗产%' OR outline_path LIKE '%UNIX 共同体%'
OR outline_path LIKE '%衍生与分叉%' OR outline_path LIKE '%bsd衍生操作系统%'
OR lower(outline_path) LIKE '%darpa 的资助机制%';
SELECT 'dg8_doubts' k, count(*) n FROM dg;
SELECT 'markers_total' k, count(*) n FROM d.non_doubt_markers;
SELECT 'markers_dg8' k, count(*) n FROM d.non_doubt_markers m WHERE EXISTS (
 SELECT 1 FROM dg WHERE m.outline_path LIKE '%'||'%' ESCAPE '\\'
) AND (
   m.outline_path LIKE '%macos的bsd遗产%' OR m.outline_path LIKE '%macOS 历史%'
OR m.outline_path LIKE '%许可证%' OR m.outline_path LIKE '%开源运动%' OR m.outline_path LIKE '%传播载体%'
OR m.outline_path LIKE '%隐性遗产%' OR m.outline_path LIKE '%UNIX 共同体%' OR m.outline_path LIKE '%分叉%');
SELECT 'archive_total' k, count(*) n FROM d.doubts_archive_20260924;
SELECT 'archive_dg8' k, count(*) n FROM d.doubts_archive_20260924 a WHERE
   a.outline_path LIKE '%macos的bsd遗产%' OR a.outline_path LIKE '%macOS 历史%'
OR a.outline_path LIKE '%许可证%' OR a.outline_path LIKE '%开源运动%' OR a.outline_path LIKE '%传播载体%'
OR a.outline_path LIKE '%隐性遗产%' OR a.outline_path LIKE '%UNIX 共同体%' OR a.outline_path LIKE '%分叉%';
