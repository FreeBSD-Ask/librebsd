-- 008-5 T301 候选池试点出批：UNDECIDED 切片 %10==5，命中 dg5 强特征词，确定性取前 200 条
ATTACH '04-现代研究文献/historical_claims_audit.duckdb' AS au (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);

CREATE TEMP TABLE kw(vol INT, kw VARCHAR, w DOUBLE);
INSERT INTO kw VALUES
 (1,'图灵机',0.85),(1,'可计算性',0.80),(1,'巴贝奇',0.85),(1,'差分机',0.85),
 (1,'哥德尔',0.80),(1,'希尔伯特',0.75),(1,'丘奇',0.75),(1,'香农',0.75),
 (1,'算盘',0.70),(1,'继电器',0.65),(1,'晶体管',0.60),
 (4,'ritchie',0.85),(4,'thompson',0.85),(4,'kernighan',0.85),(4,'mckusick',0.80),
 (4,'bill joy',0.80),(4,'汤普森',0.80),(4,'里奇',0.80),(4,'柯尼汉',0.80),(4,'人物志',0.55),
 (13,'csrg',0.95),(13,'4.1bsd',0.85),(13,'4.2bsd',0.90),(13,'4.3bsd',0.90),
 (13,'berkeley',0.70),(13,'伯克利',0.70),(13,'socket',0.65),
 (25,'4.4bsd-lite2',0.95),(25,'lite2',0.90),(25,'伯克利谢幕',0.85),(25,'4.4bsd',0.70),(25,'csrg',0.65),
 (35,'归名',0.85),(35,'技术归名',0.90),(35,'命名归属',0.80),(35,'attribution',0.75),(35,'冠名',0.70),
 (50,'dragonfly',0.80),(50,'dillon',0.85),(50,'dfly',0.80),
 (65,'治理',0.70),(65,'governance',0.80),(65,'制度比较',0.85),(65,'理事会',0.60),(65,'章程',0.60),(65,'决策链',0.65),
 (68,'google summer of code',0.90),(68,'gsoc',0.90),(68,'编程之夏',0.90),(68,'summer of code',0.85);

CREATE TEMP TABLE pool_hit AS
SELECT c.claim_id,
       row_number() OVER (PARTITION BY c.claim_id ORDER BY k.w DESC, k.vol) AS rn,
       k.vol AS kw_vol, k.w AS kw_w
FROM hc.claim c
JOIN au.slot_assignment s ON s.claim_id = c.claim_id
JOIN kw k ON lower(coalesce(c.claim_text,'')) LIKE '%' || k.kw || '%'
WHERE s.verdict='UNDECIDED'
  AND CAST(split_part(s.claim_id,'-',-1) AS BIGINT)%10=5;

CREATE TEMP TABLE pool_cand AS
SELECT p.claim_id, p.kw_vol, p.kw_w
FROM pool_hit p WHERE p.rn=1 AND p.kw_w >= 0.60;

CREATE TEMP TABLE cand AS
SELECT claim_id, kw_vol, kw_w FROM (
  SELECT claim_id, kw_vol, kw_w FROM pool_cand ORDER BY hash(claim_id) LIMIT 200
);

COPY (
  SELECT
    s.claim_id, 'pool' AS stratum, '' AS v0_vol,
    s.kw_vol AS route_vol, s.kw_w AS route_w,
    c.claim_text, c.claim_type, c.evidence_level, c.status AS claim_status,
    c.time_start, c.time_end, c.date_display, c.wording_gate, c.controversy_id, c.quality_note,
    ce.evidence_id, ce.strength AS ce_strength,
    e.quote, e.quote_lang, e.fact_text, e.anchor, e.confidence AS evidence_confidence, e.evidence_kind,
    r.source_id, r.source_db, r.namespace, r.local_pk, r.text_hash,
    r.title AS source_title, r.author AS source_author, r.source_type, r.first_hand,
    r.reliability_grade, r.banned_source, r.local_path, r.text_column
  FROM cand s
  JOIN hc.claim c ON c.claim_id=s.claim_id
  LEFT JOIN hc.claim_evidence ce ON ce.claim_id=s.claim_id
  LEFT JOIN hc.evidence e ON e.evidence_id=ce.evidence_id
  LEFT JOIN hc.raw_source r ON r.source_id=e.source_id
  ORDER BY s.claim_id, ce.evidence_id
) TO 'script/_008_g5/claims_g5_pool.json' (FORMAT JSON, ARRAY true);

COPY (
  SELECT target_uid, target_id, level, parent_uid, title, path, topic_tag
  FROM au.target_set
  WHERE status='active'
    AND (path LIKE '/1/%' OR path LIKE '/4/%' OR path LIKE '/13/%' OR path LIKE '/25/%'
      OR path LIKE '/35/%' OR path LIKE '/50/%' OR path LIKE '/65/%' OR path LIKE '/68/%')
  ORDER BY path
) TO 'script/_008_g5/targets_g5_pool.tsv' (FORMAT CSV, HEADER, DELIMITER '\t');
