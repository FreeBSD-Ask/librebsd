-- 代码库 T6 core（2026-11-30）：哨兵、日期、parent、commits PK、contributors 视图
-- 适用：全部代码库；不含 commit_files 与 tags（另两件）。
-- 运行：duckdb <库.duckdb> -f 本文件

-- 1. 1970-01-01 哨兵入 quarantine，再置 NULL
CREATE TABLE quarantine_commit_sentinel AS
SELECT * FROM commits
WHERE substr(author_date, 1, 10) = '1970-01-01'
   OR substr(committer_date, 1, 10) = '1970-01-01';

ALTER TABLE quarantine_commit_sentinel ALTER COLUMN author_date TYPE TIMESTAMP USING TRY_CAST(author_date AS TIMESTAMP);
ALTER TABLE quarantine_commit_sentinel ALTER COLUMN committer_date TYPE TIMESTAMP USING TRY_CAST(committer_date AS TIMESTAMP);

UPDATE commits SET author_date = NULL
WHERE substr(author_date, 1, 10) = '1970-01-01';
UPDATE commits SET committer_date = NULL
WHERE substr(committer_date, 1, 10) = '1970-01-01';

-- 2. 日期列转 TIMESTAMP（先删单列索引，PK 建立后原索引冗余）
DROP INDEX IF EXISTS idx_commits_commit_hash;
ALTER TABLE commits ALTER COLUMN author_date TYPE TIMESTAMP USING TRY_CAST(author_date AS TIMESTAMP);
ALTER TABLE commits ALTER COLUMN committer_date TYPE TIMESTAMP USING TRY_CAST(committer_date AS TIMESTAMP);
ALTER TABLE branches ALTER COLUMN commit_date TYPE TIMESTAMP USING TRY_CAST(commit_date AS TIMESTAMP);
ALTER TABLE repos ALTER COLUMN clone_date TYPE TIMESTAMP USING TRY_CAST(clone_date AS TIMESTAMP);
ALTER TABLE repos ALTER COLUMN earliest_commit_date TYPE TIMESTAMP USING TRY_CAST(earliest_commit_date AS TIMESTAMP);
ALTER TABLE repos ALTER COLUMN latest_commit_date TYPE TIMESTAMP USING TRY_CAST(latest_commit_date AS TIMESTAMP);
ALTER TABLE db_meta ALTER COLUMN updated_at TYPE TIMESTAMP USING TRY_CAST(updated_at AS TIMESTAMP);

-- 3. parent_hashes 拆 commit_parent（空格分隔，保留序号）
CREATE TABLE commit_parent AS
SELECT c.repo_name, c.commit_hash, t.parent_hash, t.idx AS parent_index
FROM (
  SELECT repo_name, commit_hash, string_split(parent_hashes, ' ') AS arr
  FROM commits
  WHERE parent_hashes IS NOT NULL AND parent_hashes <> ''
) c,
UNNEST(c.arr) WITH ORDINALITY AS t(parent_hash, idx);

-- 4. commits 主键
ALTER TABLE commits ADD PRIMARY KEY (repo_name, commit_hash);

-- 5. contributors 表改视图
DROP TABLE IF EXISTS contributors;
CREATE VIEW contributors AS
SELECT repo_name,
       author_name,
       author_email,
       count(*) AS commit_count,
       min(author_date) AS first_commit_date,
       max(author_date) AS last_commit_date,
       CAST(date_diff('year', min(author_date), max(author_date)) AS VARCHAR) AS active_years
FROM commits
GROUP BY 1, 2, 3;
