ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '05-卷册大纲/映射/mapping.duckdb' AS m (READ_ONLY);
SELECT outline_path FROM d.doubts_to_resolve WHERE outline_path LIKE '%第12卷-macos的bsd遗产%' LIMIT 3;
SELECT source_relpath, target_id, status FROM m.mapping WHERE source_relpath LIKE '%第12卷-macos的bsd遗产%' LIMIT 4;
