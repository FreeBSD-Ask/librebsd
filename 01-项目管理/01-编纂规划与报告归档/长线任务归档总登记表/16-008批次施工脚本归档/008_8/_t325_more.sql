ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
SELECT CASE WHEN target_uid LIKE 'SS-%' THEN 'SS' ELSE target_uid END vol, count(*) n FROM g8.slot_assignment_g8 GROUP BY 1 ORDER BY 1;
SELECT diff_class, count(*) n FROM g8.source_reconciliation_g8 GROUP BY 1;
SELECT reviewer_b, count(*) n FROM g8.slot_assignment_g8 GROUP BY 1;
SELECT * FROM g8.schema_meta;
