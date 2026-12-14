-- 008-8 T301 扩量批 b003 出批（200 条）｜批号 t301-g8-b003-20261207
-- 池路由 160（dg8 词命中 w≥0.60，跨八卷，hash 确定性取前 160）＋ V-058 锚定 40（NEEDS_COMPLETION，hash 取前 40）
-- 排除 pilot 已判 40 条（NOT IN slot_assignment_g8）。dg8 强特征词为试点口径（引擎 VOL_KW 待补）
ATTACH '04-现代研究文献/historical_claims_audit.duckdb' AS au (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);

CREATE TEMP TABLE kw(vol INT, kw VARCHAR, w DOUBLE);
INSERT INTO kw VALUES
 (6,'usenix',0.80),(6,'共同体',0.70),(6,'community',0.60),(6,'教学',0.75),(6,'teaching',0.70),(6,'课程',0.60),(6,'conference',0.50),(6,'会议',0.45),
 (11,'darpa',0.90),(11,'arpa',0.70),(11,'资助',0.80),(11,'funding',0.75),(11,'grant',0.70),(11,'拨款',0.75),(11,'基金',0.60),
 (33,'open source',0.85),(33,'开源',0.80),(33,'osi',0.70),(33,'opensource',0.75),(33,'文化挪用',0.85),(33,'appropriation',0.75),
 (57,'fork',0.80),(57,'分叉',0.85),(57,'衍生',0.70),(57,'derivative',0.75),(57,'分支',0.60),(57,'branch',0.55),
 (58,'macos',0.90),(58,'mac os',0.90),(58,'apple',0.85),(58,'苹果',0.85),(58,'aqua',0.75),(58,'cocoa',0.70),(58,'nextstep',0.75),(58,'darwin',0.65),
 (59,'license',0.80),(59,'许可证',0.80),(59,'许可',0.65),(59,'copyright',0.75),(59,'版权',0.75),(59,'gpl',0.60),(59,'patent',0.70),(59,'专利',0.70),(59,'trademark',0.65),(59,'商标',0.65),(59,'诉讼',0.65),(59,'lawsuit',0.65),
 (69,'cd-rom',0.85),(69,'cdrom',0.85),(69,'光盘',0.80),(69,'杂志',0.70),(69,'magazine',0.70),(69,'daemon',0.75),(69,'mascot',0.70),(69,'吉祥物',0.75),(69,'传播',0.55),
 (71,'legacy',0.80),(71,'遗产',0.80),(71,'隐性',0.85),(71,'invisible',0.75),(71,'不可见',0.75),(71,'影响',0.50),(71,'被遗忘',0.80),(71,'遗忘',0.70);

-- 池路由候选（取每 claim 最强词卷；w≥0.60；排除已判）
CREATE TEMP TABLE pool_cand AS
SELECT p.claim_id, p.kw_vol, p.kw_w FROM (
  SELECT c.claim_id, k.vol AS kw_vol, k.w AS kw_w,
         row_number() OVER (PARTITION BY c.claim_id ORDER BY k.w DESC, k.vol) AS rn
  FROM hc.claim c
  JOIN au.slot_assignment s ON s.claim_id = c.claim_id
  JOIN kw k ON lower(coalesce(c.claim_text,'')) LIKE '%' || k.kw || '%'
  WHERE s.verdict='UNDECIDED'
    AND CAST(split_part(s.claim_id,'-',-1) AS BIGINT)%10=8
    AND c.claim_id NOT IN (SELECT claim_id FROM g8.slot_assignment_g8)
) p WHERE p.rn=1 AND p.kw_w >= 0.60;

-- 分层取前 N（hash 确定性）
CREATE TEMP TABLE sel AS
SELECT claim_id, 'pool' AS stratum, '' AS target_uid FROM (
  SELECT claim_id, row_number() OVER (ORDER BY hash(claim_id)) rn FROM pool_cand) WHERE rn<=160
UNION ALL
SELECT claim_id, 'V-058' AS stratum, target_uid FROM (
  SELECT s.claim_id, s.target_uid, row_number() OVER (ORDER BY hash(s.claim_id)) rn
  FROM au.slot_assignment s
  JOIN hc.claim c ON c.claim_id=s.claim_id
  WHERE s.target_uid='V-058' AND s.verdict='NEEDS_COMPLETION'
    AND s.claim_id NOT IN (SELECT claim_id FROM g8.slot_assignment_g8)) WHERE rn<=40;

COPY (
  SELECT sel.claim_id, sel.stratum, sel.target_uid AS v0_vol,
    COALESCE(pc.kw_vol, CAST(NULL AS INT)) AS route_vol,
    COALESCE(pc.kw_w, CAST(NULL AS DOUBLE)) AS route_w,
    c.claim_text, c.claim_type, c.evidence_level, c.status AS claim_status,
    c.time_start, c.time_end, c.date_display, c.wording_gate, c.controversy_id, c.quality_note,
    ce.evidence_id, ce.strength AS ce_strength,
    e.quote, e.quote_lang, e.fact_text, e.anchor, e.confidence AS evidence_confidence, e.evidence_kind,
    r.source_id, r.source_db, r.namespace, r.local_pk, r.text_hash, r.title AS source_title,
    r.author AS source_author, r.source_type, r.first_hand, r.reliability_grade, r.banned_source,
    r.local_path, r.text_column
  FROM sel
  JOIN hc.claim c ON c.claim_id=sel.claim_id
  LEFT JOIN pool_cand pc ON pc.claim_id=sel.claim_id
  LEFT JOIN hc.claim_evidence ce ON ce.claim_id=sel.claim_id
  LEFT JOIN hc.evidence e ON e.evidence_id=ce.evidence_id
  LEFT JOIN hc.raw_source r ON r.source_id=e.source_id
  ORDER BY sel.stratum, sel.claim_id, ce.evidence_id
) TO 'script/008_8/claims_g8_b003.json' (FORMAT JSON, ARRAY true);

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
) TO 'script/008_8/precheck_g8_b003.tsv' (FORMAT CSV, HEADER, DELIMITER '\t');
