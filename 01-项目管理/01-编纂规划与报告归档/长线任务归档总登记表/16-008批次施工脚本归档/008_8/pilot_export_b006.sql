-- 008-8 T301 扩量批 b006 出批（清完 V-058 锚定层）｜批号 t301-g8-b006-20261207
-- 仅 V-058 锚定 505（NEEDS_COMPLETION，排除已判）。可路由池已尽（b005 吃满），本批不取池。
ATTACH '04-现代研究文献/historical_claims_audit.duckdb' AS au (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);

CREATE TEMP TABLE sel AS
SELECT claim_id, 'V-058' AS stratum, target_uid FROM (
  SELECT s.claim_id, s.target_uid, row_number() OVER (ORDER BY hash(s.claim_id)) rn
  FROM au.slot_assignment s
  JOIN hc.claim c ON c.claim_id=s.claim_id
  WHERE s.target_uid='V-058' AND s.verdict='NEEDS_COMPLETION'
    AND s.claim_id NOT IN (SELECT claim_id FROM g8.slot_assignment_g8)) WHERE rn<=1000;

COPY (
  SELECT sel.claim_id, sel.stratum, sel.target_uid AS v0_vol,
    CAST(NULL AS INT) AS route_vol, CAST(NULL AS DOUBLE) AS route_w,
    c.claim_text, c.claim_type, c.evidence_level, c.status AS claim_status,
    c.time_start, c.time_end, c.date_display, c.wording_gate, c.controversy_id, c.quality_note,
    ce.evidence_id, ce.strength AS ce_strength,
    e.quote, e.quote_lang, e.fact_text, e.anchor, e.confidence AS evidence_confidence, e.evidence_kind,
    r.source_id, r.source_db, r.namespace, r.local_pk, r.text_hash, r.title AS source_title,
    r.author AS source_author, r.source_type, r.first_hand, r.reliability_grade, r.banned_source,
    r.local_path, r.text_column
  FROM sel
  JOIN hc.claim c ON c.claim_id=sel.claim_id
  LEFT JOIN hc.claim_evidence ce ON ce.claim_id=sel.claim_id
  LEFT JOIN hc.evidence e ON e.evidence_id=ce.evidence_id
  LEFT JOIN hc.raw_source r ON r.source_id=e.source_id
  ORDER BY sel.stratum, sel.claim_id, ce.evidence_id
) TO 'script/008_8/claims_g8_b006.json' (FORMAT JSON, ARRAY true);

COPY (
  SELECT target_uid, target_id, level, parent_uid, title, path, topic_tag
  FROM au.target_set WHERE status='active'
    AND (path LIKE '/6/%' OR path LIKE '/11/%' OR path LIKE '/33/%' OR path LIKE '/57/%'
         OR path LIKE '/58/%' OR path LIKE '/59/%' OR path LIKE '/69/%' OR path LIKE '/71/%')
  ORDER BY path
) TO 'script/008_8/targets_g8_pilot.tsv' (FORMAT CSV, HEADER, DELIMITER '\t');

COPY (
  SELECT sel.claim_id, sel.stratum, sel.target_uid AS v0_vol, length(c.claim_text) AS claim_len,
    c.status AS claim_status,
    (c.claim_text LIKE '%「%' OR c.claim_text LIKE '%」%' OR c.claim_text LIKE '%『%' OR c.claim_text LIKE '%』%') AS has_right_angle,
    (SELECT count(*) FROM hc.claim_evidence ce WHERE ce.claim_id=sel.claim_id) AS ev_count,
    (SELECT max(CASE WHEN r.banned_source THEN 1 ELSE 0 END)
       FROM hc.claim_evidence ce JOIN hc.evidence e ON e.evidence_id=ce.evidence_id
       LEFT JOIN hc.raw_source r ON r.source_id=e.source_id
      WHERE ce.claim_id=sel.claim_id) AS any_banned
  FROM sel JOIN hc.claim c ON c.claim_id=sel.claim_id
  ORDER BY sel.stratum, sel.claim_id
) TO 'script/008_8/precheck_g8_b006.tsv' (FORMAT CSV, HEADER, DELIMITER '\t');
