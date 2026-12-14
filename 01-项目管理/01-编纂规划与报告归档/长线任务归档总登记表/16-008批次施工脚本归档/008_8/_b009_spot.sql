ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
SELECT r.doubt_id, r.target_uid, r.verdict, substr(dt.outline_path,1,58) p, substr(replace(dt.doubt_text,chr(10),' '),1,48) t
FROM g8.doubt_review_008_g8 r JOIN d.doubts_to_resolve dt ON CAST(dt.id AS VARCHAR)=r.doubt_id
WHERE r.batch='t302-g8-b003-20261207'
ORDER BY hash(r.doubt_id) LIMIT 10;
SELECT locator_kind, diff_class, count(*) n FROM g8.source_reconciliation_g8 GROUP BY 1,2 ORDER BY 3 DESC;
