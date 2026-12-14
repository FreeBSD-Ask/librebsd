ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
CREATE TEMP TABLE ttl(kw VARCHAR, vol VARCHAR);
INSERT INTO ttl VALUES
 ('macos的bsd遗产','V-058'),('macOS 历史','V-058'),('许可证哲学与法律分析','V-059'),('BSD 许可证、法律与合规','V-059'),
 ('开源运动','V-033'),('传播载体','V-069'),('隐性遗产','V-071'),('UNIX 共同体','V-006'),('衍生与分叉','V-057'),
 ('bsd衍生操作系统','V-057'),('darpa 的资助机制','V-011'),('DARPA 的资助机制','V-011');
CREATE TEMP TABLE dm AS SELECT m.id, m.marker_type, m.outline_path FROM d.non_doubt_markers m
 WHERE EXISTS (SELECT 1 FROM ttl t WHERE m.outline_path LIKE '%'||t.kw||'%');
SELECT 'markers_dg8' k, count(*) n FROM dm;
SELECT 'in_live' k, count(*) n FROM dm WHERE id IN (SELECT CAST(id AS VARCHAR) FROM d.doubts_to_resolve);
SELECT 'in_archive' k, count(*) n FROM dm WHERE id IN (SELECT CAST(id AS VARCHAR) FROM d.doubts_archive_20260924);
SELECT t.resolution_status, count(*) n FROM dm JOIN d.doubts_to_resolve t ON CAST(t.id AS VARCHAR)=dm.id GROUP BY 1;
SELECT marker_type, count(*) n FROM dm GROUP BY 1;
