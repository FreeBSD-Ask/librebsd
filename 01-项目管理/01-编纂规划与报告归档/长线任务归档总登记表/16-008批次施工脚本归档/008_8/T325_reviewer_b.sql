ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8;
BEGIN TRANSACTION;
UPDATE g8.slot_assignment_g8
SET reviewer_b='second-human-waived-20261207'
WHERE reviewer_b='machine-pending-human';
COMMIT;
SELECT reviewer_b, count(*) n FROM g8.slot_assignment_g8 GROUP BY 1;
