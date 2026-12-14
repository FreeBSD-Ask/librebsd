-- 008-8 T302 疑库归卷 b003：按卷题名归属 dg8 的未复核疑点｜批 t302-g8-b003-20261207
-- 背景：b001 只收 4 个旧 24 卷 slug，b002 只收非卷 open 且强词命中的；
-- 本批补：outline_path 含 dg8 八卷题名（新旧题名变体）且尚未入 doubt_review_008_g8 的全部疑点。
-- 归属判据：只按“卷题名”匹配，不按章节内容里的关键词（如“第29章-darpa的选择”不算 V-011）。
-- 四态：resolved → CLOSE；open → RETAIN；reclassified_*（已转层未解）→ RETAIN 并在 basis 注明。
ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8;

CREATE TEMP TABLE m AS
SELECT id, resolution_status st, outline_path p,
  CASE WHEN lower(outline_path) LIKE '%darpa 的资助机制%' THEN 'V-011'
       WHEN lower(outline_path) LIKE '%macos 历史%' OR outline_path LIKE '%macos的bsd遗产%' THEN 'V-058'
       WHEN outline_path LIKE '%许可证哲学与法律分析%' OR outline_path LIKE '%bsd 许可证、法律与合规%' THEN 'V-059'
       WHEN outline_path LIKE '%开源运动%' THEN 'V-033'
       WHEN outline_path LIKE '%传播载体与公众记忆%' THEN 'V-069'
       WHEN outline_path LIKE '%隐性遗产%' THEN 'V-071'
       WHEN outline_path LIKE '%unix 共同体%' THEN 'V-006'
       WHEN outline_path LIKE '%衍生与分叉%' OR outline_path LIKE '%bsd衍生操作系统%' THEN 'V-057'
       ELSE 'UNMATCHED' END vol
FROM d.doubts_to_resolve
WHERE CAST(id AS VARCHAR) NOT IN (SELECT doubt_id FROM g8.doubt_review_008_g8);

CREATE TEMP TABLE sel AS SELECT * FROM m WHERE vol <> 'UNMATCHED';

SELECT 'sel' k, count(*) n FROM sel;
SELECT vol, st, count(*) n FROM sel GROUP BY 1,2 ORDER BY 1,2;

BEGIN TRANSACTION;
DELETE FROM g8.doubt_review_008_g8 WHERE batch='t302-g8-b003-20261207';
INSERT INTO g8.doubt_review_008_g8(doubt_id, verdict, target_uid, basis, criteria_ver, batch, reviewed_at)
SELECT id,
       CASE st WHEN 'resolved' THEN 'CLOSE'
               WHEN 'open' THEN 'RETAIN'
               ELSE 'RETAIN' END,
       vol,
       'path-slug route（dg8 卷题名）; resolution=' || st ||
         CASE WHEN st NOT IN ('resolved','open') THEN '：转层未解，保留待下游' ELSE '' END,
       'criteria_v0_20261206',
       't302-g8-b003-20261207',
       current_timestamp
FROM sel;
COMMIT;

SELECT 'written' k, count(*) n FROM g8.doubt_review_008_g8 WHERE batch='t302-g8-b003-20261207';
SELECT verdict, count(*) n FROM g8.doubt_review_008_g8 WHERE batch='t302-g8-b003-20261207' GROUP BY 1;
SELECT target_uid, count(*) n FROM g8.doubt_review_008_g8 WHERE batch='t302-g8-b003-20261207' GROUP BY 1 ORDER BY 1;
SELECT 'total_review' k, count(*) n, count(DISTINCT doubt_id) d FROM g8.doubt_review_008_g8;
