-- T8b 五表全链影子重建（2026-12-01，v3：stage 复制后重建）
-- 目标：raw_source／claim 补时间模型与词表收敛；evidence 加 CHECK；
--       claim_evidence PK 加 role；五表统一加 FK；保留原列与原值。

-- 0. 五表复制到无约束 stage
CREATE TABLE raw_source_stage_20261201 AS SELECT * FROM raw_source;
CREATE TABLE claim_stage_20261201 AS SELECT * FROM claim;
CREATE TABLE evidence_stage_20261201 AS SELECT * FROM evidence;
CREATE TABLE claim_evidence_stage_20261201 AS SELECT * FROM claim_evidence;
CREATE TABLE source_chapter_stage_20261201 AS SELECT * FROM source_chapter;

-- 1. 删旧五表（依赖表先删）
DROP TABLE claim_evidence;
DROP TABLE evidence;
DROP TABLE source_chapter;
DROP TABLE claim;
DROP TABLE raw_source;

-- 2. raw_source
CREATE TABLE raw_source (
  source_id VARCHAR PRIMARY KEY,
  namespace VARCHAR,
  source_db VARCHAR,
  source_table VARCHAR,
  local_pk VARCHAR,
  content_hash VARCHAR,
  title VARCHAR,
  source_type VARCHAR,
  carrier VARCHAR,
  source_layer BIGINT,
  tier_basis VARCHAR,
  source_date VARCHAR,
  date_precision VARCHAR,
  author VARCHAR,
  author_entity VARCHAR,
  organization VARCHAR,
  org_entity VARCHAR,
  first_hand BOOLEAN,
  contemporary BOOLEAN,
  retrospective BOOLEAN,
  provenance_url VARCHAR,
  provenance_commit VARCHAR,
  provenance_archive VARCHAR,
  acquired_at VARCHAR,
  acquisition_method VARCHAR,
  reliability_grade VARCHAR,
  reliability_rationale VARCHAR,
  banned_source BOOLEAN,
  doubt_flag BOOLEAN,
  legacy_status VARCHAR,
  created_at VARCHAR,
  updated_at VARCHAR,
  locator_kind VARCHAR,
  local_path VARCHAR,
  text_column VARCHAR,
  text_hash VARCHAR,
  revision BIGINT,
  date_start DATE,
  date_end DATE,
  date_certainty VARCHAR,
  date_display VARCHAR
);
INSERT INTO raw_source
SELECT source_id, namespace, source_db, source_table, local_pk, content_hash, title,
       source_type, carrier, source_layer, tier_basis, source_date, date_precision,
       author, author_entity, organization, org_entity,
       CAST(first_hand AS BOOLEAN), CAST(contemporary AS BOOLEAN),
       CAST(retrospective AS BOOLEAN), provenance_url, provenance_commit,
       provenance_archive, acquired_at, acquisition_method, reliability_grade,
       reliability_rationale, CAST(banned_source AS BOOLEAN), CAST(doubt_flag AS BOOLEAN),
       legacy_status, created_at, updated_at, locator_kind, local_path, text_column,
       text_hash, revision,
       CASE
         WHEN source_date IS NULL THEN NULL
         WHEN regexp_matches(source_date, '^[0-9]{4}$') THEN CAST(source_date || '-01-01' AS DATE)
         WHEN regexp_matches(source_date, '^[0-9]{4}-[0-9]{2}$') THEN CAST(source_date || '-01' AS DATE)
         ELSE TRY_CAST(substr(source_date, 1, 10) AS DATE)
       END,
       CASE
         WHEN source_date IS NULL THEN NULL
         WHEN regexp_matches(source_date, '^[0-9]{4}$') THEN CAST(source_date || '-12-31' AS DATE)
         WHEN regexp_matches(source_date, '^[0-9]{4}-[0-9]{2}$') THEN CAST(source_date || '-01' AS DATE)
         ELSE TRY_CAST(substr(source_date, 1, 10) AS DATE)
       END,
       'unknown',
       source_date
FROM raw_source_stage_20261201;

