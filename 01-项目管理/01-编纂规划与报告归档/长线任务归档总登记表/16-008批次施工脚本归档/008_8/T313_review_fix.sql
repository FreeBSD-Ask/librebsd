-- 008-8 T313 复核更正（4 条 QUOTE_ANOMALY）｜批 t313-g8-b001-20261207
-- CL-RM-013268：源文 &quot; vs 引文 " → HTML 实体归一缺口，实为 MATCH（U-07 一致行不入表）→ 删除该差异行
-- CL-RM-494698 / 495988 / 498108：references content 仅著录存根/占位，引文取自未入库全文 → 更正为 LOCATOR_GAP
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8;

BEGIN TRANSACTION;
UPDATE g8.source_reconciliation_g8
  SET diff_class='LOCATOR_GAP'
  WHERE batch='t303-g8-b001-20261207' AND diff_class='QUOTE_ANOMALY'
    AND claim_id IN ('CL-RM-494698','CL-RM-495988','CL-RM-498108');
DELETE FROM g8.source_reconciliation_g8
  WHERE batch='t303-g8-b001-20261207' AND diff_class='QUOTE_ANOMALY'
    AND claim_id='CL-RM-013268';
COMMIT;

SELECT 'after_review' k, diff_class, count(*) n FROM g8.source_reconciliation_g8
WHERE batch='t303-g8-b001-20261207' GROUP BY 1,2 ORDER BY 2;
SELECT 'total' k, count(*) n FROM g8.source_reconciliation_g8 WHERE batch='t303-g8-b001-20261207';
