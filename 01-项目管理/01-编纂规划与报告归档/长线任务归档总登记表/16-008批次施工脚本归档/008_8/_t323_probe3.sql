ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
SELECT marker_type, count(*) n FROM d.non_doubt_markers GROUP BY 1 ORDER BY 2 DESC;
SELECT 'marker_id_in_live' k, count(*) n FROM d.non_doubt_markers m WHERE CAST(m.id AS VARCHAR) IN (SELECT CAST(id AS VARCHAR) FROM d.doubts_to_resolve);
SELECT 'archive_id_in_live' k, count(*) n FROM d.doubts_archive_20260924 a WHERE CAST(a.id AS VARCHAR) IN (SELECT CAST(id AS VARCHAR) FROM d.doubts_to_resolve);
SELECT 'archive_id_in_review' k, count(*) n FROM d.doubts_archive_20260924 a WHERE CAST(a.id AS VARCHAR) IN (SELECT doubt_id FROM g8.doubt_review_008_g8);
SELECT 'marker_id_in_review' k, count(*) n FROM d.non_doubt_markers m WHERE CAST(m.id AS VARCHAR) IN (SELECT doubt_id FROM g8.doubt_review_008_g8);
SELECT 'live_id_in_review' k, count(*) n FROM d.doubts_to_resolve t WHERE CAST(t.id AS VARCHAR) IN (SELECT doubt_id FROM g8.doubt_review_008_g8);
SELECT 'review_id_not_in_live' k, count(*) n FROM g8.doubt_review_008_g8 r WHERE r.doubt_id NOT IN (SELECT CAST(id AS VARCHAR) FROM d.doubts_to_resolve);
