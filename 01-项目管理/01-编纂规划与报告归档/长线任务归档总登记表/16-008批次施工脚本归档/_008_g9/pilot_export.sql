-- 008-9 T301 试点出批（40 条分层样本）｜批号 t301-g9-pilot-20261206
-- 分层：V-040 已归卷 20 条（NetBSD）＋池切片 %10==9 关键词路由 20 条；按证据等级配额，确定性 hash 取前 n
-- 池路由词表＝dg9 七卷强特征词（V40 netbsd／V45 openbsd／V9 berkeley／V19 unix international／
--   V67 usenix 会议／V70 bsdcon／V72 copyright 专利商标诉讼）
ATTACH '04-现代研究文献/historical_claims_audit.duckdb' AS au (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);

-- dg9 卷强特征词（w 为匹配权重，与 claimaudit judge VOL_KW 同口径）
CREATE TEMP TABLE kw(vol INT, kw VARCHAR, w DOUBLE);
INSERT INTO kw VALUES
 (40,'netbsd',0.90),
 (45,'openbsd',0.90),
 (9,'berkeley',0.80),(9,'伯克利',0.80),
 (19,'unix international',0.75),(19,'osf',0.60),(19,'unix wars',0.80),(19,'unix 战争',0.80),
 (67,'usenix',0.80),(67,'conference',0.55),(67,'会议',0.50),
 (70,'bsdcon',0.85),(70,'bsd conference',0.75),
 (72,'copyright',0.70),(72,'版权',0.70),(72,'patent',0.70),(72,'专利',0.70),
 (72,'trademark',0.70),(72,'商标',0.70),(72,'lawsuit',0.60),(72,'诉讼',0.60);

CREATE TEMP TABLE quota(stratum VARCHAR, lvl VARCHAR, n INTEGER);
INSERT INTO quota VALUES
 ('V-040','L1',4),('V-040','L2',2),('V-040','L3',8),('V-040','L4',5),('V-040','L5',1),
 ('pool', 'L1',3),('pool', 'L2',2),('pool', 'L3',7),('pool', 'L4',8);

-- 池切片候选：命中 dg9 词且达到路由下限 0.60，按 claim 取最强词卷
CREATE TEMP TABLE pool_hit AS
SELECT c.claim_id,
       row_number() OVER (PARTITION BY c.claim_id ORDER BY k.w DESC, k.vol) AS rn,
       k.vol AS kw_vol, k.w AS kw_w
FROM hc.claim c
JOIN au.slot_assignment s ON s.claim_id = c.claim_id
JOIN kw k ON lower(coalesce(c.claim_text,'')) LIKE '%' || k.kw || '%'
WHERE s.verdict='UNDECIDED'
  AND CAST(split_part(s.claim_id,'-',-1) AS BIGINT)%10=9;

CREATE TEMP TABLE pool_cand AS
SELECT p.claim_id, p.kw_vol, p.kw_w
FROM pool_hit p WHERE p.rn=1 AND p.kw_w >= 0.60;

CREATE TEMP TABLE j AS
SELECT s.claim_id, 'V-040' AS stratum, COALESCE(s.target_uid,'') AS target_uid,
       COALESCE(c.evidence_level,'NULL') AS lvl
FROM au.slot_assignment s
JOIN hc.claim c ON c.claim_id=s.claim_id
WHERE s.verdict='NEEDS_COMPLETION' AND s.target_uid='V-040'
UNION ALL
SELECT p.claim_id, 'pool' AS stratum, '' AS target_uid,
       COALESCE(c.evidence_level,'NULL') AS lvl
FROM pool_cand p
JOIN hc.claim c ON c.claim_id=p.claim_id;

CREATE TEMP TABLE ranked AS
SELECT j.*, ROW_NUMBER() OVER (PARTITION BY j.stratum, j.lvl ORDER BY hash(j.claim_id)) AS rn
FROM j;

CREATE TEMP TABLE sel AS
SELECT r.claim_id, r.stratum, r.target_uid, r.lvl
FROM ranked r
JOIN quota q ON q.stratum=r.stratum AND q.lvl=r.lvl AND r.rn<=q.n;

COPY (
  SELECT
    sel.claim_id,
    sel.stratum,
    sel.target_uid AS v0_vol,
    COALESCE(pc.kw_vol, CAST(NULL AS INT)) AS route_vol,
    COALESCE(pc.kw_w, CAST(NULL AS DOUBLE)) AS route_w,
    c.claim_text,
    c.claim_type,
    c.evidence_level,
    c.status AS claim_status,
    c.time_start,
    c.time_end,
    c.date_display,
    c.wording_gate,
    c.controversy_id,
    c.quality_note,
    ce.evidence_id,
    ce.strength AS ce_strength,
    e.quote,
    e.quote_lang,
    e.fact_text,
    e.anchor,
    e.confidence AS evidence_confidence,
    e.evidence_kind,
    r.source_id,
    r.source_db,
    r.namespace,
    r.local_pk,
    r.text_hash,
    r.title AS source_title,
    r.author AS source_author,
    r.source_type,
    r.first_hand,
    r.reliability_grade,
    r.banned_source,
    r.local_path,
    r.text_column
  FROM sel
  JOIN hc.claim c ON c.claim_id=sel.claim_id
  LEFT JOIN pool_cand pc ON pc.claim_id=sel.claim_id
  LEFT JOIN hc.claim_evidence ce ON ce.claim_id=sel.claim_id
  LEFT JOIN hc.evidence e ON e.evidence_id=ce.evidence_id
  LEFT JOIN hc.raw_source r ON r.source_id=e.source_id
  ORDER BY sel.stratum, sel.lvl, sel.claim_id, ce.evidence_id
) TO 'script/_008_g9/claims_g9_pilot.json' (FORMAT JSON, ARRAY true);

COPY (
  SELECT target_uid, target_id, level, parent_uid, title, path, topic_tag
  FROM au.target_set
  WHERE status='active'
    AND (path LIKE '/9/%' OR path LIKE '/19/%' OR path LIKE '/40/%' OR path LIKE '/45/%'
         OR path LIKE '/67/%' OR path LIKE '/70/%' OR path LIKE '/72/%')
  ORDER BY path
) TO 'script/_008_g9/targets_g9_pilot.tsv' (FORMAT CSV, HEADER, DELIMITER '\t');

COPY (
  SELECT sel.claim_id, sel.stratum, sel.lvl,
         length(c.claim_text) AS claim_len,
         c.status AS claim_status,
         (c.claim_text LIKE '%「%' OR c.claim_text LIKE '%」%' OR c.claim_text LIKE '%『%' OR c.claim_text LIKE '%』%') AS has_right_angle,
         (SELECT count(*) FROM hc.claim_evidence ce WHERE ce.claim_id=sel.claim_id) AS ev_count,
         (SELECT max(CASE WHEN r.banned_source THEN 1 ELSE 0 END)
            FROM hc.claim_evidence ce JOIN hc.evidence e ON e.evidence_id=ce.evidence_id
            LEFT JOIN hc.raw_source r ON r.source_id=e.source_id
           WHERE ce.claim_id=sel.claim_id) AS any_banned
  FROM sel
  JOIN hc.claim c ON c.claim_id=sel.claim_id
  ORDER BY sel.stratum, sel.lvl, sel.claim_id
) TO 'script/_008_g9/precheck_g9_pilot.tsv' (FORMAT CSV, HEADER, DELIMITER '\t');
