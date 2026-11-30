-- T8 影子迁移：证据链三表 FK 重建（2026-12-01）
-- 适用：historical_claims 影子副本；raw_source／claim 已有 PK。
-- 结果：evidence.source_id→raw_source；claim_evidence.claim_id/evidence_id→claim/evidence；
--       source_chapter.source_id→raw_source；source_chapter 补 id PK＋自然键 UNIQUE。

-- 1. evidence 58 条无源行：入 quarantine，标记 source_missing，source_id 置 NULL
CREATE TABLE quarantine_evidence_source_missing_20261201 AS
SELECT * FROM evidence e
WHERE NOT EXISTS (SELECT 1 FROM raw_source r WHERE r.source_id = e.source_id);

UPDATE evidence SET link_status = 'source_missing'
WHERE NOT EXISTS (SELECT 1 FROM raw_source r WHERE r.source_id = evidence.source_id);
UPDATE evidence SET source_id = NULL
WHERE NOT EXISTS (SELECT 1 FROM raw_source r WHERE r.source_id = evidence.source_id);

-- 2. source_chapter 227 条无源行：入 quarantine 后删除
CREATE TABLE quarantine_source_chapter_orphan_20261201 AS
SELECT * FROM source_chapter s
WHERE NOT EXISTS (SELECT 1 FROM raw_source r WHERE r.source_id = s.source_id);
DELETE FROM source_chapter
WHERE NOT EXISTS (SELECT 1 FROM raw_source r WHERE r.source_id = source_chapter.source_id);

-- 3. source_chapter 空 sec 补空串，空 id 补高位序号（保留原 id）
UPDATE source_chapter SET sec = '' WHERE sec IS NULL;

-- 4. evidence 重建（PK＋FK）
CREATE TABLE evidence_new (
  evidence_id VARCHAR PRIMARY KEY,
  source_id VARCHAR,
  anchor VARCHAR,
  quote VARCHAR,
  quote_lang VARCHAR,
  fact_text VARCHAR,
  evidence_kind VARCHAR,
  event_date VARCHAR,
  event_date_precision VARCHAR,
  confidence DOUBLE,
  extracted_by VARCHAR,
  extraction_review VARCHAR,
  legacy_refs VARCHAR,
  created_at VARCHAR,
  updated_at VARCHAR,
  link_status VARCHAR,
  FOREIGN KEY (source_id) REFERENCES raw_source(source_id)
);
INSERT INTO evidence_new
SELECT evidence_id, source_id, anchor, quote, quote_lang, fact_text, evidence_kind,
       event_date, event_date_precision, confidence, extracted_by, extraction_review,
       legacy_refs, created_at, updated_at, link_status
FROM evidence;
DROP TABLE evidence;
ALTER TABLE evidence_new RENAME TO evidence;

-- 5. claim_evidence 重建（PK＋双 FK）
CREATE TABLE claim_evidence_new (
  id BIGINT,
  claim_id VARCHAR NOT NULL,
  evidence_id VARCHAR NOT NULL,
  role VARCHAR,
  strength VARCHAR,
  disposition VARCHAR,
  search_log_ref VARCHAR,
  created_at VARCHAR,
  PRIMARY KEY (claim_id, evidence_id),
  FOREIGN KEY (claim_id) REFERENCES claim(claim_id),
  FOREIGN KEY (evidence_id) REFERENCES evidence(evidence_id)
);
INSERT INTO claim_evidence_new
SELECT id, claim_id, evidence_id, role, strength, disposition, search_log_ref, created_at
FROM claim_evidence;
DROP TABLE claim_evidence;
ALTER TABLE claim_evidence_new RENAME TO claim_evidence;

-- 6. source_chapter 重建（id PK＋自然键 UNIQUE＋FK）
CREATE TABLE source_chapter_new (
  id BIGINT PRIMARY KEY,
  source_id VARCHAR NOT NULL,
  vol BIGINT NOT NULL,
  ch BIGINT NOT NULL,
  sec VARCHAR NOT NULL,
  link_type VARCHAR NOT NULL,
  UNIQUE (source_id, vol, ch, sec, link_type),
  FOREIGN KEY (source_id) REFERENCES raw_source(source_id)
);
INSERT INTO source_chapter_new
SELECT COALESCE(id, 1000000000 + row_number() OVER ()) AS id,
       source_id, vol, ch, sec, link_type
FROM source_chapter;
DROP TABLE source_chapter;
ALTER TABLE source_chapter_new RENAME TO source_chapter;
