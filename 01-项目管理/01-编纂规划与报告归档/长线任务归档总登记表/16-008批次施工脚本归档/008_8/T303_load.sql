-- 008-8 T303 对账差异行载入 source_reconciliation_g8｜批 t303-g8-b001-20261207
-- 仅写差异行（LOCATOR_GAP／QUOTE_ANOMALY 等）；MATCH 行按 U-07 只计数不入表
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8;

CREATE TEMP TABLE src AS
SELECT claim_id, evidence_id, source_id, locator_kind,
       nullif(quote_hash,'') AS quote_hash,
       nullif(source_hash,'') AS source_hash,
       CASE lower(hash_match) WHEN 'true' THEN true WHEN 'false' THEN false ELSE NULL END AS hash_match,
       diff_class, CAST(quote_len AS INTEGER) AS quote_len, criteria_ver, batch
FROM read_csv('script/008_8/reconciliation_g8.tsv', delim='\t', header=true, quote='', all_varchar=true);

SELECT 'sel' k, count(*) n, count(DISTINCT claim_id||'|'||evidence_id) d FROM src;

BEGIN TRANSACTION;
DELETE FROM g8.source_reconciliation_g8 WHERE batch='t303-g8-b001-20261207';
INSERT INTO g8.source_reconciliation_g8
  (claim_id,evidence_id,source_id,locator_kind,quote_hash,source_hash,hash_match,diff_class,quote_len,criteria_ver,batch,checked_at)
SELECT claim_id,evidence_id,source_id,locator_kind,quote_hash,source_hash,hash_match,diff_class,quote_len,criteria_ver,batch,current_timestamp
FROM src;
COMMIT;

SELECT 'written' k, count(*) n, count(DISTINCT claim_id||'|'||evidence_id) d FROM g8.source_reconciliation_g8 WHERE batch='t303-g8-b001-20261207';
SELECT diff_class, count(*) n FROM g8.source_reconciliation_g8 WHERE batch='t303-g8-b001-20261207' GROUP BY 1;
