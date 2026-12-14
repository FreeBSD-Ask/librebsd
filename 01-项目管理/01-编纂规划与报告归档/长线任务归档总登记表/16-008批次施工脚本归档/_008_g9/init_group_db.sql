-- 008-9 卷域综合组（domain_group=9）组输出库初始化
-- 批号 g9-b001｜2026-12-06｜FR-011 独立输出库，008-12 单点并回主库
-- 卷域：V09／V19／V40／V45／V67／V70／V72（7 卷，1 905 小节）
BEGIN TRANSACTION;

CREATE TABLE IF NOT EXISTS slot_assignment_g9(
  claim_id VARCHAR NOT NULL,
  target_uid VARCHAR NOT NULL,
  match_score DECIMAL(5,4) NOT NULL,
  t INTEGER NOT NULL,
  e INTEGER NOT NULL,
  a INTEGER NOT NULL,
  f INTEGER NOT NULL,
  p INTEGER NOT NULL,
  l INTEGER NOT NULL,
  verdict VARCHAR NOT NULL,
  reason_code VARCHAR,
  criteria_ver VARCHAR NOT NULL,
  target_set_ver VARCHAR NOT NULL,
  judge_ver VARCHAR NOT NULL,
  batch VARCHAR NOT NULL,
  reviewer_a VARCHAR NOT NULL,
  reviewer_b VARCHAR NOT NULL,
  adjudicator VARCHAR,
  judged_at TIMESTAMP NOT NULL,
  CHECK(match_score BETWEEN 0 AND 1),
  CHECK(t BETWEEN 0 AND 5),
  CHECK(e BETWEEN 0 AND 5),
  CHECK(a BETWEEN 0 AND 5),
  CHECK(f BETWEEN 0 AND 5),
  CHECK(p BETWEEN 0 AND 5),
  CHECK(l BETWEEN 0 AND 5),
  CHECK(verdict IN ('QUALIFIED','NEEDS_EVIDENCE','NEEDS_COMPLETION','UNDECIDED','REJECTED')),
  PRIMARY KEY(claim_id, target_uid, batch)
);

CREATE TABLE IF NOT EXISTS source_reconciliation_g9(
  claim_id VARCHAR NOT NULL,
  evidence_id VARCHAR NOT NULL,
  source_id VARCHAR NOT NULL,
  locator_kind VARCHAR NOT NULL,
  quote_hash VARCHAR,
  source_hash VARCHAR,
  hash_match BOOLEAN,
  diff_class VARCHAR NOT NULL,
  quote_len INTEGER NOT NULL,
  criteria_ver VARCHAR NOT NULL,
  batch VARCHAR NOT NULL,
  checked_at TIMESTAMP NOT NULL,
  CHECK(locator_kind IN ('db_text','db_fulltext','catalog_only','external_pending')),
  CHECK(diff_class IN ('MISSING','HASH_MISMATCH','LOCATOR_GAP','VERSION_DRIFT','QUOTE_ANOMALY')),
  CHECK(quote_len >= 0),
  PRIMARY KEY(claim_id, evidence_id)
);

CREATE TABLE IF NOT EXISTS doubt_claim_link_g9(
  doubt_id VARCHAR NOT NULL,
  claim_id VARCHAR NOT NULL,
  link_basis VARCHAR NOT NULL,
  confidence DECIMAL(4,3) NOT NULL,
  link_ver VARCHAR NOT NULL,
  batch VARCHAR NOT NULL,
  linked_at TIMESTAMP NOT NULL,
  CHECK(link_basis IN ('claim_id','dual_marker_id','keyword_time')),
  CHECK(confidence BETWEEN 0 AND 1),
  PRIMARY KEY(doubt_id, claim_id, link_basis)
);

CREATE TABLE IF NOT EXISTS doubt_review_008_g9(
  doubt_id VARCHAR PRIMARY KEY,
  verdict VARCHAR NOT NULL,
  target_uid VARCHAR,
  basis VARCHAR NOT NULL,
  criteria_ver VARCHAR NOT NULL,
  batch VARCHAR NOT NULL,
  reviewed_at TIMESTAMP NOT NULL,
  CHECK(verdict IN ('RETAIN','PLACE','CLOSE','REJECT'))
);

CREATE TABLE IF NOT EXISTS quarantine_claim_008_g9(
  claim_id VARCHAR PRIMARY KEY,
  row_snapshot VARCHAR NOT NULL,
  reason VARCHAR NOT NULL,
  reason_code VARCHAR NOT NULL,
  batch VARCHAR NOT NULL,
  backup_ref VARCHAR NOT NULL,
  quarantined_at TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_sa_g9_verdict ON slot_assignment_g9(verdict);
CREATE INDEX IF NOT EXISTS idx_sa_g9_target ON slot_assignment_g9(target_uid);
CREATE INDEX IF NOT EXISTS idx_sr_g9_class ON source_reconciliation_g9(diff_class);
CREATE INDEX IF NOT EXISTS idx_dcl_g9_claim ON doubt_claim_link_g9(claim_id);
CREATE INDEX IF NOT EXISTS idx_dr_g9_verdict ON doubt_review_008_g9(verdict);

CREATE TABLE IF NOT EXISTS schema_meta(
  schema_name VARCHAR,
  schema_version VARCHAR,
  built_at TIMESTAMP,
  source_snapshot VARCHAR,
  generator VARCHAR,
  git_commit VARCHAR,
  row_count BIGINT,
  checksum VARCHAR,
  quality_profile VARCHAR,
  notes VARCHAR
);

INSERT INTO schema_meta VALUES (
  'historical_claims_audit_g9',
  '1.0.0',
  now(),
  'historical_claims_audit.duckdb@criteria_v0_20261206',
  'script/_008_g9/init_group_db.sql',
  '',
  0,
  '',
  '008-9',
  '组输出库：slot_assignment_g9／source_reconciliation_g9／doubt_claim_link_g9／doubt_review_008_g9／quarantine_claim_008_g9；008-12 单点并回主库'
);

COMMIT;