-- 3. claim（claim_type 15→8；L4（索引统计推断）→L4＋inference_method）
CREATE TABLE claim (
  claim_id VARCHAR PRIMARY KEY,
  claim_text VARCHAR,
  claim_type VARCHAR CHECK (claim_type IN
    ('FACT','INTERPRETATION','COMPARISON','CAUSAL_CLAIM','ORIGIN_CLAIM',
     'CONTROVERSY','FIRST_APPEARANCE','MOTIVATION')),
  time_start VARCHAR,
  time_end VARCHAR,
  time_precision VARCHAR,
  evidence_level VARCHAR,
  wording_gate VARCHAR,
  status VARCHAR CHECK (status IN ('supported','rejected')),
  parent_claim_id VARCHAR,
  impact_subtype VARCHAR,
  linked_arrow_id VARCHAR,
  controversy_id VARCHAR,
  created_by VARCHAR,
  reviewed_by VARCHAR,
  created_at VARCHAR,
  updated_at VARCHAR,
  evidence_link_status VARCHAR,
  quality_note VARCHAR,
  date_start DATE,
  date_end DATE,
  date_certainty VARCHAR,
  date_display VARCHAR,
  inference_method VARCHAR,
  FOREIGN KEY (parent_claim_id) REFERENCES claim(claim_id)
);
INSERT INTO claim
SELECT claim_id, claim_text,
       CASE
         WHEN upper(claim_type) IN ('FACT','HISTORICAL_FACT','CLAIM','UNVERIFIED','HIST-INSTANCE','EVENT') THEN 'FACT'
         WHEN upper(claim_type) = 'INTERPRETATION' THEN 'INTERPRETATION'
         WHEN upper(claim_type) = 'COMPARISON' THEN 'COMPARISON'
         WHEN upper(claim_type) IN ('CAUSAL_CLAIM','INFLUENCE_CLAIM') THEN 'CAUSAL_CLAIM'
         WHEN upper(claim_type) = 'ORIGIN_CLAIM' THEN 'ORIGIN_CLAIM'
         WHEN upper(claim_type) = 'CONTROVERSY' THEN 'CONTROVERSY'
         WHEN upper(claim_type) = 'FIRST_APPEARANCE' THEN 'FIRST_APPEARANCE'
         WHEN upper(claim_type) = 'MOTIVATION' THEN 'MOTIVATION'
         ELSE 'FACT'
       END,
       time_start, time_end, time_precision,
       CASE WHEN evidence_level = 'L4（索引统计推断）' THEN 'L4' ELSE evidence_level END,
       wording_gate, status, parent_claim_id, impact_subtype, linked_arrow_id,
       controversy_id, created_by, reviewed_by, created_at, updated_at,
       evidence_link_status, quality_note,
       TRY_CAST(substr(time_start, 1, 10) AS DATE),
       TRY_CAST(substr(time_end, 1, 10) AS DATE),
       'unknown',
       time_start,
       CASE WHEN evidence_level = 'L4（索引统计推断）' THEN 'index_statistics' ELSE NULL END
FROM claim_stage_20261201;

-- 4. evidence（confidence 3.0→1.0；CHECK 0..1）
CREATE TABLE evidence (
  evidence_id VARCHAR PRIMARY KEY,
  source_id VARCHAR,
  anchor VARCHAR,
  quote VARCHAR,
  quote_lang VARCHAR,
  fact_text VARCHAR,
  evidence_kind VARCHAR,
  event_date VARCHAR,
  event_date_precision VARCHAR,
  confidence DOUBLE CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
  extracted_by VARCHAR,
  extraction_review VARCHAR,
  legacy_refs VARCHAR,
  created_at VARCHAR,
  updated_at VARCHAR,
  link_status VARCHAR,
  FOREIGN KEY (source_id) REFERENCES raw_source(source_id)
);
INSERT INTO evidence
SELECT evidence_id, source_id, anchor, quote, quote_lang, fact_text, evidence_kind,
       event_date, event_date_precision,
       CASE WHEN confidence = 3.0 THEN 1.0 ELSE confidence END,
       extracted_by, extraction_review, legacy_refs, created_at, updated_at, link_status
FROM evidence_stage_20261201;

-- 5. claim_evidence（PK 加 role；supports→supporting）
CREATE TABLE claim_evidence (
  id BIGINT,
  claim_id VARCHAR NOT NULL,
  evidence_id VARCHAR NOT NULL,
  role VARCHAR NOT NULL CHECK (role IN ('supporting','unspecified','primary','secondary')),
  strength VARCHAR,
  disposition VARCHAR,
  search_log_ref VARCHAR,
  created_at VARCHAR,
  PRIMARY KEY (claim_id, evidence_id, role),
  FOREIGN KEY (claim_id) REFERENCES claim(claim_id),
  FOREIGN KEY (evidence_id) REFERENCES evidence(evidence_id)
);
INSERT INTO claim_evidence
SELECT id, claim_id, evidence_id,
       CASE WHEN role = 'supports' THEN 'supporting' ELSE role END,
       strength, disposition, search_log_ref, created_at
FROM claim_evidence_stage_20261201;

-- 6. source_chapter（保留 T8a 的 id／PK／UNIQUE／FK）
CREATE TABLE source_chapter (
  id BIGINT PRIMARY KEY,
  source_id VARCHAR NOT NULL,
  vol BIGINT NOT NULL,
  ch BIGINT NOT NULL,
  sec VARCHAR NOT NULL,
  link_type VARCHAR NOT NULL,
  UNIQUE (source_id, vol, ch, sec, link_type),
  FOREIGN KEY (source_id) REFERENCES raw_source(source_id)
);
INSERT INTO source_chapter
SELECT id, source_id, vol, ch, sec, link_type FROM source_chapter_stage_20261201;

-- 7. 删 stage
DROP TABLE claim_evidence_stage_20261201;
DROP TABLE evidence_stage_20261201;
DROP TABLE source_chapter_stage_20261201;
DROP TABLE claim_stage_20261201;
DROP TABLE raw_source_stage_20261201;
