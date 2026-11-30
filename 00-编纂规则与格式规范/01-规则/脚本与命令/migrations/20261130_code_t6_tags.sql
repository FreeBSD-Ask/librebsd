-- 代码库 T6 tags（2026-11-30）：tag 日期转 TIMESTAMP
-- 仅适用于 tags 表含 tagger_date／target_commit_date 的库；netbsd／openbsd／illumos-gate 不跑。
ALTER TABLE tags ALTER COLUMN tagger_date TYPE TIMESTAMP USING TRY_CAST(tagger_date AS TIMESTAMP);
ALTER TABLE tags ALTER COLUMN target_commit_date TYPE TIMESTAMP USING TRY_CAST(target_commit_date AS TIMESTAMP);
