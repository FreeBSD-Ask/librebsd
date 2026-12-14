-- fill_link_g8：T313 入纲填充链接（本批 t307-g8-b001）
-- 主库 fill_link 的有效约束为复合唯一 (target_uid, block_no)（DESCRIBE 逐列 unique 系索引成员展示）
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8;
DROP TABLE IF EXISTS g8.fill_link_g8;
CREATE TABLE g8.fill_link_g8(
  claim_id VARCHAR NOT NULL,
  target_uid VARCHAR NOT NULL,
  block_no INTEGER NOT NULL,
  filled BOOLEAN NOT NULL,
  link_ver VARCHAR NOT NULL,
  batch VARCHAR NOT NULL,
  audit_stamp VARCHAR NOT NULL,
  UNIQUE(target_uid, block_no)
);
BEGIN TRANSACTION;
INSERT INTO g8.fill_link_g8 VALUES
 ('CL-RM-030818','SS-0000890',3,true,'fill_link_v0_20261207','008-8-t307-g8-b001-20261208','2026-12-08T00:00:00'),
 ('CL-RM-013848','SS-0000891',3,true,'fill_link_v0_20261207','008-8-t307-g8-b001-20261208','2026-12-08T00:00:00');
COMMIT;
SELECT count(*) n, count(DISTINCT target_uid||'|'||block_no) k FROM g8.fill_link_g8;
SELECT claim_id, target_uid, block_no FROM g8.fill_link_g8;
