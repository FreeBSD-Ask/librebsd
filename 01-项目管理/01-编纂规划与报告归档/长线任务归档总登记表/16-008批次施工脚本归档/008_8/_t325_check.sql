ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);
ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);
-- 1 行数守恒
SELECT 'slot_total' k, count(*) n FROM g8.slot_assignment_g8
UNION ALL SELECT 'slot_distinct_claim', count(DISTINCT claim_id) FROM g8.slot_assignment_g8
UNION ALL SELECT 'review_total', count(*) FROM g8.doubt_review_008_g8
UNION ALL SELECT 'review_distinct_doubt', count(DISTINCT doubt_id) FROM g8.doubt_review_008_g8
UNION ALL SELECT 'recon_total', count(*) FROM g8.source_reconciliation_g8
UNION ALL SELECT 'recon_distinct_pair', count(DISTINCT claim_id||'|'||evidence_id) FROM g8.source_reconciliation_g8
UNION ALL SELECT 'link_total', count(*) FROM g8.doubt_claim_link_g8
UNION ALL SELECT 'link_distinct_key', count(DISTINCT doubt_id||'|'||claim_id||'|'||link_basis) FROM g8.doubt_claim_link_g8
UNION ALL SELECT 'quarantine_total', count(*) FROM g8.quarantine_claim_008_g8;
-- 2 批聚合
SELECT batch, verdict, count(*) n FROM g8.slot_assignment_g8 GROUP BY 1,2 ORDER BY 1,2;
-- 3 孤儿
SELECT 'slot_claim_missing' k, count(*) n FROM g8.slot_assignment_g8 s
 WHERE NOT EXISTS (SELECT 1 FROM hc.claim c WHERE c.claim_id=s.claim_id)
UNION ALL SELECT 'slot_uid_missing', count(*) FROM g8.slot_assignment_g8 s
 WHERE NOT EXISTS (SELECT 1 FROM read_csv('05-卷册大纲/映射/targets.tsv', delim='\t', header=true, all_varchar=true) t WHERE t.node_id=s.target_uid)
UNION ALL SELECT 'review_doubt_missing', count(*) FROM g8.doubt_review_008_g8 r
 WHERE NOT EXISTS (SELECT 1 FROM d.doubts_to_resolve t WHERE CAST(t.id AS VARCHAR)=r.doubt_id)
UNION ALL SELECT 'recon_claim_not_slot', count(*) FROM g8.source_reconciliation_g8 sr
 WHERE NOT EXISTS (SELECT 1 FROM g8.slot_assignment_g8 s WHERE s.claim_id=sr.claim_id)
UNION ALL SELECT 'link_orphan_claim', count(*) FROM g8.doubt_claim_link_g8 l
 WHERE NOT EXISTS (SELECT 1 FROM hc.claim c WHERE c.claim_id=l.claim_id)
UNION ALL SELECT 'link_orphan_doubt', count(*) FROM g8.doubt_claim_link_g8 l
 WHERE NOT EXISTS (SELECT 1 FROM d.doubts_to_resolve t WHERE CAST(t.id AS VARCHAR)=l.doubt_id);
-- 4 重复哈希
SELECT 'dup_quote_hash' k, count(*) n FROM (
  SELECT quote_hash FROM g8.source_reconciliation_g8 WHERE quote_hash IS NOT NULL GROUP BY 1 HAVING count(*)>1);
SELECT 'dup_claim_quote' k, count(*) n FROM (
  SELECT claim_id, quote_hash FROM g8.source_reconciliation_g8 WHERE quote_hash IS NOT NULL GROUP BY 1,2 HAVING count(*)>1);
-- 5 verdict 枚举
SELECT verdict, count(*) n FROM g8.slot_assignment_g8 GROUP BY 1 ORDER BY 1;
SELECT review_ver, count(*) n FROM g8.doubt_review_008_g8 GROUP BY 1;
