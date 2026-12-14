-- 008-8 T302 疑库归卷 b002：非卷 open 疑点按专名/强主题词路由｜批 t302-g8-b002-20261207
-- 仅收专名/强主题词（排除 影响/传播/许可/版权/会议 等泛词），每 doubt 取最高权重卷
ATTACH '04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb' AS d (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8;

CREATE TEMP TABLE kw(vol INT, kw VARCHAR, w INT);
INSERT INTO kw VALUES
 (6,'usenix',3),(6,'共同体',2),
 (11,'darpa',3),
 (33,'开源运动',2),(33,'open source initiative',2),(33,'osi',2),
 (57,'分叉',2),(57,'derivative work',2),(57,'desktopbsd',3),(57,'pc-bsd',3),
 (58,'macos',3),(58,'mac os',3),(58,'apple',3),(58,'苹果',3),(58,'aqua',2),(58,'nextstep',2),(58,'opendarwin',3),(58,'macintosh',3),
 (59,'bsd license',2),(59,'mit license',2),(59,'gpl',2),(59,'专利',2),(59,'商标',2),(59,'诉讼',2),(59,'mpl',2),
 (69,'daemon',2),(69,'吉祥物',2),(69,'cd-rom',2),(69,'光盘',2),(69,'beastie',3),(69,'公众记忆',2),
 (71,'legacy',2),(71,'隐性',2),(71,'不可见',2),(71,'被遗忘',2);

CREATE TEMP TABLE nv AS
SELECT id, lower(coalesce(doubt_text,'')||' '||coalesce(doubt_keywords,'')) txt
FROM d.doubts_to_resolve
WHERE resolution_status='open' AND (outline_path IS NULL OR outline_path='' OR outline_path NOT LIKE '%第%卷%');

CREATE TEMP TABLE hits AS
SELECT nv.id, k.vol, k.kw, k.w,
       row_number() OVER (PARTITION BY nv.id ORDER BY k.w DESC, k.vol) rn,
       count(DISTINCT k.vol) OVER (PARTITION BY nv.id) nvols
FROM nv JOIN kw k ON nv.txt LIKE '%'||k.kw||'%';

CREATE TEMP TABLE best AS
SELECT id, vol, kw, w, nvols FROM hits WHERE rn=1;

SELECT 'b002_sel' k, count(*) n FROM best;

BEGIN TRANSACTION;
DELETE FROM g8.doubt_review_008_g8 WHERE batch='t302-g8-b002-20261207';
INSERT INTO g8.doubt_review_008_g8(doubt_id, verdict, target_uid, basis, criteria_ver, batch, reviewed_at)
SELECT id, 'RETAIN', 'V-' || lpad(CAST(vol AS VARCHAR), 3, '0'),
       'non-vol keyword-route: ' || kw || ' (w=' || w || ', 多卷候选=' || nvols || '); open→保留',
       'criteria_v0_20261206', 't302-g8-b002-20261207', current_timestamp
FROM best;
COMMIT;

SELECT 'written' k, count(*) n FROM g8.doubt_review_008_g8 WHERE batch='t302-g8-b002-20261207';
SELECT target_uid, count(*) n FROM g8.doubt_review_008_g8 WHERE batch='t302-g8-b002-20261207' GROUP BY 1 ORDER BY 1;
SELECT 'multi_vol' k, count(*) n FROM best WHERE nvols>1;
