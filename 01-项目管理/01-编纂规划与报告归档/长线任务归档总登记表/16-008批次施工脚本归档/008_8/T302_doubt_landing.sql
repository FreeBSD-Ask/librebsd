-- 008-8 T302 疑库归卷（旧 24 卷→dg8 新卷主题映射）｜批 t302-g8-b001-20261207
-- 映射（卷主题对应，旧 18 卷→新 75 卷，取主导新卷；跨卷部分留 008-12 复平衡）：
--   第12卷-macos的bsd遗产 → V-058；第13卷-bsd衍生操作系统 → V-057
--   第15卷-许可证哲学与法律分析 → V-059；第16卷-开源运动与合规治理 → V-033
-- 四态：resolution_status='resolved' → CLOSE（疑点已解决）；本批 4 旧卷 309 条全 resolved
ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8;

CREATE TEMP TABLE oldmap(oldslug VARCHAR, newvol INT, uid VARCHAR);
INSERT INTO oldmap VALUES
 ('第12卷-macos的bsd遗产', 58, 'V-058'),
 ('第13卷-bsd衍生操作系统', 57, 'V-057'),
 ('第15卷-许可证哲学与法律分析', 59, 'V-059'),
 ('第16卷-开源运动与合规治理', 33, 'V-033');

CREATE TEMP TABLE sel AS
SELECT dt.id AS doubt_id, dt.resolution_status, m.newvol, m.uid
FROM d.doubts_to_resolve dt
JOIN oldmap m ON dt.outline_path LIKE '%' || m.oldslug || '%';

SELECT 'sel_total' k, count(*) n FROM sel;
SELECT newvol, resolution_status, count(*) n FROM sel GROUP BY 1,2 ORDER BY 1,2;

-- 归卷写入（幂等：按 batch 先删）
BEGIN TRANSACTION;
DELETE FROM g8.doubt_review_008_g8 WHERE batch='t302-g8-b001-20261207';
INSERT INTO g8.doubt_review_008_g8(doubt_id, verdict, target_uid, basis, criteria_ver, batch, reviewed_at)
SELECT doubt_id,
       CASE resolution_status
         WHEN 'resolved' THEN 'CLOSE'
         WHEN 'open' THEN 'RETAIN'
         ELSE 'REJECT' END,
       uid,
       'old-vol theme-map 旧24→75 主导新卷；resolution=' || resolution_status,
       'criteria_v0_20261206',
       't302-g8-b001-20261207',
       current_timestamp
FROM sel;
COMMIT;

SELECT 'written' k, count(*) n FROM g8.doubt_review_008_g8 WHERE batch='t302-g8-b001-20261207';
SELECT verdict, count(*) n FROM g8.doubt_review_008_g8 WHERE batch='t302-g8-b001-20261207' GROUP BY 1;
SELECT target_uid, count(*) n FROM g8.doubt_review_008_g8 WHERE batch='t302-g8-b001-20261207' GROUP BY 1 ORDER BY 1;
