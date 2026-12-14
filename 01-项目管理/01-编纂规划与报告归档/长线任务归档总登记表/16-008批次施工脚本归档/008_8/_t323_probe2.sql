ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
CREATE TEMP TABLE ttl(kw VARCHAR, vol VARCHAR);
INSERT INTO ttl VALUES
 ('macos的bsd遗产','V-058'),('macOS 历史','V-058'),('许可证哲学与法律分析','V-059'),('BSD 许可证、法律与合规','V-059'),
 ('开源运动','V-033'),('传播载体','V-069'),('隐性遗产','V-071'),('UNIX 共同体','V-006'),('衍生与分叉','V-057'),
 ('bsd衍生操作系统','V-057'),('DARPA 的资助机制','V-011'),('darpa 的资助机制','V-011');
SELECT 'markers_dg8' k, count(*) n FROM d.non_doubt_markers m WHERE EXISTS (SELECT 1 FROM ttl t WHERE m.outline_path LIKE '%'||t.kw||'%');
SELECT 'archive_dg8' k, count(*) n FROM d.doubts_archive_20260924 a WHERE EXISTS (SELECT 1 FROM ttl t WHERE a.outline_path LIKE '%'||t.kw||'%');
SELECT t.vol, count(*) n FROM d.non_doubt_markers m JOIN ttl t ON m.outline_path LIKE '%'||t.kw||'%' GROUP BY 1 ORDER BY 1;
SELECT t.vol, a.resolution_status, count(*) n FROM d.doubts_archive_20260924 a JOIN ttl t ON a.outline_path LIKE '%'||t.kw||'%' GROUP BY 1,2 ORDER BY 1,2;
